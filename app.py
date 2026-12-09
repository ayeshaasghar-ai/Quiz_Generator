from collections import defaultdict
from datetime import datetime
from io import BytesIO
import json
import os
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader
import streamlit as st

load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"

st.set_page_config(page_title="AI Quiz Generator", page_icon="🧠", layout="centered")
st.title("🧠 AI Quiz Generator")
st.caption(f"Powered by Groq (`{MODEL_NAME}`)")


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


def build_results_markdown(
    quiz_topic: str,
    level: str,
    score: int,
    total: int,
    accuracy: float,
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


st.session_state.setdefault("quiz_history", [])

# Sidebar configuration
with st.sidebar:
    st.header("Configuration")
    sidebar_key = st.text_input(
        "Groq API Key (optional)",
        value="",
        type="password",
        help="Leave blank to use the app's configured key, or enter your own key from console.groq.com.",
    )
    num_questions = st.slider("Number of Questions", min_value=2, max_value=10, value=5)
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

    if st.session_state["quiz_history"]:
        st.divider()
        st.subheader("Session History")
        for item in reversed(st.session_state["quiz_history"][-5:]):
            st.caption(
                f"{item['topic']} ({item['difficulty']}): "
                f"{item['score']}/{item['total']} ({item['accuracy']:.0f}%)"
            )

api_key = sidebar_key.strip() or get_secret_or_env_key()

topic = st.text_input(
    "Enter a quiz topic",
    placeholder="e.g., Python decorators, World War II, Photosynthesis",
)

with st.expander("Optional: Generate from Study Notes or PDF/TXT"):
    pasted_notes = st.text_area(
        "Paste study notes",
        height=120,
        placeholder="Paste notes or paragraphs here to base questions on your own material...",
    )
    uploaded_file = st.file_uploader("Or upload a .txt or .pdf file", type=["txt", "pdf"])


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
        material_block = f"\nUse this study material as your primary source:\n\"\"\"\n{clipped}\n\"\"\"\n"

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
            "You answered every question right. No weak areas detected on this quiz—"
            "try increasing the difficulty or question count."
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
Keep it under 160 words.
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
    study_material: str = "",
    focus_areas: list[str] | None = None,
) -> None:
    if not active_api_key:
        st.error(
            "No Groq API key found. Add `GROQ_API_KEY` to Streamlit Secrets or enter one in the sidebar."
        )
        return

    effective_topic = quiz_topic.strip() or ("Uploaded Study Material" if study_material.strip() else "")
    if not effective_topic:
        st.warning("Please enter a topic or provide study notes/file first.")
        return

    with st.spinner("Generating your quiz..."):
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
            st.session_state["submitted"] = False
            st.session_state["history_recorded"] = False
            st.session_state.pop("weak_area_advice", None)
        except Exception as exc:
            st.error(f"Could not generate quiz: {exc}")


combined_material = "\n\n".join(
    part for part in [pasted_notes.strip(), extract_uploaded_text(uploaded_file)] if part
)

if st.button("Generate Quiz", type="primary"):
    start_quiz(api_key, topic, num_questions, difficulty, study_material=combined_material)

# Render active quiz
if "quiz_questions" in st.session_state:
    questions = st.session_state["quiz_questions"]
    user_answers = {}

    with st.form("quiz_form"):
        for idx, q in enumerate(questions):
            subtopic_label = q.get("subtopic", "General")
            st.caption(f"Concept: {subtopic_label}")
            st.subheader(f"Q{idx + 1}. {q['question']}")
            user_answers[idx] = st.radio(
                "Choose an answer:",
                options=q["options"],
                key=f"q_{idx}",
                index=None,
            )
            st.divider()

        submitted = st.form_submit_button("Submit Answers")
        if submitted:
            st.session_state["submitted"] = True
            st.session_state["user_answers"] = user_answers
            st.session_state.pop("weak_area_advice", None)

# Show final results and weak areas after submission
if st.session_state.get("submitted"):
    questions = st.session_state.get("quiz_questions", [])
    saved_answers = st.session_state.get("user_answers", {})
    active_topic = st.session_state.get("quiz_topic", topic.strip() or "General")
    active_level = st.session_state.get("quiz_difficulty", difficulty)
    active_material = st.session_state.get("quiz_material", "")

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
        })
        st.session_state["history_recorded"] = True

    st.divider()
    st.header("📊 Quiz Results")

    col1, col2, col3 = st.columns(3)
    col1.metric("Score", f"{score} / {len(questions)}")
    col2.metric("Accuracy", f"{accuracy:.0f}%")
    col3.metric("Weak Areas", len(weak_subtopics_display))

    if accuracy >= 80:
        st.success("Strong performance! You have a solid grasp of most of this material.")
    elif accuracy >= 50:
        st.warning("Decent start—reviewing your missed concepts will boost your score quickly.")
    else:
        st.error("Tough round—focus on the weak areas below before retaking.")

    st.subheader("🎯 Weak Areas to Focus On")
    advice_text = ""
    if weak_subtopics_display:
        st.write("**Concepts with missed questions:** " + ", ".join(weak_subtopics_display))
        if "weak_area_advice" not in st.session_state and api_key:
            with st.spinner("Analyzing your weak areas..."):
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

        if st.button("Practice Weak Areas"):
            start_quiz(
                api_key,
                active_topic,
                num_questions,
                active_level,
                study_material=active_material,
                focus_areas=weak_subtopic_names,
            )
            st.rerun()
    else:
        advice_text = "No weak areas found—100% accuracy across all concepts."
        st.success(advice_text)

    report_md = build_results_markdown(
        quiz_topic=active_topic,
        level=active_level,
        score=score,
        total=len(questions),
        accuracy=accuracy,
        weak_subtopics=weak_subtopics_display,
        advice=advice_text,
        questions=questions,
        answers=saved_answers,
    )
    st.download_button(
        label="Download Results (Markdown)",
        data=report_md,
        file_name=f"{active_topic.lower().replace(' ', '_')}_quiz_results.md",
        mime="text/markdown",
    )

    st.subheader("📝 Question-by-Question Review")
    for idx, q in enumerate(questions):
        chosen = saved_answers.get(idx)
        correct = q["answer"]
        subtopic = q.get("subtopic", "General")
        if chosen == correct:
            st.success(f"Q{idx + 1} [{subtopic}]: Correct — {correct}")
        else:
            st.error(
                f"Q{idx + 1} [{subtopic}]: Your answer: {chosen or 'None'} | Correct: {correct}"
            )
        st.caption(f"Explanation: {q.get('explanation', '')}")
