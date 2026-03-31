# ⚡ TaskFlow

A powerful desktop task manager built with PyQt6 and SQLite.

## Features

- ✅ Tasks with priorities (Low / Medium / High / Urgent)
- 📅 Deadlines with overdue detection
- 🔁 Recurring tasks (daily / weekly / monthly)
- ✂️ Subtasks with progress bar
- 🏷️ Tags / categories
- 📊 Analytics dashboard
- 🌑 Dark theme, frameless window

## Setup

```bash
cd taskflow

# Create virtual environment
python -m venv venv
source venv/bin/activate      # Linux / macOS
# venv\Scripts\activate       # Windows

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

## Data

Tasks are stored in `~/.taskflow/tasks.db` (SQLite). No cloud, no account — 100% local.

## Shortcuts

| Action | How |
|--------|-----|
| New task | Click **+ New Task** in sidebar |
| Complete task | Click checkbox on task card |
| Edit task | Click ✎ button |
| Delete task | Click ✕ button |
| Analytics | Click **📊 Analytics** in sidebar |
| Filter | All / Active / Completed / Overdue tabs |
