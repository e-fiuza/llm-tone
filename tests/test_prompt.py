from prompt import build_prompt


def test_only_first_line_changes():
    a = build_prompt("Tone one.", "What is 2 + 2?", ["3", "4"])
    b = build_prompt("Tone two.", "What is 2 + 2?", ["3", "4"])

    assert a.splitlines()[0] == "Tone one."
    assert a.splitlines()[1:] == b.splitlines()[1:]

def test_ten_options_go_from_a_to_j():
    options = [f"option {number}" for number in range(1, 11)]
    prompt = build_prompt("Tone.", "Which one?", options)

    assert "A) option 1\n" in prompt
    assert "J) option 10\n" in prompt
    assert "K)" not in prompt