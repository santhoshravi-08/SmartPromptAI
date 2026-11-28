import re

from .prompt_categories import PROMPT_CATEGORIES


def _validate_prompt(prompt):

    if not isinstance(prompt, str):
        raise TypeError("Prompt must be a string.")

    if not prompt.strip():
        raise ValueError("Prompt cannot be empty.")


def score_categories(prompt):
    """Return a dictionary of {category: score} for every category."""

    _validate_prompt(prompt)

    prompt = prompt.lower()

    category_scores = {}

    for category, keywords in PROMPT_CATEGORIES.items():

        score = 0

        for keyword in keywords:

            pattern = (
                r"(?<!\w)"
                + re.escape(keyword.lower())
                + r"(?!\w)"
            )

            if re.search(pattern, prompt):
                score += 1

        category_scores[category] = score

    return category_scores


def classify_prompt_ranked(prompt):
    """Return matching categories as (category, score) pairs,
    ordered from highest score to lowest. Categories with a
    score of 0 are left out. Ties keep the order in which the
    categories are defined."""

    category_scores = score_categories(prompt)

    matches = [
        (category, score)
        for category, score in category_scores.items()
        if score > 0
    ]

    matches.sort(key=lambda pair: pair[1], reverse=True)

    return matches


def classify_prompt(prompt):

    category_scores = score_categories(prompt)

    highest_score = max(category_scores.values())

    if highest_score == 0:
        return "General"

    best_categories = [
        category
        for category, score in category_scores.items()
        if score == highest_score
    ]

    if len(best_categories) > 1:
        return "General"

    return best_categories[0]