import re
import runpy
from copy import deepcopy
from datetime import datetime

import pytest
import storage

@pytest.fixture
def fixed_completion_date(isolated_storage, monkeypatch):
    import task_service

    class FixedDatetime(datetime):
        @classmethod
        def today(cls):
            return cls(2027, 1, 18)

    monkeypatch.setattr(task_service, "datetime", FixedDatetime)

    return "2027-01-18"

def test_add_valid_task(isolated_storage, monkeypatch):
    import task_manager

    # Arrange
    tasks = []

    responses = iter(["Read a book", "2027-01-10", "4", "n"])

    monkeypatch.setattr("builtins.input", lambda _: next(responses))

    # Act

    task_manager.add_task(tasks)

    # Assert
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Read a book"
    assert tasks[0]["due_date"] == "2027-01-10"
    assert tasks[0]["category"] == "Personal"
    assert tasks[0]["done"] is False
    assert tasks[0]["is_recurring"] is False
    assert tasks[0]["target_interval_days"] is None
    assert tasks[0]["completed_dates"] == []
    assert tasks[0]["last_completed_date"] is None

    saved_tasks = storage.load_tasks()
    assert saved_tasks == tasks


def test_add_task_with_invalid_date(isolated_storage, monkeypatch):
    import task_manager

    # Arrange
    tasks = []

    responses = iter(["Read a book", "2027-02-30"])

    monkeypatch.setattr("builtins.input", lambda _: next(responses))

    # Act
    task_manager.add_task(tasks)

    # Assert
    assert len(tasks) == 0
    assert not isolated_storage.exists()  # Ensure the file was not created


def test_add_recurring_task(isolated_storage, monkeypatch):
    import task_manager

    # Arrange
    tasks = []

    responses = iter(["Exercise", "2027-01-15", "1", "y", "3"])

    monkeypatch.setattr("builtins.input", lambda _: next(responses))

    # Act
    task_manager.add_task(tasks)

    # Assert
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Exercise"
    assert tasks[0]["due_date"] == "2027-01-15"
    assert tasks[0]["category"] == "Health"
    assert tasks[0]["done"] is False
    assert tasks[0]["is_recurring"] is True
    assert tasks[0]["target_interval_days"] == 3
    assert tasks[0]["completed_dates"] == []
    assert tasks[0]["last_completed_date"] is None

    saved_tasks = storage.load_tasks()
    assert saved_tasks == tasks

def test_mark_task_as_done(
    isolated_storage, monkeypatch, sample_task, fixed_completion_date
):
    import task_manager

    # Arrange
    tasks = [sample_task]
    storage.save_tasks(tasks)
    responses = iter(["1"])  # User selects the first task to mark as done
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    expected_date = fixed_completion_date

    # Act
    task_manager.mark_task_done(tasks)  # Mark the first task as done

    # Assert
    assert tasks[0]["done"] is True
    assert len(tasks) == 1
    assert tasks[0]["completed_dates"] == [expected_date]
    assert tasks[0]["last_completed_date"] is None
    saved_tasks = storage.load_tasks()
    assert saved_tasks == tasks


def test_mark_recurring_task_as_done(
    isolated_storage, monkeypatch, sample_tasks, fixed_completion_date
):
    import task_manager

    # Arrange
    tasks = sample_tasks
    storage.save_tasks(tasks)
    responses = iter(["2"])  # User selects the second active task to mark as done
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    expected_date = fixed_completion_date
    original_history = tasks[3]["completed_dates"].copy()  # Copy the original completed dates
    original_tasks = deepcopy(tasks)  # Deep copy of the original tasks for comparison

    # Act
    task_manager.mark_task_done(tasks)

    # Assert
    assert len(tasks) == 4
    assert tasks[3]["done"] is True
    assert tasks[3]["completed_dates"] == original_history + [expected_date]
    assert tasks[3]["last_completed_date"] == expected_date
    assert tasks[:3] == original_tasks[:3]
    assert storage.load_tasks() == tasks

def test_delete_task(isolated_storage, monkeypatch, sample_tasks):
    import task_manager

    # Arrange
    tasks = sample_tasks
    storage.save_tasks(tasks)
    responses = iter(["2"])  # User selects the second task to delete
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    original_tasks = deepcopy(tasks)  # Deep copy of the original tasks for comparison

    # Act
    task_manager.delete_task(tasks)  # Delete the second task

    # Assert
    assert len(tasks) == 3  # Ensure one task was deleted
    assert all(task["title"] != "Finish assignment" for task in tasks)  # Ensure the deleted task is gone
    assert tasks == original_tasks[:1] + original_tasks[2:]
    saved_tasks = storage.load_tasks()
    assert saved_tasks == tasks


def test_delete_task_invalid_index(isolated_storage, monkeypatch, sample_tasks):
    import task_manager

    # Arrange
    tasks = sample_tasks
    storage.save_tasks(tasks)
    responses = iter(["5"])  # User selects an invalid index to delete
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    original_tasks = deepcopy(tasks)  # Deep copy of the original tasks for comparison

    # Act
    task_manager.delete_task(tasks)  # Attempt to delete a task with an invalid index

    # Assert
    assert len(tasks) == 4  # Ensure no task was deleted
    assert tasks == original_tasks  # Ensure the tasks remain unchanged
    saved_tasks = storage.load_tasks()
    assert saved_tasks == tasks

