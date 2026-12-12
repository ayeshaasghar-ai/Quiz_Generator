# AI Quiz Generator 🧠

An interactive quiz and study diagnostic web application built with Streamlit and Groq (`openai/gpt-oss-120b`). Generate multiple-choice quizzes from any topic or from pasted or uploaded study material, take them against a live timer, review weak concepts with AI study feedback, and export or share your results.

**Live app:** https://quizgenerator-ai.streamlit.app/

> **Note: if the app is asleep.** This app is hosted on the free tier of Streamlit Community Cloud, which puts apps to sleep after a period of inactivity. If you see a message such as *"This app has gone to sleep due to inactivity"*, simply click **"Yes, get this app back up!"** and wait a few seconds while it restarts. Nothing is wrong with the app.

No installation is required. Open the link, enter a topic or upload your study material, and start your quiz.

---

## Table of Contents

1. [Features](#features)
2. [How to Use the App](#how-to-use-the-app)
3. [Tech Stack and Project Structure](#tech-stack-and-project-structure)
4. [Run Locally](#run-locally)
5. [Deploy on Streamlit Community Cloud](#deploy-on-streamlit-community-cloud)
6. [Configuration](#configuration)
7. [Privacy and API Key Handling](#privacy-and-api-key-handling)
8. [Known Limitations](#known-limitations)
9. [Troubleshooting](#troubleshooting)
10. [Disclaimer](#disclaimer)
11. [Author](#author)

---

## Features

| Area | What it does |
|---|---|
| Instant quiz generation | Creates 2 to 10 multiple-choice questions at Easy, Medium, or Hard difficulty using `openai/gpt-oss-120b`. |
| Topic and study material support | Generates quizzes from a topic prompt, pasted study notes, or uploaded `.txt` and `.pdf` files. |
| Live timer | Choose a countdown of 2, 5, 10, or 15 minutes, or run an untimed stopwatch. A live banner at the top does not interrupt answer selection. |
| Results and weak-area diagnosis | Shows score, accuracy percentage, completion time, a rank badge, a subtopic breakdown, and tailored study tips for missed concepts. |
| Targeted practice | Launches a follow-up quiz focused on the weak subtopics that were detected. |
| Share and export | Copy a formatted score summary card, download a full Markdown study report (`.md`), and view recent runs in the sidebar. |
| Flexible API key handling | Uses `GROQ_API_KEY` from Streamlit Secrets or environment variables by default, with an optional custom key in the sidebar. |

---

## How to Use the App

1. **Open the app:** https://quizgenerator-ai.streamlit.app/
2. **Choose your source:** type a topic, paste study notes, or upload a `.txt` or `.pdf` file.
3. **Set the quiz:** pick the number of questions (2 to 10) and the difficulty (Easy, Medium, or Hard).
4. **Pick a timer:** choose a countdown (2, 5, 10, or 15 minutes) or the stopwatch.
5. **Generate and take the quiz.** The timer banner stays at the top while you select answers.
6. **Review your results:** see your score, accuracy, completion time, rank badge, and subtopic breakdown, plus study tips for the concepts you missed.
7. **Practise weak areas:** start a targeted quiz built from your weak subtopics.
8. **Share or save:** copy the score card or download the Markdown study report. Recent runs appear in the sidebar.

---

## Tech Stack and Project Structure

- **Python 3**
- **Streamlit** for the interface: https://streamlit.io/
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

---

## Configuration

| Setting | Where | Purpose |
|---|---|---|
| `GROQ_API_KEY` | Streamlit Secrets, environment variable, or `.env` file | Lets the app call Groq to generate quizzes and study feedback |
| Custom API key | App sidebar (optional) | Overrides the default key for that session |
| Model | `openai/gpt-oss-120b` | The Groq model used for quiz generation and feedback |

---

## Privacy and API Key Handling

- Topics, pasted notes, and uploaded file text are sent to Groq to generate questions and feedback. Please avoid uploading confidential or sensitive documents.
- Never put your API key inside `app.py` or commit it to GitHub. Keep `.streamlit/secrets.toml` and `.env` listed in `.gitignore`.
- If a key is ever exposed, delete it in the Groq console and create a new one.

---

## Known Limitations

- Questions are generated by an AI model, so they can occasionally be inaccurate, ambiguous, or too easy or hard for the chosen level.
- PDFs that contain only scanned images (no selectable text) may not be readable, because text is extracted with `pypdf`.
- Very long study material may be shortened or may reduce the quality of the generated questions.
- Free hosting and the free Groq tier have usage limits, so heavy use may be slowed or temporarily blocked.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| App is asleep | Click **"Yes, get this app back up!"** and wait a few seconds |
| API key error or no quiz generated | Check that `GROQ_API_KEY` is set in Streamlit Secrets, or paste a valid key in the sidebar |
| Request fails or is rate limited | Wait a moment and try again, or check your Groq usage limits in the Groq console |
| PDF shows no text | The PDF is probably a scan. Use a text-based PDF or paste the text instead |
| Deployment fails | Confirm `app.py` and `requirements.txt` are at the root of the repository |

---

## Disclaimer

This tool is intended for study practice. AI-generated questions and explanations may contain mistakes, so please verify important facts with your textbooks, notes, or trusted sources.

---

## Author

**Ayesha**
GitHub: [@ayeshaasghar-ai](https://github.com/ayeshaasghar-ai)

If you find this project useful, consider giving the repository a ⭐.
