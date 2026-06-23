import sqlite3
import os

import sys

if getattr(sys, 'frozen', False):
    exe_dir = os.path.dirname(sys.executable)
    DB_PATH = os.path.join(exe_dir, "database", "pharmacy.db")
else:
    DB_PATH = r"e:\الصيدليه\pharmacy.db"

class DatabaseManager:
    def __init__(self):
        self.db_path = os.path.normpath(os.path.abspath(DB_PATH))
        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        # Return rows as dictionaries for easier access
        conn.row_factory = sqlite3.Row
        return conn
        
    def execute_query(self, query, params=()):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            result = cursor.fetchall()
            return [dict(row) for row in result]
        finally:
            conn.close()
            
    def execute_non_query(self, query, params=()):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

db = DatabaseManager()
