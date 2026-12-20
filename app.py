"""DiabetesGuard user interface. Run: python -m streamlit run app.py"""
import html
from datetime import datetime
import pandas as pd
import streamlit as st
import database as db
from explanation import explain
from quiz_kb import QUESTIONS, QUIZ_ADVICE, QUIZ_RULES, RED_FLAGS
from chatbot import new_state, respond
from inference import backward_chain, forward_chain, prioritized_advice
from knowledge_base import ONTOLOGY, SYMPTOMS, build_facts
from rules import RULES

st.set_page_config(page_title="DiabetesGuard", layout="wide")


def profile_fields(c):
    name = st.text_input("Child's name", c.get("name", ""))
    age = st.number_input("Age", 0, 18, c.get("age", 8))
    st.caption("Use the target range given by the child's doctor.")
    low = st.number_input("Target low (mg/dL)", 70, 150, c.get("target_low", 70))
    high = st.number_input("Target high (mg/dL)", 151, 250, c.get("target_high", 180))
    return name.strip(), age, low, high


st.markdown("""<style>
.block-container {padding-top: 2.2rem; max-width: 1150px;}
[data-testid="stSidebar"] {background: #0D47A1;}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] p, [data-testid="stSidebar"] label p {color: #FFFFFF;}
.hero {background: linear-gradient(110deg, #0D47A1, #1E88E5); color: white; border-radius: 16px; padding: 26px 30px; margin-bottom: 18px;}
.hero h2 {color: white; margin: 0; padding: 0;} .hero p {margin: 6px 0 0; opacity: .92;}
.card {background: white; border: 1px solid #DCE8F7; border-top: 4px solid #1565C0; border-radius: 14px; padding: 16px 18px; min-height: 118px; margin-bottom: 14px;}
.card small {color: #5B7390;} .card b {display: block; font-size: 1.55rem; color: #0D47A1; margin-top: 6px;}
</style>""", unsafe_allow_html=True)


def card(col, label, value):
    col.markdown(f'<div class="card"><small>{label}</small><b>{html.escape(str(value))}</b></div>', unsafe_allow_html=True)


def go(target):
    st.session_state.page = target


kids = db.children()
with st.sidebar:
    st.title("DiabetesGuard")
    page = st.radio("Menu", ["Dashboard", "Symptom quiz", "Child profile", "Assistant", "Glucose records",
                             "Medication reminders", "Food and activity", "Learn", "Emergency"], key="page")
    child = None
    if kids:
        cid = st.selectbox("Child", [k["id"] for k in kids],
                           format_func=lambda i: next(k["name"] for k in kids if k["id"] == i))
        child = next(k for k in kids if k["id"] == cid)

st.caption("Academic project. Not a replacement for a doctor. It does not diagnose or calculate medicine doses. "
           "In an emergency call 1122.")

if page == "Child profile":
    st.header("Child information")
    if child:
        with st.form(f"edit_{child['id']}"):
            values = profile_fields(child)
            if st.form_submit_button("Save changes") and values[0]:
                db.update_child(child["id"], *values)
                st.session_state.pop("chat", None)
                st.rerun()
    with st.expander("Add a child", expanded=not child):
        with st.form("add", clear_on_submit=True):
            values = profile_fields({})
            if st.form_submit_button("Add child"):
                if values[0]:
                    db.add_child(*values)
                    st.rerun()
                else:
                    st.error("Please enter a name.")

