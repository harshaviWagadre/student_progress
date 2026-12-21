from datetime import date, timedelta
import os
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
PAGES = {
    "Dashboard": ":material/dashboard:",
    "Register Students": ":material/person_add:",
    "Learning Assistant": ":material/auto_awesome:",
    "Engagement": ":material/notifications_active:",
    "Certificates": ":material/workspace_premium:",
    "Analytics": ":material/monitoring:",
    "Team": ":material/groups:",
    "Settings": ":material/settings:",
}

st.set_page_config(page_title="AI Student Success Assistant", page_icon="🎓", layout="wide")
st.markdown("""<style>
[data-testid="stAppViewContainer"] {background:#fbf9f6;color:#343548;color-scheme:light}
[data-testid="stHeader"] {background:rgba(251,249,246,.96)}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li {color:#55576a}
[data-testid="stWidgetLabel"] p,label {color:#55576a!important}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#eeeaf4 0%,#e6edf0 100%);border-right:1px solid #e2dfeb}
[data-testid="stSidebar"] [data-testid="stRadio"] label {padding:4px 2px;font-weight:550}
[data-testid="stSidebar"] .brand {display:flex;align-items:center;gap:12px;margin:0 0 24px;font-size:1.35rem;font-weight:750;color:#37384d}
[data-testid="stSidebar"] .brand-icon {display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border:1px solid #d8d0e3;border-radius:12px;background:linear-gradient(140deg,#f5dce6,#eee3f5 38%,#deedf1 70%,#e7efdd);color:#746985}
div[data-testid="stMetric"] {background:white;padding:17px;border-radius:16px;border:1px solid #ebe7ee;box-shadow:0 5px 18px #52445c0a}
div[data-testid="stMetric"] label,div[data-testid="stMetric"] [data-testid="stMetricValue"] {color:#343548!important}
.hero {position:relative;overflow:hidden;padding:28px 25px 23px;border-radius:20px;background:linear-gradient(115deg,#eee7f3,#e4edf0 55%,#f1e9e5);margin-bottom:20px;border:1px solid #e8e1ea;box-shadow:0 10px 25px #52445c0b}
.hero:before {content:"";position:absolute;top:0;left:0;right:0;height:4px;background:linear-gradient(90deg,#e7aaba,#efc98c,#d7d99b,#a9cfc1,#b7c4e2,#d0b9dc)}
.hero h1 {color:#3c3a50}.hero p {color:#626276}
.team-card {height:100%;padding:20px;border:1px solid #e8e3eb;border-radius:16px;background:#fff;box-shadow:0 5px 18px #52445c0a}
.team-avatar {width:54px;height:54px;display:flex;align-items:center;justify-content:center;border-radius:18px;background:linear-gradient(140deg,#eee3f5,#deedf1);color:#635975;font-weight:750;font-size:1.05rem;margin-bottom:14px}
div[data-baseweb="input"] input,div[data-baseweb="textarea"] textarea {background:#fff!important;color:#343548!important;border:1px solid #d9d5df!important}
div[data-baseweb="select"]>div {background:#fff!important;color:#343548!important;border-color:#d9d5df!important}
div[data-baseweb="select"] span,div[data-baseweb="select"] input {color:#343548!important}
div[data-baseweb="popover"] *,ul[role="listbox"] * {color:#343548!important;background:#fff}
div[data-testid="stDataFrame"] {background:#fff;border:1px solid #e8e3eb;border-radius:14px;overflow:hidden}
div.stButton>button,div.stFormSubmitButton>button {background:#887b9d;color:white;border:0;border-radius:10px}
div.stButton>button:hover,div.stFormSubmitButton>button:hover {background:#746985;color:white;border:0}
[data-testid="stProgressBar"]>div>div {background:linear-gradient(90deg,#a393b4,#8eb5b0)}
</style>""", unsafe_allow_html=True)


def load_data():
    if not DATA_FILE.exists():
        return pd.DataFrame(columns=COLS)
    data = pd.read_csv(DATA_FILE)
    for col in COLS:
        if col not in data:
            data[col] = ""
    data["progress"] = pd.to_numeric(data["progress"], errors="coerce").fillna(0).clip(0, 100)
    return data[COLS]


