import json
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"

st.set_page_config(page_title="AI Quiz Generator", page_icon="🧠", layout="centered")
st.title("🧠 AI Quiz Generator")
st.caption(f"Powered by Groq (`{MODEL_NAME}`)")

# Sidebar for API key & quiz settings
with st.sidebar:
    st.header("Configuration")
    env_key = os.getenv("GROQ_API_KEY", "")
    api_key = st.text_input(
        "Groq API Key",
        value=env_key,
        type="password",
        help="Get a free API key from console.groq.com",
    )
    num_questions = st.slider("Number of Questions", min_value=2, max_value=10, value=5)
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

topic = st.text_input(
    "Enter a quiz topic",
    placeholder="e.g., Python decorators, World War II, Photosynthesis",
)


def generate_quiz(client: Groq, quiz_topic: str, count: int, level: str) -> list[dict]:
    prompt = f"""
Create {count} {level.lower()} multiple-choice questions about: "{quiz_topic}".
Return ONLY a valid JSON object with this exact structure:
{{
  "questions": [
    {{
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


if st.button("Generate Quiz", type="primary"):
    if not api_key:
        st.error("Please enter your `GROQ_API_KEY` in the sidebar or set it in a `.env` file.")
    elif not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        with st.spinner("Generating your quiz..."):
            try:
                groq_client = Groq(api_key=api_key)
                st.session_state["quiz_questions"] = generate_quiz(
                    groq_client, topic.strip(), num_questions, difficulty
                )
                st.session_state["submitted"] = False
            except Exception as exc:
                st.error(f"Could not generate quiz: {exc}")

# Render active quiz
if "quiz_questions" in st.session_state:
    questions = st.session_state["quiz_questions"]
    user_answers = {}

    with st.form("quiz_form"):
        for idx, q in enumerate(questions):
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

# Show score & explanations after submission
if st.session_state.get("submitted"):
    saved_answers = st.session_state.get("user_answers", {})
    score = 0

    for idx, q in enumerate(questions):
        chosen = saved_answers.get(idx)
        correct = q["answer"]
        if chosen == correct:
            score += 1
            st.success(f"Q{idx + 1}: Correct! ({correct})")
        else:
            st.error(f"Q{idx + 1}: Your answer: {chosen or 'None'} | Correct answer: {correct}")
        st.caption(f"Explanation: {q.get('explanation', '')}")

    st.info(f"**Final Score:** {score} / {len(questions)}")
