import pytest
import storage


@pytest.fixture
def isolated_storage(tmp_path, monkeypatch):
    test_file = tmp_path / "tasks.json"
    monkeypatch.setattr(storage, "TASKS_FILE", test_file)
    return test_file

@pytest.fixture
def sample_task():
    return {
        "title": "Read a book",
        "done": False,
        "due_date": "2027-01-10",
        "category": "Personal",
        "is_recurring": False,
        "target_interval_days": None,
        "created_date": "2026-01-01",
        "completed_dates": [],
        "last_completed_date": None
    }

@pytest.fixture
def sample_tasks():
    return [
        {
            "title": "Read a book",
            "done": False,
            "due_date": "2027-01-10",
            "category": "Personal",
            "is_recurring": False,
            "target_interval_days": None,
            "created_date": "2027-01-01",
            "completed_dates": [],
            "last_completed_date": None
        },
        {
            "title": "Finish assignment",
            "done": True,
            "due_date": "2027-01-05",
            "category": "Study",
            "is_recurring": False,
            "target_interval_days": None,
            "created_date": "2027-01-05",
            "completed_dates": ["2027-01-05"],
            "last_completed_date": None
        },
        {
            "title": "Exercise",
            "done": True,
            "due_date": "2027-01-15",
            "category": "Health",
            "is_recurring": True,
            "target_interval_days": 3,
            "created_date": "2027-01-01",
            "completed_dates": ["2027-01-10", "2027-01-12", "2027-01-15"],
            "last_completed_date": "2027-01-15"
        },
        {
            "title": "Practice coding",
            "done": False,
            "due_date": "2027-01-20",
            "category": "Career",
            "is_recurring": True,
            "target_interval_days": 2,
            "created_date": "2027-01-01",
            "completed_dates": ["2027-01-14", "2027-01-16"],
            "last_completed_date": "2027-01-16"
        }
    ]