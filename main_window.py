from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QSizeGrip,
    QSystemTrayIcon, QMenu, QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QMouseEvent, QIcon, QPixmap, QColor, QPainter
import db
from updater import UpdateChecker, UpdateDialog
from ui.task_list import TaskListWidget
from ui.stats_panel import StatsPanel
from ui.task_dialog import TaskDialog


def _make_tray_icon() -> QIcon:
    px = QPixmap(32, 32)
    px.fill(Qt.GlobalColor.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor("#4F46E5"))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(2, 2, 28, 28, 8, 8)
    p.end()
    return QIcon(px)


SIDEBAR_STYLE = """
QWidget#sidebar {
    background-color: #080A10;
    border-right: 1px solid #1C1F2E;
}
QPushButton#nav-btn {
    background: transparent;
    border: none;
    border-radius: 8px;
    color: #4B5563;
    font-size: 13px;
    font-weight: 500;
    text-align: left;
    padding: 10px 16px;
}
QPushButton#nav-btn:hover { background-color: #0F1117; color: #9CA3AF; }
QPushButton#nav-btn:checked { background-color: #141722; color: #F9FAFB; }
QPushButton#add-task-btn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #4F46E5, stop:1 #7C3AED);
    border: none;
    border-radius: 10px;
    color: white;
    font-size: 13px;
    font-weight: 600;
    padding: 12px;
}
QPushButton#add-task-btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #5B52F0, stop:1 #8B47F5);
}
"""

MAIN_STYLE = """
QMainWindow, QWidget#central { background-color: #0F1117; }
QLabel { color: #F9FAFB; }
QSizeGrip { background: transparent; }
"""

TITLEBAR_STYLE = """
QWidget#titlebar {
    background-color: #080A10;
    border-bottom: 1px solid #1C1F2E;
}
QPushButton#win-btn {
    background: transparent;
    border: none;
    color: #9CA3AF;
    font-size: 14px;
    font-family: Segoe MDL2 Assets, Segoe UI Symbol;
    min-width: 46px;
    max-width: 46px;
    min-height: 32px;
    max-height: 32px;
}
QPushButton#win-btn:hover {
    background-color: #1C1F2E;
    color: #F9FAFB;
}
QPushButton#close-win-btn {
    background: transparent;
    border: none;
    color: #9CA3AF;
    font-size: 14px;
    min-width: 46px;
    max-width: 46px;
    min-height: 32px;
    max-height: 32px;
}
QPushButton#close-win-btn:hover {
    background-color: #EF4444;
    color: white;
}
"""


class TitleBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("titlebar")
        self.setFixedHeight(40)
        self.setStyleSheet(TITLEBAR_STYLE)
        self._drag_pos = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 0, 0, 0)
        layout.setSpacing(0)

        # Логотип + название слева
        logo = QLabel("⚡")
        logo.setFont(QFont("Segoe UI", 13))
        logo.setStyleSheet("color: #4F46E5; background: transparent;")
        layout.addWidget(logo)

        title = QLabel("TaskFlow")
        title.setFont(QFont("Segoe UI", 12))
        title.setStyleSheet("color: #6B7280; background: transparent; padding-left: 6px;")
        layout.addWidget(title)

        layout.addStretch()

        # Кнопки управления окном — справа, как в Windows
        min_btn = QPushButton("─")
        min_btn.setObjectName("win-btn")
        min_btn.setToolTip("Свернуть")
        min_btn.clicked.connect(lambda: self.window().showMinimized())

        max_btn = QPushButton("□")
        max_btn.setObjectName("win-btn")
        max_btn.setToolTip("Развернуть")
        max_btn.clicked.connect(self._toggle_maximize)
        self._max_btn = max_btn

        close_btn = QPushButton("✕")
        close_btn.setObjectName("close-win-btn")
        close_btn.setToolTip("Свернуть в трей")
        close_btn.clicked.connect(lambda: self.window().hide())

        layout.addWidget(min_btn)
        layout.addWidget(max_btn)
        layout.addWidget(close_btn)

    def _toggle_maximize(self):
        win = self.window()
        if win.isMaximized():
            win.showNormal()
            self._max_btn.setText("□")
            self._max_btn.setToolTip("Развернуть")
        else:
            win.showMaximized()
            self._max_btn.setText("❐")
            self._max_btn.setToolTip("Восстановить")

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._drag_pos and event.buttons() == Qt.MouseButton.LeftButton:
            if self.window().isMaximized():
                self.window().showNormal()
                self._max_btn.setText("□")
            self.window().move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._drag_pos = None

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        self._toggle_maximize()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        db.init_db()
        db.spawn_recurring_tasks()

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setMinimumSize(860, 580)
        self.resize(1200, 760)
        self.setStyleSheet(MAIN_STYLE)

        self._setup_tray()
        self._check_updates()
        self._build_ui()

    def _setup_tray(self):
        self.tray = QSystemTrayIcon()
        self.tray.setIcon(_make_tray_icon())
        self.tray.setToolTip("TaskFlow")

        menu = QMenu()
        menu.setStyleSheet("""
            QMenu {
                background-color: #1C1F2E;
                border: 1px solid #2D3148;
                color: #F9FAFB;
                font-size: 13px;
                padding: 4px;
            }
            QMenu::item { padding: 8px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #4F46E5; }
            QMenu::separator { height: 1px; background: #2D3148; margin: 4px 8px; }
        """)

        open_action = menu.addAction("⚡  Открыть TaskFlow")
        open_action.triggered.connect(self._show_window)
        menu.addSeparator()
        quit_action = menu.addAction("✕  Выйти из приложения")
        quit_action.triggered.connect(QApplication.quit)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _on_tray_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.DoubleClick, QSystemTrayIcon.ActivationReason.Trigger):
            self._show_window()

    def _show_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.title_bar = TitleBar(self)
        root.addWidget(self.title_bar)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        root.addLayout(body, 1)

        # Sidebar
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        sidebar.setStyleSheet(SIDEBAR_STYLE)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 20, 12, 20)
        sidebar_layout.setSpacing(4)

        logo = QLabel("⚡ TaskFlow")
        logo.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        logo.setStyleSheet("color: #F9FAFB; padding: 0 4px 16px 4px;")
        sidebar_layout.addWidget(logo)

        self.nav_tasks = QPushButton("  📋  Задачи")
        self.nav_tasks.setObjectName("nav-btn")
        self.nav_tasks.setCheckable(True)
        self.nav_tasks.setChecked(True)
        self.nav_tasks.clicked.connect(lambda: self._switch_view(0))

        self.nav_stats = QPushButton("  📊  Аналитика")
        self.nav_stats.setObjectName("nav-btn")
        self.nav_stats.setCheckable(True)
        self.nav_stats.clicked.connect(lambda: self._switch_view(1))

        sidebar_layout.addWidget(self.nav_tasks)
        sidebar_layout.addWidget(self.nav_stats)
        sidebar_layout.addStretch()

        add_btn = QPushButton("+ Новая задача")
        add_btn.setObjectName("add-task-btn")
        add_btn.setMinimumHeight(44)
        add_btn.clicked.connect(self._on_add_task)
        sidebar_layout.addWidget(add_btn)

        body.addWidget(sidebar)

        # Content
        self.stack = QStackedWidget()
        self.task_list = TaskListWidget()
        self.task_list.task_changed.connect(self._on_task_changed)
        self.stats_panel = StatsPanel()
        self.stack.addWidget(self.task_list)
        self.stack.addWidget(self.stats_panel)
        body.addWidget(self.stack, 1)

        # Resize grip
        grip_row = QHBoxLayout()
        grip_row.setContentsMargins(0, 0, 2, 2)
        grip_row.addStretch()
        grip = QSizeGrip(self)
        grip_row.addWidget(grip)
        root.addLayout(grip_row)

        self.task_list.refresh()

    def _switch_view(self, index: int):
        self.stack.setCurrentIndex(index)
        self.nav_tasks.setChecked(index == 0)
        self.nav_stats.setChecked(index == 1)
        if index == 1:
            self.stats_panel.refresh()

    def _on_add_task(self):
        dialog = TaskDialog(parent=self)
        if dialog.exec():
            task = dialog.get_task()
            if task:
                db.create_task(task)
                self.task_list.refresh()
                self.stats_panel.refresh()

    def _on_task_changed(self):
        self.stats_panel.refresh()

    def _check_updates(self):
        self._updater = UpdateChecker()
        self._updater.update_available.connect(self._on_update_available)
        self._updater.start()

    def _on_update_available(self, info: dict):
        dialog = UpdateDialog(info, self)
        dialog.exec()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray.showMessage(
            "TaskFlow",
            "Приложение свёрнуто в трей.\nДвойной клик для открытия.",
            QSystemTrayIcon.MessageIcon.Information,
            2000,
        )