def test_search_tasks(isolated_storage, monkeypatch, sample_tasks, capsys):
    import task_manager

    # Arrange
    tasks = sample_tasks
    storage.save_tasks(tasks)
    responses = iter(["CODING"])  # User searches for tasks containing "CODING"
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    original_tasks = deepcopy(tasks)  # Deep copy of the original tasks for comparison

    # Act
    task_manager.search_tasks(tasks)  # Search for tasks containing "CODING"
    captured = capsys.readouterr()
    clean_output = re.sub(r"\x1b\[[0-9;]*m", "", captured.out)
    saved_tasks = storage.load_tasks()

    # Assert
    assert "Practice coding" in clean_output  # Ensure the matching task is printed
    assert "Read a book" not in clean_output  # Ensure non-matching tasks are not printed
    assert "Finish assignment" not in clean_output  # Ensure non-matching tasks are not printed
    assert "Exercise" not in clean_output  # Ensure non-matching tasks are not printed
    assert tasks == original_tasks  # Ensure the original tasks remain unchanged
    assert saved_tasks == tasks  # Ensure the saved tasks remain unchanged
    assert "Found 1 matching task(s):" in clean_output

def test_sort_tasks(sample_tasks):
    import task_service

    # Arrange
    tasks = sample_tasks
    tasks[0], tasks[3] = tasks[3], tasks[0]
    original_tasks = deepcopy(tasks)
    expected_titles = ["Read a book", "Practice coding", "Finish assignment", "Exercise"]

    # Act
    sorted_tasks = task_service.sort_tasks(tasks)

    # Assert
    assert len(sorted_tasks) == 4
    assert [task["title"] for task in sorted_tasks] == expected_titles
    assert tasks == original_tasks

@pytest.mark.parametrize(
    "operation", ["delete_task", "mark_task_done"]
)
def test_non_numeric_task_selection(
    isolated_storage, monkeypatch, sample_tasks, operation
):
    import task_manager

    # Arrange
    tasks = sample_tasks
    storage.save_tasks(tasks)
    original_tasks = deepcopy(tasks)

    monkeypatch.setattr("builtins.input", lambda _: "abc")

    # Act and Assert
    with pytest.raises(ValueError):
        getattr(task_manager, operation)(tasks)

    assert tasks == original_tasks
    assert storage.load_tasks() == original_tasks

def test_import_does_not_load_tasks_or_initialise_terminal(monkeypatch):
    def unexpected_startup(*args, **kwargs):
        pytest.fail("Module import must not perform application startup")

    monkeypatch.setattr(storage, "load_tasks", unexpected_startup)
    monkeypatch.setattr("colorama.init", unexpected_startup)

    # Execute the module in a fresh namespace, without calling main().
    runpy.run_module("task_manager", run_name="task_manager_import_test")


def test_main_loads_tasks_at_startup(isolated_storage, monkeypatch, sample_task, capsys):
    import task_manager

    storage.save_tasks([sample_task])
    responses = iter(["2", "1", "3", "7"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    monkeypatch.setattr(task_manager, "init", lambda **kwargs: None)

    task_manager.main()

    output = capsys.readouterr().out
    assert "Read a book" in output
    assert "Goodbye!" in output
    assert storage.load_tasks() == [sample_task]


def test_view_completion_history_prints_records_in_reverse_order(sample_tasks, capsys):
    import task_manager

    task_manager.view_completion_history(sample_tasks)
    output = capsys.readouterr().out

    assert "Exercise (3 completions)" in output
    assert "Read a book" not in output
    assert output.index("2027-01-15") < output.index("2027-01-12")
    assert output.index("2027-01-12") < output.index("2027-01-10")


def test_view_all_tasks_displays_sorted_order(sample_tasks, capsys):
    import task_manager

    sample_tasks[0], sample_tasks[3] = sample_tasks[3], sample_tasks[0]
    original_tasks = deepcopy(sample_tasks)

    task_manager.view_all_tasks(sample_tasks)
    output = capsys.readouterr().out.split("All Tasks", 1)[1]
    expected_titles = ["Read a book", "Practice coding", "Finish assignment", "Exercise"]
    positions = [output.index(title) for title in expected_titles]

    assert positions == sorted(positions)
    assert sample_tasks == original_tasks


def test_main_persists_recurring_reactivation(
    isolated_storage, monkeypatch, sample_tasks, fixed_completion_date
):
    import task_manager

    storage.save_tasks(sample_tasks)
    expected_tasks = deepcopy(sample_tasks)
    expected_tasks[2]["done"] = False

    monkeypatch.setattr("builtins.input", lambda _: "7")
    monkeypatch.setattr(task_manager, "init", lambda **kwargs: None)

    task_manager.main()

    assert storage.load_tasks() == expected_tasks
