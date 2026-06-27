from dataclasses import dataclass
from typing import Optional


@dataclass
class TodoItem:
    title: str
    completed: bool = False
    due_date: Optional[str] = None