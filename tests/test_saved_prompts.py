import unittest

from src.database.history import PromptHistory
from src.optimization.improver import improve_prompt

STUDENT = "Explain photosynthesis to me so I can study for my biology exam"
DEVELOPER = "Write a Python function to reverse a string"


class TestSavedPrompts(unittest.TestCase):

    def setUp(self):
        self.history = PromptHistory(":memory:")
        self.first = self.history.save_result(improve_prompt(STUDENT))
        self.second = self.history.save_result(improve_prompt(DEVELOPER))

    def tearDown(self):
        self.history.close()

    def test_not_saved_by_default(self):
        self.assertFalse(self.history.is_saved(self.first))

    def test_save_marks_entry_as_saved(self):
        self.history.save_prompt(self.first)
        self.assertTrue(self.history.is_saved(self.first))

    def test_saving_twice_keeps_one_row(self):
        self.history.save_prompt(self.first)
        self.history.save_prompt(self.first)
        self.assertEqual(len(self.history.get_saved()), 1)

    def test_unsave_removes_the_mark(self):
        self.history.save_prompt(self.first)
        self.assertTrue(self.history.unsave_prompt(self.first))
        self.assertFalse(self.history.is_saved(self.first))

    def test_unsave_when_not_saved_returns_false(self):
        self.assertFalse(self.history.unsave_prompt(self.first))

    def test_save_unknown_entry_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.history.save_prompt(999)

    def test_bad_id_raises_type_error(self):
        for bad in ("1", True, None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    self.history.save_prompt(bad)
                with self.assertRaises(TypeError):
                    self.history.unsave_prompt(bad)
                with self.assertRaises(TypeError):
                    self.history.is_saved(bad)

    def test_get_saved_returns_most_recently_saved_first(self):
        self.history.save_prompt(self.first)
        self.history.save_prompt(self.second)
        ids = [row["id"] for row in self.history.get_saved()]
        self.assertEqual(ids, [self.second, self.first])

    def test_get_saved_limit_is_respected(self):
        self.history.save_prompt(self.first)
        self.history.save_prompt(self.second)
        self.assertEqual(len(self.history.get_saved(limit=1)), 1)

    def test_get_saved_includes_prompt_fields(self):
        self.history.save_prompt(self.first)
        row = self.history.get_saved()[0]
        self.assertEqual(row["original_prompt"], STUDENT)
        self.assertEqual(row["category"], "Education & Learning")
        self.assertTrue(row["optimized_prompt"])
        self.assertTrue(row["saved_at"])

    def test_get_saved_is_empty_by_default(self):
        self.assertEqual(self.history.get_saved(), [])

    def test_bad_limit_type_raises_type_error(self):
        for bad in ("5", True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    self.history.get_saved(limit=bad)

    def test_bad_limit_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.history.get_saved(limit=0)

    def test_deleting_entry_removes_its_saved_mark(self):
        self.history.save_prompt(self.first)
        self.history.delete_entry(self.first)
        self.assertEqual(self.history.get_saved(), [])

    def test_unsaving_keeps_the_history_entry(self):
        self.history.save_prompt(self.first)
        self.history.unsave_prompt(self.first)
        self.assertTrue(self.history.entry_exists(self.first))


if __name__ == "__main__":
    unittest.main()