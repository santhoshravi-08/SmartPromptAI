import os
import tempfile
import unittest

from src.database.history import PromptHistory
from src.optimization.improver import improve_prompt

STUDENT = "Explain photosynthesis to me so I can study for my biology exam"
DEVELOPER = "Write a Python function to reverse a string"


class TestPromptHistory(unittest.TestCase):

    def setUp(self):
        self.history = PromptHistory(":memory:")

    def tearDown(self):
        self.history.close()

    def test_starts_empty(self):
        self.assertEqual(self.history.get_recent(), [])

    def test_save_returns_row_id(self):
        row_id = self.history.save_result(improve_prompt(STUDENT))
        self.assertEqual(row_id, 1)

    def test_saved_row_has_expected_values(self):
        result = improve_prompt(STUDENT)
        self.history.save_result(result)
        row = self.history.get_recent()[0]

        self.assertEqual(row["original_prompt"], STUDENT)
        self.assertEqual(
            row["optimized_prompt"],
            result["optimization"]["optimized_prompt"],
        )
        self.assertEqual(row["category"], "Education & Learning")
        self.assertEqual(row["score_before"], 50)
        self.assertEqual(row["score_after"], 75)
        self.assertTrue(row["created_at"])

    def test_newest_entry_comes_first(self):
        self.history.save_result(improve_prompt(STUDENT))
        self.history.save_result(improve_prompt(DEVELOPER))
        rows = self.history.get_recent()
        self.assertEqual(rows[0]["original_prompt"], DEVELOPER)
        self.assertEqual(rows[1]["original_prompt"], STUDENT)

    def test_limit_is_respected(self):
        for _ in range(3):
            self.history.save_result(improve_prompt(STUDENT))
        self.assertEqual(len(self.history.get_recent(limit=2)), 2)

    def test_delete_removes_entry(self):
        row_id = self.history.save_result(improve_prompt(STUDENT))
        self.assertTrue(self.history.delete_entry(row_id))
        self.assertEqual(self.history.get_recent(), [])

    def test_delete_unknown_id_returns_false(self):
        self.assertFalse(self.history.delete_entry(999))

    def test_sql_injection_text_is_stored_as_plain_text(self):
        nasty = "Explain this'); DROP TABLE prompt_history; --"
        self.history.save_result(improve_prompt(nasty))
        rows = self.history.get_recent()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["original_prompt"], nasty)

    def test_data_persists_in_a_file(self):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "test.db")

        first = PromptHistory(path)
        first.save_result(improve_prompt(STUDENT))
        first.close()

        second = PromptHistory(path)
        rows = second.get_recent()
        second.close()

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["original_prompt"], STUDENT)

    def test_save_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.history.save_result("not a dict")

    def test_save_incomplete_result_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.history.save_result({"category": "General"})

    def test_bad_limit_raises_errors(self):
        with self.assertRaises(TypeError):
            self.history.get_recent(limit="5")
        with self.assertRaises(TypeError):
            self.history.get_recent(limit=True)
        with self.assertRaises(ValueError):
            self.history.get_recent(limit=0)

    def test_bad_entry_id_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.history.delete_entry("1")

    def test_bad_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            PromptHistory("")
        with self.assertRaises(ValueError):
            PromptHistory(None)


if __name__ == "__main__":
    unittest.main()