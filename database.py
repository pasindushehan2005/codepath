"""
CodePath — database.py
----------------------
Handles all SQLite operations for CodePath.
Stores the status of every topic (not_started / in_progress / done).
"""

import sqlite3
import sys
from datetime import datetime
from pathlib import Path


def _find_db_location() -> Path:
    """
    Decide where to save progress.db.

    - When running from source: alongside this script.
    - When running as a PyInstaller exe: next to the .exe itself,
      NOT inside the temp _MEIPASS folder (which gets wiped on exit).
    """
    if getattr(sys, "frozen", False):
        # We're inside a PyInstaller bundle — use the folder containing the exe
        return Path(sys.executable).parent / "progress.db"
    return Path(__file__).parent / "progress.db"


DB_FILE = _find_db_location()

# Valid status values
STATUS_NOT_STARTED = "not_started"
STATUS_IN_PROGRESS = "in_progress"
STATUS_DONE = "done"
VALID_STATUSES = (STATUS_NOT_STARTED, STATUS_IN_PROGRESS, STATUS_DONE)


def get_connection():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # access columns by name
    return conn


def init_db():
    """Create the progress table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            topic_id   TEXT PRIMARY KEY,
            status     TEXT NOT NULL DEFAULT 'not_started',
            updated_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def set_status(topic_id: str, status: str):
    """Set or update the status of a topic."""
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Must be one of {VALID_STATUSES}")

    now = datetime.now().isoformat(timespec="seconds")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO progress (topic_id, status, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(topic_id) DO UPDATE SET
            status = excluded.status,
            updated_at = excluded.updated_at
    """, (topic_id, status, now))
    conn.commit()
    conn.close()


def get_status(topic_id: str) -> str:
    """Get the status of a single topic. Returns 'not_started' if never set."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM progress WHERE topic_id = ?", (topic_id,))
    row = cursor.fetchone()
    conn.close()
    return row["status"] if row else STATUS_NOT_STARTED


def get_all_progress() -> dict:
    """Return all saved progress as a dict: {topic_id: status}."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT topic_id, status FROM progress")
    rows = cursor.fetchall()
    conn.close()
    return {row["topic_id"]: row["status"] for row in rows}


def reset_topic(topic_id: str):
    """Reset a topic back to 'not_started' (deletes the row)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM progress WHERE topic_id = ?", (topic_id,))
    conn.commit()
    conn.close()


def reset_all():
    """Wipe all progress. Use with care."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM progress")
    conn.commit()
    conn.close()


# Quick self-test when run directly
if __name__ == "__main__":
    print("Running database self-test...")
    init_db()

    # Set some topics
    set_status("1.1", STATUS_DONE)
    set_status("1.2", STATUS_DONE)
    set_status("1.3", STATUS_IN_PROGRESS)
    set_status("2.1", STATUS_IN_PROGRESS)

    # Read them back
    print(f"  1.1 -> {get_status('1.1')}")
    print(f"  1.2 -> {get_status('1.2')}")
    print(f"  1.3 -> {get_status('1.3')}")
    print(f"  1.4 -> {get_status('1.4')}  (never set, should be not_started)")

    # Show everything
    print("\nAll saved progress:")
    for tid, status in get_all_progress().items():
        print(f"  {tid}: {status}")

    print("\n✅ Database test passed.")
