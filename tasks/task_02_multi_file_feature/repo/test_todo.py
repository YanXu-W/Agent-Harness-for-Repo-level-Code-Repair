from todo_model import TodoItem
from todo_service import format_todo


def test_format_without_due_date():
    item = TodoItem(title="write README", completed=False)
    assert format_todo(item) == "write README [pending]"


def test_format_with_due_date():
    item = TodoItem(title="submit demo", completed=False, due_date="2026-06-30")
    assert format_todo(item) == "submit demo [pending] due: 2026-06-30"