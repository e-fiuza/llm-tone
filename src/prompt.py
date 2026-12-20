import string 

def build_prompt(phrase: str, question: str, options: list[str]) -> str:

    lettered = []

    for letter, option in zip(string.ascii_uppercase, options):
        lettered.append(f"{letter}) {option}")

    blocks = [
        phrase,
        "Answer the following question.",
        question,
        "\n".join(lettered),
        """End your reply with a line in the form "Answer: X", where X is the letter."""
    ]

    return "\n\n".join(blocks)