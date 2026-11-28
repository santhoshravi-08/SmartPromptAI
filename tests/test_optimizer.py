import unittest

from src.optimization.optimizer import (
    FORMAT_LINE,
    ROLE_LINE,
    optimize_prompt,
)

COMPLETE_PROMPT = (
    "Act as a Python instructor. "
    "Explain Python functions for beginners "
    "under 500 words and present the answer "
    "in bullet points."
)


class TestOptimizePrompt(unittest.TestCase):

    def test_simple_prompt_gets_role_and_format(self):
        result = optimize_prompt("Explain recursion")
        self.assertEqual(
            result["optimized_prompt"],
            "Act as a helpful expert. Explain recursion. "
            "Present the answer as bullet points.",
        )

    def test_simple_prompt_reports_additions(self):
        result = optimize_prompt("Explain recursion")
        self.assertEqual(
            result["additions"],
            [
                {"part": "role", "text": ROLE_LINE},
                {"part": "output_format", "text": FORMAT_LINE},
            ],
        )

    def test_complete_prompt_is_unchanged(self):
        result = optimize_prompt(COMPLETE_PROMPT)
        self.assertEqual(result["optimized_prompt"], COMPLETE_PROMPT)
        self.assertEqual(result["additions"], [])
        self.assertEqual(result["still_missing"], [])

    def test_existing_role_is_kept(self):
        result = optimize_prompt("Act as a chef. Explain recursion")
        self.assertEqual(
            result["optimized_prompt"],
            "Act as a chef. Explain recursion. "
            "Present the answer as bullet points.",
        )

    def test_existing_format_is_kept(self):
        result = optimize_prompt("Explain recursion as a table")
        self.assertEqual(
            result["optimized_prompt"],
            "Act as a helpful expert. Explain recursion as a table",
        )

    def test_terminal_period_is_not_doubled(self):
        result = optimize_prompt("Explain recursion.")
        self.assertEqual(
            result["optimized_prompt"],
            "Act as a helpful expert. Explain recursion. "
            "Present the answer as bullet points.",
        )

    def test_original_prompt_is_returned_untouched(self):
        result = optimize_prompt("  Explain recursion  ")
        self.assertEqual(result["original_prompt"], "  Explain recursion  ")
        self.assertEqual(
            result["optimized_prompt"],
            "Act as a helpful expert. Explain recursion. "
            "Present the answer as bullet points.",
        )

    def test_users_words_are_preserved(self):
        prompt = "Explain recursion under 100 words"
        result = optimize_prompt(prompt)
        self.assertIn(prompt, result["optimized_prompt"])

    def test_optimizing_twice_adds_nothing_more(self):
        first = optimize_prompt("Explain recursion")
        second = optimize_prompt(first["optimized_prompt"])
        self.assertEqual(second["additions"], [])
        self.assertEqual(
            second["optimized_prompt"], first["optimized_prompt"]
        )

    def test_still_missing_lists_parts_needing_the_user(self):
        result = optimize_prompt("Explain recursion")
        self.assertEqual(result["still_missing"], ["context", "constraints"])

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            optimize_prompt(123)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            optimize_prompt("")

    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            optimize_prompt("   ")


if __name__ == "__main__":
    unittest.main()