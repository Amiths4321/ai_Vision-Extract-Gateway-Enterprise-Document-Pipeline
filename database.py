import sqlite3
from config import settings

def get_db_connection():
    conn = sqlite3.connect(settings.DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS docs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT,
                category TEXT,
                extracted_metadata TEXT,
                status TEXT DEFAULT 'Pending',
                processed_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()