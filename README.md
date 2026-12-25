# Smart Task Manager

A modular Python command-line task manager that goes beyond a traditional to-do list by supporting recurring tasks, rule-based recommendations, completion history, and productivity statistics.

## Overview

The Smart Task Manager is a command-line productivity application built in Python. Users can create and organise tasks, assign due dates and categories, manage recurring tasks, and view personalised recommendations based on their task history. The application also tracks completion history and provides productivity statistics, helping users better understand and maintain their habits over time.

## Features

- Create, search, and delete tasks with due dates and categories.
- Support for recurring tasks with user-defined target completion intervals.
- Automatic recurring task reset when the next completion is due.
- Rule-based task recommendations based on recurring task history.
- Completion history tracking for both one-time and recurring tasks.
- Productivity statistics, including category breakdowns and completion activity.
- Persistent local task storage using JSON.
- Modular architecture with separate services for storage, task management, recommendations, and statistics.

## Screenshots

### Main Menu

![Main Menu](screenshots/main-menu.jpeg)

### Task List and Recommendations

![Task List and Recommendations](screenshots/view-tasks.jpeg)

### Adding a Task

![Adding a Task](screenshots/add-task.jpeg)

### Statistics

![Statistics](screenshots/statistics.jpeg)

### Completion History

![Completion History](screenshots/completion-history.jpeg)

## Architecture

The project follows a modular architecture, with each module responsible for a specific part of the application.

```text
src/
├── task_manager.py            # CLI interface and application entry point
├── task_service.py            # Core task and recurring-task logic
├── task_model.py              # Typed task model and JSON conversion
├── task_display.py            # Terminal-specific formatting and display
├── recommendation_service.py  # Rule-based recommendation logic
├── statistics_service.py      # Productivity statistics
├── storage.py                 # JSON data persistence
└── constants.py               # Shared constants
```

This separation of responsibilities keeps the codebase easier to understand, test, and extend without placing all of the application logic in one file. Core task operations can be called without terminal input, printed output, or persistent storage; the CLI coordinates those operations and saves the results. Application startup loads tasks only when the program is run.

Tasks use a Python dataclass with a persistent UUID. The completion history
is the source of truth for the last completion date. JSON conversion is
handled at the storage boundary; service functions operate on Task objects
rather than raw dictionaries.

### Existing task data

The application still stores a JSON list in `src/tasks.json`. When loading
an older file, it assigns IDs to tasks that do not have them, retains existing
IDs, and keeps the original records in a local pre-migration backup
(`tasks.json.pre-model-*.bak`). The derived last-completion field remains in
JSON for compatibility with earlier releases. Saves use a temporary file and
replacement to avoid truncating the previous file if a write fails.

If a file contains conflicting completion dates, duplicate IDs, or unknown
fields, migration stops without overwriting the source file. Keep the
original and review the conflicting record. Backups and temporary storage
files are ignored by Git. Avoid running multiple instances against the same
task file; concurrent updates are not supported.

## Installation

Requires Python 3.10 or newer.

1. Clone the repository.

```bash
git clone <repository-url>
```

2. Navigate to the project directory.

```bash
cd task-manager-repo
```

3. Install the project dependencies.

```bash
pip install -r requirements.txt
```

4. Run the application.

```bash
python src/task_manager.py
```

## Automated Testing

Install development dependencies and run the test suite from the repository root:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

Tests use artificial task data and isolated temporary storage. See
[known issues and technical debt](docs/known-issues.md) for tracked limitations,
including behaviours deliberately reproduced by baseline tests.

## Usage

After launching the application, users can create and manage tasks through an interactive command-line menu. Tasks are assigned due dates and categories, and can be marked as completed or deleted when no longer needed.

Recurring tasks automatically become active again once their target completion interval has passed. The application also provides task recommendations, completion history, and productivity statistics to help users maintain consistent habits over time.

## Technologies Used

- **Python** – Core programming language.
- **Colorama** – Terminal text formatting and coloured output.
- **JSON** – Persistent local storage for task data.
- **Git & GitHub** – Version control and project management.

## Design Reasoning

The project was designed with a modular architecture to separate responsibilities across multiple files rather than placing all functionality in a single script. This improves readability, maintainability, and makes future enhancements easier to implement.

Business logic for task management, recommendations, statistics, and data persistence is isolated into dedicated service modules, while the main application focuses on user interaction and coordinating these components. This structure reduces coupling between different parts of the application and keeps each module focused on a specific responsibility.

The recommendation system was also designed as an independent component, making it possible to extend or replace its underlying logic in the future without requiring changes to the rest of the application.

## What I Learned

Developing this project strengthened both my technical skills and my understanding of software design. It gave me practical experience applying JSON for persistent local data storage, `datetime` for handling due dates and recurring task intervals, and Colorama for improving the readability of terminal output.

The project also gave me experience designing rule-based recommendation logic, calculating productivity statistics from stored task data, and tracking completion history for both one-time and recurring tasks. Structuring the application into separate modules helped reinforce my understanding of designing software by giving different parts of an application distinct responsibilities. It also demonstrated how separate modules can communicate effectively while remaining easier to maintain and extend than a single file containing all of the application's functionality.

The project also reinforced the importance of incremental development, testing changes as they were introduced, and using Git to track the evolution of the codebase through focused, meaningful commits.

## License

This project is licensed under the MIT License. See the `LICENSE` file for more information.
