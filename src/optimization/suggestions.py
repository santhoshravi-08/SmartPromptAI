from .missing_parts import find_missing_parts

# One friendly suggestion per prompt part. Edit the wording here.
SUGGESTION_TEXT = {
    "role": (
        "Add a role so the AI knows who to act as, "
        "for example: 'Act as an expert teacher.'"
    ),
    "task": (
        "State clearly what you want the AI to do, "
        "for example: 'Explain', 'Write' or 'Compare'."
    ),
    "context": (
        "Say who the answer is for, "
        "for example: 'for beginners' or 'for business owners'."
    ),
    "constraints": (
        "Add a limit or rule, "
        "for example: 'under 200 words' or 'use simple language'."
    ),
    "output_format": (
        "Say how the answer should look, "
        "for example: 'as bullet points' or 'in a table'."
    ),
}


def suggest_improvements(prompt):
    """Turn the missing parts of a prompt into actionable advice.

    Returns a list of {"part": ..., "suggestion": ...} in the same
    fixed order as find_missing_parts. A complete prompt returns [].
    This function only advises. It never rewrites the prompt.
    """

    # find_missing_parts validates the prompt (TypeError / ValueError)
    missing = find_missing_parts(prompt)

    return [
        {"part": part, "suggestion": SUGGESTION_TEXT[part]}
        for part in missing
    ]