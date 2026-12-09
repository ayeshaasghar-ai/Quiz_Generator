from collections import defaultdict
from datetime import datetime
from io import BytesIO
import json
import os
import time
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader
import streamlit as st

load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"

st.set_page_config(page_title="AI Quiz Generator", page_icon="🧠", layout="centered")

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 740px;
    }
    .share-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        color: #f8fafc;
        padding: 1.5rem;
        border-radius: 14px;
        border: 1px solid #334155;
        margin: 0.75rem 0 1rem 0;
    }
    .share-card h3 {
        margin: 0 0 0.4rem 0;
        color: #38bdf8;
        font-size: 1.25rem;
    }
    .share-card p {
        margin: 0.25rem 0;
        font-size: 0.95rem;
        color: #e2e8f0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_secret_or_env_key() -> str:
    """Read GROQ_API_KEY from Streamlit secrets first, then environment variables."""
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "").strip()


def extract_uploaded_text(uploaded_file) -> str:
    """Extract plain text from an uploaded .txt or .pdf file."""
    if uploaded_file is None:
        return ""
    name = uploaded_file.name.lower()
    raw_bytes = uploaded_file.getvalue()

    if name.endswith(".txt"):
        return raw_bytes.decode("utf-8", errors="ignore").strip()

    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(raw_bytes))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages_text).strip()

    return ""


def format_duration(seconds: float) -> str:
    total_sec = max(0, int(round(seconds)))
    mins, secs = divmod(total_sec, 60)
    return f"{mins}m {secs:02d}s" if mins else f"{secs}s"


def get_badge(accuracy: float) -> tuple[str, str]:
    if accuracy >= 90:
        return "🏆 Master", "Outstanding mastery!"
    if accuracy >= 75:
        return "🌟 Sharp", "Great command of the topic."
    if accuracy >= 50:
        return "📈 Rising", "Solid foundation—review weak areas to level up."
    return "🌱 Learner", "Good warm-up—practice the weak concepts below."


def build_share_text(
    quiz_topic: str,
    level: str,
    score: int,
    total: int,
    accuracy: float,
    duration_str: str,
    badge: str,
    weak_subtopics: list[str],
) -> str:
    weak_line = ", ".join(weak_subtopics) if weak_subtopics else "None (100% clean sweep!)"
    return (
        "🧠 AI Quiz Generator — Score Card\n"
        f"Topic: {quiz_topic} ({level})\n"
        f"Rank: {badge}\n"
        f"Score: {score}/{total} ({accuracy:.0f}%)\n"
        f"Time: {duration_str}\n"
        f"Focus Areas: {weak_line}"
    )


def build_results_markdown(
    quiz_topic: str,
    level: str,
    score: int,
    total: int,
    accuracy: float,
    duration_str: str,
    weak_subtopics: list[str],
    advice: str,
    questions: list[dict],
    answers: dict,
) -> str:
    lines = [
        f"# Quiz Results: {quiz_topic}",
        f"- **Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- **Difficulty:** {level}",
        f"- **Score:** {score} / {total} ({accuracy:.0f}%)",
        f"- **Time Taken:** {duration_str}",
        f"- **Weak Areas:** {', '.join(weak_subtopics) if weak_subtopics else 'None'}",
        "",
        "## Study Feedback",
        advice,
        "",
        "## Question Review",
    ]
    for idx, q in enumerate(questions):
        chosen = answers.get(idx)
        correct = q["answer"]
        subtopic = q.get("subtopic", "General")
        status = "Correct" if chosen == correct else "Incorrect"
        lines.extend([
            f"### Q{idx + 1} [{subtopic}] — {status}",
            f"- **Question:** {q['question']}",
            f"- **Your Answer:** {chosen or 'None'}",
            f"- **Correct Answer:** {correct}",
            f"- **Explanation:** {q.get('explanation', '')}",
            "",
        ])
    return "\n".join(lines)


