from ..preprocessing.prompt_analyzer import analyze_prompt


def find_missing_parts(prompt):
    """Report which prompt parts the user's prompt does not have.

    Uses the existing analyzer, so detection rules live in one place.
    Returns a list in a fixed order, for example:
    ["role", "context", "constraints", "output_format"]
    """

    if not isinstance(prompt, str):
        raise TypeError("Prompt must be a string.")

    if not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    analysis = analyze_prompt(prompt)

    missing = []

    # role, task and context are text or None
    for part in ("role", "task", "context"):
        if not analysis[part]:
            missing.append(part)

    # constraints and output_format are lists (empty means not found)
    for part in ("constraints", "output_format"):
        if not analysis[part]:
            missing.append(part)

    return missing