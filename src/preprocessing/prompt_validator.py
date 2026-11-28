
# Maximum prompt length
MAX_PROMPT_LENGTH = 10000


def validate_prompt(text):

    # 1. Check input type
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # 2. Check empty input
    if not text.strip():
        raise ValueError("Prompt cannot be empty.")

    # 3. Check maximum input length
    if len(text) > MAX_PROMPT_LENGTH:
        raise ValueError(
            f"Prompt exceeds the maximum limit of "
            f"{MAX_PROMPT_LENGTH} characters."
        )

    return True
