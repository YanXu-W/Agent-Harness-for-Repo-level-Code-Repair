from todo_model import TodoItem


def format_todo(item: TodoItem):
    status = "done" if item.completed else "pending"
    result = f"{item.title} [{status}]"
    if item.due_date:
        result += f" due: {item.due_date}"
    return result