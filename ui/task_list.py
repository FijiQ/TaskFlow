from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QScrollArea, QSizePolicy, QCheckBox, QProgressBar
)
from PyQt6.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QColor, QPalette
from models import Task, Priority
from datetime import date
import db


PRIORITY_COLORS = {
    Priority.LOW:    "#6B7280",
    Priority.MEDIUM: "#3B82F6",
    Priority.HIGH:   "#F59E0B",
    Priority.URGENT: "#EF4444",
}


class TaskCard(QFrame):
    toggled = pyqtSignal(int)
    edit_requested = pyqtSignal(int)
    delete_requested = pyqtSignal(int)

    def __init__(self, task: Task, parent=None):
        super().__init__(parent)
        self.task = task
        self.setObjectName("task-card")
        self._build_ui()
        self._apply_style()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        # Top row: checkbox + title + priority badge + actions
        top = QHBoxLayout()
        top.setSpacing(10)

        self.check = QCheckBox()
        self.check.setChecked(self.task.completed)
        self.check.setFixedSize(20, 20)
        self.check.toggled.connect(lambda: self.toggled.emit(self.task.id))
        top.addWidget(self.check)

        # Title
        self.title_lbl = QLabel(self.task.title)
        self.title_lbl.setFont(QFont("SF Pro Text", 13, QFont.Weight.DemiBold))
        if self.task.completed:
            self.title_lbl.setStyleSheet("color: #4B5563; text-decoration: line-through;")
        else:
            self.title_lbl.setStyleSheet("color: #F9FAFB;")
        top.addWidget(self.title_lbl, 1)

        # Priority badge
        p_color = PRIORITY_COLORS[self.task.priority]
        prio_lbl = QLabel(self.task.priority.label().upper())
        prio_lbl.setFont(QFont("SF Pro Text", 9, QFont.Weight.Bold))
        prio_lbl.setStyleSheet(f"""
            color: {p_color};
            background-color: transparent;
            border: 1px solid {p_color};
            border-radius: 4px;
            padding: 1px 6px;
        """)
        top.addWidget(prio_lbl)

        # Recurrence badge
        if self.task.recurrence != "none":
            rec_lbl = QLabel("↻ " + self.task.recurrence.capitalize())
            rec_lbl.setFont(QFont("SF Pro Text", 9))
            rec_lbl.setStyleSheet("""
                color: #7C3AED;
                background-color: transparent;
                border: 1px solid #7C3AED;
                border-radius: 4px;
                padding: 1px 6px;
            """)
            top.addWidget(rec_lbl)

        # Action buttons
        edit_btn = QPushButton("✎")
        edit_btn.setFixedSize(28, 28)
        edit_btn.setToolTip("Edit")
        edit_btn.setStyleSheet("""
            QPushButton { background: #1C1F2E; border: 1px solid #2D3148;
                          border-radius: 6px; color: #9CA3AF; font-size: 12px; }
            QPushButton:hover { background: #2D3148; color: #4F46E5; }
        """)
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.task.id))

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(28, 28)
        del_btn.setToolTip("Delete")
        del_btn.setStyleSheet("""
            QPushButton { background: #1C1F2E; border: 1px solid #2D3148;
                          border-radius: 6px; color: #9CA3AF; font-size: 11px; }
            QPushButton:hover { background: #2D1B1B; color: #EF4444; }
        """)
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self.task.id))

        top.addWidget(edit_btn)
        top.addWidget(del_btn)
        layout.addLayout(top)

        # Description
        if self.task.description:
            desc = QLabel(self.task.description)
            desc.setFont(QFont("SF Pro Text", 11))
            desc.setStyleSheet("color: #6B7280; padding-left: 30px;")
            desc.setWordWrap(True)
            layout.addWidget(desc)

        # Bottom row: deadline + tags + subtask progress
        bottom = QHBoxLayout()
        bottom.setSpacing(8)
        bottom.setContentsMargins(30, 0, 0, 0)

        if self.task.deadline:
            dl = self.task.deadline
            is_overdue = self.task.is_overdue
            color = "#EF4444" if is_overdue else "#9CA3AF"
            prefix = "⚠ " if is_overdue else "📅 "
            dl_lbl = QLabel(f"{prefix}{dl.strftime('%b %d, %Y')}")
            dl_lbl.setFont(QFont("SF Pro Text", 11))
            dl_lbl.setStyleSheet(f"color: {color};")
            bottom.addWidget(dl_lbl)

        for tag in self.task.tags[:3]:
            tag_lbl = QLabel(f"#{tag}")
            tag_lbl.setFont(QFont("SF Pro Text", 10))
            tag_lbl.setStyleSheet("""
                color: #4B5563;
                background-color: #1C1F2E;
                border-radius: 4px;
                padding: 1px 6px;
            """)
            bottom.addWidget(tag_lbl)

        bottom.addStretch()

        # Subtask progress
        done, total = self.task.subtask_progress
        if total > 0:
            sub_bar = QProgressBar()
            sub_bar.setRange(0, total)
            sub_bar.setValue(done)
            sub_bar.setTextVisible(False)
            sub_bar.setFixedSize(80, 6)
            sub_bar.setStyleSheet("""
                QProgressBar { background: #2D3148; border-radius: 3px; border: none; }
                QProgressBar::chunk { background: #10B981; border-radius: 3px; }
            """)
            sub_lbl = QLabel(f"{done}/{total}")
            sub_lbl.setFont(QFont("SF Pro Text", 10))
            sub_lbl.setStyleSheet("color: #6B7280;")
            bottom.addWidget(sub_bar)
            bottom.addWidget(sub_lbl)

        if self.task.deadline or self.task.tags or self.task.subtasks:
            layout.addLayout(bottom)

    def _apply_style(self):
        border_color = PRIORITY_COLORS[self.task.priority] if not self.task.completed else "#1C1F2E"
        opacity = "0.5" if self.task.completed else "1.0"
        self.setStyleSheet(f"""
            QFrame#task-card {{
                background-color: #141722;
                border-radius: 12px;
                border-left: 3px solid {border_color};
                border-top: 1px solid #1E2130;
                border-right: 1px solid #1E2130;
                border-bottom: 1px solid #1E2130;
            }}
            QFrame#task-card:hover {{
                background-color: #1A1E2C;
            }}
        """)


