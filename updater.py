"""
Модуль автообновления TaskFlow.
Проверяет последнюю версию на GitHub Releases и устанавливает обновление.
"""

import os
import sys
import subprocess
import tempfile
import threading
import urllib.request
import urllib.error
import json

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QProgressBar, QWidget
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

CURRENT_VERSION = "1.1"
GITHUB_USER = "FijiQ"
GITHUB_REPO = "TaskFlow"
API_URL = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/releases/latest"


def _parse_version(v: str) -> tuple:
    """'1.2.3' → (1, 2, 3)"""
    try:
        return tuple(int(x) for x in v.lstrip("v").split("."))
    except Exception:
        return (0,)


def check_for_update() -> dict | None:
    """
    Возвращает dict с info об обновлении если оно есть, иначе None.
    Запускать в отдельном потоке!
    """
    try:
        req = urllib.request.Request(API_URL, headers={"User-Agent": "TaskFlow-Updater"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())

        latest = data.get("tag_name", "").lstrip("v")
        if not latest:
            return None

        if _parse_version(latest) > _parse_version(CURRENT_VERSION):
            # Найти .exe asset
            exe_url = None
            exe_name = None
            for asset in data.get("assets", []):
                if asset["name"].endswith(".exe"):
                    exe_url = asset["browser_download_url"]
                    exe_name = asset["name"]
                    break

            if exe_url:
                return {
                    "version": latest,
                    "url": exe_url,
                    "name": exe_name,
                    "notes": data.get("body", "")[:300],
                }
    except Exception:
        pass
    return None


class DownloadThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url: str, dest: str):
        super().__init__()
        self.url = url
        self.dest = dest

    def run(self):
        try:
            req = urllib.request.Request(self.url, headers={"User-Agent": "TaskFlow-Updater"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                total = int(resp.headers.get("Content-Length", 0))
                downloaded = 0
                chunk = 8192
                with open(self.dest, "wb") as f:
                    while True:
                        data = resp.read(chunk)
                        if not data:
                            break
                        f.write(data)
                        downloaded += len(data)
                        if total:
                            self.progress.emit(int(downloaded / total * 100))
            self.finished.emit(self.dest)
        except Exception as e:
            self.error.emit(str(e))


DIALOG_STYLE = """
QDialog {
    background-color: #0F1117;
    color: #F9FAFB;
}
QLabel { color: #F9FAFB; background: transparent; }
QLabel#subtitle { color: #9CA3AF; font-size: 12px; }
QLabel#notes { color: #6B7280; font-size: 11px; }
QPushButton#update-btn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #4F46E5, stop:1 #7C3AED);
    border: none; border-radius: 8px;
    color: white; font-size: 13px; font-weight: 600;
    padding: 10px 24px; min-width: 120px;
}
QPushButton#update-btn:hover { background: #5B52F0; }
QPushButton#update-btn:disabled { background: #2D3148; color: #4B5563; }
QPushButton#skip-btn {
    background: transparent;
    border: 1px solid #2D3148; border-radius: 8px;
    color: #6B7280; font-size: 13px;
    padding: 10px 24px; min-width: 100px;
}
QPushButton#skip-btn:hover { background: #1C1F2E; color: #9CA3AF; }
QProgressBar {
    background-color: #1C1F2E;
    border-radius: 4px; border: none;
    text-align: center; color: #F9FAFB; font-size: 11px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #4F46E5, stop:1 #7C3AED);
    border-radius: 4px;
}
"""


class UpdateDialog(QDialog):
    def __init__(self, update_info: dict, parent=None):
        super().__init__(parent)
        self.update_info = update_info
        self.download_path = None
        self.setStyleSheet(DIALOG_STYLE)
        self.setWindowTitle("Обновление TaskFlow")
        self.setFixedWidth(420)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(16)

        # Header
        title = QLabel("⚡ Доступно обновление!")
        title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        title.setStyleSheet("color: #F9FAFB;")
        layout.addWidget(title)

        ver = QLabel(f"TaskFlow {self.update_info['version']} → установить?")
        ver.setObjectName("subtitle")
        layout.addWidget(ver)

        # Release notes
        if self.update_info.get("notes"):
            notes = QLabel(self.update_info["notes"])
            notes.setObjectName("notes")
            notes.setWordWrap(True)
            layout.addWidget(notes)

        # Progress bar (скрыт до начала загрузки)
        self.progress = QProgressBar()
        self.progress.setFixedHeight(8)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.status_lbl = QLabel("")
        self.status_lbl.setObjectName("subtitle")
        self.status_lbl.setVisible(False)
        layout.addWidget(self.status_lbl)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.skip_btn = QPushButton("Пропустить")
        self.skip_btn.setObjectName("skip-btn")
        self.skip_btn.clicked.connect(self.reject)

        self.update_btn = QPushButton("Обновить")
        self.update_btn.setObjectName("update-btn")
        self.update_btn.clicked.connect(self._start_download)

        btn_row.addWidget(self.skip_btn)
        btn_row.addWidget(self.update_btn)
        layout.addLayout(btn_row)

    def _start_download(self):
        self.update_btn.setEnabled(False)
        self.update_btn.setText("Загрузка...")
        self.skip_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.status_lbl.setVisible(True)
        self.status_lbl.setText("Загрузка обновления...")

        dest = os.path.join(tempfile.gettempdir(), self.update_info["name"])
        self.thread = DownloadThread(self.update_info["url"], dest)
        self.thread.progress.connect(self.progress.setValue)
        self.thread.finished.connect(self._on_downloaded)
        self.thread.error.connect(self._on_error)
        self.thread.start()

    def _on_downloaded(self, path: str):
        self.status_lbl.setText("Запуск установщика...")
        self.download_path = path
        # Запустить установщик и закрыть приложение
        subprocess.Popen([path], shell=True)
        import sys
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()

    def _on_error(self, msg: str):
        self.status_lbl.setText(f"Ошибка: {msg}")
        self.update_btn.setEnabled(True)
        self.update_btn.setText("Повторить")
        self.skip_btn.setEnabled(True)


class UpdateChecker(QThread):
    """Запускается в фоне при старте приложения."""
    update_available = pyqtSignal(dict)

    def run(self):
        info = check_for_update()
        if info:
            self.update_available.emit(info)
