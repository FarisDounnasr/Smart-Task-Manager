from datetime import datetime
from copy import deepcopy
from dataclasses import replace
from uuid import UUID

from task_model import Task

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
    expected_tasks[2].done = False

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is True
    assert tasks[2].done is False
    assert tasks == expected_tasks

def test_recurring_task_reactivates_after_interval(fixed_date, sample_tasks):
    # Arrange
    tasks = sample_tasks
    tasks[2].target_interval_days = 2

    expected_tasks = deepcopy(tasks)
    expected_tasks[2].done = False

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is True
    assert tasks[2].done is False
    assert tasks == expected_tasks

def test_recurring_task_remains_done_before_interval(fixed_date, sample_tasks):
    # Arrange
    tasks = sample_tasks
    tasks[2].target_interval_days = 4
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[2].done is True
    assert tasks == original_tasks

def test_non_recurring_tasks_remain_unchanged(fixed_date, sample_tasks):
    # Arrange
    tasks = [task for task in sample_tasks if not task.is_recurring]
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks == original_tasks
    assert tasks[1].done is True

def test_active_recurring_task_remains_unchanged(fixed_date, sample_tasks):
    # Arrange
    tasks = [sample_tasks[3]]
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[0].done is False
    assert tasks == original_tasks

@pytest.mark.parametrize("interval", [None, 0, -3, "3", 2.5])
def test_recurring_task_with_invalid_interval(
    fixed_date, sample_tasks, interval
):
    # Arrange
    tasks = [sample_tasks[2]]
    tasks[0].target_interval_days = interval
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[0].done is True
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
    tasks[0].completed_dates = [] if last_completed is None else [last_completed]
    original_tasks = deepcopy(tasks)

    # Act
    updated = task_service.update_recurring_tasks(tasks)

    # Assert
    assert updated is False
    assert tasks[0].done is True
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
    assert isinstance(task, Task)
    assert UUID(task.id).version == 4
    assert task.to_record() == {
        "title": "Exercise",
        "id": task.id,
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
    task.completed_dates.append("2027-01-18")
    assert second_task.completed_dates == []


def test_create_task_rejects_invalid_date():
    with pytest.raises(ValueError):
        task_service.create_task("Read", "2027-02-30", "Personal", False)


def test_get_active_tasks_preserves_original_indices(sample_tasks):
    original_tasks = deepcopy(sample_tasks)
    assert task_service.get_active_tasks(sample_tasks) == [
        (0, sample_tasks[0]), (3, sample_tasks[3])
    ]
    assert sample_tasks == original_tasks


def test_complete_one_time_task(fixed_date, sample_task):
    expected_task = deepcopy(sample_task)
    expected_task.done = True
    expected_task.completed_dates = ["2027-01-18"]

    assert task_service.complete_task(sample_task) is True
    assert sample_task == expected_task


def test_complete_recurring_task(fixed_date, sample_tasks):
    task = sample_tasks[3]
    expected_task = deepcopy(task)
    expected_task.done = True
    expected_task.completed_dates.append("2027-01-18")

    assert task_service.complete_task(task) is True
    assert task == expected_task


def test_complete_already_done_task_does_not_duplicate_history(sample_tasks):
    task = sample_tasks[2]
    original_task = deepcopy(task)
    assert task_service.complete_task(task) is False
    assert task == original_task


def test_complete_task_with_empty_history_records_completion(fixed_date, sample_task):
    assert sample_task.completed_dates == []
    assert task_service.complete_task(sample_task) is True
    assert sample_task.completed_dates == ["2027-01-18"]


def test_remove_task_returns_removed_task(sample_tasks):
    original_tasks = deepcopy(sample_tasks)
    removed_task = task_service.remove_task(sample_tasks, 1)

    assert removed_task == original_tasks[1]
    assert sample_tasks == original_tasks[:1] + original_tasks[2:]


@pytest.mark.parametrize("index", [-1, 4])
def test_remove_task_rejects_invalid_index(sample_tasks, index):
    original_tasks = deepcopy(sample_tasks)
    with pytest.raises(IndexError):
        task_service.remove_task(sample_tasks, index)
    assert sample_tasks == original_tasks


@pytest.mark.parametrize("keyword", ["coding", "CODING", "  coding  "])
def test_find_matching_tasks_is_case_insensitive(sample_tasks, keyword):
    original_tasks = deepcopy(sample_tasks)
    assert task_service.find_matching_tasks(sample_tasks, keyword) == [
        (3, sample_tasks[3])
    ]
    assert sample_tasks == original_tasks


def test_find_matching_tasks_with_no_results(sample_tasks):
    assert task_service.find_matching_tasks(sample_tasks, "unmatched") == []


def test_find_matching_tasks_with_empty_keyword(sample_tasks):
    assert task_service.find_matching_tasks(sample_tasks, "") == list(
        enumerate(sample_tasks)
    )


def test_get_completion_history_returns_newest_record_first(sample_tasks):
    original_tasks = deepcopy(sample_tasks)
    histories = task_service.get_completion_history(sample_tasks)

    assert histories == [
        (task, list(reversed(task.completed_dates)))
        for task in sample_tasks[1:]
    ]
    assert sample_tasks == original_tasks


def test_get_completion_history_without_completions(sample_task):
    assert task_service.get_completion_history([sample_task]) == []


def test_sort_tasks_places_undated_and_invalid_due_dates_last(sample_task):
    missing_due = replace(sample_task, title="Undated", due_date="N/A")
    invalid_due = replace(sample_task, title="Invalid", due_date="not-a-date")
    completed = replace(sample_task, title="Completed", done=True)
    tasks = [missing_due, completed, invalid_due, sample_task]

    assert task_service.sort_tasks(tasks) == [
        sample_task, missing_due, completed, invalid_due
    ]


def test_service_operations_require_no_interaction_or_storage(monkeypatch, capsys):
    def unexpected_io(*args, **kwargs):
        pytest.fail("Business logic must not access the CLI or storage")

    monkeypatch.setattr("builtins.input", unexpected_io)
    monkeypatch.setattr("storage.load_tasks", unexpected_io)
    monkeypatch.setattr("storage.save_tasks", unexpected_io)

    task = task_service.create_task(
        "Read", "2027-01-20", "Personal", False, created_date="2027-01-01"
    )
    tasks = [task]
    assert task_service.find_matching_tasks(tasks, "Read") == [(0, task)]
    assert task_service.sort_tasks(tasks) == [task]
    assert task_service.complete_task(task, completed_date="2027-01-18")
    assert task_service.get_completion_history(tasks) == [
        (task, ["2027-01-18"])
    ]
    assert task_service.remove_task(tasks, 0) == task
    assert tasks == []
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
