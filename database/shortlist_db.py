import os
import sqlite3
from datetime import datetime
import pandas as pd

DB_PATH = "database/scoutiq.db"


def _get_conn():
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS shortlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT UNIQUE NOT NULL,
            team_name TEXT NOT NULL,
            position TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Watchlist',
            notes TEXT DEFAULT '',
            added_date TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def add_to_shortlist(player_name: str, team_name: str, position: str, priority: str = "Medium", status: str = "Watchlist", notes: str = "") -> bool:
    conn = _get_conn()
    try:
        conn.execute(
            """
            INSERT INTO shortlist (player_name, team_name, position, priority, status, notes, added_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (player_name, team_name, position, priority, status, notes, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_shortlist() -> pd.DataFrame:
    conn = _get_conn()
    try:
        return pd.read_sql_query("SELECT * FROM shortlist ORDER BY id DESC", conn)
    finally:
        conn.close()


def update_shortlist_item(player_name: str, priority: str, status: str, notes: str):
    conn = _get_conn()
    try:
        conn.execute(
            "UPDATE shortlist SET priority = ?, status = ?, notes = ? WHERE player_name = ?",
            (priority, status, notes, player_name),
        )
        conn.commit()
    finally:
        conn.close()


def remove_from_shortlist(player_name: str):
    conn = _get_conn()
    try:
        conn.execute("DELETE FROM shortlist WHERE player_name = ?", (player_name,))
        conn.commit()
    finally:
        conn.close()


def is_shortlisted(player_name: str) -> bool:
    conn = _get_conn()
    try:
        cur = conn.execute("SELECT 1 FROM shortlist WHERE player_name = ?", (player_name,))
        return cur.fetchone() is not None
    finally:
        conn.close()
