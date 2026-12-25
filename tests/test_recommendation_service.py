from datetime import datetime
from copy import deepcopy

import pytest
import recommendation_service


@pytest.fixture
def fixed_date(monkeypatch):
    class FixedDatetime(datetime):
        @classmethod
        def today(cls):
            return cls(2027, 1, 18)

    monkeypatch.setattr(
        recommendation_service, "datetime", FixedDatetime
    )


def test_active_recurring_task_recommendations(fixed_date, sample_tasks):
    # Arrange
    original_tasks = deepcopy(sample_tasks)

    # Act
    recommendations = recommendation_service.get_recommended_tasks(
        sample_tasks
    )

    # Assert
    assert len(recommendations) == 1
    assert recommendations[0]["task"] == sample_tasks[3]
    assert isinstance(recommendations[0]["reason"], str)
    assert sample_tasks == original_tasks

def test_completed_recurring_task_not_recommended(
    fixed_date, sample_tasks
):
    # Arrange
    tasks = [sample_tasks[2]]
    original_tasks = deepcopy(tasks)

    # Act
    recommendations = recommendation_service.get_recommended_tasks(tasks)

    # Assert
    assert recommendations == []
    assert tasks == original_tasks

def test_non_recurring_tasks_not_recommended(fixed_date, sample_tasks):
    # Arrange
    tasks = [task for task in sample_tasks if not task["is_recurring"]]
    original_tasks = deepcopy(tasks)

    # Act
    recommendations = recommendation_service.get_recommended_tasks(tasks)

    # Assert
    assert recommendations == []
    assert tasks == original_tasks

def test_recommendation_reason_with_history_and_interval(
    fixed_date, sample_tasks
):
    # Arrange
    task = sample_tasks[3]

    expected_reason = (
        "Last completed 2 day(s) ago. "
        "Target interval is every 2 day(s)."
    )

    # Act
    reason = recommendation_service.get_recommendation_reason(task)

    # Assert
    assert reason == expected_reason

def test_recommendation_reason_with_history_only(
    fixed_date, sample_tasks
):
    # Arrange
    task = sample_tasks[3]
    task["target_interval_days"] = None

    expected_reason = "Last completed 2 day(s) ago."

    # Act
    reason = recommendation_service.get_recommendation_reason(task)

    # Assert
    assert reason == expected_reason

def test_recommendation_reason_with_interval_only(
    fixed_date, sample_tasks
):
    # Arrange
    task = sample_tasks[3]
    task["completed_dates"] = []
    task["last_completed_date"] = None

    expected_reason = "Target interval is every 2 day(s)."

    # Act
    reason = recommendation_service.get_recommendation_reason(task)

    # Assert
    assert reason == expected_reason

def test_recommendation_reason_without_history_or_interval(
    fixed_date, sample_tasks
):
    # Arrange
    task = sample_tasks[3]
    task["completed_dates"] = []
    task["last_completed_date"] = None
    task["target_interval_days"] = None

    expected_reason = "This recurring task has not been completed yet."

    # Act
    reason = recommendation_service.get_recommendation_reason(task)

    # Assert
    assert reason == expected_reason

def test_multiple_eligible_tasks_recommended(fixed_date, sample_tasks):
    # Arrange
    tasks = sample_tasks
    tasks[2]["done"] = False
    original_tasks = deepcopy(tasks)

    # Act
    recommendations = recommendation_service.get_recommended_tasks(tasks)

    # Assert
    assert len(recommendations) == 2

    assert [item["task"] for item in recommendations] == [
        tasks[2],
        tasks[3]
    ]

    assert all(item["reason"] for item in recommendations)
    assert tasks == original_tasks

def test_recommendations_with_empty_task_list(fixed_date):
    # Arrange
    tasks = []

    # Act
    recommendations = recommendation_service.get_recommended_tasks(tasks)

    # Assert
    assert recommendations == []
    assert tasks == []

def test_recommendation_with_invalid_completion_date(
    fixed_date, sample_tasks
):
    # Arrange
    tasks = [sample_tasks[3]]
    tasks[0]["last_completed_date"] = "invalid-date"
    original_tasks = deepcopy(tasks)

    # Act and Assert
    with pytest.raises(ValueError):
        recommendation_service.get_recommended_tasks(tasks)

    assert tasks == original_tasks