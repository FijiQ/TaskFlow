from dataclasses import dataclass, field
from datetime import datetime, date
from enum import IntEnum
from typing import Optional


class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4

    def label(self) -> str:
        return {1: "Низкий", 2: "Средний", 3: "Высокий", 4: "Срочно"}[self.value]

    def color(self) -> str:
        return {
            1: "#6B7280",
            2: "#3B82F6",
            3: "#F59E0B",
            4: "#EF4444",
        }[self.value]


class Recurrence(str):
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


@dataclass
class Subtask:
    id: Optional[int]
    task_id: int
    title: str
    completed: bool = False


@dataclass
class Task:
    id: Optional[int]
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    deadline: Optional[date] = None
    recurrence: str = Recurrence.NONE
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    tags: list[str] = field(default_factory=list)
    subtasks: list[Subtask] = field(default_factory=list)

    @property
    def is_overdue(self) -> bool:
        if self.deadline and not self.completed:
            return self.deadline < date.today()
        return False

    @property
    def subtask_progress(self) -> tuple[int, int]:
        """Returns (completed, total) subtasks."""
        if not self.subtasks:
            return (0, 0)
        done = sum(1 for s in self.subtasks if s.completed)
        return (done, len(self.subtasks))
