from datetime import datetime
from copy import deepcopy

import pytest
import task_service


@pytest.fixture
def fixed_date(monkeypatch):
    class FixedDatetime(datetime):
        @classmethod
        def today(cls):
            return cls(2027, 1, 18)

    monkeypatch.setattr(task_service, "datetime", FixedDatetime)


def test_recurring_task_reactivates_on_interval(fixed_date, sample_tasks):
    # Arrange
    tasks = sample_tasks
    expected_tasks = deepcopy(tasks)
    expected_tasks[2]["done"] = False

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is True
    assert tasks[2]["done"] is False
    assert tasks == expected_tasks

def test_recurring_task_reactivates_after_interval(fixed_date, sample_tasks):
    # Arrange
    tasks = sample_tasks
    tasks[2]["target_interval_days"] = 2

    expected_tasks = deepcopy(tasks)
    expected_tasks[2]["done"] = False

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is True
    assert tasks[2]["done"] is False
    assert tasks == expected_tasks

def test_recurring_task_remains_done_before_interval(fixed_date, sample_tasks):
    # Arrange
    tasks = sample_tasks
    tasks[2]["target_interval_days"] = 4
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[2]["done"] is True
    assert tasks == original_tasks

def test_non_recurring_tasks_remain_unchanged(fixed_date, sample_tasks):
    # Arrange
    tasks = [task for task in sample_tasks if not task["is_recurring"]]
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks == original_tasks
    assert tasks[1]["done"] is True

def test_active_recurring_task_remains_unchanged(fixed_date, sample_tasks):
    # Arrange
    tasks = [sample_tasks[3]]
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[0]["done"] is False
    assert tasks == original_tasks

@pytest.mark.parametrize("interval", [None, 0, -3, "3", 2.5])
def test_recurring_task_with_invalid_interval(
    fixed_date, sample_tasks, interval
):
    # Arrange
    tasks = [sample_tasks[2]]
    tasks[0]["target_interval_days"] = interval
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[0]["done"] is True
    assert tasks == original_tasks

@pytest.mark.parametrize(
    "last_completed",
    [None, "", "invalid-date", "2027-02-30", "18/01/2027"]
)
def test_recurring_task_with_invalid_last_completion(
    fixed_date, sample_tasks, last_completed
):
    # Arrange
    tasks = [sample_tasks[2]]
    tasks[0]["last_completed_date"] = last_completed
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[0]["done"] is True
    assert tasks == original_tasks

def test_update_recurring_tasks_with_empty_list(fixed_date):
    # Arrange
    tasks = []

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks == []

@pytest.mark.parametrize(
    "is_recurring, interval", [(False, None), (True, 3)]
)
def test_create_task_constructs_independent_task_data(
    fixed_date, is_recurring, interval
):
    task = task_service.create_task(
        "Exercise", "2027-01-20", "Health", is_recurring, interval
    )
    assert task == {
        "title": "Exercise",
        "done": False,
        "due_date": "2027-01-20",
        "category": "Health",
        "is_recurring": is_recurring,
        "target_interval_days": interval,
        "created_date": "2027-01-18",
        "completed_dates": [],
        "last_completed_date": None,
    }

    second_task = task_service.create_task(
        "Exercise", "2027-01-20", "Health", is_recurring, interval
    )
    task["completed_dates"].append("2027-01-18")
    assert second_task["completed_dates"] == []


def test_create_task_rejects_invalid_date():
    with pytest.raises(ValueError):
        task_service.create_task("Read", "2027-02-30", "Personal", False)
