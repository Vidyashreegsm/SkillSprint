# SkillSprint — Personal Learning & Habit Tracker

SkillSprint is a beginner-friendly data-driven productivity app. Create learning goals, record focused study sessions, and view progress insights in a clean dashboard.

## Features
- Create goals with category and target date
- Track goal status: In Progress, Completed, or Paused
- Log learning sessions with duration and notes
- View total focus time and today's study time
- Visualize time spent per goal and per day
- Export session history as CSV
- Store data locally with SQLite (no account or API key required)

## Tech stack
- **Python** — application logic
- **Streamlit** — interactive web interface
- **SQLite** — local persistent database
- **Pandas** — data handling and aggregation

## Run on Windows (PowerShell)

1. Extract the ZIP and open the `SkillSprint` folder in VS Code.
2. Open the VS Code terminal.
3. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

4. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

5. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

6. Start the app:

   ```powershell
   streamlit run app.py
   ```

Streamlit will open the app in your browser, usually at `http://localhost:8501`.

## Project structure

```text
SkillSprint/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## Database
The SQLite database (`skillsprint.db`) is created automatically the first time the app runs. It is intentionally excluded from Git so your personal tracking data is not uploaded.

## GitHub

```powershell
git init
git add .
git commit -m "Initial commit: SkillSprint learning tracker"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/SkillSprint.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Future improvements
- Weekly goals and streak tracking
- User authentication
- Reminder notifications
- Cloud database and deployment
