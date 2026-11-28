import unittest

from src.preprocessing.prompt_analyzer import analyze_prompt
from src.recommendation.prompt_templates import PROMPT_TEMPLATES


def non_general_categories():
    return [name for name in PROMPT_TEMPLATES if name != "General"]


class TestTemplateLibraryQuality(unittest.TestCase):

    def test_each_category_has_four_templates(self):
        for category in non_general_categories():
            self.assertEqual(len(PROMPT_TEMPLATES[category]), 4, category)

    def test_each_category_has_two_constraint_or_format_templates(self):
        for category in non_general_categories():
            count = 0

            for template in PROMPT_TEMPLATES[category]:
                analysis = analyze_prompt(template)

                if analysis["constraints"] or analysis["output_format"]:
                    count += 1

            self.assertGreaterEqual(count, 2, category)


if __name__ == "__main__":
    unittest.main()