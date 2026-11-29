import unittest

from src.optimization.improver import improve_prompt
from src.preprocessing.prompt_validator import MAX_PROMPT_LENGTH


class TestInputLimit(unittest.TestCase):

    def test_prompt_at_the_limit_is_accepted(self):
        prompt = "a " * (MAX_PROMPT_LENGTH // 2)
        self.assertEqual(len(prompt), MAX_PROMPT_LENGTH)
        result = improve_prompt(prompt)
        self.assertIn("optimization", result)

    def test_prompt_one_over_the_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            improve_prompt("a" * (MAX_PROMPT_LENGTH + 1))

    def test_very_long_prompt_is_rejected(self):
        with self.assertRaises(ValueError):
            improve_prompt("a " * 6000)

    def test_error_message_mentions_the_limit(self):
        with self.assertRaises(ValueError) as context:
            improve_prompt("a" * (MAX_PROMPT_LENGTH + 1))
        self.assertIn(str(MAX_PROMPT_LENGTH), str(context.exception))


if __name__ == "__main__":
    unittest.main()