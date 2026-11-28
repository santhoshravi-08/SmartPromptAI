import unittest

from src.recommendation.category_classifier import (
    classify_prompt,
    classify_prompt_ranked,
    score_categories,
)
from src.recommendation.prompt_categories import PROMPT_CATEGORIES


class TestScoreCategories(unittest.TestCase):

    def test_includes_every_category(self):
        scores = score_categories("Hello there")
        self.assertEqual(set(scores), set(PROMPT_CATEGORIES))

    def test_scores_count_matching_keywords(self):
        scores = score_categories("Debug my Python function and algorithm")
        self.assertEqual(scores["Programming & Coding"], 4)
        self.assertEqual(scores["Research"], 0)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            score_categories(123)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            score_categories("")


class TestClassifyPromptRanked(unittest.TestCase):

    def test_single_match(self):
        result = classify_prompt_ranked("Debug my Python function and algorithm")
        self.assertEqual(result, [("Programming & Coding", 4)])

    def test_results_ordered_by_score(self):
        result = classify_prompt_ranked(
            "Teach me python programming and debug a function"
        )
        self.assertEqual(
            result,
            [("Programming & Coding", 4), ("Education & Learning", 1)],
        )

    def test_ties_keep_category_definition_order(self):
        result = classify_prompt_ranked("Write Python code to analyze sales data")
        self.assertEqual(
            result,
            [
                ("Programming & Coding", 1),
                ("Business & Marketing", 1),
                ("Writing & Communication", 1),
            ],
        )

    def test_no_match_returns_empty_list(self):
        self.assertEqual(classify_prompt_ranked("Hello there"), [])

    def test_matching_is_case_insensitive(self):
        result = classify_prompt_ranked("PYTHON")
        self.assertEqual(result, [("Programming & Coding", 1)])

    def test_matches_whole_words_only(self):
        # "java" must not match inside "javascript"
        self.assertEqual(classify_prompt_ranked("I like javascript"), [])

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            classify_prompt_ranked(None)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            classify_prompt_ranked("")

    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            classify_prompt_ranked("   ")


class TestClassifyPromptStillWorks(unittest.TestCase):

    def test_three_way_tie_still_returns_general(self):
        result = classify_prompt("Write Python code to analyze sales data")
        self.assertEqual(result, "General")


if __name__ == "__main__":
    unittest.main()