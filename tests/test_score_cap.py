import unittest

from src.evaluation.prompt_evaluator import (
    NO_TASK_SCORE_CAP,
    evaluate_prompt,
)
from src.optimization.improver import improve_prompt

# What the optimizer produces from "Help": role and format added,
# but still no task.
WRAPPED_HELP = (
    "Act as a helpful expert. Help. "
    "Present the answer as bullet points."
)
STUDENT = "Explain photosynthesis to me so I can study for my biology exam"


class TestNoTaskScoreCap(unittest.TestCase):

    def test_prompt_without_task_is_capped(self):
        result = evaluate_prompt(WRAPPED_HELP)
        self.assertEqual(result["criteria"]["task_specificity"], 0)
        self.assertEqual(result["overall_score"], NO_TASK_SCORE_CAP)

    def test_criteria_scores_are_not_capped(self):
        result = evaluate_prompt(WRAPPED_HELP)
        self.assertEqual(result["criteria"]["output_format"], 100)
        self.assertEqual(result["criteria"]["clarity"], 100)

    def test_prompt_with_task_is_not_capped(self):
        optimized = improve_prompt(STUDENT)["optimization"]["optimized_prompt"]
        self.assertEqual(evaluate_prompt(optimized)["overall_score"], 75)

    def test_help_before_and_after_through_improve_prompt(self):
        evaluation = improve_prompt("Help")["evaluation"]
        self.assertEqual(evaluation["before"]["overall_score"], 4)
        self.assertEqual(evaluation["after"]["overall_score"], 40)
        self.assertEqual(evaluation["score_change"], 36)


if __name__ == "__main__":
    unittest.main()