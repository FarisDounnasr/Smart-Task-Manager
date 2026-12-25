from copy import deepcopy

from statistics_service import get_statistics


def test_task_status_counts(sample_tasks):
    # Arrange
    original_tasks = deepcopy(sample_tasks)

    # Act
    statistics = get_statistics(sample_tasks)

    # Assert
    assert statistics["total"] == 4
    assert statistics["completed"] == 2
    assert statistics["active"] == 2
    assert statistics["recurring"] == 2
    assert statistics["one_time"] == 2
    assert sample_tasks == original_tasks

def test_total_historical_completions(sample_tasks):
    # Arrange
    original_tasks = deepcopy(sample_tasks)

    # Act
    statistics = get_statistics(sample_tasks)

    # Assert
    assert statistics["total_completions"] == 6
    assert sample_tasks == original_tasks

def test_category_completion_counts(sample_tasks):
    # Arrange
    expected_counts = {
        "Personal": 0,
        "Study": 1,
        "Health": 3,
        "Career": 2
    }

    # Act
    statistics = get_statistics(sample_tasks)

    # Assert
    assert statistics["category_counts"] == expected_counts

def test_most_active_category(sample_tasks):
    # Act
    statistics = get_statistics(sample_tasks)

    # Assert
    assert statistics["most_active_category"] == ("Health", 3)

def test_uncategorized_task_statistics(sample_tasks):
    # Arrange
    task = sample_tasks[1]
    task["category"] = None

    # Act
    statistics = get_statistics([task])

    # Assert
    assert statistics["total"] == 1
    assert statistics["total_completions"] == 1
    assert statistics["category_counts"] == {"Uncategorized": 1}
    assert statistics["most_active_category"] == ("Uncategorized", 1)

def test_shared_category_completion_counts(sample_tasks):
    # Arrange
    tasks = sample_tasks
    tasks[3]["category"] = "Health"

    # Act
    statistics = get_statistics(tasks)

    # Assert
    assert statistics["category_counts"] == {
        "Personal": 0,
        "Study": 1,
        "Health": 5
    }
    assert statistics["most_active_category"] == ("Health", 5)
    assert statistics["total_completions"] == 6

def test_statistics_without_completions(sample_task):
    # Arrange
    tasks = [sample_task]

    # Act
    statistics = get_statistics(tasks)

    # Assert
    assert statistics["total"] == 1
    assert statistics["completed"] == 0
    assert statistics["active"] == 1
    assert statistics["total_completions"] == 0
    assert statistics["category_counts"] == {"Personal": 0}
    assert statistics["most_active_category"] == ("Personal", 0)

def test_statistics_with_empty_task_list():
    # Arrange
    tasks = []

    expected_statistics = {
        "total": 0,
        "completed": 0,
        "active": 0,
        "recurring": 0,
        "one_time": 0,
        "total_completions": 0,
        "category_counts": {},
        "most_active_category": None
    }

    # Act
    statistics = get_statistics(tasks)

    # Assert
    assert statistics == expected_statistics