import json
import random
import urllib.request
from pathlib import Path

from storage import load_records

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data/questions/raw/SuperGPQA-all.jsonl"
CANDIDATES_PATH = ROOT / "data/questions/candidates.jsonl"
REVISION = "4430d4458112c7d4497fdcf94d7cc223313d6acf"
URL = f"https://huggingface.co/datasets/m-a-p/SuperGPQA/resolve/{REVISION}/SuperGPQA-all.jsonl"
SEED = 42


def download_dataset() -> None:
    if RAW_PATH.exists():
        return
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(URL, RAW_PATH)


def get_area(row: dict) -> str | None:
    """Return the subject area of a question, or None if it is not one we use."""
    if row["discipline"] == "Medicine" and row["field"] != "Traditional Chinese Medicine":
        return "medicine"
    if row["discipline"] == "Economics":
        return "economics"
    if row["field"] == "Computer Science and Technology":
        return "computing"
    if row["field"] == "Law":
        return "law"
    return None


def select_candidates(rows: list[dict], seed: int) -> list[dict]:
    """Keep the harder questions from our four areas, in a fixed shuffled order."""
    candidates = []

    for row in rows:
        area = get_area(row)

        if area is None:
            continue
        if row["difficulty"] == "easy":
            continue
        if len(row["options"]) < 8:
            continue

        candidates.append({
            "question_id": row["uuid"],
            "area": area,
            "question": row["question"],
            "options": row["options"],
            "answer_letter": row["answer_letter"],
        })

    random.Random(seed).shuffle(candidates)
    return candidates


if __name__ == "__main__":
    download_dataset()
    rows = load_records(RAW_PATH)
    candidates = select_candidates(rows, SEED)

    lines = [json.dumps(candidate, ensure_ascii=False) for candidate in candidates]
    CANDIDATES_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Saved {len(candidates)} questions")
