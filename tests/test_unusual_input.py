import time
import unittest

from src.database.history import PromptHistory
from src.optimization.improver import improve_prompt

EXPECTED_KEYS = {
    "category",
    "optimization",
    "suggestions",
    "recommended_templates",
    "evaluation",
}

# Prompts used by the storage round-trip test as well.
ODD_PROMPTS = [
    "Explain recursion 😀🚀 for beginners",
    "வணக்கம், photosynthesis பற்றி விளக்கவும்",
    "कृपया पायथन के बारे में समझाइए",
    "请解释光合作用",
    "Explain this'); DROP TABLE prompt_history; --",
    "' OR '1'='1",
    "<script>alert(1)</script> Explain recursion",
    "Explain recursion\nfor beginners\n\tunder 100 words",
    "?!?!",
    "...",
    "a" * 5000,
    "Explain recursion\x00for beginners",
]


class TestUnusualInput(unittest.TestCase):

    def check(self, prompt):
        """Run a prompt through improve_prompt and check the basics."""
        result = improve_prompt(prompt)

        self.assertEqual(set(result), EXPECTED_KEYS)

        # The user's words must survive untouched.
        self.assertIn(
            prompt.strip(), result["optimization"]["optimized_prompt"]
        )

        evaluation = result["evaluation"]
        for part in ("before", "after"):
            self.assertTrue(0 <= evaluation[part]["overall_score"] <= 100)

        return result

    def test_emoji_prompt(self):
        self.check("Explain recursion 😀🚀 for beginners")

    def test_non_english_prompts(self):
        for prompt in (
            "வணக்கம், photosynthesis பற்றி விளக்கவும்",
            "कृपया पायथन के बारे में समझाइए",
            "请解释光合作用",
        ):
            with self.subTest(prompt=prompt):
                self.check(prompt)

    def test_long_single_word_is_handled_quickly(self):
        start = time.perf_counter()
        self.check("a" * 5000)
        self.assertLess(time.perf_counter() - start, 5)

    def test_quotes_and_sql_like_text(self):
        for prompt in (
            "Explain this'); DROP TABLE prompt_history; --",
            "' OR '1'='1",
            "<script>alert(1)</script> Explain recursion",
        ):
            with self.subTest(prompt=prompt):
                self.check(prompt)

    def test_newlines_and_tabs(self):
        self.check("Explain recursion\nfor beginners\n\tunder 100 words")

    def test_punctuation_only(self):
        for prompt in ("?!?!", "..."):
            with self.subTest(prompt=prompt):
                self.check(prompt)

    def test_null_character(self):
        self.check("Explain recursion\x00for beginners")

    def test_many_repeated_verbs_with_a_newline_finish_quickly(self):
        # Many task words followed by a newline is a hard case for
        # the task regular expression.
        prompt = "Explain " * 1200 + "\ndone"
        start = time.perf_counter()
        self.check(prompt)
        self.assertLess(time.perf_counter() - start, 1)

    def test_odd_prompts_can_be_saved_and_read_back(self):
        history = PromptHistory(":memory:")
        try:
            for prompt in ODD_PROMPTS:
                with self.subTest(prompt=prompt[:30]):
                    entry_id = history.save_result(improve_prompt(prompt))
                    row = history.get_recent(1)[0]
                    self.assertEqual(row["id"], entry_id)
                    self.assertEqual(row["original_prompt"], prompt)
        finally:
            history.close()


if __name__ == "__main__":
    unittest.main()