def save_data(data):
    data.to_csv(DATA_FILE, index=False)


def certificate_link(course):
    return COURSES.get(course, "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/index.html")


def fallback_answer(question, student, history):
    """Return a varied response grounded in question words and current learner data."""
    course = student["course"]
    progress = int(student["progress"])
    words = re.findall(r"[a-z0-9']+", question.lower())
    topic = " ".join(words[:12]) or "your current lesson"
    previous = [m["content"] for m in history if m["role"] == "user"][-2:]
    context = f" Your earlier question was about {previous[-1][:90]!r}." if previous else ""
    if any(w in words for w in ["plan", "schedule", "time", "start", "study"]):
        return (f"For {course}, try a focused 25-minute session. Spend 5 minutes recalling the last lesson, "
                f"15 minutes on one small topic, and 5 minutes writing a summary or trying an exercise. "
                f"Your recorded progress is {progress}%, so choose a task that moves you one lesson forward.")
    if any(w in words for w in ["stuck", "hard", "difficult", "error", "help", "understand"]):
        return (f"For {topic}, write down the exact step that is confusing. Revisit one worked example in {course}, "
                "change one detail, and try it again. If it still fails, share the specific step or error with a mentor.")
    if any(w in words for w in ["progress", "complete", "completion", "percent"]):
        return (f"Your saved course progress is {progress}%. Complete the next lesson or practical exercise, "
                "then update the percentage in Analytics. Progress in this demo is recorded manually.")
    if any(w in words for w in ["certificate", "certification"]):
        return (f"The dashboard currently records {progress}% completion. Once the course provider confirms you "
                f"meet its requirements, check the {course} platform for a real certificate. This app does not issue one.")
    if any(w in words for w in ["resource", "link", "course", "learn"]):
        return f"Your selected course is {course}. Start from its [learning resource]({certificate_link(course)}), choose one beginner lesson, and finish its practice activity."
    return (f"I read your question as being about “{question.strip()}”. For {course}, turn that into one small "
            "learning goal, find a lesson example related to it, and practice once. If you tell me what you tried "
            f"or where you got stuck, I can suggest a next step.{context}")


def answer_question(question, student, history):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        try:
            from google import genai
            client = genai.Client(api_key=key)
            turns = "\n".join(
                f"{item['role'].upper()}: {item['content']}" for item in history[-8:]
            )
            prompt = (
                "You are a supportive student learning coach. Answer the student's latest question clearly, "
                "concisely, and specifically. Use conversation history for follow-ups. Do not claim to issue "
                "certificates.\n"
                f"Student: {student['name']}\nCourse: {student['course']}\nProgress: {int(student['progress'])}%\n"
                f"Conversation:\n{turns}\nUSER: {question}\nASSISTANT:"
            )
            response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            if response.text and response.text.strip():
                return response.text.strip(), "Gemini"
        except Exception:
            pass
    return fallback_answer(question, student, history), "Built-in study coach"


df = load_data()
followup_threshold = st.session_state.get("followup_threshold", 30)
st.sidebar.markdown("<div class='brand'><span class='brand-icon'>✦</span><span>Student Success</span></div>", unsafe_allow_html=True)
page = st.sidebar.radio(
    "Navigate", list(PAGES), format_func=lambda name: f"{PAGES[name]} {name}", key="main_navigation"
)
st.sidebar.caption("Ladli Foundation · AI Internship")

if page == "Dashboard":
    st.markdown('<div class="hero"><h1>AI Student Success Assistant</h1><p>Support every learner from registration to course completion.</p></div>', unsafe_allow_html=True)
    total = len(df)
    completed = int((df.progress >= 100).sum()) if total else 0
    active = int(((df.progress < 100) & (df.status == "Active")).sum()) if total else 0
    stale = pd.to_datetime(df.last_active, errors="coerce") < pd.Timestamp(date.today() - timedelta(days=14)) if total else pd.Series(dtype=bool)
    follow = int(((df.progress < followup_threshold) | stale).sum()) if total else 0
    cards = st.columns(4)
    for col, label, value in zip(cards, ["Registered students", "Active learners", "Courses completed", "Certificate eligible"], [total, active, completed, completed]):
        col.metric(label, value)
    st.subheader("Learning progress")
    st.progress(float(df.progress.mean() / 100) if total else 0, text=f"Average completion · {df.progress.mean():.0f}%" if total else "Average completion · 0%")
    st.info(f"{follow} student(s) may need follow-up. Open Engagement for suggested actions.")
    if total:
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("No students yet. Register a learner to get started.")

