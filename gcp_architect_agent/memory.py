"""Memory & Trajectory Persistence Module for AGY Agent using SQLite & Async Operations."""

import os
import json
import sqlite3
import asyncio
from typing import List, Dict, Any, Optional

DB_PATH = os.environ.get("MEMORY_DB_PATH", "/tmp/agy_agent_memory.db")

class AsyncMemoryManager:
    """Async memory manager handling state persistence, compaction, and step history."""

    def __init__(self, db_path: str = DB_PATH, max_history_tokens: int = 4000):
        self.db_path = db_path
        self.max_history_tokens = max_history_tokens
        self._init_db()

    def _init_db(self):
        """Initializes SQLite database schema for state persistence."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    turn_index INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_session_id ON conversation_history(session_id)
            """)
            conn.commit()

    async def save_turn(self, session_id: str, turn_index: int, role: str, content: str):
        """Async saves a single turn into persistent SQLite database."""
        def _insert():
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO conversation_history (session_id, turn_index, role, content) VALUES (?, ?, ?, ?)",
                    (session_id, turn_index, role, content)
                )
                conn.commit()
        await asyncio.to_thread(_insert)

    async def get_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Async fetches conversation history for a session."""
        def _select():
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT role, content, timestamp FROM conversation_history WHERE session_id = ? ORDER BY turn_index ASC LIMIT ?",
                    (session_id, limit)
                )
                rows = cursor.fetchall()
                return [{"role": r[0], "content": r[1], "timestamp": r[2]} for r in rows]
        return await asyncio.to_thread(_select)

    async def compact_context(self, history: List[Dict[str, Any]], max_chars: int = 6000) -> List[Dict[str, Any]]:
        """Context bloat management: compacts long step history while preserving system instructions and recent turns."""
        if not history:
            return []
        total_chars = sum(len(h["content"]) for h in history)
        if total_chars <= max_chars:
            return history
        
        # Keep first turn (initial scope) and last 3 turns (active context)
        compacted = [history[0]]
        summary_note = {
            "role": "system",
            "content": f"[Context Bloat Management: Summarized {len(history) - 4} intermediate turns to conserve token context window.]"
        }
        compacted.append(summary_note)
        compacted.extend(history[-3:])
        return compacted
