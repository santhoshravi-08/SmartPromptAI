from .missing_parts import find_missing_parts

ROLE_LINE = "Act as a helpful expert."
FORMAT_LINE = "Present the answer as bullet points."


def optimize_prompt(prompt):
    """Add a default role and output format when they are missing.

    The user's own words are never changed. Returns a dictionary with
    the original prompt, the optimized prompt, the additions made and
    the parts that are still missing (these need the user's input).
    """

    # find_missing_parts validates the prompt (TypeError / ValueError)
    missing = find_missing_parts(prompt)

    text = prompt.strip()
    additions = []

    if "role" in missing:
        text = ROLE_LINE + " " + text
        additions.append({"part": "role", "text": ROLE_LINE})

    if "output_format" in missing:
        if text[-1] not in ".!?":
            text += "."
        text += " " + FORMAT_LINE
        additions.append({"part": "output_format", "text": FORMAT_LINE})

    return {
        "original_prompt": prompt,
        "optimized_prompt": text,
        "additions": additions,
        "still_missing": find_missing_parts(text),
    }