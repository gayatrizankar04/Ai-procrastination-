import streamlit as st
import sqlite3, json, uuid, os, csv, io
from datetime import datetime, date

DB = os.getenv("PROCRASTI_DB", "procrasti_ai.db")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "CHANGE_THIS_BEFORE_DEPLOYING")

QUESTIONS = [
"I usually manage my time efficiently when studying.",
"I put off assignments until the last minute.",
"I find myself easily distracted when I should be working on academic tasks.",
"I complete my reading assignments before class.",
"I wait until the day before an exam to begin studying.",
"I am able to stay focused on a single academic task for an extended period.",
"I frequently check my phone or social media while studying.",
"I turn in my course assignments on time.",
"I delay planning out long-term academic projects.",
"I allocate specific blocks of time in my day for studying.",
"I choose immediate entertainment over completing my schoolwork.",
"I keep my study area organized to avoid wasting time.",
"I find it difficult to start working on major research papers.",
"I set realistic deadlines for myself and stick to them.",
"I frequently request extensions on assignments.",
"I prioritize my academic responsibilities over social activities.",
"I spend too much time preparing to study rather than actually studying.",
"I regularly review my lecture notes throughout the semester.",
"I feel overwhelmed by the number of assignments due, leading me to do nothing.",
"I attend academic review sessions or study groups when available.",
"I lose track of assignment due dates easily.",
"I systematically break down large assignments into smaller steps.",
"I leave study preparation to the point where my sleep is compromised.",
"I am disciplined enough to follow through on my self-made study schedules.",
"I experience high stress levels due to putting off my academic tasks."
]
REVERSE = {1,4,6,8,10,12,14,16,18,20,22,24}

