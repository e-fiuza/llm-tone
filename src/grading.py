import string

def parse_answer(text: str, n_options: int) -> str | None:
    """Return the letter in the last "Answer: X" line, or None if there is no valid one."""
    valid_letters = list(string.ascii_uppercase[:n_options])

    for line in reversed(text.splitlines()):
        line = line.strip(" *").upper()

        if line.startswith("ANSWER:"):
            letter = line.removeprefix("ANSWER:").strip(" *().")
            return letter if letter in valid_letters else None

    return None