elif page == "Learn":
    st.header("Diabetes education")
    topics = {
        "Diabetes": {
            "What is diabetes?": "A long-term condition in which blood glucose becomes too high because the body does not make enough insulin, cannot use it well, or both.",
            "Common symptoms": "Excessive thirst, frequent urination or new bedwetting, increased hunger, unexplained weight loss, tiredness and blurred vision.",
            "Types": "Type 1: the body makes little or no insulin; the most common type in children. Type 2: the body does not use insulin well; increasingly seen in adolescents. There are also less common types, such as neonatal and monogenic diabetes.",
            "Basic management": "Follow the care team's plan: glucose monitoring, prescribed insulin or medicine, healthy food, physical activity, a sick-day plan and regular check-ups.",
        },
        "Low and high glucose": {
            "Hypoglycemia (low)": "Usually below 70 mg/dL; below 54 is more serious. Signs can include shaking, sweating, hunger, headache, irritability and confusion. Follow the plan from the child's doctor. Never give food or drink to a child who is unconscious or having a seizure.",
            "Hyperglycemia (high)": "Glucose above the target range. Signs can include thirst, frequent urination, tiredness and blurred vision. When it is very high or the child is unwell, ketones may need checking.",
            "Ketones and DKA": "Diabetic ketoacidosis is an emergency. Warning signs include vomiting, stomach pain, fast or deep breathing, fruity breath and drowsiness.",
        },
        "Food and nutrition": {
            "Balanced meals": "Offer vegetables, fruit, whole grains, pulses, lean protein and dairy in suitable portions. Children need enough food to grow; do not start a restrictive diet on your own.",
            "Drinks": "Prefer water. Limit sugary drinks for everyday use. Fast-acting sugar may still be part of the doctor's plan for treating a low.",
            "Carbohydrates": "Carbohydrates raise blood glucose most directly. The child's dietitian can teach carbohydrate counting where appropriate.",
        },
        "Physical activity": {
            "Effect on glucose": "Activity often lowers blood glucose, and a low can occur hours later, including overnight. Short, intense activity can sometimes raise it.",
            "Staying safe": "Check glucose as the care team advises before, during and after activity, carry fast-acting sugar, and make sure coaches know what to do. Avoid exercise when ketones are raised or the child is unwell.",
        },
    }
    for tab, (name, items) in zip(st.tabs(list(topics)), topics.items()):
        with tab:
            for title, body in items.items():
                with st.expander(title, expanded=True):
                    st.write(body)

elif page == "Emergency":
    st.header("Emergency awareness")
    st.error("Call 1122 or go to the nearest emergency department if your child is unconscious, having a seizure, very drowsy or confused, or breathing fast or deeply.")
    st.warning("Contact a doctor or hospital immediately for very high glucose with vomiting or stomach pain, raised ketones, or a low that does not improve with the doctor's plan.")
    st.info("Never give food, drink or tablets by mouth to a child who is unconscious or having a seizure. Do not change insulin or medicine doses based on this app.")

elif page == "Dashboard":
    st.markdown('<div class="hero"><h2>DiabetesGuard</h2><p>Knowledge-based awareness and support for parents of children with diabetes</p></div>', unsafe_allow_html=True)
    rows = db.readings(child["id"]) if child else []
    cols = st.columns(4)
    card(cols[0], "Child", child["name"] if child else "Not added")
    card(cols[1], "Target range (mg/dL)", f"{child['target_low']}-{child['target_high']}" if child else "-")
    card(cols[2], "Latest reading", f"{rows[-1]['glucose']:g} mg/dL" if rows else "-")
    card(cols[3], "Reminders set", len(db.reminders(child["id"])) if child else 0)
    if rows:
        st.subheader("Blood glucose trend")
        st.line_chart(pd.DataFrame(rows), x="at", y="glucose", height=270)
    a, b, c = st.columns(3)
    a.button("Start symptom quiz", on_click=go, args=("Symptom quiz",), type="primary", width="stretch")
    b.button("Glucose records", on_click=go, args=("Glucose records",), width="stretch")
    c.button("Emergency awareness", on_click=go, args=("Emergency",), width="stretch")

elif page == "Symptom quiz":
    st.header("Symptom awareness quiz")
    st.info("This quiz shows possible warning signs. It is not a diagnostic test.")
    with st.form("quiz"):
        answers = {}
        st.subheader("A. Serious symptoms")
        for k, q in RED_FLAGS.items():
            answers[k] = st.radio(q, ["Yes", "No", "Not sure"], index=None, horizontal=True)
        st.subheader("B. Common warning signs")
        for k, q in QUESTIONS.items():
            answers[k] = st.radio(q, ["Yes", "No", "Not sure"], index=None, horizontal=True)
        if st.form_submit_button("Analyse answers", type="primary"):
            yes = {k for k, v in answers.items() if v == "Yes"}
            unknown = any(v in (None, "Not sure") for v in answers.values())
            st.session_state.quiz_result = yes | {"quiz_done"} | ({"has_unknown"} if unknown else set())
    if "quiz_result" in st.session_state:
        facts, trace, blocked = forward_chain(st.session_state.quiz_result, QUIZ_RULES)
        st.header("Assessment report")
        found = sorted((QUIZ_ADVICE[f] for f in facts if f in QUIZ_ADVICE), reverse=True)
        for level, title, text in found:
            box = st.error if level >= 80 else st.warning if level >= 30 else st.info
            box(f"**{title}.** {text}")
        st.subheader("Why this result?")
        for e in explain(trace):
            with st.container(border=True):
                st.markdown(f"**Step {e['step']}: rule {e['rule']}**  IF `{e['if']}` THEN `{e['then']}`")
                st.write(e["why"])
                st.code(e["logic"], language=None)
        st.subheader("Has your child already been diagnosed with diabetes?")
        d = st.radio("Diagnosis status", ["Yes", "No"], index=None, horizontal=True, label_visibility="collapsed")
        if d == "Yes":
            st.success("These management features are relevant to you.")
            x, y, z = st.columns(3)
            x.button("Assistant", on_click=go, args=("Assistant",), width="stretch")
            y.button("Glucose records", on_click=go, args=("Glucose records",), width="stretch")
            z.button("Medication reminders", on_click=go, args=("Medication reminders",), width="stretch")
        elif d == "No":
            st.success("These awareness resources are relevant to you. Only a doctor can diagnose diabetes.")
            x, y = st.columns(2)
            x.button("Learn about diabetes", on_click=go, args=("Learn",), width="stretch")
            y.button("Emergency awareness", on_click=go, args=("Emergency",), width="stretch")

