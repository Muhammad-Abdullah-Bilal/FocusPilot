# 🧭 FocusPilot — Adaptive Executive Function Agent for ADHD

FocusPilot is an **Agentic AI productivity & executive-function assistant** built for individuals with ADHD and anyone who struggles with task overwhelm, procrastination, time blindness, or disrupted plans.

Instead of giving users another static to-do list, FocusPilot runs a continuous multi-step agent loop:
1. **Task Breakdown Agent** — Converts messy natural-language responsibilities into tiny, concrete micro-steps.
2. **Smart Prioritization & Initiation Coach** — Scores deadlines, importance, and current energy level, then surfaces **one smallest 2-minute starting action**.
3. **Adaptive Action Scheduler** — Generates a realistic time-blocked schedule with recovery breaks inside available hours.
4. **Progress Monitoring Agent** — Tracks micro-step completion, partial progress, energy drops, and task friction.
5. **Automatic Replanning Agent** — Dynamically recalculates priorities and rebuilds the remaining schedule when plans slip, explaining *what changed and why*.

> **Scope Note:** FocusPilot is a productivity and self-management support tool, not a medical diagnostic or treatment application.

---

## Repository Structure

- `app.py` — Complete Streamlit UI + Groq LLM multi-agent pipeline (with built-in deterministic fallback mode if no API key is provided).
- `requirements.txt` — Python dependencies (`streamlit`, `groq`).
- `.streamlit/config.toml` — Indigo/Slate light theme configuration for Streamlit.
- `.gitignore` — Excludes `.streamlit/secrets.toml` and temporary files so API keys are never pushed to GitHub.

---

## Free Deployment on Streamlit Community Cloud

1. Open [share.streamlit.io](https://share.streamlit.io/) and sign in with **GitHub**.
2. Click **Create app** $\rightarrow$ **Deploy a public app from GitHub**.
3. Select:
   - **Repository:** `Muhammad-Abdullah-Bilal/FocusPilot`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Click **Advanced settings...** $\rightarrow$ **Secrets**, and paste:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
5. Click **Save** $\rightarrow$ **Deploy!**. Your public `*.streamlit.app` link will be live in ~1–2 minutes.

---

## Run Locally

```bash
pip install -r requirements.txt
# Add GROQ_API_KEY = "your_key" to .streamlit/secrets.toml
streamlit run app.py
```

---

## Hackathon Live Demo Walkthrough (60 Seconds)

1. Click **✨ Try Student Demo Day** in the left sidebar.
2. Review the highlighted **Start Here — Next Tiny Action** card in **✨ Plan**.
3. Open **📅 Schedule & Replan**, check off a couple of micro-steps or mark one task done.
4. Click **🐢 Fell behind (lost 1h)** $\rightarrow$ **🔁 Adapt Remaining Schedule**.
5. Observe the **What FocusPilot Adapted** summary and revised timeline.
6. Open **⏱️ Focus Timer** to start an adaptive focus sprint, or **📊 Insights** to view momentum and the technical agent trace.
