import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = BASE_DIR / "iponomiks.db"

SCHEMA_VERSION = 2  # 1 = old two-table layout (free-text month/category, REAL money)

DEFAULT_CATEGORIES = [
    "Food",
    "Transportation",
    "School Supplies",
    "Tuition & Fees",
    "Boarding / Rent",
    "Load & Internet",
    "Utilities",
    "Health",
    "Entertainment",
    "Shopping",
    "Savings",
    "Others",
]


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


# ----------------------------------------------------------------------
# Schema (3NF): categories 1--N expenses N--1 trackers
# ----------------------------------------------------------------------

_CATEGORIES_SQL = """
    CREATE TABLE IF NOT EXISTS categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT NOT NULL UNIQUE
    )
"""

_TRACKERS_SQL = """
    CREATE TABLE IF NOT EXISTS trackers (
        tracker_id      INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT NOT NULL,
        month_start     DATE NOT NULL
            CHECK (month_start GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-01'),
        budget_centavos INTEGER NOT NULL CHECK (budget_centavos > 0),
        created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
"""

_EXPENSES_SQL = """
    CREATE TABLE IF NOT EXISTS expenses (
        expense_id      INTEGER PRIMARY KEY AUTOINCREMENT,
        tracker_id      INTEGER NOT NULL,
        category_id     INTEGER NOT NULL,
        description     TEXT CHECK (description IS NULL OR length(description) <= 40),
        amount_centavos INTEGER NOT NULL CHECK (amount_centavos > 0),
        expense_date    DATE NOT NULL,
        created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (tracker_id)
            REFERENCES trackers(tracker_id) ON DELETE CASCADE,
        FOREIGN KEY (category_id)
            REFERENCES categories(category_id) ON DELETE RESTRICT
    )
"""

_INDEX_SQL = [
    "CREATE INDEX IF NOT EXISTS idx_expenses_tracker ON expenses(tracker_id)",
    "CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses(category_id)",
    "CREATE INDEX IF NOT EXISTS idx_expenses_tracker_date "
    "ON expenses(tracker_id, expense_date)",
]


# ----------------------------------------------------------------------
# Conversions: the app works in pesos and "December 2026"; the database
# stores whole centavos and the first day of the month.
# ----------------------------------------------------------------------

def to_centavos(pesos):
    return int((Decimal(str(pesos)) * 100).quantize(Decimal("1")))


def to_pesos(centavos):
    return centavos / 100


_MONTH_FORMATS = ("%B %Y", "%b %Y", "%Y-%m", "%m/%Y", "%B, %Y", "%b, %Y")
_MONTH_ONLY_FORMATS = ("%B", "%b")


def month_to_start(text, year=None):
    """'December 2026', 'Dec 2026', '2026-12' ... -> '2026-12-01'.

    A bare month name ('December') means that month of `year`, or of the
    current year when no year is given.
    """
    cleaned = " ".join(str(text).split())
    for fmt in _MONTH_FORMATS:
        try:
            parsed = datetime.strptime(cleaned, fmt)
            return f"{parsed.year:04d}-{parsed.month:02d}-01"
        except ValueError:
            pass
    for fmt in _MONTH_ONLY_FORMATS:
        try:
            parsed = datetime.strptime(cleaned, fmt)
            return f"{year or date.today().year:04d}-{parsed.month:02d}-01"
        except ValueError:
            pass
    raise DatabaseError(
        f"Month '{text}' is not recognised. Use a form like 'December {date.today().year}'."
    )


def start_to_month(month_start):
    return datetime.strptime(month_start, "%Y-%m-%d").strftime("%B %Y")


# ----------------------------------------------------------------------
# Setup and one-time upgrade of the old layout
# ----------------------------------------------------------------------

def _create_schema(cursor):
    cursor.execute(_CATEGORIES_SQL)
    cursor.execute(_TRACKERS_SQL)
    cursor.execute(_EXPENSES_SQL)
    for statement in _INDEX_SQL:
        cursor.execute(statement)
    cursor.executemany(
        "INSERT OR IGNORE INTO categories (name) VALUES (?)",
        [(name,) for name in DEFAULT_CATEGORIES],
    )


