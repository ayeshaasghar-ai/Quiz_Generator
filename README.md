# 🧠 AI Quiz Generator

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://quizgenerator-ai.streamlit.app/)

An interactive quiz and study diagnostic web application built with Streamlit and Groq (`openai/gpt-oss-120b`). Users can generate multiple-choice quizzes from any topic or from pasted/uploaded `.txt` and `.pdf` study material, take quizzes with a live countdown or stopwatch timer, review weak concepts with AI study feedback, and export or share their results.

## 🚀 Live Demo

**Try the app here: [quizgenerator-ai.streamlit.app](https://quizgenerator-ai.streamlit.app/)**

No installation required. Open the link, enter a topic or upload your study material, and start your quiz.

> **Note:** The app is hosted on Streamlit Community Cloud and may go to sleep after a period of inactivity. If you see a wake-up screen, click **"Yes, get this app back up!"** and wait a few seconds for it to load.

## ✨ Features

- **Instant Quiz Generation:** Create 2–10 multiple-choice questions at Easy, Medium, or Hard difficulty using `openai/gpt-oss-120b`.
- **Topic & Study Material Support:** Generate quizzes from a topic prompt, pasted study notes, or uploaded `.txt` and `.pdf` files.
- **Live Countdown & Stopwatch Timer:** Choose a target timer (`2`, `5`, `10`, or `15` minutes) or run an untimed stopwatch with a live top banner that does not interrupt answer selection.
- **Results & Weak-Area Diagnosis:** View score, accuracy percentage, completion time, rank badge, subtopic breakdown, and tailored study tips for missed concepts.
- **Targeted Practice:** Launch a follow-up quiz focused specifically on detected weak subtopics.
- **Shareable Score Card & Export:** Copy a formatted score summary card, download a full Markdown study report (`.md`), and track recent runs in the sidebar.
- **Flexible API Key Handling:** Uses `GROQ_API_KEY` from Streamlit Secrets or environment variables by default, with an optional custom key override in the sidebar.

## 🛠️ Tech Stack

- **Frontend:** [Streamlit](https://streamlit.io/)
- **LLM Inference:** [Groq Python SDK](https://console.groq.com/) (`openai/gpt-oss-120b`)
- **Document Parsing:** [pypdf](https://pypdf.readthedocs.io/)
- **Environment Management:** [python-dotenv](https://pypi.org/project/python-dotenv/)

## 📁 Project Structure

```
Quiz_Generator/
├── .streamlit/
│   └── secrets.toml      # Local secrets (do not commit to Git)
├── app.py                # Main Streamlit application
├── requirements.txt      # Python dependencies
├── .gitignore            # Ignores secrets, .env, and cache files
└── README.md             # Project documentation
```

## ⚙️ Run Locally

1. **Clone the repository**

   ```bash
   git clone https://github.com/ayeshaasghar-ai/Quiz_Generator.git
   cd Quiz_Generator
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Add your Groq API key**

   Create `.streamlit/secrets.toml`:

   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```

   Alternatively, set `GROQ_API_KEY` as an environment variable or in a `.env` file. You can also paste a custom key in the app sidebar.

4. **Start the app**

   ```bash
   streamlit run app.py
   ```

## 👩‍💻 Author

**Ayesha**
GitHub: [@ayeshaasghar-ai](https://github.com/ayeshaasghar-ai)

If you find this project useful, consider giving the repository a ⭐.