def db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, participant_id TEXT, phase TEXT,
        answers TEXT, total INTEGER, band TEXT, created_at TEXT,
        consent INTEGER, feedback TEXT DEFAULT ''
    )""")
    con.commit()
    return con

def score_answers(ans):
    return sum((6-v if i+1 in REVERSE else v) for i,v in enumerate(ans))

def band_for(s):
    if 25 <= s <= 55: return "Low (25–55)"
    if 56 <= s <= 89: return "Moderate / situational (56–89)"
    return "High (90–125)"

def patterns(ans):
    # Descriptive item-level signals, not validated subscales or diagnoses.
    signals = []
    if ans[6] >= 4: signals.append(("Phone / social-media interruption", "Put your phone in another room or use Focus mode for one short study block."))
    if ans[18] >= 4: signals.append(("Overwhelm when tasks accumulate", "Write every task down, then choose only the next 10-minute action."))
    if ans[12] >= 4: signals.append(("Difficulty initiating large tasks", "Use a 5-minute start: open the document and do one tiny step."))
    if ans[16] >= 4: signals.append(("Over-preparing before starting", "Set a 3-minute preparation limit, then begin the task."))
    if ans[22] >= 4: signals.append(("Sleep affected by delayed preparation", "Set a stop time and move preparation earlier; protect sleep."))
    if ans[20] >= 4: signals.append(("Due-date tracking difficulty", "Use one calendar and add reminders 3 days and 1 day before deadlines."))
    if ans[1] >= 4 or ans[4] >= 4: signals.append(("Last-minute study pattern", "Create a small self-deadline before the actual due date."))
    if ans[2] >= 4: signals.append(("Study-time distractibility", "Try a 15-minute single-task focus session, then take a 3-minute break."))
    if not signals: signals.append(("Build consistency", "Choose one fixed daily study start time and begin with a 5-minute task."))
    return signals[:5]

def make_plan(ans, total):
    sig = patterns(ans)
    first = sig[0][1]
    return [
        ("Day 1 — Start small", "Choose one pending academic task. Work on it for 5 minutes only."),
        ("Day 2 — Break it down", "Convert one large task into 3–5 actions, each taking 10–20 minutes."),
        ("Day 3 — Focus block", "Complete one 15-minute phone-free study block."),
        ("Day 4 — Plan ahead", "Set a realistic personal deadline at least one day before the actual deadline."),
        ("Day 5 — Reduce friction", first),
        ("Day 6 — Review", "Write down what helped, what distracted you, and one adjustment for next time."),
        ("Day 7 — Repeat", "Repeat the most useful strategy and set one manageable goal for next week.")
    ]

st.set_page_config(page_title="PROCRASTI-AI", page_icon="⏳", layout="centered")
st.title("⏳ PROCRASTI-AI")
st.caption("Understand. Intervene. Improve.")
st.info("Research prototype for educational self-reflection. It is not a diagnostic or mental-health assessment tool.")
page = st.sidebar.radio("Navigate", ["Home", "Participant assessment", "My progress", "Researcher dashboard", "About & privacy"])

if page == "Home":
    st.subheader("A personalised academic procrastination support tool")
    st.write("Complete the 25-item Academic Procrastination Scale, review your score, explore response patterns and receive a practical 7-day action plan.")
    st.write("**How it works**")
    st.write("1. Read the participant information and consent statement.")
    st.write("2. Use your anonymous Participant ID and complete all 25 items.")
    st.write("3. View your score and suggested strategies.")
    st.write("4. Return later with the same ID to submit a follow-up assessment.")
    st.warning("Use a randomly generated Participant ID. Do not enter your name, phone number, email, roll number or other identifying details.")

elif page == "Participant assessment":
    st.subheader("Participant assessment")
    if "pid" not in st.session_state:
        st.session_state.pid = "P-" + uuid.uuid4().hex[:8].upper()
    st.text_input("Participant ID (save this ID to view progress later)", key="pid")
    if st.button("Generate a new anonymous ID"):
        st.session_state.pid = "P-" + uuid.uuid4().hex[:8].upper()
        st.rerun()
    phase = st.selectbox("Assessment timepoint", ["Baseline / Pre-intervention", "Follow-up / Post-intervention"])
    st.markdown("**Instructions:** Select one response for each statement based on your usual academic behaviour.")
    st.caption("1 = Strongly disagree · 2 = Disagree · 3 = Neutral · 4 = Agree · 5 = Strongly agree")
    with st.form("aps_form"):
        consent = st.checkbox("I have read the participant information, understand the purpose, and voluntarily agree to participate.")
        answers = []
        for i,q in enumerate(QUESTIONS):
            answers.append(st.radio(f"{i+1}. {q}", [1,2,3,4,5], horizontal=True, key=f"q{i+1}"))
        submitted = st.form_submit_button("Calculate score and create my plan")
    if submitted:
        if not consent:
            st.error("Please provide consent before submitting.")
        elif not st.session_state.pid.strip():
            st.error("A Participant ID is required.")
        else:
            total = score_answers(answers)
            band = band_for(total)
            con = db()
            con.execute("INSERT INTO responses(participant_id,phase,answers,total,band,created_at,consent) VALUES(?,?,?,?,?,?,1)",
                        (st.session_state.pid.strip(), phase, json.dumps(answers), total, band, datetime.utcnow().isoformat()))
            con.commit(); con.close()
            st.success("Your response has been saved on this app's database.")
            st.metric("Your APS total score", f"{total} / 125")
            st.write("**Score band from the supplied scoring sheet:**", band)
            st.caption("The score bands are reproduced from the supplied PDF and should not be treated as clinically validated diagnostic cut-offs.")
            st.subheader("Response-pattern insights")
            for title,tip in patterns(answers):
                st.markdown(f"**{title}** — {tip}")
            st.subheader("Your 7-day action plan")
            for day,task in make_plan(answers,total):
                st.markdown(f"**{day}:** {task}")
            st.session_state.last_pid = st.session_state.pid.strip()
            st.session_state.last_total = total

elif page == "My progress":
    st.subheader("My progress")
    pid = st.text_input("Enter your Participant ID")
    if st.button("Show my progress"):
        con=db()
        rows=con.execute("SELECT phase,total,band,created_at FROM responses WHERE participant_id=? ORDER BY id",(pid.strip(),)).fetchall()
        con.close()
        if not rows: st.warning("No records found for this ID.")
        else:
            for phase,total,band,created in rows:
                st.write(f"**{phase}** · {total}/125 · {band} · {created[:10]}")
            if len(rows)>=2:
                delta=rows[-1][1]-rows[0][1]
                st.metric("Change from first to latest score", f"{delta:+d}", help="A lower score may indicate less self-reported procrastination; interpret cautiously.")
    st.caption("Keep your ID private. Anyone who knows it may be able to view its associated progress in this prototype.")

elif page == "Researcher dashboard":
    st.subheader("Researcher dashboard")
    password=st.text_input("Researcher password", type="password")
    if password == ADMIN_PASSWORD:
        con=db()
        rows=con.execute("SELECT participant_id,phase,total,band,created_at,answers FROM responses ORDER BY id DESC").fetchall()
        con.close()
        st.metric("Total submissions", len(rows))
        if rows:
            import pandas as pd
            df=pd.DataFrame([(r[0],r[1],r[2],r[3],r[4]) for r in rows],
                columns=["Participant ID","Timepoint","APS total","Score band","Submitted at"])
            st.dataframe(df,use_container_width=True)
            st.download_button("Download responses CSV", df.to_csv(index=False).encode("utf-8"), "procrasti_ai_responses.csv","text/csv")
            st.caption("For research analysis, retain only data covered by your approved protocol and consent. Store the database securely.")
        else: st.info("No submissions yet.")
    elif password:
        st.error("Incorrect password.")
    else:
        st.caption("Researcher access is password protected. Set ADMIN_PASSWORD as an environment secret before deployment.")

elif page == "About & privacy":
    st.subheader("About this prototype")
    st.write("The scoring engine uses the scoring key in the uploaded Academic Procrastination Scale PDF: reverse-scored items 1, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22 and 24; all other items are directly scored. Total range: 25–125.")
    st.write("The displayed score bands (25–55, 56–89, 90–125) are copied from the supplied PDF. They are presented as descriptive bands only, not as validated clinical thresholds.")
    st.write("Pattern insights and the 7-day plan are transparent rule-based suggestions, not a trained AI model. No diagnosis is made.")
    st.write("**Privacy:** This prototype stores Participant ID, responses, score, timepoint and timestamp in a SQLite database. Do not collect direct identifiers. Hosting providers may have their own logs and backups. Obtain institutional ethics approval and informed consent before collecting research data.")
    st.write("**Important:** The default researcher password is unsafe. Set a strong ADMIN_PASSWORD secret before deployment. For real multi-participant research, use a secure managed database, HTTPS, access controls, backups and an institution-approved data-management plan.")