def _is_legacy(cursor):
    columns = [row[1] for row in cursor.execute("PRAGMA table_info(trackers)")]
    return bool(columns) and "tracker_id" not in columns


def _upgrade_legacy(cursor):
    """Copy the old trackers/expenses rows into the new tables."""
    trackers = cursor.execute(
        "SELECT id, name, month, budget, created_at FROM trackers"
    ).fetchall()
    expenses = cursor.execute(
        "SELECT tracker_id, category, description, amount, id FROM expenses"
    ).fetchall()

    cursor.execute("DROP TABLE expenses")
    cursor.execute("DROP TABLE trackers")
    _create_schema(cursor)

    month_of = {}
    for old_id, name, month, budget, created in trackers:
        month_of[old_id] = month_to_start(month)
        cursor.execute(
            "INSERT INTO trackers (tracker_id, name, month_start, "
            "budget_centavos, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (old_id, name, month_of[old_id], to_centavos(budget), created, created),
        )

    for tracker_id, category, description, amount, _old_id in expenses:
        # Old free-text categories that are not in the list become 'Others'.
        cursor.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)",
                       (category,))
        cursor.execute(
            "INSERT INTO expenses (tracker_id, category_id, description, "
            "amount_centavos, expense_date) "
            "SELECT ?, category_id, ?, ?, ? FROM categories WHERE name = ?",
            (tracker_id, description or None, to_centavos(amount),
             month_of[tracker_id], category),
        )


def init_db():
    with _write() as cursor:
        version = cursor.execute("PRAGMA user_version").fetchone()[0]
        if version < SCHEMA_VERSION and _is_legacy(cursor):
            _upgrade_legacy(cursor)
        else:
            _create_schema(cursor)
        cursor.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


# ----------------------------------------------------------------------
# Operations (same names and row shapes as before)
# ----------------------------------------------------------------------

def _category_id(cursor, name):
    row = cursor.execute("SELECT category_id FROM categories WHERE name = ?",
                         (name,)).fetchone()
    if row is None:
        raise DatabaseError(f"Unknown category: {name!r}")
    return row[0]


def _insert_expenses(cursor, tracker_id, expenses):
    """expenses: (category, description, amount, 'YYYY-MM-DD') tuples.

    Returns the new expense ids, in the same order.
    """
    ids = []
    for category, description, amount, expense_date in expenses:
        cursor.execute("""
            INSERT INTO expenses (tracker_id, category_id, description,
                                  amount_centavos, expense_date)
            VALUES (?, ?, ?, ?, ?)
        """, (tracker_id, _category_id(cursor, category), description or None,
              to_centavos(amount), expense_date))
        ids.append(cursor.lastrowid)
    return ids


def get_categories():
    """Category names in id order (what the UI list can be built from)."""
    with _read() as cursor:
        cursor.execute("SELECT name FROM categories ORDER BY category_id")
        return [name for (name,) in cursor.fetchall()]


def save_tracker(name, month, budget, expenses):
    """Insert a tracker and its expenses. Returns (tracker_id, expense_ids)."""
    with _write() as cursor:
        cursor.execute("""
            INSERT INTO trackers (name, month_start, budget_centavos)
            VALUES (?, ?, ?)
        """, (name, month_to_start(month), to_centavos(budget)))

        tracker_id = cursor.lastrowid
        return tracker_id, _insert_expenses(cursor, tracker_id, expenses)


def get_tracker_overview():
    """(id, name, month, budget, created, spent, count), newest first."""
    with _read() as cursor:
        cursor.execute("""
            SELECT t.tracker_id, t.name, t.month_start, t.budget_centavos,
                   datetime(t.created_at, 'localtime'),
                   COALESCE(SUM(e.amount_centavos), 0),
                   COUNT(e.expense_id)
            FROM trackers t
            LEFT JOIN expenses e ON e.tracker_id = t.tracker_id
            GROUP BY t.tracker_id
            ORDER BY t.tracker_id DESC
        """)
        return [
            (tid, name, start_to_month(start), to_pesos(budget), created,
             to_pesos(spent), count)
            for tid, name, start, budget, created, spent, count
            in cursor.fetchall()
        ]


