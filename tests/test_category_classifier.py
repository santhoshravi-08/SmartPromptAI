
import unittest

from src.recommendation.category_classifier import classify_prompt


class TestCategoryClassifier(unittest.TestCase):

    def test_education_category(self):
        result = classify_prompt(
            "Explain photosynthesis for beginners."
        )
        self.assertEqual(result, "Education & Learning")

    def test_programming_category(self):
        result = classify_prompt(
            "Write a Python function to sort a list."
        )
        self.assertEqual(result, "Programming & Coding")

    def test_writing_category(self):
        result = classify_prompt(
            "Write a professional report."
        )
        self.assertEqual(result, "Writing & Communication")

    def test_general_category(self):
        result = classify_prompt(
            "Tell me something interesting."
        )
        self.assertEqual(result, "General")

    def test_empty_prompt(self):
        with self.assertRaises(ValueError):
            classify_prompt("")

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            classify_prompt(123)


if __name__ == "__main__":
    unittest.main()