def generate_quiz(
    client: Groq,
    quiz_topic: str,
    count: int,
    level: str,
    study_material: str = "",
    focus_areas: list[str] | None = None,
) -> list[dict]:
    material_block = ""
    if study_material.strip():
        clipped = study_material.strip()[:6000]
        material_block = f'\nUse this study material as your primary source:\n"""\n{clipped}\n"""\n'

    focus_block = ""
    if focus_areas:
        focus_block = f"\nFocus specifically on these weak subtopics: {', '.join(focus_areas)}.\n"

    prompt = f"""
Create {count} {level.lower()} multiple-choice questions about: "{quiz_topic}".{material_block}{focus_block}
Each question must include a concise "subtopic" (2-4 words) representing the specific concept tested.
Return ONLY a valid JSON object with this exact structure:
{{
  "questions": [
    {{
      "subtopic": "Specific concept name",
      "question": "Question text here?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "Exact string matching one of the 4 options",
      "explanation": "Brief explanation of why the answer is correct."
    }}
  ]
}}
"""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are a quiz generator that outputs strictly valid JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.6,
        response_format={"type": "json_object"},
    )
    raw_content = response.choices[0].message.content
    data = json.loads(raw_content)
    questions = data.get("questions", [])
    if not isinstance(questions, list) or not questions:
        raise ValueError("Model returned an empty or malformed question list.")
    return questions


def analyze_weak_areas(
    client: Groq, quiz_topic: str, missed_items: list[dict], total_questions: int, score: int
) -> str:
    if not missed_items:
        return (
            "Clean sweep! You answered every question right—try a harder difficulty or a new topic."
        )

    missed_summary = "\n".join(
        f"- Subtopic: {item.get('subtopic', 'General')} | Question: {item['question']} | "
        f"User answer: {item.get('chosen') or 'None'} | Correct: {item['answer']}"
        for item in missed_items
    )
    prompt = f"""
Topic: "{quiz_topic}"
Score: {score}/{total_questions}

Missed questions:
{missed_summary}

Provide a concise, encouraging study feedback summary with:
1. Key weak areas / concepts to review.
2. A short actionable tip on how to study those specific concepts next.
Keep it under 150 words.
"""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are a helpful, concise tutor diagnosing quiz mistakes."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.5,
    )
    return response.choices[0].message.content.strip()


def start_quiz(
    active_api_key: str,
    quiz_topic: str,
    count: int,
    level: str,
    time_limit_mins: int,
    study_material: str = "",
    focus_areas: list[str] | None = None,
) -> None:
    if not active_api_key:
        st.error(
            "No Groq API key found. Add `GROQ_API_KEY` to Streamlit Secrets or enter one in the sidebar."
        )
        return

    effective_topic = quiz_topic.strip() or ("Study Notes Quiz" if study_material.strip() else "")
    if not effective_topic:
        st.warning("Enter a topic or add study notes/PDF first.")
        return

    with st.spinner("Crafting your quiz..."):
        try:
            groq_client = Groq(api_key=active_api_key)
            questions = generate_quiz(
                groq_client,
                effective_topic,
                count,
                level,
                study_material=study_material,
                focus_areas=focus_areas,
            )
            st.session_state["quiz_topic"] = effective_topic
            st.session_state["quiz_difficulty"] = level
            st.session_state["quiz_material"] = study_material
            st.session_state["quiz_questions"] = questions
            st.session_state["quiz_start_time"] = time.time()
            st.session_state["quiz_time_limit"] = time_limit_mins * 60
            st.session_state["quiz_elapsed"] = None
            st.session_state["submitted"] = False
            st.session_state["history_recorded"] = False
            st.session_state.pop("weak_area_advice", None)
        except Exception as exc:
            st.error(f"Could not generate quiz: {exc}")


@st.fragment(run_every=1)
def top_countdown_banner(started_at: float, time_limit: int) -> None:
    elapsed = max(0.0, time.time() - started_at)
    if time_limit > 0:
        remaining = max(0, int(time_limit - elapsed))
        mins, secs = divmod(remaining, 60)
        clock_str = f"{mins:02d}:{secs:02d}"
        if remaining > 30:
            st.info(f"⏳ **Time Remaining:** `{clock_str}`")
        elif remaining > 0:
            st.warning(f"⚠️ **Hurry! Time Remaining:** `{clock_str}`")
        else:
            st.error(
                "⏰ **Time's up!** You can still click **Submit Quiz** below to see your results."
            )
    else:
        mins, secs = divmod(int(elapsed), 60)
        st.info(f"⏱️ **Elapsed Time:** `{mins:02d}:{secs:02d}`")


st.session_state.setdefault("quiz_history", [])

# Header
st.title("🧠 AI Quiz Generator")
st.caption(
    "Generate instant quizzes on any topic or study notes, track your pace, and master weak areas."
)

