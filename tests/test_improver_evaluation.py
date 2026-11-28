import unittest

from src.evaluation.prompt_evaluator import evaluate_prompt
from src.optimization.improver import improve_prompt

STUDENT = "Explain photosynthesis to me so I can study for my biology exam"
DEVELOPER = "Write a Python function to reverse a string"
VAGUE = "Help"
COMPLETE = (
    "Act as a Python instructor. "
    "Explain Python functions for beginners "
    "under 500 words and present the answer "
    "in bullet points."
)

ALL_PROMPTS = [STUDENT, DEVELOPER, VAGUE, COMPLETE]


class TestImprovePromptEvaluation(unittest.TestCase):

    def test_evaluation_has_expected_keys(self):
        evaluation = improve_prompt(STUDENT)["evaluation"]
        self.assertEqual(set(evaluation), {"before", "after", "score_change"})

    def test_student_prompt_scores(self):
        evaluation = improve_prompt(STUDENT)["evaluation"]
        self.assertEqual(evaluation["before"]["overall_score"], 50)
        self.assertEqual(evaluation["after"]["overall_score"], 75)
        self.assertEqual(evaluation["score_change"], 25)

    def test_vague_prompt_improves(self):
        evaluation = improve_prompt(VAGUE)["evaluation"]
        self.assertGreater(evaluation["score_change"], 0)

    def test_complete_prompt_does_not_change(self):
        evaluation = improve_prompt(COMPLETE)["evaluation"]
        self.assertEqual(evaluation["score_change"], 0)
        self.assertEqual(evaluation["before"], evaluation["after"])

    def test_optimization_never_lowers_the_score(self):
        for prompt in ALL_PROMPTS:
            with self.subTest(prompt=prompt):
                evaluation = improve_prompt(prompt)["evaluation"]
                self.assertGreaterEqual(evaluation["score_change"], 0)

    def test_score_change_is_after_minus_before(self):
        for prompt in ALL_PROMPTS:
            with self.subTest(prompt=prompt):
                evaluation = improve_prompt(prompt)["evaluation"]
                self.assertEqual(
                    evaluation["score_change"],
                    evaluation["after"]["overall_score"]
                    - evaluation["before"]["overall_score"],
                )

    def test_before_and_after_match_the_evaluator(self):
        result = improve_prompt(STUDENT)
        optimized = result["optimization"]["optimized_prompt"]
        self.assertEqual(result["evaluation"]["before"], evaluate_prompt(STUDENT))
        self.assertEqual(result["evaluation"]["after"], evaluate_prompt(optimized))


if __name__ == "__main__":
    unittest.main()