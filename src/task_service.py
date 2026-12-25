from datetime import datetime

from colorama import Fore, Style

from constants import DATE_FORMAT

def validate_due_date(due_date):
    """Raise ValueError if the due date cannot be parsed."""
    datetime.strptime(due_date, DATE_FORMAT).date()


def create_task(
    title, due_date, category, is_recurring, target_interval_days=None,
    *, created_date=None
):
    """Construct a task from supplied values without saving or printing it."""
    validate_due_date(due_date)
    if created_date is None:
        created_date = datetime.today().strftime(DATE_FORMAT)

    return {
        "title": title,
        "done": False,
        "due_date": due_date,
        "category": category,
        "is_recurring": is_recurring,
        "target_interval_days": target_interval_days,
        "created_date": created_date,
        "completed_dates": [],
        "last_completed_date": None,
    }


def get_active_tasks(tasks):
    """Return active tasks paired with their original list positions."""
    return [(index, task) for index, task in enumerate(tasks)
            if not task.get("done")]


def complete_task(task, *, completed_date=None):
    """Record a completion; return False if the task is already completed."""
    if task.get("done"):
        return False

    if completed_date is None:
        completed_date = datetime.today().strftime(DATE_FORMAT)

    task["done"] = True
    task.setdefault("completed_dates", []).append(completed_date)
    if task.get("is_recurring"):
        task["last_completed_date"] = completed_date

    return True


def remove_task(tasks, index):
    """Remove and return the task at a valid zero-based position."""
    if not 0 <= index < len(tasks):
        raise IndexError("Task index out of range")
    return tasks.pop(index)


def find_matching_tasks(tasks, keyword):
    """Return case-insensitive title matches with original list positions."""
    keyword = keyword.strip().lower()
    return [(index, task) for index, task in enumerate(tasks)
            if keyword in task["title"].lower()]


def get_completion_history(tasks):
    """Return tasks with completion dates, newest recorded entry first."""
    histories = []
    for task in tasks:
        history = task.get("completed_dates", [])
        if history:
            histories.append((task, list(reversed(history))))
    return histories


def get_due_text(task):
    if task.get("done"):
        return f"{Fore.GREEN}completed{Style.RESET_ALL}"

    due_str = task.get("due_date", "N/A")

    if due_str == "N/A":
        return "no due date"

    try:
        due_date = datetime.strptime(due_str, DATE_FORMAT).date()
        today = datetime.today().date()
        days_left = (due_date - today).days

        if days_left > 3:
            return f"due in {days_left} days"
        elif days_left > 1:
            return f"{Fore.YELLOW}due in {days_left} days{Style.RESET_ALL}"
        elif days_left == 1:
            return f"{Fore.YELLOW}due tomorrow{Style.RESET_ALL}"
        elif days_left == 0:
            return f"{Fore.YELLOW}due today{Style.RESET_ALL}"
        else:
            return f"{Fore.RED}overdue by {-days_left} days{Style.RESET_ALL}"

    except ValueError:
        return "invalid date"
    
def get_status_text(task):
    if task["done"]:
        return f"{Fore.GREEN}✅{Style.RESET_ALL}"
    return f"{Fore.RED}❌{Style.RESET_ALL}"


def display_task(task, index, display_title=None):
    status = get_status_text(task)
    title = display_title if display_title is not None else task["title"]
    due_text = get_due_text(task)
    category = task.get("category")

    if category:
        print(f"{index + 1}. {title} [{status}] - {due_text} - {category}")
    else:
        print(f"{index + 1}. {title} [{status}] - {due_text}")

def update_recurring_tasks(tasks):
    today = datetime.today().date()
    updated = False

    for task in tasks:
        if not task.get("is_recurring"):
            continue

        if task.get("done") is not True:
            continue

        interval = task.get("target_interval_days")
        if not isinstance(interval, int) or interval < 1:
            continue

        last_completed = task.get("last_completed_date")
        if not last_completed:
            continue

        try:
            last_completed_date = datetime.strptime(last_completed, DATE_FORMAT).date()
        except ValueError:
            continue

        days_since = (today - last_completed_date).days

        if days_since >= interval:
            task["done"] = False
            updated = True

    return updated