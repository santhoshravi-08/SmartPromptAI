import re
import uuid

# Exactly 32 lowercase hexadecimal characters, like uuid4().hex.
_SESSION_ID_PATTERN = re.compile(r"[0-9a-f]{32}")


def new_session_id():
    """Return a new random session id (32 hex characters)."""
    return uuid.uuid4().hex


def is_valid_session_id(value):
    """True only for a string of exactly 32 lowercase hex characters.

    fullmatch is used because a plain "$" would also accept a
    trailing newline.
    """
    return (
        isinstance(value, str)
        and _SESSION_ID_PATTERN.fullmatch(value) is not None
    )