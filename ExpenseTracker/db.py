import sqlite3
from datetime import datetime, timezone
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("expensewise.db")


class DatabaseError(Exception):
    """A safe database error that does not expose SQLite details."""


def connect_database() -> sqlite3.Connection:
    """Open SQLite and enable foreign-key checks."""
    try:
        connection = sqlite3.connect(DATABASE_PATH)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error


def create_tables() -> None:
    """Create the four ExpenseWise tables."""
    try:
        with connect_database() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount REAL NOT NULL CHECK (amount > 0),
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    expense_date TEXT NOT NULL,
                    source TEXT NOT NULL CHECK (
                        source IN ('text', 'receipt', 'tool')
                    ),
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (
                        role IN ('user', 'assistant', 'tool')
                    ),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    source_type TEXT NOT NULL CHECK (
                        source_type IN ('pdf', 'faq')
                    ),
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS document_chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (document_id) REFERENCES documents(id)
                );
                """
            )
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error


def add_expense(
    amount: float,
    category: str,
    description: str,
    expense_date: str,
    source: str,
) -> int:
    """Insert one expense and return its database ID."""
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with connect_database() as connection:
            cursor = connection.execute(
                """
                INSERT INTO expenses (
                    amount, category, description, expense_date, source, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (amount, category, description, expense_date, source, created_at),
            )
            return int(cursor.lastrowid)
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error


def add_chat_message(session_id: str, role: str, content: str) -> int:
    """Insert one chat message and return its database ID."""
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with connect_database() as connection:
            cursor = connection.execute(
                """
                INSERT INTO chat_messages (session_id, role, content, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, role, content, created_at),
            )
            return int(cursor.lastrowid)
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error


def get_chat_history(session_id: str) -> list[dict]:
    """Load chat messages for one session in display order."""
    try:
        with connect_database() as connection:
            rows = connection.execute(
                """
                SELECT role, content, created_at
                FROM chat_messages
                WHERE session_id = ?
                ORDER BY id
                """,
                (session_id,),
            ).fetchall()
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error

    return [
        {"role": row[0], "content": row[1], "created_at": row[2]}
        for row in rows
    ]


def save_document(
    title: str,
    file_path: str,
    source_type: str,
    chunks: list[str],
) -> None:
    """Replace one document and its chunks in one transaction."""
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with connect_database() as connection:
            connection.execute(
                """
                DELETE FROM document_chunks
                WHERE document_id IN (
                    SELECT id FROM documents WHERE file_path = ?
                )
                """,
                (file_path,),
            )
            connection.execute(
                "DELETE FROM documents WHERE file_path = ?",
                (file_path,),
            )
            cursor = connection.execute(
                """
                INSERT INTO documents (title, file_path, source_type, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (title, file_path, source_type, created_at),
            )
            document_id = int(cursor.lastrowid)

            for chunk_index, chunk in enumerate(chunks):
                connection.execute(
                    """
                    INSERT INTO document_chunks (
                        document_id, chunk_index, text, created_at
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (document_id, chunk_index, chunk, created_at),
                )
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error


def get_document_chunks() -> list[dict]:
    """Load all document chunks with their source titles."""
    try:
        with connect_database() as connection:
            rows = connection.execute(
                """
                SELECT documents.title, document_chunks.chunk_index,
                       document_chunks.text
                FROM document_chunks
                JOIN documents ON documents.id = document_chunks.document_id
                ORDER BY documents.id, document_chunks.chunk_index
                """
            ).fetchall()
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error

    return [
        {"title": row[0], "chunk_index": row[1], "text": row[2]}
        for row in rows
    ]


def get_monthly_summary(month: str) -> dict:
    """Return a month's total and category totals."""
    start_date = f"{month}-01"
    if month.endswith("-12"):
        next_month = f"{int(month[:4]) + 1}-01"
    else:
        next_month = f"{month[:4]}-{int(month[5:7]) + 1:02d}"

    try:
        with connect_database() as connection:
            total_row = connection.execute(
                """
                SELECT COALESCE(SUM(amount), 0)
                FROM expenses
                WHERE expense_date >= ? AND expense_date < ?
                """,
                (start_date, next_month),
            ).fetchone()

            category_rows = connection.execute(
                """
                SELECT category, SUM(amount)
                FROM expenses
                WHERE expense_date >= ? AND expense_date < ?
                GROUP BY category
                ORDER BY category
                """,
                (start_date, next_month),
            ).fetchall()
    except sqlite3.Error as error:
        raise DatabaseError("The database is unavailable.") from error

    return {
        "month": month,
        "total": float(total_row[0]),
        "categories": [
            {"category": row[0], "total": float(row[1])}
            for row in category_rows
        ],
    }


if __name__ == "__main__":
    create_tables()
    print(f"ExpenseWise database ready: {DATABASE_PATH}")