elif not child:
    st.info("First add your child's details: open **Child profile** in the menu.")

elif page == "Food and activity":
    st.header(f"Food and activity: {child['name']}")
    with st.form("log", clear_on_submit=True):
        kind = st.radio("Type", ["meal", "activity"], horizontal=True, format_func=str.title)
        details = st.text_input("Details", placeholder="e.g. rice and chicken, or 30 minutes football")
        if st.form_submit_button("Save") and details.strip():
            db.add_log(child["id"], kind, details.strip())
            st.success("Saved.")
    rows = db.logs(child["id"])
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True)

elif page == "Glucose records":
    st.header(f"Blood glucose records: {child['name']}")
    with st.form("reading", clear_on_submit=True):
        x, y, z = st.columns(3)
        g = x.number_input("Reading (mg/dL)", 10, 700, value=None)
        day = y.date_input("Date", max_value="today")
        tm = z.time_input("Time")
        if st.form_submit_button("Save reading", type="primary"):
            when = datetime.combine(day, tm)
            if g is None:
                st.error("Please enter a reading.")
            elif when > datetime.now():
                st.error("Date and time cannot be in the future.")
            else:
                db.add_reading(child["id"], g, at=when.isoformat(sep=" ", timespec="seconds"))
                st.success("Reading saved.")
    rows = db.readings(child["id"])
    if not rows:
        st.info("No readings yet.")
    else:
        df = pd.DataFrame(rows)
        p, q, r = st.columns(3)
        card(p, "Readings", len(df))
        card(q, "Lowest (mg/dL)", f"{df.glucose.min():g}")
        card(r, "Highest (mg/dL)", f"{df.glucose.max():g}")
        st.line_chart(df, x="at", y="glucose")
        st.dataframe(df.iloc[::-1], hide_index=True)

elif page == "Medication reminders":
    st.header(f"Medication reminders: {child['name']}")
    st.warning("Enter only what the child's doctor has prescribed. This app does not suggest medicines or doses. "
               "Reminders appear inside the app while it is open; keep a phone alarm as well.")
    with st.form("reminder", clear_on_submit=True):
        med = st.text_input("Medicine name, as on the prescription")
        note = st.text_input("Instructions from the doctor", placeholder="e.g. before breakfast")
        tm = st.time_input("Time", value=None)
        sure = st.checkbox("This matches my child's prescribed schedule")
        if st.form_submit_button("Add reminder", type="primary"):
            if med.strip() and tm and sure:
                db.add_reminder(child["id"], med.strip(), note.strip(), tm.strftime("%H:%M"))
                st.success("Reminder added.")
            else:
                st.error("Enter the medicine and time, and confirm it is prescribed.")
    items = db.reminders(child["id"])
    if not items:
        st.info("No reminders set.")
    for it in items:
        with st.container(border=True):
            x, y = st.columns([5, 1])
            x.text(f"{it['at']}   {it['medicine']}   {it['instructions']}")
            y.button("Delete", key=f"del{it['id']}", on_click=db.delete_reminder, args=(it["id"],))

