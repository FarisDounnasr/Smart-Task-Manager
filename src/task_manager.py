from datetime import datetime

from colorama import Fore, Style, init

from recommendation_service import get_recommended_tasks
from statistics_service import get_statistics
from storage import load_tasks, save_tasks
from task_service import display_task, update_recurring_tasks
from constants import (
    CATEGORY_NONE,
    DATE_FORMAT,
    MENU_OPTION_ADD,
    MENU_OPTION_DELETE,
    MENU_OPTION_DONE,
    MENU_OPTION_EXIT,
    MENU_OPTION_SEARCH,
    MENU_OPTION_STATISTICS,
    MENU_OPTION_VIEW,
    RECURRING_INPUT_YES,
    VIEW_MENU_ALL_TASKS,
    VIEW_MENU_BACK,
    VIEW_MENU_COMPLETION_HISTORY,
)


def print_header(title):
    border = "=" * max(len(title) + 4, 24)
    print(f"\n{border}")
    print(title)
    print(border)


def print_success(message):
    print(f"Success: {message}")


def print_error(message):
    print(f"Error: {message}")


def print_labeled_value(label, value, width=24):
    print(f"{label:<{width}}{value}")


def get_sort_key(task):
    if task["done"]:
        return datetime.max.date()  # push completed tasks to the bottom
    due_str = task.get("due_date", "")

    if due_str:
        try:
            return datetime.strptime(due_str, DATE_FORMAT).date()
        except ValueError:
            return datetime.max.date()  # push invalid dates down
    return datetime.max.date()  # push undated tasks down



def show_menu():
    print_header("Task Manager")
    print(f"{MENU_OPTION_ADD}. Add Task")
    print(f"{MENU_OPTION_VIEW}. View Menu")
    print(f"{MENU_OPTION_DONE}. Mark Task as Done")
    print(f"{MENU_OPTION_DELETE}. Delete Task")
    print(f"{MENU_OPTION_SEARCH}. Search Tasks by Keyword")  
    print(f"{MENU_OPTION_STATISTICS}. View Statistics")
    print(f"{MENU_OPTION_EXIT}. Exit") 


def choose_category():
    categories = [
        "Health",
        "Study",
        "Career",
        "Personal",
        "Chores",
        "Social",
        "Other",
        CATEGORY_NONE,
    ]

    print_header("Choose a Category")
    for i, category in enumerate(categories, start=1):
        print(f"{i}. {category}")

    choice = input("Enter category number: ").strip()

    if not choice.isdigit():
        return None

    index = int(choice) - 1

    if 0 <= index < len(categories):
        selected = categories[index]
        return None if selected == CATEGORY_NONE else selected

    return None


def view_all_tasks(tasks):
    recommendations = get_recommended_tasks(tasks)

    if recommendations:
        print_header("Recommended Tasks")

        for recommendation in recommendations:
            recommended_task = recommendation["task"]
            print(f"• {recommended_task['title']}")
            print(f"  Reason: {recommendation['reason']}")

        print()

    if not tasks:
        print("No tasks yet.")
        return

    sorted_tasks = sorted(tasks, key=get_sort_key)

    print_header("All Tasks")

    for i, task in enumerate(sorted_tasks):
        display_task(task, i)


def search_tasks(tasks):
    keyword = input("Enter a keyword to search for: ").strip().lower()

    matching_tasks = []
    for i, task in enumerate(tasks):
        if keyword in task["title"].lower():
            matching_tasks.append((i, task))
        
    if not matching_tasks:
        print_header("Search Results")
        print("No tasks found matching that keyword.")
    else:
        print_header("Search Results")
        print(f"Found {len(matching_tasks)} matching task(s):")
        for i, task in matching_tasks:
            title = task["title"]

            title_lower = title.lower()
            start = title_lower.find(keyword)
            if start != -1:
                end = start + len(keyword)
                display_title = (
                    title[:start]
                    + f"{Fore.YELLOW}{title[start:end]}{Style.RESET_ALL}"
                    + title[end:]
                )
            else:
                display_title = title

            display_task(task, i, display_title)


def view_statistics(tasks):
    task_statistics = get_statistics(tasks)

    print_header("Current Task Status")
    print_labeled_value("Total tasks:", task_statistics["total"])
    print_labeled_value("Completed tasks:", task_statistics["completed"])
    print_labeled_value("Active tasks:", task_statistics["active"])
    print_labeled_value("Recurring tasks:", task_statistics["recurring"])
    print_labeled_value("One-time tasks:", task_statistics["one_time"])

    print_header("Completion Activity")
    print_labeled_value(
        "Total completions:",
        task_statistics["total_completions"]
    )

    if (
        task_statistics["most_active_category"]
        and task_statistics["total_completions"] > 0
    ):
        name, count = task_statistics["most_active_category"]
        print()
        print_labeled_value(
            "Most active category:",
            f"{name} ({count} completions)"
        )

    if (
        task_statistics["category_counts"]
        and task_statistics["total_completions"] > 0
    ):
        print_header("Category Breakdown")

        for category, count in sorted(
            task_statistics["category_counts"].items(),
            key=lambda item: item[1],
            reverse=True
        ):
            print_labeled_value(f"{category}:", count)


