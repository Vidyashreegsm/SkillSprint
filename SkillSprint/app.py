import sqlite3
from datetime import date, timedelta
import pandas as pd
import streamlit as st

DB = "skillsprint.db"

st.set_page_config(page_title="SkillSprint | Learning Tracker", page_icon="🚀", layout="wide")

def connect():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            target_date TEXT,
            status TEXT NOT NULL DEFAULT 'In Progress',
            created_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goal_id INTEGER NOT NULL,
            session_date TEXT NOT NULL,
            minutes INTEGER NOT NULL,
            notes TEXT,
            FOREIGN KEY(goal_id) REFERENCES goals(id)
        )""")

def load_goals():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM goals ORDER BY id DESC", con)

def load_sessions():
    with connect() as con:
        return pd.read_sql_query("""
            SELECT s.*, g.title AS goal_title, g.category
            FROM sessions s JOIN goals g ON s.goal_id = g.id
            ORDER BY s.session_date DESC, s.id DESC
        """, con)

init_db()
st.title("🚀 SkillSprint")
st.caption("A simple, data-driven workspace to set learning goals, log focused sessions, and track your progress.")

goals = load_goals()
sessions = load_sessions()

total_minutes = int(sessions["minutes"].sum()) if not sessions.empty else 0
completed = int((goals["status"] == "Completed").sum()) if not goals.empty else 0
active = int((goals["status"] == "In Progress").sum()) if not goals.empty else 0
today_minutes = int(sessions.loc[sessions["session_date"] == str(date.today()), "minutes"].sum()) if not sessions.empty else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Learning goals", len(goals))
m2.metric("Active goals", active)
m3.metric("Total focus time", f"{total_minutes // 60}h {total_minutes % 60}m")
m4.metric("Focused today", f"{today_minutes} min")

tab1, tab2, tab3, tab4 = st.tabs(["📌 Dashboard", "🎯 Goals", "⏱️ Log a session", "📊 Insights"])

with tab1:
    st.subheader("Your learning journey")
    if goals.empty:
        st.info("You haven't created a goal yet. Open the Goals tab to add your first learning goal.")
    else:
        view = goals[["title", "category", "target_date", "status"]].copy()
        view.columns = ["Goal", "Category", "Target date", "Status"]
        st.dataframe(view, use_container_width=True, hide_index=True)
    if not sessions.empty:
        st.subheader("Recent study sessions")
        recent = sessions.head(5)[["session_date", "goal_title", "minutes", "notes"]].copy()
        recent.columns = ["Date", "Goal", "Minutes", "Notes"]
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.write("Your session history will appear here after you log your first session.")

with tab2:
    st.subheader("Create a learning goal")
    with st.form("goal_form", clear_on_submit=True):
        title = st.text_input("Goal title", placeholder="e.g. Learn Python fundamentals")
        category = st.selectbox("Category", ["Programming", "AI / ML", "Web Development", "Data Structures", "Career", "Other"])
        target = st.date_input("Target date", value=date.today() + timedelta(days=30), min_value=date.today())
        submitted = st.form_submit_button("Add goal", type="primary")
        if submitted:
            if not title.strip():
                st.error("Please enter a goal title.")
            else:
                with connect() as con:
                    con.execute("INSERT INTO goals(title, category, target_date, status, created_at) VALUES(?,?,?,?,?)",
                                (title.strip(), category, str(target), "In Progress", str(date.today())))
                st.success("Goal added.")
                st.rerun()

    st.divider()
    st.subheader("Manage goals")
    goals = load_goals()
    if goals.empty:
        st.caption("No goals to manage yet.")
    else:
        for _, goal in goals.iterrows():
            with st.container(border=True):
                left, mid, right = st.columns([4, 2, 2])
                left.markdown(f"**{goal['title']}**")
                left.caption(f"{goal['category']} · Target: {goal['target_date'] or 'Not set'}")
                new_status = mid.selectbox("Status", ["In Progress", "Completed", "Paused"],
                                           index=["In Progress", "Completed", "Paused"].index(goal["status"]),
                                           key=f"status_{goal['id']}", label_visibility="collapsed")
                if new_status != goal["status"]:
                    with connect() as con:
                        con.execute("UPDATE goals SET status=? WHERE id=?", (new_status, int(goal["id"])))
                    st.rerun()
                if right.button("Delete", key=f"delete_{goal['id']}"):
                    with connect() as con:
                        con.execute("DELETE FROM sessions WHERE goal_id=?", (int(goal["id"]),))
                        con.execute("DELETE FROM goals WHERE id=?", (int(goal["id"]),))
                    st.rerun()

with tab3:
    st.subheader("Record a focused learning session")
    goals = load_goals()
    if goals.empty:
        st.warning("Create a goal before logging a session.")
    else:
        options = {f"{row['title']} ({row['category']})": int(row["id"]) for _, row in goals.iterrows()}
        with st.form("session_form", clear_on_submit=True):
            selected = st.selectbox("What did you work on?", list(options.keys()))
            session_day = st.date_input("Session date", value=date.today(), max_value=date.today())
            minutes = st.number_input("Duration (minutes)", min_value=1, max_value=1440, value=45, step=5)
            notes = st.text_area("What did you learn?", placeholder="Write a short note about your progress...")
            save = st.form_submit_button("Save session", type="primary")
            if save:
                with connect() as con:
                    con.execute("INSERT INTO sessions(goal_id, session_date, minutes, notes) VALUES(?,?,?,?)",
                                (options[selected], str(session_day), int(minutes), notes.strip()))
                st.success("Session saved.")
                st.rerun()

with tab4:
    st.subheader("Progress insights")
    sessions = load_sessions()
    if sessions.empty:
        st.info("Log a few learning sessions to unlock your insights.")
    else:
        a, b = st.columns(2)
        by_goal = sessions.groupby("goal_title", as_index=True)["minutes"].sum().sort_values(ascending=False)
        a.markdown("**Focus time by goal (minutes)**")
        a.bar_chart(by_goal)
        by_day = sessions.groupby("session_date", as_index=True)["minutes"].sum().sort_index()
        b.markdown("**Daily focus time (minutes)**")
        b.line_chart(by_day)
        st.markdown("**Category breakdown**")
        category_data = sessions.groupby("category")["minutes"].sum().sort_values(ascending=False)
        st.dataframe(category_data.rename("Minutes studied").reset_index(), use_container_width=True, hide_index=True)
        st.download_button("Download session history (CSV)", sessions.to_csv(index=False).encode("utf-8"),
                           file_name="skillsprint_sessions.csv", mime="text/csv")

st.sidebar.title("About SkillSprint")
st.sidebar.write("Build consistency through small, trackable learning sessions.")
st.sidebar.markdown("**Features**")
st.sidebar.write("- Goal management")
st.sidebar.write("- Study-session logging")
st.sidebar.write("- SQLite local database")
st.sidebar.write("- Progress charts")
st.sidebar.write("- CSV export")
st.sidebar.caption("Your data stays in the local project database.")
