from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QProgressBar
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import db


class StatCard(QFrame):
    def __init__(self, label: str, value: str, color: str = "#4F46E5", parent=None):
        super().__init__(parent)
        self.setObjectName("stat-card")
        self.setStyleSheet(f"""
            QFrame#stat-card {{
                background-color: #1C1F2E;
                border-radius: 12px;
                border: 1px solid #2D3148;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        val_lbl = QLabel(value)
        val_lbl.setFont(QFont("SF Pro Display", 28, QFont.Weight.Bold))
        val_lbl.setStyleSheet(f"color: {color}; background: transparent; border: none;")

        lbl = QLabel(label.upper())
        lbl.setFont(QFont("SF Pro Text", 10, QFont.Weight.DemiBold))
        lbl.setStyleSheet("color: #6B7280; background: transparent; border: none; letter-spacing: 1px;")

        layout.addWidget(val_lbl)
        layout.addWidget(lbl)

        self.val_lbl = val_lbl

    def update_value(self, value: str):
        self.val_lbl.setText(value)


class StatsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("stats-panel")
        self.setStyleSheet("""
            QWidget#stats-panel { background-color: #0F1117; }
            QLabel { color: #E5E7EB; background: transparent; }
        """)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        title = QLabel("Аналитика")
        title.setFont(QFont("SF Pro Display", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #F9FAFB;")
        layout.addWidget(title)

        # Top cards
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)

        self.card_total = StatCard("Всего", "0", "#6B7280")
        self.card_active = StatCard("Активных", "0", "#3B82F6")
        self.card_done = StatCard("Выполнено", "0", "#10B981")
        self.card_overdue = StatCard("Просрочено", "0", "#EF4444")

        for c in [self.card_total, self.card_active, self.card_done, self.card_overdue]:
            cards_row.addWidget(c)
        layout.addLayout(cards_row)

        # Completion rate
        rate_frame = QFrame()
        rate_frame.setStyleSheet("""
            QFrame { background-color: #1C1F2E; border-radius: 12px; border: 1px solid #2D3148; }
        """)
        rate_layout = QVBoxLayout(rate_frame)
        rate_layout.setContentsMargins(16, 14, 16, 14)
        rate_layout.setSpacing(10)

        rate_header = QHBoxLayout()
        rate_title = QLabel("Процент выполнения")
        rate_title.setFont(QFont("SF Pro Text", 13, QFont.Weight.DemiBold))
        rate_title.setStyleSheet("color: #F9FAFB; border: none;")
        self.rate_pct = QLabel("0%")
        self.rate_pct.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        self.rate_pct.setStyleSheet("color: #4F46E5; border: none;")
        rate_header.addWidget(rate_title)
        rate_header.addStretch()
        rate_header.addWidget(self.rate_pct)
        rate_layout.addLayout(rate_header)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #2D3148;
                border-radius: 4px;
                border: none;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4F46E5, stop:1 #7C3AED);
                border-radius: 4px;
            }
        """)
        rate_layout.addWidget(self.progress_bar)
        layout.addWidget(rate_frame)

        # By priority
        prio_frame = QFrame()
        prio_frame.setStyleSheet("""
            QFrame { background-color: #1C1F2E; border-radius: 12px; border: 1px solid #2D3148; }
        """)
        prio_layout = QVBoxLayout(prio_frame)
        prio_layout.setContentsMargins(16, 14, 16, 14)
        prio_layout.setSpacing(12)

        prio_title = QLabel("Активные по приоритету")
        prio_title.setFont(QFont("SF Pro Text", 13, QFont.Weight.DemiBold))
        prio_title.setStyleSheet("color: #F9FAFB; border: none;")
        prio_layout.addWidget(prio_title)

        self.prio_bars: dict[str, tuple[QLabel, QProgressBar, QLabel]] = {}
        colors = {"Низкий": "#6B7280", "Средний": "#3B82F6", "Высокий": "#F59E0B", "Срочно": "#EF4444"}

        for name, color in colors.items():
            row = QHBoxLayout()
            lbl = QLabel(name)
            lbl.setFixedWidth(60)
            lbl.setStyleSheet(f"color: {color}; font-size: 12px; border: none;")
            bar = QProgressBar()
            bar.setRange(0, 10)
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedHeight(6)
            bar.setStyleSheet(f"""
                QProgressBar {{ background-color: #2D3148; border-radius: 3px; border: none; }}
                QProgressBar::chunk {{ background-color: {color}; border-radius: 3px; }}
            """)
            count_lbl = QLabel("0")
            count_lbl.setFixedWidth(20)
            count_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
            count_lbl.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
            row.addWidget(lbl)
            row.addWidget(bar)
            row.addWidget(count_lbl)
            prio_layout.addLayout(row)
            self.prio_bars[name] = (lbl, bar, count_lbl)

        layout.addWidget(prio_frame)

        # This week
        week_frame = QFrame()
        week_frame.setStyleSheet("""
            QFrame { background-color: #1C1F2E; border-radius: 12px; border: 1px solid #2D3148; }
        """)
        week_layout = QHBoxLayout(week_frame)
        week_layout.setContentsMargins(16, 14, 16, 14)

        week_title = QLabel("Выполнено за эту неделю")
        week_title.setFont(QFont("SF Pro Text", 13))
        week_title.setStyleSheet("color: #9CA3AF; border: none;")

        self.week_count = QLabel("0")
        self.week_count.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        self.week_count.setStyleSheet("color: #10B981; border: none;")

        week_layout.addWidget(week_title)
        week_layout.addStretch()
        week_layout.addWidget(self.week_count)
        layout.addWidget(week_frame)

        layout.addStretch()

    def refresh(self):
        stats = db.get_stats()
        self.card_total.update_value(str(stats["total"]))
        self.card_active.update_value(str(stats["active"]))
        self.card_done.update_value(str(stats["completed"]))
        self.card_overdue.update_value(str(stats["overdue"]))
        self.rate_pct.setText(f"{stats['completion_rate']}%")
        self.progress_bar.setValue(stats["completion_rate"])
        self.week_count.setText(str(stats["week_done"]))

        by_p = stats["by_priority"]
        max_val = max(by_p.values(), default=1) or 1
        for name, (_, bar, count_lbl) in self.prio_bars.items():
            val = by_p.get(name, 0)
            bar.setMaximum(max_val)
            bar.setValue(val)
            count_lbl.setText(str(val))
