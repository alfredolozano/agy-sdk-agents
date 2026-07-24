"""Observability module providing Structured JSON logging, PII Redaction, and Cloud Trace OpenTelemetry Exporters for Agent Platform."""

import os
import re
import json
import time
import logging
from typing import Any, Dict, Optional
from contextlib import contextmanager

# OpenTelemetry API & SDK Integration with Google Cloud Trace
try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

    provider = TracerProvider()
    
    # Check if Cloud Trace Exporter is available for Google Cloud Observability
    try:
        from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
        cloud_exporter = CloudTraceSpanExporter()
        provider.add_span_processor(BatchSpanProcessor(cloud_exporter))
    except Exception:
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))

    trace.set_tracer_provider(provider)
    tracer = trace.get_tracer("gcp_architect_agent")
    OTEL_AVAILABLE = True
except ImportError:
    tracer = None
    OTEL_AVAILABLE = False


class DummySpan:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
    def set_attribute(self, key: str, value: Any):
        pass
    def set_status(self, status: Any):
        pass

@contextmanager
def start_trace_span(name: str, attributes: Optional[Dict[str, Any]] = None):
    """Starts an OpenTelemetry distributed tracing span exported to Google Cloud Trace."""
    if OTEL_AVAILABLE and tracer is not None:
        with tracer.start_as_current_span(name) as span:
            if attributes:
                for k, v in attributes.items():
                    span.set_attribute(k, str(v))
            yield span
    else:
        span = DummySpan()
        yield span


# PII Redaction Regex Patterns
PII_PATTERNS = [
    (re.compile(r"AIzaSy[A-Za-z0-9_-]{33}"), "[REDACTED_GEMINI_API_KEY]"),
    (re.compile(r"ya29\.[A-Za-z0-9_-]+"), "[REDACTED_OAUTH_TOKEN]"),
    (re.compile(r"bearer\s+[A-Za-z0-9._-]+", re.IGNORECASE), "Bearer [REDACTED_TOKEN]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[REDACTED_SSN]"),
]

def redact_pii(text: str) -> str:
    """Scrubs PII and credentials from string output."""
    if not isinstance(text, str):
        return text
    sanitized = text
    for pattern, replacement in PII_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized

class JsonFormatter(logging.Formatter):
    """Structured JSON log formatter recording intent versus outcome."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry: Dict[str, Any] = {
            "timestamp": time.strftime("%Y-%m-%d%TH:%M:%SZ", time.gmtime(record.created)),
            "severity": record.levelname,
            "logger": record.name,
            "message": redact_pii(record.getMessage()),
            "intent": getattr(record, "intent", "N/A"),
            "outcome": getattr(record, "outcome", "N/A"),
            "task_id": getattr(record, "task_id", "N/A"),
            "model": getattr(record, "model", "N/A"),
            "trace_id": getattr(record, "trace_id", "0000000000000000"),
        }
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)

def setup_logger(name: str = "GcpArchitectAgent") -> logging.Logger:
    """Configures structured JSON logger for the agent."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    return logger

# Global agent logger
logger = setup_logger()
