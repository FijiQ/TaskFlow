from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QComboBox, QDateEdit, QPushButton, QCheckBox,
    QListWidget, QListWidgetItem, QWidget, QScrollArea,
    QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from models import Task, Subtask, Priority, Recurrence
from datetime import date
from typing import Optional


STYLE = """
QDialog {
    background-color: #0F1117;
    color: #E5E7EB;
}
QLabel {
    color: #9CA3AF;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
}
QLabel#title-label {
    color: #F9FAFB;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0px;
}
QLineEdit, QTextEdit {
    background-color: #1C1F2E;
    border: 1px solid #2D3148;
    border-radius: 8px;
    color: #F9FAFB;
    font-size: 13px;
    padding: 8px 12px;
    selection-background-color: #4F46E5;
}
QLineEdit:focus, QTextEdit:focus {
    border: 1px solid #4F46E5;
}
QComboBox {
    background-color: #1C1F2E;
    border: 1px solid #2D3148;
    border-radius: 8px;
    color: #F9FAFB;
    font-size: 13px;
    padding: 8px 12px;
    min-height: 36px;
}
QComboBox:focus { border: 1px solid #4F46E5; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background-color: #1C1F2E;
    border: 1px solid #2D3148;
    color: #F9FAFB;
    selection-background-color: #4F46E5;
}
QDateEdit {
    background-color: #1C1F2E;
    border: 1px solid #2D3148;
    border-radius: 8px;
    color: #F9FAFB;
    font-size: 13px;
    padding: 8px 12px;
    min-height: 36px;
}
QDateEdit:focus { border: 1px solid #4F46E5; }
QDateEdit::drop-down { border: none; }
QPushButton#save-btn {
    background-color: #4F46E5;
    border: none;
    border-radius: 8px;
    color: white;
    font-size: 13px;
    font-weight: 600;
    padding: 10px 24px;
    min-width: 100px;
}
QPushButton#save-btn:hover { background-color: #5B52F0; }
QPushButton#save-btn:pressed { background-color: #4338CA; }
QPushButton#cancel-btn {
    background-color: transparent;
    border: 1px solid #2D3148;
    border-radius: 8px;
    color: #9CA3AF;
    font-size: 13px;
    padding: 10px 24px;
    min-width: 100px;
}
QPushButton#cancel-btn:hover { background-color: #1C1F2E; color: #F9FAFB; }
QPushButton#add-sub-btn {
    background-color: #1C1F2E;
    border: 1px dashed #2D3148;
    border-radius: 6px;
    color: #6B7280;
    font-size: 12px;
    padding: 6px;
}
QPushButton#add-sub-btn:hover { border-color: #4F46E5; color: #4F46E5; }
QCheckBox { color: #F9FAFB; font-size: 13px; spacing: 8px; }
QCheckBox::indicator {
    width: 16px; height: 16px;
    border-radius: 4px;
    border: 2px solid #2D3148;
    background: #1C1F2E;
}
QCheckBox::indicator:checked {
    background-color: #4F46E5;
    border-color: #4F46E5;
    image: none;
}
QFrame#separator {
    background-color: #1C1F2E;
    border: none;
    max-height: 1px;
}
"""


