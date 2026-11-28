
import unittest

from src.preprocessing.pipeline import process_prompt


class TestPipeline(unittest.TestCase):

    def test_process_prompt(self):
        prompt = (
            "Act as a Python instructor. "
            "Explain Python functions for beginners "
            "under 500 words and present the answer "
            "in bullet points."
        )

        result = process_prompt(prompt)

        self.assertEqual(result["original_prompt"], prompt)
        self.assertEqual(result["cleaned_prompt"], prompt)
        self.assertEqual(result["analysis"]["role"], "Python instructor")
        self.assertIsNotNone(result["analysis"]["task"])
        self.assertEqual(result["analysis"]["context"], "beginners")
        self.assertTrue(result["analysis"]["constraints"])
        self.assertIn("bullet points", result["analysis"]["output_format"])

    def test_empty_prompt(self):
        with self.assertRaises(ValueError):
            process_prompt("")

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            process_prompt(123)


if __name__ == "__main__":
    unittest.main()
