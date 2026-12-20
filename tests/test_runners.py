import anyio
import pytest

from runner import run_calls
from storage import load_records

CALLS = [
    {"call_id": "a", "requested_model": "fake-model", "prompt": "Question A"},
    {"call_id": "b", "requested_model": "fake-model", "prompt": "Question B"},
    {"call_id": "c", "requested_model": "fake-model", "prompt": "Question C"},
]


def test_saves_the_call_and_the_response_together(tmp_path):
    async def fake_ask(llm_model, prompt):
        return {"result": f"Reply to {prompt}", "model": llm_model}

    path = tmp_path / "responses.jsonl"
    anyio.run(run_calls, CALLS, path, fake_ask)

    records = load_records(path)
    assert [record["call_id"] for record in records] == ["a", "b", "c"]
    assert records[0]["prompt"] == "Question A"
    assert records[0]["result"] == "Reply to Question A"


def test_resumes_without_repeating_calls(tmp_path):
    asked = []

    async def fake_ask(llm_model, prompt):
        if prompt == "Question B" and "stopped" not in asked:
            asked.append("stopped")
            raise RuntimeError("The program stopped here")
        asked.append(prompt)
        return {"result": "Answer: A", "model": llm_model}

    path = tmp_path / "responses.jsonl"
    with pytest.RaisesGroup(RuntimeError):
        anyio.run(run_calls, CALLS, path, fake_ask)
    anyio.run(run_calls, CALLS, path, fake_ask)

    assert sorted(asked) == ["Question A", "Question B", "Question C", "stopped"]
    assert len(load_records(path)) == 3

def test_never_exceeds_the_parallel_limit(tmp_path):
    running = 0
    highest = 0

    async def fake_ask(llm_model, prompt):
        nonlocal running, highest
        running += 1
        highest = max(highest, running)
        await anyio.sleep(0.01)
        running -= 1
        return {"result": "Answer: A", "model": llm_model}

    calls = [
        {"call_id": str(number), "requested_model": "fake-model", "prompt": "Question"}
        for number in range(10)
    ]
    path = tmp_path / "responses.jsonl"
    anyio.run(run_calls, calls, path, fake_ask, 3)

    assert highest == 3
    assert len(load_records(path)) == 10