def view_menu(tasks):
    while True:
        print_header("View Options")
        print(f"{VIEW_MENU_ALL_TASKS}. View All Tasks")
        print(f"{VIEW_MENU_COMPLETION_HISTORY}. View Completion History")
        print(f"{VIEW_MENU_BACK}. Back")

        choice = input("Choose an option (1-3): ")

        if choice == VIEW_MENU_ALL_TASKS:
            view_all_tasks(tasks)

        elif choice == VIEW_MENU_COMPLETION_HISTORY:
            view_completion_history(tasks)

        elif choice == VIEW_MENU_BACK:
            break

        else:
            print_error("Please choose a valid option.")


def view_completion_history(tasks):
    print_header("Completion History")

    has_history = False

    for task in tasks:
        history = task.get("completed_dates", [])
        if not history:
            continue

        has_history = True
        count = len(history)

        title_with_count = f"{task.get('title')} ({count} completion{'s' if count != 1 else ''})"
        sep_length = max(len(title_with_count), 40)
        separator = "=" * sep_length

        print()
        print(separator)
        print(title_with_count)
        print(separator)

        for date in reversed(history):
            print(date)

    if not has_history:
        print("No completion history")


def add_task(tasks):
    title = input("Enter task title: ")
    due_date_str = input("Enter due date (YYYY-MM-DD): ")

    try:
        datetime.strptime(due_date_str, DATE_FORMAT).date()
    except ValueError:
        print_error("Please enter a valid date in YYYY-MM-DD format.")
        return

    category = choose_category()

    recurring_input = input("Is this a recurring task? (y/n): ").strip().lower()
    is_recurring = recurring_input == RECURRING_INPUT_YES

    target_interval_days = None

    if is_recurring:
        interval_input = input(
            "Optional starting interval in days (press Enter to skip): "
        ).strip()

        if interval_input:
            if interval_input.isdigit():
                target_interval_days = int(interval_input)
            else:
                print_error("Please enter a valid interval. The task will be added without a target interval.")

    task = {
        "title": title,
        "done": False,
        "due_date": due_date_str,
        "category": category,
        "is_recurring": is_recurring,
        "target_interval_days": target_interval_days,
        "created_date": datetime.today().strftime(DATE_FORMAT),
        "completed_dates": [],
        "last_completed_date": None
    }

    tasks.append(task)
    save_tasks(tasks)
    print_success(f"Task '{title}' added with due date {due_date_str}.")


def mark_task_done(tasks):
    available_tasks = [
        (i, task)
        for i, task in enumerate(tasks)
        if not task.get("done")
    ]

    if not available_tasks:
        print_error("There are no active tasks to complete.")
        return

    for display_index, (_, task) in enumerate(available_tasks, start=1):
        print(f"{display_index}. {task['title']}")

    index = int(input("Enter task number to mark as done: ")) - 1

    if 0 <= index < len(available_tasks):
        _, task = available_tasks[index]
        today = datetime.today().strftime(DATE_FORMAT)

        task["done"] = True

        if "completed_dates" not in task:
            task["completed_dates"] = []

        task["completed_dates"].append(today)

        if task.get("is_recurring"):
            task["last_completed_date"] = today
            save_tasks(tasks)
            print_success("Recurring task marked as completed for now.")
        else:
            save_tasks(tasks)
            print_success("Task marked as done.")
    else:
        print_error("Please enter a valid task number.")


def delete_task(tasks):
    for i, task in enumerate(tasks):
        print(f"{i+1}. {task['title']}")
    index = int(input("Enter task number to delete: ")) - 1
    if 0 <= index < len(tasks):
        removed = tasks.pop(index)
        save_tasks(tasks)
        print_success(f"Deleted task: {removed['title']}")
    else:
        print_error("Please enter a valid task number.")


def main():
    init(autoreset=True)
    tasks = load_tasks()

    if update_recurring_tasks(tasks):
        save_tasks(tasks)
    while True:
        show_menu()
        choice = input("Choose an option(1-7): ")
        if choice == MENU_OPTION_ADD:  
            add_task(tasks)
            
        elif choice == MENU_OPTION_VIEW:
           view_menu(tasks)

        elif choice == MENU_OPTION_DONE:
           mark_task_done(tasks)

        elif choice == MENU_OPTION_DELETE:
            delete_task(tasks)
        
        elif choice == MENU_OPTION_SEARCH:
            search_tasks(tasks)

        elif choice == MENU_OPTION_STATISTICS:
            view_statistics(tasks)

        elif choice == MENU_OPTION_EXIT:
            print("Goodbye!")
            break
        else:
            print_error("Please choose a valid option.")


if __name__ == "__main__":
    main()