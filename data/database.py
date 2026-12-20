import sqlite3 as sql
import os
from contextlib import contextmanager
from paths import app_dir

class Database:
    def __init__(self):
        base = app_dir()
        os.makedirs(os.path.join(base, "data"), exist_ok=True)
        self.path = os.path.join(base, "data", "database.db")
        self.create_table()
         
    @contextmanager
    def db_connect(self):
        con = sql.connect(self.path)
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()
    
    def create_table(self):
        with self.db_connect() as con:
            cur = con.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS main(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                login TEXT NOT NULL,
                password TEXT NOT NULL
                )
                """
            )
    
    def add_new_row(self, service: str, login: str, password: str):
        with self.db_connect() as con:
            cur = con.cursor()
            cur.execute("INSERT INTO main(service, login, password) VALUES(?, ?, ?)", (service, login, password))

    def get_rows(self):
        with self.db_connect() as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM main ORDER BY service COLLATE NOCASE")
            return cur.fetchall()
        
    def delete_row(self, row_id):
        with self.db_connect() as con:
            cur = con.cursor()
            cur.execute("DELETE FROM main WHERE id = ?", (row_id,))
            
    def search_by_service(self, query):
        with self.db_connect() as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM main WHERE service LIKE ? ORDER BY service COLLATE NOCASE", (f"%{query}%",))
            return cur.fetchall()
