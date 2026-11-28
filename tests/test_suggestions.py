import unittest

from src.optimization.suggestions import (
    SUGGESTION_TEXT,
    suggest_improvements,
)


def parts_of(result):
    return [item["part"] for item in result]


class TestSuggestionText(unittest.TestCase):

    def test_every_part_has_a_suggestion(self):
        expected = {"role", "task", "context", "constraints", "output_format"}
        self.assertEqual(set(SUGGESTION_TEXT), expected)

    def test_suggestions_are_non_empty_strings(self):
        for part, text in SUGGESTION_TEXT.items():
            self.assertIsInstance(text, str)
            self.assertTrue(text.strip(), part)


class TestSuggestImprovements(unittest.TestCase):

    def test_complete_prompt_returns_empty_list(self):
        prompt = (
            "Act as a Python instructor. "
            "Explain Python functions for beginners "
            "under 500 words and present the answer "
            "in bullet points."
        )
        self.assertEqual(suggest_improvements(prompt), [])

    def test_one_suggestion_per_missing_part(self):
        result = suggest_improvements("Explain recursion")
        self.assertEqual(
            parts_of(result),
            ["role", "context", "constraints", "output_format"],
        )

    def test_unrelated_text_gets_all_five_suggestions(self):
        result = suggest_improvements("Hello there")
        self.assertEqual(
            parts_of(result),
            ["role", "task", "context", "constraints", "output_format"],
        )

    def test_suggestion_text_matches_the_dictionary(self):
        result = suggest_improvements("Explain recursion")
        for item in result:
            self.assertEqual(item["suggestion"], SUGGESTION_TEXT[item["part"]])

    def test_each_item_has_part_and_suggestion(self):
        for item in suggest_improvements("Explain recursion"):
            self.assertEqual(set(item), {"part", "suggestion"})

    def test_present_parts_are_not_suggested(self):
        result = suggest_improvements("Act as a chef. Hello there")
        self.assertNotIn("role", parts_of(result))

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            suggest_improvements(123)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            suggest_improvements("")

    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            suggest_improvements("   ")


if __name__ == "__main__":
    unittest.main()