---
title: FocusPilot
emoji: 🧭
colorFrom: indigo
colorTo: teal
sdk: docker
app_port: 8501
pinned: false
---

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

## Files in This Repository

- `app.py` — Complete Streamlit UI + Groq LLM multi-agent pipeline (with built-in deterministic fallback mode if no API key is provided).
- `requirements.txt` — Lightweight Python dependencies (`streamlit`, `groq`).
- `Dockerfile` — Container definition so Hugging Face Spaces launches `streamlit run app.py` on port `8501`.
- `README.md` — Project documentation and Hugging Face Spaces Docker configuration.

---

## Quick Start (3 Ways to Run)

### 1. Deploy on Hugging Face Spaces (Live Working Link)
1. Create a new Space on [Hugging Face Spaces](https://huggingface.co/new-space) and select **Docker** (Blank) as the SDK.
2. Upload `app.py`, `requirements.txt`, `Dockerfile`, and `README.md`.
3. Go to **Space Settings → Variables and secrets → New secret**:
   - Name: `GROQ_API_KEY`
   - Value: Your Groq API key from [console.groq.com](https://console.groq.com)
4. Wait ~1 minute for the Space to build and open your live app link.

### 2. Run Locally
```bash
pip install -r requirements.txt
export GROQ_API_KEY="your_groq_api_key_here"   # Windows PowerShell: $env:GROQ_API_KEY="your_key"
streamlit run app.py
```

### 3. Test in Google Colab
```python
!pip install -q streamlit groq
# Paste app.py and requirements.txt into your Colab workspace, or run via localtunnel/ngrok
```

---

## Hackathon Live Demo Walkthrough (60 Seconds)

1. Click **✨ Try Student Demo Day** in the left sidebar.
2. Review the highlighted **Start Here — Next Tiny Action** card in **✨ Plan**.
3. Open **📅 Schedule & Replan**, check off a couple of micro-steps or mark one task done.
4. Click **🐢 Fell behind (lost 1h)** $\rightarrow$ **🔁 Adapt Remaining Schedule**.
5. Observe the **What FocusPilot Adapted** summary and revised timeline.
6. Open **⏱️ Focus Timer** to start an adaptive focus sprint, or **📊 Insights** to view momentum and the technical agent trace.
