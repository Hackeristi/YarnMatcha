import sqlite3
from pathlib import Path

DATABASE_FILE = Path(__file__).parent / "yarn.db"

def get_connection():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row
    return connection