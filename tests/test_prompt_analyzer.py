
import unittest

from src.preprocessing.prompt_analyzer import (
    extract_role,
    extract_task,
    extract_context,
    extract_constraints,
    extract_output_format,
    analyze_prompt
)

class TestPromptAnalyzer(unittest.TestCase):

    def test_role_detection(self):
        result = extract_role("Act as a Python instructor.")
        self.assertEqual(result, "Python instructor")

    def test_task_detection(self):
        result = extract_task("Explain Python functions.")
        self.assertEqual(result, "Explain Python functions")

    def test_context_detection(self):
        result = extract_context(
            "Explain Python for beginners."
        )
        self.assertEqual(result, "beginners")

    def test_constraint_detection(self):
        result = extract_constraints(
            "Explain Python under 500 words."
        )
        self.assertEqual(result, ["under 500 words"])
    def test_output_format_detection(self):
        result = extract_output_format(
            "Explain Python in bullet points."
        )
        self.assertEqual(result, ["bullet points"])

    def test_complete_prompt_analysis(self):
        prompt = (
            "Act as a Python instructor. "
            "Explain Python functions for beginners "
            "under 500 words and present the answer "
            "in bullet points."
        )

        result = analyze_prompt(prompt)

        self.assertEqual(result["role"], "Python instructor")
        self.assertEqual(result["context"], "beginners")
        self.assertEqual(result["constraints"], ["under 500 words"])
        self.assertEqual(result["output_format"], ["bullet points"])
        self.assertIsNotNone(result["task"])
        
    def test_missing_task(self):
        self.assertIsNone(extract_task("Python programming is useful."))
        
    def test_missing_role(self):
        self.assertIsNone(extract_role("Explain Python programming."))
        
    def test_missing_context(self):
        self.assertIsNone(extract_context("Explain Python programming."))        