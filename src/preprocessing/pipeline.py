
from .text_cleaner import clean_text
from .prompt_analyzer import analyze_prompt


def process_prompt(prompt):

    # Step 1: Validate and clean the prompt
    cleaned_prompt = clean_text(prompt)

    # Step 2: Analyze the cleaned prompt
    analysis = analyze_prompt(cleaned_prompt)

    # Step 3: Return all results
    return {
        "original_prompt": prompt,
        "cleaned_prompt": cleaned_prompt,
        "analysis": analysis
    }
