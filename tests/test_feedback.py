import unittest

from src.database.history import PromptHistory
from src.optimization.improver import improve_prompt

STUDENT = "Explain photosynthesis to me so I can study for my biology exam"
DEVELOPER = "Write a Python function to reverse a string"


class TestFeedback(unittest.TestCase):

    def setUp(self):
        self.history = PromptHistory(":memory:")
        self.first = self.history.save_result(improve_prompt(STUDENT))
        self.second = self.history.save_result(improve_prompt(DEVELOPER))

    def tearDown(self):
        self.history.close()

    def feedback_row_count(self):
        return self.history._connection.execute(
            "SELECT COUNT(*) FROM feedback"
        ).fetchone()[0]

    def test_no_feedback_returns_none(self):
        self.assertIsNone(self.history.get_feedback(self.first))

    def test_helpful_rating_is_saved(self):
        self.history.save_feedback(self.first, 1)
        self.assertEqual(self.history.get_feedback(self.first), 1)

    def test_not_helpful_rating_is_saved(self):
        self.history.save_feedback(self.first, 0)
        self.assertEqual(self.history.get_feedback(self.first), 0)

    def test_new_rating_replaces_old_one(self):
        self.history.save_feedback(self.first, 1)
        self.history.save_feedback(self.first, 0)
        self.assertEqual(self.history.get_feedback(self.first), 0)

    def test_only_one_row_per_entry(self):
        self.history.save_feedback(self.first, 1)
        self.history.save_feedback(self.first, 0)
        self.assertEqual(self.feedback_row_count(), 1)

    def test_unknown_entry_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.history.save_feedback(999, 1)

    def test_invalid_rating_number_raises_value_error(self):
        for rating in (2, -1):
            with self.subTest(rating=rating):
                with self.assertRaises(ValueError):
                    self.history.save_feedback(self.first, rating)

    def test_non_integer_rating_raises_type_error(self):
        for rating in ("1", True, None, 1.0):
            with self.subTest(rating=rating):
                with self.assertRaises(TypeError):
                    self.history.save_feedback(self.first, rating)

    def test_bad_history_id_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.history.save_feedback("1", 1)
        with self.assertRaises(TypeError):
            self.history.get_feedback(True)

    def test_deleting_entry_removes_its_feedback(self):
        self.history.save_feedback(self.first, 1)
        self.history.delete_entry(self.first)
        self.assertEqual(self.feedback_row_count(), 0)

    def test_other_entries_feedback_is_kept(self):
        self.history.save_feedback(self.first, 1)
        self.history.save_feedback(self.second, 0)
        self.history.delete_entry(self.first)
        self.assertEqual(self.history.get_feedback(self.second), 0)


if __name__ == "__main__":
    unittest.main()