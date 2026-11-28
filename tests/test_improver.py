import unittest

from src.optimization.improver import improve_prompt
from src.optimization.suggestions import suggest_improvements
from src.recommendation.prompt_templates import PROMPT_TEMPLATES

STUDENT = "Explain photosynthesis to me so I can study for my biology exam"
DEVELOPER = "Write a Python function to reverse a string"
MARKETER = "Create a marketing plan for my new coffee shop"
JOB_SEEKER = "Help me prepare for a job interview"
VAGUE = "Help"
COMPLETE = (
    "Act as a Python instructor. "
    "Explain Python functions for beginners "
    "under 500 words and present the answer "
    "in bullet points."
)

ALL_PROMPTS = [STUDENT, DEVELOPER, MARKETER, JOB_SEEKER, VAGUE, COMPLETE]


def parts_of(result):
    return [item["part"] for item in result["suggestions"]]


class TestImprovePrompt(unittest.TestCase):

    def test_result_has_expected_keys(self):
        result = improve_prompt(STUDENT)
        self.assertEqual(
            set(result),
            {
                "category",
                "optimization",
                "suggestions",
                "recommended_templates",
                "evaluation",
            },
        )

    def test_student_prompt(self):
        result = improve_prompt(STUDENT)
        self.assertEqual(result["category"], "Education & Learning")
        self.assertEqual(
            result["optimization"]["optimized_prompt"],
            "Act as a helpful expert. Explain photosynthesis to me so I "
            "can study for my biology exam. Present the answer as bullet points.",
        )
        self.assertEqual(parts_of(result), ["context", "constraints"])

    def test_developer_prompt(self):
        result = improve_prompt(DEVELOPER)
        self.assertEqual(result["category"], "Programming & Coding")
        self.assertEqual(
            result["recommended_templates"][0]["category"],
            "Programming & Coding",
        )

    def test_marketing_prompt(self):
        result = improve_prompt(MARKETER)
        self.assertEqual(result["category"], "Business & Marketing")
        self.assertEqual(parts_of(result), ["context", "constraints"])

    def test_job_seeker_prompt_keeps_missing_task(self):
        # "Help me prepare" has no task word the analyzer knows, and the
        # optimizer never guesses a task, so it is still suggested.
        result = improve_prompt(JOB_SEEKER)
        self.assertEqual(result["category"], "Career Development")
        self.assertEqual(parts_of(result), ["task", "context", "constraints"])

    def test_vague_prompt(self):
        result = improve_prompt(VAGUE)
        self.assertEqual(result["category"], "General")
        self.assertEqual(parts_of(result), ["task", "context", "constraints"])
        self.assertEqual(
            result["recommended_templates"],
            [{"category": "General", "template": PROMPT_TEMPLATES["General"][0]}],
        )

    def test_complete_prompt_needs_nothing(self):
        result = improve_prompt(COMPLETE)
        self.assertEqual(result["optimization"]["additions"], [])
        self.assertEqual(result["suggestions"], [])

    def test_added_parts_are_not_suggested_again(self):
        for prompt in ALL_PROMPTS:
            with self.subTest(prompt=prompt):
                parts = parts_of(improve_prompt(prompt))
                self.assertNotIn("role", parts)
                self.assertNotIn("output_format", parts)

    def test_users_words_are_preserved(self):
        for prompt in ALL_PROMPTS:
            with self.subTest(prompt=prompt):
                result = improve_prompt(prompt)
                self.assertIn(
                    prompt.strip(), result["optimization"]["optimized_prompt"]
                )

    def test_suggestions_come_from_optimized_prompt(self):
        result = improve_prompt(STUDENT)
        optimized = result["optimization"]["optimized_prompt"]
        self.assertEqual(result["suggestions"], suggest_improvements(optimized))

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            improve_prompt(123)

    def test_empty_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            improve_prompt("")

    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            improve_prompt("   ")


if __name__ == "__main__":
    unittest.main()