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
    with pytest.raises(RuntimeError):
        anyio.run(run_calls, CALLS, path, fake_ask)
    anyio.run(run_calls, CALLS, path, fake_ask)

    assert asked == ["Question A", "stopped", "Question B", "Question C"]
    assert len(load_records(path)) == 3