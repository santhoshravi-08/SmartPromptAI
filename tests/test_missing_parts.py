import unittest

from src.optimization.missing_parts import find_missing_parts


class TestFindMissingParts(unittest.TestCase):

    def test_complete_prompt_has_nothing_missing(self):
        prompt = (
            "Act as a Python instructor. "
            "Explain Python functions for beginners "
            "under 500 words and present the answer "
            "in bullet points."
        )
        self.assertEqual(find_missing_parts(prompt), [])

    def test_simple_prompt_misses_four_parts(self):
        self.assertEqual(
            find_missing_parts("Explain recursion"),
            ["role", "context", "constraints", "output_format"],
        )

    def test_unrelated_text_misses_everything(self):
        self.assertEqual(
            find_missing_parts("Hello there"),
            ["role", "task", "context", "constraints", "output_format"],
        )

    def test_role_is_detected(self):
        self.assertEqual(
            find_missing_parts("Act as a chef. Hello there"),
            ["task", "context", "constraints", "output_format"],
        )

    def test_constraint_is_detected(self):
        self.assertEqual(
            find_missing_parts("Explain recursion under 100 words"),
            ["role", "context", "output_format"],
        )

    def test_output_format_is_detected(self):
        self.assertEqual(
            find_missing_parts("Explain recursion as a table"),
            ["role", "context", "constraints"],
        )

    def test_audience_is_detected(self):
        self.assertEqual(
            find_missing_parts("Explain recursion for students"),
            ["role", "constraints", "output_format"],
        )

    def test_returns_a_list(self):
        self.assertIsInstance(find_missing_parts("Explain recursion"), list)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            find_missing_parts(123)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            find_missing_parts("")

    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            find_missing_parts("   ")


if __name__ == "__main__":
    unittest.main()