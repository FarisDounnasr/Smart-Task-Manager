from datetime import datetime

from colorama import Fore, Style
import pytest

import task_display


@pytest.fixture
def fixed_date(monkeypatch):
    class FixedDatetime(datetime):
        @classmethod
        def today(cls):
            return cls(2027, 1, 18)

    monkeypatch.setattr(task_display, "datetime", FixedDatetime)


@pytest.mark.parametrize(
    "due_date, expected",
    [
        ("N/A", "no due date"),
        ("2027-02-30", "invalid date"),
        ("2027-01-25", "due in 7 days"),
        ("2027-01-18", f"{Fore.YELLOW}due today{Style.RESET_ALL}"),
        ("2027-01-16", f"{Fore.RED}overdue by 2 days{Style.RESET_ALL}"),
    ],
)
def test_get_due_text_preserves_existing_display(fixed_date, sample_task, due_date, expected):
    sample_task["due_date"] = due_date
    assert task_display.get_due_text(sample_task) == expected


def test_display_task_prints_title_and_category(fixed_date, sample_task, capsys):
    sample_task["due_date"] = "2027-01-25"

    task_display.display_task(sample_task, 0)

    assert capsys.readouterr().out == (
        f"1. Read a book [{Fore.RED}❌{Style.RESET_ALL}]"
        " - due in 7 days - Personal\n"
    )
