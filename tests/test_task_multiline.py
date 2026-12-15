import unittest

from src.preprocessing.prompt_analyzer import extract_task


class TestTaskAcrossLines(unittest.TestCase):

    def test_task_is_found_when_the_line_ends_without_punctuation(self):
        self.assertEqual(
            extract_task("Explain recursion\nin detail"),
            "Explain recursion",
        )

    def test_single_line_behavior_is_unchanged(self):
        self.assertEqual(
            extract_task("Explain recursion for beginners"),
            "Explain recursion",
        )


if __name__ == "__main__":
    unittest.main()
