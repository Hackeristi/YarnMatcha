import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "yarn.db"


def get_all_yarns():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM yarn").fetchall()
        return [dict(row) for row in rows]