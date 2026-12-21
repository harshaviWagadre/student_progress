from datetime import date, timedelta
from pathlib import Path
import re

import pandas as pd
import streamlit as st

DATA_FILE = Path(__file__).parent / "students.csv"
COURSES = {
    "Python Programming": "https://www.python.org/about/gettingstarted/",
    "Web Development": "https://developer.mozilla.org/en-US/docs/Learn",
    "Data Analysis": "https://www.kaggle.com/learn",
    "Digital Literacy": "https://edu.gcfglobal.org/en/",
}
COLS = ["name", "email", "phone", "course", "registration_date", "progress", "last_active", "status"]

st.set_page_config(page_title="AI Student Success Assistant", page_icon="🎓", layout="wide")
st.markdown("""<style>
[data-testid="stAppViewContainer"] {background:#fbf9f6;color:#343548;color-scheme:light}
[data-testid="stHeader"] {background:rgba(251,249,246,.96)}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li {color:#55576a}
[data-testid="stWidgetLabel"] p, label {color:#55576a!important}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#eeeaf4 0%,#e6edf0 100%);border-right:1px solid #e2dfeb}
[data-testid="stSidebar"] * {color:#37384d!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {color:#786b91!important}
[data-testid="stSidebar"] .brand {display:flex;align-items:center;gap:13px;margin:0 0 26px;font-size:1.45rem;font-weight:750;letter-spacing:-.03em;color:#37384d}
[data-testid="stSidebar"] .brand-icon {display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border:1px solid #d8d0e3;border-radius:12px;background:linear-gradient(140deg,#f5dce6,#eee3f5 38%,#deedf1 70%,#e7efdd);color:#746985;font-size:1.35rem}
div[data-testid="stMetric"] {background:#fff;padding:18px;border-radius:16px;border:1px solid #ebe7ee;box-shadow:0 5px 18px #52445c0a}
div[data-testid="stMetric"] label, div[data-testid="stMetric"] [data-testid="stMetricValue"] {color:#343548!important}
.hero {position:relative;overflow:hidden;padding:29px 26px 26px;border-radius:20px;background:linear-gradient(115deg,#eee7f3 0%,#e4edf0 55%,#f1e9e5 100%);color:#343548;margin-bottom:20px;border:1px solid #e8e1ea;box-shadow:0 10px 25px #52445c0b}
.hero::before {content:"";position:absolute;top:0;left:0;right:0;height:4px;background:linear-gradient(90deg,#e7aaba,#efc98c,#d7d99b,#a9cfc1,#b7c4e2,#d0b9dc)}
.hero h1 {color:#3c3a50}
.hero p {color:#626276}
div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea {background:#fff!important;color:#343548!important;border:1px solid #d9d5df!important}
div[data-baseweb="select"] > div {background:#fff!important;color:#343548!important;border-color:#d9d5df!important}
div[data-baseweb="select"] span, div[data-baseweb="select"] input {color:#343548!important}
div[data-baseweb="popover"] *, ul[role="listbox"] * {color:#343548!important;background:#fff}
div[data-testid="stDataFrame"] {background:#fff;border:1px solid #e8e3eb;border-radius:14px;overflow:hidden}
div[data-testid="stDataFrame"] * {color:#343548}
div[data-testid="stAlert"] {color:#4c4e60}
div.stButton > button, div.stFormSubmitButton > button {background:#887b9d;color:white;border:0;border-radius:10px}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {background:#746985;color:white;border:0}
[data-testid="stProgressBar"] > div > div {background:linear-gradient(90deg,#a393b4,#8eb5b0)}
</style>""", unsafe_allow_html=True)

def load_data():
    if not DATA_FILE.exists():
        return pd.DataFrame(columns=COLS)
    df = pd.read_csv(DATA_FILE)
    for col in COLS:
        if col not in df: df[col] = ""
    return df[COLS]

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

df = load_data()
st.sidebar.markdown("<div class='brand'><span class='brand-icon'>✦</span><span>Student Success</span></div>", unsafe_allow_html=True)
page = st.sidebar.radio("Navigate", ["Dashboard", "Register student", "Learning assistant", "Engagement", "Certificates", "Analytics"])
st.sidebar.caption("Ladli Foundation · AI Internship")

def certificate_link(course):
    return COURSES.get(course, "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/index.html")

if page == "Register student":
    st.title("Student registration")
    with st.form("registration", clear_on_submit=True):
        name = st.text_input("Student name")
        email = st.text_input("Email address")
        phone = st.text_input("Phone number")
        course = st.selectbox("Selected course", list(COURSES))
        submitted = st.form_submit_button("Register")
    if submitted:
        if not name.strip() or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
            st.error("Enter a name and a valid email address.")
        elif email.strip().lower() in df.email.str.lower().values:
            st.error("This email is already registered.")
        else:
            df.loc[len(df)] = [name.strip(), email.strip(), phone.strip(), course, str(date.today()), 0, str(date.today()), "Active"]
            save_data(df); st.success(f"{name} registered for {course}.")
    st.caption("Course links open public learning resources. Progress is entered manually in Analytics.")
