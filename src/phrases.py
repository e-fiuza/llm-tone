import json
from pathlib import Path
import random
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data/phrases/raw/tone_phrases.json"
FINAL_PATH = ROOT / "data/phrases/final.json"
SEED = 42

def select_phrases(seed_num: int) -> list[Dict[str,str]]:
    rng = random.Random(seed_num) 

    data = json.loads(RAW_PATH.read_text(encoding="utf-8"))
    
    chosen = []

    for tone, phrases in data.items():
        numbered = list[tuple[int, str]](enumerate[str](phrases, start=1))
        for number, text in rng.sample(numbered, 10): # 10 items, no repeats
            chosen.append({
                "phrase_id": f"{tone}_{number:02d}",
                "tone": tone,
                "text": text
            })
    
    return chosen

def save_phrases(phrases: list[dict]) -> None:
    content = json.dumps(phrases, indent=2, ensure_ascii=False)
    FINAL_PATH.write_text(content + "\n", encoding="utf-8")

if __name__ == "__main__":
    chosen = select_phrases(SEED)
    save_phrases(chosen)
    print(f"Saved {len(chosen)} phrases to {FINAL_PATH}")


