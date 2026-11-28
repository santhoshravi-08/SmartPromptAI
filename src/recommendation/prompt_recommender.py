from ..preprocessing.prompt_analyzer import analyze_prompt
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


def _redundancy_penalty(template, prompt_analysis):
    """Count how many parts of a template the prompt already has.

    A template is redundant for a part (role or audience) when
    the template provides it and the user's prompt already does.
    """

    template_analysis = analyze_prompt(template)

    penalty = 0

    if template_analysis["role"] and prompt_analysis["role"]:
        penalty += 1

    if template_analysis["context"] and prompt_analysis["context"]:
        penalty += 1

    return penalty


def _alternate_templates(categories):
    """Interleave templates from the given categories:
    first of A, first of B, second of A, second of B, ..."""

    longest = max(
        len(PROMPT_TEMPLATES.get(category, []))
        for category in categories
    )

    candidates = []

    for position in range(longest):
        for category in categories:
            templates = PROMPT_TEMPLATES.get(category, [])

            if position < len(templates):
                candidates.append(
                    {"category": category, "template": templates[position]}
                )

    return candidates


def recommend_for_prompt(prompt, limit=3):
    """Recommend templates for a user prompt.

    Takes templates from the top 2 matching categories,
    alternating between them so both are represented.
    Templates that repeat a role or audience the prompt already
    has are moved to the end. Returns a list of
    {"category": ..., "template": ...}.
    Falls back to General when no category matches.
    """

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("Limit must be an integer.")

    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    # Validates the prompt too (TypeError / ValueError)
    ranked = classify_prompt_ranked(prompt)

    if ranked:
        categories = [category for category, _ in ranked[:2]]
    else:
        categories = ["General"]

    candidates = _alternate_templates(categories)

    prompt_analysis = analyze_prompt(prompt)

    # sorted() is stable: equal penalties keep their original order
    candidates = sorted(
        candidates,
        key=lambda item: _redundancy_penalty(
            item["template"], prompt_analysis
        ),
    )

    return candidates[:limit]