class TaskListWidget(QWidget):
    task_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("task-list")
        self.setStyleSheet("QWidget#task-list { background-color: #0F1117; }")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Filter bar
        filter_bar = QWidget()
        filter_bar.setStyleSheet("background-color: #0F1117;")
        filter_layout = QHBoxLayout(filter_bar)
        filter_layout.setContentsMargins(24, 16, 24, 8)
        filter_layout.setSpacing(8)

        self.filter_btns: dict[str, QPushButton] = {}
        for label in ["Все", "Активные", "Выполненные", "Просроченные"]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setChecked(label == "All")
            btn.setFont(QFont("SF Pro Text", 12))
            btn.clicked.connect(lambda _, l=label: self._set_filter(l))
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent; border: none;
                    color: #6B7280; padding: 6px 12px; border-radius: 6px;
                }
                QPushButton:checked {
                    background-color: #1C1F2E; color: #F9FAFB;
                }
                QPushButton:hover:!checked { color: #9CA3AF; }
            """)
            filter_layout.addWidget(btn)
            self.filter_btns[label] = btn

        filter_layout.addStretch()
        layout.addWidget(filter_bar)

        # Scroll area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea { background-color: #0F1117; border: none; }
            QScrollBar:vertical { background: #0F1117; width: 6px; }
            QScrollBar::handle:vertical { background: #2D3148; border-radius: 3px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self.container = QWidget()
        self.container.setStyleSheet("background-color: #0F1117;")
        self.cards_layout = QVBoxLayout(self.container)
        self.cards_layout.setContentsMargins(24, 8, 24, 24)
        self.cards_layout.setSpacing(8)
        self.cards_layout.addStretch()

        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

        self._current_filter = "Все"

    def _set_filter(self, label: str):
        self._current_filter = label
        for lbl, btn in self.filter_btns.items():
            btn.setChecked(lbl == label)
        self.refresh()

    def refresh(self, tasks: list[Task] = None):
        if tasks is None:
            tasks = db.get_all_tasks()

        f = self._current_filter
        if f == "Активные":
            tasks = [t for t in tasks if not t.completed]
        elif f == "Выполненные":
            tasks = [t for t in tasks if t.completed]
        elif f == "Просроченные":
            tasks = [t for t in tasks if t.is_overdue]

        # Clear existing cards
        while self.cards_layout.count() > 1:
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not tasks:
            empty = QLabel("Задач нет ✓")
            empty.setFont(QFont("SF Pro Text", 14))
            empty.setStyleSheet("color: #2D3148;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cards_layout.insertWidget(0, empty)
            return

        for task in tasks:
            card = TaskCard(task)
            card.toggled.connect(self._on_toggle)
            card.edit_requested.connect(self._on_edit)
            card.delete_requested.connect(self._on_delete)
            self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)

    def _on_toggle(self, task_id: int):
        db.toggle_task(task_id)
        self.refresh()
        self.task_changed.emit()

    def _on_edit(self, task_id: int):
        from ui.task_dialog import TaskDialog
        task = db.get_task(task_id)
        dialog = TaskDialog(task, self)
        if dialog.exec():
            updated = dialog.get_task()
            if updated:
                db.update_task(updated)
                self.refresh()
                self.task_changed.emit()

    def _on_delete(self, task_id: int):
        db.delete_task(task_id)
        self.refresh()
        self.task_changed.emit()
