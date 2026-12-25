"""Terminal-specific formatting and rendering of individual tasks."""

from datetime import datetime

from colorama import Fore, Style

from constants import DATE_FORMAT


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
