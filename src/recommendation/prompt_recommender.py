from .category_classifier import classify_prompt_ranked
from .prompt_templates import PROMPT_TEMPLATES


def recommend_prompts(category, limit=2):

    # Validate category
    if not isinstance(category, str):
        raise TypeError("Category must be a string.")

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("Limit must be an integer.")

    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    # Use General if category is unknown
    templates = PROMPT_TEMPLATES.get(
        category,
        PROMPT_TEMPLATES["General"]
    )

    # Return recommended templates
    return templates[:limit]


def recommend_for_prompt(prompt, limit=3):
    """Recommend templates for a user prompt.

    Takes templates from the top 2 matching categories,
    alternating between them so both are represented.
    Returns a list of {"category": ..., "template": ...}.
    Falls back to General when no category matches.
    """

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("Limit must be an integer.")

    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    # Validates the prompt too (TypeError / ValueError)
    ranked = classify_prompt_ranked(prompt)

    if not ranked:
        return [
            {"category": "General", "template": template}
            for template in PROMPT_TEMPLATES["General"][:limit]
        ]

    top_categories = [category for category, _ in ranked[:2]]

    longest = max(
        len(PROMPT_TEMPLATES.get(category, []))
        for category in top_categories
    )

    recommendations = []

    for position in range(longest):
        for category in top_categories:
            templates = PROMPT_TEMPLATES.get(category, [])

            if position < len(templates):
                recommendations.append(
                    {"category": category, "template": templates[position]}
                )

                if len(recommendations) == limit:
                    return recommendations

    return recommendations