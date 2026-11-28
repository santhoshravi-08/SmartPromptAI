import unittest

from src.recommendation.prompt_recommender import recommend_for_prompt
from src.recommendation.prompt_templates import PROMPT_TEMPLATES

PROG = "Programming & Coding"
BUSINESS = "Business & Marketing"
EDUCATION = "Education & Learning"


class TestRecommendForPrompt(unittest.TestCase):

    def test_tie_uses_first_two_categories_in_definition_order(self):
        # Matches Programming, Business and Writing (1 point each).
        # Only the first two in definition order are used.
        result = recommend_for_prompt("Write Python code to analyze sales data")
        self.assertEqual(
            result,
            [
                {"category": PROG, "template": PROMPT_TEMPLATES[PROG][0]},
                {"category": BUSINESS, "template": PROMPT_TEMPLATES[BUSINESS][0]},
                {"category": PROG, "template": PROMPT_TEMPLATES[PROG][1]},
            ],
        )

    def test_higher_score_category_comes_first(self):
        result = recommend_for_prompt(
            "Teach me python programming and debug a function"
        )
        self.assertEqual(
            [item["category"] for item in result],
            [PROG, EDUCATION, PROG],
        )

    def test_limit_one_returns_top_category_first_template(self):
        result = recommend_for_prompt("Debug my Python function", limit=1)
        self.assertEqual(
            result,
            [{"category": PROG, "template": PROMPT_TEMPLATES[PROG][0]}],
        )

    def test_single_matching_category_returns_its_templates(self):
        result = recommend_for_prompt("Debug my Python function", limit=3)
        self.assertEqual(
            [item["template"] for item in result],
            PROMPT_TEMPLATES[PROG][:3],
        )

    def test_large_limit_returns_only_available_templates(self):
        result = recommend_for_prompt(
            "Write Python code to analyze sales data", limit=10
        )
        self.assertEqual(
            len(result),
            len(PROMPT_TEMPLATES[PROG]) + len(PROMPT_TEMPLATES[BUSINESS]),
        )

    def test_no_match_falls_back_to_general(self):
        result = recommend_for_prompt("Hello there")
        self.assertEqual(
            result,
            [{"category": "General", "template": PROMPT_TEMPLATES["General"][0]}],
        )

    def test_each_result_has_category_and_template(self):
        result = recommend_for_prompt("Debug my Python function")
        for item in result:
            self.assertEqual(set(item), {"category", "template"})

    def test_non_string_prompt_raises_type_error(self):
        with self.assertRaises(TypeError):
            recommend_for_prompt(123)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            recommend_for_prompt("")

    def test_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            recommend_for_prompt("Debug my Python function", limit=0)

    def test_non_integer_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            recommend_for_prompt("Debug my Python function", limit="3")

    def test_boolean_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            recommend_for_prompt("Debug my Python function", limit=True)


if __name__ == "__main__":
    unittest.main()