elif page == "Register Students":
    st.title("Register students")
    with st.form("registration", clear_on_submit=True):
        name = st.text_input("Student name")
        email = st.text_input("Email address")
        phone = st.text_input("Phone number")
        course = st.selectbox("Selected course", list(COURSES))
        submitted = st.form_submit_button("Register student")
    if submitted:
        if not name.strip() or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
            st.error("Enter a student name and a valid email address.")
        elif email.strip().lower() in df.email.str.lower().values:
            st.error("This email is already registered.")
        else:
            df.loc[len(df)] = [name.strip(), email.strip(), phone.strip(), course, str(date.today()), 0, str(date.today()), "Active"]
            save_data(df)
            st.success(f"{name} registered for {course}.")
    st.caption("Course links open public learning resources. Progress is entered manually in Analytics.")

elif page == "Learning Assistant":
    st.title("Learning assistant")
    st.caption("Ask questions, follow up, and get course-aware suggestions. Gemini is optional.")
    if df.empty:
        st.info("Register a student to create a personalized learning conversation.")
    else:
        who = st.selectbox("Choose student", df.index, format_func=lambda i: f"{df.loc[i, 'name']} · {df.loc[i, 'course']}")
        student = df.loc[who]
        progress = int(student.progress)
        st.write(f"**{student['course']}** · recorded completion {progress}% · [Open course resource]({certificate_link(student['course'])})")
        if progress < followup_threshold:
            plan = "Start with one short lesson today. Write one key idea in your own words and complete its first practice activity."
        elif progress >= 80:
            plan = "Review the final modules, complete remaining practice, and check the provider's completion requirements."
        else:
            plan = "Continue with the next lesson, note three key ideas, and practice one of them before moving on."
        with st.expander("Personalized learning plan", expanded=True):
            st.write(plan)

        student_key = str(student.email).lower()
        chat_key = f"chat_{student_key}"
        st.session_state.setdefault(chat_key, [])
        chat_left, chat_right = st.columns([1, 5])
        with chat_left:
            if st.button("Clear chat", key=f"clear_{student_key}", width="stretch"):
                st.session_state[chat_key] = []
                st.rerun()
        if st.session_state[chat_key]:
            for message in st.session_state[chat_key]:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    if message["role"] == "assistant" and message.get("source"):
                        st.caption(message["source"])
        else:
            st.caption("Ask about a lesson, study plan, progress, or certificates. You can ask follow-up questions in this chat.")

        with st.form(f"ask_form_{student_key}", clear_on_submit=True):
            question = st.text_input("Ask a question", placeholder="What should I focus on in my next study session?")
            ask = st.form_submit_button("Ask question")
        if ask:
            if not question.strip():
                st.warning("Please type a question before submitting.")
            else:
                chat = st.session_state[chat_key]
                chat.append({"role": "user", "content": question.strip()})
                with st.spinner("Preparing a helpful answer…"):
                    try:
                        answer, source = answer_question(question.strip(), student, chat[:-1])
                    except Exception as exc:
                        answer, source = fallback_answer(question.strip(), student, chat[:-1]), "Built-in study coach"
                        st.caption(f"AI service unavailable ({type(exc).__name__}). Showing a local suggestion.")
                chat.append({"role": "assistant", "content": answer, "source": source})
                st.rerun()

elif page == "Engagement":
    st.title("Student engagement")
    if df.empty:
        st.info("No learners to review yet.")
    else:
        cutoff = pd.Timestamp(date.today() - timedelta(days=14))
        inactive = pd.to_datetime(df.last_active, errors="coerce") < cutoff
        targets = df[(inactive) | (df.progress < followup_threshold)]
        st.metric("Students needing follow-up", len(targets))
        for _, student in targets.iterrows():
            st.warning(f"**{student['name']}** · {int(student.progress)}% complete · {student.course}")
            st.write(f"Hi {student['name']}, every small step counts. Could you set aside 20 minutes this week to continue {student.course}? Reply if you need help getting started.")
            st.caption("Suggested next action: ask about barriers and agree on one manageable lesson.")
        if targets.empty:
            st.success("Everyone is progressing. No follow-up is currently suggested.")

