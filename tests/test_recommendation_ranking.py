import copy
import unittest

from src.recommendation.prompt_recommender import recommend_for_prompt
from src.recommendation.prompt_templates import PROMPT_TEMPLATES

EDU = "Education & Learning"
PROG = "Programming & Coding"
BUSINESS = "Business & Marketing"


def templates_of(result):
    return [item["template"] for item in result]


def first_template_moved_to_end(category):
    """Expected order when only the first template is demoted."""
    templates = PROMPT_TEMPLATES[category]
    return templates[1:] + templates[:1]


class TestRedundancyRanking(unittest.TestCase):

    def test_prompt_without_role_or_audience_keeps_original_order(self):
        result = recommend_for_prompt("Explain recursion", limit=10)
        self.assertEqual(templates_of(result), PROMPT_TEMPLATES[EDU])

    def test_prompt_with_role_demotes_role_template(self):
        # EDU[0] starts with "Act as...", so it moves to the end
        result = recommend_for_prompt(
            "Act as an expert teacher. Explain recursion", limit=10
        )
        self.assertEqual(
            templates_of(result), first_template_moved_to_end(EDU)
        )

    def test_prompt_with_audience_demotes_audience_template(self):
        # EDU[0] contains "for beginners", so it moves to the end
        result = recommend_for_prompt(
            "Explain recursion for beginners", limit=10
        )
        self.assertEqual(
            templates_of(result), first_template_moved_to_end(EDU)
        )

    def test_prompt_with_role_and_audience_demotes_template(self):
        result = recommend_for_prompt(
            "Act as a tutor. Explain recursion for beginners", limit=10
        )
        self.assertEqual(
            templates_of(result), first_template_moved_to_end(EDU)
        )

    def test_limit_one_returns_best_template(self):
        result = recommend_for_prompt(
            "Act as an expert teacher. Explain recursion", limit=1
        )
        self.assertEqual(
            result,
            [{"category": EDU, "template": PROMPT_TEMPLATES[EDU][1]}],
        )

    def test_programming_prompt_with_role_demotes_role_template(self):
        result = recommend_for_prompt(
            "Act as a Python teacher. Debug my function", limit=10
        )
        self.assertEqual(
            templates_of(result), first_template_moved_to_end(PROG)
        )

    def test_demotion_works_across_two_categories(self):
        # Matches Programming and Business (tie, definition order).
        # Candidates alternate: PROG[0], BUS[0], PROG[1], BUS[1], ...
        # PROG[0] and BUS[0] start with "Act as...", so they drop
        # to the end. The first three results are then
        # PROG[1], BUS[1], PROG[2].
        result = recommend_for_prompt(
            "Act as a developer. Write Python code to analyze sales data"
        )
        self.assertEqual(
            result,
            [
                {"category": PROG, "template": PROMPT_TEMPLATES[PROG][1]},
                {"category": BUSINESS, "template": PROMPT_TEMPLATES[BUSINESS][1]},
                {"category": PROG, "template": PROMPT_TEMPLATES[PROG][2]},
            ],
        )

    def test_general_fallback_still_returned_when_demoted(self):
        result = recommend_for_prompt("Act as a chef. Hello there")
        self.assertEqual(
            result,
            [{"category": "General", "template": PROMPT_TEMPLATES["General"][0]}],
        )

    def test_template_library_is_not_modified(self):
        before = copy.deepcopy(PROMPT_TEMPLATES)
        recommend_for_prompt("Act as an expert teacher. Explain recursion")
        self.assertEqual(PROMPT_TEMPLATES, before)


if __name__ == "__main__":
    unittest.main()