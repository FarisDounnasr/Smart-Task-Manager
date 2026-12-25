import pytest
import storage
from task_model import Task


@pytest.fixture
def isolated_storage(tmp_path, monkeypatch):
    test_file = tmp_path / "tasks.json"
    monkeypatch.setattr(storage, "TASKS_FILE", test_file)
    return test_file


@pytest.fixture
def sample_task():
    return Task(
        title="Read a book",
        due_date="2027-01-10",
        category="Personal",
        created_date="2026-01-01",
    )


@pytest.fixture
def sample_tasks():
    return [
        Task(
            title="Read a book",
            due_date="2027-01-10",
            category="Personal",
            created_date="2027-01-01",
        ),
        Task(
            title="Finish assignment",
            done=True,
            due_date="2027-01-05",
            category="Study",
            created_date="2027-01-05",
            completed_dates=["2027-01-05"],
        ),
        Task(
            title="Exercise",
            done=True,
            due_date="2027-01-15",
            category="Health",
            is_recurring=True,
            target_interval_days=3,
            created_date="2027-01-01",
            completed_dates=["2027-01-10", "2027-01-12", "2027-01-15"],
        ),
        Task(
            title="Practice coding",
            due_date="2027-01-20",
            category="Career",
            is_recurring=True,
            target_interval_days=2,
            created_date="2027-01-01",
            completed_dates=["2027-01-14", "2027-01-16"],
        ),
    ]
