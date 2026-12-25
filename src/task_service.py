from datetime import date, datetime

from constants import DATE_FORMAT
from task_model import Task


def validate_due_date(due_date: str) -> None:
    """Raise ValueError if the due date cannot be parsed."""
    datetime.strptime(due_date, DATE_FORMAT).date()


def create_task(
    title: str, due_date: str, category: str | None, is_recurring: bool,
    target_interval_days: int | None = None,
    *, created_date: str | None = None
) -> Task:
    """Construct a task from supplied values without saving or printing it."""
    validate_due_date(due_date)
    if created_date is None:
        created_date = datetime.today().strftime(DATE_FORMAT)

    return Task(
        title=title,
        due_date=due_date,
        category=category,
        is_recurring=is_recurring,
        target_interval_days=target_interval_days,
        created_date=created_date,
    )


def get_active_tasks(tasks: list[Task]) -> list[tuple[int, Task]]:
    """Return active tasks paired with their original list positions."""
    return [
        (index, task) for index, task in enumerate(tasks) if not task.done
    ]


def complete_task(task: Task, *, completed_date: str | None = None) -> bool:
    """Record a completion; return False if the task is already completed."""
    if task.done:
        return False

    if completed_date is None:
        completed_date = datetime.today().strftime(DATE_FORMAT)

    task.done = True
    task.completed_dates.append(completed_date)

    return True


def remove_task(tasks: list[Task], index: int) -> Task:
    """Remove and return the task at a valid zero-based position."""
    if not 0 <= index < len(tasks):
        raise IndexError("Task index out of range")
    return tasks.pop(index)


def find_matching_tasks(tasks: list[Task], keyword: str) -> list[tuple[int, Task]]:
    """Return case-insensitive title matches with original list positions."""
    keyword = keyword.strip().lower()
    return [
        (index, task) for index, task in enumerate(tasks)
        if keyword in task.title.lower()
    ]


def get_completion_history(tasks: list[Task]) -> list[tuple[Task, list[str]]]:
    """Return tasks with completion dates, newest recorded entry first."""
    histories = []
    for task in tasks:
        history = task.completed_dates
        if history:
            histories.append((task, list(reversed(history))))
    return histories


def get_sort_key(task: Task) -> date:
    if task.done:
        return datetime.max.date()  # push completed tasks to the bottom
    due_str = task.due_date

    if due_str:
        try:
            return datetime.strptime(due_str, DATE_FORMAT).date()
        except ValueError:
            return datetime.max.date()  # push invalid dates down
    return datetime.max.date()  # push undated tasks down


def sort_tasks(tasks: list[Task]) -> list[Task]:
    """Return tasks ordered by due date without rearranging the input list."""
    return sorted(tasks, key=get_sort_key)


def update_recurring_tasks(tasks: list[Task]) -> bool:
    today = datetime.today().date()
    updated = False

    for task in tasks:
        if not task.is_recurring:
            continue

        if task.done is not True:
            continue

        interval = task.target_interval_days
        if not isinstance(interval, int) or interval < 1:
            continue

        last_completed = task.last_completed_date
        if not last_completed:
            continue

        try:
            last_completed_date = datetime.strptime(last_completed, DATE_FORMAT).date()
        except ValueError:
            continue

        days_since = (today - last_completed_date).days

        if days_since >= interval:
            task.done = False
            updated = True

    return updated
