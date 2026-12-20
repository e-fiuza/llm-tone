from datetime import datetime, timezone
from pathlib import Path

from storage import append_record, load_records


async def run_calls(calls: list[dict], path: Path, ask) -> None:
    """Run every call that has no saved response yet, saving each one right away."""
    done = {record["call_id"] for record in load_records(path)}

    for call in calls:
        if call["call_id"] in done:
            continue

        response = await ask(call["requested_model"], call["prompt"])
        timestamp = datetime.now(timezone.utc).isoformat()
        append_record(path, {**call, "timestamp": timestamp, **response})
