
import unittest

from src.preprocessing.prompt_validator import validate_prompt


class TestPromptValidator(unittest.TestCase):

    def test_valid_prompt(self):
        result = validate_prompt("Learn Python")
        self.assertTrue(result)

    def test_empty_prompt(self):
        with self.assertRaises(ValueError):
            validate_prompt("")

    def test_whitespace_prompt(self):
        with self.assertRaises(ValueError):
            validate_prompt("     ")

    def test_invalid_number(self):
        with self.assertRaises(TypeError):
            validate_prompt(12345)

    def test_none_input(self):
        with self.assertRaises(TypeError):
            validate_prompt(None)

    def test_maximum_length(self):
        prompt = "A" * 10000
        self.assertTrue(validate_prompt(prompt))

    def test_exceeds_maximum_length(self):
        prompt = "A" * 10001

        with self.assertRaises(ValueError):
            validate_prompt(prompt)


if __name__ == "__main__":
    unittest.main()
