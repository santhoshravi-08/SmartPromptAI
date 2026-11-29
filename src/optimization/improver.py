from ..evaluation.prompt_evaluator import evaluate_prompt
from ..preprocessing.prompt_validator import validate_prompt
from ..recommendation.category_classifier import classify_prompt
from ..recommendation.prompt_recommender import recommend_for_prompt
from .optimizer import optimize_prompt
from .suggestions import suggest_improvements


def improve_prompt(prompt):
    """Single entry point that combines all modules for one prompt.

    Returns a dictionary with:
    - category: the detected category of the user's prompt
    - optimization: the optimizer result (original, optimized, additions)
    - suggestions: advice for parts the optimizer could not safely fill,
      based on the OPTIMIZED prompt so it never repeats what was added
    - recommended_templates: ranked templates for the user's prompt
    - evaluation: quality scores before and after optimization
    """

    # optimize_prompt validates the prompt (TypeError / ValueError)
    validate_prompt(prompt)
    
    optimization = optimize_prompt(prompt)
    optimized_prompt = optimization["optimized_prompt"]

    before = evaluate_prompt(prompt)
    after = evaluate_prompt(optimized_prompt)

    return {
        "category": classify_prompt(prompt),
        "optimization": optimization,
        "suggestions": suggest_improvements(optimized_prompt),
        "recommended_templates": recommend_for_prompt(prompt),
        "evaluation": {
            "before": before,
            "after": after,
            "score_change": after["overall_score"] - before["overall_score"],
        },
    }