else:
    st.header(f"Assistant: {child['name']}")
    for it in db.reminders(child["id"]):
        if it["at"] <= datetime.now().strftime("%H:%M"):
            st.toast(f"Scheduled today at {it['at']}. Check whether it has been given.")
    target = (child["target_low"], child["target_high"])
    context = db.recent_context(child["id"])
    if st.session_state.get("owner") != child["id"] or "chat" not in st.session_state:
        st.session_state.owner = child["id"]
        st.session_state.chat = new_state(target, context)
        st.session_state.messages = []
    chat = st.session_state.chat
    chat["target"], chat["context"] = target, context
    mode = st.radio("Input", ["Chat", "Form"], horizontal=True)

    if mode == "Chat":
        if st.button("New case"):
            st.session_state.chat = chat = new_state(target, context)
            st.session_state.messages = []
        prompt = st.chat_input("e.g. His sugar is 300 and he is vomiting")
        if prompt:
            reply = respond(chat, prompt)
            st.session_state.messages += [("user", prompt), ("assistant", reply)]
            reading = chat.pop("new_reading", None)
            if reading is not None:
                db.add_reading(child["id"], reading)
        glucose, ketones = chat["glucose"], chat["ketones"]
        symptoms = [k for k, v in chat["symptoms"].items() if v]
    else:
        left, right = st.columns(2)
        with left:
            glucose = st.number_input("Blood sugar (mg/dL), empty = not checked", 10, 700, value=None)
            ketones = st.number_input("Blood ketones (mmol/L), empty = not checked", 0.0, 15.0, value=None, step=0.1)
        with right:
            st.write("Symptoms")
            symptoms = [k for k, label in SYMPTOMS.items() if st.checkbox(label)]
        if st.button("Save reading to history", disabled=glucose is None):
            db.add_reading(child["id"], glucose)
            st.success("Reading saved.")

    initial = build_facts(glucose, ketones, symptoms, target, context)
    facts, trace, blocked = forward_chain(initial)
    t1, t2, t3, t4, t5 = st.tabs(["Chat" if mode == "Chat" else "Guidance", "Forward chaining",
                                  "Backward chaining", "Rules + Logic", "Ontology"])
    with t1:
        if mode == "Chat":
            with st.chat_message("assistant"):
                st.write("Hello, I am DiabetesGuard. Tell me the blood sugar, ketones or symptoms.")
            for role, text in st.session_state.messages:
                with st.chat_message(role):
                    st.markdown(text)
        elif glucose is None and ketones is None and not symptoms:
            st.info("Enter blood sugar, ketones or symptoms.")
        else:
            advice = prioritized_advice(facts)
            if not advice:
                st.warning("No rule could reach a conclusion. This does NOT mean the child is safe. Speak to a doctor.")
            for msg in advice:
                box = st.error if msg.startswith(("EMERGENCY", "URGENT", "LOW", "HIGH")) else st.info
                box(msg)
    with t2:
        st.subheader("1. Initial facts")
        st.code("\n".join(f"{f}({child['name']})" for f in sorted(initial)) or "No facts", language=None)
        st.subheader("2. Rules fired")
        if not trace:
            st.write("No rule fired.")
        for i, r in enumerate(trace, 1):
            with st.container(border=True):
                st.markdown(f"**Step {i}: {r['id']} → `{r['then']}`**")
                st.code(r["logic"], language=None)
                st.write(f"**Why:** {r['why']}  |  **Source:** {r['source']}")
        if blocked:
            st.subheader("3. Blocked default rules (non-monotonic)")
            for r, hits in blocked:
                st.warning(f"{r['id']} ({r['then']}) was blocked because these are true: {', '.join(sorted(hits))}")
    with t3:
        goal = st.selectbox("Goal to prove", ["dka_risk", "emergency", "urgent_care", "hypoglycemia"])
        ok, lines = backward_chain(goal, initial)
        (st.success if ok else st.info)("Proved" if ok else "Not provable from the current facts")
        st.code("\n".join(lines), language=None)
    with t4:
        st.table([{"ID": r["id"], "IF": " AND ".join(sorted(r["if_"])),
                   "UNLESS": ", ".join(sorted(r["unless"])) or "-", "THEN": r["then"],
                   "Logic": r["logic"], "Source": r["source"]} for r in RULES])
    with t5:
        dot = "digraph {\nrankdir=LR;\n" + "".join(f'"{s}" -> "{o}" [label="{p}"];\n' for s, p, o in ONTOLOGY) + "}"
        st.graphviz_chart(dot)
