import sqlite3
from contextlib import contextmanager
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = BASE_DIR / "iponomiks.db"


class DatabaseError(Exception):
    """Raised for any SQLite failure, so callers never depend on sqlite3."""


_connection = None


def get_connection():
    """One shared connection for the whole (single-threaded) Tk app."""
    global _connection
    if _connection is None:
        _connection = sqlite3.connect(DATABASE_FILE)
        _connection.execute("PRAGMA foreign_keys = ON")
    return _connection


def close_connection():
    global _connection
    if _connection is not None:
        _connection.close()
        _connection = None


@contextmanager
def _read():
    """Read-only access: never commits and never starts a write transaction."""
    try:
        cursor = get_connection().cursor()
        try:
            yield cursor
        finally:
            cursor.close()
    except sqlite3.Error as error:
        raise DatabaseError(str(error)) from error


@contextmanager
def _write():
    """Write access: one atomic transaction, committed or rolled back as a whole."""
    try:
        connection = get_connection()
        with connection:  # commit on success, rollback on any exception
            cursor = connection.cursor()
            try:
                yield cursor
            finally:
                cursor.close()
    except sqlite3.Error as error:
        raise DatabaseError(str(error)) from error


_TRACKERS_SQL = """
    CREATE TABLE IF NOT EXISTS trackers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        month TEXT NOT NULL,
        budget REAL NOT NULL CHECK(budget > 0),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
"""

_EXPENSES_SQL = """
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tracker_id INTEGER NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        amount REAL NOT NULL CHECK(amount > 0),

        FOREIGN KEY (tracker_id)
            REFERENCES trackers(id)
            ON DELETE CASCADE
    )
"""

_INDEX_SQL = """
    CREATE INDEX IF NOT EXISTS idx_expenses_tracker
    ON expenses(tracker_id)
"""


def init_db():
    with _write() as cursor:
        cursor.execute(_TRACKERS_SQL)
        cursor.execute(_EXPENSES_SQL)
        cursor.execute(_INDEX_SQL)

    try:
        _add_check_constraints()
    except sqlite3.Error as error:
        raise DatabaseError(str(error)) from error


def _has_checks(connection):
    rows = connection.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' "
        "AND name IN ('trackers', 'expenses')"
    ).fetchall()
    return bool(rows) and all("CHECK" in (sql or "").upper() for (sql,) in rows)


def _add_check_constraints():
    """Upgrade a database created before the CHECK constraints existed.

    CREATE TABLE IF NOT EXISTS never alters an existing table, so older
    iponomiks.db files are rebuilt once. If they hold rows that would break
    the new rules, they are left as they are rather than losing data.
    """
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        if _has_checks(connection):
            return

        bad = connection.execute(
            "SELECT (SELECT COUNT(*) FROM trackers WHERE NOT budget > 0) "
            "     + (SELECT COUNT(*) FROM expenses WHERE NOT amount > 0)"
        ).fetchone()[0]
        if bad:
            print("WARNING: iponomiks.db has rows with a budget or amount of "
                  "zero or less, so the CHECK constraints were not added. "
                  "Fix or delete those rows and restart.")
            return

        # Foreign keys must be off while trackers is rebuilt, otherwise
        # dropping it would cascade-delete every expense.
        connection.execute("PRAGMA foreign_keys = OFF")
        connection.execute("BEGIN")
        try:
            connection.execute("ALTER TABLE trackers RENAME TO trackers_old")
            connection.execute("ALTER TABLE expenses RENAME TO expenses_old")
            connection.execute("DROP INDEX IF EXISTS idx_expenses_tracker")
            connection.execute(_TRACKERS_SQL)
            connection.execute(_EXPENSES_SQL)
            connection.execute("""
                INSERT INTO trackers (id, name, month, budget, created_at)
                SELECT id, name, month, budget, created_at FROM trackers_old
            """)
            connection.execute("""
                INSERT INTO expenses (id, tracker_id, category, description, amount)
                SELECT id, tracker_id, category, description, amount
                FROM expenses_old
            """)
            connection.execute("DROP TABLE expenses_old")
            connection.execute("DROP TABLE trackers_old")
            connection.execute(_INDEX_SQL)
            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise
    finally:
        connection.close()


def _insert_expenses(cursor, tracker_id, expenses):
    cursor.executemany("""
        INSERT INTO expenses (tracker_id, category, description, amount)
        VALUES (?, ?, ?, ?)
    """, [(tracker_id, category, description, amount)
          for category, description, amount in expenses])


def save_tracker(name, month, budget, expenses):
    with _write() as cursor:
        cursor.execute("""
            INSERT INTO trackers (name, month, budget)
            VALUES (?, ?, ?)
        """, (name, month, budget))

        tracker_id = cursor.lastrowid
        _insert_expenses(cursor, tracker_id, expenses)

    return tracker_id


def get_tracker_overview():
    with _read() as cursor:
        cursor.execute("""
            SELECT t.id, t.name, t.month, t.budget,
                   datetime(t.created_at, 'localtime'),
                   ROUND(COALESCE(SUM(e.amount), 0), 2),
                   COUNT(e.id)
            FROM trackers t
            LEFT JOIN expenses e ON e.tracker_id = t.id
            GROUP BY t.id
            ORDER BY t.id DESC
        """)
        return cursor.fetchall()


def get_category_totals():
    """Total spent per category across every tracker, biggest first."""
    with _read() as cursor:
        cursor.execute("""
            SELECT category, ROUND(SUM(amount), 2) AS total
            FROM expenses
            GROUP BY category
            ORDER BY total DESC, category ASC
        """)
        return cursor.fetchall()


def get_tracker(tracker_id):
    with _read() as cursor:
        cursor.execute("""
            SELECT id, name, month, budget, created_at
            FROM trackers
            WHERE id = ?
        """, (tracker_id,))
        return cursor.fetchone()


def get_tracker_expenses(tracker_id):
    with _read() as cursor:
        cursor.execute("""
            SELECT category, description, amount
            FROM expenses
            WHERE tracker_id = ?
            ORDER BY id ASC
        """, (tracker_id,))
        return cursor.fetchall()


def update_tracker(tracker_id, name, month, budget, expenses):
    with _write() as cursor:
        cursor.execute("""
            UPDATE trackers
            SET name = ?, month = ?, budget = ?
            WHERE id = ?
        """, (name, month, budget, tracker_id))

        cursor.execute("DELETE FROM expenses WHERE tracker_id = ?", (tracker_id,))
        _insert_expenses(cursor, tracker_id, expenses)


def update_tracker_details(tracker_id, name, month, budget):
    with _write() as cursor:
        cursor.execute("""
            UPDATE trackers
            SET name = ?, month = ?, budget = ?
            WHERE id = ?
        """, (name, month, budget, tracker_id))


def delete_tracker(tracker_id):
    with _write() as cursor:
        cursor.execute("DELETE FROM trackers WHERE id = ?", (tracker_id,))
