import sqlite3
import logging
import pandas as pd
from datetime import datetime, timedelta
from .config import config

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_name=None):
        self.db_name = db_name or config.DB_PATH
        self._init_db()

    def _init_db(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                # История статусов
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        status_type TEXT,
                        is_online BOOLEAN NOT NULL
                    )
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_ts ON history(timestamp)")
                
                # GPS History
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS location_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        chat_id INTEGER NOT NULL,
                        latitude REAL NOT NULL,
                        longitude REAL NOT NULL,
                        horizontal_accuracy REAL,
                        timestamp TEXT NOT NULL,
                        message_id INTEGER,
                        is_live BOOLEAN DEFAULT 0
                    )
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_loc_user_time ON location_history(user_id, timestamp)")
                
                # Watchpoints
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS watchpoints (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT,
                        latitude REAL NOT NULL,
                        longitude REAL NOT NULL,
                        radius INTEGER DEFAULT 100,
                        notify_on_enter BOOLEAN DEFAULT 1,
                        notify_on_exit BOOLEAN DEFAULT 0,
                        last_status TEXT DEFAULT 'outside',
                        created_at TEXT NOT NULL
                    )
                """)
                
                # Telegram Sessions
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS telegram_sessions (
                        user_id TEXT PRIMARY KEY,
                        session_string TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                """)
                conn.commit()
        except Exception as e:
            logger.error(f"DB Init Error: {e}")

    def save_status(self, status_type: str, is_online: bool):
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.execute(
                    "INSERT INTO history (timestamp, status_type, is_online) VALUES (?, ?, ?)",
                    (datetime.now().isoformat(), status_type, is_online)
                )
                # Cleanup old data (30 days)
                cutoff = (datetime.now() - timedelta(days=30)).isoformat()
                conn.execute("DELETE FROM history WHERE timestamp < ?", (cutoff,))
                conn.commit()
        except Exception as e:
            logger.error(f"DB Save Status Error: {e}")

    def get_dataframe(self, hours: int) -> pd.DataFrame:
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        try:
            with sqlite3.connect(self.db_name) as conn:
                return pd.read_sql_query(
                    "SELECT timestamp, is_online FROM history WHERE timestamp > ? ORDER BY timestamp ASC",
                    conn,
                    params=(cutoff,)
                )
        except Exception as e:
            logger.error(f"DB Read Error: {e}")
            return pd.DataFrame()

    def save_location(self, user_id, chat_id, lat, lon, acc=None, msg_id=None, is_live=False):
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.execute(
                    """INSERT INTO location_history 
                    (user_id, chat_id, latitude, longitude, horizontal_accuracy, timestamp, message_id, is_live) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (user_id, chat_id, lat, lon, acc, datetime.now().isoformat(), msg_id, int(is_live))
                )
                conn.commit()
        except Exception as e:
            logger.error(f"DB Save Location Error: {e}")

    def get_last_location(self, user_id):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.execute(
                    "SELECT latitude, longitude FROM location_history WHERE user_id = ? ORDER BY timestamp DESC LIMIT 1",
                    (user_id,)
                )
                return cursor.fetchone()
        except Exception as e:
            logger.error(f"DB Get Last Location Error: {e}")
            return None

    def get_location_history(self, user_id, hours=24):
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.execute(
                    "SELECT latitude, longitude, timestamp, is_live FROM location_history WHERE user_id = ? AND timestamp > ? ORDER BY timestamp ASC",
                    (user_id, cutoff)
                )
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"DB Location History Error: {e}")
            return []

    def get_watchpoints(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.execute("SELECT id, name, latitude, longitude, last_status FROM watchpoints")
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"DB Get Watchpoints Error: {e}")
            return []

    def save_session(self, user_id: str, session_string: str):
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO telegram_sessions (user_id, session_string, updated_at) VALUES (?, ?, ?)",
                    (str(user_id), session_string, datetime.now().isoformat())
                )
                conn.commit()
                logger.info(f"Saved session for user {user_id}")
        except Exception as e:
            logger.error(f"DB Save Session Error: {e}")

    def get_session(self, user_id: str) -> str:
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.execute("SELECT session_string FROM telegram_sessions WHERE user_id = ?", (str(user_id),))
                row = cursor.fetchone()
                return row[0] if row else None
        except Exception as e:
            logger.error(f"DB Get Session Error: {e}")
            return None

db = Database()
