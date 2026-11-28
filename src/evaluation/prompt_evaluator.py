from ..optimization.suggestions import SUGGESTION_TEXT
from ..preprocessing.prompt_analyzer import analyze_prompt

# Weights add up to 100. Order here is the order of the results.
WEIGHTS = {
    "task_specificity": 30,
    "context_completeness": 20,
    "constraints": 15,
    "output_format": 15,
    "clarity": 20,
}

# A criterion scoring below this is reported as a weakness.
WEAKNESS_LIMIT = 60

# Without a recognizable task, the overall score can't exceed this,
# however polished the role, format or length look.
NO_TASK_SCORE_CAP = 40

CLARITY_SUGGESTION = (
    "Write a clear, complete sentence: not a single word, "
    "and not a very long ramble."
)


def _score_task(analysis):
    task = analysis["task"]

    if not task:
        return 0

    return 100 if len(task.split()) >= 3 else 60


def _score_context(analysis):
    score = 0

    if analysis["role"]:
        score += 50

    if analysis["context"]:
        score += 50

    return score


def _score_constraints(analysis):
    count = len(analysis["constraints"])

    if count == 0:
        return 0

    return 70 if count == 1 else 100


def _score_output_format(analysis):
    return 100 if analysis["output_format"] else 0


def _score_clarity(prompt):
    words = len(prompt.split())

    if words < 3:
        return 20

    if words < 6:
        return 60

    if words <= 150:
        return 100

    return 70


def _suggestion_for(criterion, analysis):

    if criterion == "task_specificity":
        return SUGGESTION_TEXT["task"]

    if criterion == "context_completeness":
        texts = []

        if not analysis["role"]:
            texts.append(SUGGESTION_TEXT["role"])

        if not analysis["context"]:
            texts.append(SUGGESTION_TEXT["context"])

        return " ".join(texts)

    if criterion == "constraints":
        return SUGGESTION_TEXT["constraints"]

    if criterion == "output_format":
        return SUGGESTION_TEXT["output_format"]

    return CLARITY_SUGGESTION


def evaluate_prompt(prompt):
    """Score the quality of a prompt (not the quality of an answer).

    Returns a dictionary with:
    - overall_score: weighted average, 0 to 100
    - criteria: {criterion: score} in a fixed order
    - weaknesses: criteria scoring below 60, each with a suggestion
    """

    if not isinstance(prompt, str):
        raise TypeError("Prompt must be a string.")

    if not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    analysis = analyze_prompt(prompt)

    criteria = {
        "task_specificity": _score_task(analysis),
        "context_completeness": _score_context(analysis),
        "constraints": _score_constraints(analysis),
        "output_format": _score_output_format(analysis),
        "clarity": _score_clarity(prompt),
    }

    total = sum(criteria[name] * WEIGHTS[name] for name in WEIGHTS)

    overall_score = round(total / 100)

    if criteria["task_specificity"] == 0:
        overall_score = min(overall_score, NO_TASK_SCORE_CAP)

    weaknesses = [
        {
            "criterion": name,
            "score": score,
            "suggestion": _suggestion_for(name, analysis),
        }
        for name, score in criteria.items()
        if score < WEAKNESS_LIMIT
    ]

    return {
                "overall_score": overall_score,
        "criteria": criteria,
        "weaknesses": weaknesses,
    }