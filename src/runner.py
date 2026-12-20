from datetime import datetime, timezone
from pathlib import Path

import anyio

from storage import append_record, load_records


async def run_calls(calls: list[dict], path: Path, ask, max_parallel: int = 4) -> None:
    """Run every call that has no saved response yet, saving each one right away."""
    done = {record["call_id"] for record in load_records(path)}
    limiter = anyio.CapacityLimiter(max_parallel)

    async def run_one(call: dict) -> None:
        async with limiter:
            response = await ask(call["requested_model"], call["prompt"])
            timestamp = datetime.now(timezone.utc).isoformat()
            append_record(path, {**call, "timestamp": timestamp, **response})

    async with anyio.create_task_group() as tasks:
        for call in calls:
            if call["call_id"] not in done:
                tasks.start_soon(run_one, call)