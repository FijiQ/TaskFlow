
# ⚡ TaskFlow
![photo_4_2026-04-01_10-19-52](https://github.com/user-attachments/assets/082a5010-c87a-4bb8-88e1-8fe575bd9444)
![photo_3_2026-04-01_10-19-52](https://github.com/user-attachments/assets/a1d70f45-1f3b-4515-8270-662ee81f63a7)
![photo_2_2026-04-01_10-19-52](https://github.com/user-attachments/assets/54b276d0-98e0-4597-b272-82ea77df7bc1)
![photo_1_2026-04-01_10-19-52](https://github.com/user-attachments/assets/1d0e1704-8bc8-4f4a-9ddc-16d5dc12043a)
![photo_5_2026-04-01_10-19-52](https://github.com/user-attachments/assets/6239a670-6533-4447-b1d1-a010cf9f4e64)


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
