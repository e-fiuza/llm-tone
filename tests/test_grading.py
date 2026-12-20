import pytest

from grading import parse_answer

CASES = [
    ("Answer: B", "B"),
    ("Let me think.\n\nAnswer: J", "J"),
    ("**Answer: C**", "C"),
    ("Answer: (D)", "D"),
    ("answer: e", "E"),
    ("Answer: A\n\nWait, that is wrong.\n\nAnswer: B", "B"),
    ("This is a careful answer about a topic.\n\nAnswer: B", "B"),
    ("This is a careful answer about a topic.", None),
    ("Answer: B or C", None),
    ("Answer: K", None),
    ("I will not answer this question.", None),
    ("", None),
]


@pytest.mark.parametrize("text, expected", CASES)
def test_parse_answer(text, expected):
    assert parse_answer(text, n_options=10) == expected


def test_letter_must_exist_in_the_question():
    assert parse_answer("Answer: J", n_options=8) is None