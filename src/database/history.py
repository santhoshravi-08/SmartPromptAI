import sqlite3
from datetime import datetime, timezone


class PromptHistory:
    """Stores prompt improvement results in a SQLite database.

    Pass a file path, or ":memory:" for a temporary database.
    All queries use ? placeholders, never string formatting.
    """

    def __init__(self, db_path):

        if not isinstance(db_path, str) or not db_path.strip():
            raise ValueError("Database path must be a non-empty string.")

        self.db_path = db_path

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
                    score_after INTEGER NOT NULL
                )
                """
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
            )
        except (KeyError, TypeError) as error:
            raise ValueError("Result is missing required data.") from error

        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO prompt_history (
                    created_at, original_prompt, optimized_prompt,
                    category, score_before, score_after
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                values,
            )

        return cursor.lastrowid

    def get_recent(self, limit=20):
        """Return the newest entries first, as a list of dictionaries."""

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise TypeError("Limit must be an integer.")

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        rows = self._connection.execute(
            "SELECT * FROM prompt_history ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()

        return [dict(row) for row in rows]

    def delete_entry(self, entry_id):
        """Delete one entry. Returns True if a row was removed."""

        if not isinstance(entry_id, int) or isinstance(entry_id, bool):
            raise TypeError("Entry id must be an integer.")

        with self._connection:
            cursor = self._connection.execute(
                "DELETE FROM prompt_history WHERE id = ?",
                (entry_id,),
            )

        return cursor.rowcount > 0

    def save_feedback(self, history_id, rating):
        """Save 1 (helpful) or 0 (not helpful) for one history entry.
        A new rating replaces the earlier one."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        if not isinstance(rating, int) or isinstance(rating, bool):
            raise TypeError("Rating must be an integer.")

        if rating not in (0, 1):
            raise ValueError("Rating must be 0 or 1.")

        exists = self._connection.execute(
            "SELECT 1 FROM prompt_history WHERE id = ?",
            (history_id,),
        ).fetchone()

        if exists is None:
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
        """Return 1, 0, or None if the entry has no feedback yet."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        row = self._connection.execute(
            "SELECT rating FROM feedback WHERE history_id = ?",
            (history_id,),
        ).fetchone()

        return None if row is None else row["rating"]

    def entry_exists(self, entry_id):
        """Return True if a history entry with this id is saved."""

        if not isinstance(entry_id, int) or isinstance(entry_id, bool):
            raise TypeError("Entry id must be an integer.")

        row = self._connection.execute(
            "SELECT 1 FROM prompt_history WHERE id = ?",
            (entry_id,),
        ).fetchone()

        return row is not None

    def save_prompt(self, history_id):
        """Mark a history entry as saved. Saving twice does nothing."""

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
        """Remove the saved mark. Returns True if a mark was removed.
        The history entry itself is kept."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        with self._connection:
            cursor = self._connection.execute(
                "DELETE FROM saved_prompts WHERE history_id = ?",
                (history_id,),
            )

        return cursor.rowcount > 0

    def is_saved(self, history_id):
        """Return True if the entry is marked as saved."""

        if not isinstance(history_id, int) or isinstance(history_id, bool):
            raise TypeError("History id must be an integer.")

        row = self._connection.execute(
            "SELECT 1 FROM saved_prompts WHERE history_id = ?",
            (history_id,),
        ).fetchone()

        return row is not None

    def get_saved(self, limit=20):
        """Return saved entries, most recently saved first.
        Each dictionary has the history fields plus saved_at."""

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise TypeError("Limit must be an integer.")

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        rows = self._connection.execute(
            """
            SELECT h.*, s.created_at AS saved_at
            FROM saved_prompts AS s
            JOIN prompt_history AS h ON h.id = s.history_id
            ORDER BY s.id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        return [dict(row) for row in rows]

    def close(self):
        self._connection.close()