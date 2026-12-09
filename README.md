# 🧠 AI Quiz Generator

An interactive quiz and study diagnostic web application built with **Streamlit** and **Groq** (`openai/gpt-oss-120b`). Users can generate multiple-choice quizzes from any topic or from pasted/uploaded `.txt` and `.pdf` study material, take quizzes with a live countdown or stopwatch timer, review weak concepts with AI study feedback, and export or share their results.

## ✨ Features

* **Instant Quiz Generation:** Create 2–10 multiple-choice questions at **Easy**, **Medium**, or **Hard** difficulty using `openai/gpt-oss-120b`.
* **Topic & Study Material Support:** Generate quizzes from a topic prompt, pasted study notes, or uploaded `.txt` and `.pdf` files.
* **Live Countdown & Stopwatch Timer:** Choose a target timer (`2`, `5`, `10`, or `15` minutes) or run an untimed stopwatch with a live top banner that does not interrupt answer selection.
* **Results & Weak-Area Diagnosis:** View score, accuracy percentage, completion time, rank badge, subtopic breakdown, and tailored study tips for missed concepts.
* **Targeted Practice:** Launch a follow-up quiz focused specifically on detected weak subtopics.
* **Shareable Score Card & Export:** Copy a formatted score summary card, download a full Markdown study report (`.md`), and track recent runs in the sidebar.
* **Flexible API Key Handling:** Uses `GROQ_API_KEY` from Streamlit Secrets or environment variables by default, with an optional custom key override in the sidebar.

## 🛠️ Tech Stack

* **Frontend:** [Streamlit](https://streamlit.io/)
* **LLM Inference:** [Groq Python SDK](https://console.groq.com/) (`openai/gpt-oss-120b`)
* **Document Parsing:** [pypdf](https://pypdf.readthedocs.io/)
* **Environment Management:** [python-dotenv](https://pypi.org/project/python-dotenv/)

## 📁 Project Structure

```text
ai-quiz-generator/
├── .streamlit/
│   └── secrets.toml      # Local secrets (do not commit to Git)
├── app.py                # Main Streamlit application
├── requirements.txt      # Python dependencies
├── .gitignore            # Ignores secrets, .env, and cache files
└── README.md             # Project documentation