# Clean Sidebar
with st.sidebar:
    st.header("⚙️ Quiz Settings")
    num_questions = st.slider("Questions", min_value=2, max_value=10, value=5)
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
    time_limit_mins = st.selectbox(
        "Target Timer",
        options=[0, 2, 5, 10, 15],
        index=2,
        format_func=lambda m: "No limit (stopwatch)" if m == 0 else f"{m} minutes",
    )

    with st.expander("🔑 Custom API Key (Optional)"):
        sidebar_key = st.text_input(
            "Groq API Key",
            value="",
            type="password",
            help="Leave empty to use the app's built-in key.",
        )

    if st.session_state["quiz_history"]:
        st.divider()
        st.subheader("📜 Recent Runs")
        for item in reversed(st.session_state["quiz_history"][-5:]):
            time_label = f" · {item['time']}" if item.get("time") else ""
            st.caption(
                f"**{item.get('topic', 'Quiz')}** ({item.get('difficulty', 'Medium')}) — "
                f"{item.get('score', 0)}/{item.get('total', 0)} "
                f"({item.get('accuracy', 0):.0f}%){time_label}"
            )
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state["quiz_history"] = []
            st.rerun()

api_key = sidebar_key.strip() or get_secret_or_env_key()

# Setup Card
with st.container(border=True):
    topic = st.text_input(
        "What do you want to be quizzed on?",
        placeholder="e.g., Python decorators, Photosynthesis, World War II",
    )
    with st.expander("📄 Add Study Notes or Upload PDF/TXT (Optional)"):
        pasted_notes = st.text_area(
            "Paste study notes",
            height=110,
            placeholder="Paste text here to generate questions directly from your notes...",
        )
        uploaded_file = st.file_uploader("Upload a .txt or .pdf file", type=["txt", "pdf"])

    combined_material = "\n\n".join(
        part for part in [pasted_notes.strip(), extract_uploaded_text(uploaded_file)] if part
    )

    if st.button("✨ Generate Quiz", type="primary", use_container_width=True):
        start_quiz(
            api_key,
            topic,
            num_questions,
            difficulty,
            time_limit_mins,
            study_material=combined_material,
        )

# Active Quiz View
if "quiz_questions" in st.session_state and not st.session_state.get("submitted"):
    questions = st.session_state["quiz_questions"]
    start_ts = st.session_state.get("quiz_start_time", time.time())
    limit_sec = st.session_state.get("quiz_time_limit", 0)

    top_countdown_banner(start_ts, limit_sec)

    user_answers = {}
    with st.form("quiz_form"):
        for idx, q in enumerate(questions):
            with st.container(border=True):
                st.caption(f"Question {idx + 1} of {len(questions)} · {q.get('subtopic', 'General')}")
                st.markdown(f"**{q['question']}**")
                user_answers[idx] = st.radio(
                    "Select an option:",
                    options=q["options"],
                    key=f"q_{idx}",
                    index=None,
                    label_visibility="collapsed",
                )

        submitted = st.form_submit_button("✅ Submit Quiz", type="primary", use_container_width=True)
        if submitted:
            st.session_state["submitted"] = True
            st.session_state["user_answers"] = user_answers
            st.session_state["quiz_elapsed"] = time.time() - start_ts
            st.session_state.pop("weak_area_advice", None)
            st.rerun()

