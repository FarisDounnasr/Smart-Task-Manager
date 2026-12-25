from dataclasses import is_dataclass
from uuid import UUID

import pytest

from task_model import Task


def test_new_tasks_have_unique_ids_and_independent_histories():
    first = Task("Read")
    second = Task("Read")

    assert is_dataclass(first)
    assert UUID(first.id).version == 4
    assert UUID(second.id).version == 4
    assert first.id != second.id
    first.completed_dates.append("2027-01-18")
    assert first.last_completed_date == "2027-01-18"
    assert second.completed_dates == []
    assert second.last_completed_date is None


def test_completion_history_is_the_single_source_of_truth(sample_task):
    sample_task.completed_dates.extend(["2027-01-17", "2027-01-18"])
    assert sample_task.last_completed_date == "2027-01-18"

    with pytest.raises(AttributeError):
        sample_task.last_completed_date = "2027-01-19"

    sample_task.completed_dates.clear()
    assert sample_task.last_completed_date is None


def test_saved_record_round_trip_preserves_all_fields(sample_tasks):
    for task in sample_tasks:
        record = task.to_record()
        recovered = Task.from_record(record)
        assert recovered == task
        assert recovered.id == task.id
        assert recovered.completed_dates is not task.completed_dates


def test_record_conversion_does_not_share_history(sample_tasks):
    task = sample_tasks[2]
    record = task.to_record()
    record["completed_dates"].append("2027-01-18")
    record["last_completed_date"] = "2027-01-18"
    restored = Task.from_record(record)

    record["completed_dates"].clear()
    assert task.completed_dates == ["2027-01-10", "2027-01-12", "2027-01-15"]
    assert restored.last_completed_date == "2027-01-18"


def test_legacy_record_with_only_last_completion_restores_history():
    task = Task.from_record({
        "title": "Exercise",
        "done": True,
        "is_recurring": True,
        "last_completed_date": "2027-01-18",
    })

    assert task.completed_dates == ["2027-01-18"]
    assert task.last_completed_date == "2027-01-18"
    assert task.done is True


def test_legacy_record_without_optional_fields_uses_defaults():
    task = Task.from_record({"title": "Read", "done": False})
    assert task.due_date == "N/A"
    assert task.category is None
    assert task.created_date is None
    assert task.target_interval_days is None
    assert task.is_recurring is False
    assert task.completed_dates == []
    assert UUID(task.id).version == 4


@pytest.mark.parametrize("identifier", [None, "", "invalid", 123])
def test_invalid_saved_id_is_rejected(identifier):
    with pytest.raises(ValueError, match="invalid ID"):
        Task.from_record({"title": "Read", "id": identifier})


def test_conflicting_completion_history_is_rejected():
    with pytest.raises(ValueError, match="conflicts"):
        Task.from_record({
            "title": "Read",
            "completed_dates": ["2027-01-17"],
            "last_completed_date": "2027-01-18",
        })
