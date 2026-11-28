import unittest

from src.evaluation.prompt_evaluator import WEIGHTS, evaluate_prompt
from src.optimization.optimizer import optimize_prompt

COMPLETE = (
    "Act as a Python instructor. "
    "Explain Python functions for beginners "
    "under 500 words and present the answer "
    "in bullet points."
)
STUDENT = "Explain photosynthesis to me so I can study for my biology exam"


class TestEvaluatePrompt(unittest.TestCase):

    def test_result_has_expected_keys(self):
        result = evaluate_prompt("Explain recursion")
        self.assertEqual(
            set(result), {"overall_score", "criteria", "weaknesses"}
        )

    def test_complete_prompt_scores_high(self):
        result = evaluate_prompt(COMPLETE)
        self.assertGreaterEqual(result["overall_score"], 90)
        self.assertEqual(result["weaknesses"], [])

    def test_simple_prompt_criteria_scores(self):
        result = evaluate_prompt("Explain recursion")
        self.assertEqual(
            result["criteria"],
            {
                "task_specificity": 60,
                "context_completeness": 0,
                "constraints": 0,
                "output_format": 0,
                "clarity": 20,
            },
        )

    def test_simple_prompt_overall_score(self):
        self.assertEqual(evaluate_prompt("Explain recursion")["overall_score"], 22)

    def test_simple_prompt_weaknesses_in_fixed_order(self):
        result = evaluate_prompt("Explain recursion")
        self.assertEqual(
            [item["criterion"] for item in result["weaknesses"]],
            ["context_completeness", "constraints", "output_format", "clarity"],
        )

    def test_unrelated_text_scores_very_low(self):
        self.assertEqual(evaluate_prompt("Hello there")["overall_score"], 4)

    def test_each_weakness_has_a_suggestion(self):
        for item in evaluate_prompt("Hello there")["weaknesses"]:
            self.assertEqual(set(item), {"criterion", "score", "suggestion"})
            self.assertTrue(item["suggestion"].strip())

    def test_optimized_prompt_scores_higher(self):
        original = evaluate_prompt(STUDENT)["overall_score"]
        optimized_text = optimize_prompt(STUDENT)["optimized_prompt"]
        improved = evaluate_prompt(optimized_text)["overall_score"]
        self.assertGreater(improved, original)

    def test_scores_stay_between_0_and_100(self):
        for prompt in ["Help", "Hello there", STUDENT, COMPLETE, "word " * 300]:
            with self.subTest(prompt=prompt[:20]):
                result = evaluate_prompt(prompt)
                self.assertTrue(0 <= result["overall_score"] <= 100)
                for score in result["criteria"].values():
                    self.assertTrue(0 <= score <= 100)

    def test_weights_add_up_to_100(self):
        self.assertEqual(sum(WEIGHTS.values()), 100)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            evaluate_prompt(123)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            evaluate_prompt("")

    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            evaluate_prompt("   ")


if __name__ == "__main__":
    unittest.main()