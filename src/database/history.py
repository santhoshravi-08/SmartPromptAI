import sqlite3
from datetime import datetime, timezone


class PromptHistory:
    """Stores prompt improvement results in a SQLite database.

    Pass a file path, or ":memory:" for a temporary database.
    Pass a session_id to keep each visitor's data separate: every
    query only touches rows that belong to that session.
    All queries use ? placeholders, never string formatting.
    """

    def __init__(self, db_path, session_id=""):

        if not isinstance(db_path, str) or not db_path.strip():
            raise ValueError("Database path must be a non-empty string.")

        if not isinstance(session_id, str):
            raise TypeError("Session id must be a string.")

        self.db_path = db_path
        self.session_id = session_id

        # ":memory:" is wiped when its connection closes, so keep
        # one connection open for the life of the object.
        self._connection = sqlite3.connect(db_path)
        self._connection.row_factory = sqlite3.Row

        # SQLite ignores foreign keys unless this is switched on
        # for each connection. Needed for ON DELETE CASCADE.
        self._connection.execute("PRAGMA foreign_keys = ON")

        self._create_table()

    def _create_table(self):

        with self._connection:
            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS prompt_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    original_prompt TEXT NOT NULL,
                    optimized_prompt TEXT NOT NULL,
                    category TEXT NOT NULL,
                    score_before INTEGER NOT NULL,
                    score_after INTEGER NOT NULL,
                    session_id TEXT NOT NULL DEFAULT ''
                )
                """
            )

            # Databases created before sessions existed have no
            # session_id column. Add it; old rows get ''.
            columns = [
                row["name"]
                for row in self._connection.execute(
                    "PRAGMA table_info(prompt_history)"
                )
            ]

            if "session_id" not in columns:
                self._connection.execute(
                    "ALTER TABLE prompt_history "
                    "ADD COLUMN session_id TEXT NOT NULL DEFAULT ''"
                )

            self._connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_history_session "
                "ON prompt_history(session_id)"
            )

            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    history_id INTEGER NOT NULL UNIQUE
                        REFERENCES prompt_history(id) ON DELETE CASCADE,
                    rating INTEGER NOT NULL CHECK (rating IN (0, 1)),
                    created_at TEXT NOT NULL
                )
                """
            )

            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_prompts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    history_id INTEGER NOT NULL UNIQUE
                        REFERENCES prompt_history(id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL
                )
                """
            )

    def save_result(self, result):
        """Store one result dictionary from improve_prompt.
        Returns the new row id."""

        if not isinstance(result, dict):
            raise TypeError("Result must be a dictionary.")

        try:
            optimization = result["optimization"]
            evaluation = result["evaluation"]

            values = (
                datetime.now(timezone.utc).isoformat(),
                optimization["original_prompt"],
                optimization["optimized_prompt"],
                result["category"],
                evaluation["before"]["overall_score"],
                evaluation["after"]["overall_score"],
                self.session_id,
            )
        except (KeyError, TypeError) as error:
            raise ValueError("Result is missing required data.") from error

        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO prompt_history (
                    created_at, original_prompt, optimized_prompt,
                    category, score_before, score_after, session_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                values,
            )

        return cursor.lastrowid

    def get_recent(self, limit=20):
        """Return this session's newest entries first."""

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise TypeError("Limit must be an integer.")

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        rows = self._connection.execute(
            """
            SELECT * FROM prompt_history
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (self.session_id, limit),
        ).fetchall()

        return [dict(row) for row in rows]

    def delete_entry(self, entry_id):
        """Delete one of this session's entries.
        Returns True if a row was removed."""

        if not isinstance(entry_id, int) or isinstance(entry_id, bool):
            raise TypeError("Entry id must be an integer.")

        with self._connection:
            cursor = self._connection.execute(
                "DELETE FROM prompt_history WHERE id = ? AND session_id = ?",
                (entry_id, self.session_id),
            )

        return cursor.rowcount > 0

    def save_feedback(self, history_id, rating):
        """Save 1 (helpful) or 0 (not helpful) for one of this
        session's entries. A new rating replaces the earlier one."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        if not isinstance(rating, int) or isinstance(rating, bool):
            raise TypeError("Rating must be an integer.")

        if rating not in (0, 1):
            raise ValueError("Rating must be 0 or 1.")

        if not self.entry_exists(history_id):
            raise ValueError("No history entry with that id.")

        with self._connection:
            self._connection.execute(
                """
                INSERT INTO feedback (history_id, rating, created_at)
                VALUES (?, ?, ?)
                ON CONFLICT(history_id) DO UPDATE SET
                    rating = excluded.rating,
                    created_at = excluded.created_at
                """,
                (
                    history_id,
                    rating,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def get_feedback(self, history_id):
        """Return 1, 0, or None if this session's entry has no
        feedback yet (or the entry belongs to someone else)."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        row = self._connection.execute(
            """
            SELECT f.rating
            FROM feedback AS f
            JOIN prompt_history AS h ON h.id = f.history_id
            WHERE f.history_id = ? AND h.session_id = ?
            """,
            (history_id, self.session_id),
        ).fetchone()

        return None if row is None else row["rating"]

    def entry_exists(self, entry_id):
        """Return True if this session has a history entry with
        this id."""

        if not isinstance(entry_id, int) or isinstance(entry_id, bool):
            raise TypeError("Entry id must be an integer.")

        row = self._connection.execute(
            "SELECT 1 FROM prompt_history WHERE id = ? AND session_id = ?",
            (entry_id, self.session_id),
        ).fetchone()

        return row is not None

    def save_prompt(self, history_id):
        """Mark one of this session's entries as saved.
        Saving twice does nothing."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        if not self.entry_exists(history_id):
            raise ValueError("No history entry with that id.")

        with self._connection:
            self._connection.execute(
                """
                INSERT INTO saved_prompts (history_id, created_at)
                VALUES (?, ?)
                ON CONFLICT(history_id) DO NOTHING
                """,
                (history_id, datetime.now(timezone.utc).isoformat()),
            )

    def unsave_prompt(self, history_id):
        """Remove the saved mark from one of this session's entries.
        Returns True if a mark was removed. The entry is kept."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        with self._connection:
            cursor = self._connection.execute(
                """
                DELETE FROM saved_prompts
                WHERE history_id = ?
                AND history_id IN (
                    SELECT id FROM prompt_history WHERE session_id = ?
                )
                """,
                (history_id, self.session_id),
            )

        return cursor.rowcount > 0

    def is_saved(self, history_id):
        """Return True if this session's entry is marked as saved."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        row = self._connection.execute(
            """
            SELECT 1
            FROM saved_prompts AS s
            JOIN prompt_history AS h ON h.id = s.history_id
            WHERE s.history_id = ? AND h.session_id = ?
            """,
            (history_id, self.session_id),
        ).fetchone()

        return row is not None

    def get_saved(self, limit=20):
        """Return this session's saved entries, most recently saved
        first. Each dictionary has the history fields plus saved_at."""

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise TypeError("Limit must be an integer.")

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        rows = self._connection.execute(
            """
            SELECT h.*, s.created_at AS saved_at
            FROM saved_prompts AS s
            JOIN prompt_history AS h ON h.id = s.history_id
            WHERE h.session_id = ?
            ORDER BY s.id DESC
            LIMIT ?
            """,
            (self.session_id, limit),
        ).fetchall()

        return [dict(row) for row in rows]

    def close(self):
        self._connection.close()