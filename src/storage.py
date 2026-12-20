import json
from pathlib import Path


def append_record(path: Path, record: dict) -> None:
    """Add one record to the end of a JSONL file."""
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_records(path: Path) -> list[dict]:
    """Read every complete record from a JSONL file."""
    if not path.exists():
        return []

    records = []
    for line in path.read_text(encoding="utf-8").split("\n"):
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue  # Empty line, or a write that was cut short
    return records
