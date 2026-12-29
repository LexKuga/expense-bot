import sqlite3
from contextlib import closing

DB_PATH = "expenses.db"

def _connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with closing(_connect()) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK (amount > 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        con.commit()

def add_expense(user_id: int, category: str, amount: float) -> int:
    with closing(_connect()) as con:
        cur = con.execute(
            "INSERT INTO expenses (user_id, category, amount) VALUES (?, ?, ?)",
            (user_id, category, amount),
        )
        con.commit()
        return cur.lastrowid

def month_stats(user_id: int):
    with closing(_connect()) as con:
        return con.execute("""
            SELECT category, SUM(amount), COUNT(*)
            FROM expenses
            WHERE user_id = ? AND created_at >= date('now', 'start of month')
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """, (user_id,)).fetchall()

def history(user_id: int, limit: int = 10):
    with closing(_connect()) as con:
        return con.execute("""
            SELECT id, category, amount, created_at
            FROM expenses
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (user_id, limit)).fetchall()

def delete_expense(user_id: int, expense_id: int) -> int:
    with closing(_connect()) as con:
        cur = con.execute(
            "DELETE FROM expenses WHERE id = ? AND user_id = ?",
            (expense_id, user_id),
        )
        con.commit()
        return cur.rowcount