def get_category_totals():
    """Total spent per category across every tracker, biggest first."""
    with _read() as cursor:
        cursor.execute("""
            SELECT c.name, SUM(e.amount_centavos) AS total
            FROM expenses e
            JOIN categories c ON c.category_id = e.category_id
            GROUP BY c.category_id
            ORDER BY total DESC, c.name ASC
        """)
        return [(name, to_pesos(total)) for name, total in cursor.fetchall()]


def get_tracker(tracker_id):
    """(id, name, month, budget, created_at) or None."""
    with _read() as cursor:
        cursor.execute("""
            SELECT tracker_id, name, month_start, budget_centavos, created_at
            FROM trackers
            WHERE tracker_id = ?
        """, (tracker_id,))
        row = cursor.fetchone()
    if row is None:
        return None
    tid, name, start, budget, created = row
    return tid, name, start_to_month(start), to_pesos(budget), created


def get_tracker_expenses(tracker_id):
    """(expense_id, category, description, amount, 'YYYY-MM-DD'), oldest first."""
    with _read() as cursor:
        cursor.execute("""
            SELECT e.expense_id, c.name, COALESCE(e.description, ''),
                   e.amount_centavos, e.expense_date
            FROM expenses e
            JOIN categories c ON c.category_id = e.category_id
            WHERE e.tracker_id = ?
            ORDER BY e.expense_id ASC
        """, (tracker_id,))
        return [(expense_id, category, description, to_pesos(amount), expense_date)
                for expense_id, category, description, amount, expense_date
                in cursor.fetchall()]


def apply_expense_changes(tracker_id, inserts, updates, deletes):
    """Write only the expenses that changed, in one transaction.

    inserts: (category, description, amount, date) tuples
    updates: (expense_id, category, description, amount, date) tuples
    deletes: expense ids
    Returns the ids of the inserted rows, in order.
    """
    with _write() as cursor:
        cursor.execute("""
            UPDATE trackers SET updated_at = CURRENT_TIMESTAMP
            WHERE tracker_id = ?
        """, (tracker_id,))
        if cursor.rowcount == 0:
            raise DatabaseError("This tracker no longer exists.")

        cursor.executemany(
            "DELETE FROM expenses WHERE expense_id = ? AND tracker_id = ?",
            [(expense_id, tracker_id) for expense_id in deletes])

        for expense_id, category, description, amount, expense_date in updates:
            cursor.execute("""
                UPDATE expenses
                SET category_id = ?, description = ?, amount_centavos = ?,
                    expense_date = ?, updated_at = CURRENT_TIMESTAMP
                WHERE expense_id = ? AND tracker_id = ?
            """, (_category_id(cursor, category), description or None,
                  to_centavos(amount), expense_date, expense_id, tracker_id))

        return _insert_expenses(cursor, tracker_id, inserts)


def update_tracker_details(tracker_id, name, month, budget):
    """Edit name, month and budget. If the month changes, the tracker's
    expenses move into the new month (same day number, or its last day)."""
    new_start = month_to_start(month)
    with _write() as cursor:
        old = cursor.execute(
            "SELECT month_start FROM trackers WHERE tracker_id = ?",
            (tracker_id,)).fetchone()
        cursor.execute("""
            UPDATE trackers
            SET name = ?, month_start = ?, budget_centavos = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE tracker_id = ?
        """, (name, new_start, to_centavos(budget), tracker_id))

        if old is not None and old[0] != new_start:
            cursor.execute("""
                UPDATE expenses
                SET expense_date = date(?, '+' || (MIN(
                        CAST(strftime('%d', expense_date) AS INTEGER),
                        CAST(strftime('%d', date(?, '+1 month', '-1 day')) AS INTEGER)
                    ) - 1) || ' days'),
                    updated_at = CURRENT_TIMESTAMP
                WHERE tracker_id = ?
            """, (new_start, new_start, tracker_id))


def delete_tracker(tracker_id):
    with _write() as cursor:
        cursor.execute("DELETE FROM trackers WHERE tracker_id = ?", (tracker_id,))
