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

    def close(self):
        self._connection.close()