class SubtaskRow(QWidget):
    def __init__(self, subtask: Optional[Subtask] = None, parent=None):
        super().__init__(parent)
        self.subtask = subtask
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(8)

        self.check = QCheckBox()
        self.check.setChecked(subtask.completed if subtask else False)
        self.check.setFixedWidth(20)

        self.edit = QLineEdit()
        self.edit.setPlaceholderText("Название подзадачи...")
        if subtask:
            self.edit.setText(subtask.title)

        self.delete_btn = QPushButton("✕")
        self.delete_btn.setFixedSize(24, 24)
        self.delete_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #6B7280; font-size: 11px; border-radius: 4px; }
            QPushButton:hover { color: #EF4444; background: #2D1B1B; }
        """)
        self.delete_btn.clicked.connect(self.deleteLater)

        layout.addWidget(self.check)
        layout.addWidget(self.edit)
        layout.addWidget(self.delete_btn)

    def get_subtask_data(self) -> Optional[Subtask]:
        title = self.edit.text().strip()
        if not title:
            return None
        return Subtask(
            id=self.subtask.id if self.subtask else None,
            task_id=0,
            title=title,
            completed=self.check.isChecked(),
        )


class TaskDialog(QDialog):
    def __init__(self, task: Optional[Task] = None, parent=None):
        super().__init__(parent)
        self.task = task
        self.setStyleSheet(STYLE)
        self.setModal(True)
        self.setMinimumWidth(520)
        self.setWindowTitle("Редактировать задачу" if task else "Новая задача")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)

        self._build_ui()
        if task:
            self._populate(task)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(20)

        # Header
        title_lbl = QLabel("Редактировать задачу" if self.task else "Новая задача")
        title_lbl.setObjectName("title-label")
        title_lbl.setFont(QFont("SF Pro Display", 16, QFont.Weight.Bold))
        layout.addWidget(title_lbl)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFixedHeight(1)
        layout.addWidget(sep)

        # Title
        layout.addWidget(self._label("Название задачи"))
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Что нужно сделать?")
        self.title_edit.setMinimumHeight(40)
        layout.addWidget(self.title_edit)

        # Description
        layout.addWidget(self._label("Описание"))
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Дополнительные детали...")
        self.desc_edit.setMaximumHeight(80)
        layout.addWidget(self.desc_edit)

        # Priority + Deadline row
        row = QHBoxLayout()
        row.setSpacing(12)

        col1 = QVBoxLayout()
        col1.setSpacing(6)
        col1.addWidget(self._label("Приоритет"))
        self.priority_combo = QComboBox()
        for p in Priority:
            self.priority_combo.addItem(f"{'●' * p.value}  {p.label()}", p)
        self.priority_combo.setCurrentIndex(1)
        col1.addWidget(self.priority_combo)

        col2 = QVBoxLayout()
        col2.setSpacing(6)
        col2.addWidget(self._label("Дедлайн"))
        self.deadline_edit = QDateEdit()
        self.deadline_edit.setCalendarPopup(True)
        self.deadline_edit.setDate(QDate.currentDate())
        self.deadline_edit.setSpecialValueText("Без дедлайна")
        self.deadline_edit.setMinimumDate(QDate(2000, 1, 1))
        col2.addWidget(self.deadline_edit)

        col3 = QVBoxLayout()
        col3.setSpacing(6)
        col3.addWidget(self._label("Повтор"))
        self.recur_combo = QComboBox()
        for label, val in [("Нет", "none"), ("Каждый день", "daily"),
                            ("Каждую неделю", "weekly"), ("Каждый месяц", "monthly")]:
            self.recur_combo.addItem(label, val)
        col3.addWidget(self.recur_combo)

        row.addLayout(col1)
        row.addLayout(col2)
        row.addLayout(col3)
        layout.addLayout(row)

        # Tags
        layout.addWidget(self._label("Теги (через запятую)"))
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("работа, личное, срочно...")
        self.tags_edit.setMinimumHeight(40)
        layout.addWidget(self.tags_edit)

        # Subtasks
        layout.addWidget(self._label("Подзадачи"))
        self.subtask_container = QVBoxLayout()
        self.subtask_container.setSpacing(4)
        layout.addLayout(self.subtask_container)

        add_sub_btn = QPushButton("+ Добавить подзадачу")
        add_sub_btn.setObjectName("add-sub-btn")
        add_sub_btn.clicked.connect(self._add_subtask_row)
        layout.addWidget(add_sub_btn)

        # No deadline checkbox
        self.no_deadline_check = QCheckBox("Без дедлайна")
        self.no_deadline_check.setChecked(True)
        self.no_deadline_check.toggled.connect(self._toggle_deadline)
        layout.addWidget(self.no_deadline_check)
        self.deadline_edit.setEnabled(False)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel = QPushButton("Отмена")
        cancel.setObjectName("cancel-btn")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Сохранить")
        save.setObjectName("save-btn")
        save.clicked.connect(self._save)
        btn_row.addWidget(cancel)
        btn_row.addWidget(save)
        layout.addLayout(btn_row)

    def _label(self, text: str) -> QLabel:
        lbl = QLabel(text.upper())
        lbl.setFont(QFont("SF Pro Text", 10, QFont.Weight.DemiBold))
        return lbl

    def _toggle_deadline(self, checked: bool):
        self.deadline_edit.setEnabled(not checked)

    def _add_subtask_row(self, subtask: Optional[Subtask] = None):
        row = SubtaskRow(subtask, self)
        self.subtask_container.addWidget(row)

    def _populate(self, task: Task):
        self.title_edit.setText(task.title)
        self.desc_edit.setPlainText(task.description)

        for i in range(self.priority_combo.count()):
            if self.priority_combo.itemData(i) == task.priority:
                self.priority_combo.setCurrentIndex(i)
                break

        if task.deadline:
            self.no_deadline_check.setChecked(False)
            self.deadline_edit.setEnabled(True)
            self.deadline_edit.setDate(QDate(task.deadline.year, task.deadline.month, task.deadline.day))

        for i in range(self.recur_combo.count()):
            if self.recur_combo.itemData(i) == task.recurrence:
                self.recur_combo.setCurrentIndex(i)
                break

        self.tags_edit.setText(", ".join(task.tags))

        for sub in task.subtasks:
            self._add_subtask_row(sub)

    def _save(self):
        title = self.title_edit.text().strip()
        if not title:
            self.title_edit.setStyleSheet("border: 1px solid #EF4444;")
            return

        deadline = None
        if not self.no_deadline_check.isChecked():
            qd = self.deadline_edit.date()
            deadline = date(qd.year(), qd.month(), qd.day())

        tags = [t.strip() for t in self.tags_edit.text().split(",") if t.strip()]

        subtasks = []
        for i in range(self.subtask_container.count()):
            widget = self.subtask_container.itemAt(i).widget()
            if isinstance(widget, SubtaskRow):
                sub = widget.get_subtask_data()
                if sub:
                    subtasks.append(sub)

        self.result_task = Task(
            id=self.task.id if self.task else None,
            title=title,
            description=self.desc_edit.toPlainText(),
            priority=self.priority_combo.currentData(),
            deadline=deadline,
            recurrence=self.recur_combo.currentData(),
            completed=self.task.completed if self.task else False,
            tags=tags,
            subtasks=subtasks,
        )
        self.accept()

    def get_task(self) -> Optional[Task]:
        return getattr(self, "result_task", None)
