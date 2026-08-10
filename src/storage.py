import json
from pathlib import Path


TASKS_FILE = Path(__file__).resolve().parent / "tasks.json"


def load_tasks():
    if TASKS_FILE.exists():
        with TASKS_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    return []


def save_tasks(tasks):
    with TASKS_FILE.open("w", encoding="utf-8") as file:
        json.dump(tasks, file)