import unittest

from src.recommendation.prompt_recommender import recommend_prompts
from src.recommendation.prompt_templates import PROMPT_TEMPLATES


class TestPromptTemplates(unittest.TestCase):

    def test_general_category_exists(self):
        self.assertIn("General", PROMPT_TEMPLATES)

    def test_every_category_has_templates(self):
        for category, templates in PROMPT_TEMPLATES.items():
            self.assertIsInstance(templates, list)
            self.assertGreater(len(templates), 0, category)

    def test_all_templates_are_non_empty_strings(self):
        for category, templates in PROMPT_TEMPLATES.items():
            for template in templates:
                self.assertIsInstance(template, str)
                self.assertTrue(template.strip(), category)


class TestRecommendPrompts(unittest.TestCase):

    def test_default_limit_returns_two(self):
        result = recommend_prompts("Programming & Coding")
        self.assertEqual(len(result), 2)

    def test_limit_one_returns_one(self):
        result = recommend_prompts("Research", limit=1)
        self.assertEqual(len(result), 1)
        
    def test_limit_larger_than_available_returns_all(self):
        result = recommend_prompts("Research", limit=10)
        self.assertEqual(len(result), len(PROMPT_TEMPLATES["Research"]))

    def test_returns_correct_category_templates(self):
        result = recommend_prompts("Career Development")
        self.assertEqual(result, PROMPT_TEMPLATES["Career Development"][:2])

    def test_unknown_category_falls_back_to_general(self):
        result = recommend_prompts("Cooking")
        self.assertEqual(result, PROMPT_TEMPLATES["General"])

    def test_general_category_returns_single_template(self):
        result = recommend_prompts("General", limit=2)
        self.assertEqual(len(result), 1)

    def test_result_is_a_copy(self):
        result = recommend_prompts("Research")
        result.append("extra")
        self.assertNotIn("extra", PROMPT_TEMPLATES["Research"])

    def test_non_string_category_raises_type_error(self):
        with self.assertRaises(TypeError):
            recommend_prompts(123)

    def test_non_integer_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            recommend_prompts("Research", limit="2")

    def test_boolean_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            recommend_prompts("Research", limit=True)

    def test_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            recommend_prompts("Research", limit=0)

    def test_negative_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            recommend_prompts("Research", limit=-1)


if __name__ == "__main__":
    unittest.main()