import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from task_model import Task


TASKS_FILE = Path(__file__).resolve().parent / "tasks.json"


def _check_unique_ids(tasks: list[Task]) -> None:
    if len({task.id for task in tasks}) != len(tasks):
        raise ValueError("Duplicate task IDs found.")


def _write_bytes(data: bytes, *, prefix: str, suffix: str) -> Path:
    """Write a closed, flushed temporary file beside the task file."""
    path = None
    try:
        with NamedTemporaryFile(
            dir=TASKS_FILE.parent, prefix=prefix, suffix=suffix, delete=False
        ) as file:
            path = Path(file.name)
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        return path
    except BaseException:
        if path is not None:
            path.unlink(missing_ok=True)
        raise


def load_tasks() -> list[Task]:
    if not TASKS_FILE.exists():
        return []

    original = TASKS_FILE.read_bytes()
    records = json.loads(original.decode("utf-8"))
    if not isinstance(records, list):
        raise ValueError("Task storage must contain a JSON list.")

    tasks = [Task.from_record(record) for record in records]
    _check_unique_ids(tasks)

    # Persist assigned IDs immediately, even if the user exits without edits.
    # Retain a byte-for-byte backup before changing older records.
    if records != [task.to_record() for task in tasks]:
        _write_bytes(original, prefix=TASKS_FILE.name + ".pre-model-", suffix=".bak")
        save_tasks(tasks)

    return tasks


def save_tasks(tasks: list[Task]) -> None:
    records = [task.to_record() for task in tasks]
    _check_unique_ids(tasks)
    data = json.dumps(records).encode("utf-8")

    # Replace only once the new contents have been written and closed.
    temporary = _write_bytes(data, prefix=TASKS_FILE.name + ".", suffix=".tmp")
    try:
        os.replace(temporary, TASKS_FILE)
    finally:
        temporary.unlink(missing_ok=True)
