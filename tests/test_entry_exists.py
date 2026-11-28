import unittest

from src.database.history import PromptHistory
from src.optimization.improver import improve_prompt

STUDENT = "Explain photosynthesis to me so I can study for my biology exam"


class TestEntryExists(unittest.TestCase):

    def setUp(self):
        self.history = PromptHistory(":memory:")
        self.entry_id = self.history.save_result(improve_prompt(STUDENT))

    def tearDown(self):
        self.history.close()

    def test_saved_entry_exists(self):
        self.assertTrue(self.history.entry_exists(self.entry_id))

    def test_unknown_entry_does_not_exist(self):
        self.assertFalse(self.history.entry_exists(999))

    def test_deleted_entry_does_not_exist(self):
        self.history.delete_entry(self.entry_id)
        self.assertFalse(self.history.entry_exists(self.entry_id))

    def test_bad_id_raises_type_error(self):
        for bad in ("1", True, None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    self.history.entry_exists(bad)


if __name__ == "__main__":
    unittest.main()