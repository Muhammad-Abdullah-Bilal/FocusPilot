import html
import json
import os
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List

import streamlit as st
import streamlit.components.v1 as components

try:
    from groq import Groq
except ImportError:
    Groq = None


# ---------------------------------------------------------------------------
# Page Configuration & Modern Glassmorphic SaaS Design System
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="FocusPilot — Adaptive Executive Function Agent",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --fp-primary: #4f46e5;
        --fp-primary-dark: #4338ca;
        --fp-accent: #0d9488;
        --fp-bg: #f3f6fc;
        --fp-surface: #ffffff;
        --fp-text: #0f172a;
        --fp-muted: #64748b;
        --fp-border: #e2e8f0;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        color: var(--fp-text);
    }

    /* Subtle mesh gradient canvas so elevated white cards pop */
    .stApp {
        background:
            radial-gradient(circle at 8% 4%, rgba(99, 102, 241, 0.12) 0%, transparent 38%),
            radial-gradient(circle at 92% 6%, rgba(20, 184, 166, 0.11) 0%, transparent 36%),
            #f3f6fc !important;
    }

    /* Hide Streamlit chrome clutter while keeping sidebar expand toggle */
    [data-testid="stDecoration"] { display: none !important; }
    [data-testid="stAppDeployButton"] { display: none !important; }
    #MainMenu { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        padding-top: 1.25rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1180px;
    }

    /* Refined Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f8faff 100%) !important;
        border-right: 1px solid #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.25rem !important;
    }
    .fp-side-brand {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
        border-radius: 14px;
        padding: 1rem 1.05rem;
        color: #ffffff;
        margin-bottom: 0.9rem;
        box-shadow: 0 8px 20px -6px rgba(49, 46, 129, 0.45);
    }
    .fp-side-brand-title {
        font-size: 1.15rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }
    .fp-side-brand-sub {
        font-size: 0.78rem;
        color: #c7d2fe;
        margin-top: 3px;
    }

    /* Hero Banner — Rich Indigo-to-Teal Atmospheric Gradient */
    .fp-hero {
        background:
            radial-gradient(circle at 88% 20%, rgba(45, 212, 191, 0.25) 0%, transparent 45%),
            linear-gradient(135deg, #1e1b4b 0%, #312e81 52%, #0f766e 100%);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 18px;
        padding: 1.4rem 1.75rem;
        margin-bottom: 1.15rem;
        color: #ffffff;
        box-shadow: 0 16px 36px -14px rgba(30, 27, 75, 0.45);
    }
    .fp-hero-top {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 1rem;
        flex-wrap: wrap;
    }
    .fp-hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0;
        color: #ffffff;
    }
    .fp-hero-sub {
        font-size: 0.95rem;
        color: #e0e7ff;
        margin: 0.3rem 0 0 0;
        max-width: 720px;
    }
    .fp-status-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.02em;
        backdrop-filter: blur(8px);
        white-space: nowrap;
    }
    .fp-pill-ai {
        background: rgba(16, 185, 129, 0.2);
        color: #a7f3d0;
        border: 1px solid rgba(52, 211, 153, 0.45);
    }
    .fp-pill-demo {
        background: rgba(56, 189, 248, 0.2);
        color: #bae6fd;
        border: 1px solid rgba(56, 189, 248, 0.45);
    }
    .fp-pipeline-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 1rem;
        padding-top: 0.85rem;
        border-top: 1px solid rgba(255, 255, 255, 0.14);
    }
    .fp-step-chip {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.16);
        color: #f8fafc;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
    }

    /* Segmented Pill Navigation Tabs */
    [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(8px);
        border: 1px solid #e2e8f0;
        padding: 6px;
        border-radius: 14px;
        gap: 6px;
        border-bottom: 1px solid #e2e8f0 !important;
        margin-bottom: 1.25rem;
        box-shadow: 0 4px 14px -6px rgba(15, 23, 42, 0.06);
    }
    [data-baseweb="tab-highlight"] {
        display: none !important;
    }
    [data-baseweb="tab"] {
        border-radius: 10px !important;
        padding: 9px 20px !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        color: #475569 !important;
        border: none !important;
        background: transparent !important;
        transition: all 0.18s ease;
    }
    [data-baseweb="tab"]:hover {
        color: #312e81 !important;
        background: #eef2ff !important;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #4f46e5 0%, #4338ca 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px -2px rgba(79, 70, 229, 0.35);
    }

    /* Elevated Card Containers */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 16px !important;
        padding: 0.25rem 0.35rem !important;
        box-shadow: 0 10px 28px -12px rgba(15, 23, 42, 0.08) !important;
    }

    /* TextArea Polish */
    .stTextArea textarea {
        background-color: #f8fafc !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
        color: #0f172a !important;
        font-size: 0.94rem !important;
        line-height: 1.55 !important;
        padding: 0.85rem 1rem !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease;
    }
    .stTextArea textarea:focus {
        background-color: #ffffff !important;
        border-color: #4f46e5 !important;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15) !important;
    }

    /* Turn ugly default Radio circles into sleek selectable Pill Buttons */
    div[data-testid="stRadio"] > div[role="radiogroup"] {
        display: flex !important;
        flex-direction: row !important;
        gap: 8px !important;
        flex-wrap: wrap;
    }
    div[data-testid="stRadio"] label {
        background: #f8fafc !important;
        border: 1.5px solid #e2e8f0 !important;
        border-radius: 10px !important;
        padding: 7px 14px !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: all 0.16s ease;
    }
    div[data-testid="stRadio"] label:hover {
        border-color: #818cf8 !important;
        background: #eef2ff !important;
    }
    div[data-testid="stRadio"] label:has(input:checked) {
        background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%) !important;
        border-color: #4f46e5 !important;
        color: #312e81 !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 6px rgba(79, 70, 229, 0.15);
    }
    /* Hide the default radio circle dot completely */
    div[data-testid="stRadio"] label > div:first-child {
        display: none !important;
    }

    /* Override Streamlit Red Sliders with Indigo Gradient */
    div[data-testid="stSlider"] [data-baseweb="slider"] > div > div > div:nth-child(2) {
        background: linear-gradient(90deg, #4f46e5 0%, #0d9488 100%) !important;
    }
    div[data-testid="stSlider"] [role="slider"] {
        background-color: #4f46e5 !important;
        border: 2px solid #ffffff !important;
        box-shadow: 0 2px 8px rgba(79, 70, 229, 0.45) !important;
    }
    div[data-testid="stSlider"] [data-testid="stThumbValue"] {
        color: #4f46e5 !important;
        font-weight: 700 !important;
    }

    /* Checkboxes Indigo */
    div[data-testid="stCheckbox"] input:checked + div {
        background-color: #4f46e5 !important;
        border-color: #4f46e5 !important;
    }

    /* Progress Bar Gradient */
    div[data-testid="stProgress"] > div > div > div > div {
        background: linear-gradient(90deg, #4f46e5 0%, #10b981 100%) !important;
    }

    /* Primary & Secondary Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5 0%, #4338ca 55%, #0d9488 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        padding: 0.65rem 1.2rem !important;
        letter-spacing: 0.01em;
        box-shadow: 0 6px 16px -4px rgba(79, 70, 229, 0.4) !important;
        transition: transform 0.14s ease, box-shadow 0.14s ease !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 22px -4px rgba(79, 70, 229, 0.5) !important;
    }
    .stButton > button[kind="secondary"] {
        border-radius: 10px !important;
        border: 1px solid #cbd5e1 !important;
        background-color: #ffffff !important;
        color: #1e293b !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        transition: all 0.15s ease !important;
    }
    .stButton > button[kind="secondary"]:hover {
        border-color: #4f46e5 !important;
        color: #4f46e5 !important;
        background-color: #eef2ff !important;
    }

    /* Card Headings */
    .fp-card-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: #1e1b4b;
        margin-bottom: 0.15rem;
    }
    .fp-card-sub {
        font-size: 0.84rem;
        color: #64748b;
        margin-bottom: 0.75rem;
    }

    /* Initiation Spotlight Card */
    .fp-start-card {
        background: linear-gradient(135deg, #ecfdf5 0%, #f0fdfa 60%, #eef2ff 100%);
        border: 1px solid #6ee7b7;
        border-left: 6px solid #10b981;
        border-radius: 16px;
        padding: 1.3rem 1.5rem;
        margin: 1.1rem 0 0.8rem 0;
        box-shadow: 0 12px 26px -12px rgba(16, 185, 129, 0.25);
    }
    .fp-start-eyebrow {
        display: inline-block;
        background: #d1fae5;
        color: #047857;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .fp-start-title {
        font-size: 1.24rem;
        font-weight: 800;
        color: #064e3b;
        margin-top: 8px;
    }
    .fp-start-coach {
        font-size: 0.94rem;
        color: #065f46;
        margin-top: 5px;
    }
    .fp-start-step {
        margin-top: 12px;
        padding: 11px 14px;
        background: #ffffff;
        border: 1px solid #a7f3d0;
        border-radius: 11px;
        font-size: 0.94rem;
        color: #0f172a;
        box-shadow: 0 2px 6px rgba(16, 185, 129, 0.06);
    }

    /* Replan Diff Card */
    .fp-replan-card {
        background: linear-gradient(135deg, #eff6ff 0%, #eef2ff 100%);
        border: 1px solid #93c5fd;
        border-left: 5px solid #4f46e5;
        border-radius: 14px;
        padding: 1.05rem 1.2rem;
        margin-bottom: 1rem;
        color: #1e3a8a;
        box-shadow: 0 8px 20px -10px rgba(79, 70, 229, 0.2);
    }

    /* Timeline Schedule Cards */
    .fp-blk {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.65rem;
        box-shadow: 0 4px 12px -6px rgba(15, 23, 42, 0.07);
        transition: transform 0.15s ease;
    }
    .fp-blk-focus { border-left: 5px solid #4f46e5; }
    .fp-blk-break {
        border-left: 5px solid #14b8a6;
        background: linear-gradient(90deg, #f0fdfa 0%, #ffffff 100%);
        border-color: #99f6e4;
    }
    .fp-blk-done {
        border-left: 5px solid #22c55e;
        background: #f8fafc;
        opacity: 0.72;
    }
    .fp-time-chip {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 700;
        color: #4338ca;
        background: #eef2ff;
        padding: 3px 9px;
        border-radius: 999px;
        margin-bottom: 5px;
    }
    .fp-time-chip-break {
        color: #0f766e;
        background: #ccfbf1;
    }

    /* Priority Badges */
    .fp-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.04em;
    }
    .fp-badge-critical { background: #fee2e2; color: #b91c1c; }
    .fp-badge-high { background: #ffedd5; color: #c2410c; }
    .fp-badge-medium { background: #e0e7ff; color: #4338ca; }
    .fp-badge-low { background: #f1f5f9; color: #475569; }

    /* KPI Cards */
    .fp-kpi {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #4f46e5;
        border-radius: 14px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 8px 20px -10px rgba(15, 23, 42, 0.08);
    }
    .fp-kpi-teal { border-top-color: #0d9488; }
    .fp-kpi-amber { border-top-color: #f59e0b; }
    .fp-kpi-label {
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 600;
    }
    .fp-kpi-val {
        font-size: 1.75rem;
        font-weight: 800;
        color: #0f172a;
        margin-top: 3px;
    }

    .fp-footer {
        margin-top: 2.5rem;
        padding-top: 0.9rem;
        border-top: 1px solid #e2e8f0;
        font-size: 0.78rem;
        color: #94a3b8;
        text-align: center;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Constants & Presets
# ---------------------------------------------------------------------------
AVAILABLE_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
]

ENERGY_TO_SPRINT = {
    "Low": 15,
    "Medium": 25,
    "High": 40,
}

PRESET_SCENARIOS = {
    "student": (
        "1. Finish Research Methods assignment due tomorrow at 11:59 PM (haven't started yet, ~90 mins).\n"
        "2. Study chapters 4 and 5 for next week's Cognitive Psychology exam (~75 mins).\n"
        "3. Prepare 6 slides for Friday's team presentation (~60 mins).\n"
        "4. Reply to two overdue emails from project advisor (~15 mins).\n"
        "5. Clean desk and organize laundry (~30 mins)."
    ),
    "deep_work": (
        "1. Finalize hackathon prototype bug fixes due tonight (~60 mins).\n"
        "2. Record 2-minute demo walkthrough video (~30 mins).\n"
        "3. Review pull request from teammate (~25 mins).\n"
        "4. Update submission README and deployment links (~20 mins)."
    ),
    "overwhelmed": (
        "1. Send urgent reply to manager/instructor (~10 mins).\n"
        "2. Pay electricity bill due today (~10 mins).\n"
        "3. Outline main report due in 2 days (~45 mins).\n"
        "4. Tidy workspace and refill water (~15 mins)."
    ),
}

DEMO_BRAIN_DUMP = PRESET_SCENARIOS["student"]


# ---------------------------------------------------------------------------
# Helpers & Automatic Defaults
# ---------------------------------------------------------------------------
def default_start_time_str() -> str:
    now = datetime.now()
    minute = ((now.minute // 10) + 1) * 10
    rounded = now.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=minute)
    return rounded.strftime("%H:%M")


def init_session_state() -> None:
    defaults: Dict[str, Any] = {
        "user_api_key": "",
        "selected_model": AVAILABLE_MODELS[0],
        "brain_dump": "",
        "energy_level": "Medium",
        "available_hours": 3.5,
        "start_time_str": default_start_time_str(),
        "work_interval": 25,
        "auto_timing": True,
        "tasks": [],
        "schedule": [],
        "recommended_task_id": None,
        "initiation_coach_message": "",
        "agent_summary": "",
        "replan_diff": [],
        "encouragement": "",
        "agent_logs": [],
        "insights_history": [],
        "replans_count": 0,
        "sprints_completed": 0,
        "active_timer_mins": 25,
        "micro_nudge": "",
        "using_demo_fallback": False,
        "preset_checkin": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_api_key() -> str:
    if st.session_state.get("user_api_key", "").strip():
        return st.session_state["user_api_key"].strip()
    env_key = os.environ.get("GROQ_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        secret_key = str(st.secrets.get("GROQ_API_KEY", "")).strip()
        if secret_key:
            return secret_key
    except Exception:
        pass
    return ""


def log_agent_event(agent_name: str, action: str, detail: str) -> None:
    st.session_state["agent_logs"].insert(
        0,
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "agent": agent_name,
            "action": action,
            "detail": detail,
        },
    )


def record_insight_event(event_type: str, task_title: str, energy: str, note: str) -> None:
    st.session_state["insights_history"].append(
        {
            "time": datetime.now().strftime("%H:%M"),
            "event": event_type,
            "task": task_title,
            "energy": energy,
            "note": note,
        }
    )


def parse_json_response(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise


def parse_hhmm(time_str: str) -> datetime:
    try:
        parsed = datetime.strptime(time_str.strip(), "%H:%M")
        now = datetime.now()
        return now.replace(hour=parsed.hour, minute=parsed.minute, second=0, microsecond=0)
    except ValueError:
        now = datetime.now()
        return now.replace(hour=14, minute=0, second=0, microsecond=0)


def format_range(start_dt: datetime, duration_mins: int) -> str:
    end_dt = start_dt + timedelta(minutes=duration_mins)
    return f"{start_dt.strftime('%I:%M %p').lstrip('0')} – {end_dt.strftime('%I:%M %p').lstrip('0')}"


def priority_badge_html(label: str) -> str:
    normalized = (label or "Medium").strip().lower()
    cls = "fp-badge-medium"
    if normalized == "critical":
        cls = "fp-badge-critical"
    elif normalized == "high":
        cls = "fp-badge-high"
    elif normalized == "low":
        cls = "fp-badge-low"
    return f'<span class="fp-badge {cls}">{html.escape((label or "Medium").upper())}</span>'


# ---------------------------------------------------------------------------
# Groq Client & Auto Model Discovery
# ---------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def fetch_available_chat_models(api_key: str) -> List[str]:
    if not api_key or Groq is None:
        return AVAILABLE_MODELS
    try:
        client = Groq(api_key=api_key)
        excluded = ("whisper", "orpheus", "prompt-guard", "safeguard", "tts")
        models = [
            m.id
            for m in client.models.list().data
            if not any(tok in m.id.lower() for tok in excluded)
        ]
        if not models:
            return AVAILABLE_MODELS
        preferred_order = ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]
        return [m for m in preferred_order if m in models] + sorted(
            m for m in models if m not in preferred_order
        )
    except Exception:
        return AVAILABLE_MODELS


def call_groq_json(system_prompt: str, user_prompt: str, api_key: str, model: str) -> Dict[str, Any]:
    if Groq is None:
        raise RuntimeError("The `groq` package is not installed. Run `pip install groq`.")
    client = Groq(api_key=api_key)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.25,
            max_tokens=6000,
            response_format={"type": "json_object"},
        )
    except Exception:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.25,
            max_tokens=6000,
        )
    content = response.choices[0].message.content or "{}"
    return parse_json_response(content)


# ---------------------------------------------------------------------------
# Deterministic Fallback Engine
# ---------------------------------------------------------------------------
def fallback_split_tasks(brain_dump: str) -> List[Dict[str, Any]]:
    lines = [
        re.sub(r"^\s*(?:[-*]|\d+[.)])\s*", "", ln).strip()
        for ln in brain_dump.splitlines()
        if ln.strip()
    ]
    if not lines:
        lines = ["Organize top priority task into small steps"]

    parsed_tasks: List[Dict[str, Any]] = []
    for idx, line in enumerate(lines[:8], start=1):
        lower = line.lower()
        est_match = re.search(r"(\d+)\s*(?:min|mins|minutes|m)\b", lower)
        hr_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:hr|hrs|hour|hours|h)\b", lower)
        est_mins = 45
        if est_match:
            est_mins = max(10, min(180, int(est_match.group(1))))
        elif hr_match:
            est_mins = max(15, min(180, int(float(hr_match.group(1)) * 60)))

        urgency = 3
        deadline = "This week"
        if any(w in lower for w in ["today", "tonight", "overdue", "asap", "now"]):
            urgency = 5
            deadline = "Today / Overdue"
        elif any(w in lower for w in ["tomorrow", "due tomorrow"]):
            urgency = 5
            deadline = "Tomorrow"
        elif any(w in lower for w in ["friday", "weekend", "next week"]):
            urgency = 3
            deadline = "Upcoming"

        importance = 4 if any(w in lower for w in ["assignment", "exam", "presentation", "advisor", "project", "study", "report", "prototype"]) else 2
        energy_req = "High" if est_mins >= 60 or "study" in lower or "research" in lower else ("Low" if est_mins <= 30 else "Medium")

        score = urgency * 12 + importance * 10 - (est_mins // 15)
        if score >= 95:
            p_label = "Critical"
        elif score >= 75:
            p_label = "High"
        elif score >= 55:
            p_label = "Medium"
        else:
            p_label = "Low"

        short_title = re.sub(r"\(.*?\)", "", line).strip()
        if len(short_title) > 72:
            short_title = short_title[:69] + "..."

        micro_steps = [
            {"text": f"Open the workspace/materials needed for: {short_title}", "done": False},
            {"text": "Write a 3-bullet outline of what 'good enough' looks like", "done": False},
            {"text": "Complete one 10-minute rough pass without over-editing", "done": False},
            {"text": "Save progress and note your stopping point", "done": False},
        ]

        parsed_tasks.append(
            {
                "id": f"task_{idx}",
                "title": short_title,
                "deadline": deadline,
                "importance": importance,
                "urgency": urgency,
                "estimated_mins": est_mins,
                "remaining_mins": est_mins,
                "energy_required": energy_req,
                "priority_score": score,
                "priority_label": p_label,
                "status": "pending",
                "rationale": f"Deadline: {deadline} • {importance}/5 importance",
                "initiation_prompt": f"You don't need to finish '{short_title}' right now—just open it and spend 2 minutes on Step 1.",
                "micro_steps": micro_steps,
            }
        )

    parsed_tasks.sort(key=lambda t: t["priority_score"], reverse=True)
    return parsed_tasks


def build_schedule_from_tasks(
    tasks: List[Dict[str, Any]],
    start_time_str: str,
    available_hours: float,
    work_interval: int,
    energy_level: str,
) -> Dict[str, Any]:
    cursor = parse_hhmm(start_time_str)
    budget_mins = max(20, int(available_hours * 60))
    used_mins = 0
    schedule: List[Dict[str, Any]] = []
    block_counter = 1

    effective_sprint = min(work_interval, 15) if energy_level == "Low" else work_interval
    break_len = 5 if effective_sprint <= 20 else 10

    active_tasks = [t for t in tasks if t.get("status") != "completed" and t.get("remaining_mins", 0) > 0]
    deferred_titles: List[str] = []

    for task in active_tasks:
        rem = int(task.get("remaining_mins", task.get("estimated_mins", 30)))
        while rem > 0:
            if used_mins + 10 > budget_mins:
                if task["title"] not in deferred_titles:
                    deferred_titles.append(task["title"])
                break
            chunk = min(effective_sprint, rem, budget_mins - used_mins)
            schedule.append(
                {
                    "block_id": f"blk_{block_counter}",
                    "time_range": format_range(cursor, chunk),
                    "type": "focus",
                    "task_id": task["id"],
                    "title": task["title"],
                    "duration_mins": chunk,
                    "goal": task["micro_steps"][0]["text"] if task.get("micro_steps") else "Make steady progress on step 1",
                    "status": "scheduled",
                }
            )
            block_counter += 1
            cursor += timedelta(minutes=chunk)
            used_mins += chunk
            rem -= chunk

            if used_mins + break_len <= budget_mins and (rem > 0 or task != active_tasks[-1]):
                schedule.append(
                    {
                        "block_id": f"blk_{block_counter}",
                        "time_range": format_range(cursor, break_len),
                        "type": "break",
                        "task_id": None,
                        "title": "Recovery Break — hydrate, stretch, rest eyes",
                        "duration_mins": break_len,
                        "goal": "Reset attention before the next block",
                        "status": "scheduled",
                    }
                )
                block_counter += 1
                cursor += timedelta(minutes=break_len)
                used_mins += break_len

    return {
        "schedule": schedule,
        "deferred_titles": deferred_titles,
        "effective_sprint": effective_sprint,
    }


def fallback_plan(
    brain_dump: str,
    energy_level: str,
    available_hours: float,
    start_time_str: str,
    work_interval: int,
) -> Dict[str, Any]:
    tasks = fallback_split_tasks(brain_dump)
    if energy_level == "Low":
        for t in tasks:
            if t["estimated_mins"] <= 25:
                t["priority_score"] += 15
        tasks.sort(key=lambda t: t["priority_score"], reverse=True)

    built = build_schedule_from_tasks(tasks, start_time_str, available_hours, work_interval, energy_level)
    top_task = tasks[0]
    deferred_note = (
        f" Deferred to protect focus: {', '.join(built['deferred_titles'])}."
        if built["deferred_titles"]
        else ""
    )
    return {
        "tasks": tasks,
        "recommended_task_id": top_task["id"],
        "initiation_coach_message": top_task["initiation_prompt"],
        "schedule": built["schedule"],
        "agent_summary": (
            f"Ranked {len(tasks)} tasks for {energy_level} energy using {built['effective_sprint']}-min focus sprints.{deferred_note}"
        ),
    }


def fallback_replan(
    tasks: List[Dict[str, Any]],
    feedback: str,
    energy_level: str,
    remaining_hours: float,
    start_time_str: str,
    work_interval: int,
) -> Dict[str, Any]:
    updated_tasks = json.loads(json.dumps(tasks))
    fb_lower = feedback.lower()
    diffs: List[str] = []

    mins_done_match = re.search(r"(\d+)\s*(?:min|mins|minutes)", fb_lower)
    credited_partial = False
    for t in updated_tasks:
        if t.get("status") == "completed":
            continue
        is_active = t.get("status") == "in_progress" or t["id"] == st.session_state.get("recommended_task_id")
        if "stuck" in fb_lower and t["id"] == st.session_state.get("recommended_task_id"):
            t["micro_steps"].insert(
                0,
                {"text": f"2-min micro-start: open '{t['title']}' and write 1 sentence only", "done": False},
            )
            diffs.append(f"Added a 2-minute entry step to '{t['title']}' to lower starting friction.")
        elif mins_done_match and is_active and not credited_partial:
            done_m = int(mins_done_match.group(1))
            t["remaining_mins"] = max(10, t["remaining_mins"] - done_m)
            t["status"] = "in_progress"
            credited_partial = True
            diffs.append(f"Credited {done_m} minutes on '{t['title']}' ({t['remaining_mins']}m left).")

    for t in updated_tasks:
        if t.get("status") == "completed":
            continue
        base = t.get("urgency", 3) * 12 + t.get("importance", 3) * 10
        if energy_level == "Low" and t.get("remaining_mins", 30) <= 25:
            base += 18
        t["priority_score"] = base

    pending = [t for t in updated_tasks if t.get("status") != "completed"]
    pending.sort(key=lambda t: t["priority_score"], reverse=True)
    completed = [t for t in updated_tasks if t.get("status") == "completed"]
    merged_tasks = pending + completed

    built = build_schedule_from_tasks(pending, start_time_str, remaining_hours, work_interval, energy_level)

    if energy_level == "Low":
        diffs.append(f"Adjusted focus blocks to {built['effective_sprint']} minutes for Low energy.")
    if built["deferred_titles"]:
        diffs.append(f"Deferred lower-priority items to protect top deadlines: {', '.join(built['deferred_titles'])}.")
    if not diffs:
        diffs.append(f"Rebuilt timeline across your remaining {remaining_hours:.1f} hours starting at {start_time_str}.")

    top_task = pending[0] if pending else (merged_tasks[0] if merged_tasks else None)
    return {
        "tasks": merged_tasks,
        "recommended_task_id": top_task["id"] if top_task else None,
        "initiation_coach_message": top_task["initiation_prompt"] if top_task else "Everything is done—take a well-earned break!",
        "schedule": built["schedule"],
        "replan_diff": diffs,
        "encouragement": "Plans flex with real life—you didn't fail the plan, the plan just adapted to you.",
    }


# ---------------------------------------------------------------------------
# Agentic AI Workflows
# ---------------------------------------------------------------------------
PLANNER_SYSTEM_PROMPT = """You are FocusPilot, an Agentic Executive Function Assistant built to help people with ADHD turn overwhelming responsibilities into manageable, realistic action.
Scope rule: You are a productivity and self-management support agent (never diagnose or offer medical treatment).

Given the user's responsibilities, energy level, available hours, start time, and preferred work interval, return ONLY valid JSON:
{
  "tasks": [
    {
      "id": "task_1",
      "title": "string",
      "deadline": "string",
      "importance": 4,
      "urgency": 5,
      "estimated_mins": 60,
      "remaining_mins": 60,
      "energy_required": "Medium",
      "priority_score": 92,
      "priority_label": "Critical",
      "status": "pending",
      "rationale": "concise reason",
      "initiation_prompt": "warm 1-2 sentence micro-start under 2 minutes",
      "micro_steps": [{"text": "tiny concrete step", "done": false}]
    }
  ],
  "recommended_task_id": "task_1",
  "initiation_coach_message": "Encouraging smallest-first-step prompt for the recommended task",
  "schedule": [
    {
      "block_id": "blk_1",
      "time_range": "2:00 PM – 2:25 PM",
      "type": "focus",
      "task_id": "task_1",
      "title": "Task title",
      "duration_mins": 25,
      "goal": "Exact micro-step for this block",
      "status": "scheduled"
    }
  ],
  "agent_summary": "1-2 concise sentences summarizing strategy & deferred items if any"
}"""


REPLANNER_SYSTEM_PROMPT = """You are FocusPilot's Adaptive Replanning Agent for ADHD executive function support.
The user fell behind, updated progress, or shifted energy. Never shame them—recalculate priorities and rebuild a realistic schedule.

Rules:
- Keep completed tasks marked "completed" and preserve checked micro_steps ("done": true).
- Update remaining_mins realistically based on user feedback.
- If stuck or struggling to focus, shorten focus blocks to 10-15 minutes and prepend a 2-minute entry step.
- Fit the revised schedule strictly inside remaining_hours starting at new_start_time.
- Return ONLY valid JSON with: tasks, recommended_task_id, initiation_coach_message, schedule, replan_diff (list of short change bullets), encouragement (1 warm sentence)."""


def _normalize_tasks(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    for i, t in enumerate(tasks, start=1):
        t.setdefault("id", f"task_{i}")
        t.setdefault("title", f"Task {i}")
        t.setdefault("status", "pending")
        t.setdefault("estimated_mins", 30)
        t.setdefault("remaining_mins", t["estimated_mins"])
        t.setdefault("priority_label", "Medium")
        t.setdefault("priority_score", 60)
        t.setdefault("micro_steps", [{"text": "Open task materials and outline step 1", "done": False}])
        t.setdefault("initiation_prompt", "Start with just 2 minutes on the very first step.")
    return tasks


def _normalize_schedule(
    schedule: List[Dict[str, Any]],
    tasks: List[Dict[str, Any]],
    start_time_str: str,
    hours: float,
    work_interval: int,
    energy_level: str,
) -> List[Dict[str, Any]]:
    if not schedule and any(t.get("status") != "completed" for t in tasks):
        return build_schedule_from_tasks(tasks, start_time_str, hours, work_interval, energy_level)["schedule"]
    for b_idx, blk in enumerate(schedule, start=1):
        blk.setdefault("block_id", f"blk_{b_idx}")
        blk.setdefault("type", "focus")
        blk.setdefault("time_range", f"Block {b_idx}")
        blk.setdefault("title", "Focus Block")
        blk.setdefault("duration_mins", work_interval)
        blk.setdefault("goal", "")
        blk.setdefault("status", "scheduled")
    return schedule


def run_planning_agent(
    brain_dump: str,
    energy_level: str,
    available_hours: float,
    start_time_str: str,
    work_interval: int,
) -> None:
    api_key = get_api_key()
    model = fetch_available_chat_models(api_key)[0] if api_key else st.session_state["selected_model"]
    if st.session_state["selected_model"] in fetch_available_chat_models(api_key):
        model = st.session_state["selected_model"]

    used_fallback = False
    if api_key and Groq is not None:
        user_prompt = (
            f"User Responsibilities:\n{brain_dump}\n\n"
            f"Context:\n"
            f"- Energy & concentration: {energy_level}\n"
            f"- Available hours today: {available_hours}\n"
            f"- Start time (24h HH:MM): {start_time_str}\n"
            f"- Preferred focus interval: {work_interval} minutes\n"
        )
        try:
            result = call_groq_json(PLANNER_SYSTEM_PROMPT, user_prompt, api_key, model)
            log_agent_event(
                "Planner Agent",
                f"Groq ({model})",
                f"Structured {len(result.get('tasks', []))} tasks and planned schedule.",
            )
        except Exception as exc:
            st.warning(f"Groq API unavailable ({exc}). Using Demo Engine.")
            result = fallback_plan(brain_dump, energy_level, available_hours, start_time_str, work_interval)
            used_fallback = True
            log_agent_event("Planner Agent", "Demo Engine", "Switched to deterministic planner.")
    else:
        result = fallback_plan(brain_dump, energy_level, available_hours, start_time_str, work_interval)
        used_fallback = True
        log_agent_event("Planner Agent", "Demo Engine", "Generated structured breakdown & schedule.")

    tasks = _normalize_tasks(result.get("tasks", []))
    schedule = _normalize_schedule(
        result.get("schedule", []), tasks, start_time_str, available_hours, work_interval, energy_level
    )

    st.session_state["tasks"] = tasks
    st.session_state["schedule"] = schedule
    st.session_state["recommended_task_id"] = result.get("recommended_task_id") or (tasks[0]["id"] if tasks else None)
    st.session_state["initiation_coach_message"] = result.get("initiation_coach_message", "")
    st.session_state["agent_summary"] = result.get("agent_summary", "")
    st.session_state["replan_diff"] = []
    st.session_state["encouragement"] = ""
    st.session_state["micro_nudge"] = ""
    st.session_state["using_demo_fallback"] = used_fallback

    top_title = next((t["title"] for t in tasks if t["id"] == st.session_state["recommended_task_id"]), "Top task")
    log_agent_event("Prioritizer & Action Agent", "Selected #1 Action", f"Chosen '{top_title}' for {energy_level} energy.")
    record_insight_event("plan_created", f"{len(tasks)} tasks planned", energy_level, f"{available_hours}h window")


def run_replanning_agent(
    feedback: str,
    new_energy: str,
    remaining_hours: float,
    new_start_time: str,
    work_interval: int,
) -> None:
    api_key = get_api_key()
    model = st.session_state["selected_model"]
    current_tasks = st.session_state.get("tasks", [])
    used_fallback = False

    if api_key and Groq is not None:
        user_prompt = (
            f"Current Tasks JSON:\n{json.dumps(current_tasks, indent=2)}\n\n"
            f"User Check-In:\n{feedback}\n\n"
            f"Updated Context:\n"
            f"- Energy level: {new_energy}\n"
            f"- Remaining hours: {remaining_hours}\n"
            f"- Resume at (24h HH:MM): {new_start_time}\n"
            f"- Interval: {work_interval} minutes\n"
        )
        try:
            result = call_groq_json(REPLANNER_SYSTEM_PROMPT, user_prompt, api_key, model)
            log_agent_event("Adaptive Replanner", f"Groq ({model})", f"Adapted remaining {remaining_hours:.1f}h.")
        except Exception as exc:
            st.warning(f"Groq API unavailable ({exc}). Using deterministic replanner.")
            result = fallback_replan(current_tasks, feedback, new_energy, remaining_hours, new_start_time, work_interval)
            used_fallback = True
            log_agent_event("Adaptive Replanner", "Demo Engine", "Rebuilt schedule deterministically.")
    else:
        result = fallback_replan(current_tasks, feedback, new_energy, remaining_hours, new_start_time, work_interval)
        used_fallback = True
        log_agent_event("Adaptive Replanner", "Demo Engine", f"Adapted remaining {remaining_hours:.1f}h.")

    tasks = _normalize_tasks(result.get("tasks", current_tasks))
    schedule = _normalize_schedule(
        result.get("schedule", []), tasks, new_start_time, remaining_hours, work_interval, new_energy
    )
    replan_diff = result.get("replan_diff", []) or [
        f"Recalculated remaining tasks across {remaining_hours:.1f}h starting at {new_start_time} for {new_energy} energy."
    ]

    st.session_state["tasks"] = tasks
    st.session_state["schedule"] = schedule
    st.session_state["recommended_task_id"] = result.get("recommended_task_id")
    st.session_state["initiation_coach_message"] = result.get("initiation_coach_message", "")
    st.session_state["replan_diff"] = replan_diff
    st.session_state["encouragement"] = result.get("encouragement", "")
    st.session_state["energy_level"] = new_energy
    st.session_state["replans_count"] += 1
    st.session_state["using_demo_fallback"] = used_fallback

    record_insight_event("replan", "Schedule adapted", new_energy, feedback[:80])


def generate_micro_nudge(task: Dict[str, Any]) -> str:
    api_key = get_api_key()
    model = st.session_state["selected_model"]
    if api_key and Groq is not None:
        try:
            data = call_groq_json(
                "Return JSON {\"nudge\": \"...\"} with one warm, hyper-specific 90-second micro-action to help someone with ADHD start this task right now.",
                f"Task: {task['title']}\nSteps: {json.dumps(task.get('micro_steps', []))}\nEnergy: {st.session_state['energy_level']}",
                api_key,
                model,
            )
            return data.get("nudge", task.get("initiation_prompt", ""))
        except Exception:
            pass
    first_open = next((s["text"] for s in task.get("micro_steps", []) if not s.get("done")), "open the file and write one line")
    return f"90-second micro-start: Ignore the rest of '{task['title']}' for now—only do this: {first_open}."


def render_focus_timer_widget(minutes: int, task_title: str, tiny_step: str) -> None:
    safe_title = json.dumps(task_title)
    safe_step = json.dumps(tiny_step)
    html_code = f"""
    <div style="font-family: 'Plus Jakarta Sans', Inter, system-ui, sans-serif;
                background: linear-gradient(145deg, #ffffff 0%, #f8faff 100%);
                border: 1px solid #e2e8f0; border-radius: 18px; padding: 30px 24px;
                color: #0f172a; text-align: center;
                box-shadow: 0 14px 30px -12px rgba(30, 27, 75, 0.14);">
        <div style="display:inline-block; font-size: 0.72rem; color: #4338ca; background:#e0e7ff;
                    padding: 4px 12px; border-radius: 999px; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase;">
            Active Focus Sprint
        </div>
        <div id="taskTitle" style="font-size: 1.22rem; font-weight: 800; margin-top: 12px; color:#1e1b4b;"></div>
        <div id="tinyStep" style="font-size: 0.92rem; color: #475569; margin-top: 5px; margin-bottom: 18px;"></div>
        <div id="clock" style="font-size: 4.2rem; font-weight: 800; font-variant-numeric: tabular-nums;
                               letter-spacing: 0.03em; background: linear-gradient(135deg, #4f46e5, #0d9488);
                               -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            {minutes:02d}:00
        </div>
        <div id="statusMsg" style="font-size: 0.88rem; color: #64748b; margin-top: 8px; margin-bottom: 22px;">
            Ready when you are — commit to just the first 2 minutes.
        </div>
        <div style="display: flex; gap: 10px; justify-content: center;">
            <button onclick="startTimer()" style="background: linear-gradient(135deg, #4f46e5, #0d9488); color: white; border: none; padding: 11px 24px; border-radius: 10px; font-weight: 700; cursor: pointer; box-shadow: 0 4px 12px rgba(79,70,229,0.3);">
                ▶ Start Sprint
            </button>
            <button onclick="pauseTimer()" style="background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; padding: 11px 20px; border-radius: 10px; font-weight: 600; cursor: pointer;">
                ⏸ Pause
            </button>
            <button onclick="resetTimer()" style="background: #ffffff; color: #475569; border: 1px solid #cbd5e1; padding: 11px 20px; border-radius: 10px; font-weight: 600; cursor: pointer;">
                ↺ Reset
            </button>
        </div>
    </div>
    <script>
        document.getElementById("taskTitle").textContent = {safe_title};
        document.getElementById("tinyStep").textContent = "Next tiny step: " + {safe_step};
        let totalSeconds = {int(minutes)} * 60;
        let remaining = totalSeconds;
        let interval = null;

        function render() {{
            const mins = Math.floor(remaining / 60);
            const secs = remaining % 60;
            document.getElementById("clock").textContent =
                String(mins).padStart(2, '0') + ":" + String(secs).padStart(2, '0');
        }}
        function startTimer() {{
            if (interval) return;
            document.getElementById("statusMsg").textContent = "Focusing... stay with just this one step.";
            interval = setInterval(() => {{
                if (remaining > 0) {{
                    remaining -= 1;
                    render();
                }} else {{
                    clearInterval(interval);
                    interval = null;
                    document.getElementById("statusMsg").textContent = "Sprint complete! Take a short stretch break.";
                }}
            }}, 1000);
        }}
        function pauseTimer() {{
            if (interval) {{
                clearInterval(interval);
                interval = null;
                document.getElementById("statusMsg").textContent = "Paused. Zero guilt—resume whenever ready.";
            }}
        }}
        function resetTimer() {{
            pauseTimer();
            remaining = totalSeconds;
            document.getElementById("statusMsg").textContent = "Timer reset.";
            render();
        }}
    </script>
    """
    components.html(html_code, height=320)


def build_markdown_export() -> str:
    lines = [
        "# FocusPilot Daily Plan",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Energy Level: {st.session_state['energy_level']} | Available Hours: {st.session_state['available_hours']}h",
        "",
        "## Adaptive Schedule",
    ]
    for blk in st.session_state.get("schedule", []):
        lines.append(f"- **{blk['time_range']}** [{blk['type'].upper()}] — {blk['title']} ({blk['duration_mins']}m)")
    lines.append("")
    lines.append("## Prioritized Tasks & Micro-Steps")
    for t in st.session_state.get("tasks", []):
        lines.append(f"### {t['title']} ({t['priority_label']} | {t['remaining_mins']}m left)")
        for step in t.get("micro_steps", []):
            mark = "x" if step.get("done") else " "
            lines.append(f"- [{mark}] {step['text']}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Initialize & Streamlined Automatic Sidebar
# ---------------------------------------------------------------------------
init_session_state()

with st.sidebar:
    st.markdown(
        """
        <div class="fp-side-brand">
            <div class="fp-side-brand-title">🧭 FocusPilot</div>
            <div class="fp-side-brand-sub">Executive Function Autopilot</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("✨ Try Student Demo Day", use_container_width=True, type="primary"):
        st.session_state["brain_dump"] = DEMO_BRAIN_DUMP
        st.session_state["energy_level"] = "Medium"
        st.session_state["available_hours"] = 3.5
        st.session_state["start_time_str"] = default_start_time_str()
        st.session_state["work_interval"] = ENERGY_TO_SPRINT["Medium"]
        with st.spinner("Building your adaptive plan..."):
            run_planning_agent(
                DEMO_BRAIN_DUMP,
                "Medium",
                3.5,
                st.session_state["start_time_str"],
                ENERGY_TO_SPRINT["Medium"],
            )
        st.rerun()

    all_tasks = st.session_state["tasks"]
    if all_tasks:
        st.divider()
        done_tasks = sum(1 for t in all_tasks if t.get("status") == "completed")
        total_steps = sum(len(t.get("micro_steps", [])) for t in all_tasks)
        done_steps = sum(
            sum(1 for s in t.get("micro_steps", []) if s.get("done"))
            for t in all_tasks
        )
        pct = (done_steps / total_steps) if total_steps else 0.0
        st.markdown("**Today's Progress**")
        st.progress(pct)
        st.caption(f"{done_tasks}/{len(all_tasks)} tasks • {done_steps}/{total_steps} micro-steps")

        if st.session_state["schedule"]:
            st.download_button(
                "⬇️ Export Plan (.md)",
                data=build_markdown_export(),
                file_name="focuspilot_plan.md",
                mime="text/markdown",
                use_container_width=True,
            )

        if st.button("↺ Clear Plan", use_container_width=True):
            for k in [
                "tasks", "schedule", "recommended_task_id", "initiation_coach_message",
                "agent_summary", "replan_diff", "encouragement", "agent_logs",
                "insights_history", "micro_nudge", "preset_checkin",
            ]:
                st.session_state[k] = [] if isinstance(st.session_state[k], list) else ""
            st.session_state["recommended_task_id"] = None
            st.session_state["replans_count"] = 0
            st.session_state["sprints_completed"] = 0
            st.rerun()

    st.divider()
    with st.expander("⚙️ AI Settings (Auto)", expanded=False):
        key_input = st.text_input(
            "Custom Groq API Key",
            value=st.session_state["user_api_key"],
            type="password",
            placeholder="Optional override",
        )
        st.session_state["user_api_key"] = key_input

        active_key = get_api_key()
        model_options = fetch_available_chat_models(active_key)
        if st.session_state["selected_model"] not in model_options:
            st.session_state["selected_model"] = model_options[0]

        st.session_state["selected_model"] = st.selectbox(
            "Model",
            options=model_options,
            index=model_options.index(st.session_state["selected_model"]),
        )
        if active_key:
            st.caption("● Groq API ready (via secrets)")
        else:
            st.caption("○ Demo engine active (no key)")


# ---------------------------------------------------------------------------
# Rich Atmospheric Hero Header
# ---------------------------------------------------------------------------
active_key = get_api_key()
is_ai = bool(active_key) and not st.session_state["using_demo_fallback"]
pill_cls = "fp-pill-ai" if is_ai else "fp-pill-demo"
pill_txt = "● AI Autopilot Active" if is_ai else "● Demo Mode Active"

st.markdown(
    f"""
    <div class="fp-hero">
        <div class="fp-hero-top">
            <div>
                <h1 class="fp-hero-title">🧭 FocusPilot</h1>
                <p class="fp-hero-sub">Turn overwhelm into one clear next step — and adapt your schedule automatically when your day shifts.</p>
            </div>
            <div class="fp-status-pill {pill_cls}">{pill_txt}</div>
        </div>
        <div class="fp-pipeline-strip">
            <span class="fp-step-chip">1. Break Down Tasks</span>
            <span class="fp-step-chip">2. Pick #1 Micro-Start</span>
            <span class="fp-step-chip">3. Time-Block + Breaks</span>
            <span class="fp-step-chip">4. Auto-Replan Anytime</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Segmented Navigation Tabs
# ---------------------------------------------------------------------------
tab_plan, tab_schedule, tab_timer, tab_insights = st.tabs(
    [
        "✨ Plan",
        "📅 Schedule & Replan",
        "⏱️ Focus Timer",
        "📊 Insights",
    ]
)

# ---------------------------------------------------------------------------
# TAB 1: Plan & Launch
# ---------------------------------------------------------------------------
with tab_plan:
    col_in, col_ctx = st.columns([1.45, 1.0], gap="large")

    with col_in:
        with st.container(border=True):
            st.markdown('<div class="fp-card-title">What\'s on your plate?</div>', unsafe_allow_html=True)
            st.markdown('<div class="fp-card-sub">Dump tasks in plain language, or fill a quick preset below.</div>', unsafe_allow_html=True)

            p1, p2, p3 = st.columns(3)
            if p1.button("🎓 Student Week", use_container_width=True):
                st.session_state["brain_dump"] = PRESET_SCENARIOS["student"]
                st.rerun()
            if p2.button("💻 Deep Work", use_container_width=True):
                st.session_state["brain_dump"] = PRESET_SCENARIOS["deep_work"]
                st.rerun()
            if p3.button("🌊 Overwhelmed", use_container_width=True):
                st.session_state["brain_dump"] = PRESET_SCENARIOS["overwhelmed"]
                st.rerun()

            brain_dump = st.text_area(
                "Responsibilities",
                value=st.session_state["brain_dump"],
                height=195,
                label_visibility="collapsed",
                placeholder=(
                    "Write anything freely — e.g.\n"
                    "• Lab report due tomorrow (~60 mins)\n"
                    "• Study chapters 4–5 for next week's exam\n"
                    "• Reply to advisor emails (~15 mins)"
                ),
            )
            st.session_state["brain_dump"] = brain_dump

    with col_ctx:
        with st.container(border=True):
            st.markdown('<div class="fp-card-title">Your Capacity Right Now</div>', unsafe_allow_html=True)
            st.markdown('<div class="fp-card-sub">FocusPilot matches sprint sizes and breaks to your energy.</div>', unsafe_allow_html=True)

            energy_map = {"Low": "🪫 Low", "Medium": "⚡ Medium", "High": "🔥 High"}
            inv_energy_map = {v: k for k, v in energy_map.items()}
            selected_energy_label = st.radio(
                "Energy & Focus",
                options=list(energy_map.values()),
                index=["Low", "Medium", "High"].index(st.session_state["energy_level"]),
                horizontal=True,
            )
            energy = inv_energy_map[selected_energy_label]
            st.session_state["energy_level"] = energy

            avail_hrs = st.slider(
                "Hours Available Today",
                min_value=0.5,
                max_value=8.0,
                value=min(8.0, float(st.session_state["available_hours"])),
                step=0.5,
            )
            st.session_state["available_hours"] = avail_hrs

            if st.session_state["auto_timing"]:
                st.session_state["work_interval"] = ENERGY_TO_SPRINT[energy]
                st.caption(
                    f"Auto-timing: starts **{st.session_state['start_time_str']}** • **{st.session_state['work_interval']}-min** sprints for {energy} energy"
                )

            with st.expander("Customize start time or sprint length", expanded=False):
                c_t1, c_t2 = st.columns(2)
                with c_t1:
                    custom_start = st.text_input("Start (HH:MM)", value=st.session_state["start_time_str"])
                    st.session_state["start_time_str"] = custom_start
                with c_t2:
                    opts = [10, 15, 25, 40]
                    cur_int = st.session_state["work_interval"]
                    custom_int = st.selectbox(
                        "Sprint (min)",
                        options=opts,
                        index=opts.index(cur_int) if cur_int in opts else 2,
                    )
                    if custom_int != ENERGY_TO_SPRINT[energy]:
                        st.session_state["auto_timing"] = False
                    st.session_state["work_interval"] = custom_int

            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            launch_clicked = st.button("✨ Build My Adaptive Plan", type="primary", use_container_width=True)

    if launch_clicked:
        if not st.session_state["brain_dump"].strip():
            st.warning("Pick a quick preset above or type at least one task first.")
        else:
            with st.spinner("Breaking down tasks, prioritizing, and scheduling breaks..."):
                run_planning_agent(
                    st.session_state["brain_dump"],
                    st.session_state["energy_level"],
                    st.session_state["available_hours"],
                    st.session_state["start_time_str"],
                    st.session_state["work_interval"],
                )
            st.rerun()

    # Initiation Spotlight Card
    if st.session_state["tasks"]:
        rec_id = st.session_state.get("recommended_task_id")
        rec_task = next((t for t in st.session_state["tasks"] if t["id"] == rec_id), st.session_state["tasks"][0])
        first_step = next((s["text"] for s in rec_task.get("micro_steps", []) if not s.get("done")), "Open your workspace")
        st.markdown(
            f"""
            <div class="fp-start-card">
                <div class="fp-start-eyebrow">🚀 Start Here — Next Tiny Action</div>
                <div class="fp-start-title">{html.escape(rec_task['title'])}</div>
                <div class="fp-start-coach">{html.escape(st.session_state.get('initiation_coach_message') or rec_task.get('initiation_prompt', ''))}</div>
                <div class="fp-start-step">
                    <strong>First 2-minute step:</strong> {html.escape(first_step)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_s1, col_s2 = st.columns([1.6, 1.0])
        with col_s1:
            if st.session_state.get("agent_summary"):
                st.caption(f"Strategy: {st.session_state['agent_summary']}")
        with col_s2:
            if st.button("🪄 Still stuck? Make step smaller", use_container_width=True):
                with st.spinner("Creating 90-second micro-start..."):
                    st.session_state["micro_nudge"] = generate_micro_nudge(rec_task)

        if st.session_state.get("micro_nudge"):
            st.info(st.session_state["micro_nudge"])


# ---------------------------------------------------------------------------
# TAB 2: Schedule & Replan
# ---------------------------------------------------------------------------
with tab_schedule:
    if not st.session_state["tasks"]:
        with st.container(border=True):
            st.info("No active plan yet. Choose a preset in **✨ Plan** or click **✨ Try Student Demo Day** in the sidebar.")
    else:
        col_sched, col_monitor = st.columns([1.15, 1.0], gap="large")

        with col_sched:
            st.markdown("#### Today's Adaptive Timeline")
            for blk in st.session_state.get("schedule", []):
                is_break = blk.get("type") == "break"
                linked_task = next((t for t in st.session_state["tasks"] if t["id"] == blk.get("task_id")), None)
                is_done = blk.get("status") == "completed" or (linked_task is not None and linked_task.get("status") == "completed")

                card_cls = "fp-blk-done" if is_done else ("fp-blk-break" if is_break else "fp-blk-focus")
                chip_cls = "fp-time-chip fp-time-chip-break" if is_break else "fp-time-chip"
                icon = "✅" if is_done else ("🌿" if is_break else "🎯")
                st.markdown(
                    f"""
                    <div class="fp-blk {card_cls}">
                        <div class="{chip_cls}">{icon} {html.escape(blk['time_range'])} · {blk['duration_mins']}m</div>
                        <div style="font-size:0.98rem; font-weight:700; color:#0f172a;">{html.escape(blk['title'])}</div>
                        <div style="font-size:0.84rem; color:#64748b; margin-top:2px;">{html.escape(blk.get('goal', ''))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with col_monitor:
            if st.session_state.get("replan_diff"):
                diff_html = "".join(f"<li>{html.escape(str(item))}</li>" for item in st.session_state["replan_diff"])
                st.markdown(
                    f"""
                    <div class="fp-replan-card">
                        <div style="font-weight:800; font-size:0.95rem; margin-bottom:6px;">
                            🧠 What FocusPilot Adapted
                        </div>
                        <ul style="margin:0 0 8px 18px; padding:0; font-size:0.88rem;">{diff_html}</ul>
                        <div style="font-size:0.85rem; color:#1d4ed8;">{html.escape(st.session_state.get('encouragement', ''))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with st.container(border=True):
                st.markdown('<div class="fp-card-title">Check-In & Auto-Replan</div>', unsafe_allow_html=True)
                st.markdown('<div class="fp-card-sub">Fell behind or lost focus? FocusPilot reorganizes the rest of your day.</div>', unsafe_allow_html=True)

                q1, q2 = st.columns(2)
                if q1.button("🐢 Fell behind (lost 1h)", use_container_width=True):
                    st.session_state["preset_checkin"] = (
                        "I completed only part of the first task and fell behind by about 1 hour. Please reorganize my remaining schedule."
                    )
                if q2.button("😵‍💫 Stuck & low focus", use_container_width=True):
                    st.session_state["preset_checkin"] = (
                        "I am struggling to concentrate and got stuck starting. Shorten my blocks and give me a tiny entry step."
                    )

                checkin_text = st.text_area(
                    "Check-in note",
                    value=st.session_state.get("preset_checkin", ""),
                    placeholder="e.g. Finished advisor emails, did 25m on the assignment, feeling tired now.",
                    height=85,
                    label_visibility="collapsed",
                )
                st.session_state["preset_checkin"] = checkin_text

                rc1, rc2 = st.columns(2)
                with rc1:
                    new_energy = st.selectbox(
                        "Current Energy",
                        ["Low", "Medium", "High"],
                        index=["Low", "Medium", "High"].index(st.session_state["energy_level"]),
                    )
                with rc2:
                    rem_hrs = st.number_input(
                        "Hours Left",
                        min_value=0.5,
                        max_value=8.0,
                        value=max(0.5, round(st.session_state["available_hours"] - 1.0, 1)),
                        step=0.5,
                    )

                if st.button("🔁 Adapt Remaining Schedule", type="primary", use_container_width=True):
                    fb = checkin_text.strip() or "I fell behind on my plan and need an updated realistic schedule."
                    resume_time = default_start_time_str()
                    with st.spinner("Recalculating priorities and rebuilding timeline..."):
                        run_replanning_agent(
                            fb,
                            new_energy,
                            float(rem_hrs),
                            resume_time,
                            ENERGY_TO_SPRINT[new_energy] if st.session_state["auto_timing"] else st.session_state["work_interval"],
                        )
                    st.session_state["preset_checkin"] = ""
                    st.rerun()

        st.markdown("#### Tasks & Micro-Steps")
        for task in st.session_state["tasks"]:
            is_done = task.get("status") == "completed"
            steps = task.get("micro_steps", [])
            done_cnt = sum(1 for s in steps if s.get("done"))
            status_tag = "Done" if is_done else f"{done_cnt}/{len(steps)} steps • {task.get('remaining_mins', task.get('estimated_mins', 30))}m left"

            with st.expander(
                f"{'✅ ' if is_done else ''}{task['title']}  —  {status_tag}",
                expanded=(task["id"] == st.session_state.get("recommended_task_id") and not is_done),
            ):
                st.markdown(
                    f"{priority_badge_html(task.get('priority_label', 'Medium'))} "
                    f"&nbsp; **Deadline:** {html.escape(str(task.get('deadline', 'Flexible')))} &nbsp;•&nbsp; "
                    f"{html.escape(str(task.get('rationale', '')))}",
                    unsafe_allow_html=True,
                )

                for s_idx, step in enumerate(steps):
                    checked = st.checkbox(
                        step["text"],
                        value=bool(step.get("done", False)),
                        key=f"chk_{task['id']}_{s_idx}",
                    )
                    if checked != bool(step.get("done", False)):
                        step["done"] = checked
                        if checked:
                            record_insight_event("step_done", task["title"], st.session_state["energy_level"], step["text"][:60])
                        if all(ms.get("done") for ms in steps):
                            task["status"] = "completed"
                            task["remaining_mins"] = 0
                            log_agent_event("Progress Monitor", "Task Completed", f"All steps checked for '{task['title']}'.")
                        st.rerun()

                b1, b2, b3 = st.columns(3)
                if not is_done:
                    if b1.button("✅ Mark Done", key=f"done_{task['id']}", use_container_width=True):
                        task["status"] = "completed"
                        task["remaining_mins"] = 0
                        for ms in steps:
                            ms["done"] = True
                        log_agent_event("Progress Monitor", "Task Completed", f"Completed '{task['title']}'.")
                        record_insight_event("task_completed", task["title"], st.session_state["energy_level"], "Completed")
                        st.rerun()
                    if b2.button("⏱️ Focus on This", key=f"focus_{task['id']}", use_container_width=True):
                        st.session_state["recommended_task_id"] = task["id"]
                        st.toast(f"Loaded '{task['title']}' in Focus Timer!")
                    if b3.button("🆘 Smaller Step", key=f"stuck_{task['id']}", use_container_width=True):
                        nudge = generate_micro_nudge(task)
                        steps.insert(0, {"text": nudge, "done": False})
                        log_agent_event("Initiation Agent", "Micro-Step Added", f"Added 90s entry step for '{task['title']}'.")
                        record_insight_event("friction_reported", task["title"], st.session_state["energy_level"], "Needed smaller step")
                        st.rerun()
                else:
                    if b1.button("↩️ Reopen", key=f"reopen_{task['id']}"):
                        task["status"] = "pending"
                        task["remaining_mins"] = max(15, task.get("estimated_mins", 30) // 2)
                        st.rerun()


# ---------------------------------------------------------------------------
# TAB 3: Focus Timer
# ---------------------------------------------------------------------------
with tab_timer:
    col_ctrl, col_widget = st.columns([0.9, 1.35], gap="large")
    tasks = st.session_state.get("tasks", [])
    pending_tasks = [t for t in tasks if t.get("status") != "completed"]

    with col_ctrl:
        with st.container(border=True):
            st.markdown('<div class="fp-card-title">Sprint Setup</div>', unsafe_allow_html=True)
            st.markdown('<div class="fp-card-sub">Short sprints build momentum without burnout.</div>', unsafe_allow_html=True)
            if pending_tasks:
                task_titles = [t["title"] for t in pending_tasks]
                rec_id = st.session_state.get("recommended_task_id")
                default_idx = next((i for i, t in enumerate(pending_tasks) if t["id"] == rec_id), 0)
                chosen_title = st.selectbox("Active Task", options=task_titles, index=default_idx)
                chosen_task = next(t for t in pending_tasks if t["title"] == chosen_title)
                tiny_step = next(
                    (s["text"] for s in chosen_task.get("micro_steps", []) if not s.get("done")),
                    chosen_task.get("initiation_prompt", "Start step 1"),
                )
            else:
                chosen_title = "Open Focus Session"
                tiny_step = "Pick one small 10-minute action to begin."

            sprint_opts = [10, 15, 25, 45]
            default_sprint = st.session_state["work_interval"]
            sprint_idx = 3 if default_sprint == 40 else (sprint_opts.index(default_sprint) if default_sprint in sprint_opts else 2)
            sprint_mins = st.radio(
                "Interval",
                options=sprint_opts,
                index=sprint_idx,
                horizontal=True,
                format_func=lambda m: f"{m}m",
            )
            st.session_state["active_timer_mins"] = sprint_mins

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            if st.button("✅ Log Completed Sprint", type="primary", use_container_width=True):
                st.session_state["sprints_completed"] += 1
                if pending_tasks:
                    chosen_task["remaining_mins"] = max(0, chosen_task.get("remaining_mins", 30) - sprint_mins)
                    chosen_task["status"] = "in_progress" if chosen_task["remaining_mins"] > 0 else "completed"
                log_agent_event("Focus Agent", "Sprint Logged", f"Completed {sprint_mins}m sprint on '{chosen_title}'.")
                record_insight_event("sprint_done", chosen_title, st.session_state["energy_level"], f"{sprint_mins}m sprint")
                st.success(f"Logged {sprint_mins}-minute sprint!")

    with col_widget:
        render_focus_timer_widget(st.session_state["active_timer_mins"], chosen_title, tiny_step)


# ---------------------------------------------------------------------------
# TAB 4: Insights & Agent Trace
# ---------------------------------------------------------------------------
with tab_insights:
    all_t = st.session_state.get("tasks", [])
    done_t = sum(1 for t in all_t if t.get("status") == "completed")
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            f'<div class="fp-kpi"><div class="fp-kpi-label">Tasks Completed</div><div class="fp-kpi-val">{done_t} / {len(all_t)}</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="fp-kpi fp-kpi-teal"><div class="fp-kpi-label">Focus Sprints</div><div class="fp-kpi-val">{st.session_state["sprints_completed"]}</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="fp-kpi fp-kpi-amber"><div class="fp-kpi-label">Schedule Adaptations</div><div class="fp-kpi-val">{st.session_state["replans_count"]}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="fp-card-title">Session Momentum & Patterns</div>', unsafe_allow_html=True)
        history = st.session_state.get("insights_history", [])
        if not history:
            st.info("Complete micro-steps, finish sprints, or adapt your schedule to see productivity insights here.")
        else:
            completed_cnt = sum(1 for h in history if h["event"] in ("task_completed", "step_done", "sprint_done"))
            friction_cnt = sum(1 for h in history if h["event"] in ("friction_reported", "replan"))
            if friction_cnt > completed_cnt:
                st.warning("Insight: Starting friction is elevated right now. Shorten your Focus Timer to **10m** and knock out one Low-energy quick win first.")
            else:
                st.success("Insight: Breaking work into concrete micro-steps is keeping steady momentum today.")

            for item in reversed(history[-8:]):
                st.markdown(f"- `{item['time']}` **{item['event']}** ({item['energy']} energy): {item['task']} — *{item['note']}*")

    with st.expander("🤖 Agent Decision Trace (Technical Log)", expanded=False):
        logs = st.session_state.get("agent_logs", [])
        if not logs:
            st.caption("No agent runs yet.")
        else:
            for entry in logs[:15]:
                st.markdown(f"**`{entry['time']}` [{entry['agent']}]** — *{entry['action']}*: {entry['detail']}")

st.markdown(
    '<div class="fp-footer">FocusPilot • AI productivity & executive-function support tool (non-medical).</div>',
    unsafe_allow_html=True,
)