# Results & Shareable Card View
if st.session_state.get("submitted"):
    questions = st.session_state.get("quiz_questions", [])
    saved_answers = st.session_state.get("user_answers", {})
    active_topic = st.session_state.get("quiz_topic", "General")
    active_level = st.session_state.get("quiz_difficulty", difficulty)
    active_material = st.session_state.get("quiz_material", "")
    elapsed_sec = st.session_state.get("quiz_elapsed") or 0.0
    limit_sec = st.session_state.get("quiz_time_limit", 0)
    duration_str = format_duration(elapsed_sec)
    within_limit = limit_sec == 0 or elapsed_sec <= limit_sec

    score = 0
    missed_items = []
    subtopic_stats = defaultdict(lambda: {"correct": 0, "total": 0})

    for idx, q in enumerate(questions):
        chosen = saved_answers.get(idx)
        correct = q["answer"]
        subtopic = q.get("subtopic", "General")
        subtopic_stats[subtopic]["total"] += 1

        if chosen == correct:
            score += 1
            subtopic_stats[subtopic]["correct"] += 1
        else:
            missed_items.append({**q, "chosen": chosen})

    accuracy = (score / len(questions) * 100) if questions else 0.0
    badge, badge_msg = get_badge(accuracy)

    weak_subtopic_names = [
        name for name, stats in subtopic_stats.items() if stats["correct"] < stats["total"]
    ]
    weak_subtopics_display = [
        f"{name} ({subtopic_stats[name]['correct']}/{subtopic_stats[name]['total']})"
        for name in weak_subtopic_names
    ]

    if not st.session_state.get("history_recorded") and questions:
        st.session_state["quiz_history"].append({
            "topic": active_topic,
            "difficulty": active_level,
            "score": score,
            "total": len(questions),
            "accuracy": accuracy,
            "time": duration_str,
        })
        st.session_state["history_recorded"] = True

    st.header("📊 Quiz Results")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Score", f"{score}/{len(questions)}")
    c2.metric("Accuracy", f"{accuracy:.0f}%")
    c3.metric("Time", duration_str, delta="On time" if within_limit else "Over limit")
    c4.metric("Rank", badge.split()[1])

    weak_card_text = (
        ", ".join(weak_subtopics_display) if weak_subtopics_display else "None — 100% mastery!"
    )
    st.markdown(
        f"""
        <div class="share-card">
            <h3>{badge} · {active_topic}</h3>
            <p><strong>Score:</strong> {score}/{len(questions)} ({accuracy:.0f}%) &nbsp;|&nbsp;
               <strong>Difficulty:</strong> {active_level} &nbsp;|&nbsp;
               <strong>Time:</strong> {duration_str}</p>
            <p><strong>Focus Areas:</strong> {weak_card_text}</p>
            <p style="color:#94a3b8; font-size:0.85rem; margin-top:0.5rem;">{badge_msg}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("📋 Copy Shareable Text Card"):
        share_text = build_share_text(
            active_topic,
            active_level,
            score,
            len(questions),
            accuracy,
            duration_str,
            badge,
            weak_subtopics_display,
        )
        st.code(share_text, language=None)

    st.subheader("🎯 Weak Areas & Study Plan")
    advice_text = ""
    if weak_subtopics_display:
        if "weak_area_advice" not in st.session_state and api_key:
            with st.spinner("Diagnosing weak areas..."):
                try:
                    groq_client = Groq(api_key=api_key)
                    st.session_state["weak_area_advice"] = analyze_weak_areas(
                        groq_client, active_topic, missed_items, len(questions), score
                    )
                except Exception as exc:
                    st.session_state["weak_area_advice"] = f"Could not generate study tips: {exc}"

        advice_text = st.session_state.get("weak_area_advice", "")
        if advice_text:
            st.info(advice_text)
    else:
        advice_text = "No weak areas detected—100% accuracy across all concepts!"
        st.success(advice_text)

    report_md = build_results_markdown(
        quiz_topic=active_topic,
        level=active_level,
        score=score,
        total=len(questions),
        accuracy=accuracy,
        duration_str=duration_str,
        weak_subtopics=weak_subtopics_display,
        advice=advice_text,
        questions=questions,
        answers=saved_answers,
    )

    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        st.download_button(
            label="⬇️ Download Study Report (.md)",
            data=report_md,
            file_name=f"{active_topic.lower().replace(' ', '_')}_results.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with btn_col2:
        if weak_subtopic_names:
            if st.button("🔁 Practice Weak Areas", type="primary", use_container_width=True):
                start_quiz(
                    api_key,
                    active_topic,
                    num_questions,
                    active_level,
                    time_limit_mins,
                    study_material=active_material,
                    focus_areas=weak_subtopic_names,
                )
                st.rerun()
        else:
            if st.button("🆕 Start New Quiz", type="primary", use_container_width=True):
                st.session_state.pop("quiz_questions", None)
                st.session_state["submitted"] = False
                st.rerun()

    st.subheader("📝 Question Review")
    for idx, q in enumerate(questions):
        chosen = saved_answers.get(idx)
        correct = q["answer"]
        subtopic = q.get("subtopic", "General")
        with st.container(border=True):
            if chosen == correct:
                st.success(f"Q{idx + 1} · {subtopic} — Correct ({correct})")
            else:
                st.error(
                    f"Q{idx + 1} · {subtopic} — Your answer: {chosen or 'None'} | Correct: {correct}"
                )
            st.caption(f"💡 {q.get('explanation', '')}")