elif page == "Certificates":
    st.title("Certificate tracking")
    st.caption("Eligibility reflects the progress entered here. The learning platform controls actual certificates.")
    if df.empty:
        st.info("No students registered yet.")
    else:
        certificates = df[["name", "email", "course", "progress"]].copy()
        certificates["Certificate status"] = certificates.progress.apply(lambda value: "Eligible to check with provider" if int(value) >= 100 else "In progress")
        st.dataframe(certificates, width="stretch", hide_index=True)
        for _, student in df[df.progress >= 100].iterrows():
            st.markdown(f"**{student['name']} · {student.course}** — [Check the course platform]({certificate_link(student.course)})")
        st.info("This app does not issue certificates. Check the provider's requirements and download any certificate there.")

elif page == "Analytics":
    st.title("Learning analytics")
    if df.empty:
        st.info("Register students to see analytics.")
    else:
        with st.form("progress_form"):
            selected = st.selectbox("Student", df.index, format_func=lambda i: f"{df.loc[i, 'name']} · {df.loc[i, 'course']}")
            progress_value = st.slider("Completion percentage", 0, 100, int(df.loc[selected, "progress"]))
            if st.form_submit_button("Save progress"):
                df.loc[selected, "progress"] = progress_value
                df.loc[selected, "last_active"] = str(date.today())
                df.loc[selected, "status"] = "Completed" if progress_value == 100 else "Active"
                save_data(df)
                st.success("Progress saved.")
        st.subheader("Registrations by course")
        st.bar_chart(df.course.value_counts())
        st.subheader("Average completion by course")
        st.bar_chart(df.groupby("course").progress.mean())
        st.subheader("Student progress")
        st.bar_chart(df.set_index("name").progress)
        old = pd.to_datetime(df.last_active, errors="coerce") < pd.Timestamp(date.today() - timedelta(days=14))
        st.write(f"**Completion rate:** {(df.progress >= 100).mean() * 100:.1f}% · **Need follow-up:** {int(((df.progress < followup_threshold) | old).sum())}")

elif page == "Team":
    st.title("Our team")
    st.caption("The people behind the Student Success Assistant project.")
    members = [
        ("HW", "Harshavi Wagadre", "Project Lead · Python Developer", "Owns project direction, student workflows, and the Streamlit application."),
        ("AI", "AI Learning Support", "Assistant Experience", "Provides course-aware study suggestions and answers student questions."),
        ("DA", "Data & Analytics", "Progress Insights", "Maintains student progress tracking, follow-up signals, and dashboard reporting."),
    ]
    cols = st.columns(3)
    for col, (initials, name, role, bio) in zip(cols, members):
        col.markdown(f"<div class='team-card'><div class='team-avatar'>{initials}</div><h3>{name}</h3><p><strong>{role}</strong></p><p>{bio}</p></div>", unsafe_allow_html=True)
    st.caption("Team profiles are editable demo content. Replace the sample roles with confirmed project contributors before presenting them as real people.")

elif page == "Settings":
    st.title("Settings")
    st.caption("Application preferences and data tools.")
    st.subheader("Follow-up threshold")
    threshold = st.slider("Flag students below this completion percentage", 0, 60, 30, 5, key="followup_threshold")
    st.caption(f"Students below {threshold}% progress or inactive for more than 14 days are flagged on Engagement.")
    st.subheader("AI assistant")
    if os.getenv("GEMINI_API_KEY", "").strip():
        st.success("Gemini API key detected. The assistant will try Gemini and fall back to local guidance if a request fails.")
    else:
        st.info("Gemini is not configured. The assistant uses varied built-in study guidance. To enable Gemini, set GEMINI_API_KEY in your environment and install google-genai.")
    st.subheader("Student data")
    st.write(f"CSV file: `{DATA_FILE.name}` · {len(df)} student records")
    if DATA_FILE.exists():
        st.download_button("Download student CSV", DATA_FILE.read_bytes(), file_name="students.csv", mime="text/csv")
    st.caption("Course links are public learning resources. There is no Skill for All integration.")
