import os
import sqlite3
import tempfile
import unittest

from src.database.history import PromptHistory
from src.optimization.improver import improve_prompt

STUDENT = "Explain photosynthesis to me so I can study for my biology exam"


class TestSessionIsolation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "shared.db")

        self.alice = PromptHistory(self.path, "alice")
        self.bob = PromptHistory(self.path, "bob")
        self.alice_id = self.alice.save_result(improve_prompt(STUDENT))

    def tearDown(self):
        self.alice.close()
        self.bob.close()
        self.tmp.cleanup()

    def test_each_session_sees_only_its_own_entries(self):
        self.assertEqual(len(self.alice.get_recent()), 1)
        self.assertEqual(self.bob.get_recent(), [])

    def test_other_session_cannot_delete_entry(self):
        self.assertFalse(self.bob.delete_entry(self.alice_id))
        self.assertTrue(self.alice.entry_exists(self.alice_id))

    def test_other_session_cannot_see_entry_exists(self):
        self.assertFalse(self.bob.entry_exists(self.alice_id))

    def test_other_session_cannot_rate_entry(self):
        with self.assertRaises(ValueError):
            self.bob.save_feedback(self.alice_id, 1)
        self.assertIsNone(self.alice.get_feedback(self.alice_id))

    def test_other_session_cannot_read_feedback(self):
        self.alice.save_feedback(self.alice_id, 1)
        self.assertEqual(self.alice.get_feedback(self.alice_id), 1)
        self.assertIsNone(self.bob.get_feedback(self.alice_id))

    def test_other_session_cannot_save_entry(self):
        with self.assertRaises(ValueError):
            self.bob.save_prompt(self.alice_id)
        self.assertFalse(self.alice.is_saved(self.alice_id))

    def test_other_session_cannot_see_saved_mark(self):
        self.alice.save_prompt(self.alice_id)
        self.assertTrue(self.alice.is_saved(self.alice_id))
        self.assertFalse(self.bob.is_saved(self.alice_id))

    def test_other_session_cannot_unsave_entry(self):
        self.alice.save_prompt(self.alice_id)
        self.assertFalse(self.bob.unsave_prompt(self.alice_id))
        self.assertTrue(self.alice.is_saved(self.alice_id))

    def test_other_session_saved_list_is_empty(self):
        self.alice.save_prompt(self.alice_id)
        self.assertEqual(len(self.alice.get_saved()), 1)
        self.assertEqual(self.bob.get_saved(), [])

    def test_same_session_sees_data_after_reopening(self):
        again = PromptHistory(self.path, "alice")
        try:
            self.assertEqual(len(again.get_recent()), 1)
        finally:
            again.close()

    def test_default_session_is_separate(self):
        default = PromptHistory(self.path)
        try:
            self.assertEqual(default.get_recent(), [])
        finally:
            default.close()

    def test_non_string_session_id_raises_type_error(self):
        for bad in (123, None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    PromptHistory(":memory:", bad)

    def test_old_database_is_upgraded_and_old_rows_kept(self):
        old_path = os.path.join(self.tmp.name, "old.db")

        # A database made before sessions existed: no session_id column.
        raw = sqlite3.connect(old_path)
        raw.execute(
            """
            CREATE TABLE prompt_history (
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
        raw.execute(
            "INSERT INTO prompt_history (created_at, original_prompt, "
            "optimized_prompt, category, score_before, score_after) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("2026-01-01T00:00:00+00:00", "old prompt", "old optimized",
             "General", 4, 40),
        )
        raw.commit()
        raw.close()

        new_user = PromptHistory(old_path, "alice")
        legacy = PromptHistory(old_path)
        try:
            self.assertEqual(new_user.get_recent(), [])
            rows = legacy.get_recent()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["original_prompt"], "old prompt")
        finally:
            new_user.close()
            legacy.close()


if __name__ == "__main__":
    unittest.main()