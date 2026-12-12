# AI Quiz Generator 🧠

An interactive quiz and study diagnostic web application built with Streamlit and Groq (`openai/gpt-oss-120b`). Generate multiple-choice quizzes from any topic or from pasted or uploaded study material, take them against a live timer, review weak concepts with AI study feedback, and export or share your results.

**Live app:** https://quizgenerator-ai.streamlit.app/

**Level:** Intermediate · **Status:** Working MVP for personal and small-scale use (see [Project Level](#project-level))

> **Note: if the app is asleep.** This app is hosted on the free tier of Streamlit Community Cloud, which puts apps to sleep after a period of inactivity. If you see a message such as *"This app has gone to sleep due to inactivity"*, simply click **"Yes, get this app back up!"** and wait a few seconds while it restarts. Nothing is wrong with the app.

No installation is required. Open the link, enter a topic or upload your study material, and start your quiz.

---

## Table of Contents

1. [Features](#features)
2. [How to Use the App](#how-to-use-the-app)
3. [Scoring and Rank Badges](#scoring-and-rank-badges)
4. [Tech Stack and Project Structure](#tech-stack-and-project-structure)
5. [Run Locally](#run-locally)
6. [Deploy on Streamlit Community Cloud](#deploy-on-streamlit-community-cloud)
7. [Configuration](#configuration)
8. [Data Storage and Privacy](#data-storage-and-privacy)
9. [Project Level](#project-level)
10. [Known Limitations](#known-limitations)
11. [Troubleshooting](#troubleshooting)
12. [Disclaimer](#disclaimer)
13. [Author](#author)

---

## Features

| Area | What it does |
|---|---|
| Instant quiz generation | Creates 2 to 10 multiple-choice questions at Easy, Medium, or Hard difficulty using `openai/gpt-oss-120b`. Each question is tagged with a short subtopic. |
| Topic and study material support | Generates quizzes from a topic prompt, pasted study notes, or uploaded `.txt` and `.pdf` files. If only notes are given, the quiz is titled "Study Notes Quiz". |
| Live timer | Choose a countdown of 2, 5, 10, or 15 minutes, or run an untimed stopwatch. A live banner at the top updates every second without interrupting answer selection. |
| Results and weak-area diagnosis | Shows score, accuracy, completion time (marked "On time" or "Over limit"), a rank badge, a subtopic breakdown, and short AI study tips for the concepts you missed. |
| Targeted practice | Launches a follow-up quiz focused on the weak subtopics that were detected. |
| Share and export | Copy a formatted score summary card, download a full Markdown study report (`.md`) with a question-by-question review, and view your five most recent runs in the sidebar. |
| Flexible API key handling | Uses `GROQ_API_KEY` from Streamlit Secrets or environment variables by default, with an optional custom key in the sidebar. |

---

## How to Use the App

1. **Open the app:** https://quizgenerator-ai.streamlit.app/
2. **Set up the quiz in the sidebar (⚙️ Quiz Settings):** choose the number of questions (2 to 10), the difficulty (Easy, Medium, or Hard), and the timer (a 2, 5, 10, or 15-minute countdown, or no limit for a stopwatch).
3. **Choose your source:** type a topic, or open **Add Study Notes or Upload PDF/TXT** to paste notes or upload a `.txt` or `.pdf` file. A topic is optional when you provide notes.
4. **Press Generate Quiz.** The timer banner appears at the top while you select answers.
5. **Press Submit Quiz.** If time runs out, you can still submit and see your results.
6. **Review your results:** score, accuracy, time, rank badge, a shareable score card, weak areas with study tips, and a full question review with explanations.
7. **Practise weak areas:** press **Practice Weak Areas** to start a new quiz built from your missed subtopics. It uses the question count and timer currently selected in the sidebar. If you answered everything correctly, the button becomes **Start New Quiz**.
8. **Share or save:** copy the text score card, or download the Markdown study report.

---

## Scoring and Rank Badges

Accuracy is the number of correct answers divided by the number of questions. Unanswered questions count as incorrect.

| Accuracy | Rank badge |
|---|---|
| 90% or more | 🏆 Master |
| 75% to 89% | 🌟 Sharp |
| 50% to 74% | 📈 Rising |
| Below 50% | 🌱 Learner |

A subtopic is marked as a weak area when at least one of its questions was answered incorrectly.

---

## Tech Stack and Project Structure

- **Python 3.10 or newer**
- **Streamlit 1.37 or newer** for the interface (uses `st.fragment` for the live timer): https://streamlit.io/
- **Groq Python SDK** for LLM inference (`openai/gpt-oss-120b`): https://console.groq.com/
- **pypdf** for reading uploaded PDF files: https://pypdf.readthedocs.io/
- **python-dotenv** for environment variable management: https://pypi.org/project/python-dotenv/

```
Quiz_Generator/
├── .streamlit/
│   └── secrets.toml      # Local secrets (do not commit to Git)
├── app.py                # Main Streamlit application
├── requirements.txt      # Python dependencies
├── .gitignore            # Ignores secrets, .env, and cache files
└── README.md             # Project documentation
```

---

## Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/ayeshaasghar-ai/Quiz_Generator.git
   cd Quiz_Generator
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Add your Groq API key.** Create the file `.streamlit/secrets.toml`:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
   Alternatively, set `GROQ_API_KEY` as an environment variable or in a `.env` file. You can also paste a custom key in the app sidebar.
4. **Start the app**
   ```bash
   streamlit run app.py
   ```
5. Open the address shown in the terminal (usually http://localhost:8501).

---

## Deploy on Streamlit Community Cloud

1. **Get a Groq API key:** sign up at https://console.groq.com, open **API Keys**, and create a key.
2. **Upload to GitHub:** push `app.py`, `requirements.txt`, `.gitignore`, and `README.md` to your repository. Do not upload `.streamlit/secrets.toml`.
3. **Create the app:** go to https://share.streamlit.io, sign in with GitHub, choose **Create app**, then select the repository, branch `main`, and main file `app.py`.
4. **Add the secret:** under **Advanced settings → Secrets**, paste:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
5. **Deploy.** To change the key later, open **⋮ → Settings → Secrets**.

Visitors do not need their own key. The key stored in Secrets is used for everyone, and the sidebar key is only an optional override.

---

## Configuration

| Setting | Where | Purpose |
|---|---|---|
| `GROQ_API_KEY` | Streamlit Secrets, environment variable, or `.env` file | Lets the app call Groq to generate quizzes and study feedback |
| Custom API key | App sidebar, under **Custom API Key (Optional)** | Overrides the default key. It is taken first when filled in |
| `MODEL_NAME` | Top of `app.py` | Groq model used for quiz generation and feedback (`openai/gpt-oss-120b`). Change it if Groq retires the model |

---

## Data Storage and Privacy

**This app does not use a database or save anything on a server.** Your recent runs (the last five are shown in the sidebar) are kept only in your browser session. They disappear when you refresh the page, close the tab, or when the app restarts after sleeping. To keep a result, download the Markdown study report after each quiz.

**What is sent to Groq:** your topic, the first 6,000 characters of your pasted or uploaded study material, the quiz questions, and your missed answers (to write study tips). Please avoid uploading confidential or sensitive documents.

**API key safety:**

- A key pasted in the sidebar is used for your session and is not saved by the app.
- Never put your API key inside `app.py` or commit it to GitHub. Keep `.streamlit/secrets.toml` and `.env` listed in `.gitignore`.
- If a key is ever exposed, delete it in the Groq console and create a new one.

---

## Project Level

| | |
|---|---|
| **Difficulty** | Intermediate. The whole app is one Python file with no database, but it combines several moving parts: a live timer, AI output in JSON, file parsing, and results analysis. |
| **Maturity** | Working MVP (minimum viable product). Suitable for personal use, study, demos, and a small group of users. It is not yet a production-grade system. |

**Concepts it demonstrates**

- Building an interactive UI with Streamlit (session state, forms, containers, and fragments)
- A live countdown and stopwatch that refresh every second using `st.fragment`
- Prompting an LLM to return structured JSON, then parsing it into quiz questions
- Extracting text from `.txt` and `.pdf` uploads
- Analysing results by subtopic and turning them into targeted follow-up practice
- Generating downloadable Markdown reports
- Keeping secrets out of code, with a user-supplied key override, and deploying from GitHub to Streamlit Community Cloud

**What would make it production-grade**

- Checking that each generated answer matches one of its options before showing the quiz
- Usage limits per user, so one shared key is not used up by heavy traffic
- A database and user accounts so history is saved between sessions
- Automated tests and monitoring

---

## Known Limitations

- Questions are generated by an AI model, so they can occasionally be inaccurate, ambiguous, or too easy or hard for the chosen level. The app does not check that the model's stated correct answer matches one of the listed options.
- Only the first 6,000 characters of study material are used, so very long notes or PDFs are truncated.
- PDFs that contain only scanned images (no selectable text) may not be readable, because text is extracted with `pypdf`.
- There are no per-user usage limits. Everyone shares the app's Groq key unless they paste their own, and the free Groq tier has usage limits, so heavy use may be slowed or temporarily blocked.
- Results are not saved between sessions (see [Data Storage and Privacy](#data-storage-and-privacy)).

---

## Troubleshooting

| Problem | Fix |
|---|---|
| App is asleep | Click **"Yes, get this app back up!"** and wait a few seconds |
| "No Groq API key found" | Add `GROQ_API_KEY` in Streamlit Secrets, or paste a valid key in the sidebar |
| "Could not generate quiz" | Wait a moment and try again. Check that the key is valid, the Groq usage limit has not been reached, and the model name is still available |
| "Enter a topic or add study notes/PDF first" | Type a topic, or paste notes or upload a file before pressing Generate Quiz |
| PDF produces no questions from its content | The PDF is probably a scan. Use a text-based PDF or paste the text instead |
| My recent runs disappeared | History lives only in the browser session. Download the study report after each quiz to keep it |
| Deployment fails | Confirm `app.py` and `requirements.txt` are at the root of the repository |

---

## Disclaimer

This tool is intended for study practice. AI-generated questions and explanations may contain mistakes, so please verify important facts with your textbooks, notes, or trusted sources.

---

## Author

**Ayesha**
GitHub: [@ayeshaasghar-ai](https://github.com/ayeshaasghar-ai)

If you find this project useful, consider giving the repository a ⭐.
