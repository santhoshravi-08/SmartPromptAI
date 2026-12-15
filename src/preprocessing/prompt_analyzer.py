
import re


def extract_role(prompt):

    role_patterns = [
        r"\bact as an?\s+([^.!?\n]+)",
        r"\byou are an?\s+([^.!?\n]+)",
        r"\bassume the role of an?\s+([^.!?\n]+)"
    ]

    for pattern in role_patterns:

        match = re.search(
            pattern,
            prompt,
            re.IGNORECASE
        )

        if match:
            return match.group(1).strip()

    return None





def extract_context(prompt):

    # Common audience descriptions
    context_pattern = (
        r"\bfor\s+"
        r"(beginners(?:\s+with\s+no\s+programming\s+experience)?"
        r"|students|professionals|experts|"
        r"children|business owners|developers)"
        r"\b"
    )

    match = re.search(
        context_pattern,
        prompt,
        re.IGNORECASE
    )

    if match:
        return match.group(1).strip()

    return None




def extract_task(prompt):

    # Common task-related action words
    task_pattern = (
        r"\b(explain|teach|create|build|write|"
        r"summarize|analyze|compare|generate|"
        r"design|debug|translate|calculate|"
        r"recommend|classify|predict)\b"
        r".*?"
        r"(?=\s+for\s+(?:beginners|students|professionals|"
        r"experts|children|business owners|developers)\b"
        r"|\s+under\s+\d+\s+words?\b"
        r"|\s+no more than\s+\d+\s+(?:words?|paragraphs?)\b"
        r"|\s+at least\s+\d+\s+words?\b"
        r"|\s+within\s+\d+\s+words?\b"
        r"|\s+and\s+(?:present|provide|show|return)\b"
        r"|[.!?]|$)"
    )

    match = re.search(
        task_pattern,
        prompt,
        re.IGNORECASE | re.MULTILINE
    )

    if match:
        return match.group(0).strip().rstrip(".!?")

    return None




def extract_constraints(prompt):

    patterns = [
        r"\bunder\s+\d+\s+words?\b",
        r"\bno more than\s+\d+\s+words?\b",
        r"\bno more than\s+\d+\s+paragraphs?\b",
        r"\bat least\s+\d+\s+words?\b",
        r"\bavoid\s+[^.!?]+",
        r"\bdo not use\s+[^.!?]+",
        r"\buse only\s+[^.!?]+",
        r"\bwithin\s+\d+\s+words?\b",
        r"\bkeep it short\b",
        r"\buse simple language\b"
    ]

    constraints = []

    for pattern in patterns:
        matches = re.findall(
            pattern,
            prompt,
            re.IGNORECASE
        )

        constraints.extend(matches)

    return constraints


def extract_output_format(prompt):

    format_patterns = {
        "bullet points": r"\b(bullet points|bullet list)\b",
        "numbered list": r"\b(numbered list|numbered points)\b",
        "table": r"\b(table|tabular format)\b",
        "JSON": r"\bjson\b",
        "paragraphs": r"\b(paragraph format|in paragraphs)\b",
        "Python code": r"\b(python code|code in python)\b"
    }

    detected_formats = []

    for format_name, pattern in format_patterns.items():

        if re.search(pattern, prompt, re.IGNORECASE):
            detected_formats.append(format_name)

    return detected_formats


def analyze_prompt(prompt):

    # Analyze all five prompt components
    analysis = {
        "role": extract_role(prompt),
        "task": extract_task(prompt),
        "context": extract_context(prompt),
        "constraints": extract_constraints(prompt),
        "output_format": extract_output_format(prompt)
    }

    return analysis


if __name__ == "__main__":

    sample_prompt = (
        "Act as a Python instructor. "
        "Explain Python functions for beginners "
        "under 500 words and present the answer "
        "in bullet points."
    )

    print("\nUNIFIED PROMPT ANALYSIS")

    result = analyze_prompt(sample_prompt)

    print("Original Prompt:", sample_prompt)
    print("\nAnalysis Result:")

    for key, value in result.items():
        print(f"{key}: {value}")