elif page == "Dashboard":
    st.markdown('<div class="hero"><h1>AI Student Success Assistant</h1><p>Support every learner from registration to course completion.</p></div>', unsafe_allow_html=True)
    total = len(df); completed = int((df.progress >= 100).sum()) if total else 0
    active = int(((df.progress < 100) & (df.status == "Active")).sum()) if total else 0
    follow = int(((df.progress < 30) | (pd.to_datetime(df.last_active, errors="coerce") < pd.Timestamp(date.today()-timedelta(days=14)))).sum()) if total else 0
    a,b,c,d = st.columns(4)
    a.metric("Registered students", total); b.metric("Active learners", active); c.metric("Courses completed", completed); d.metric("Certificate eligible", completed)
    st.subheader("Learning progress")
    st.progress(float(df.progress.mean()/100) if total else 0, text=f"Average completion · {df.progress.mean():.0f}%" if total else "Average completion · 0%")
    st.info(f"{follow} student(s) may need follow-up. Use Engagement for suggested actions.")
    if total: st.dataframe(df, use_container_width=True, hide_index=True)
    else: st.info("No students yet. Register a learner to get started.")
elif page == "Learning assistant":
    st.title("AI learning assistant")
    st.caption("Practical recommendations based on course and progress data. No external AI API is required.")
    if df.empty: st.info("Register students to create personalized plans.")
    else:
        who = st.selectbox("Choose student", df.index, format_func=lambda i: f"{df.loc[i,'name']} · {df.loc[i,'course']}")
        s = df.loc[who]; p = int(s.progress)
        st.subheader(f"Learning plan for {s['name']}")
        st.write(f"Current course: **{s['course']}** · Completion: **{p}%**")
        st.markdown(f"1. Open the [course learning resource]({certificate_link(s['course'])}).\n2. Study for 25 minutes, then write down three key ideas.\n3. Complete one practical exercise and record your progress.")
        st.info("Suggested pace: aim for 10–15 percentage points per week. If a lesson feels difficult, revisit its examples and ask a mentor for help.")
        q = st.text_input("Ask a basic study question")
        if q: st.write("Try breaking the topic into one small question, reviewing an example, then practicing it yourself. Share the course topic with your mentor if you remain stuck.")
elif page == "Engagement":
    st.title("Student engagement")
    if df.empty: st.info("No learners to review yet.")
    else:
        cutoff = pd.Timestamp(date.today() - timedelta(days=14))
        df["_inactive"] = pd.to_datetime(df.last_active, errors="coerce") < cutoff
        targets = df[(df._inactive) | (df.progress < 30)]
        st.metric("Students needing follow-up", len(targets))
        for _, s in targets.iterrows():
            st.warning(f"**{s['name']}** · {int(s.progress)}% complete · {s.course}")
            st.write(f"Hi {s['name']}, every small step counts. Could you set aside 20 minutes this week to continue your {s.course} course? Reply if you need help getting started.")
            st.caption("Follow-up action: check in personally, ask about barriers, and agree on one manageable next lesson.")
        if targets.empty: st.success("Everyone is progressing. No follow-up is currently suggested.")
elif page == "Certificates":
    st.title("Certificate tracking")
    st.caption("Eligibility is based on the progress entered here. The course platform controls actual certificates.")
    if df.empty: st.info("No students registered yet.")
    else:
        certs = df[["name", "email", "course", "progress"]].copy()
        certs["Status"] = certs.progress.apply(lambda x: "Eligible to check on course platform" if int(x) >= 100 else "In progress")
        st.dataframe(certs, use_container_width=True, hide_index=True)
        for _, s in df[df.progress >= 100].iterrows():
            st.markdown(f"**{s['name']} · {s.course}** — [Check course platform for certificate]({certificate_link(s.course)})")
        st.info("This app does not issue or simulate certificates. Confirm completion and download any certificate from the course provider.")
elif page == "Analytics":
    st.title("Learning analytics")
    if df.empty: st.info("Register students to see analytics.")
    else:
        st.subheader("Update learner progress")
        with st.form("progress_form"):
            selected = st.selectbox("Student", df.index, format_func=lambda i: f"{df.loc[i,'name']} · {df.loc[i,'course']}")
            progress = st.slider("Completion percentage", 0, 100, int(df.loc[selected, "progress"]))
            if st.form_submit_button("Save progress"):
                df.loc[selected, "progress"] = progress
                df.loc[selected, "last_active"] = str(date.today())
                df.loc[selected, "status"] = "Completed" if progress == 100 else "Active"
                save_data(df); st.success("Progress saved. Refresh or switch page to see updated analytics.")
        st.subheader("Registrations by course")
        st.bar_chart(df.course.value_counts())
        st.subheader("Average completion by course")
        st.bar_chart(df.groupby("course").progress.mean())
        st.subheader("Student progress")
        st.bar_chart(df.set_index("name").progress)
        st.write(f"**Completion rate:** {(df.progress >= 100).mean()*100:.1f}% · **Need follow-up:** {int(((df.progress < 30) | (pd.to_datetime(df.last_active, errors='coerce') < pd.Timestamp(date.today()-timedelta(days=14)))).sum())}")
