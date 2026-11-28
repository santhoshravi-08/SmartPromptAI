
import re

from .prompt_validator import validate_prompt


def clean_text(text):

    # Step 1: Validate the original input
    validate_prompt(text)

    # Step 2: Remove whitespace at the beginning and end
    text = text.strip()

    # Step 3: Replace repeated whitespace with one space
    text = re.sub(r"\s+", " ", text)

    return text
