"""Canonical task representation and conversion at the JSON boundary."""

from dataclasses import dataclass, field, fields
from uuid import UUID, uuid4


@dataclass
class Task:
    title: str
    done: bool = False
    due_date: str = "N/A"
    category: str | None = None
    is_recurring: bool = False
    target_interval_days: int | None = None
    created_date: str | None = None
    completed_dates: list[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid4()))

    @property
    def last_completed_date(self) -> str | None:
        """The latest recorded completion, derived from the history."""
        return self.completed_dates[-1] if self.completed_dates else None

    def to_record(self) -> dict:
        """Retain the list-of-records JSON format and legacy derived field."""
        _validate_id(self.id)
        record = {item.name: getattr(self, item.name) for item in fields(self)}
        record["completed_dates"] = self.completed_dates.copy()
        record["last_completed_date"] = self.last_completed_date
        return record

    @classmethod
    def from_record(cls, record: dict) -> "Task":
        """Convert a saved record without silently discarding unknown data."""
        if not isinstance(record, dict):
            raise ValueError("Each task must be a JSON object.")

        data = record.copy()
        last_completed = data.pop("last_completed_date", None)
        known_fields = {item.name for item in fields(cls)}
        if data.keys() - known_fields:
            raise ValueError("Task contains unrecognised fields.")
        if "title" not in data:
            raise ValueError("Task is missing its title.")

        history = data.get("completed_dates", [])
        if not isinstance(history, list) or not all(
            isinstance(entry, str) for entry in history
        ):
            raise ValueError("Task completion history must be a list of strings.")
        history = history.copy()

        # Older records can contain a last completion without a history.
        # Conflicting nonempty histories require review, not guessed edits.
        if last_completed is not None and not isinstance(last_completed, str):
            raise ValueError("Task last completion must be a string or null.")
        if last_completed:
            if not history:
                history.append(last_completed)
            elif history[-1] != last_completed:
                raise ValueError("Task completion history conflicts with last completion.")
        data["completed_dates"] = history

        if "id" in data:
            _validate_id(data["id"])

        return cls(**data)


def _validate_id(value: str) -> None:
    try:
        task_id = UUID(value)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("Task has an invalid ID.") from exc
    if str(task_id) != value:
        raise ValueError("Task ID must be a canonical UUID string.")
