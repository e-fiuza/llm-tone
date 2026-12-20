from storage import append_record, load_records


def test_missing_file_has_no_records(tmp_path):
    assert load_records(tmp_path / "responses.jsonl") == []


def test_records_are_added_in_order(tmp_path):
    path = tmp_path / "responses.jsonl"
    append_record(path, {"call_id": "a", "result": "Line 1\nAnswer: B"})
    append_record(path, {"call_id": "b", "result": "Answer: C"})

    records = load_records(path)

    assert [record["call_id"] for record in records] == ["a", "b"]
    assert records[0]["result"] == "Line 1\nAnswer: B"


def test_incomplete_last_line_is_ignored(tmp_path):
    path = tmp_path / "responses.jsonl"
    append_record(path, {"call_id": "a"})
    with path.open("a", encoding="utf-8") as file:
        file.write('{"call_id": "b", "resu')

    assert [record["call_id"] for record in load_records(path)] == ["a"]