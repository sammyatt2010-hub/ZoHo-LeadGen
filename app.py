import base64
import hashlib
import hmac
import html as html_lib
import io
import json
import os
import zipfile
import re
import time
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, time as dt_time
from zoneinfo import ZoneInfo
from email.message import EmailMessage
from email.utils import formatdate
from urllib.parse import parse_qs, quote, quote_plus, unquote, urlencode, urljoin, urlparse

from bs4 import BeautifulSoup
from fpdf import FPDF
import pandas as pd
from pydantic import BaseModel, Field
import requests
import streamlit as st
import streamlit.components.v1 as components

# ==========================================
# DESIGN SYSTEM (theme, CSS & HTML components)
# ==========================================

APP_NAME = "Lead Revival"
APP_TAGLINE = "Zoho CRM lead enrichment"

APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #0A0E1A;
  --surface: #111827;
  --surface-2: #161F33;
  --surface-3: #1C2740;
  --border: rgba(148, 163, 184, 0.14);
  --border-strong: rgba(148, 163, 184, 0.26);
  --text: #E7EAF3;
  --muted: #8C98B0;
  --faint: #5E6A82;
  --accent: #7C83FF;
  --accent-2: #38D6F5;
  --accent-soft: rgba(124, 131, 255, 0.14);
  --good: #34D399;
  --warn: #FBBF24;
  --risk: #FB923C;
  --bad: #F87171;
  --radius: 14px;
  --grad: linear-gradient(135deg, #7C83FF 0%, #38D6F5 100%);
}

html, body, [class*="css"], .stApp, button, input, textarea, select {
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif !important;
}
.stApp {
  background:
    radial-gradient(1200px 500px at 85% -10%, rgba(56, 214, 245, 0.07), transparent 60%),
    radial-gradient(900px 500px at 10% -20%, rgba(124, 131, 255, 0.10), transparent 60%),
    var(--bg);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"] { display: none; }
footer { visibility: hidden; }
.block-container { padding-top: 1.6rem !important; padding-bottom: 3rem !important; max-width: 1500px; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0D1322 0%, #0A0E1A 100%);
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .block-container, [data-testid="stSidebarContent"] { padding-top: 0.6rem; }
[data-testid="stSidebarUserContent"] { padding-top: 1rem; }

/* ---------- Typography ---------- */
h1, h2, h3, h4 { color: var(--text); letter-spacing: -0.02em; }
p, li, label, .stMarkdown { color: var(--text); }
[data-testid="stCaptionContainer"], .stCaption { color: var(--muted) !important; }
[data-testid="stWidgetLabel"] p {
  font-size: 0.76rem !important; font-weight: 600 !important; color: var(--muted) !important;
  text-transform: uppercase; letter-spacing: 0.06em;
}

/* ---------- Cards (bordered containers) ---------- */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]),
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius: var(--radius) !important;
}
.st-key-card-queue { margin-top: 18px; }
.st-key-card-left, .st-key-card-select, .st-key-card-right, .st-key-card-login, .st-key-card-queue {
  background: linear-gradient(180deg, rgba(22, 31, 51, 0.85) 0%, rgba(17, 24, 39, 0.85) 100%);
  border: 1px solid var(--border) !important;
  border-radius: var(--radius);
  padding: 22px 22px 18px 22px;
  box-shadow: 0 1px 0 rgba(255,255,255,0.03) inset, 0 20px 40px -24px rgba(0,0,0,0.6);
}

/* ---------- Inputs ---------- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {
  background: var(--surface) !important;
  border: 1px solid var(--border-strong) !important;
  border-radius: 10px !important;
  transition: border-color .15s ease, box-shadow .15s ease;
}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 3px var(--accent-soft) !important;
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea { color: var(--text) !important; }
[data-baseweb="input"] > div, [data-baseweb="base-input"] { background: transparent !important; }
textarea { font-family: 'Inter', sans-serif !important; font-size: 0.9rem !important; line-height: 1.55 !important; }

/* ---------- Buttons ---------- */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  border-radius: 10px !important; font-weight: 600 !important; padding: 0.55rem 1.1rem !important;
  border: 1px solid var(--border-strong) !important; background: var(--surface-2) !important;
  color: var(--text) !important; transition: all .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
  border-color: var(--accent) !important; color: #fff !important; transform: translateY(-1px);
}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"], .stFormSubmitButton > button,
[data-testid="stBaseButton-primary"] {
  background: var(--grad) !important; border: none !important; color: #0A0E1A !important;
  box-shadow: 0 8px 24px -10px rgba(124, 131, 255, 0.8);
}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  filter: brightness(1.08); color: #0A0E1A !important;
}
.stButton > button[kind="primary"] p, [data-testid="stBaseButton-primary"] p, .stFormSubmitButton > button p { color: #0A0E1A !important; font-weight: 700 !important; }

.stLinkButton a, [data-testid^="stBaseLinkButton"] {
  border-radius: 10px !important; font-weight: 700 !important; padding: 0.55rem 1.1rem !important;
}
[data-testid="stBaseLinkButton-primary"], .stLinkButton a[kind="primary"] {
  background: var(--grad) !important; border: none !important; color: #0A0E1A !important;
  box-shadow: 0 8px 24px -10px rgba(124, 131, 255, 0.8);
}
[data-testid="stBaseLinkButton-primary"] p, .stLinkButton a[kind="primary"] p { color: #0A0E1A !important; font-weight: 700 !important; }
[data-testid="stBaseLinkButton-primary"]:hover { filter: brightness(1.08); }

/* ---------- Tabs ---------- */
[data-testid="stTabs"] [role="tablist"], [data-baseweb="tab-list"] {
  gap: 4px; background: var(--surface); padding: 4px; border-radius: 12px; border: 1px solid var(--border);
}
[data-testid="stTabs"] [role="tab"], [data-baseweb="tab"] {
  border-radius: 9px !important; padding: 8px 16px !important; height: auto !important;
  color: var(--muted) !important; background: transparent !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"], [data-baseweb="tab"][aria-selected="true"] { background: var(--surface-3) !important; color: var(--text) !important; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"], [data-testid="stTabs"] .react-aria-SelectionIndicator { display: none !important; }
[data-testid="stTabs"] [role="tab"] p { font-weight: 600; font-size: 0.86rem; }
[data-testid="stTabs"] [role="tablist"] { width: fit-content; margin-bottom: 6px; }

/* ---------- Table, expanders, alerts ---------- */
[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }
[data-testid="stExpander"] details { background: var(--surface); border: 1px solid var(--border) !important; border-radius: 12px !important; }
[data-testid="stExpander"] summary p { font-size: 0.85rem; color: var(--muted); font-weight: 600; }
[data-testid="stAlert"] { border-radius: 12px !important; border: 1px solid var(--border) !important; }
[data-testid="stCode"] pre, .stCode pre { background: var(--surface) !important; border: 1px solid var(--border); border-radius: 12px; }
hr { border-color: var(--border) !important; }

/* ================= Custom components ================= */
.pe-hero { display: flex; align-items: center; justify-content: space-between; gap: 24px; flex-wrap: wrap;
  padding: 6px 2px 22px 2px; margin-bottom: 18px; border-bottom: 1px solid var(--border); }
.pe-eyebrow { display: inline-flex; align-items: center; gap: 8px; font-size: 0.72rem; font-weight: 700;
  letter-spacing: 0.14em; text-transform: uppercase; color: var(--accent-2); margin-bottom: 8px; }
.pe-eyebrow .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--good); box-shadow: 0 0 0 4px rgba(52,211,153,.15); }
.pe-title { font-size: 2.05rem; font-weight: 800; letter-spacing: -0.035em; line-height: 1.1; margin: 0; color: var(--text); }
.pe-title span { background: var(--grad); -webkit-background-clip: text; background-clip: text; color: transparent; }
.pe-sub { color: var(--muted); font-size: 0.95rem; margin-top: 8px; max-width: 620px; }

.pe-stepper { display: flex; align-items: center; gap: 6px; background: var(--surface); border: 1px solid var(--border);
  border-radius: 999px; padding: 6px; }
.pe-step { display: flex; align-items: center; gap: 8px; padding: 7px 14px 7px 7px; border-radius: 999px;
  font-size: 0.82rem; font-weight: 600; color: var(--faint); white-space: nowrap; }
.pe-step .num { width: 24px; height: 24px; border-radius: 50%; display: grid; place-items: center; font-size: 0.72rem;
  font-weight: 700; border: 1px solid var(--border-strong); color: var(--faint); }
.pe-step.done { color: var(--muted); }
.pe-step.done .num { background: rgba(52,211,153,.14); border-color: rgba(52,211,153,.45); color: var(--good); }
.pe-step.active { background: var(--surface-3); color: var(--text); }
.pe-step.active .num { background: var(--grad); border: none; color: #0A0E1A; }
.pe-step-sep { width: 14px; height: 1px; background: var(--border-strong); }

.pe-section { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.pe-section .badge { width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center;
  background: var(--accent-soft); color: var(--accent); font-weight: 800; font-size: 0.85rem; border: 1px solid rgba(124,131,255,.3); }
.pe-section .t { font-size: 1.08rem; font-weight: 700; color: var(--text); line-height: 1.2; }
.pe-section .s { font-size: 0.82rem; color: var(--muted); margin-top: 2px; }

.pe-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.pe-chip { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; font-size: 0.76rem;
  font-weight: 600; background: var(--surface-3); color: var(--text); border: 1px solid var(--border); white-space: nowrap; }
.pe-chip.accent { background: var(--accent-soft); color: #B9BDFF; border-color: rgba(124,131,255,.3); }
.pe-chip.good { background: rgba(52,211,153,.12); color: var(--good); border-color: rgba(52,211,153,.3); }
.pe-chip.warn { background: rgba(251,191,36,.12); color: var(--warn); border-color: rgba(251,191,36,.3); }
.pe-chip.risk { background: rgba(251,146,60,.12); color: var(--risk); border-color: rgba(251,146,60,.3); }
.pe-chip.bad { background: rgba(248,113,113,.12); color: var(--bad); border-color: rgba(248,113,113,.3); }
.pe-chip.muted { background: transparent; color: var(--muted); }

.pe-vertical { display: flex; gap: 14px; align-items: flex-start; background: var(--surface); border: 1px dashed var(--border-strong);
  border-radius: 12px; padding: 12px 14px; margin: 2px 0 14px 0; }
.pe-vertical .lbl { font-size: 0.7rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--faint); margin-bottom: 6px; }

.pe-kpis { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 4px 0 14px 0; }
.pe-kpi { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px; }
.pe-kpi .v { font-size: 1.35rem; font-weight: 800; color: var(--text); letter-spacing: -0.02em; }
.pe-kpi .l { font-size: 0.72rem; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: .06em; }

.pe-selected { display: flex; align-items: center; justify-content: space-between; gap: 12px; background: var(--accent-soft);
  border: 1px solid rgba(124,131,255,.35); border-radius: 12px; padding: 12px 14px; margin: 14px 0 10px 0; }
.pe-selected .n { font-weight: 700; color: var(--text); }
.pe-selected .m { font-size: 0.8rem; color: var(--muted); margin-top: 2px; }
.pe-hint { display: flex; align-items: center; gap: 10px; color: var(--muted); font-size: 0.86rem; background: var(--surface);
  border: 1px dashed var(--border-strong); border-radius: 12px; padding: 12px 14px; margin-top: 12px; }

.pe-empty { text-align: center; padding: 48px 24px 40px 24px; }
.pe-empty .t { font-size: 1.1rem; font-weight: 700; color: var(--text); margin-top: 14px; }
.pe-empty .s { font-size: 0.88rem; color: var(--muted); margin: 6px auto 20px auto; max-width: 360px; line-height: 1.5; }
.pe-empty ol { text-align: left; display: inline-block; margin: 0 auto; padding: 0; list-style: none; counter-reset: s; }
.pe-empty li { counter-increment: s; color: var(--muted); font-size: 0.86rem; margin: 8px 0; display: flex; align-items: center; gap: 10px; }
.pe-empty li::before { content: counter(s); width: 22px; height: 22px; border-radius: 50%; display: grid; place-items: center;
  background: var(--surface-3); border: 1px solid var(--border-strong); font-size: 0.72rem; font-weight: 700; color: var(--text); }

.pe-firm { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-bottom: 14px; }
.pe-firm .name { font-size: 1.35rem; font-weight: 800; letter-spacing: -0.025em; color: var(--text); line-height: 1.2; }
.pe-firm .meta { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.pe-firm .blurb { color: var(--muted); font-size: 0.86rem; line-height: 1.5; margin-top: 10px; font-style: italic; }

.pe-grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px; }
@media (max-width: 1100px) { .pe-grid2 { grid-template-columns: 1fr; } .pe-kpis { grid-template-columns: 1fr 1fr 1fr; } }
.pe-panel { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; margin-bottom: 10px; }
.pe-cols { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 0 18px; }
@media (max-width: 1250px) { .pe-cols { grid-template-columns: 1fr; } }
.pe-hook { margin-bottom: 10px; }
.pe-panel .h { font-size: 0.7rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--faint); margin-bottom: 10px; }

.pe-contact { display: flex; align-items: center; gap: 12px; }
.pe-avatar { width: 44px; height: 44px; border-radius: 12px; display: grid; place-items: center; font-weight: 800; font-size: 0.95rem;
  background: var(--grad); color: #0A0E1A; flex-shrink: 0; }
.pe-contact .n { font-weight: 700; font-size: 1.02rem; color: var(--text); }
.pe-contact .r { font-size: 0.8rem; color: var(--muted); margin-top: 2px; }

.pe-row { display: flex; align-items: center; gap: 10px; padding: 7px 0; border-top: 1px solid var(--border); font-size: 0.86rem; }
.pe-row:first-of-type { border-top: none; }
.pe-row svg { color: var(--accent-2); flex-shrink: 0; }
.pe-row a, .pe-row span { color: var(--text) !important; text-decoration: none; overflow-wrap: anywhere; }
.pe-row .tag { color: var(--faint) !important; white-space: nowrap; }
.pe-row a.trunc { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; overflow-wrap: normal; }
.pe-row a:hover { color: var(--accent-2) !important; }
.pe-row .tag { margin-left: auto; font-size: 0.68rem; color: var(--faint); font-weight: 600; text-transform: uppercase; letter-spacing: .05em; }
.pe-none { color: var(--faint); font-size: 0.84rem; font-style: italic; }

.pe-officer { display: flex; justify-content: space-between; gap: 8px; padding: 6px 0; border-top: 1px solid var(--border); font-size: 0.84rem; }
.pe-officer:first-of-type { border-top: none; }
.pe-officer .who { color: var(--text); font-weight: 600; }
.pe-officer .since { color: var(--faint); font-size: 0.76rem; white-space: nowrap; }

.pe-hook { background: linear-gradient(135deg, rgba(124,131,255,.12), rgba(56,214,245,.06)); border: 1px solid rgba(124,131,255,.28);
  border-radius: 12px; padding: 14px 16px; }
.pe-hook .h { font-size: 0.7rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #B9BDFF; }
.pe-hook .t { font-weight: 700; color: var(--text); margin: 4px 0 10px 0; }
.pe-hook ul { margin: 0; padding-left: 0; list-style: none; }
.pe-hook li { font-size: 0.85rem; color: var(--text); padding: 4px 0 4px 24px; position: relative; }
.pe-hook li::before { content: ""; position: absolute; left: 4px; top: 10px; width: 8px; height: 8px; border-radius: 50%; background: var(--grad); }

/* Workspace switch in sidebar */
[data-testid="stSidebar"] [role="radiogroup"] { gap: 6px; margin-bottom: 6px; }
[data-testid="stSidebar"] [role="radiogroup"] label { background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
  padding: 9px 12px !important; margin: 0 !important; width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { border-color: rgba(124,131,255,.55); background: var(--accent-soft); }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-weight: 600 !important; font-size: .88rem !important; color: var(--text) !important;
  text-transform: none !important; letter-spacing: 0 !important; }
/* LinkedIn panel */
.st-key-card-linkedin { background: var(--surface); border: 1px solid rgba(10,102,194,.45) !important; border-radius: 12px;
  padding: 14px 14px 10px 14px; margin-bottom: 10px; }
.li-head { display: flex; gap: 10px; align-items: center; margin-bottom: 10px; }
.li-head .t { font-weight: 700; color: var(--text); font-size: .95rem; }
.li-head .s { font-size: .8rem; color: var(--muted); margin-top: 1px; }
.li-badge { width: 30px; height: 30px; border-radius: 7px; background: #0A66C2; color: #fff; font-weight: 800; font-size: .95rem;
  display: grid; place-items: center; flex-shrink: 0; font-family: Arial, sans-serif; }
.li-mini { width: 15px; height: 15px; border-radius: 3px; background: #0A66C2; color: #fff; font-weight: 800; font-size: .62rem;
  display: grid; place-items: center; flex-shrink: 0; font-family: Arial, sans-serif; }
/* Sidebar components */
.pe-brand { display: flex; align-items: center; gap: 12px; padding: 4px 0 18px 0; border-bottom: 1px solid var(--border); margin-bottom: 16px; }
.pe-logo { width: 40px; height: 40px; border-radius: 12px; background: var(--grad); display: grid; place-items: center; color: #0A0E1A;
  box-shadow: 0 10px 24px -10px rgba(124,131,255,.9); }
.pe-brand .n { font-weight: 800; font-size: 1.05rem; color: var(--text); letter-spacing: -0.02em; }
.pe-brand .s { font-size: 0.75rem; color: var(--muted); }
.pe-side-h { font-size: 0.68rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: var(--faint); margin: 18px 0 8px 0; }
.pe-status { display: flex; align-items: center; justify-content: space-between; font-size: 0.84rem; color: var(--text); padding: 7px 0; }
.pe-status .st { display: inline-flex; align-items: center; gap: 6px; font-size: 0.76rem; font-weight: 600; }
.pe-status .st.ok { color: var(--good); } .pe-status .st.off { color: var(--bad); } .pe-status .st.idle { color: var(--muted); }
.pe-status .st::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.pe-stats { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; }
.pe-stat { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 10px; text-align: center; }
.pe-stat .v { font-weight: 800; font-size: 1.1rem; color: var(--text); }
.pe-stat .l { font-size: 0.64rem; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; font-weight: 600; margin-top: 2px; }

/* Login */
.pe-login-head { text-align: center; margin: 8vh 0 22px 0; }
.pe-login-head .pe-logo { width: 54px; height: 54px; margin: 0 auto 16px auto; border-radius: 16px; }
.pe-login-head .t { font-size: 1.6rem; font-weight: 800; letter-spacing: -0.03em; color: var(--text); }
.pe-login-head .s { color: var(--muted); font-size: 0.92rem; margin-top: 6px; }
</style>
"""

_ICON_PATHS = {
    "mail": '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "pointer": '<path d="M3 3l7.07 16.97 2.51-7.39 7.39-2.51L3 3z"/>',
}


def _full_width_kwargs() -> Dict[str, Any]:
    """Full-width buttons: 'width' on Streamlit 1.46+, 'use_container_width' before that."""
    import inspect
    try:
        if "width" in inspect.signature(st.button).parameters:
            return {"width": "stretch"}
    except (TypeError, ValueError):
        pass
    return {"use_container_width": True}


FULL_WIDTH = _full_width_kwargs()


def icon(name: str, size: int = 16, stroke: float = 2) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor"'
        f' stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{_ICON_PATHS[name]}</svg>'
    )


def esc(value: Any) -> str:
    """Escapes scraped/registry text before it goes into HTML."""
    return html_lib.escape(str(value if value is not None else ""), quote=True)


def render_html(markup: str, target=None) -> None:
    """Renders HTML via markdown. Lines are flattened so markdown never treats indentation as code."""
    flat = "".join(line.strip() for line in markup.splitlines())
    (target or st).markdown(flat, unsafe_allow_html=True)


def inject_css() -> None:
    st.markdown(APP_CSS, unsafe_allow_html=True)


def chip(text: str, tone: str = "") -> str:
    return f'<span class="pe-chip {tone}">{esc(text)}</span>'


def section_header(num: str, title: str, subtitle: str = "") -> None:
    render_html(
        f'<div class="pe-section"><div class="badge">{num}</div><div>'
        f'<div class="t">{esc(title)}</div>'
        + (f'<div class="s">{esc(subtitle)}</div>' if subtitle else "")
        + "</div></div>"
    )


def hero_html(active_step: int) -> str:
    steps = ["Load", "Select", "Enrich", "Send"]
    parts = []
    for i, label in enumerate(steps, start=1):
        state = "done" if i < active_step else "active" if i == active_step else ""
        num = icon("check", 12, 3) if state == "done" else str(i)
        parts.append(f'<div class="pe-step {state}"><span class="num">{num}</span>{label}</div>')
    stepper = '<div class="pe-step-sep"></div>'.join(parts)
    return (
        '<div class="pe-hero"><div>'
        f'<div class="pe-eyebrow"><span class="dot"></span>{esc(campaign()["label"])} · Zoho CRM · Companies House · Open web</div>'
        '<div class="pe-title">Lead <span>Revival</span></div>'
        f'<div class="pe-sub">{esc(campaign()["hero"])}</div>'
        f'</div><div class="pe-stepper">{stepper}</div></div>'
    )


def confidence_chip(confidence: Optional[str]) -> str:
    tones = {
        "High": ("good", "High-confidence match"),
        "Medium": ("warn", "Medium-confidence match"),
        "Low": ("risk", "Low-confidence match"),
        "Manual": ("accent", "Website entered manually"),
        "From CRM": ("accent", "Website from Zoho"),
    }
    tone, label = tones.get(confidence or "", ("bad", "Website not found"))
    return chip(label, tone)


def display_officer_name(raw: str) -> str:
    """'BYWATER, Paul James' -> 'Paul James Bywater'; company officers are just title-cased."""
    if "," in raw:
        surname, forenames = raw.split(",", 1)
        return f"{forenames.strip().title()} {surname.strip().title()}".strip()
    return raw.title()


def initials(name: str) -> str:
    words = [w for w in re.split(r"[\s&/]+", name or "") if w and w[0].isalpha()]
    return ("".join(w[0] for w in words[:2]) or "?").upper()


# ==========================================
# 0. PASSWORD GATEWAY (STREAMLIT SECRETS)
# ==========================================


def cleanse_logins() -> List[Tuple[str, str]]:
    """Data-cleanse logins from Secrets: [CLEANSE_USERS] name = "password". They get a simplified Lead Revival."""
    try:
        return [(str(k), str(v)) for k, v in dict(st.secrets.get("CLEANSE_USERS") or {}).items() if v]
    except Exception:
        return []


def check_password() -> bool:
    # Fail CLOSED: if the secret is missing or misconfigured, nobody gets in.
    try:
        configured_password = st.secrets["APP_PASSWORD"]
    except Exception:
        configured_password = None
    if not configured_password:
        st.set_page_config(page_title=f"{APP_NAME} · Locked", page_icon="🎯", layout="centered")
        inject_css()
        render_html(
            f'<div class="pe-login-head"><div class="pe-logo">{icon("lock", 24, 2.2)}</div>'
            '<div class="t">App locked</div>'
            '<div class="s">APP_PASSWORD isn\'t set in Streamlit Secrets, so access is blocked.</div></div>'
        )
        st.error("Add APP_PASSWORD under App settings → Secrets, then reload.")
        return False

    def password_entered():
        typed = st.session_state.get("password", "").encode("utf-8")
        role, who = None, ""
        if hmac.compare_digest(typed, str(configured_password).encode("utf-8")):
            role = "full"
        else:
            for name, pw in cleanse_logins():
                if hmac.compare_digest(typed, pw.encode("utf-8")):
                    role, who = "cleanse", name
                    break
        if role:
            st.session_state["password_correct"] = True
            st.session_state["role"], st.session_state["cleanse_user"] = role, who
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if st.session_state.get("password_correct", False):
        return True

    st.set_page_config(page_title=f"{APP_NAME} · Sign in", page_icon="🎯", layout="centered")
    inject_css()
    _, mid, _ = st.columns([1, 2.2, 1])
    with mid:
        render_html(
            f'<div class="pe-login-head"><div class="pe-logo">{icon("target", 26, 2.2)}</div>'
            f'<div class="t">{APP_NAME}</div>'
            f'<div class="s">{APP_TAGLINE} · Authorised users only</div></div>'
        )
        with st.container(key="card-login"):
            with st.form("Credentials", border=False):
                st.text_input("Access password", type="password", key="password",
                              placeholder="Enter your password")
                st.form_submit_button("Sign in", on_click=password_entered,
                                      type="primary", **FULL_WIDTH)
            if (
                "password_correct" in st.session_state
                and not st.session_state["password_correct"]
            ):
                st.error("Incorrect password. Please try again.")

    return False


if not check_password():
    st.stop()

# ==========================================
# 1. VERTICALS, CRMS & PITCH PLAYBOOKS
# ==========================================

VERTICAL_PRESETS = {
    "Estate & Lettings Agents": {
        "sic_codes": ["68310"],
        "description": "Real estate agencies & letting operations",
        "search_hint": "Estate Agents",
        "crms": ["Street", "Alto", "Reapit", "Dezrez", "Jupix"],
        "primary_hook": "CRM Integration (Street / Alto / Reapit)",
        "fallback_greeting": "Lettings & Sales Team",
        "pitch_bullets": [
            "Screen pop-up of every client or landlord record the moment they call",
            "Automatic voice recording syncing directly to the property file",
            "Click to dial directly inside your CRM / property portal",
            "Every lead, missed call & call note tracked automatically",
        ],
        "default_cta": "Let me know how many phones or softphone users you have, and I'll send over a quote.",
    },
    "Dental Practices": {
        "sic_codes": ["86230"],
        "description": "Dental practice activities",
        "search_hint": "Dental Practice",
        "crms": ["Dentally", "EXACT", "Carestream R4"],
        "primary_hook": "PMS Integration (Dentally / EXACT / R4)",
        "fallback_greeting": "Practice Manager",
        "pitch_bullets": [
            "Patient records pop up on reception screens when the phone rings",
            "Calls log automatically against the right patient chart",
            "Missed calls are flagged instantly for follow up and recall retention",
            "Call recordings are stored compliantly against the patient file",
        ],
        "default_cta": "How many handsets does the practice currently use? I can send over a no obligation quote.",
    },
    "Solicitors & Legal Practices": {
        "sic_codes": ["69102"],
        "description": "Solicitors & legal service providers",
        "search_hint": "Solicitors",
        "crms": ["Clio", "LEAP", "Proclaim", "Actionstep"],
        "primary_hook": "Matter Management Integration (Clio / LEAP)",
        "fallback_greeting": "Practice Manager",
        "pitch_bullets": [
            "Dial straight from the active client or matter record",
            "Mobile & desktop softphone app so fee earners can take calls securely anywhere",
            "One unified system across reception, every fee earner and all branch offices",
            "Call recordings & billable duration synced back to the matter file",
        ],
        "default_cta": "Let me know which system you run and roughly how many users you have, and I'll send over a quote.",
    },
    "Accountants & Auditors": {
        "sic_codes": ["69201"],
        "description": "Accounting, bookkeeping & tax consultancy",
        "search_hint": "Accountants",
        "crms": ["Iris", "CCH", "TaxCalc", "Xero Practice Manager"],
        "primary_hook": "Client Portal & Time Tracking Integration",
        "fallback_greeting": "Practice Partner",
        "pitch_bullets": [
            "Client identification card pops on screen the moment they call",
            "Automatic call logging against client tax and year-end audit folders",
            "Seamless transfer between desk phones and laptop softphones for hybrid staff",
            "Consolidated line rental and cloud voice to reduce fixed telecom overheads",
        ],
        "default_cta": "Let me know your approximate team size and I can send over an indicative quote.",
    },
    "General Medical Clinics": {
        "sic_codes": ["86210"],
        "description": "General medical practice activities",
        "search_hint": "Clinic",
        "crms": ["EMIS Web", "SystmOne", "Semble", "Heydoc"],
        "primary_hook": "Clinical System Integration & Triage Routing",
        "fallback_greeting": "Clinic Manager",
        "pitch_bullets": [
            "Patient record screen-pop to accelerate inbound triage",
            "Automated call queueing & peak-time patient callback features",
            "Encrypted, compliant voice recordings stored per patient file",
            "Direct transfer lines between triage staff, clinicians, and administration",
        ],
        "default_cta": "How many lines or handsets do you operate? I can send over a no obligation overview.",
    },
    "General Business": {
        "sic_codes": [],
        "description": "Any business",
        "search_hint": "",
        "crms": ["Microsoft Teams", "Microsoft 365", "HubSpot", "Zoho CRM", "Salesforce"],
        "primary_hook": "Cloud phone system that works with Teams & your CRM",
        "fallback_greeting": "Team",
        "pitch_bullets": [
            "Calls on desk phones, laptops and mobiles from one business number",
            "Customer details pop up the moment they call, straight from your CRM",
            "Call recording, queues and missed-call alerts built in",
            "One simple monthly cost, ready for the analogue switch-off",
        ],
        "default_cta": "Let me know roughly how many people take calls and I'll send over a quote.",
    },
}


class OfficerInfo(BaseModel):
    name: str
    role: str  # Friendly label, e.g. "Director"
    raw_role: str = ""  # Companies House value, e.g. "llp-designated-member"
    appointed_on: Optional[str] = None
    is_owner: bool = False  # Also a Person with Significant Control


class ScrapedLead(BaseModel):
    company_name: str
    company_number: Optional[str] = None
    sic_codes: List[str] = Field(default_factory=list)
    sector_guess: str = "General B2B"
    registered_address: Optional[str] = None
    website_url: Optional[str] = None
    phones_found: List[str] = Field(default_factory=list)
    emails_found: List[str] = Field(default_factory=list)
    officers: List[OfficerInfo] = Field(default_factory=list)
    site_meta_description: Optional[str] = None
    trading_name: Optional[str] = None  # From Google Maps, e.g. "J Dent Dental Care"
    contact_name: Optional[str] = None  # Added by a person after checking LinkedIn etc.
    contact_role: Optional[str] = None
    contact_email: Optional[str] = None
    linkedin_url: Optional[str] = None
    # Zoho CRM source record
    crm_id: Optional[str] = None
    crm_status: Optional[str] = None
    crm_source: Optional[str] = None
    crm_industry: Optional[str] = None
    crm_created: Optional[str] = None
    crm_original: Dict[str, Any] = Field(default_factory=dict)  # Values as they were in Zoho
    email_opt_out: bool = False
    website_confidence: Optional[str] = None  # High / Medium / Low / Manual
    website_reasons: List[str] = Field(default_factory=list)
    discovery_notes: List[str] = Field(default_factory=list)
    other_emails: List[str] = Field(default_factory=list)  # Third-party addresses (agencies, regulators)
    pages_checked: List[str] = Field(default_factory=list)


# ==========================================
# 2. ENRICHMENT & SCRAPING ENGINE
# ==========================================


# ------------------------------------------------------------------
# Web discovery & extraction helpers
# ------------------------------------------------------------------

LEGAL_SUFFIX_WORDS = {
    "LTD", "LIMITED", "PLC", "LLP", "LP", "GROUP", "HOLDINGS", "UK", "(UK)",
    "CO", "COMPANY", "THE", "T/A", "INTERNATIONAL",
}

# Words too common to identify a firm on their own (kept for the full-name match)
GENERIC_NAME_WORDS = {
    "and", "the", "of", "dental", "dentist", "dentists", "practice", "practices",
    "surgery", "clinic", "clinics", "medical", "health", "healthcare", "care",
    "solicitors", "solicitor", "law", "legal", "lawyers", "partners", "partnership",
    "accountants", "accountancy", "accounting", "tax", "bookkeeping", "associates",
    "estate", "estates", "agents", "agency", "lettings", "letting", "property",
    "properties", "residential", "sales", "services", "consultants", "consultancy",
    "management", "uk", "ltd", "limited", "llp", "plc", "group", "holdings", "co",
}

# Directories, portals, social media, regulators and review sites — never a firm's own site.
BLOCKED_DOMAINS = {
    "company-information.service.gov.uk", "gov.uk", "companieshouse.gov.uk",
    "endole.co.uk", "duedil.com", "opencorporates.com", "companycheck.co.uk",
    "checkcompany.co.uk", "companiesintheuk.co.uk", "bizdb.co.uk", "companieslist.co.uk",
    "company-data.co.uk", "ukcompanieslist.com", "find-and-update.company-information.service.gov.uk",
    "linkedin.com", "facebook.com", "instagram.com", "twitter.com", "x.com",
    "youtube.com", "tiktok.com", "pinterest.com", "wikipedia.org",
    "yell.com", "thomsonlocal.com", "scoot.co.uk", "192.com", "cylex-uk.co.uk",
    "freeindex.co.uk", "hotfrog.co.uk", "yelp.co.uk", "yelp.com", "trustpilot.com",
    "google.com", "google.co.uk", "bing.com", "duckduckgo.com", "maps.apple.com",
    "rightmove.co.uk", "zoopla.co.uk", "onthemarket.com", "primelocation.com",
    "allagents.co.uk", "getagent.co.uk", "homipi.co.uk", "propertymark.co.uk",
    "whatclinic.com", "doctify.com", "topdoctors.co.uk", "cqc.org.uk", "gdc-uk.org",
    "lawsociety.org.uk", "solicitors.lawsociety.org.uk", "sra.org.uk",
    "reviewsolicitors.co.uk", "solicitors.guru", "icaew.com", "accaglobal.com",
    "checkatrade.com", "ratedpeople.com", "bark.com", "mybuilder.com",
    "indeed.com", "indeed.co.uk", "glassdoor.co.uk", "reed.co.uk", "totaljobs.com",
    "zoominfo.com", "rocketreach.co", "apollo.io", "dnb.com", "kompass.com",
    "crunchbase.com", "bloomberg.com", "misterwhat.co.uk", "brownbook.net",
    "fyple.co.uk", "opendi.co.uk", "tuugo.co.uk", "infobel.com", "cybo.com",
    "n49.com", "businessmagnet.co.uk", "streetcheck.co.uk", "amazon.co.uk",
    "ebay.co.uk", "gumtree.com", "tripadvisor.co.uk", "118118.com", "ukphonebook.com",
}
# Blocked only as the exact domain (their subdomains can be real practice sites, e.g. xyzsurgery.nhs.uk)
BLOCKED_EXACT_ONLY = {"nhs.uk"}

FREE_MAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "hotmail.com", "hotmail.co.uk", "outlook.com",
    "live.co.uk", "live.com", "yahoo.com", "yahoo.co.uk", "btinternet.com",
    "btconnect.com", "icloud.com", "me.com", "aol.com", "sky.com", "virginmedia.com",
    "talktalk.net", "nhs.net",
}

# Link hints for pages worth scraping, most useful first
CONTACT_PAGE_HINTS = [
    "contact", "get-in-touch", "get in touch", "getintouch", "find-us", "find us",
    "our-team", "our team", "meet-the-team", "meet the team", "team", "our-people",
    "people", "branches", "offices", "about",
]

JUNK_EMAIL_MARKERS = (
    "example.", "sentry", "wixpress", "domain.com", "yourname", "youremail",
    "email.com", "@2x", "noreply", "no-reply", "donotreply", "u003e", "godaddy",
    "wordpress", "schema.org", "@sentry", "@ingest", "test@",
)
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".css", ".js")

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+'-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,24}")
PHONE_TEXT_RE = re.compile(
    r"(?:\+\s?44\s?(?:\(0\)\s?)?|0044\s?|\(?0)\d[\d \-\(\)]{7,14}\d"
)


def domain_of(url: str) -> Optional[str]:
    if not url:
        return None
    if "://" not in url:
        url = "https://" + url
    host = (urlparse(url).hostname or "").lower().strip(".")
    return host[4:] if host.startswith("www.") else host or None


FOREIGN_OK_TLDS = {"uk", "co", "io", "me", "ai", "tv", "eu", "ly", "fm", "cc"}
BLOCKED_DOMAINS |= {
    "zhihu.com", "baidu.com", "quora.com", "reddit.com", "medium.com", "weibo.com", "bilibili.com", "vk.com",
    "naver.com", "yahoo.com", "msn.com", "imdb.com", "booking.com", "expedia.co.uk", "trivago.co.uk",
    "github.com", "apple.com", "microsoft.com", "wikimedia.org", "wiktionary.org", "britannica.com",
    "find-open.co.uk", "yably.co.uk", "locallife.co.uk", "companieshousedata.co.uk", "ukbusinessforums.co.uk",
    "bizstats.co.uk", "companydatashop.com", "checkcompany.uk", "find-and-update.company-information.service.gov.uk",
}


def is_blocked_domain(domain: str) -> bool:
    domain = domain.lower()
    if domain in BLOCKED_EXACT_ONLY:
        return True
    tld = domain.rsplit(".", 1)[-1]
    if len(tld) == 2 and tld not in FOREIGN_OK_TLDS:
        return True  # Another country's site (.cn, .de, .ru…): never a UK firm's own website
    return any(domain == b or domain.endswith("." + b) for b in BLOCKED_DOMAINS)


def domain_label(domain: str) -> str:
    """'www.hart-new-homes.co.uk' -> 'hartnewhomes'"""
    parts = domain.lower().split(".")
    for suffix_len in (3, 2, 1):  # handles .co.uk, .org.uk, .com etc
        tail = ".".join(parts[-suffix_len:])
        if tail in {"co.uk", "org.uk", "me.uk", "ltd.uk", "plc.uk", "nhs.uk", "net.uk"} and len(parts) > 2:
            return re.sub(r"[^a-z0-9]", "", parts[-3])
    return re.sub(r"[^a-z0-9]", "", parts[-2] if len(parts) >= 2 else parts[0])


def distinctive_name_tokens(company_name: str) -> List[str]:
    """'HART NEW HOMES (WALSALL) LIMITED' -> ['hart', 'new', 'homes', 'walsall']"""
    words = re.sub(r"[^a-z0-9 ]", " ", company_name.lower().replace("&", " and ")).split()
    words = [w for w in words if w.upper() not in LEGAL_SUFFIX_WORDS]
    distinct = [w for w in words if w not in GENERIC_NAME_WORDS]
    return distinct or words


def guess_domains(company_name: str) -> List[str]:
    """Likely domains straight from the name — a fallback when search engines block us."""
    words = [w for w in re.sub(r"[^a-z0-9& ]", " ", company_name.lower()).split()
             if w.upper() not in LEGAL_SUFFIX_WORDS and w != "&"]
    if not words:
        return []
    joined, hyphen = "".join(words), "-".join(words)
    distinct = [w for w in words if w not in GENERIC_NAME_WORDS]
    guesses = [f"{joined}.co.uk", f"{joined}.com", f"{hyphen}.co.uk", f"{joined}.uk"]
    if distinct and distinct != words:
        short = "".join(distinct)
        if len(short) >= 5:
            guesses.append(f"{short}.co.uk")
    return [g for g in dict.fromkeys(guesses) if len(g) <= 70]


def decode_cfemail(hex_string: str) -> Optional[str]:
    """Decodes Cloudflare's 'email protection' obfuscation."""
    try:
        data = bytes.fromhex(hex_string)
        key = data[0]
        return "".join(chr(b ^ key) for b in data[1:])
    except (ValueError, IndexError):
        return None


def clean_email(raw: str) -> Optional[str]:
    em = unquote(raw or "").strip().strip(".,;:()<>[]'\"").lower()
    em = em.split("?")[0]
    m = EMAIL_RE.fullmatch(em)
    if not m or len(em) > 80:
        return None
    if em.endswith(IMAGE_EXTS) or any(j in em for j in JUNK_EMAIL_MARKERS):
        return None
    return em


def extract_emails(soup: BeautifulSoup, html: str) -> Set[str]:
    found: Set[str] = set()
    # 1. mailto: links
    for a in soup.select('a[href^="mailto:" i]'):
        em = clean_email(a["href"].split(":", 1)[1])
        if em:
            found.add(em)
    # 2. Cloudflare-protected emails
    for el in soup.select("[data-cfemail]"):
        em = clean_email(decode_cfemail(el.get("data-cfemail", "")) or "")
        if em:
            found.add(em)
    for a in soup.select('a[href*="/cdn-cgi/l/email-protection#"]'):
        em = clean_email(decode_cfemail(a["href"].split("#", 1)[1]) or "")
        if em:
            found.add(em)
    # 3. Visible text, including "name [at] firm [dot] co.uk" style
    text = soup.get_text(" ")
    text = re.sub(r"\s*[\[\(\{]\s*at\s*[\]\)\}]\s*", "@", text, flags=re.I)
    text = re.sub(r"\s*[\[\(\{]\s*dot\s*[\]\)\}]\s*", ".", text, flags=re.I)
    # 4. Structured data (JSON-LD "email": "...")
    for script in soup.find_all("script", type="application/ld+json"):
        text += " " + (script.string or "")
    for raw in EMAIL_RE.findall(text):
        em = clean_email(raw)
        if em:
            found.add(em)
    return found


def normalise_uk_phone(raw: str) -> Optional[str]:
    """Any UK format -> standard display format, e.g. '+44 (0)1922 123456' -> '01922 123456'."""
    if not raw:
        return None
    raw = unquote(raw).replace("(0)", "")
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("0044"):
        digits = "0" + digits[4:]
    elif digits.startswith("44") and len(digits) == 12:
        digits = "0" + digits[2:]
    if not digits.startswith("0") or len(digits) not in (10, 11) or digits[1] not in "123578":
        return None
    d = digits
    if len(d) == 10:
        return f"{d[:5]} {d[5:]}"
    if d.startswith("02"):
        return f"{d[:3]} {d[3:7]} {d[7:]}"            # 020 7946 0000
    if d.startswith(("03", "08")):
        return f"{d[:4]} {d[4:7]} {d[7:]}"            # 0800 123 4567
    if d.startswith("07"):
        return f"{d[:5]} {d[5:]}"                     # 07700 900123
    if d[2] == "1" or d[3] == "1":
        return f"{d[:4]} {d[4:7]} {d[7:]}"            # 0121 234 5678
    return f"{d[:5]} {d[5:]}"                         # 01922 123456


def extract_phones(soup: BeautifulSoup, html: str) -> List[Tuple[str, int]]:
    """Returns (phone, weight). Clickable tel: links count more than plain text."""
    out: List[Tuple[str, int]] = []
    for a in soup.select('a[href^="tel:" i], a[href^="callto:" i]'):
        ph = normalise_uk_phone(a["href"].split(":", 1)[1])
        if ph:
            out.append((ph, 3))
    for script in soup(["script", "style", "noscript"]):
        script.decompose()
    for raw in PHONE_TEXT_RE.findall(soup.get_text(" ")):
        ph = normalise_uk_phone(raw)
        if ph:
            out.append((ph, 1))
    return out


def _describe_ch_error(resp: requests.Response) -> str:
    """Turns a Companies House HTTP error into a plain-English message."""
    code = resp.status_code
    if code == 401:
        return "Companies House rejected the API key (401). Check COMPANIES_HOUSE_KEY in Secrets."
    if code == 403:
        return "Companies House refused access (403). The key may not be a REST API key."
    if code == 404:
        return "No matching companies found (404)."
    if code == 416:
        return "Too many results requested. Narrow the search and try again."
    if code == 429:
        return "Companies House rate limit hit (600 requests / 5 mins). Wait a few minutes and retry."
    if code >= 500:
        return f"Companies House is having problems right now ({code}). Try again shortly."
    return f"Companies House returned an unexpected error ({code})."



# What each sector looks like on Google Maps (place types) and in business names
SECTOR_PLACE_RULES: Dict[str, Dict[str, Any]] = {
    "Estate & Lettings Agents": {
        "types": {"real_estate_agency"},
        "words": ("estate", "letting", "lettings", "lets", "property", "properties", "homes",
                  "residential", "realty", "agents", "sales"),
    },
    "Dental Practices": {
        "types": {"dentist", "dental_clinic"},
        "words": ("dental", "dentist", "dentistry", "orthodont", "smile", "teeth", "implant"),
    },
    "Solicitors & Legal Practices": {
        "types": {"lawyer"},
        "words": ("solicitor", "solicitors", "law", "legal", "lawyers", "conveyancing", "notary"),
    },
    "Accountants & Auditors": {
        "types": {"accounting"},
        "words": ("accountant", "accountants", "accounting", "accountancy", "tax", "bookkeeping",
                  "audit", "payroll", "chartered"),
    },
    "General Medical Clinics": {
        "types": {"doctor", "medical_clinic", "medical_center", "hospital", "general_hospital",
                  "physiotherapist", "health"},
        "words": ("clinic", "medical", "health", "surgery", "doctor", "gp", "physio", "practice"),
    },
}
GENERIC_PLACE_TYPES = {"point_of_interest", "establishment", "store", "service", "business"}


def sector_fit(place: Dict[str, Any], rules: Dict[str, Any]) -> Optional[bool]:
    """True = Google lists it as this sector; False = clearly a different business
    (e.g. a locksmith when we want estate agents); None = can't tell."""
    if not rules:
        return None
    types = set(place.get("types") or [])
    if place.get("primaryType"):
        types.add(place["primaryType"])
    if types & rules["types"]:
        return True
    specific = types - GENERIC_PLACE_TYPES
    if not specific:
        return None  # Google only says "business", so don't judge
    name = ((place.get("displayName") or {}).get("text") or "").lower()
    if any(w in name for w in rules["words"]):
        return None  # Name says it's in the sector even if Google's category differs
    return False


class LeadEnricher:

    def __init__(self, ch_api_key: Optional[str] = None):
        self.ch_api_key = ch_api_key.strip() if ch_api_key else None
        self.base_url = "https://api.company-information.service.gov.uk"
        self.headers = self._get_auth_headers()
        self.web_headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                " (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-GB,en;q=0.9",
        }
        self.session = requests.Session()
        self.session.headers.update(self.web_headers)

    def _get_auth_headers(self) -> Dict[str, str]:
        if not self.ch_api_key:
            return {}
        token = base64.b64encode(f"{self.ch_api_key}:".encode("utf-8")).decode(
            "utf-8"
        )
        return {"Authorization": f"Basic {token}"}

    def browse_vertical(
        self,
        sic_codes: List[str],
        location_keyword: Optional[str] = None,
        company_name_includes: Optional[str] = None,
        limit: int = 25,
    ) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        """Returns (results, error_message). error_message is None on success."""
        if not self.ch_api_key:
            return [], "No Companies House API key configured."

        url = f"{self.base_url}/advanced-search/companies"
        params: Dict[str, Any] = {
            "sic_codes": ",".join(sic_codes),
            "company_status": "active",
            "size": limit,
        }

        if location_keyword and location_keyword.strip():
            params["location"] = location_keyword.strip()

        if company_name_includes and company_name_includes.strip():
            params["company_name_includes"] = company_name_includes.strip()

        try:
            resp = requests.get(
                url, headers=self.headers, params=params, timeout=12
            )
            if resp.status_code == 200:
                items = resp.json().get("items", [])
                results = []
                for item in items:
                    addr = item.get("registered_office_address", {})
                    loc_parts = [
                        addr.get("locality"),
                        addr.get("postal_code"),
                    ]
                    location_str = ", ".join([p for p in loc_parts if p])
                    results.append(
                        {
                            "Company Name": item.get("company_name", ""),
                            "Company Number": item.get("company_number", ""),
                            "Incorporated": item.get(
                                "date_of_creation", "N/A"
                            ),
                            "Town / Postcode": location_str or "UK",
                            "Status": item.get("company_status", "").title(),
                            "Companies House": (
                                "https://find-and-update.company-information.service.gov.uk/company/"
                                + item.get("company_number", "")
                            ),
                        }
                    )
                return results, None
            if resp.status_code == 404:
                # Advanced search answers 404 when nothing matches.
                return [], None
            return [], _describe_ch_error(resp)
        except requests.exceptions.Timeout:
            return [], "Companies House didn't respond in time. Please try again."
        except requests.exceptions.RequestException as exc:
            return [], f"Couldn't reach Companies House ({exc.__class__.__name__})."
        except ValueError:
            return [], "Companies House returned an unreadable response."

    def get_company_details(self, company_number: str) -> Dict[str, Any]:
        if not self.ch_api_key:
            return {}
        url = f"{self.base_url}/company/{company_number}"
        try:
            resp = requests.get(url, headers=self.headers, timeout=10)
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return {}

    def get_officers(self, company_number: str) -> List[OfficerInfo]:
        if not self.ch_api_key:
            return []
        url = f"{self.base_url}/company/{company_number}/officers"
        officers = []
        self.last_officer_error = None
        try:
            # NB: don't send register_view=true. Companies House answers 400/404 for most firms,
            # which silently returned no directors. Resigned officers are filtered out below instead.
            resp = requests.get(
                url,
                headers=self.headers,
                params={"items_per_page": 100},
                timeout=10,
            )
            if resp.status_code == 429:  # Rate limited during a big batch: wait and retry once
                time.sleep(2)
                resp = requests.get(url, headers=self.headers, params={"items_per_page": 100}, timeout=10)
            if resp.status_code != 200:
                self.last_officer_error = f"Companies House officers lookup failed ({resp.status_code})"
            if resp.status_code == 200:
                for item in resp.json().get("items", []):
                    if not item.get("resigned_on"):
                        raw_role = (item.get("officer_role") or "").lower()
                        officers.append(
                            OfficerInfo(
                                name=item.get("name", "Unknown"),
                                role=format_role(raw_role),
                                raw_role=raw_role,
                                appointed_on=item.get("appointed_on"),
                            )
                        )
        except Exception as exc:
            self.last_officer_error = f"Companies House officers lookup failed ({exc.__class__.__name__})"
        return officers

    # ------------------------------------------------------------------
    # WEBSITE DISCOVERY (search results + domain guesses, verified & scored)
    # ------------------------------------------------------------------

    def _fetch_html(self, url: str, timeout: int = 7) -> Optional[Tuple[str, str]]:
        """GETs a page. Returns (final_url_after_redirects, html) or None."""
        try:
            resp = self.session.get(url, timeout=timeout, allow_redirects=True)
            ctype = resp.headers.get("Content-Type", "").lower()
            if resp.status_code == 200 and ("html" in ctype or not ctype):
                return resp.url, resp.text
        except requests.exceptions.RequestException:
            pass
        return None

    def _search_duckduckgo(self, query: str) -> Tuple[List[str], Optional[str]]:
        url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        try:
            resp = self.session.get(url, timeout=7)
        except requests.exceptions.RequestException:
            return [], "DuckDuckGo unreachable"
        if resp.status_code != 200 or "anomaly" in resp.text.lower()[:5000]:
            return [], "DuckDuckGo blocked the request"
        soup = BeautifulSoup(resp.text, "html.parser")
        urls: List[str] = []
        for a in soup.select("a.result__a[href]"):
            href = a["href"]
            if "uddg=" in href:
                href = unquote(parse_qs(urlparse(href).query).get("uddg", [""])[0])
            if href.startswith("//"):
                href = "https:" + href
            urls.append(href)
        if not urls:  # Older markup: display URL only
            for span in soup.select(".result__url"):
                urls.append("https://" + span.get_text().strip())
        return urls, None

    def _search_bing(self, query: str) -> Tuple[List[str], Optional[str]]:
        url = f"https://www.bing.com/search?q={quote_plus(query)}&setlang=en-GB&cc=GB"
        try:
            resp = self.session.get(url, timeout=7)
        except requests.exceptions.RequestException:
            return [], "Bing unreachable"
        if resp.status_code != 200:
            return [], "Bing blocked the request"
        soup = BeautifulSoup(resp.text, "html.parser")
        urls: List[str] = []
        for a in soup.select("li.b_algo h2 a[href]"):
            href = a["href"]
            if "bing.com/ck/a" in href:  # Bing tracking wrapper: u=a1<base64url>
                u = parse_qs(urlparse(href).query).get("u", [""])[0]
                if u.startswith("a1"):
                    try:
                        b64 = u[2:] + "=" * (-len(u[2:]) % 4)
                        href = base64.urlsafe_b64decode(b64).decode("utf-8", "ignore")
                    except Exception:
                        continue
            urls.append(href)
        return urls, None

    def _score_candidate(
        self, domain: str, html: str, company_name: str,
        company_number: Optional[str], postcode: Optional[str], town: Optional[str],
    ) -> Tuple[int, List[str]]:
        """Scores how likely a site belongs to this company. Returns (score, reasons)."""
        score, reasons = 0, []
        tokens = distinctive_name_tokens(company_name)
        compact = "".join(tokens)
        label = domain_label(domain)

        # 1. Domain vs company name
        if compact and len(compact) >= 4 and (compact in label or (len(label) >= 5 and label in compact)):
            score += 45
            reasons.append("domain matches company name")
        else:
            hits = [t for t in tokens if len(t) >= 3 and t in label]
            if hits:
                score += min(15 * len(hits), 30)
                reasons.append(f"domain contains '{', '.join(hits)}'")

        soup = BeautifulSoup(html, "html.parser")
        title = (soup.title.get_text(" ", strip=True) if soup.title else "").lower()
        og = soup.find("meta", attrs={"property": "og:site_name"})
        if og and og.get("content"):
            title += " " + og["content"].lower()
        text = soup.get_text(" ", strip=True)
        text_l = text.lower()
        text_compact = re.sub(r"\s+", "", text_l)

        # 2. Page title / site name
        title_hits = [t for t in tokens if len(t) >= 3 and t in title]
        if title_hits:
            score += min(10 * len(title_hits), 20)
            reasons.append("name in page title")

        # 3. UK companies must show their registered number on their website
        if company_number:
            num = company_number.lstrip("0")
            if re.search(rf"(?<!\d)0*{re.escape(num)}(?!\d)", text_compact) and len(num) >= 5:
                score += 50
                reasons.append(f"company number {company_number} shown on site")

        # 4. Legal name / location on page
        legal = re.sub(r"\s+", " ", company_name.lower()).strip()
        if legal and legal in text_l:
            score += 20
            reasons.append("full legal name on site")
        if postcode and postcode.replace(" ", "").lower() in text_compact:
            score += 15
            reasons.append(f"registered postcode {postcode} on site")
        elif town and len(town) > 3 and town.lower() in text_l:
            score += 5
            reasons.append(f"mentions {town}")
        return score, reasons

    # ------------------------------------------------------------------
    # GOOGLE PLACES (trading name, real website & main phone number)
    # ------------------------------------------------------------------

    PLACES_URL = "https://places.googleapis.com/v1/places:searchText"
    PLACES_FIELDS = (
        "places.displayName,places.websiteUri,places.nationalPhoneNumber,"
        "places.formattedAddress,places.businessStatus,"
        "places.types,places.primaryType,places.primaryTypeDisplayName"
    )

    def places_lookup(self, company_name: str, town: Optional[str],
                      vertical: Optional[str] = None) -> Optional[Dict[str, str]]:
        """Finds the firm on Google Maps. Returns {name, website, phone, address} or None.
        Only runs when GOOGLE_PLACES_API_KEY is set in Secrets (1 billable lookup per firm)."""
        self.last_places_note = None
        key = _secret_value("GOOGLE_PLACES_API_KEY")
        if not key:
            return None
        clean = " ".join(w for w in re.sub(r"[^\w&' ]", " ", company_name).split()
                         if w.upper() not in LEGAL_SUFFIX_WORDS)
        body = {
            "textQuery": f"{clean} {town or ''}".strip(),
            "regionCode": "GB",
            "languageCode": "en-GB",
            "pageSize": 5,
        }
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": key,
            "X-Goog-FieldMask": self.PLACES_FIELDS,
        }
        try:
            resp = requests.post(self.PLACES_URL, json=body, headers=headers, timeout=8)
        except requests.exceptions.RequestException as exc:
            self.last_places_note = f"Google Maps lookup failed ({exc.__class__.__name__})"
            return None
        if resp.status_code != 200:
            hint = {400: "check the request", 403: "API key not allowed. Enable Places API (New) and billing",
                    429: "quota reached"}.get(resp.status_code, "")
            self.last_places_note = f"Google Maps lookup failed ({resp.status_code}{': ' + hint if hint else ''})"
            return None

        tokens = distinctive_name_tokens(company_name)
        key_tokens = [t for t in tokens if len(t) >= 3] or tokens
        rules = SECTOR_PLACE_RULES.get(vertical or "", {})
        best, best_score = None, 0.0
        wrong_sector: List[str] = []
        for place in resp.json().get("places", []) or []:
            if place.get("businessStatus") == "CLOSED_PERMANENTLY":
                continue
            fit = sector_fit(place, rules)
            if fit is False:  # Google lists it as a different kind of business
                label = ((place.get("primaryTypeDisplayName") or {}).get("text")
                         or (place.get("primaryType") or "other business").replace("_", " "))
                wrong_sector.append(f"'{(place.get('displayName') or {}).get('text', '')}' ({label.lower()})")
                continue
            name = (place.get("displayName") or {}).get("text", "")
            words = re.sub(r"[^a-z0-9 ]", " ", name.lower().replace("&", " and ")).split()
            compact = "".join(words)
            hits = [t for t in key_tokens if t in words or (len(t) >= 4 and t in compact)]
            score = len(hits) / max(1, len(key_tokens))
            web_label = domain_label(domain_of(place.get("websiteUri", "")) or "")
            if web_label and any(len(t) >= 4 and t in web_label for t in key_tokens):
                score += 0.5
            if fit is True:
                score += 0.25  # Right kind of business: extra confidence
            if score > best_score:
                best, best_score = place, score
        if not best or best_score < 0.5:
            self.last_places_note = (
                "Google Maps: ignored " + ", ".join(wrong_sector[:2]) + " (wrong type of business)"
                if wrong_sector else "Google Maps: no listing confidently matched this company"
            )
            return None
        found = {
            "name": (best.get("displayName") or {}).get("text", ""),
            "website": best.get("websiteUri", ""),
            "phone": normalise_uk_phone(best.get("nationalPhoneNumber", "")) or "",
            "address": best.get("formattedAddress", ""),
            "types": list(best.get("types") or []) + ([best["primaryType"]] if best.get("primaryType") else []),
            "type_label": ((best.get("primaryTypeDisplayName") or {}).get("text") or ""),
        }
        self.last_places_note = f"Google Maps: matched '{found['name']}'"
        return found

    def auto_discover_website(
        self,
        company_name: str,
        location: Optional[str] = None,
        company_number: Optional[str] = None,
        postcode: Optional[str] = None,
        places_website: Optional[str] = None,
        trading_name: Optional[str] = None,
        listing_source: str = "Google Maps",
    ) -> Dict[str, Any]:
        """Finds the firm's own website. Returns url, confidence, reasons and notes."""
        places_domain = domain_of(places_website) if places_website else None
        notes: List[str] = []
        clean_name = " ".join(w for w in re.sub(r"[^\w&' ]", " ", company_name).split()
                              if w.upper() not in LEGAL_SUFFIX_WORDS)
        query = f"{clean_name} {location or ''}".strip()

        # A. Search engines (DuckDuckGo, then Bing as a fallback)
        search_urls: List[str] = []
        engines = () if places_domain else (self._search_duckduckgo, self._search_bing)  # Listed site: no need to search
        for engine in engines:
            urls, err = engine(query)
            if err:
                notes.append(err)
            search_urls.extend(urls)
            if urls:
                break

        candidates: List[str] = []
        for u in search_urls:
            d = domain_of(u)
            if d and not is_blocked_domain(d) and d not in candidates:
                candidates.append(d)
        candidates = candidates[:6]

        # B. Domain guesses (works even when search engines block us)
        guessed_only: Set[str] = set()
        for guess in guess_domains(company_name) + (guess_domains(trading_name) if trading_name else []):
            if guess not in candidates:
                candidates.append(guess)
                guessed_only.add(guess)
        # The Google Maps listing's own website goes first
        if places_domain and not is_blocked_domain(places_domain):
            candidates = [places_domain] + [c for c in candidates if c != places_domain]

        # C. Fetch & score candidates in parallel
        rejected_guesses: List[str] = []

        def check(domain: str):
            page = self._fetch_html(f"https://{domain}") or self._fetch_html(f"http://{domain}")
            if not page:
                return None
            final_url, html = page
            final_domain = domain_of(final_url) or domain
            if is_blocked_domain(final_domain):
                return None
            score, reasons = self._score_candidate(
                final_domain, html, company_name, company_number, postcode, location
            )
            if trading_name:
                t_score, t_reasons = self._score_candidate(
                    final_domain, html, trading_name, company_number, postcode, location
                )
                if t_score > score:
                    score, reasons = t_score, t_reasons
            on_listing = bool(places_domain and final_domain in (places_domain, "www." + places_domain))
            if on_listing:
                score += 35
                reasons = [f"website on the firm's {listing_source} listing"] + reasons
            elif domain in guessed_only:
                # A guessed address (e.g. elliott.com) must prove it's this firm: a matching name in the
                # web address or page title isn't enough, since big unrelated sites share common names.
                strong = ("company number", "full legal name", "registered postcode", "mentions ")
                if not any(r.startswith(strong) for r in reasons):
                    rejected_guesses.append(final_domain)
                    return None
            return final_url, final_domain, score, reasons

        results = []
        with ThreadPoolExecutor(max_workers=6) as pool:
            for res in pool.map(check, candidates):
                if res:
                    results.append(res)

        if not results:
            if places_website and places_domain and not is_blocked_domain(places_domain):
                notes.append(f"Website didn't respond to us, but it's on the firm's {listing_source} listing")
                parsed_p = urlparse(places_website if "://" in places_website else "https://" + places_website)
                return {"url": f"{parsed_p.scheme}://{parsed_p.netloc}", "confidence": "Medium",
                        "reasons": [f"website on the firm's {listing_source} listing"], "notes": notes}
            if rejected_guesses:
                notes.append("Ignored " + ", ".join(sorted(set(rejected_guesses))[:3])
                             + ": nothing on the site ties it to this company")
            else:
                notes.append("No candidate website responded")
            return {"url": None, "confidence": None, "reasons": [], "notes": notes}

        results.sort(key=lambda r: r[2], reverse=True)
        final_url, final_domain, score, reasons = results[0]
        if score < 35:
            notes.append(f"Best candidate {final_domain} scored too low to trust")
            return {"url": None, "confidence": None, "reasons": reasons, "notes": notes,
                    "rejected": final_domain}

        confidence = "High" if score >= 80 else "Medium" if score >= 55 else "Low"
        parsed = urlparse(final_url)
        return {
            "url": f"{parsed.scheme}://{parsed.netloc}",
            "confidence": confidence,
            "reasons": reasons,
            "notes": notes,
        }

    # ------------------------------------------------------------------
    # CONTACT SCRAPING (contact/about/team pages, hidden emails, clean phones)
    # ------------------------------------------------------------------

    def _find_contact_pages(self, soup: BeautifulSoup, root: str) -> List[str]:
        root_host = domain_of(root)
        ranked: List[Tuple[int, str]] = []
        for a in soup.find_all("a", href=True):
            href = urljoin(root + "/", a["href"].strip())
            if not href.startswith("http") or domain_of(href) != root_host:
                continue
            path_and_text = (urlparse(href).path + " " + a.get_text(" ", strip=True)).lower()
            for rank, hint in enumerate(CONTACT_PAGE_HINTS):
                if hint in path_and_text:
                    clean = href.split("#")[0].rstrip("/")
                    if clean != root.rstrip("/"):
                        ranked.append((rank, clean))
                    break
        seen, pages = set(), []
        for _, url in sorted(ranked):
            if url not in seen:
                seen.add(url)
                pages.append(url)
        return pages[:4]

    def scrape_contact_channels(self, base_url: str) -> Dict[str, Any]:
        empty = {"emails": [], "other_emails": [], "phones": [], "description": "",
                 "resolved_url": None, "pages_checked": []}
        if not base_url:
            return empty
        if not base_url.startswith("http"):
            base_url = f"https://{base_url}"

        home = self._fetch_html(base_url)
        if not home and base_url.startswith("https://"):
            home = self._fetch_html("http://" + base_url[len("https://"):])
        if not home:
            return {**empty, "resolved_url": base_url}

        final_url, home_html = home
        parsed = urlparse(final_url)
        root = f"{parsed.scheme}://{parsed.netloc}"
        site_domain = domain_of(root)
        home_soup = BeautifulSoup(home_html, "html.parser")

        extra_pages = self._find_contact_pages(home_soup, root)
        if not extra_pages:
            extra_pages = [urljoin(root, p) for p in ("/contact", "/contact-us", "/about", "/about-us")]

        pages_html = [(final_url, home_html)]
        with ThreadPoolExecutor(max_workers=4) as pool:
            for url, page in zip(extra_pages, pool.map(self._fetch_html, extra_pages)):
                if page:
                    pages_html.append((page[0], page[1]))

        email_hits: Dict[str, int] = {}
        phone_scores: Dict[str, int] = {}
        description = ""

        for _, html in pages_html:
            soup = BeautifulSoup(html, "html.parser")
            if not description:
                for attrs in ({"name": "description"}, {"property": "og:description"}):
                    tag = soup.find("meta", attrs=attrs)
                    if tag and tag.get("content"):
                        description = tag["content"].strip()
                        break
            for em in extract_emails(soup, html):
                email_hits[em] = email_hits.get(em, 0) + 1
            for ph, weight in extract_phones(soup, html):
                phone_scores[ph] = phone_scores.get(ph, 0) + weight

        own, freemail, other = [], [], []
        for em in email_hits:
            dom = em.split("@", 1)[1]
            if dom == site_domain or dom.endswith("." + site_domain) or site_domain.endswith("." + dom):
                own.append(em)
            elif dom in FREE_MAIL_DOMAINS:
                freemail.append(em)
            else:
                other.append(em)

        phones = sorted(phone_scores, key=lambda p: (-phone_scores[p], p))[:5]
        return {
            "emails": sorted(own) + sorted(freemail),
            "other_emails": sorted(other),
            "phones": phones,
            "description": description,
            "resolved_url": root,
            "pages_checked": [u for u, _ in pages_html],
        }

    def enrich_selected_company(
        self,
        company_number: str,
        sector_name: str,
        manual_website: Optional[str] = None,
    ) -> ScrapedLead:
        ch_data = self.get_company_details(company_number)
        company_name = ch_data.get("company_name", company_number)

        address_dict = ch_data.get("registered_office_address", {})
        address_parts = [
            address_dict.get(k)
            for k in [
                "premises",
                "address_line_1",
                "locality",
                "region",
                "postal_code",
            ]
            if address_dict.get(k)
        ]
        registered_address = (
            ", ".join(address_parts) if address_parts else None
        )
        town = address_dict.get("locality")
        postcode = address_dict.get("postal_code")

        officers = self.get_officers(company_number)
        places = self.places_lookup(company_name, town or postcode, sector_name)  # None unless a Places key is set
        trading_name = places["name"] if places and places.get("name") else None

        target_website = manual_website.strip() if manual_website else None
        discovery: Dict[str, Any] = {"confidence": "Manual", "reasons": ["entered by you"], "notes": []}
        if not target_website:
            discovery = self.auto_discover_website(
                company_name,
                location=town or postcode,
                company_number=company_number,
                postcode=postcode,
                places_website=places.get("website") if places else None,
                trading_name=trading_name,
            )
            target_website = discovery.get("url")

        site_contacts = (
            self.scrape_contact_channels(target_website)
            if target_website
            else {"emails": [], "other_emails": [], "phones": [], "description": "",
                  "resolved_url": None, "pages_checked": []}
        )
        notes = list(discovery.get("notes", []))
        if getattr(self, "last_places_note", None):
            notes.insert(0, self.last_places_note)
        phones = list(site_contacts["phones"])
        if places and places.get("phone"):  # Google's listed number is usually the main switchboard
            phones = [places["phone"]] + [p for p in phones if p != places["phone"]]
        if getattr(self, "last_officer_error", None):
            notes.append(self.last_officer_error)
        if target_website and not site_contacts.get("pages_checked"):
            notes.append("Website didn't respond when scraping contacts")

        return ScrapedLead(
            company_name=company_name,
            company_number=company_number,
            sic_codes=ch_data.get("sic_codes", []),
            sector_guess=sector_name,
            registered_address=registered_address,
            website_url=site_contacts.get("resolved_url") or target_website,
            phones_found=phones,
            emails_found=site_contacts["emails"],
            trading_name=trading_name,
            officers=officers,
            site_meta_description=site_contacts["description"],
            website_confidence=discovery.get("confidence") if target_website else None,
            website_reasons=discovery.get("reasons", []),
            discovery_notes=notes,
            other_emails=site_contacts.get("other_emails", []),
            pages_checked=site_contacts.get("pages_checked", []),
        )


# ==========================================
# FREE INTELLIGENCE: no-cost sources tried before Google Maps
#   Companies House owners (PSC) · FCA & SRA registers · OpenStreetMap · DNS email checks
# ==========================================
FREE_HEADERS = {"User-Agent": "SYComms-ProspectEngine/1.0 (+https://www.sycomms.co.uk; hello@sycomms.co.uk)"}
_FREE_CACHE: Dict[str, Any] = {}
FCA_SECTORS = {"Financial Advisers & Mortgage Brokers", "Insurance Brokers"}
SRA_SECTORS = {"Solicitors & Legal Practices"}
CQC_SECTORS = {"Care Homes & Home Care", "General Medical Clinics", "Dental Practices"}
# Where a person can double-check a firm by hand (registers without a usable free search API)
REGISTER_LINKS = {
    "Care Homes & Home Care": ("CQC register", "https://www.cqc.org.uk/search/all?query={q}"),
    "General Medical Clinics": ("CQC register", "https://www.cqc.org.uk/search/all?query={q}"),
    "Dental Practices": ("CQC register", "https://www.cqc.org.uk/search/all?query={q}"),
    "Financial Advisers & Mortgage Brokers": ("FCA register", "https://register.fca.org.uk/s/search?q={q}&type=Companies"),
    "Insurance Brokers": ("FCA register", "https://register.fca.org.uk/s/search?q={q}&type=Companies"),
    "Solicitors & Legal Practices": ("SRA register", "https://www.sra.org.uk/consumers/register/"),
    "Veterinary Practices": ("RCVS Find a Vet", "https://findavet.rcvs.org.uk/find-a-vet-practice/?filter-keyword={q}"),
}


def register_link(sector: str, company: str) -> Optional[Tuple[str, str]]:
    entry = REGISTER_LINKS.get(sector)
    if not entry:
        return None
    return entry[0], entry[1].format(q=quote_plus(friendly_company_name(company)))


def _sim(a: str, b: str) -> float:
    ta, tb = set(distinctive_name_tokens(a or "")), set(distinctive_name_tokens(b or ""))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(len(ta), len(tb))


def _free_get_json(url: str, **kwargs) -> Optional[Any]:
    try:
        resp = requests.get(url, headers={**FREE_HEADERS, **kwargs.pop("headers", {})}, timeout=kwargs.pop("timeout", 10), **kwargs)
        if resp.status_code != 200:
            return None
        return resp.json()
    except (requests.exceptions.RequestException, ValueError):
        return None


def postcode_location(postcode: str) -> Optional[Tuple[float, float]]:
    """Latitude/longitude of a UK postcode (postcodes.io, free, no key)."""
    pc = (postcode or "").replace(" ", "").upper()
    if not pc:
        return None
    key = f"pc:{pc}"
    if key not in _FREE_CACHE:
        data = _free_get_json(f"https://api.postcodes.io/postcodes/{pc}")
        res = (data or {}).get("result") or {}
        _FREE_CACHE[key] = (res["latitude"], res["longitude"]) if res.get("latitude") else None
    return _FREE_CACHE[key]


def dns_has(domain: str, rtype: str) -> Optional[bool]:
    """True/False if the domain has records of this type (Google DNS-over-HTTPS, free). None if unknown."""
    key = f"dns:{domain}:{rtype}"
    if key not in _FREE_CACHE:
        data = _free_get_json("https://dns.google/resolve", params={"name": domain, "type": rtype}, timeout=6)
        if data is None:
            _FREE_CACHE[key] = None
        elif data.get("Status") == 3:  # NXDOMAIN: the domain doesn't exist
            _FREE_CACHE[key] = False
        else:
            _FREE_CACHE[key] = any(a.get("type") in (15 if rtype == "MX" else 1, 5) for a in (data.get("Answer") or []))
    return _FREE_CACHE[key]


def email_domain_ok(email: str) -> Optional[bool]:
    """Can this address receive mail? False only when DNS says the domain has no mail server at all."""
    domain = (email or "").rsplit("@", 1)[-1].lower()
    if not domain:
        return False
    mx = dns_has(domain, "MX")
    if mx is not False:
        return mx
    return dns_has(domain, "A")  # Mail can still be delivered to the domain's A record


def filter_deliverable(emails: List[str]) -> Tuple[List[str], List[str]]:
    """(kept, dropped): drops addresses whose domain can't receive email (typos, dead domains)."""
    kept, dropped = [], []
    for e in emails:
        (dropped if email_domain_ok(e) is False else kept).append(e)
    return kept, dropped


def osm_lookup(company: str, postcode: str, trading_name: str = "") -> Optional[Dict[str, Any]]:
    """The business on OpenStreetMap near its postcode (Overpass API, free, no key)."""
    loc = postcode_location(postcode)
    tokens = [t for t in distinctive_name_tokens(trading_name or company) if len(t) >= 4] or \
             distinctive_name_tokens(trading_name or company)
    if not loc or not tokens:
        return None
    token = re.escape(max(tokens, key=len))
    query = (f'[out:json][timeout:12];nwr(around:3000,{loc[0]},{loc[1]})["name"~"{token}",i];out tags 20;')
    key = f"osm:{query}"
    if key not in _FREE_CACHE:
        try:
            resp = requests.post("https://overpass-api.de/api/interpreter", data={"data": query},
                                 headers=FREE_HEADERS, timeout=15)
            _FREE_CACHE[key] = resp.json().get("elements", []) if resp.status_code == 200 else None
        except (requests.exceptions.RequestException, ValueError):
            _FREE_CACHE[key] = None
    elements = _FREE_CACHE[key]
    if not elements:
        return None
    best, best_score = None, 0.0
    for el in elements:
        tags = el.get("tags") or {}
        score = max(_sim(company, tags.get("name", "")), _sim(trading_name, tags.get("name", "")) if trading_name else 0)
        if score > best_score:
            best, best_score = tags, score
    if not best or best_score < 0.5:
        return None
    site = best.get("website") or best.get("contact:website") or best.get("url") or ""
    phone = best.get("phone") or best.get("contact:phone") or ""
    email = best.get("email") or best.get("contact:email") or ""
    if not (site or phone or email):
        return None
    return {"name": best.get("name", ""), "website": site, "phone": normalise_uk_phone(phone.split(";")[0]) or "",
            "email": clean_email(email.split(";")[0]) if email else None, "source": "OpenStreetMap"}


def _pick(d: Dict[str, Any], *words: str) -> str:
    """First non-empty value whose key contains any of the words (register APIs vary their field names)."""
    for k, v in (d or {}).items():
        if any(w in k.lower() for w in words) and isinstance(v, (str, int)) and str(v).strip():
            return str(v).strip()
    return ""


def fca_lookup(company: str, postcode: str) -> Optional[Dict[str, Any]]:
    """FCA Financial Services Register (free key: FCA_API_EMAIL + FCA_API_KEY in Secrets)."""
    email, key = _secret_value("FCA_API_EMAIL"), _secret_value("FCA_API_KEY")
    if not (email and key):
        return None
    hdr = {"X-Auth-Email": email, "X-Auth-Key": key, "Content-Type": "application/json"}
    base = "https://register.fca.org.uk/services/V0.1"
    data = _free_get_json(f"{base}/Search", params={"q": friendly_company_name(company), "type": "firm"}, headers=hdr)
    rows = (data or {}).get("Data") or []
    ranked = sorted(
        [r for r in rows if "authorised" in _pick(r, "status").lower() or not _pick(r, "status")],
        key=lambda r: -_sim(company, _pick(r, "name")))
    for r in ranked[:3]:
        if _sim(company, _pick(r, "name")) < 0.6:
            break
        frn = _pick(r, "reference number", "frn")
        addr = _free_get_json(f"{base}/Firm/{frn}/Address", headers=hdr) if frn else None
        offices = (addr or {}).get("Data") or []
        pc = (postcode or "").replace(" ", "").upper()
        office = next((o for o in offices if pc and _pick(o, "postcode").replace(" ", "").upper() == pc), None) \
            or (offices[0] if offices else {})
        site, phone = _pick(office, "website"), _pick(office, "phone")
        if site or phone:
            return {"name": _pick(r, "name"), "website": site, "phone": normalise_uk_phone(phone) or phone,
                    "email": None, "source": f"FCA register (FRN {frn})"}
    return None


@st.cache_resource(ttl=86400, show_spinner="Downloading the SRA register (once a day)…")
def sra_register() -> List[Dict[str, Any]]:
    """Every SRA-regulated firm with its offices (free key: SRA_API_KEY in Secrets). Cached for a day."""
    key = _secret_value("SRA_API_KEY")
    if not key:
        return []
    try:
        resp = requests.get("https://sra-prod-apim.azure-api.net/datashare/api/V1/organisation/GetAll",
                            headers={"Ocp-Apim-Subscription-Key": key, **FREE_HEADERS}, timeout=90)
        body = resp.json() if resp.status_code == 200 else {}
    except (requests.exceptions.RequestException, ValueError):
        body = {}
    orgs = body.get("Organisations") or body.get("organisations") or (body if isinstance(body, list) else [])
    return [o for o in orgs if isinstance(o, dict)]


def sra_lookup(company: str, postcode: str, register: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not register:
        return None
    pc = (postcode or "").replace(" ", "").upper()
    best, best_score, best_office = None, 0.0, {}
    for org in register:
        name = _pick(org, "practicename", "name")
        score = _sim(company, name)
        if score < 0.6:
            continue
        offices = org.get("Offices") or org.get("offices") or []
        office = next((o for o in offices if pc and _pick(o, "postcode").replace(" ", "").upper() == pc), None)
        if office:
            score += 0.3
        if score > best_score:
            best, best_score, best_office = org, score, office or (offices[0] if offices else {})
    if not best:
        return None
    site, phone, email = _pick(best_office, "website"), _pick(best_office, "phone"), _pick(best_office, "email")
    if not (site or phone or email):
        return None
    return {"name": _pick(best, "practicename", "name"), "website": site, "phone": normalise_uk_phone(phone) or phone,
            "email": clean_email(email) if email else None, "source": f"SRA register (SRA {_pick(best, 'sranumber')})"}


def free_intel(company: str, postcode: str, sector: str, trading_name: str = "",
               sra_data: Optional[List[Dict[str, Any]]] = None) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Tries the free sources in order: the sector's register, then OpenStreetMap. Returns (found, notes)."""
    notes: List[str] = []
    found = None
    if sector in FCA_SECTORS and _secret_value("FCA_API_KEY"):
        found = fca_lookup(company, postcode)
        notes.append(f"FCA register: matched '{found['name']}'" if found else "FCA register: no confident match")
    elif sector in SRA_SECTORS and sra_data:
        found = sra_lookup(company, postcode, sra_data)
        notes.append(f"SRA register: matched '{found['name']}'" if found else "SRA register: no confident match")
    if not found:
        found = osm_lookup(company, postcode, trading_name)
        if found:
            notes.append(f"OpenStreetMap: matched '{found['name']}'")
    if found and found.get("website") and not found["website"].startswith("http"):
        found["website"] = "https://" + found["website"]
    return found, notes


def psc_owner_names(ch_api_key: str, company_number: str) -> List[str]:
    """Active individual owners (People with Significant Control) from Companies House, as 'forename surname'."""
    if not ch_api_key or not company_number:
        return []
    try:
        resp = requests.get(
            f"https://api.company-information.service.gov.uk/company/{company_number}/persons-with-significant-control",
            auth=(ch_api_key, ""), timeout=10)
        items = resp.json().get("items", []) if resp.status_code == 200 else []
    except (requests.exceptions.RequestException, ValueError):
        return []
    out = []
    for it in items:
        if it.get("ceased_on") or "individual" not in (it.get("kind") or ""):
            continue
        ne = it.get("name_elements") or {}
        name = " ".join(x for x in [ne.get("forename"), ne.get("surname")] if x) or it.get("name", "")
        if name:
            out.append(name.lower())
    return out


def mark_owners(officers: List[Any], owners: List[str]) -> List[Any]:
    """Flags directors who are also owners, so the pitch goes to the person who signs things off."""
    if not owners:
        return officers
    for o in officers:
        disp = display_officer_name(o.name).lower().split()
        if disp and any(disp[0] in own.split() and disp[-1] in own.split() for own in owners):
            o.is_owner = True
            if "owner" not in (o.role or "").lower():
                o.role = f"{o.role} & owner"
    return officers


# ==========================================
# 3. PITCH SYNTHESIZER & PDF BUILDER
# ==========================================


def sanitize_pdf_text(text: str) -> str:
    """Replaces Unicode bullets, smart quotes, and dashes with Latin-1 equivalents for FPDF."""
    if not text:
        return ""
    replacements = {
        "\u2022": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\u00a0": " ",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "—": "-",
        "–": "-",
        "•": "-",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", errors="replace").decode("latin-1")


# Companies House officer_role values, best decision-maker first.
# Secretaries and all "corporate-*" roles (companies, not people) are excluded.
DECISION_MAKER_ROLES = [
    "director",
    "llp-designated-member",
    "llp-member",
    "managing-officer",
    "member",
]

ROLE_LABELS = {
    "director": "Director",
    "llp-designated-member": "Designated Member (LLP)",
    "llp-member": "Member (LLP)",
    "managing-officer": "Managing Officer",
    "member": "Member",
    "secretary": "Company Secretary",
    "nominee-director": "Nominee Director",
}

NAME_TITLES = {"mr", "mrs", "ms", "miss", "dr", "sir", "dame", "prof", "professor", "lord", "lady", "rev"}


def format_role(raw_role: str) -> str:
    raw_role = (raw_role or "").strip().lower()
    return ROLE_LABELS.get(raw_role, raw_role.replace("-", " ").title() or "Officer")


def first_name_from_officer(raw_name: str) -> Optional[str]:
    """Companies House lists people as 'SURNAME, Forename Middle'.
    Returns the forename, e.g. 'BYWATER, Paul James' -> 'Paul'."""
    if not raw_name:
        return None
    if "," in raw_name:
        forenames = raw_name.split(",", 1)[1]
    else:
        forenames = raw_name  # Rare 'Paul BYWATER' style: first word is the forename
    for token in forenames.replace(".", " ").split():
        clean = re.sub(r"[^A-Za-z'\-]", "", token)
        if clean and clean.lower() not in NAME_TITLES and len(clean) > 1:
            return "-".join(p[:1].upper() + p[1:].lower() for p in clean.split("-"))
    return None


def pick_decision_maker(officers: List["OfficerInfo"]) -> Optional["OfficerInfo"]:
    """Chooses the most senior active person (directors first, longest-serving first)."""
    for wanted in DECISION_MAKER_ROLES:
        matches = [o for o in officers if o.raw_role == wanted]
        if matches:
            return sorted(matches, key=lambda o: (not getattr(o, "is_owner", False), o.appointed_on or "9999"))[0]
    return None


GENERIC_EMAIL_PREFIXES = {
    "info", "information", "enquiries", "enquiry", "enq", "sales", "lettings", "letting",
    "rentals", "lets", "office", "admin", "administration", "contact", "contactus",
    "mail", "post", "reception", "frontdesk", "support", "help", "hello", "hi", "team",
    "accounts", "account", "finance", "billing", "invoices", "payments", "bookings",
    "booking", "appointments", "appts", "careers", "jobs", "recruitment", "hr",
    "marketing", "newsletter", "news", "press", "media", "privacy", "dpo", "data",
    "gdpr", "complaints", "feedback", "service", "services", "customerservice",
    "customerservices", "general", "manager", "management", "partners", "property",
    "properties", "valuations", "valuation", "maintenance", "repairs", "lettingsteam",
    "salesteam", "dental", "dentist", "surgery", "practice", "practicemanager",
    "clinic", "patients", "patient", "law", "legal", "conveyancing", "probate",
    "family", "tax", "payroll", "bookkeeping", "audit", "web", "webmaster", "website",
    "it", "tech", "office1", "branch", "new", "newbusiness", "referrals", "clients",
}


def first_name_from_email(email: str) -> Optional[str]:
    """'david.mann@x.co.uk' -> 'David'. Returns None for inboxes like info@ or accounts@."""
    prefix = email.split("@", 1)[0].lower()
    compact = re.sub(r"[^a-z]", "", prefix)
    if not compact or compact in GENERIC_EMAIL_PREFIXES:
        return None
    first = re.split(r"[._\-]", prefix)[0]
    first = re.sub(r"[^a-z]", "", first)
    # Must look like a first name: letters only, 3-12 chars, not a generic word
    if 3 <= len(first) <= 12 and first not in GENERIC_EMAIL_PREFIXES and first.isalpha():
        # 'dmann' style (initial + surname) can't be trusted as a first name
        has_separator = any(sep in prefix for sep in "._-")
        if not has_separator:
            if len(first) > 8:
                return None
            # Two leading consonants that rarely start a first name = initial + surname ('dmann', 'pbywater')
            vowels = set("aeiouy")
            ok_clusters = {"br", "ch", "cl", "cr", "dr", "fl", "fr", "gl", "gr", "kr",
                           "ph", "pr", "sc", "sh", "st", "th", "tr", "bl", "chr", "sk"}
            if first[0] not in vowels and first[1] not in vowels and first[:2] not in ok_clusters:
                return None
        return first.capitalize()
    return None


def pick_primary_email(lead: "ScrapedLead", first_name: Optional[str] = None) -> Optional[str]:
    """The best single email for the dossier: the contact's own inbox, else the main inbox."""
    if getattr(lead, "contact_email", None):
        return lead.contact_email
    if not lead.emails_found:
        return None
    if first_name:
        for em in lead.emails_found:
            if em.split("@", 1)[0].lower().startswith(first_name.lower()):
                return em
    for preferred in ("info", "enquiries", "hello", "contact", "office", "reception"):
        for em in lead.emails_found:
            if em.split("@", 1)[0].lower() == preferred:
                return em
    return lead.emails_found[0]


def infer_contact_name_and_role(
    lead: ScrapedLead, vertical_key: str
) -> Tuple[str, str]:
    """Smart contact resolver: extracts personal names from officers or email prefixes."""
    vert_cfg = VERTICAL_PRESETS.get(
        vertical_key, VERTICAL_PRESETS["Estate & Lettings Agents"]
    )

    # 0. A contact a person has confirmed (e.g. via LinkedIn) always wins
    manual = (getattr(lead, "contact_name", None) or "").strip()
    if manual:
        first = re.sub(r"[^A-Za-z'\-]", "", manual.split()[0]) if manual.split() else ""
        if first:
            return first[:1].upper() + first[1:], (getattr(lead, "contact_role", None) or "Confirmed contact")

    # 1. Primary Officer match — only real people in decision-making roles
    officer = pick_decision_maker(lead.officers)
    if officer:
        first_name = first_name_from_officer(officer.name)
        if first_name:
            return first_name, officer.role

    # 2. Email Prefix Extraction (e.g. sarah@firm.co.uk or david.mann@firm.co.uk -> Sarah / David)
    for em in lead.emails_found:
        name_candidate = first_name_from_email(em)
        if name_candidate:
            return name_candidate, f"Direct Contact ({em})"

    # 3. Fallback to vertical-specific role
    return vert_cfg["fallback_greeting"], "Team / Branch Management"


# ------------------------------------------------------------------
# SY Communications brand & sector copy (email + overview PDF)
# ------------------------------------------------------------------

SENDER_COMPANY = "SY Communications"
BRAND_WORD1, BRAND_WORD2, BRAND_TAGLINE = "SY", "Communications", ""
BRAND_OVERRIDE: Dict[str, Any] = {}
SENDER_DEFAULTS = {
    "name": "",
    "title": "Business Solutions Consultant",
    "phone": "01743 667419",
    "email": "hello@sycomms.co.uk",
    "website": "www.sycomms.co.uk",
    "address": "Suite C, Jupiter House, Shrewsbury SY2 6LG",
}
BRAND_PURPLE = (31, 20, 80)       # #1f1450
BRAND_PURPLE_2 = (45, 31, 110)    # #2d1f6e
BRAND_TEAL = (0, 181, 163)        # #00b5a3
SWITCHOVER_LINE = (
    "With BT's analogue phone network switching off by January 2027, it's a good moment to"
    " move to a system that actually works with your software."
)

# Per-sector copy. Keys match VERTICAL_PRESETS.
SECTOR_COPY: Dict[str, Dict[str, Any]] = {
    "Estate & Lettings Agents": {
        "sector_plural": "estate and lettings agents",
        "subject": "Stop missing applicant calls at {company}",
        "pain": "Most agencies still ask who's calling, then search {crms} while the caller waits. And calls missed during viewings often go to the agent down the road.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which system you use and how many staff take calls, and I'll send an indicative quote.",
        "challenges": [
            ("Calls missed during viewings", "Applicants who can't get through rarely leave a message; they ring the next agent."),
            ("No caller context", "Staff answer blind, then search the CRM while the landlord or tenant waits."),
            ("No record of what was agreed", "Call notes live in people's heads, not on the property or tenancy file."),
        ],
        "outcomes": [
            ("Screen-pop on every call", "The landlord, vendor or applicant record opens the moment the phone rings."),
            ("Click-to-dial from your CRM", "Call straight from the property, applicant or tenancy record. No retyping numbers."),
            ("Calls logged automatically", "Every call, duration and recording saved against the right record for compliance and disputes."),
            ("Missed-call recovery", "Missed calls are flagged instantly with the caller's record, so no lead goes cold."),
        ],
    },
    "Dental Practices": {
        "sector_plural": "dental practices",
        "subject": "Fewer missed patient calls at {company}",
        "pain": "Reception gets swamped at 8.30am, patients who can't get through don't always call back, and staff search {crms} on every call.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which system you use and how many handsets you have, and I'll send a no-obligation quote.",
        "challenges": [
            ("Morning call peaks", "Reception is overwhelmed at opening and patients give up or go elsewhere."),
            ("Lost recalls and bookings", "Missed calls mean missed appointments and gaps in the diary."),
            ("Searching while the patient waits", "Staff look up records manually on every call."),
        ],
        "outcomes": [
            ("Patient screen-pop", "The patient's record appears on the reception screen as the phone rings."),
            ("Call queueing & callbacks", "Smart queues and messages manage the morning rush without losing callers."),
            ("Missed-call follow-up", "Every missed call is flagged so reception can ring back and protect recalls."),
            ("Compliant call recording", "Recordings stored securely and linked to the patient record."),
        ],
    },
    "Solicitors & Legal Practices": {
        "sector_plural": "law firms",
        "subject": "Calls logged straight to the matter at {company}",
        "pain": "Fee earners are rarely at their desk, clients expect to reach the right person first time, and phone time often never reaches the matter in {crms}.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which system you run and roughly how many users, and I'll send an indicative quote.",
        "challenges": [
            ("Fee earners away from the desk", "Calls bounce around the office or go to voicemail."),
            ("Unrecorded billable time", "Phone time isn't captured against the matter, so it's never billed."),
            ("Multiple offices, multiple systems", "Branches that can't transfer calls between each other easily."),
        ],
        "outcomes": [
            ("Dial from the matter", "Click-to-call from the client or matter record in your case management system."),
            ("Softphone anywhere", "Fee earners take calls on laptop or mobile securely, on the firm's number."),
            ("Duration & recordings on file", "Call time and recordings logged against the matter for billing and compliance."),
            ("One system, every office", "Reception, fee earners and branches on one platform with simple transfers."),
        ],
    },
    "Accountants & Auditors": {
        "sector_plural": "accountancy practices",
        "subject": "Client calls logged automatically at {company}",
        "pain": "Around deadlines the phones don't stop, clients expect you to know who they are, and call time rarely gets captured in {crms}.",
        "cta": "Worth a quick 15-minute demo? Or just reply with your team size and practice software, and I'll send an indicative quote.",
        "challenges": [
            ("Deadline call surges", "January and year-end bring call spikes the team can't keep up with."),
            ("Unbilled advice time", "Quick calls add up but rarely make it onto a timesheet."),
            ("Hybrid teams", "Staff split between home and office struggle to transfer calls smoothly."),
        ],
        "outcomes": [
            ("Client identified on arrival", "The client's details pop up before you say hello."),
            ("Automatic call logging", "Calls logged against the client record, with duration for time tracking."),
            ("Desk to laptop in one tap", "Seamless transfers between desk phones and softphones for hybrid staff."),
            ("Lower fixed costs", "Line rental and call costs consolidated onto one cloud platform."),
        ],
    },
    "General Medical Clinics": {
        "sector_plural": "clinics",
        "subject": "Shorter phone queues for patients at {company}",
        "pain": "Peak-hour queues put pressure on the front desk, and staff often have to search {crms} before they can help.",
        "cta": "Worth a quick 15-minute demo? Or just reply with how many lines or handsets you run, and I'll send a no-obligation overview.",
        "challenges": [
            ("Peak-hour queues", "The phones spike at opening and patients abandon the call."),
            ("Triage without context", "Staff answer without the patient's details in front of them."),
            ("Sensitive conversations", "Calls need to be recorded and stored securely."),
        ],
        "outcomes": [
            ("Patient screen-pop", "The patient's record appears as the call arrives to speed up triage."),
            ("Queueing & callbacks", "Patients hear their queue position or get a callback instead of an engaged tone."),
            ("Secure call recording", "Encrypted recordings stored against the patient record."),
            ("Easy internal transfers", "Direct routes between reception, clinicians and admin."),
        ],
    },
    "General Business": {
        "sector_plural": "businesses",
        "subject": "A smarter phone system for {company}",
        "pain": "Most businesses we speak to are juggling old lines, missed calls and staff who can't take calls away from the desk, while customer details sit in a separate system.",
        "cta": "Worth a quick 15-minute chat? Or just reply with roughly how many people take calls, and I'll send an indicative quote.",
        "challenges": [
            ("Missed calls", "Callers who can't get through rarely leave a message, so opportunities slip away."),
            ("Tied to the desk", "Staff can't take or transfer calls properly when they're out or working from home."),
            ("Old lines ending", "Analogue and ISDN lines are being switched off, so change is coming anyway."),
        ],
        "outcomes": [
            ("One number, any device", "Take calls on desk phones, laptops and mobiles from your business number."),
            ("Know who's calling", "Customer details pop up from your CRM or Microsoft 365 before you answer."),
            ("Never miss a call", "Queues, voicemail-to-email and missed-call alerts keep every caller looked after."),
            ("Simple monthly cost", "Licences, calls and support in one clear monthly price."),
        ],
    },
}

# ---- Extra sectors (added Oct 2026) ----
NEW_PRESETS = {
    "Recruitment Agencies": {
        "sic_codes": ["78100", "78200", "78300"],
        "description": "Employment placement & temporary staffing agencies",
        "search_hint": "Recruitment",
        "crms": ["Bullhorn", "Vincere", "Firefish", "Mercury"],
        "primary_hook": "ATS / CRM Integration (Bullhorn / Vincere / Firefish)",
        "fallback_greeting": "Recruitment Team",
        "pitch_bullets": [
            "Candidate and client records pop up the moment they call",
            "Click-to-dial from your ATS, with every call logged automatically",
            "Call recording for compliance, coaching and disputes",
            "Call stats per consultant, ready for your KPI boards",
        ],
        "default_cta": "Let me know which ATS you use and how many consultants you have, and I'll send an indicative quote.",
    },
    "Financial Advisers & Mortgage Brokers": {
        "sic_codes": ["66190"],
        "description": "Financial advice, mortgage & wealth management activities",
        "search_hint": "Financial",
        "crms": ["Intelliflo", "Iress Xplan", "Mortgage Brain", "Salesforce"],
        "primary_hook": "Back-office Integration (Intelliflo / Xplan) & FCA-ready recording",
        "fallback_greeting": "Advice Team",
        "pitch_bullets": [
            "Secure call recording to support FCA record-keeping",
            "Client record screen-pop from your back-office system",
            "Click-to-dial and automatic call logging against the client file",
            "Calls routed to the right adviser, wherever they're working",
        ],
        "default_cta": "Let me know which back-office system you use and how many advisers you have, and I'll send an indicative quote.",
    },
    "Insurance Brokers": {
        "sic_codes": ["66220"],
        "description": "Activities of insurance agents & brokers",
        "search_hint": "Insurance",
        "crms": ["Acturis", "Applied Epic", "OpenGI", "SSP"],
        "primary_hook": "Broking Platform Integration (Acturis / Applied Epic / OpenGI)",
        "fallback_greeting": "Broking Team",
        "pitch_bullets": [
            "Policyholder record pops up before you answer",
            "Recorded calls stored for compliance and claims disputes",
            "Renewal and claims calls queued to the right team",
            "Missed calls flagged so renewals don't slip away",
        ],
        "default_cta": "Let me know which broking platform you use and roughly how many staff take calls, and I'll send a quote.",
    },
    "Car Dealers & Garages": {
        "sic_codes": ["45111", "45112", "45200"],
        "description": "Motor vehicle sales, servicing & repair",
        "search_hint": "Motors",
        "crms": ["Keyloop", "Pinewood", "MAM Autowork", "GarageHive"],
        "primary_hook": "DMS Integration (Keyloop / Pinewood / MAM)",
        "fallback_greeting": "Sales & Service Team",
        "pitch_bullets": [
            "Customer and vehicle record on screen as the phone rings",
            "Sales, service and parts calls routed to the right desk",
            "Missed-call alerts so no sales enquiry goes cold",
            "Call recording to settle disputes and coach the team",
        ],
        "default_cta": "Let me know which DMS you use and how many handsets you run, and I'll send an indicative quote.",
    },
    "Veterinary Practices": {
        "sic_codes": ["75000"],
        "description": "Veterinary activities",
        "search_hint": "Vets",
        "crms": ["RxWorks", "Provet Cloud", "Robovet", "VetIT"],
        "primary_hook": "Practice System Integration (RxWorks / Provet / Robovet)",
        "fallback_greeting": "Practice Team",
        "pitch_bullets": [
            "Client and pet record pops up the moment they call",
            "Smart queues for the morning rush and emergency calls",
            "Out-of-hours routing to your on-call vet or partner service",
            "Missed calls flagged so every booking is followed up",
        ],
        "default_cta": "Let me know which practice system you use and how many handsets you have, and I'll send a no-obligation quote.",
    },
    "Opticians": {
        "sic_codes": ["47782"],
        "description": "Retail sale by opticians",
        "search_hint": "Opticians",
        "crms": ["Optix", "Ocuco Acuitas", "Opticabase", "Optisoft"],
        "primary_hook": "Practice System Integration (Optix / Acuitas / Opticabase)",
        "fallback_greeting": "Practice Team",
        "pitch_bullets": [
            "Patient record on screen before you answer",
            "Recall and appointment calls queued, not lost",
            "Missed calls flagged so bookings are always returned",
            "One number across branches, routed to whoever's free",
        ],
        "default_cta": "Let me know which practice system you use and how many branches you have, and I'll send an indicative quote.",
    },
    "Property & Block Management": {
        "sic_codes": ["68320"],
        "description": "Management of real estate on a fee or contract basis",
        "search_hint": "Property Management",
        "crms": ["Qube", "Fixflo", "PropertyFile", "Arthur Online"],
        "primary_hook": "Property System Integration (Qube / Fixflo / Arthur)",
        "fallback_greeting": "Property Management Team",
        "pitch_bullets": [
            "Resident, landlord or block record pops up on every call",
            "Out-of-hours and emergency repair calls routed correctly",
            "Every call logged against the property for an audit trail",
            "Peak-time queues so residents aren't left on hold",
        ],
        "default_cta": "Let me know which system you manage your portfolio in and how many staff take calls, and I'll send a quote.",
    },
    "Hotels & Hospitality": {
        "sic_codes": ["55100", "56101", "56302"],
        "description": "Hotels, restaurants, pubs & bars",
        "search_hint": "Hotel",
        "crms": ["Guestline", "Mews", "ResDiary", "OpenTable"],
        "primary_hook": "Booking System Integration (Guestline / Mews / ResDiary)",
        "fallback_greeting": "Reservations Team",
        "pitch_bullets": [
            "Guest booking details on screen as the phone rings",
            "Reservation calls answered even when the team is busy",
            "Room-to-reception and kitchen extensions that just work",
            "Missed booking calls flagged so revenue isn't lost",
        ],
        "default_cta": "Let me know which booking system you use and how many handsets you need, and I'll send an indicative quote.",
    },
    "Care Homes & Home Care": {
        "sic_codes": ["87100", "87300", "88100"],
        "description": "Residential care, nursing homes & domiciliary care",
        "search_hint": "Care",
        "crms": ["Person Centred Software", "Birdie", "CareDocs", "Access Care Planning"],
        "primary_hook": "Care System Integration & Reliable Family Contact",
        "fallback_greeting": "Care Team",
        "pitch_bullets": [
            "Families reach the right person first time, day or night",
            "Calls routed to carers' mobiles when they're on the floor",
            "Recorded calls for safeguarding and complaints",
            "Reliable lines ahead of the January 2027 analogue switch-off",
        ],
        "default_cta": "Let me know how many sites and handsets you run, and I'll send a no-obligation quote.",
    },
    "Trades & Building Services": {
        "sic_codes": ["43220", "43210"],
        "description": "Plumbing, heating & electrical installation",
        "search_hint": "Heating",
        "crms": ["simPRO", "Commusoft", "Joblogic", "ServiceM8"],
        "primary_hook": "Job Management Integration (simPRO / Commusoft / Joblogic)",
        "fallback_greeting": "Office Team",
        "pitch_bullets": [
            "Customer and job history on screen as they call",
            "Calls follow engineers to their mobiles on site",
            "Every missed call flagged, because a missed call is a missed job",
            "Call recording to settle quote and booking disputes",
        ],
        "default_cta": "Let me know which job management system you use and how many engineers and office staff you have, and I'll send a quote.",
    },
    "Contact Centres & Customer Service": {
        "sic_codes": ["82200"],
        "description": "Activities of call centres",
        "search_hint": "Contact Centre",
        "crms": ["Salesforce", "Zendesk", "Freshdesk", "HubSpot"],
        "primary_hook": "Contact Centre Platform (queues, wallboards, CRM integration)",
        "fallback_greeting": "Operations Team",
        "pitch_bullets": [
            "Live wallboards and real-time queue stats",
            "Skills-based routing to the right agent first time",
            "Call recording and quality scoring with Call Scope",
            "Screen-pop and logging into Salesforce, Zendesk or HubSpot",
        ],
        "default_cta": "Let me know how many agents you run and which CRM you use, and I'll send an indicative quote.",
    },
}

NEW_COPY = {
    "Recruitment Agencies": {
        "sector_plural": "recruitment agencies",
        "subject": "Every candidate call logged in your ATS, {company}",
        "pain": "Consultants live on the phone, but calls rarely make it into {crms}, and a missed call from a candidate or client often goes to a competitor.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which ATS you use and how many consultants you have, and I'll send an indicative quote.",
        "challenges": [
            ("Calls missing from the ATS", "Consultants forget to log calls, so the record is never complete."),
            ("Missed candidate calls", "Candidates who can't get through accept the next agency's offer."),
            ("No view of activity", "Managers can't see call volumes per consultant without chasing spreadsheets."),
        ],
        "outcomes": [
            ("Screen-pop from your ATS", "The candidate or client record opens the moment the phone rings."),
            ("Automatic call logging", "Every call, duration and recording saved against the right record."),
            ("Consultant call stats", "Live call activity per consultant for KPIs and coaching."),
            ("Missed-call recovery", "Missed calls flagged instantly so no placement slips away."),
        ],
    },
    "Financial Advisers & Mortgage Brokers": {
        "sector_plural": "financial advisers and mortgage brokers",
        "subject": "FCA-ready call recording for {company}",
        "pain": "Advisers move between the office, home and client meetings, calls need to be recorded for compliance, and client notes still end up typed into {crms} by hand.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which back-office system you use and how many advisers you have, and I'll send an indicative quote.",
        "challenges": [
            ("Recording obligations", "Calls need to be recorded and easy to find when compliance asks."),
            ("Advisers on the move", "Clients struggle to reach the right adviser away from the office."),
            ("Manual file notes", "Call details are retyped into the back-office system after the fact."),
        ],
        "outcomes": [
            ("Secure call recording", "Every call recorded, stored securely and easy to retrieve."),
            ("Client screen-pop", "The client file opens from your back-office system as the phone rings."),
            ("Calls on any device", "Advisers take calls on the business number from desk, laptop or mobile."),
            ("Automatic call logging", "Calls saved against the client record, ready for reviews."),
        ],
    },
    "Insurance Brokers": {
        "sector_plural": "insurance brokers",
        "subject": "Faster renewals and claims calls at {company}",
        "pain": "Renewal season brings call peaks, claims callers are often stressed, and staff still search {crms} while the client waits.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which broking platform you use and how many staff take calls, and I'll send a quote.",
        "challenges": [
            ("Renewal peaks", "Clients who can't get through at renewal time shop around."),
            ("Searching while clients wait", "Staff look up policies manually on every call."),
            ("Evidence for disputes", "Without recordings, it's your word against theirs."),
        ],
        "outcomes": [
            ("Policyholder screen-pop", "The client and policy record opens as the phone rings."),
            ("Renewal & claims routing", "Calls go straight to the right team, with queues for busy times."),
            ("Compliant call recording", "Recordings stored securely and linked to the client."),
            ("Missed-call follow-up", "Every missed call is flagged so renewals aren't lost."),
        ],
    },
    "Car Dealers & Garages": {
        "sector_plural": "car dealers and garages",
        "subject": "No more missed sales calls at {company}",
        "pain": "Sales, service and parts calls all land on the same lines, enquiries get missed when the team is with customers, and nobody can see the caller's history in {crms}.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which DMS you use and how many handsets you run, and I'll send an indicative quote.",
        "challenges": [
            ("Missed sales enquiries", "A buyer who can't get through rings the next dealer on the list."),
            ("Calls to the wrong desk", "Service and parts calls bounce around before reaching the right person."),
            ("No caller history", "Staff can't see the customer's vehicle or last visit when they answer."),
        ],
        "outcomes": [
            ("Customer & vehicle screen-pop", "Their record from your DMS appears as the phone rings."),
            ("Department routing", "Sales, service and parts calls reach the right team first time."),
            ("Missed-call alerts", "Every missed enquiry is flagged for a quick call back."),
            ("Call recording", "Settle disputes and coach the team with recorded calls."),
        ],
    },
    "Veterinary Practices": {
        "sector_plural": "veterinary practices",
        "subject": "Fewer missed client calls at {company}",
        "pain": "Mornings are a scramble, urgent calls need to reach a vet fast, and reception searches {crms} on every call.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which practice system you use and how many handsets you have, and I'll send a no-obligation quote.",
        "challenges": [
            ("Morning call peaks", "Clients wait on hold or give up while reception is busy."),
            ("Urgent calls", "Emergencies need to reach the right person immediately."),
            ("Searching while the client waits", "Staff look up client and pet records on every call."),
        ],
        "outcomes": [
            ("Client & pet screen-pop", "The record appears on screen as the phone rings."),
            ("Smart queues & priority routing", "Urgent calls jump the queue and reach a vet quickly."),
            ("Out-of-hours routing", "Calls go to your on-call vet or partner service automatically."),
            ("Missed-call follow-up", "Every missed call is flagged so bookings are returned."),
        ],
    },
    "Opticians": {
        "sector_plural": "opticians",
        "subject": "Every recall call answered at {company}",
        "pain": "Recall and appointment calls come in while staff are with patients, missed calls rarely leave a message, and records sit in {crms} rather than on screen.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which practice system you use and how many branches you have, and I'll send an indicative quote.",
        "challenges": [
            ("Calls while staff are with patients", "The phone rings out during testing and dispensing."),
            ("Lost recall bookings", "Patients who can't get through put their eye test off."),
            ("Multi-branch juggling", "Calls don't reach the branch or colleague who's free."),
        ],
        "outcomes": [
            ("Patient screen-pop", "The patient record appears as the phone rings."),
            ("Call queueing", "Callers hold briefly instead of ringing out."),
            ("Missed-call follow-up", "Every missed call is flagged so bookings are returned."),
            ("One number, every branch", "Calls routed to whichever branch or colleague is free."),
        ],
    },
    "Property & Block Management": {
        "sector_plural": "property and block managers",
        "subject": "Every resident call logged at {company}",
        "pain": "Residents call about repairs at all hours, landlords expect quick answers, and call details rarely reach {crms}.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which system you manage your portfolio in and how many staff take calls, and I'll send a quote.",
        "challenges": [
            ("Out-of-hours emergencies", "Urgent repair calls need to reach someone, whatever the time."),
            ("No audit trail", "Disputes are hard to settle without a record of who said what."),
            ("Answering blind", "Staff search for the block or resident while the caller waits."),
        ],
        "outcomes": [
            ("Resident & property screen-pop", "The block, unit or landlord record appears as the phone rings."),
            ("Emergency routing", "Out-of-hours calls go straight to the on-call team."),
            ("Calls logged to the property", "Every call and recording saved for a clear audit trail."),
            ("Queues for busy periods", "Residents hold briefly instead of ringing out."),
        ],
    },
    "Hotels & Hospitality": {
        "sector_plural": "hotels and hospitality businesses",
        "subject": "Never miss a booking call at {company}",
        "pain": "Reservation calls come in while the team is busy with guests, missed calls are lost bookings, and guest details sit in {crms} rather than on screen.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which booking system you use and how many handsets you need, and I'll send an indicative quote.",
        "challenges": [
            ("Missed reservation calls", "Guests who can't get through book somewhere else."),
            ("Busy front desk", "Reception juggles guests in person and on the phone."),
            ("Outdated room phones", "Old internal systems are costly and unreliable."),
        ],
        "outcomes": [
            ("Guest screen-pop", "Booking details appear as the phone rings."),
            ("Overflow & queueing", "Busy calls overflow to another team instead of ringing out."),
            ("Modern extensions", "Reception, rooms, kitchen and office on one simple system."),
            ("Missed-call alerts", "Every missed booking call is flagged for a call back."),
        ],
    },
    "Care Homes & Home Care": {
        "sector_plural": "care providers",
        "subject": "Families reach the right carer at {company}",
        "pain": "Families want reassurance, carers are rarely near a desk phone, and many homes still rely on lines affected by the analogue switch-off.",
        "cta": "Worth a quick 15-minute demo? Or just reply with how many sites and handsets you run, and I'll send a no-obligation quote.",
        "challenges": [
            ("Calls ringing out", "Carers are with residents, so the phone goes unanswered."),
            ("Night and weekend cover", "Calls need to reach whoever is on shift."),
            ("Analogue lines", "Alarms and lines need to be ready for the January 2027 switch-off."),
        ],
        "outcomes": [
            ("Calls on carers' mobiles", "The care line rings on mobiles or cordless handsets around the home."),
            ("Shift-based routing", "Calls follow your rota, day and night."),
            ("Call recording", "Recordings support safeguarding and complaint handling."),
            ("Future-proof lines", "Digital phones ready for the analogue switch-off."),
        ],
    },
    "Trades & Building Services": {
        "sector_plural": "trade and building services firms",
        "subject": "A missed call is a missed job, {company}",
        "pain": "Engineers are on site, the office is stretched, and customers who can't get through call the next firm on Google. Job details stay locked in {crms}.",
        "cta": "Worth a quick 15-minute demo? Or just reply with which job management system you use and how many engineers and office staff you have, and I'll send a quote.",
        "challenges": [
            ("Missed new-job calls", "Customers ring the next firm if nobody answers."),
            ("Engineers away from the office", "Calls can't reach the right person on site."),
            ("No job history to hand", "The office searches for the customer while they wait."),
        ],
        "outcomes": [
            ("Customer & job screen-pop", "Their history from your job system appears as the phone rings."),
            ("Calls on engineers' mobiles", "The business number follows the team on site."),
            ("Missed-call alerts", "Every missed call is flagged so no job is lost."),
            ("Call recording", "Settle quote and booking disputes with recorded calls."),
        ],
    },
    "Contact Centres & Customer Service": {
        "sector_plural": "contact centres",
        "subject": "Live queue insight for {company}",
        "pain": "Queues build without warning, supervisors can't see who's free, and agents switch between the phone and {crms} on every call.",
        "cta": "Worth a quick 15-minute demo? Or just reply with how many agents you run and which CRM you use, and I'll send an indicative quote.",
        "challenges": [
            ("Queues you can't see", "Supervisors only find out about waits when customers complain."),
            ("Calls to the wrong agent", "Callers are transferred around before they reach the right skill."),
            ("Quality checks by hand", "Listening back and scoring calls takes hours."),
        ],
        "outcomes": [
            ("Live wallboards", "Calls waiting, wait times and agent status in real time."),
            ("Skills-based routing", "Callers reach the right agent first time."),
            ("Call Scope quality scoring", "Recordings, analytics and QC in one place."),
            ("CRM screen-pop", "Customer records open automatically, with every call logged."),
        ],
    },
}

NEW_PLACE_RULES = {
    "Recruitment Agencies": {"types": {"employment_agency"},
                             "words": ("recruitment", "recruit", "staffing", "personnel", "resourcing", "talent", "careers")},
    "Financial Advisers & Mortgage Brokers": {"types": {"finance"},
                                              "words": ("financial", "wealth", "mortgage", "mortgages", "advisers", "advisors", "ifa", "planning", "finance")},
    "Insurance Brokers": {"types": {"insurance_agency"}, "words": ("insurance", "brokers", "broker", "insure")},
    "Car Dealers & Garages": {"types": {"car_dealer", "car_repair"},
                              "words": ("motors", "motor", "garage", "autos", "auto", "cars", "car", "vehicle", "vehicles", "tyres", "mot")},
    "Veterinary Practices": {"types": {"veterinary_care"}, "words": ("vet", "vets", "veterinary", "animal", "pet")},
    "Opticians": {"types": {"optician"}, "words": ("optician", "opticians", "eyecare", "optometrist", "optometrists", "eyewear", "vision", "eye")},
    "Property & Block Management": {"types": {"real_estate_agency"},
                                    "words": ("property", "properties", "management", "block", "estates", "residential", "lettings")},
    "Hotels & Hospitality": {"types": {"lodging", "hotel", "restaurant", "bar", "pub"},
                             "words": ("hotel", "inn", "restaurant", "bar", "kitchen", "lodge", "arms", "tavern", "bistro")},
    "Care Homes & Home Care": {"types": {"nursing_home"},
                               "words": ("care", "nursing", "healthcare", "residential", "homecare", "living", "carers")},
    "Trades & Building Services": {"types": {"plumber", "electrician", "general_contractor"},
                                   "words": ("plumbing", "heating", "electrical", "electrics", "gas", "building", "services", "installations", "boilers")},
    "Contact Centres & Customer Service": {"types": set(),
                                           "words": ("contact", "centre", "call", "customer", "service", "communications", "telemarketing", "support")},
}

# Lead Revival: words that point a CRM lead at each sector pitch
NEW_KEYWORDS = {
    "Recruitment Agencies": ("recruit", "staffing", "personnel", "resourcing", "employment agency"),
    "Financial Advisers & Mortgage Brokers": ("financial advi", "wealth", "mortgage", "ifa ", "financial planning"),
    "Insurance Brokers": ("insurance",),
    "Car Dealers & Garages": ("motors", "garage", "car sales", "autos", "vehicle", "tyres", "automotive"),
    "Veterinary Practices": ("veterinar", " vets", "vet group", "animal hospital"),
    "Opticians": ("optician", "optometr", "eyecare", "eye care"),
    "Property & Block Management": ("block management", "property management", "residential management"),
    "Hotels & Hospitality": ("hotel", "restaurant", "hospitality", " inn", "tavern"),
    "Care Homes & Home Care": ("care home", "nursing home", "home care", "homecare", "domiciliary", "care services"),
    "Trades & Building Services": ("plumbing", "heating", "electrical", "electrician", "gas services", "boiler"),
    "Contact Centres & Customer Service": ("contact centre", "call centre", "telemarketing", "customer service"),
}

NEW_PRESETS["Nurseries & Childcare"] = {
    "sic_codes": ["88910", "85100"],
    "description": "Child day-care activities & pre-primary education",
    "search_hint": "Nursery",
    "crms": ["Famly", "Blossom", "Connect Childcare", "Parenta"],
    "primary_hook": "Parent calls answered and logged, even when every member of staff is with the children",
    "fallback_greeting": "Nursery Team",
    "pitch_bullets": [
        "Parent and enquiry calls answered, even at drop-off and pick-up",
        "Missed calls flagged so no family looking for a place is lost",
        "Call recording for safeguarding and complaints",
        "CCTV, Wi-Fi and phones from one local team",
    ],
    "default_cta": "Let me know how many rooms and staff you have, and I'll send an indicative quote.",
}
NEW_COPY["Nurseries & Childcare"] = {
    "sector_plural": "nurseries and childcare settings",
    "subject": "Never miss a parent's call at {company}",
    "pain": "Staff are with the children, not by the phone, so parent calls and new enquiries go unanswered, and families looking for a place ring the next setting.",
    "cta": "Worth a quick 15-minute demo? Or just reply with how many rooms and staff you have, and I'll send an indicative quote.",
    "challenges": [
        ("Busy drop-off and pick-up", "The phone rings when every member of staff is with a child or a parent."),
        ("Lost enquiries", "Families looking for a place ring the next nursery if nobody answers."),
        ("Safeguarding records", "Calls about a child need a clear, dependable record."),
    ],
    "outcomes": [
        ("Every parent call answered", "Calls ring the right rooms or the office, and overflow is handled."),
        ("Missed-call recovery", "Missed calls flagged instantly, so no enquiry slips away."),
        ("Call recording", "Recordings for safeguarding, complaints and training."),
        ("One local team", "Phones, Wi-Fi and CCTV looked after together."),
    ],
}
NEW_PLACE_RULES["Nurseries & Childcare"] = {
    "types": {"preschool", "child_care_agency"},
    "words": ("nursery", "nurseries", "pre-school", "preschool", "childcare", "day care", "montessori", "kindergarten"),
}
VERTICAL_PRESETS.update(NEW_PRESETS)
SECTOR_PLACE_RULES.update(NEW_PLACE_RULES)
SECTOR_COPY.update(NEW_COPY)
VERTICAL_PRESETS["General Business"] = VERTICAL_PRESETS.pop("General Business")  # Keep it last

EVERYTHING_WE_DO = [
    "Cloud phone systems & softphones",
    "Desk, DECT & headset hardware",
    "Business broadband & connectivity",
    "Business mobiles",
    "Networking & Wi-Fi",
    "CCTV, security & access control",
]


def friendly_company_name(legal_name: str) -> str:
    """'HART NEW HOMES (WALSALL) LIMITED' -> 'Hart New Homes (Walsall)'."""
    name = re.sub(r"\b(LIMITED|LTD\.?|PLC|LLP|L\.L\.P\.)\s*$", "", legal_name.strip(), flags=re.I).strip(" ,.")
    if name.isupper():
        name = " ".join(
            w if (w in {"&", "UK"} or (len(w) <= 3 and not any(c in "AEIOU" for c in w) and w.isalpha()))
            else w.title()
            for w in name.split()
        )
    return name.replace(" And ", " and ").replace(" Of ", " of ").replace(" The ", " the ")


def lead_display_name(lead: "ScrapedLead") -> str:
    """The name the firm actually trades under (Google Maps) if known, else a tidied legal name."""
    trading = (getattr(lead, "trading_name", None) or "").strip()
    if trading and len(trading) <= 60:
        return trading
    return friendly_company_name(lead.company_name)


def looks_like_company_name(name: str) -> bool:
    """True if someone typed the company (e.g. 'SYComms', 'SY Comms') where their own name goes."""
    flat = re.sub(r"[^a-z]", "", (name or "").lower())
    return bool(flat) and (flat.startswith("sycom") or flat in ("sy", "sycommunications", "sycomms", "sycoms")
                           or "communications" in flat)


def _early_secret(key: str, default: str) -> str:
    try:
        return str(st.secrets.get(key, default) or default)
    except Exception:
        return default


# ---------- Campaigns: pick one in the sidebar. Each has its own email, PDF, Zoho tag and sent log. ----------
CAMPAIGNS: Dict[str, Dict[str, Any]] = {
    "telecoms": {
        "label": "📞 Telecoms pitch",
        "short": "pitch",
        "tag": "",
        "log_secret": "GITHUB_CRM_LOG_PATH", "log_file": "crm_sent_log.json", "log_local": ".crm_sent_log.json",
        "hero": "Bring untouched CRM leads back to life: fill the gaps, find the decision-maker,"
                " then send a personalised pitch and one-page overview.",
        "pdf_prefix": "SY_Communications",
    },
    "cctv": {
        "label": "📹 CCTV security notice",
        "short": "CCTV security notice",
        "tag": _early_secret("CCTV_TAG", "CCTV Security Notice"),
        "log_secret": "GITHUB_CRM_CCTV_LOG_PATH", "log_file": "crm_cctv_sent_log.json",
        "log_local": ".crm_cctv_sent_log.json",
        "hero": "CCTV security notice: let leads know about the Hikvision camera vulnerability (CVE-2021-36260),"
                " how to protect their system, and how we can help with CCTV, broadband, networking and phones.",
        "pdf_prefix": "SY_Communications_CCTV_security",
    },
    "broadband": {
        "label": "🌐 Second broadband offer",
        "short": "second broadband offer",
        "tag": _early_secret("BB_OFFER_TAG", "Second Line Offer"),
        "log_secret": "GITHUB_CRM_BB_LOG_PATH", "log_file": "crm_bb_offer_sent_log.json",
        "log_local": ".crm_bb_offer_sent_log.json",
        "hero": "Second broadband offer: 25% off a second line plus a free business-grade, fraud-monitored router,"
                " so leads can keep their CCTV and most important systems on a separate network.",
        "pdf_prefix": "SY_Communications_second_broadband_offer",
    },
    "combo": {
        "label": "🛡 CCTV notice + broadband offer",
        "short": "CCTV notice + broadband offer",
        "tag": _early_secret("COMBO_TAG", "CCTV + Second Line Offer"),
        "log_secret": "GITHUB_CRM_COMBO_LOG_PATH", "log_file": "crm_cctv_bb_sent_log.json",
        "log_local": ".crm_cctv_bb_sent_log.json",
        "hero": "CCTV security notice and second broadband offer in one email: the Hikvision issue, how we put it"
                " right, and 25% off a second line with a free router.",
        "pdf_prefix": "SY_Communications_CCTV_and_broadband",
    },
    "nursery": {
        "label": "🧸 Nursery CCTV",
        "short": "nursery CCTV offer",
        "tag": _early_secret("NURSERY_TAG", "Nursery CCTV"),
        "log_secret": "GITHUB_CRM_NURSERY_LOG_PATH", "log_file": "crm_nursery_cctv_sent_log.json",
        "log_local": ".crm_nursery_cctv_sent_log.json",
        "hero": "Nursery CCTV: a simple, clear CCTV offer for nurseries and early years settings, set up in line"
                " with the new government guidance, with a free site survey.",
        "pdf_prefix": "SY_Communications_nursery_CCTV",
    },
}
# 💻 IT support: a general pitch for every lead (no matching needed), sent as SY Comms with a one-page overview
CAMPAIGNS["it"] = {
    "label": "💻 IT support pitch",
    "short": "IT support pitch",
    "tag": _early_secret("IT_TAG", "IT Support Pitch"),
    "log_secret": "GITHUB_CRM_IT_LOG_PATH", "log_file": "crm_it_support_sent_log.json",
    "log_local": ".crm_it_support_sent_log.json",
    "hero": "IT support pitch: Microsoft 365, helpdesk support, cyber security and networks, from the same team that"
            " looks after phones and broadband. Offers a 15-minute call, with a one-page overview attached.",
    "pdf_prefix": "SY_Communications_IT_support",
    "custom": True, "it_pitch": True, "name": "IT support", "emoji": "💻",
    "subject": "{company}: IT support from the team behind your phones and broadband",
    "intro": "As well as phones, broadband and CCTV, we look after IT for local businesses.",
    "why_title": "One team for your IT and comms",
    "why_text": ("Most small businesses juggle a phone provider, a broadband provider and an IT company, and when"
                 " something stops working each one points at the other. We look after all of it, so there's one"
                 " number to call and one team that gets it fixed."),
    "list1_intro": "What we look after:",
    "list1": ["Microsoft 365: email, Teams & licences", "Helpdesk support, remote & on site",
              "Cyber security & backups", "Office networks & Wi-Fi"],
    "list2_intro": "What you get:",
    "list2": ["One number for IT, phones & broadband", "Quick, friendly help",
              "Security set up properly", "Plain English, no jargon"],
    "cta_question": "Would a quick 15-minute call be useful, to see where we could take some IT hassle off your plate?",
    "cta_rest": "Just reply with a good time and we'll give you a ring.",
    "button": "Book a 15-minute call",
    "talking_point": "IT support pitch: Microsoft 365, helpdesk, cyber security, networks & Wi-Fi. Offer a 15-minute call.",
    "lead_words": [], "ch_sector": "", "source_title": "",
    "pdf_title": "IT support for your business",
    "pdf_points_intro": "Sound familiar?",
    "pdf_points": [
        {"title": "Waiting for help", "text": "Staff stuck while an IT problem waits days for someone to look at it."},
        {"title": "Too many suppliers", "text": "Phones, broadband and IT with different firms, each blaming the other."},
        {"title": "Security worries", "text": "Not sure your backups, passwords and devices are as safe as they should be."},
    ],
    "attach_line": "I've attached a one-page overview of our IT support.",
}
CALLSCOPE_BRAND = {
    "company": "Call Scope", "word1": "Call", "word2": "Scope",
    "tagline": "Call recording, AI scoring &amp; CRM integration",
    "email": "hello@callscope.co.uk", "website": "callscope.co.uk", "phone": "", "address": "",
    "domain": "callscope.co.uk",
    "primary": (11, 21, 48), "primary2": (22, 34, 74), "accent": (121, 113, 234),  # Call Scope logo purple
}
# One block per CRM. The two-pager PDF lives in assets/crm/ (made with the Call Scope two-pager template).
CRM_CAMPAIGNS: Dict[str, Dict[str, Any]] = {
    "dragon2000": {
        "crm": "Dragon 2000", "emoji": "🐉", "sector": "car dealers and garages",
        "match_words": ["dragon 2000", "dragon2000", "dragon dms", "dragondms", "dragon2000 ltd"],
        "pdf_file": "assets/crm/Call_Scope_for_Dragon_2000.pdf",
        "intro": "We work with car dealers and garages that run on Dragon 2000.",
        "why_text": ("Call Scope integrates with Dragon 2000. Every sales and service call is recorded, assessed by AI and"
                     " written onto the right customer record automatically, so nothing said on the phone gets lost."),
        "list1": ["Caller's record pops up on screen", "Every call recorded & transcribed",
                  "AI quality scores & summaries", "Notes & follow-ups logged for you"],
        "list2": ["Sales: no lost enquiries", "Service: every booking on record", "Managers: coaching scores",
                  "Owners: a full call history"],
    },
    "street": {
        "crm": "Street", "emoji": "🏡", "sector": "estate and lettings agents",
        # "Street" is an everyday word, so it only counts as an exact match in the CRM field (see exact_words)
        "match_words": ["street.co.uk", "street crm", "street systems", "street (crm)", "street estate agency software"],
        "exact_words": ["street", "street crm", "street.co.uk"],
        "pdf_file": "assets/crm/Call_Scope_for_Street.pdf",
        "intro": "We work with estate and lettings agents that run on Street.",
        "why_text": ("Call Scope integrates with Street. Every applicant, vendor and landlord call is recorded, assessed by"
                     " AI and written onto the right record automatically, so nothing said on the phone gets lost."),
        "list1": ["Caller's record pops up on screen", "Every call recorded & transcribed",
                  "AI quality scores & summaries", "Notes & follow-ups logged for you"],
        "list2": ["Negotiators: no lost applicants", "Valuations: every enquiry on record",
                  "Managers: coaching scores", "Owners: a full call history"],
    },
}


def _estate_crm(crm: str, words: List[str], exact: Optional[List[str]] = None, why: str = "") -> Dict[str, Any]:
    """An estate & lettings CRM campaign, worded like the Street one."""
    slug = crm.replace(" ", "_")
    return {
        "crm": crm, "emoji": "🏠", "sector": "estate and lettings agents",
        "match_words": words, "exact_words": exact or [],
        "pdf_file": f"assets/crm/Call_Scope_for_{slug}.pdf",
        "intro": f"We work with estate and lettings agents that run on {crm}.",
        "why_text": why or (f"Call Scope integrates with {crm}. Every applicant, vendor and landlord call is recorded,"
                            " assessed by AI and written onto the right record automatically, so nothing said on the"
                            " phone gets lost."),
        "list1": ["Caller's record pops up on screen", "Every call recorded & transcribed",
                  "AI quality scores & summaries", "Notes & follow-ups logged for you"],
        "list2": ["Negotiators: no lost applicants", "Valuations: every enquiry on record",
                  "Managers: coaching scores", "Owners: a full call history"],
    }


CRM_CAMPAIGNS.update({
    # "Alto" is an everyday word: only an exact CRM-field value, or a clearly Alto-specific phrase, counts
    "alto": _estate_crm("Alto", ["alto software", "altosoftware", "alto crm", "zoopla alto"],
                        exact=["alto", "alto software", "alto crm"]),
    "reapit": _estate_crm("Reapit", ["reapit", "agencycloud", "agency cloud (reapit)"]),
    "apex27": _estate_crm("Apex27", ["apex27", "apex 27"],
                          why=("Call Scope integrates with Apex27 and adds AI to every call: each one is assessed,"
                               " summarised and written onto the right record automatically, so nothing said on the"
                               " phone gets lost.")),
    "dezrez": _estate_crm("Dezrez", ["dezrez", "dez rez"]),
    "expertagent": _estate_crm("Expert Agent", ["expert agent", "expertagent"]),
})



_PRO_SECTORS = {
    "accountants": {"emoji": "📊", "sector": "accountancy practices",
                    "intro": "We work with accountancy practices that run on {crm}.",
                    "why": ("Call Scope integrates with {crm}. Every client and new-enquiry call is recorded, assessed by"
                            " AI and written onto the right client record automatically, so nothing said on the phone"
                            " gets lost."),
                    "list2": ["Accountants: every client call on record", "New business: no lost enquiries",
                              "Partners: coaching scores", "The practice: a full call history"]},
    "law": {"emoji": "⚖️", "sector": "law firms",
            "intro": "We work with law firms that run on {crm}.",
            "why": ("Call Scope integrates with {crm}. Every client and new-enquiry call is recorded, assessed by AI"
                    " and written onto the right client and matter automatically, with a summary ready to use as an"
                    " attendance note."),
            "list2": ["Fee earners: attendance notes drafted", "Intake: no lost enquiries",
                      "Partners: coaching scores", "Compliance: a full call history"]},
}


def _pro_crm(sector: str, crm: str, words: List[str], exact: Optional[List[str]] = None) -> Dict[str, Any]:
    """An accountancy-practice or law-firm CRM campaign."""
    s = _PRO_SECTORS[sector]
    return {
        "crm": crm, "emoji": s["emoji"], "sector": s["sector"],
        "match_words": words, "exact_words": exact or [],
        "pdf_file": f"assets/crm/Call_Scope_for_{crm.replace(' ', '_')}.pdf",
        "intro": s["intro"].format(crm=crm), "why_text": s["why"].format(crm=crm),
        "list1": ["Caller's record pops up on screen", "Every call recorded & transcribed",
                  "AI quality scores & summaries", "Notes & follow-ups logged for you"],
        "list2": s["list2"],
    }


CRM_CAMPAIGNS.update({
    # Accountancy practices. Everyday words (Pixie, Nomi, Engager) only count as an exact CRM-field value.
    "karbon": _pro_crm("accountants", "Karbon", ["karbon", "karbonhq", "karbon hq"]),
    "taxdome": _pro_crm("accountants", "TaxDome", ["taxdome", "tax dome"]),
    "engager": _pro_crm("accountants", "Engager", ["engager.app", "engager app"], exact=["engager", "engager.app"]),
    "pixie": _pro_crm("accountants", "Pixie", ["usepixie", "pixie practice", "pixie crm"], exact=["pixie"]),
    "brightmanager": _pro_crm("accountants", "BrightManager", ["brightmanager", "bright manager"]),
    "nomi": _pro_crm("accountants", "Nomi", ["nomi.co.uk", "nomi crm"], exact=["nomi"]),
    # Law firms. "Clio" is also a car, so only Clio-specific phrases or an exact CRM-field value count.
    "clio": _pro_crm("law", "Clio", ["clio grow", "clio manage", "clio.com", "clio crm"],
                     exact=["clio", "clio grow", "clio manage"]),
    "lawmatics": _pro_crm("law", "Lawmatics", ["lawmatics"]),
    "mycase": _pro_crm("law", "MyCase", ["mycase"]),
    "hubspot": _pro_crm("law", "HubSpot", ["hubspot", "hub spot"]),
    "zoho": _pro_crm("law", "Zoho CRM", ["zoho crm", "zoho bigin", "bigin"], exact=["zoho", "zoho crm", "bigin"]),
})

def _crm_campaign_entry(key: str, c: Dict[str, Any]) -> Dict[str, Any]:
    crm = c["crm"]
    return {
        "label": f"{c['emoji']} Call Scope × {crm}", "short": f"Call Scope for {crm}",
        "tag": f"Call Scope {crm}"[:25],
        "log_secret": f"GITHUB_CRM_CALLSCOPE_{key.upper()}_LOG_PATH", "log_file": f"crm_callscope_{key}_sent_log.json",
        "log_local": f".crm_callscope_{key}_sent_log.json",
        "hero": f"Call Scope for {crm}: introduce Call Scope's {crm} integration to {c['sector']} whose data says they"
                f" use {crm}. Sent as Call Scope, with the two-page overview attached.",
        "pdf_prefix": f"Call_Scope_for_{crm.replace(' ', '_')}",
        "custom": True, "crm_key": key, "brand": CALLSCOPE_BRAND, "name": f"Call Scope × {crm}", "emoji": c["emoji"],
        "subject": f"{{company}}: every call recorded and logged in {crm}",
        "intro": c["intro"], "why_title": f"Built for {crm}", "why_text": c["why_text"],
        "list1_intro": "What your team gets:", "list1": c["list1"],
        "list2_intro": "For every team:", "list2": c["list2"],
        "cta_question": f"Would a 15-minute demo on your own {crm} system help?",
        "cta_rest": "Just reply with a good time and we'll set it up.",
        "button": "Book my 15-minute demo",
        "talking_point": f"Uses {crm}: Call Scope integrates with it. Offer a 15-minute demo on their own system.",
        "lead_words": c["match_words"], "exact_words": c.get("exact_words", []), "ch_sector": "", "crm_match": True,
        "pdf_file": c["pdf_file"], "source_title": "",
        "attach_line": f"I've attached a two-page overview of how Call Scope works with {crm}.",
    }


for _k, _c in CRM_CAMPAIGNS.items():
    CAMPAIGNS[f"crm_{_k}"] = _crm_campaign_entry(_k, _c)
SECURITY_CAMPAIGNS = ("cctv", "broadband", "combo", "nursery", "it")
CAMPAIGN_HINTS = {
    "cctv": "📹 Emails explain the Hikvision CCTV issue and offer a free security check.",
    "broadband": "🌐 Emails offer 25% off a second broadband line and a free fraud-monitored router."
                 " Tick 'Only leads sent the CCTV notice' below to send it as a follow-up.",
    "combo": "🛡 One email: the CCTV notice plus the second broadband offer, with a two-page PDF.",
    "it": "💻 A general IT support pitch (Microsoft 365, helpdesk, cyber security, networks) for any lead, offering a"
          " 15-minute call, with a one-page overview. Goes to every loaded lead, within the daily limit.",
    **{f"crm_{k}": (f"{c['emoji']} Sent as Call Scope to leads whose data says they use {c['crm']}, with the"
                    " two-page overview attached. 'Only matching leads' is on below.") for k, c in CRM_CAMPAIGNS.items()},
    "nursery": "🧸 A simple CCTV offer for nurseries, in line with the new early years guidance, with a free site"
               " survey. 'Only nurseries & childcare' is on below.",
}


def is_security() -> bool:
    k = str(st.session_state.get("w_campaign") or "")
    return k in SECURITY_CAMPAIGNS or k.startswith(("x_", "crm_"))


_CAMPAIGN_OVERRIDE: Dict[str, Any] = {}  # Set while previewing a News radar draft


def active_custom() -> Dict[str, Any]:
    """The News radar campaign in use (or being previewed), else {}."""
    if _CAMPAIGN_OVERRIDE:
        return _CAMPAIGN_OVERRIDE
    c = campaign()
    return c if c.get("custom") else {}
if "w_campaign" not in st.session_state:  # Bookmarkable: ?campaign=cctv
    st.session_state["w_campaign"] = st.query_params.get("campaign") if st.query_params.get("campaign") in CAMPAIGNS else "telecoms"


def campaign_key() -> str:
    k = st.session_state.get("w_campaign")
    return k if k in CAMPAIGNS else "telecoms"


def campaign() -> Dict[str, Any]:
    return CAMPAIGNS[campaign_key()]


CCTV_CVE = "CVE-2021-36260"
CCTV_ALERT_LINE = (
    f"A critical flaw ({CCTV_CVE}) lets attackers take control of unpatched cameras and recorders over the"
    " internet, without a password. It's still being actively exploited."
)
CCTV_FIX_INTRO = "The good news is that it's straightforward for us to put right for you:"
CCTV_FIXES = [
    "Free check of your CCTV system",
    "Cameras and recorder fully secured",
    "Your network locked down",
    "Ongoing support from one local team",
]
CCTV_PARTNER_INTRO = "One partner for your whole setup:"
CCTV_SERVICES = [
    "CCTV & security",
    "Business broadband & second lines",
    "Network security & firewalls",
    "Hosted phone systems",
]
CCTV_CTA = ("Can we book a free 15-minute CCTV security check? Just reply with a good time to call and we'll take it"
            " from there.")


def build_cctv_pitch(lead: "ScrapedLead", vertical_key: str, include_attachment_line: bool = True) -> str:
    config = VERTICAL_PRESETS.get(vertical_key, VERTICAL_PRESETS["General Business"])
    sender = get_sender()
    first_name, _ = infer_contact_name_and_role(lead, vertical_key)
    greeting_name = first_name if first_name != config["fallback_greeting"] else "there"
    who = f"I'm {sender['name']} from {SENDER_COMPANY}" if sender.get("name") else f"It's {SENDER_COMPANY} here"
    parts = [
        f"Hi {greeting_name},",
        f"{who}. We're contacting local businesses about a security issue affecting many Hikvision CCTV cameras"
        " and recorders, including some sold under other brand names.",
        CCTV_ALERT_LINE,
        CCTV_FIX_INTRO,
        "\n".join(f"- {x}" for x in CCTV_FIXES),
        CCTV_PARTNER_INTRO,
        "\n".join(f"- {x}" for x in CCTV_SERVICES),
    ]
    if include_attachment_line:
        parts.append("I've attached a one-page summary.")
    parts.append(CCTV_CTA)
    parts.append(build_signature(sender))
    parts.append("P.S. If this isn't relevant, just reply \"no thanks\" and I won't get in touch again.")
    return "\n\n".join(parts)


BB_WHY_LINE = ("With the recent security concerns over CCTV, keeping your business data separate has never been more"
               " important.")
BB_OFFER_INTRO = "That's why we're offering new customers:"
BB_COMBO_OFFER_INTRO = "And to keep your business data separate, we're offering new customers:"
BB_OFFER = [
    "25% off the monthly price of a second broadband line",
    "A free business-grade, fraud-monitored router",
]
BB_BENEFITS_INTRO = "Peace of mind, built in:"
BB_BENEFITS = [
    "CCTV and smart devices on their own line",
    "Business data and payments kept separate",
    "A second connection to fall back on",
    "One local team for broadband, network and phones",
]
BB_CTA = ("Shall we have a quick 10-minute chat about your second line? Just reply with a good time to call and we'll"
          " take it from there.")
COMBO_CTA = ("Can we book a free 15-minute CCTV security check? Just reply with a good time to call and we'll take you"
             " through your second-line offer too.")
OFFER_LIST_INTROS = (BB_OFFER_INTRO.lower(), BB_COMBO_OFFER_INTRO.lower())


NURSERY_CHANGE_LINE = (
    "The Department for Education has published new guidance for early years settings that use CCTV, and is"
    " funding a national pilot from 2027. CCTV isn't compulsory, but many settings are reviewing what they have,"
    " or planning ahead."
)
NURSERY_PACKAGE_INTRO = "Our nursery CCTV package, kept simple:"
NURSERY_PACKAGE = [
    "Free site survey and advice",
    "Cameras placed to avoid blind spots",
    "Never in toilet or nappy-changing areas",
    "Clear footage, stored securely for a set period",
]
NURSERY_RIGHT_INTRO = "Set up the right way:"
NURSERY_RIGHT = [
    "Signage & privacy information",
    "Secure, restricted viewing",
    "Installed & supported locally",
    "A clear, fixed-price quote",
]
NURSERY_CTA = ("Would a free, no-obligation site survey help? Just reply with a good time to call and we'll take it"
               " from there.")
NURSERY_WORDS = ("nursery", "nurseries", "childcare", "child care", "pre-school", "preschool", "pre school",
                 "day care", "daycare", "day nursery", "kindergarten", "montessori", "early years", "playgroup",
                 "play group", "creche", "crèche", "childminder", "out of school", "after school club",
                 "holiday club", "little ones", "tots")


def is_nursery_lead(rec: Dict[str, Any]) -> bool:
    if rec.get("_sector") == "Nurseries & Childcare":
        return True
    text = " ".join(str(rec.get(k) or "") for k in ("Company", "Industry", "Description", "Lead_Source",
                                                     "Website")).lower()
    for ff in ("garden nursery", "plant nursery", "plant nurseries", "tree nursery", "nursery stock",
               "garden centre", "horticultur"):
        if ff in text:
            return False
    return any(re.search(r"(?<![a-z])" + re.escape(w), text) for w in NURSERY_WORDS)


def build_nursery_pitch(lead: "ScrapedLead", vertical_key: str, include_attachment_line: bool = True) -> str:
    greeting_name, who = _greeting_and_who(lead, vertical_key)
    parts = [
        f"Hi {greeting_name},",
        f"{who}. We help nurseries and early years settings like {lead_display_name(lead)} with simple, well-run CCTV.",
        NURSERY_CHANGE_LINE,
        NURSERY_PACKAGE_INTRO,
        "\n".join(f"- {x}" for x in NURSERY_PACKAGE),
        NURSERY_RIGHT_INTRO,
        "\n".join(f"- {x}" for x in NURSERY_RIGHT),
    ]
    if include_attachment_line:
        parts.append("I've attached a one-page summary.")
    parts += [NURSERY_CTA, build_signature(get_sender()),
              "P.S. If this isn't relevant, just reply \"no thanks\" and I won't get in touch again."]
    return "\n\n".join(parts)


_NOT_CRM_FIELDS = {"Street", "City", "State", "Zip_Code", "Country", "Email", "Website", "Phone", "Mobile",
                   "First_Name", "Last_Name", "Created_Time", "Modified_Time", "Last_Activity_Time", "id"}


def lead_matches_words(rec: Dict[str, Any], words: List[str]) -> bool:
    """True if the lead's company name, industry or description mentions any of these words.
    For a CRM campaign: the field holding the lead's CRM (if chosen), otherwise any non-address field."""
    if campaign().get("crm_match"):
        fld = get_tag_settings().get("crm_field") or ""
        keys = [fld] if fld else [k for k in rec if not str(k).startswith("_") and k not in _NOT_CRM_FIELDS]
        text = " ".join(str(rec.get(k) or "") for k in keys).lower()
        text = text.replace("-", " ")
        if fld and str(rec.get(fld) or "").strip().lower() in [w.lower() for w in campaign().get("exact_words") or []]:
            return True
    else:
        text = " ".join(str(rec.get(k) or "") for k in ("Company", "Industry", "Description", "Lead_Source")).lower()
    # CRM names must match as whole words ("nomi" is not "nominal"); other campaigns also match word starts ("nurser")
    end = r"(?![a-z])" if campaign().get("crm_match") else ""
    return any(re.search(r"(?<![a-z])" + re.escape(w.strip().lower()) + end, text) for w in words if w.strip())


def _custom_text(c: Dict[str, Any], key: str, company: str = "") -> str:
    return str(c.get(key) or "").replace("{company}", company).strip()


def build_custom_pitch(lead: "ScrapedLead", vertical_key: str, include_attachment_line: bool = True,
                       c: Optional[Dict[str, Any]] = None) -> str:
    """A campaign made on the News radar: same house style as the CCTV and broadband emails."""
    c = c or active_custom()
    greeting_name, who = _greeting_and_who(lead, vertical_key)
    company = lead_display_name(lead)
    parts = [f"Hi {greeting_name},", f"{who}. {_custom_text(c, 'intro', company)}", _custom_text(c, "why_text")]
    for intro_key, list_key in (("list1_intro", "list1"), ("list2_intro", "list2")):
        items = [str(x).replace("{company}", company).strip() for x in (c.get(list_key) or []) if str(x).strip()]
        if items:
            parts.append(_custom_text(c, intro_key))
            parts.append("\n".join(f"- {x}" for x in items))
    if include_attachment_line:
        parts.append(c.get("attach_line") or "I've attached a one-page summary.")
    parts.append(f"{_custom_text(c, 'cta_question', company)} {_custom_text(c, 'cta_rest', company)}".strip())
    parts += [build_signature(get_sender()),
              "P.S. If this isn't relevant, just reply \"no thanks\" and I won't get in touch again."]
    return "\n\n".join(p for p in parts if p.strip())


def create_custom_pdf(lead: Optional[ScrapedLead], c: Optional[Dict[str, Any]] = None) -> bytes:
    """One page for a News radar campaign, laid out like the CCTV and nursery summaries."""
    c = c or active_custom()
    T = sanitize_pdf_text
    purple, teal = BRAND_PURPLE, BRAND_TEAL
    grey, light = (95, 100, 120), (244, 243, 250)
    L, CW, gap = 14, 182, 4
    cw3, cw2, cw4 = (CW - 2 * gap) / 3, (CW - gap) / 2, (CW - 3 * gap) / 4
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(14, 14, 14)
    pdf.add_page()
    _sy_pdf_header(pdf, (c.get("pdf_title") or c.get("name") or "")[:60], lead)

    def lines_needed(text: str, w: float, size: float, bold: bool = False) -> int:
        pdf.set_font("Helvetica", "B" if bold else "", size)
        try:
            return max(1, len(pdf.multi_cell(w, 4, T(text), dry_run=True, output="LINES")))
        except TypeError:
            return max(1, int(pdf.get_string_width(T(text)) / max(w, 1)) + 1)

    def heading(text: str, yy: float) -> float:
        pdf.set_xy(L, yy)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*teal)
        pdf.cell(CW, 4, T(text.rstrip(":").upper()))
        pdf.set_draw_color(*teal)
        pdf.set_line_width(0.5)
        pdf.line(L, yy + 5.2, L + 10, yy + 5.2)
        return yy + 8

    # Why it matters
    y = 58
    why = c.get("why_text") or ""
    h = 13 + 4.5 * lines_needed(why, CW - 12, 9)
    pdf.set_fill_color(230, 247, 245)
    _box(pdf, L, y, CW, h)
    pdf.set_fill_color(*teal)
    pdf.rect(L, y, 1.6, h, "F")
    pdf.set_xy(L + 6, y + 3.5)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(*purple)
    pdf.cell(CW - 10, 5, T(c.get("why_title") or "Why it matters"))
    pdf.set_xy(L + 6, y + 10)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(15, 79, 72)
    pdf.multi_cell(CW - 12, 4.5, T(why), align="L")
    y += h + 7

    # Key points (3 cards)
    points = [p for p in (c.get("pdf_points") or []) if isinstance(p, dict) and p.get("title")][:3]
    if points:
        y = heading(c.get("pdf_points_intro") or "What it means for you", y)
        ch = 9 + max(lines_needed(p.get("text") or "", cw3 - 9, 8.2) for p in points) * 4 + \
            (lines_needed(max((p["title"] for p in points), key=len), cw3 - 8, 9.6, True) - 1) * 4.5
        for i, p in enumerate(points):
            x = L + i * (cw3 + gap)
            pdf.set_fill_color(*light)
            _box(pdf, x, y, cw3, ch)
            pdf.set_fill_color(*teal)
            pdf.rect(x, y, 1.6, ch, "F")
            pdf.set_xy(x + 5, y + 3.2)
            pdf.set_font("Helvetica", "B", 9.6)
            pdf.set_text_color(*purple)
            pdf.multi_cell(cw3 - 8, 4.5, T(p["title"]), align="L")
            pdf.set_xy(x + 5, pdf.get_y() + 0.8)
            pdf.set_font("Helvetica", "", 8.2)
            pdf.set_text_color(*grey)
            pdf.multi_cell(cw3 - 9, 4, T(p.get("text") or ""), align="L")
        y += ch + 7

    # List 1: tick cards (2 x 2)
    l1 = [str(x) for x in (c.get("list1") or []) if str(x).strip()][:4]
    if l1:
        y = heading(c.get("list1_intro") or "What we offer", y)
        for i, item in enumerate(l1):
            x = L + (i % 2) * (cw2 + gap)
            yy = y + (i // 2) * 15
            pdf.set_fill_color(*light)
            _box(pdf, x, yy, cw2, 12)
            pdf.set_fill_color(*teal)
            pdf.rect(x, yy, 1.6, 12, "F")
            pdf.set_xy(x + 6, yy + 3.6)
            pdf.set_font("Helvetica", "B", 9.6)
            pdf.set_text_color(*purple)
            pdf.cell(cw2 - 10, 5, T(item))
        y += ((len(l1) + 1) // 2) * 15 + 4

    # List 2: navy tiles
    l2 = [str(x) for x in (c.get("list2") or []) if str(x).strip()][:4]
    if l2:
        y = heading(c.get("list2_intro") or "Set up the right way", y)
        for i, item in enumerate(l2):
            x = L + i * (cw4 + gap)
            pdf.set_fill_color(*purple)
            _box(pdf, x, y, cw4, 20)
            pdf.set_fill_color(*teal)
            pdf.ellipse(x + 4, y + 4.5, 3, 3, "F")
            pdf.set_xy(x + 4, y + 9)
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(255, 255, 255)
            pdf.multi_cell(cw4 - 8, 4.2, T(item), align="L")
        y += 20 + 7

    # Next steps
    y = min(y, 236)
    y = heading("Next steps", y)
    for i, (t, d) in enumerate([("Quick call", "Reply with a good time to speak."),
                                ("We review it with you", "What you have and what you need."),
                                ("Clear plan & quote", "No obligation, no jargon.")]):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 16)
        pdf.set_xy(x + 4, y + 3)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(*purple)
        pdf.cell(cw3 - 8, 4.5, T(f"{i + 1}. {t}"))
        pdf.set_xy(x + 4, y + 8.5)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 8, 3.8, T(d), align="L")
    if c.get("source_note"):
        pdf.set_xy(L, 264)
        pdf.set_font("Helvetica", "", 6.6)
        pdf.set_text_color(140, 144, 160)
        pdf.multi_cell(CW, 3.2, T("Source: " + str(c["source_note"])), align="L")
    _sy_pdf_footer(pdf)
    out = pdf.output()
    return bytes(out) if not isinstance(out, str) else out.encode("latin-1", errors="replace")


def _greeting_and_who(lead: "ScrapedLead", vertical_key: str) -> Tuple[str, str]:
    config = VERTICAL_PRESETS.get(vertical_key, VERTICAL_PRESETS["General Business"])
    sender = get_sender()
    first_name, _ = infer_contact_name_and_role(lead, vertical_key)
    greeting_name = first_name if first_name != config["fallback_greeting"] else "there"
    who = f"I'm {sender['name']} from {SENDER_COMPANY}" if sender.get("name") else f"It's {SENDER_COMPANY} here"
    return greeting_name, who


def build_broadband_pitch(lead: "ScrapedLead", vertical_key: str, include_attachment_line: bool = True) -> str:
    greeting_name, who = _greeting_and_who(lead, vertical_key)
    parts = [
        f"Hi {greeting_name},",
        f"{who}. We know keeping a business secure can be a big job. With our experience, we keep it simple,"
        " efficient and easy to manage.",
        BB_WHY_LINE,
        BB_OFFER_INTRO,
        "\n".join(f"- {x}" for x in BB_OFFER),
        BB_BENEFITS_INTRO,
        "\n".join(f"- {x}" for x in BB_BENEFITS),
    ]
    if include_attachment_line:
        parts.append("I've attached a one-page summary.")
    parts += [BB_CTA, build_signature(get_sender()),
              "P.S. If this isn't relevant, just reply \"no thanks\" and I won't get in touch again."]
    return "\n\n".join(parts)


def build_combo_pitch(lead: "ScrapedLead", vertical_key: str, include_attachment_line: bool = True) -> str:
    greeting_name, who = _greeting_and_who(lead, vertical_key)
    parts = [
        f"Hi {greeting_name},",
        f"{who}. We're contacting local businesses about a security issue affecting many Hikvision CCTV cameras"
        " and recorders, including some sold under other brand names.",
        CCTV_ALERT_LINE,
        CCTV_FIX_INTRO,
        "\n".join(f"- {x}" for x in CCTV_FIXES),
        BB_COMBO_OFFER_INTRO,
        "\n".join(f"- {x}" for x in BB_OFFER),
    ]
    if include_attachment_line:
        parts.append("I've attached a two-page summary.")
    parts += [COMBO_CTA, build_signature(get_sender()),
              "P.S. If this isn't relevant, just reply \"no thanks\" and I won't get in touch again."]
    return "\n\n".join(parts)


def get_sender() -> Dict[str, str]:
    sender = dict(SENDER_DEFAULTS)
    sender.update({k: v for k, v in st.session_state.get("sender_profile", {}).items() if v})
    if BRAND_OVERRIDE:  # Sending as another brand: its own contact details, never the SY ones
        sender.update({k: BRAND_OVERRIDE.get(k, "") for k in ("phone", "email", "website", "address")})
    if looks_like_company_name(sender.get("name", "")):
        sender["name"] = ""  # Sign as the company, never "I'm SYComms from SY Communications"
    return sender


def build_signature(sender: Dict[str, str]) -> str:
    lines = ["Kind regards,"]
    if sender.get("name"):
        lines.append("")
        lines.append(sender["name"])
        if sender.get("title"):
            lines.append(sender["title"])
    lines.append(SENDER_COMPANY)
    contact = " | ".join(x for x in (sender.get("phone"), sender.get("email")) if x)
    if contact:
        lines.append(contact)
    if sender.get("website"):
        lines.append(sender["website"])
    return "\n".join(lines)


def build_email_subject(lead: ScrapedLead, vertical_key: str) -> str:
    if active_custom():
        return _custom_text(active_custom(), "subject", lead_display_name(lead))
    if campaign_key() == "cctv":
        return f"Security notice: is the CCTV at {lead_display_name(lead)} protected?"
    if campaign_key() == "broadband":
        return f"A second, secure broadband line for {lead_display_name(lead)}: 25% off"
    if campaign_key() == "combo":
        return f"Security notice: is the CCTV at {lead_display_name(lead)} protected? (+ a second-line offer)"
    if campaign_key() == "nursery":
        return f"CCTV for {lead_display_name(lead)}: ready for the new early years guidance"
    copy = SECTOR_COPY.get(vertical_key, SECTOR_COPY["Estate & Lettings Agents"])
    crms = VERTICAL_PRESETS.get(vertical_key, VERTICAL_PRESETS["Estate & Lettings Agents"])["crms"]
    return copy["subject"].format(company=lead_display_name(lead), crm1=crms[0])


def build_email_pitch(
    lead: ScrapedLead,
    vertical_key: str,
    include_attachment_line: bool = True,
    include_switchover: bool = True,
) -> str:
    if active_custom():
        return build_custom_pitch(lead, vertical_key, include_attachment_line)
    if campaign_key() == "cctv":
        return build_cctv_pitch(lead, vertical_key, include_attachment_line)
    if campaign_key() == "broadband":
        return build_broadband_pitch(lead, vertical_key, include_attachment_line)
    if campaign_key() == "combo":
        return build_combo_pitch(lead, vertical_key, include_attachment_line)
    if campaign_key() == "nursery":
        return build_nursery_pitch(lead, vertical_key, include_attachment_line)
    config = VERTICAL_PRESETS.get(vertical_key, VERTICAL_PRESETS["Estate & Lettings Agents"])
    copy = SECTOR_COPY.get(vertical_key, SECTOR_COPY["Estate & Lettings Agents"])
    sender = get_sender()
    first_name, _ = infer_contact_name_and_role(lead, vertical_key)
    greeting_name = first_name if first_name != config["fallback_greeting"] else "there"
    company = lead_display_name(lead)
    crms = config["crms"]
    crms_str = ", ".join(crms[:2]) + f" or {crms[2]}" if len(crms) >= 3 else " or ".join(crms)

    who = f"I'm {sender['name']} from {SENDER_COMPANY}" if sender.get("name") else f"It's {SENDER_COMPANY} here"
    bullets = "\n".join(f"- {title}" for title, _ in copy["outcomes"][:4])

    parts = [
        f"Hi {greeting_name},",
        f"{who}. We help {copy['sector_plural']} like {company} connect their phones to the software they already use.",
        copy["pain"].format(crms=crms_str),
        "We connect your phones to whichever system you use, so you get:",
        bullets,
    ]
    if include_switchover:
        parts.append(SWITCHOVER_LINE)
    if include_attachment_line:
        parts.append(
            "I've attached a one-page overview of how it works."
        )
    parts.append(copy["cta"])
    parts.append(build_signature(sender))
    parts.append(
        "P.S. If this isn't relevant, just reply \"no thanks\" and I won't get in touch again."
    )
    return "\n\n".join(parts)


def _email_plain_html(body: str) -> str:
    """Plain look: the email as simple paragraphs, bullets and signature (like a personal email)."""
    blocks, out = [b for b in body.replace("\r\n", "\n").split("\n\n")], []
    for block in blocks:
        lines = [l for l in block.split("\n") if l.strip() != ""] or [""]
        if all(l.lstrip().startswith("- ") for l in lines):
            items = "".join(f"<li>{html_lib.escape(l.lstrip()[2:])}</li>" for l in lines)
            out.append(f'<ul style="margin:0 0 14px 0;padding-left:20px">{items}</ul>')
        else:
            text = "<br>".join(html_lib.escape(l) for l in block.split("\n"))
            text = re.sub(r"(https?://[^\s<]+)", r'<a href="\1">\1</a>', text)
            style = "margin:0 0 14px 0"
            if block.startswith("P.S."):
                style += ";color:#6b7280;font-size:12px"
            out.append(f'<p style="{style}">{text}</p>')
    return (
        '<html><body style="font-family:Calibri,Arial,sans-serif;font-size:14px;line-height:1.45;color:#1f2937">'
        + "".join(out) + "</body></html>"
    )


def _hex(rgb: Tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % rgb


def _email_branded_html(body: str, subject: str = "") -> str:
    """Branded look: SY Communications header, feature tiles, switch-off callout, a demo button and a
    proper signature. Built from the (editable) plain-text email, using tables and inline styles only,
    so it renders in Outlook, Gmail, Apple Mail and Zoho alike. No images, so nothing is blocked."""
    purple, purple2, teal = _hex(BRAND_PURPLE), _hex(BRAND_PURPLE_2), _hex(BRAND_TEAL)
    font = "font-family:'Segoe UI',Calibri,Arial,Helvetica,sans-serif"
    sender = get_sender()
    e = html_lib.escape
    blocks = [b.strip("\n") for b in body.replace("\r\n", "\n").split("\n\n")]
    rows: List[str] = []
    sig_lines: List[str] = []
    ps = ""
    in_sig = False

    def para(text: str, extra: str = "") -> str:
        inner = "<br>".join(e(l) for l in text.split("\n"))
        return (f'<tr><td style="padding:0 36px 16px 36px;{font};font-size:15px;line-height:1.6;color:#1f2937;{extra}">'
                f"{inner}</td></tr>")

    _last = ""
    _cc = active_custom()
    for block in blocks:
        if not block.strip():
            continue
        first = block.lstrip()
        prev_low, _last = _last, first.lower()  # The block before this one (e.g. "One partner for…")
        if first.startswith("P.S."):
            ps = block
            continue
        if in_sig or first.lower().startswith(("kind regards", "best regards", "many thanks", "regards")):
            in_sig = True
            sig_lines += [l for l in block.split("\n") if l.strip()]
            continue
        lines = [l for l in block.split("\n") if l.strip()]
        if lines and all(l.lstrip().startswith("- ") for l in lines) and prev_low in OFFER_LIST_INTROS:
            items = [l.lstrip()[2:] for l in lines]  # The offer: big brand-colour tiles
            tds = ""
            for it in items[:2]:
                big, _, rest_ = it.partition(" ")
                if rest_.lower().startswith("off "):
                    big, rest_ = big + " OFF", rest_[4:]
                if it.lower().startswith("a free"):
                    big, rest_ = "FREE", it[len("A free "):]
                tds += (f'<td width="50%" valign="top" style="padding:5px">'
                        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                        f'<td bgcolor="{teal}" style="background:{teal};border-radius:8px;padding:16px 16px;{font}">'
                        f'<div style="font-size:26px;font-weight:800;color:#ffffff;line-height:1.1">{e(big)}</div>'
                        f'<div style="font-size:14px;font-weight:600;color:#ffffff;margin-top:6px;line-height:1.35">{e(rest_)}</div>'
                        f'</td></tr></table></td>')
            rows.append(f'<tr><td style="padding:0 31px 14px 31px"><table role="presentation" width="100%" '
                        f'cellpadding="0" cellspacing="0" border="0"><tr>{tds}</tr></table></td></tr>')
            continue
        if lines and all(l.lstrip().startswith("- ") for l in lines) and (
                prev_low.startswith(("one partner for", "set up the right way"))
                or (_cc and prev_low and prev_low == (_cc.get("list2_intro") or "").strip().lower())):
            items = [l.lstrip()[2:] for l in lines]  # Services: solid brand tiles, so they stand apart from the ticks
            cells = ""
            for i in range(0, len(items), 2):
                pair = items[i:i + 2]
                tds = "".join(
                    f'<td width="50%" valign="top" style="padding:5px">'
                    f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                    f'<td bgcolor="{purple}" style="background:{purple};border-radius:6px;padding:13px 14px;'
                    f'{font};font-size:14px;font-weight:700;color:#ffffff">'
                    f'<span style="color:{teal}">&#9679;</span>&nbsp; {e(it)}</td></tr></table></td>'
                    for it in pair)
                if len(pair) == 1:
                    tds += '<td width="50%"></td>'
                cells += f"<tr>{tds}</tr>"
            rows.append(f'<tr><td style="padding:0 31px 14px 31px"><table role="presentation" width="100%" '
                        f'cellpadding="0" cellspacing="0" border="0">{cells}</table></td></tr>')
            continue
        if lines and all(l.lstrip().startswith("- ") for l in lines):
            items = [l.lstrip()[2:] for l in lines]
            cells = ""
            for i in range(0, len(items), 2):
                pair = items[i:i + 2]
                tds = "".join(
                    f'<td width="50%" valign="top" style="padding:5px">'
                    f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                    f'<td style="background:#f4f2fb;border-left:4px solid {teal};border-radius:6px;padding:12px 14px;'
                    f'{font};font-size:14px;font-weight:600;color:{purple}">'
                    f'<span style="color:{teal};font-weight:700">&#10003;</span>&nbsp; {e(it)}</td></tr></table></td>'
                    for it in pair)
                if len(pair) == 1:
                    tds += '<td width="50%"></td>'
                cells += f"<tr>{tds}</tr>"
            rows.append(f'<tr><td style="padding:0 31px 14px 31px"><table role="presentation" width="100%" '
                        f'cellpadding="0" cellspacing="0" border="0">{cells}</table></td></tr>')
            continue
        low = first.lower()
        if "analogue" in low and "2027" in low:
            rows.append(
                f'<tr><td style="padding:2px 36px 18px 36px"><table role="presentation" width="100%" cellpadding="0" '
                f'cellspacing="0" border="0"><tr><td style="background:#fff7e8;border:1px solid #f5c26b;border-radius:8px;'
                f'padding:14px 16px;{font};font-size:14px;line-height:1.55;color:#7a4b00">'
                f'<strong style="color:#b45309">&#9200; BT switch-off: January 2027</strong><br>{e(block)}</td></tr></table></td></tr>')
            continue
        if _cc and _cc.get("why_text") and first == _cc["why_text"].strip():
            _wb, _wl, _wt = ("#f1f0fd", "#c9c5f6", "#1f1b4d") if BRAND_OVERRIDE else ("#e6f7f5", "#9edfd6", "#0f4f48")
            rows.append(
                f'<tr><td style="padding:2px 36px 18px 36px"><table role="presentation" width="100%" cellpadding="0" '
                f'cellspacing="0" border="0"><tr><td style="background:{_wb};border:1px solid {_wl};border-radius:8px;'
                f'padding:14px 16px;{font};font-size:14px;line-height:1.55;color:{_wt}">'
                f'<strong style="color:{purple}">{e(_cc.get("why_title") or "Why it matters")}</strong><br>{e(block)}'
                f'</td></tr></table></td></tr>')
            continue
        if _cc and _cc.get("cta_question") and first.startswith(_cc["cta_question"].split("{company}")[0].strip()):
            rest = first[len(_cc["cta_question"]):].strip() if first.startswith(_cc["cta_question"]) else \
                first.partition("?")[2].strip()
            href = (f"mailto:{sender.get('email', '')}?subject={quote('Re: ' + (subject or _cc.get('name') or ''))}"
                    f"&body={quote('Hi, please get in touch. A good time to call is: ')}")
            rows.append(
                f'<tr><td align="center" style="padding:8px 36px 6px 36px">'
                f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td align="center" bgcolor="{teal}" style="border-radius:8px">'
                f'<a href="{e(href)}" style="display:inline-block;padding:13px 30px;{font};font-size:15px;font-weight:700;'
                f'color:#ffffff;text-decoration:none;border-radius:8px">{e(_cc.get("button") or "Get in touch")} &rarr;</a>'
                f'</td></tr></table></td></tr>')
            if rest:
                rows.append(para(rest, "text-align:center;font-size:14px;color:#4b5563;padding-top:10px"))
            continue
        if _cc and first in ((_cc.get("list1_intro") or "").strip(), (_cc.get("list2_intro") or "").strip()):
            rows.append(para(block, f"font-weight:700;color:{purple};padding-bottom:8px"))
            continue
        if first == NURSERY_CHANGE_LINE:
            rows.append(
                f'<tr><td style="padding:2px 36px 18px 36px"><table role="presentation" width="100%" cellpadding="0" '
                f'cellspacing="0" border="0"><tr><td style="background:#e6f7f5;border:1px solid #9edfd6;border-radius:8px;'
                f'padding:14px 16px;{font};font-size:14px;line-height:1.55;color:#0f4f48">'
                f'<strong style="color:{purple}">&#128203; What\'s changing</strong><br>{e(block)}</td></tr></table></td></tr>')
            continue
        if low.startswith("would a free, no-obligation site survey help"):
            head, _, rest = first.partition("?")
            href = (f"mailto:{sender.get('email', '')}?subject={quote('Nursery CCTV site survey: ' + (subject or ''))}"
                    f"&body={quote('Hi, we would like a free CCTV site survey. A good time to call is: ')}")
            rows.append(
                f'<tr><td align="center" style="padding:8px 36px 6px 36px">'
                f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td align="center" bgcolor="{teal}" style="border-radius:8px">'
                f'<a href="{e(href)}" style="display:inline-block;padding:13px 30px;{font};font-size:15px;font-weight:700;'
                f'color:#ffffff;text-decoration:none;border-radius:8px">Book my free CCTV site survey &rarr;</a></td></tr></table></td></tr>')
            if rest.strip():
                rows.append(para(rest.strip(), "text-align:center;font-size:14px;color:#4b5563;padding-top:10px"))
            continue
        if first == BB_WHY_LINE:
            rows.append(
                f'<tr><td style="padding:2px 36px 18px 36px"><table role="presentation" width="100%" cellpadding="0" '
                f'cellspacing="0" border="0"><tr><td style="background:#e6f7f5;border:1px solid #9edfd6;border-radius:8px;'
                f'padding:14px 16px;{font};font-size:14px;line-height:1.55;color:#0f4f48">'
                f'<strong style="color:{purple}">&#128274; Why it matters</strong><br>{e(block)}</td></tr></table></td></tr>')
            continue
        if low.startswith("shall we have a quick 10-minute chat about your second line"):
            head, _, rest = first.partition("?")
            href = (f"mailto:{sender.get('email', '')}?subject={quote('Second broadband line offer: ' + (subject or ''))}"
                    f"&body={quote('Hi, I am interested in the second broadband line offer. A good time to call is: ')}")
            rows.append(
                f'<tr><td align="center" style="padding:8px 36px 6px 36px">'
                f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td align="center" bgcolor="{teal}" style="border-radius:8px">'
                f'<a href="{e(href)}" style="display:inline-block;padding:13px 30px;{font};font-size:15px;font-weight:700;'
                f'color:#ffffff;text-decoration:none;border-radius:8px">Claim my second-line offer &rarr;</a></td></tr></table></td></tr>')
            if rest.strip():
                rows.append(para(rest.strip(), "text-align:center;font-size:14px;color:#4b5563;padding-top:10px"))
            continue
        if first in (CCTV_FIX_INTRO, CCTV_PARTNER_INTRO, BB_OFFER_INTRO, BB_COMBO_OFFER_INTRO, BB_BENEFITS_INTRO,
                     NURSERY_PACKAGE_INTRO, NURSERY_RIGHT_INTRO):
            rows.append(para(block, f"font-weight:700;color:{purple};padding-bottom:8px"))
            continue
        if CCTV_CVE.lower() in low and "critical" in low:
            rows.append(
                f'<tr><td style="padding:2px 36px 18px 36px"><table role="presentation" width="100%" cellpadding="0" '
                f'cellspacing="0" border="0"><tr><td style="background:#fff7e8;border:1px solid #f5c26b;border-radius:8px;'
                f'padding:14px 16px;{font};font-size:14px;line-height:1.55;color:#7a4b00">'
                f'<strong style="color:#b45309">&#9888;&#65039; Security notice</strong><br>{e(block)}</td></tr></table></td></tr>')
            continue
        if low.startswith("can we book a free 15-minute cctv"):
            head, _, rest = first.partition("?")
            href = (f"mailto:{sender.get('email', '')}?subject={quote('CCTV security check: ' + (subject or ''))}"
                    f"&body={quote('Hi, please get in touch about a CCTV security check. A good time to call is: ')}")
            rows.append(
                f'<tr><td align="center" style="padding:8px 36px 6px 36px">'
                f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td align="center" bgcolor="{teal}" style="border-radius:8px">'
                f'<a href="{e(href)}" style="display:inline-block;padding:13px 30px;{font};font-size:15px;font-weight:700;'
                f'color:#ffffff;text-decoration:none;border-radius:8px">Book my free CCTV security check &rarr;</a></td></tr></table></td></tr>')
            if rest.strip():
                rows.append(para(rest.strip(), "text-align:center;font-size:14px;color:#4b5563;padding-top:10px"))
            continue
        if low.startswith("worth a quick") or ("demo" in low and "?" in first and len(first) < 260):
            head, _, rest = first.partition("?")
            href = _secret_value("DEMO_BOOKING_URL") or (
                f"mailto:{sender.get('email', '')}?subject={quote('Demo request: ' + (subject or 'phone system'))}")
            label = "Book a 15-minute demo" if "15" in head else "Book a quick demo"
            rows.append(
                f'<tr><td align="center" style="padding:8px 36px 6px 36px">'
                f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td align="center" bgcolor="{teal}" style="border-radius:8px">'
                f'<a href="{e(href)}" style="display:inline-block;padding:13px 30px;{font};font-size:15px;font-weight:700;'
                f'color:#ffffff;text-decoration:none;border-radius:8px">{label} &rarr;</a></td></tr></table></td></tr>')
            if rest.strip():
                rows.append(para(rest.strip(), "text-align:center;font-size:14px;color:#4b5563;padding-top:10px"))
            continue
        m_link = re.match(r"^(.*?):\s*(https?://\S+)\s*$", first)
        if m_link and "\n" not in first and "form" in m_link.group(1).lower():
            rows.append(
                f'<tr><td align="center" style="padding:8px 36px 18px 36px">'
                f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td align="center" bgcolor="{teal}" style="border-radius:8px">'
                f'<a href="{e(m_link.group(2))}" style="display:inline-block;padding:13px 30px;{font};font-size:15px;'
                f'font-weight:700;color:#ffffff;text-decoration:none;border-radius:8px">{e(m_link.group(1).strip())} &rarr;</a>'
                f'</td></tr></table></td></tr>')
            continue
        if low.startswith("i've attached"):
            rows.append(para("\U0001F4CE " + block, "font-size:14px;color:#4b5563"))
            continue
        rows.append(para(block))

    # Signature block
    sig_html = ""
    if sig_lines:
        closing, rest_lines = sig_lines[0], sig_lines[1:]
        _is_site = lambda l: bool(re.match(r"^(https?://)?(www\.)?[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}(/\S*)?$", l.strip().lower()))
        name_lines = [l for l in rest_lines if l.strip() != SENDER_COMPANY and "|" not in l and "@" not in l
                      and not _is_site(l)]
        contact = next((l for l in rest_lines if "|" in l or "@" in l), "")
        site = next((l for l in rest_lines if _is_site(l) and "@" not in l), "")
        who = "".join(
            f'<div style="{font};font-size:{15 if i == 0 else 13}px;font-weight:{700 if i == 0 else 400};'
            f'color:{purple if i == 0 else "#4b5563"}">{e(l)}</div>' for i, l in enumerate(name_lines))
        site_html = (f'<a href="https://{e(site.strip().replace("https://", "").replace("http://", ""))}" '
                     f'style="color:{teal};text-decoration:none;font-weight:600">{e(site.strip())}</a>' if site else "")
        sig_html = (
            f'<tr><td style="padding:10px 36px 26px 36px">'
            f'<div style="{font};font-size:15px;color:#1f2937;margin-bottom:12px">{e(closing)}</div>'
            f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td style="border-left:3px solid {teal};padding:2px 0 2px 14px">{who}'
            f'<div style="{font};font-size:14px;font-weight:700;color:{purple};margin-top:{4 if who else 0}px">{e(SENDER_COMPANY)}</div>'
            f'<div style="{font};font-size:13px;color:#4b5563;margin-top:2px">{e(contact)}</div>'
            f'<div style="{font};font-size:13px;margin-top:2px">{site_html}</div>'
            f"</td></tr></table></td></tr>")

    header = (
        f'<tr><td bgcolor="{purple}" style="background:{purple};padding:22px 36px;border-radius:12px 12px 0 0">'
        f'<div style="{font};font-size:20px;font-weight:800;color:#ffffff;letter-spacing:.2px">'
        f'{e(BRAND_WORD1)} <span style="color:{teal}">{e(BRAND_WORD2)}</span></div>'
        f'<div style="{font};font-size:12px;color:#c9c3ec;margin-top:3px">'
        f'{BRAND_TAGLINE or ("IT support, business phones, broadband &amp; CCTV" if campaign_key() == "it" else "CCTV, broadband, networking &amp; business phones" if is_security() or active_custom() else "Business phones that work with your software")}</div>'
        f'</td></tr>'
        f'<tr><td height="4" bgcolor="{teal}" style="background:{teal};font-size:0;line-height:0">&nbsp;</td></tr>'
        f'<tr><td style="padding:28px 0 0 0;font-size:0;line-height:0">&nbsp;</td></tr>'
    )
    footer = (
        f'<tr><td style="padding:14px 36px 0 36px;{font};font-size:12px;line-height:1.5;color:#8a8fa3">{e(ps)}</td></tr>'
        if ps else "")
    address = SENDER_DEFAULTS.get("address", "")
    return (
        '<html><body style="margin:0;padding:0;background:#f1f0f7">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#f1f0f7" '
        'style="background:#f1f0f7"><tr><td align="center" style="padding:24px 12px">'
        '<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" '
        'style="width:100%;max-width:600px">'
        '<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff" '
        f'style="background:#ffffff;border-radius:12px;border:1px solid #e4e1f0">{header}{"".join(rows)}{sig_html}</table></td></tr>'
        f"{footer}"
        + (f'<tr><td style="padding:6px 36px 0 36px;{font};font-size:11px;color:#a3a7b8">{e(SENDER_COMPANY)} · {e(address)}</td></tr>'
           if address else "")
        + "</table></td></tr></table></body></html>"
    )


def _email_body_html(body: str, subject: str = "") -> str:
    """The HTML version of an email: branded (default) or plain, per the 'Branded email design' switch."""
    try:
        branded = st.session_state.get("opt_branded", True)
    except Exception:
        branded = True
    return _email_branded_html(body, subject) if branded else _email_plain_html(body)


def build_eml_draft(
    to: str,
    subject: str,
    body: str,
    attachments: Optional[List[Tuple[str, bytes]]] = None,
) -> bytes:
    """A ready-to-send email draft (.eml) with attachments.

    Outlook for Windows opens it as an unsent draft (thanks to the X-Unsent header),
    with the To, Subject, formatted body and PDF already in place.
    """
    msg = EmailMessage()
    if to:
        msg["To"] = to
    msg["Subject"] = subject or ""
    msg["Date"] = formatdate(localtime=True)
    msg["X-Unsent"] = "1"  # Tells Outlook to open this as a new draft, not a received email
    msg.set_content(body.replace("\r\n", "\n"))
    msg.add_alternative(_email_body_html(body, subject or ""), subtype="html")
    for filename, data in attachments or []:
        msg.add_attachment(data, maintype="application", subtype="pdf", filename=filename)
    return msg.as_bytes()


def build_mailto(to: str, subject: str, body: str) -> str:
    """mailto: link that opens the user's default email app with everything filled in."""
    body_crlf = body.replace("\r\n", "\n").replace("\n", "\r\n")
    return (
        f"mailto:{quote(to or '', safe='@.+-_')}"
        f"?subject={quote(subject or '', safe='')}"
        f"&body={quote(body_crlf, safe='')}"
    )



# ------------------------------------------------------------------
# SY Communications sector overview (the "About us" email attachment)
# ------------------------------------------------------------------


def _box(pdf: FPDF, x: float, y: float, w: float, h: float, style: str = "F", radius: float = 2.5) -> None:
    try:
        pdf.rect(x, y, w, h, style=style, round_corners=True, corner_radius=radius)
    except TypeError:  # Older fpdf2 without rounded corners
        pdf.rect(x, y, w, h, style=style)


def create_cctv_overview_pdf(lead: Optional[ScrapedLead], with_offer: bool = False) -> bytes:
    """One-page CCTV security notice: the Hikvision issue, how to protect a system, and how we help."""
    sender = get_sender()
    T = sanitize_pdf_text
    purple, purple2, teal = BRAND_PURPLE, BRAND_PURPLE_2, BRAND_TEAL
    ink, grey, light = (30, 30, 46), (95, 100, 120), (244, 243, 250)
    amber_bg, amber, amber_ink = (255, 247, 232), (217, 119, 6), (122, 75, 0)
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(14, 14, 14)
    pdf.add_page()
    W, L, R = 210, 14, 196
    CW = R - L

    # Header band
    pdf.set_fill_color(*purple)
    pdf.rect(0, 0, W, 50, "F")
    pdf.set_fill_color(*purple2)
    pdf.rect(0, 46, W, 4, "F")
    pdf.set_fill_color(*teal)
    pdf.rect(0, 50, W, 1.2, "F")
    pdf.set_fill_color(*teal)
    pdf.ellipse(L, 13, 14, 14, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(L, 17.5)
    pdf.cell(14, 5, "SY", align="C")
    pdf.set_xy(L + 18, 13)
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(100, 8, "SY Communications")
    pdf.set_xy(L + 18, 21)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(190, 184, 230)
    pdf.cell(100, 5, "CCTV, broadband, networking & business phones")
    pdf.set_xy(L, 31)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(108, 6, "CCTV security notice: Hikvision cameras and recorders", align="L")
    if lead:
        pdf.set_fill_color(*purple2)
        _box(pdf, 128, 11, 68, 26)
        pdf.set_xy(132, 14)
        pdf.set_font("Helvetica", "B", 6.5)
        pdf.set_text_color(*teal)
        pdf.cell(60, 4, "PREPARED FOR")
        pdf.set_xy(132, 19)
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(255, 255, 255)
        pdf.multi_cell(61, 4.6, T(lead_display_name(lead)[:60]), align="L")
        pdf.set_xy(132, 30.5)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(190, 184, 230)
        pdf.cell(60, 4, T(pd.Timestamp.now().strftime("%B %Y")))

    def heading(text: str, yy: float) -> float:
        pdf.set_xy(L, yy)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*teal)
        pdf.cell(CW, 4, text.upper())
        pdf.set_draw_color(*teal)
        pdf.set_line_width(0.5)
        pdf.line(L, yy + 5.2, L + 10, yy + 5.2)
        return yy + 8

    # What's happened (amber callout, kept short)
    y = 58
    pdf.set_fill_color(*amber_bg)
    _box(pdf, L, y, CW, 22)
    pdf.set_fill_color(*amber)
    pdf.rect(L, y, 1.6, 22, "F")
    pdf.set_xy(L + 6, y + 3.5)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(*amber_ink)
    pdf.cell(CW - 10, 5, T(f"Security notice: {CCTV_CVE} (rated critical)"))
    pdf.set_xy(L + 6, y + 10)
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(CW - 12, 4.5, T("Attackers can take control of unpatched Hikvision cameras and recorders over the"
                                   " internet, without a password. It's still being actively exploited."), align="L")
    y += 22 + 7

    gap = 4
    cw3 = (CW - 2 * gap) / 3
    cw2 = (CW - gap) / 2

    # Is your system at risk? (3 cards)
    y = heading("Is your system at risk?", y)
    risks = [
        ("Older Hikvision kit", "Cameras or recorders that haven't been updated in a while."),
        ("Remote viewing", "You can view your cameras from outside the building."),
        ("Not sure what you have", "Hikvision hardware is also sold under other brand names."),
    ]
    for i, (title, desc) in enumerate(risks):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 22)
        pdf.set_xy(x + 4, y + 3.5)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(*purple)
        pdf.multi_cell(cw3 - 8, 4.6, T(title), align="L")
        pdf.set_xy(x + 4, pdf.get_y() + 1)
        pdf.set_font("Helvetica", "", 8.2)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 8, 4, T(desc), align="L")
    y += 22 + 7

    # How we put it right (4 tick cards)
    y = heading("Straightforward for us to put right", y)
    fixes = [
        ("Free CCTV check", "We find out exactly what you have and whether it's affected."),
        ("Cameras & recorder secured", "Updated, hardened and set up properly."),
        ("Network locked down", "Safe remote viewing that doesn't open a door to your business."),
        ("Ongoing support", "One local team looking after it, so it stays protected."),
    ]
    for i, (title, desc) in enumerate(fixes):
        col, row = i % 2, i // 2
        x = L + col * (cw2 + gap)
        yy = y + row * 22
        pdf.set_fill_color(*light)
        _box(pdf, x, yy, cw2, 18)
        pdf.set_fill_color(*teal)
        pdf.rect(x, yy, 1.6, 18, "F")
        pdf.set_xy(x + 6, yy + 3.2)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*purple)
        pdf.cell(cw2 - 10, 5, T(title))
        pdf.set_xy(x + 6, yy + 9.2)
        pdf.set_font("Helvetica", "", 8.2)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw2 - 10, 4, T(desc), align="L")
    y += 2 * 22 + 5

    # One partner for your whole setup (solid brand tiles)
    y = heading("One partner for your whole setup", y)
    services = [
        ("CCTV & security", "Supplied, installed and supported"),
        ("Business broadband", "Including second lines to keep CCTV separate"),
        ("Network security", "Firewalls, Wi-Fi and secure remote access"),
        ("Hosted phone systems", "Cloud phones on the same secure network"),
    ]
    tw = (CW - 3 * gap) / 4
    for i, (title, desc) in enumerate(services):
        x = L + i * (tw + gap)
        pdf.set_fill_color(*purple)
        _box(pdf, x, y, tw, 31)
        pdf.set_fill_color(*teal)
        pdf.ellipse(x + 4, y + 4.5, 3, 3, "F")
        pdf.set_xy(x + 4, y + 9)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(255, 255, 255)
        pdf.multi_cell(tw - 8, 4.4, T(title), align="L")
        pdf.set_xy(x + 4, pdf.get_y() + 1)
        pdf.set_font("Helvetica", "", 7.6)
        pdf.set_text_color(190, 184, 230)
        pdf.multi_cell(tw - 8, 3.6, T(desc), align="L")
    y += 31 + 7

    # Next steps
    y = heading("Next steps", y)
    nxt = [
        ("Free 15-minute call", "Reply with a good time to speak."),
        ("CCTV security check", "We review your system and network."),
        ("Clear plan", "What needs doing, with no obligation."),
    ]
    for i, (title, desc) in enumerate(nxt):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 16)
        pdf.set_xy(x + 4, y + 3)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(*purple)
        pdf.cell(cw3 - 8, 4.5, T(f"{i + 1}. {title}"))
        pdf.set_xy(x + 4, y + 8.5)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 8, 3.8, T(desc), align="L")
    pdf.set_xy(L, 262)
    pdf.set_font("Helvetica", "", 6.6)
    pdf.set_text_color(140, 144, 160)
    pdf.multi_cell(CW, 3.2, T(f"Sources: Hikvision security advisory and CISA alert ({CCTV_CVE}). Hikvision is a"
                              " trademark of its owner; we are not affiliated with Hikvision."), align="L")

    # Footer band
    pdf.set_fill_color(*purple)
    pdf.rect(0, 272, W, 25, "F")
    pdf.set_fill_color(*teal)
    pdf.rect(0, 272, W, 1.2, "F")
    pdf.set_xy(L, 277)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(255, 255, 255)
    contact_name = sender.get("name") or "Talk to our team"
    pdf.cell(90, 5, T(contact_name + (f"  |  {sender['title']}" if sender.get("name") and sender.get("title") else "")))
    pdf.set_xy(L, 283)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(190, 184, 230)
    pdf.cell(CW, 5, T("  |  ".join(x for x in (sender.get("phone"), sender.get("email"), sender.get("website")) if x)))
    pdf.set_xy(L, 288.5)
    pdf.set_font("Helvetica", "", 7.2)
    pdf.cell(CW, 4, T(sender.get("address", "")))
    if with_offer:  # Combined campaign: page 2 is the second broadband offer
        pdf.add_page()
        _draw_broadband_page(pdf, lead)
    out = pdf.output()
    return bytes(out) if not isinstance(out, str) else out.encode("latin-1", errors="replace")


def _sy_pdf_header(pdf: FPDF, title: str, lead: Optional[ScrapedLead]) -> None:
    T = sanitize_pdf_text
    purple, purple2, teal = BRAND_PURPLE, BRAND_PURPLE_2, BRAND_TEAL
    W, L = 210, 14
    pdf.set_fill_color(*purple)
    pdf.rect(0, 0, W, 50, "F")
    pdf.set_fill_color(*purple2)
    pdf.rect(0, 46, W, 4, "F")
    pdf.set_fill_color(*teal)
    pdf.rect(0, 50, W, 1.2, "F")
    pdf.ellipse(L, 13, 14, 14, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(L, 17.5)
    pdf.cell(14, 5, "SY", align="C")
    pdf.set_xy(L + 18, 13)
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(100, 8, "SY Communications")
    pdf.set_xy(L + 18, 21)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(190, 184, 230)
    pdf.cell(100, 5, "IT support, business phones, broadband & CCTV" if campaign_key() == "it" else "CCTV, broadband, networking & business phones")
    pdf.set_xy(L, 31)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(108, 6, T(title), align="L")
    if lead:
        pdf.set_fill_color(*purple2)
        _box(pdf, 128, 11, 68, 26)
        pdf.set_xy(132, 14)
        pdf.set_font("Helvetica", "B", 6.5)
        pdf.set_text_color(*teal)
        pdf.cell(60, 4, "PREPARED FOR")
        pdf.set_xy(132, 19)
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(255, 255, 255)
        pdf.multi_cell(61, 4.6, T(lead_display_name(lead)[:60]), align="L")
        pdf.set_xy(132, 30.5)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(190, 184, 230)
        pdf.cell(60, 4, T(pd.Timestamp.now().strftime("%B %Y")))


def _sy_pdf_footer(pdf: FPDF) -> None:
    T = sanitize_pdf_text
    sender = get_sender()
    W, L, CW = 210, 14, 182
    pdf.set_fill_color(*BRAND_PURPLE)
    pdf.rect(0, 272, W, 25, "F")
    pdf.set_fill_color(*BRAND_TEAL)
    pdf.rect(0, 272, W, 1.2, "F")
    pdf.set_xy(L, 277)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(255, 255, 255)
    contact_name = sender.get("name") or "Talk to our team"
    pdf.cell(90, 5, T(contact_name + (f"  |  {sender['title']}" if sender.get("name") and sender.get("title") else "")))
    pdf.set_xy(L, 283)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(190, 184, 230)
    pdf.cell(CW, 5, T("  |  ".join(x for x in (sender.get("phone"), sender.get("email"), sender.get("website")) if x)))
    pdf.set_xy(L, 288.5)
    pdf.set_font("Helvetica", "", 7.2)
    pdf.cell(CW, 4, T(sender.get("address", "")))


def _draw_broadband_page(pdf: FPDF, lead: Optional[ScrapedLead]) -> None:
    """One page: the second broadband line offer (25% off + free fraud-monitored router)."""
    T = sanitize_pdf_text
    purple, teal = BRAND_PURPLE, BRAND_TEAL
    ink, grey, light = (30, 30, 46), (95, 100, 120), (244, 243, 250)
    L, CW, gap = 14, 182, 4
    cw3, cw2 = (CW - 2 * gap) / 3, (CW - gap) / 2
    _sy_pdf_header(pdf, "A second, secure broadband line, at 25% off", lead)

    def heading(text: str, yy: float) -> float:
        pdf.set_xy(L, yy)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*teal)
        pdf.cell(CW, 4, text.upper())
        pdf.set_draw_color(*teal)
        pdf.set_line_width(0.5)
        pdf.line(L, yy + 5.2, L + 10, yy + 5.2)
        return yy + 8

    y = 58
    pdf.set_fill_color(230, 247, 245)
    _box(pdf, L, y, CW, 22)
    pdf.set_fill_color(*teal)
    pdf.rect(L, y, 1.6, 22, "F")
    pdf.set_xy(L + 6, y + 3.5)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(*purple)
    pdf.cell(CW - 10, 5, "Why it matters")
    pdf.set_xy(L + 6, y + 10)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(15, 79, 72)
    pdf.multi_cell(CW - 12, 4.5, T("Keeping a business secure can be a big job. With the recent security concerns over"
                                   " CCTV, keeping your business data separate has never been more important."), align="L")
    y += 22 + 7

    y = heading("The offer for new customers", y)
    offers = [("25% OFF", "the monthly price of a second broadband line"),
              ("FREE", "business-grade, fraud-monitored router")]
    for i, (big, small) in enumerate(offers):
        x = L + i * (cw2 + gap)
        pdf.set_fill_color(*teal)
        _box(pdf, x, y, cw2, 30, radius=3)
        pdf.set_xy(x + 7, y + 5)
        pdf.set_font("Helvetica", "B", 22)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(cw2 - 14, 10, big)
        pdf.set_xy(x + 7, y + 17)
        pdf.set_font("Helvetica", "B", 10)
        pdf.multi_cell(cw2 - 14, 4.8, T(small), align="L")
    y += 30 + 8

    y = heading("Why a separate line", y)
    whys = [("Contain the risk", "A compromised camera or device can't reach your business systems."),
            ("Protect what matters", "Payments, files and phones on their own clean connection."),
            ("Stay online", "A second connection to fall back on if the main line drops.")]
    for i, (title, desc) in enumerate(whys):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 22)
        pdf.set_fill_color(*teal)
        pdf.rect(x, y, 1.6, 22, "F")
        pdf.set_xy(x + 5, y + 3.5)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(*purple)
        pdf.cell(cw3 - 8, 4.6, T(title))
        pdf.set_xy(x + 5, y + 9)
        pdf.set_font("Helvetica", "", 8.2)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 9, 4, T(desc), align="L")
    y += 22 + 7

    y = heading("What could go on the second line", y)
    uses = ["CCTV & cameras", "Card machines & tills", "Guest Wi-Fi", "Alarms & devices"]
    tw = (CW - 3 * gap) / 4
    for i, u in enumerate(uses):
        x = L + i * (tw + gap)
        pdf.set_fill_color(*purple)
        _box(pdf, x, y, tw, 16)
        pdf.set_fill_color(*teal)
        pdf.ellipse(x + 4, y + 6.5, 3, 3, "F")
        pdf.set_xy(x + 9, y + 5.5)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(tw - 11, 5, T(u))
    y += 16 + 7

    y = heading("Next steps", y)
    nxt = [("10-minute call", "Reply with a good time to speak."),
           ("We plan it with you", "What goes on which line, kept simple."),
           ("Installed & supported", "One local team for it all.")]
    for i, (title, desc) in enumerate(nxt):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 16)
        pdf.set_xy(x + 4, y + 3)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(*purple)
        pdf.cell(cw3 - 8, 4.5, T(f"{i + 1}. {title}"))
        pdf.set_xy(x + 4, y + 8.5)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 8, 3.8, T(desc), align="L")
    pdf.set_xy(L, 263)
    pdf.set_font("Helvetica", "", 6.6)
    pdf.set_text_color(140, 144, 160)
    pdf.multi_cell(CW, 3.2, T("Offer for new customers, for a limited time. Subject to availability at your address;"
                              " terms apply."), align="L")
    _sy_pdf_footer(pdf)


def create_nursery_cctv_pdf(lead: Optional[ScrapedLead]) -> bytes:
    """One page: simple CCTV for nurseries, in line with the new early years guidance."""
    T = sanitize_pdf_text
    purple, teal = BRAND_PURPLE, BRAND_TEAL
    grey, light = (95, 100, 120), (244, 243, 250)
    L, CW, gap = 14, 182, 4
    cw3, cw2, cw4 = (CW - 2 * gap) / 3, (CW - gap) / 2, (CW - 3 * gap) / 4
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(14, 14, 14)
    pdf.add_page()
    _sy_pdf_header(pdf, "CCTV for nurseries & early years settings", lead)

    def heading(text: str, yy: float) -> float:
        pdf.set_xy(L, yy)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*teal)
        pdf.cell(CW, 4, text.upper())
        pdf.set_draw_color(*teal)
        pdf.set_line_width(0.5)
        pdf.line(L, yy + 5.2, L + 10, yy + 5.2)
        return yy + 8

    def card(x, yy, w, h, title, desc):
        pdf.set_fill_color(*light)
        _box(pdf, x, yy, w, h)
        pdf.set_fill_color(*teal)
        pdf.rect(x, yy, 1.6, h, "F")
        pdf.set_xy(x + 5, yy + 3.2)
        pdf.set_font("Helvetica", "B", 9.6)
        pdf.set_text_color(*purple)
        pdf.multi_cell(w - 8, 4.5, T(title), align="L")
        pdf.set_xy(x + 5, pdf.get_y() + 0.8)
        pdf.set_font("Helvetica", "", 8.2)
        pdf.set_text_color(*grey)
        pdf.multi_cell(w - 9, 4, T(desc), align="L")

    y = 58
    pdf.set_fill_color(230, 247, 245)
    _box(pdf, L, y, CW, 26)
    pdf.set_fill_color(*teal)
    pdf.rect(L, y, 1.6, 26, "F")
    pdf.set_xy(L + 6, y + 3.5)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(*purple)
    pdf.cell(CW - 10, 5, "What's changing")
    pdf.set_xy(L + 6, y + 10)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(15, 79, 72)
    pdf.multi_cell(CW - 12, 4.5, T("The Department for Education has published new guidance for early years settings"
                                   " that use CCTV, and is funding a national pilot in up to 90 settings from September"
                                   " 2027. CCTV isn't compulsory, but many settings are reviewing what they have, or"
                                   " planning ahead."), align="L")
    y += 26 + 7

    y = heading("What the new guidance asks for", y)
    for i, (t, d) in enumerate([
            ("Never in intimate care areas", "No cameras covering toilets or nappy changing."),
            ("No blind spots", "Cameras positioned so rooms are properly covered."),
            ("Clear, kept footage", "Good-quality recordings, kept for an appropriate period.")]):
        card(L + i * (cw3 + gap), y, cw3, 22, t, d)
    y += 22 + 7

    y = heading("Our nursery CCTV package, kept simple", y)
    for i, (t, d) in enumerate([
            ("Free site survey", "We walk the setting with you and advise what's needed."),
            ("Designed around your rooms", "Coverage where it helps, never where it shouldn't be."),
            ("Secure, restricted viewing", "Only the people you choose can view or export footage."),
            ("Supported locally", "Installed, maintained and looked after by one team.")]):
        card(L + (i % 2) * (cw2 + gap), y + (i // 2) * 22, cw2, 18, t, d)
    y += 2 * 22 + 5

    y = heading("Set up the right way", y)
    for i, (t, d) in enumerate([
            ("Signage & privacy", "Clear signs and privacy information for parents and staff"),
            ("Set retention", "Footage kept for a set period, then deleted"),
            ("Secure recorder", "Locked down, with no open internet access"),
            ("Fixed-price quote", "Clear pricing before anything is agreed")]):
        x = L + i * (cw4 + gap)
        pdf.set_fill_color(*purple)
        _box(pdf, x, y, cw4, 31)
        pdf.set_fill_color(*teal)
        pdf.ellipse(x + 4, y + 4.5, 3, 3, "F")
        pdf.set_xy(x + 4, y + 9)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(255, 255, 255)
        pdf.multi_cell(cw4 - 8, 4.4, T(t), align="L")
        pdf.set_xy(x + 4, pdf.get_y() + 1)
        pdf.set_font("Helvetica", "", 7.6)
        pdf.set_text_color(190, 184, 230)
        pdf.multi_cell(cw4 - 8, 3.6, T(d), align="L")
    y += 31 + 7

    y = heading("Next steps", y)
    for i, (t, d) in enumerate([("Quick call", "Reply with a good time to speak."),
                                ("Free site survey", "We visit and plan it with you."),
                                ("Clear plan & quote", "No obligation, no jargon.")]):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 16)
        pdf.set_xy(x + 4, y + 3)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(*purple)
        pdf.cell(cw3 - 8, 4.5, T(f"{i + 1}. {t}"))
        pdf.set_xy(x + 4, y + 8.5)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 8, 3.8, T(d), align="L")
    pdf.set_xy(L, 261)
    pdf.set_font("Helvetica", "", 6.6)
    pdf.set_text_color(140, 144, 160)
    pdf.multi_cell(CW, 3.2, T("Sources: Department for Education early years safeguarding announcement and CCTV guidance"
                              " (December 2026); ICO guidance on video surveillance. CCTV is not currently a legal"
                              " requirement for early years settings in England."), align="L")
    _sy_pdf_footer(pdf)
    out = pdf.output()
    return bytes(out) if not isinstance(out, str) else out.encode("latin-1", errors="replace")


def create_broadband_offer_pdf(lead: Optional[ScrapedLead]) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(14, 14, 14)
    pdf.add_page()
    _draw_broadband_page(pdf, lead)
    out = pdf.output()
    return bytes(out) if not isinstance(out, str) else out.encode("latin-1", errors="replace")


def campaign_overview_pdf(lead: Optional[ScrapedLead], vertical_key: str) -> bytes:
    """The PDF attached on the Zoho leads page: per campaign, or the usual sector overview."""
    if active_custom().get("pdf_file"):
        _pf = os.path.join(os.path.dirname(os.path.abspath(globals().get("__file__") or "app.py")),
                           active_custom()["pdf_file"])
        if os.path.exists(_pf):
            with open(_pf, "rb") as fh:
                return fh.read()
    if active_custom():
        return create_custom_pdf(lead)
    if campaign_key() == "cctv":
        return create_cctv_overview_pdf(lead)
    if campaign_key() == "broadband":
        return create_broadband_offer_pdf(lead)
    if campaign_key() == "combo":
        return create_cctv_overview_pdf(lead, with_offer=True)
    if campaign_key() == "nursery":
        return create_nursery_cctv_pdf(lead)
    return create_sector_overview_pdf(lead, vertical_key)


def campaign_pdf_name(company: str, vertical_key: str) -> str:
    part = draft_filename_part(company)
    if is_security():
        return f"{campaign()['pdf_prefix']}_{part}.pdf"
    slug = re.sub(r"[^A-Za-z0-9]+", "_", SECTOR_COPY.get(vertical_key, {}).get("sector_plural", "sector")).strip("_")
    return f"SY_Communications_{slug}_overview_{part}.pdf"


def create_sector_overview_pdf(lead: Optional[ScrapedLead], vertical_key: str) -> bytes:
    """One-page, branded SY Communications solutions overview, personalised to the prospect."""
    copy = SECTOR_COPY.get(vertical_key, SECTOR_COPY["Estate & Lettings Agents"])
    cfg = VERTICAL_PRESETS.get(vertical_key, VERTICAL_PRESETS["Estate & Lettings Agents"])
    sender = get_sender()
    T = sanitize_pdf_text
    purple, purple2, teal = BRAND_PURPLE, BRAND_PURPLE_2, BRAND_TEAL
    ink, grey, light = (30, 30, 46), (95, 100, 120), (244, 243, 250)

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(14, 14, 14)
    pdf.add_page()
    W = 210
    L, R = 14, 196
    CW = R - L

    # ---------- Header band ----------
    pdf.set_fill_color(*purple)
    pdf.rect(0, 0, W, 50, "F")
    pdf.set_fill_color(*purple2)
    pdf.rect(0, 46, W, 4, "F")
    pdf.set_fill_color(*teal)
    pdf.rect(0, 50, W, 1.2, "F")
    # Logo mark: teal circle with 'SY'
    pdf.set_fill_color(*teal)
    pdf.ellipse(L, 13, 14, 14, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(L, 17.5)
    pdf.cell(14, 5, "SY", align="C")
    pdf.set_xy(L + 18, 13)
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(100, 8, "SY Communications")
    pdf.set_xy(L + 18, 21)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(190, 184, 230)
    pdf.cell(100, 5, "Business telecoms, connectivity & security")
    pdf.set_xy(L, 31)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(108, 6, T(f"Phone systems built for {copy['sector_plural']}"), align="L")
    # Prepared-for panel
    if lead:
        pdf.set_fill_color(*purple2)
        _box(pdf, 128, 11, 68, 26)
        pdf.set_xy(132, 14)
        pdf.set_font("Helvetica", "B", 6.5)
        pdf.set_text_color(*teal)
        pdf.cell(60, 4, "PREPARED FOR")
        pdf.set_xy(132, 19)
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(255, 255, 255)
        pdf.multi_cell(61, 4.6, T(lead_display_name(lead)[:60]), align="L")
        pdf.set_xy(132, 30.5)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(190, 184, 230)
        pdf.cell(60, 4, T(pd.Timestamp.now().strftime("%B %Y")))

    # ---------- Intro ----------
    crms = cfg["crms"]
    y = 58
    pdf.set_xy(L, y)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*ink)
    pdf.multi_cell(
        CW, 5.2,
        T(
            f"We connect your phone system directly to {', '.join(crms[:-1])} and {crms[-1]}, so every call"
            " arrives with context, gets logged automatically and never slips through the cracks."
        ),
        align="L",
    )

    def heading(text: str, yy: float) -> float:
        pdf.set_xy(L, yy)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*teal)
        pdf.cell(CW, 4, text.upper())
        pdf.set_draw_color(*teal)
        pdf.set_line_width(0.5)
        pdf.line(L, yy + 5.2, L + 10, yy + 5.2)
        return yy + 8

    # ---------- The challenge (3 cards) ----------
    y = heading("The challenge", pdf.get_y() + 4)
    gap = 4
    cw3 = (CW - 2 * gap) / 3
    for i, (title, desc) in enumerate(copy["challenges"][:3]):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 24)
        pdf.set_xy(x + 4, y + 3.5)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*purple)
        pdf.multi_cell(cw3 - 8, 4.4, T(title), align="L")
        pdf.set_xy(x + 4, pdf.get_y() + 1)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 8, 3.9, T(desc), align="L")
    y += 24 + 5

    # ---------- How we solve it ----------
    y = heading("How we solve it", y)
    pdf.set_xy(L, y)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(*grey)
    pdf.cell(22, 6, "Integrates with:")
    x = L + 23
    pdf.set_font("Helvetica", "B", 8)
    for crm in crms:
        w = pdf.get_string_width(T(crm)) + 7
        pdf.set_draw_color(*teal)
        pdf.set_line_width(0.35)
        pdf.set_text_color(*purple)
        _box(pdf, x, y + 0.5, w, 5.2, style="D", radius=2.6)
        pdf.set_xy(x, y + 0.5)
        pdf.cell(w, 5.2, T(crm), align="C")
        x += w + 2.5
    y += 10
    cw2 = (CW - gap) / 2
    for i, (title, desc) in enumerate(copy["outcomes"][:4]):
        col, row = i % 2, i // 2
        x = L + col * (cw2 + gap)
        yy = y + row * 17
        pdf.set_fill_color(*teal)
        pdf.ellipse(x, yy + 0.5, 7, 7, "F")
        pdf.set_xy(x, yy + 1.8)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(7, 4.4, str(i + 1), align="C")
        pdf.set_xy(x + 10, yy)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(*ink)
        pdf.cell(cw2 - 10, 5, T(title))
        pdf.set_xy(x + 10, yy + 5.5)
        pdf.set_font("Helvetica", "", 8.2)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw2 - 12, 4, T(desc), align="L")
    y += 2 * 17 + 1

    # ---------- Switchover callout ----------
    pdf.set_fill_color(230, 247, 245)
    _box(pdf, L, y, CW, 19)
    pdf.set_fill_color(*teal)
    pdf.rect(L, y, 1.6, 19, "F")
    pdf.set_xy(L + 6, y + 3)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(*purple)
    pdf.cell(CW - 10, 5, "The analogue switch-off is coming: January 2027")
    pdf.set_xy(L + 6, y + 8.5)
    pdf.set_font("Helvetica", "", 8.2)
    pdf.set_text_color(*grey)
    pdf.multi_cell(
        CW - 12, 4,
        "BT is retiring the traditional phone network. If you still rely on analogue or ISDN lines, moving now"
        " means you choose the timing, and you upgrade to a system that works with your software.",
        align="L",
    )
    y += 19 + 5

    # ---------- One partner + Why us (two columns) ----------
    y0 = y
    heading("One partner for your technology", y)
    yy = y + 8
    for i, item in enumerate(EVERYTHING_WE_DO):
        pdf.set_fill_color(*teal)
        pdf.ellipse(L, yy + i * 6 + 1.6, 2, 2, "F")
        pdf.set_xy(L + 4, yy + i * 6)
        pdf.set_font("Helvetica", "", 8.3)
        pdf.set_text_color(*ink)
        pdf.cell(80, 5, T(item))

    xw = L + CW / 2 + 4
    pdf.set_xy(xw, y0)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(*teal)
    pdf.cell(80, 4, "WHY SY COMMUNICATIONS")
    pdf.set_draw_color(*teal)
    pdf.line(xw, y0 + 5.2, xw + 10, y0 + 5.2)
    why = [
        ("Local to you", "A Shrewsbury-based team you can actually speak to."),
        ("One point of contact", "From first survey through installation and aftercare."),
        ("Built around your software", "We set up the integration around how your team works."),
        ("Clear, no-obligation quotes", "Straightforward pricing before you commit to anything."),
    ]
    yy = y0 + 8
    for title, desc in why:
        pdf.set_xy(xw, yy)
        pdf.set_font("Helvetica", "B", 8.3)
        pdf.set_text_color(*ink)
        pdf.cell(80, 4.2, T(title))
        pdf.set_xy(xw, yy + 4.2)
        pdf.set_font("Helvetica", "", 7.8)
        pdf.set_text_color(*grey)
        pdf.cell(80, 4, T(desc))
        yy += 9
    y = max(yy, y0 + 8 + 6 * 6) + 3

    # ---------- Next steps ----------
    if y > 250:  # Safety: never collide with the footer
        y = 250
    y = heading("Next steps", y)
    steps = [
        ("15-minute call", "A quick chat about your team, lines and software."),
        ("Free review", "We look at your current setup and contracts."),
        ("Tailored quote", "A clear, no-obligation proposal."),
    ]
    for i, (title, desc) in enumerate(steps):
        x = L + i * (cw3 + gap)
        pdf.set_fill_color(*light)
        _box(pdf, x, y, cw3, 16)
        pdf.set_xy(x + 4, y + 3)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*purple)
        pdf.cell(cw3 - 8, 4.5, T(f"{i + 1}. {title}"))
        pdf.set_xy(x + 4, y + 8.3)
        pdf.set_font("Helvetica", "", 7.6)
        pdf.set_text_color(*grey)
        pdf.multi_cell(cw3 - 8, 3.6, T(desc), align="L")

    # ---------- Footer band ----------
    pdf.set_fill_color(*purple)
    pdf.rect(0, 272, W, 25, "F")
    pdf.set_fill_color(*teal)
    pdf.rect(0, 272, W, 1.2, "F")
    pdf.set_xy(L, 277)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(255, 255, 255)
    contact_name = sender.get("name") or "Talk to our team"
    pdf.cell(90, 5, T(contact_name + (f"  |  {sender['title']}" if sender.get("name") and sender.get("title") else "")))
    pdf.set_xy(L, 283)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(190, 184, 230)
    pdf.cell(
        CW, 5,
        T("  |  ".join(x for x in (sender.get("phone"), sender.get("email"), sender.get("website")) if x)),
    )
    pdf.set_xy(L, 288.5)
    pdf.set_font("Helvetica", "", 7.2)
    pdf.cell(CW, 4, T(sender.get("address", "")))

    out = pdf.output()
    return bytes(out) if not isinstance(out, str) else out.encode("latin-1", errors="replace")


class LeadDossierPDF(FPDF):

    def header(self):
        self.set_fill_color(30, 41, 59)  # Dark slate header bar
        self.rect(0, 0, 210, 14, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 9)
        self.set_xy(12, 3)
        self.cell(
            0,
            8,
            "SY COMMUNICATIONS | CONFIDENTIAL LEAD RECORD",
            ln=0,
        )
        self.ln(14)

    def footer(self):
        self.set_y(-10)
        self.set_font("Helvetica", "", 7.5)
        self.set_text_color(148, 163, 184)
        self.cell(
            0,
            6,
            "Confidential lead record - Generated for internal sales review",
            0,
            0,
            "C",
        )


def create_pdf_dossier(
    lead: ScrapedLead,
    vertical_name: str,
    pitch_text: str,
    target_crms: List[str],
) -> bytes:
    pdf = LeadDossierPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    contact_name, contact_role = infer_contact_name_and_role(
        lead, vertical_name
    )

    # 1. PRIMARY CONTACT CARD
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 4, "PRIMARY CONTACT", ln=True)

    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 7, sanitize_pdf_text(contact_name), ln=True)

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(71, 85, 105)
    primary_email = pick_primary_email(lead, contact_name) or "Email TBD"
    primary_phone = (
        lead.phones_found[0] if lead.phones_found else "Phone TBD"
    )
    contact_sub = f"{contact_role} - {primary_email} - {primary_phone}"
    pdf.cell(0, 5, sanitize_pdf_text(contact_sub), ln=True)

    pdf.ln(3)

    # 2. FIRM CARD
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 4, "TARGET FIRM", ln=True)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 6, sanitize_pdf_text(lead.company_name[:55]), ln=True)

    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(71, 85, 105)
    addr_line = lead.registered_address or "Address not listed"
    site_line = lead.website_url or "Website not specified"
    pdf.cell(
        0,
        5,
        sanitize_pdf_text(
            f"{vertical_name} - {addr_line[:65]} - Company"
            f" #{lead.company_number or 'N/A'}"
        ),
        ln=True,
    )
    pdf.cell(0, 5, sanitize_pdf_text(f"Domain: {site_line}"), ln=True)

    if lead.site_meta_description:
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(100, 116, 139)
        pdf.multi_cell(
            190, 4, sanitize_pdf_text(f'"{lead.site_meta_description[:200]}"')
        )

    pdf.ln(2)
    pdf.set_draw_color(226, 232, 240)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    # 3. CORE INTEGRATION HOOK
    vert_cfg = VERTICAL_PRESETS.get(
        vertical_name, VERTICAL_PRESETS["Estate & Lettings Agents"]
    )
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 4, "SYSTEM INTEGRATION HOOK", ln=True)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(2, 132, 199)  # Highlighted blue
    crms_headline = f"{vert_cfg['primary_hook']} (confirm which)"
    pdf.cell(0, 5, sanitize_pdf_text(crms_headline), ln=True)

    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(51, 65, 85)
    for bullet in vert_cfg["pitch_bullets"]:
        pdf.cell(0, 4.5, sanitize_pdf_text(f"- {bullet}"), ln=True)

    pdf.ln(3)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    # 4. TAILORED OUTREACH EMAIL DRAFT
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 4, "READY-TO-SEND OUTREACH EMAIL COPY", ln=True)

    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_font("Courier", "", 8)
    pdf.set_text_color(15, 23, 42)

    clean_pitch = sanitize_pdf_text(pitch_text)
    pdf.multi_cell(190, 4.2, clean_pitch, border=1, fill=True)

    output = pdf.output()
    if isinstance(output, str):
        return output.encode("latin-1", errors="replace")
    elif isinstance(output, bytearray):
        return bytes(output)
    return output


# ==========================================
# 3b. SENT LOG (remembers who's been emailed, across sessions)
# ==========================================


def _secret_value(key: str, default: str = "") -> str:
    try:
        return str(st.secrets.get(key, default) or default)
    except Exception:
        return default


class SentLog:
    """Stores {company_number: record} of firms that have been emailed.

    Permanent: a JSON file in a private GitHub repo (set GITHUB_TOKEN + GITHUB_REPO in Secrets).
    Fallback: a local file, which Streamlit Cloud wipes whenever the app restarts or redeploys.
    """

    def __init__(self, path_secret: str = "GITHUB_LOG_PATH", default_path: str = "sent_log.json",
                 local_name: str = ".sent_log.json") -> None:
        self.token = _secret_value("GITHUB_TOKEN")
        self.repo = _secret_value("GITHUB_REPO")  # e.g. "sammyatt2010-hub/prospect-engine-data"
        self.branch = _secret_value("GITHUB_BRANCH", "main")
        self.path = _secret_value(path_secret, default_path)
        self.backend = "github" if (self.token and self.repo) else "local"
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        except NameError:
            base_dir = os.getcwd()
        self.local_path = os.path.join(base_dir, local_name)
        self.last_error: Optional[str] = None

    # ---------- GitHub backend ----------
    def _url(self) -> str:
        return f"https://api.github.com/repos/{self.repo}/contents/{self.path}"

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def _gh_read(self) -> Tuple[Dict[str, Any], Optional[str]]:
        resp = requests.get(self._url(), headers=self._headers(), params={"ref": self.branch}, timeout=10)
        if resp.status_code == 404:
            return {}, None  # File doesn't exist yet; first write creates it
        if resp.status_code != 200:
            raise RuntimeError(self._describe(resp.status_code))
        payload = resp.json()
        size = int(payload.get("size") or 0)
        if payload.get("encoding") == "none" or (not payload.get("content") and size > 0):
            # Over 1 MB: GitHub leaves "content" out, so fetch the raw file (up to 100 MB)
            raw = requests.get(self._url(), headers={**self._headers(), "Accept": "application/vnd.github.raw+json"},
                               params={"ref": self.branch}, timeout=60)
            if raw.status_code != 200:
                raise RuntimeError(f"Couldn't read {self.path} from GitHub ({raw.status_code}). Nothing was changed.")
            content = raw.content.decode("utf-8-sig").strip()
        else:
            content = base64.b64decode(payload.get("content", "") or b"").decode("utf-8-sig").strip()
        if (not content or content in ("[]", "null")) and size > 4:
            raise RuntimeError(f"Couldn't read {self.path} from GitHub. Nothing was changed.")  # Never overwrite it
        if not content or content in ("[]", "null"):
            return {}, payload.get("sha")  # Emptied by hand on GitHub: treat as a fresh start
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            raise RuntimeError(f"{self.path} on GitHub isn't valid JSON. Replace its contents with {{}} to start fresh.")
        return (data if isinstance(data, dict) else {}), payload.get("sha")

    def _gh_write(self, data: Dict[str, Any], sha: Optional[str], message: str) -> int:
        body: Dict[str, Any] = {
            "message": message,
            "content": base64.b64encode(json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")).decode("ascii"),
            "branch": self.branch,
        }
        if sha:
            body["sha"] = sha
        resp = requests.put(self._url(), headers=self._headers(), json=body, timeout=12)
        return resp.status_code

    @staticmethod
    def _describe(code: int) -> str:
        return {
            401: "GitHub rejected the token (401). Check GITHUB_TOKEN in Secrets.",
            403: "GitHub token lacks permission (403). It needs Contents: Read and write on the repo.",
            404: "GitHub repo not found (404). Check GITHUB_REPO in Secrets.",
        }.get(code, f"GitHub returned an error ({code}).")

    # ---------- History (to restore records lost by the old 1 MB bug) ----------
    def _api(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        resp = requests.get(f"https://api.github.com/repos/{self.repo}{path}", headers=self._headers(),
                            params=params, timeout=60)
        if resp.status_code != 200:
            raise RuntimeError(self._describe(resp.status_code))
        return resp.json()

    def versions(self, days: int = 45, max_commits: int = 1500, progress=None) -> List[Dict[str, Any]]:
        """Every saved version of this log in the last `days`, newest first: {sha, when, size, blob}."""
        since = (datetime.now(ZoneInfo("Europe/London")) - timedelta(days=days)).isoformat(timespec="seconds")
        commits: List[Dict[str, Any]] = []
        for page in range(1, max_commits // 100 + 1):
            batch = self._api("/commits", {"path": self.path, "sha": self.branch, "since": since, "per_page": 100,
                                           "page": page}) or []
            commits += batch
            if len(batch) < 100:
                break
        out = []
        for n, c in enumerate(commits, 1):
            tree = self._api(f"/git/trees/{c['commit']['tree']['sha']}", {"recursive": "1"})
            entry = next((t for t in tree.get("tree") or [] if t.get("path") == self.path), None)
            if entry:
                out.append({"sha": c["sha"], "when": c["commit"]["committer"]["date"], "size": int(entry.get("size") or 0),
                            "blob": entry["sha"]})
            if progress:
                progress(n / max(len(commits), 1))
        return out

    def read_blob(self, blob_sha: str) -> Dict[str, Any]:
        data = self._api(f"/git/blobs/{blob_sha}")
        content = base64.b64decode(data.get("content") or b"").decode("utf-8-sig").strip()
        try:
            out = json.loads(content) if content and content not in ("[]", "null") else {}
        except json.JSONDecodeError:
            return {}
        return out if isinstance(out, dict) else {}

    def lost_records(self, progress=None) -> Tuple[Dict[str, Any], int]:
        """Records in an earlier, bigger version that the current log no longer has. ({key: record}, versions checked)."""
        vers = self.versions(progress=progress)
        # A version followed by a much smaller one was wiped by the old bug: its records are worth getting back
        peaks = [vers[i] for i in range(1, len(vers)) if vers[i]["size"] > 2000 and vers[i - 1]["size"] < vers[i]["size"] * 0.8]
        current = self._gh_read()[0]
        lost: Dict[str, Any] = {}
        for v in reversed(peaks):  # Oldest first, so the newest copy of each record wins
            for k, rec in self.read_blob(v["blob"]).items():
                if k not in current:
                    lost[k] = rec
        return lost, len(vers)

    # ---------- Local backend ----------
    def _local_read(self) -> Dict[str, Any]:
        try:
            with open(self.local_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
                return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _local_write(self, data: Dict[str, Any]) -> None:
        tmp = self.local_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, sort_keys=True)
        os.replace(tmp, self.local_path)

    # ---------- Public API ----------
    def load(self) -> Dict[str, Any]:
        self.last_error = None
        try:
            return self._gh_read()[0] if self.backend == "github" else self._local_read()
        except Exception as exc:  # Never let the log break the app
            self.last_error = str(exc) if isinstance(exc, RuntimeError) else f"Couldn't load sent log ({exc.__class__.__name__})."
            return {}

    def apply(self, changes: Dict[str, Optional[Dict[str, Any]]], message: str) -> Dict[str, Any]:
        """Applies {company_number: record or None (= un-mark)} and returns the latest full log.
        Re-reads before writing, so two people using the app at once don't overwrite each other."""
        self.last_error = None

        def merge(data: Dict[str, Any]) -> Dict[str, Any]:
            for key, record in changes.items():
                if record is None:
                    data.pop(key, None)
                else:
                    data[key] = record
            return data

        if self.backend == "local":
            data = merge(self._local_read())
            self._local_write(data)
            return data

        for _attempt in range(3):
            data, sha = self._gh_read()
            data = merge(data)
            status = self._gh_write(data, sha, message)
            if status in (200, 201):
                return data
            if status not in (409, 422):  # 409/422 = someone else saved first; re-read and retry
                raise RuntimeError(self._describe(status))
        raise RuntimeError("GitHub was busy saving the sent log. Please try again.")


def now_uk() -> datetime:
    try:
        return datetime.now(ZoneInfo("Europe/London"))
    except Exception:
        return datetime.now()


def sent_label(record: Optional[Dict[str, Any]]) -> str:
    """'✓ 25 Sep' for the tables."""
    if not record:
        return ""
    try:
        return "✓ " + datetime.fromisoformat(record.get("sent_at", "")).strftime("%d %b").lstrip("0")
    except ValueError:
        return "✓ Sent"


# ------------------------------------------------------------------
# Batch export: a zip of ready-to-send Outlook drafts
# ------------------------------------------------------------------


def draft_filename_part(company_name: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", friendly_company_name(company_name)).strip("_") or "firm"


def build_lead_list_csv(items: List[Dict[str, Any]], log: Dict[str, Any]) -> bytes:
    """Spreadsheet of every selected firm, including those with no email (for phoning)."""
    rows = []
    for item in items:
        lead: ScrapedLead = item["lead"]
        cn = lead.company_number or ""
        contact, role = infer_contact_name_and_role(lead, item["vertical"])
        directors = [display_officer_name(o.name) for o in lead.officers if o.raw_role in DECISION_MAKER_ROLES]
        rec = log.get(lead.crm_id or cn)
        rows.append({
            "Status": (f"{rec.get('status') or 'Emailed'} {sent_label(rec)[2:]}" if rec
                       else "Opted out of email" if lead.email_opt_out
                       else "Ready to email" if item.get("to") else "No email"),
            "Zoho Record Id": lead.crm_id or "",
            "Zoho status": lead.crm_status or "",
            "Firm": lead.company_name,
            "Trading name": getattr(lead, "trading_name", None) or "",
            "Company number": cn,
            "Sector": item["vertical"],
            "Contact": contact,
            "Contact role": role,
            "Email": item.get("to", ""),
            "Other emails": "; ".join(e for e in lead.emails_found if e != item.get("to")),
            "Phone": (lead.phones_found or [""])[0],
            "Other phones": "; ".join(lead.phones_found[1:]),
            "Directors": "; ".join(directors),
            "Website": lead.website_url or "",
            "Website match": (lead.website_confidence or "") if lead.website_url else "Not found",
            "Registered office": lead.registered_address or "",
            "Email subject": item.get("subject", "") if item.get("to") else "",
        })
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")  # utf-8-sig = opens cleanly in Excel


ZOHO_IMPORT_COLUMNS = ["Record Id", "Company", "Website", "Phone", "Email", "First Name", "Last Name", "Title"]


def build_zoho_update_csv(items: List[Dict[str, Any]]) -> Tuple[bytes, int]:
    """CSV for Zoho's Import > Update existing leads (matched on Record Id). Only blank Zoho fields are filled."""
    rows = []
    for item in items:
        lead: ScrapedLead = item["lead"]
        if not lead.crm_id:
            continue
        upd = zoho_updates(lead, item)
        if upd:
            rows.append({"Record Id": f"zcrm_{lead.crm_id}" if not lead.crm_id.startswith("zcrm_") else lead.crm_id,
                         "Company": lead.company_name, **upd})
    df = pd.DataFrame(rows, columns=ZOHO_IMPORT_COLUMNS)
    return df.to_csv(index=False).encode("utf-8-sig"), len(rows)


def build_drafts_zip(items: List[Dict[str, Any]], attach_overview: bool) -> Tuple[bytes, int, List[str]]:
    """items: queue items with lead/vertical/to/subject/body. Returns (zip_bytes, drafts_written, skipped_names)."""
    buf = io.BytesIO()
    written, skipped = 0, []
    summary = io.StringIO()
    summary.write("Firm,Company number,To,Contact,Subject,Website,Website match\n")
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in items:
            lead: ScrapedLead = item["lead"]
            if not item.get("to"):
                skipped.append(lead_display_name(lead))
                continue
            written += 1
            part = draft_filename_part(lead.company_name)
            attachments = None
            if attach_overview:
                sector_slug = re.sub(
                    r"[^A-Za-z0-9]+", "_",
                    SECTOR_COPY.get(item["vertical"], {}).get("sector_plural", "sector"),
                ).strip("_")
                attachments = [(
                    campaign_pdf_name(lead.company_name, item["vertical"]),
                    campaign_overview_pdf(lead, item["vertical"]),
                )]
            eml = build_eml_draft(item["to"], item["subject"], item["body"], attachments=attachments)
            zf.writestr(f"{written:02d}_{part}.eml", eml)
            contact, _ = infer_contact_name_and_role(lead, item["vertical"])
            row = [lead.company_name, lead.company_number or "", item["to"], contact,
                   item["subject"], lead.website_url or "", lead.website_confidence or "Not found"]
            summary.write(",".join('"' + str(v).replace('"', '""') + '"' for v in row) + "\n")
        zf.writestr("_summary.csv", summary.getvalue())
    return buf.getvalue(), written, skipped


# ==========================================
# 3c. ZOHO CRM CONNECTOR (read-only in phase 1)
# ==========================================

ZOHO_LEAD_FIELDS = [
    "First_Name", "Last_Name", "Company", "Email", "Phone", "Mobile", "Website", "Designation",
    "Lead_Status", "Lead_Source", "Industry", "Street", "City", "State", "Zip_Code", "Country",
    "Email_Opt_Out", "Created_Time", "Modified_Time", "Last_Activity_Time", "Description",
]
ZOHO_MAX_LEADS = 10000
ZOHO_PAGE = 2000  # COQL maximum per call
# Daily sending: Zoho's limit is 3,000 emails a day, shared by every user and app on the account. This app keeps to a
# safer daily cap and sends in batches (both shared settings, changed on the Pick today's leads page).
SEND_DAILY_OPTIONS = [500, 1000, 1500, 2000, 2500, 3000]
SEND_DAILY_DEFAULT = 1500
SEND_BATCH_OPTIONS = [50, 100, 250]
SEND_BATCH_DEFAULT = 250
ZOHO_SCOPE = ("ZohoCRM.modules.leads.ALL,ZohoCRM.modules.notes.CREATE,ZohoCRM.coql.READ,"
              "ZohoCRM.settings.fields.READ,ZohoCRM.org.READ,ZohoCRM.send_mail.leads.CREATE,"
              "ZohoCRM.Files.CREATE,ZohoCRM.settings.emails.READ,ZohoCRM.settings.tags.READ,"
              "ZohoCRM.modules.accounts.READ,ZohoCRM.modules.contacts.READ")
ZOHO_FIELD_API = {"Website": "Website", "Phone": "Phone", "Email": "Email",
                  "First Name": "First_Name", "Last Name": "Last_Name", "Title": "Designation"}


NO_VALUE = "(blank)"


class ZohoError(RuntimeError):
    pass


class ZohoCRM:
    """Minimal Zoho CRM v8 client using a Self Client refresh token (EU data centre by default)."""

    def __init__(self) -> None:
        self.client_id = _secret_value("ZOHO_CLIENT_ID")
        self.client_secret = _secret_value("ZOHO_CLIENT_SECRET")
        self.refresh_token = _secret_value("ZOHO_REFRESH_TOKEN")
        self.accounts_url = _secret_value("ZOHO_ACCOUNTS_URL", "https://accounts.zoho.eu").rstrip("/")
        self.api_domain = _secret_value("ZOHO_API_DOMAIN", "https://www.zohoapis.eu").rstrip("/")
        self.crm_url = _secret_value("ZOHO_CRM_URL", "https://crm.zoho.eu").rstrip("/")
        self.configured = bool(self.client_id and self.client_secret and self.refresh_token)
        # Client ID + secret in Secrets but no refresh token yet: the app can do the one-off swap itself
        self.can_setup = bool(self.client_id and self.client_secret) and not self.refresh_token

    # ---------- one-off setup: swap a Self Client code for a refresh token ----------
    def exchange_code(self, code: str) -> Dict[str, str]:
        """Returns {'refresh_token': ...} or {'error': plain-English reason}."""
        try:
            resp = requests.post(
                f"{self.accounts_url}/oauth/v2/token",
                data={"grant_type": "authorization_code", "client_id": self.client_id,
                      "client_secret": self.client_secret, "code": code.strip()},
                timeout=15,
            )
            data = resp.json()
        except requests.exceptions.RequestException as exc:
            return {"error": f"Couldn't reach Zoho ({exc.__class__.__name__}). Try again in a moment."}
        except ValueError:
            return {"error": f"Zoho sent an unreadable reply (HTTP {resp.status_code}). Check the Self Client is on api-console.zoho.eu."}
        if data.get("refresh_token"):
            return {"refresh_token": data["refresh_token"]}
        if data.get("access_token"):
            return {"error": "Zoho gave a short-lived token but no refresh token. Generate a new code and try again."}
        err = str(data.get("error") or f"HTTP {resp.status_code}")
        hints = {
            "invalid_code": "The code has expired or was already used. Codes last only a few minutes and work once, so generate a fresh one and paste it straight in.",
            "invalid_client": "Zoho doesn't recognise ZOHO_CLIENT_ID. Copy it again from the Self Client's Client Secret tab. If the Self Client was made on api-console.zoho.com (not .eu), make a new one on api-console.zoho.eu.",
            "invalid_client_secret": "ZOHO_CLIENT_SECRET doesn't match the client ID. Copy it again from the Self Client's Client Secret tab (watch for stray spaces).",
        }
        return {"error": f"Zoho said: {err}. " + hints.get(err, "Generate a fresh code and try again. If it keeps failing, check the client ID and secret in Secrets.")}

    # ---------- auth ----------
    def _token(self, force: bool = False) -> str:
        cached = st.session_state.get("zoho_token")
        if cached and not force and cached[1] > time.time() + 60:
            return cached[0]
        try:
            resp = requests.post(
                f"{self.accounts_url}/oauth/v2/token",
                params={"refresh_token": self.refresh_token, "client_id": self.client_id,
                        "client_secret": self.client_secret, "grant_type": "refresh_token"},
                timeout=12,
            )
            data = resp.json()
        except requests.exceptions.RequestException as exc:
            raise ZohoError(f"Couldn't reach Zoho to sign in ({exc.__class__.__name__}).")
        except ValueError:
            raise ZohoError("Zoho sent an unreadable sign-in response.")
        if "access_token" not in data:
            err = data.get("error", "unknown error")
            hint = {
                "invalid_code": "The refresh token is invalid or was revoked. Generate a new one in api-console.zoho.eu.",
                "invalid_client": "ZOHO_CLIENT_ID / ZOHO_CLIENT_SECRET don't match. Check them in Secrets.",
            }.get(err, "Check the Zoho secrets and that the Self Client is in the EU data centre.")
            raise ZohoError(f"Zoho sign-in failed ({err}). {hint}")
        if data.get("api_domain"):
            self.api_domain = data["api_domain"].rstrip("/")
        st.session_state["zoho_token"] = (data["access_token"], time.time() + int(data.get("expires_in", 3600)))
        return data["access_token"]

    def _request(self, method: str, path: str, **kwargs) -> Optional[Dict[str, Any]]:
        for attempt in (0, 1):
            headers = {"Authorization": f"Zoho-oauthtoken {self._token(force=attempt == 1)}"}
            try:
                resp = requests.request(method, f"{self.api_domain}{path}", headers=headers, timeout=20, **kwargs)
            except requests.exceptions.RequestException as exc:
                raise ZohoError(f"Couldn't reach Zoho CRM ({exc.__class__.__name__}).")
            if resp.status_code == 204:
                return None  # No records
            try:
                body = resp.json()
            except ValueError:
                body = {}
            code = str(body.get("code", ""))
            if resp.status_code == 401 and code in ("INVALID_TOKEN", "AUTHENTICATION_FAILURE") and attempt == 0:
                continue  # Token expired early: refresh once and retry
            if resp.status_code >= 400:
                row = (body.get("data") or [{}])[0] if isinstance(body.get("data"), list) else {}
                code = code or str(row.get("code", ""))
                msg = body.get("message") or row.get("message") or code or f"HTTP {resp.status_code}"
                if code == "OAUTH_SCOPE_MISMATCH":
                    msg = "The Zoho token is missing a permission. Regenerate it with the scopes listed in the setup notes."
                raise ZohoError(f"Zoho CRM error: {msg}")
            return body
        raise ZohoError("Zoho CRM rejected the sign-in.")

    # ---------- reads ----------
    def lead_fields(self) -> Dict[str, Dict[str, Any]]:
        body = self._request("GET", "/crm/v8/settings/fields", params={"module": "Leads"}) or {}
        return {f["api_name"]: f for f in body.get("fields", [])}

    def lead_statuses(self, fields: Dict[str, Dict[str, Any]]) -> List[str]:
        values = (fields.get("Lead_Status") or {}).get("pick_list_values") or []
        out = [v.get("actual_value") or v.get("display_value") for v in values]
        return [v for v in out if v and v != "-None-"]

    def org_domain(self) -> Optional[str]:
        try:
            body = self._request("GET", "/crm/v8/org") or {}
            org = (body.get("org") or [{}])[0]
            return org.get("domain_name")
        except ZohoError:
            return None

    def lead_tags(self, ids: List[str]) -> Dict[str, List[str]]:
        """{lead id: [tag names]}, read 100 leads per call, several calls at once."""
        chunks = [ids[i:i + 100] for i in range(0, len(ids), 100)]
        token = self._token()  # Sign in once up front (the threads below can't touch the page)

        def _one(chunk: List[str]) -> Dict[str, List[str]]:
            try:
                resp = requests.request("GET", f"{self.api_domain}/crm/v8/Leads",
                                        headers={"Authorization": f"Zoho-oauthtoken {token}"},
                                    params={"ids": ",".join(chunk), "fields": "Tag"}, timeout=25)
            except requests.exceptions.RequestException as exc:
                raise ZohoError(f"Couldn't reach Zoho CRM ({exc.__class__.__name__}).")
            if resp.status_code == 204:
                return {}
            if resp.status_code >= 400:
                raise ZohoError(f"Zoho CRM error reading tags (HTTP {resp.status_code}).")
            out: Dict[str, List[str]] = {}
            for r in (resp.json() or {}).get("data") or []:
                out[str(r.get("id"))] = [str(t.get("name") if isinstance(t, dict) else t) for t in (r.get("Tag") or [])]
            return out

        result: Dict[str, List[str]] = {}
        with ThreadPoolExecutor(max_workers=6) as pool:
            for part in pool.map(_one, chunks):
                result.update(part)
        return result

    @staticmethod
    def picklist_values(fields: Dict[str, Dict[str, Any]], api_name: str) -> List[str]:
        """Options as people see them in Zoho (display value), e.g. every Lead Source."""
        values = (fields.get(api_name) or {}).get("pick_list_values") or []
        out = [v.get("display_value") or v.get("actual_value") for v in values]
        return [v for v in dict.fromkeys(out) if v and v != "-None-"]

    @staticmethod
    def picklist_spellings(fields: Dict[str, Dict[str, Any]], api_name: str, chosen: List[str]) -> List[str]:
        """Every way Zoho may store the chosen options (display and actual value differ if an option was renamed)."""
        out = list(chosen)
        for v in (fields.get(api_name) or {}).get("pick_list_values") or []:
            if (v.get("display_value") in chosen or v.get("actual_value") in chosen):
                out += [x for x in (v.get("display_value"), v.get("actual_value")) if x]
        return list(dict.fromkeys(out))

    def leads(self, statuses: List[str], available: Dict[str, Any],
              sources: Optional[List[str]] = None, email_only: bool = False,
              order_by: str = "Created_Time", extra_fields: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """All leads in the given statuses (and Lead Sources, if any picked), up to ZOHO_MAX_LEADS, via COQL.
        NO_VALUE in either list also includes leads where that field is blank."""
        fields = [f for f in ZOHO_LEAD_FIELDS if not available or f in available]
        fields += [f for f in (extra_fields or []) if f and f not in fields and (not available or f in available)]

        def _cond(field: str, picked: List[str]) -> str:
            real = [x for x in picked if x != NO_VALUE]
            quoted = ", ".join("'" + x.replace("'", "\\'") + "'" for x in self.picklist_spellings(available, field, real))
            parts = ([f"{field} in ({quoted})"] if real else []) + ([f"{field} is null"] if NO_VALUE in picked else [])
            return parts[0] if len(parts) == 1 else f"({parts[0]} or {parts[1]})"

        where = _cond("Lead_Status", statuses)
        if sources:
            where = f"({where} and {_cond('Lead_Source', sources)})"
        if email_only:  # Same as MY PA: only leads that already have an email address in Zoho
            where = f"({where} and Email is not null)"
        out: List[Dict[str, Any]] = []
        offset = 0
        while offset < ZOHO_MAX_LEADS:
            query = (f"select {', '.join(fields)} from Leads where {where} "
                     f"order by {order_by} desc limit {offset}, {ZOHO_PAGE}")
            try:
                body = self._request("POST", "/crm/v8/coql", json={"select_query": query})
            except ZohoError:
                if out:  # Keep what we have if a later page fails
                    break
                raise
            if not body:
                break
            out.extend(body.get("data") or [])
            if not (body.get("info") or {}).get("more_records"):
                break
            offset += ZOHO_PAGE
        return out

    def records(self, module: str, fields: List[str], where: str, cap: int = 20000) -> List[Dict[str, Any]]:
        """Every record of a module (e.g. Accounts, Contacts) with these fields, via COQL, newest first."""
        out: List[Dict[str, Any]] = []
        offset = 0
        while offset < cap:
            query = (f"select {', '.join(fields)} from {module} where {where} "
                     f"order by Modified_Time desc limit {offset}, {ZOHO_PAGE}")
            body = self._request("POST", "/crm/v8/coql", json={"select_query": query})
            if not body:
                break
            out.extend(body.get("data") or [])
            if not (body.get("info") or {}).get("more_records"):
                break
            offset += ZOHO_PAGE
        return out

    # ---------- writes (phase 2): send, fill blanks, notes ----------
    @staticmethod
    def _row_result(body: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        row = ((body or {}).get("data") or [{}])[0]
        if row.get("status") != "success":
            msg = row.get("message") or row.get("code") or "unknown error"
            raise ZohoError(f"Zoho CRM error: {msg}")
        return row.get("details") or {}

    def from_addresses(self) -> List[Dict[str, Any]]:
        body = self._request("GET", "/crm/v8/settings/emails/actions/from_addresses") or {}
        return [a for a in body.get("from_addresses", []) if a.get("email")]

    def upload_file(self, filename: str, data: bytes) -> str:
        body = self._request("POST", "/crm/v8/files", files={"file": (filename, data, "application/pdf")})
        return self._row_result(body)["id"]

    def send_mail(self, record_id: str, sender: Dict[str, Any], to_email: str, to_name: str,
                  subject: str, html: str, attachment_ids: Optional[List[str]] = None) -> str:
        mail: Dict[str, Any] = {
            "from": {"user_name": sender.get("user_name") or "", "email": sender["email"]},
            "to": [{"user_name": to_name or "", "email": to_email}],
            "subject": subject, "content": html, "mail_format": "html",
        }
        if sender.get("type") == "org_email":
            mail["org_email"] = True
        if attachment_ids:
            mail["attachments"] = [{"id": a} for a in attachment_ids]
        body = self._request("POST", f"/crm/v8/Leads/{record_id}/actions/send_mail", json={"data": [mail]})
        return self._row_result(body).get("message_id", "")

    def update_lead(self, record_id: str, fields: Dict[str, Any]) -> None:
        if fields:
            self._row_result(self._request("PUT", "/crm/v8/Leads", json={"data": [dict(fields, id=record_id)]}))

    def add_note(self, record_id: str, title: str, content: str) -> None:
        note = {"Note_Title": title, "Note_Content": content,
                "Parent_Id": {"module": {"api_name": "Leads"}, "id": record_id}}
        self._row_result(self._request("POST", f"/crm/v8/Leads/{record_id}/Notes", json={"data": [note]}))

    def record_url(self, record_id: str) -> str:
        dom = st.session_state.get("zoho_org_domain")
        return f"{self.crm_url}/crm/{dom}/tab/Leads/{record_id}" if dom else f"{self.crm_url}/crm/tab/Leads/{record_id}"


ZOHO = ZohoCRM()

# Words that point a lead at one of our sector pitches
SECTOR_KEYWORDS = {
    "Estate & Lettings Agents": ("estate agent", "estates", "lettings", "letting", "property", "properties", "homes", "real estate"),
    "Dental Practices": ("dental", "dentist", "orthodont", "smile", "teeth"),
    "Solicitors & Legal Practices": ("solicitor", "law", "legal", "lawyer", "conveyancing", "barrister"),
    "Accountants & Auditors": ("accountant", "accounting", "accountancy", "tax", "bookkeeping", "audit", "payroll"),
    "General Medical Clinics": ("clinic", "medical", "surgery", "health", "physio", "doctor", "gp "),
}
SECTOR_KEYWORDS = {**NEW_KEYWORDS, **SECTOR_KEYWORDS}  # Specific sectors are checked first
SECTOR_KEYWORDS = {"Nurseries & Childcare": ("day nursery", "nursery school", "nurseries", " nursery", "childcare",
                                             "child care", "pre-school", "preschool", "pre school", "day care",
                                             "daycare", "montessori", "kindergarten", "early years", "playgroup",
                                             "creche", "crèche", "childminder", "out of school club",
                                             "after school club"),
                   **SECTOR_KEYWORDS}  # Checked before "care services" etc.


# Companies House SIC code prefixes for each pitch
SIC_SECTOR_PREFIXES = {
    "683": "Estate & Lettings Agents", "8623": "Dental Practices", "691": "Solicitors & Legal Practices",
    "692": "Accountants & Auditors", "8621": "General Medical Clinics", "8622": "General Medical Clinics",
    "869": "General Medical Clinics", "8891": "Nurseries & Childcare", "8510": "Nurseries & Childcare",
}


def sector_from_sic(sic_codes: List[str]) -> Optional[str]:
    for code in sic_codes or []:
        for prefix, sector in SIC_SECTOR_PREFIXES.items():
            if str(code).startswith(prefix):
                return sector
    return None


def sector_from_place_types(types: List[str]) -> Optional[str]:
    tset = set(types or []) - {"health"}  # Google tags lots of non-medical firms with "health"
    for sector, rules in SECTOR_PLACE_RULES.items():
        if tset & set(rules["types"]):
            return sector
    return None


# Phrases that contain a sector word but mean something else ("health & safety" is not a clinic)
SECTOR_FALSE_FRIENDS = ("garden nursery", "plant nursery", "plant nurseries", "tree nursery", "nursery stock",
                        "garden centre", "nursing home",
                        "health and safety", "health & safety", "health&safety", "health + safety", "tree surgery",
                        "tree surgeon", "law enforcement", "property maintenance", "fire safety")


def guess_sector(company: str, industry: str = "", description: str = "") -> str:
    hay = f" {company} {industry} {description} ".lower()
    for phrase in SECTOR_FALSE_FRIENDS:
        hay = hay.replace(phrase, " ")
    for sector, words in SECTOR_KEYWORDS.items():
        if any(w in hay for w in words):
            return sector
    return "General Business"


def _name_similarity(a: str, b: str) -> float:
    ta, tb = set(distinctive_name_tokens(a)), set(distinctive_name_tokens(b))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(len(ta), len(tb))


def find_company_by_name(enricher: "LeadEnricher", company: str, town: str = "", postcode: str = "") -> Optional[Dict[str, Any]]:
    """Companies House name search: returns the best active match, or None if nothing is close enough."""
    if not enricher.ch_api_key or not company:
        return None
    try:
        resp = requests.get(f"{enricher.base_url}/search/companies", headers=enricher.headers,
                            params={"q": company, "items_per_page": 10}, timeout=10)
        if resp.status_code != 200:
            return None
        items = resp.json().get("items", [])
    except (requests.exceptions.RequestException, ValueError):
        return None
    best, best_score = None, 0.0
    for it in items:
        if (it.get("company_status") or "").lower() != "active":
            continue
        score = _name_similarity(company, it.get("title", ""))
        snippet = (it.get("address_snippet") or "").lower()
        if postcode and postcode.replace(" ", "").lower() in snippet.replace(" ", ""):
            score += 0.3
        elif town and town.lower() in snippet:
            score += 0.15
        if score > best_score:
            best, best_score = it, score
    return best if best and best_score >= 0.75 else None


def _full_name(rec: Dict[str, Any]) -> str:
    return " ".join(p for p in [(rec.get("First_Name") or "").strip(), (rec.get("Last_Name") or "").strip()] if p)


def enrich_crm_lead(rec: Dict[str, Any], vertical: str, ch_key: str, manual_website: Optional[str] = None,
                    auto_sector: bool = False, sra_data: Optional[List[Dict[str, Any]]] = None) -> ScrapedLead:
    """Enriches one Zoho lead. What Zoho already knows comes first; we only add what's missing."""
    e = LeadEnricher(ch_api_key=ch_key)
    company = (rec.get("Company") or _full_name(rec) or "Unknown company").strip()
    town, postcode = (rec.get("City") or "").strip(), (rec.get("Zip_Code") or "").strip()
    notes: List[str] = []

    # 1. Companies House (optional): company number, directors, registered address
    ch = find_company_by_name(e, company, town, postcode) if ch_key else None
    company_number = ch.get("company_number") if ch else None
    officers = mark_owners(e.get_officers(company_number), psc_owner_names(ch_key, company_number)) if company_number else []
    reg_address = ch.get("address_snippet") if ch else None
    sic_codes: List[str] = []
    if company_number:
        try:
            sic_codes = list(e.get_company_details(company_number).get("sic_codes") or [])
        except Exception:
            sic_codes = []
    notes.append(f"Companies House: matched {ch.get('title')} (#{company_number})" if ch
                 else "Companies House: no confident match" if ch_key else "Companies House lookup not set up")

    # 2. Free sources (sector register, OpenStreetMap), then Google Maps only if there are still gaps
    crm_site = (rec.get("Website") or "").strip()
    crm_phone = (rec.get("Phone") or rec.get("Mobile") or "").strip()
    free, free_notes = (None, [])
    if not (crm_site and crm_phone):
        free, free_notes = free_intel(company, postcode, vertical, sra_data=sra_data)
    notes += free_notes
    have_site = bool(crm_site or (free and free.get("website")))
    have_phone = bool(crm_phone or (free and free.get("phone")))
    places = e.places_lookup(company, town or postcode, vertical) if not (have_site and have_phone) else None
    if not (have_site and have_phone) and getattr(e, "last_places_note", None):
        notes.append(e.last_places_note)
    elif have_site and have_phone:
        notes.append("Google Maps: not needed (Zoho or free sources had the website and phone)")
    trading = places["name"] if places and places.get("name") else None

    # 3. Website: Zoho's own value wins, otherwise discover and verify
    if manual_website:
        site_url = manual_website.strip()
        target = site_url if site_url.startswith("http") else f"https://{site_url}"
        confidence, reasons = "Manual", ["website entered by you"]
    elif crm_site:
        target = crm_site if crm_site.startswith("http") else f"https://{crm_site}"
        confidence, reasons = "From CRM", ["website already in Zoho"]
    else:
        listed_site, listed_source = (places.get("website"), "Google Maps") if places and places.get("website") else (
            (free["website"], free["source"]) if free and free.get("website") else (None, "Google Maps"))
        d = e.auto_discover_website(company, location=town or postcode, company_number=company_number,
                                    postcode=postcode, places_website=listed_site,
                                    trading_name=trading, listing_source=listed_source)
        target, confidence, reasons = d.get("url"), d.get("confidence"), d.get("reasons", [])
        notes += d.get("notes", [])
    site = e.scrape_contact_channels(target) if target else {
        "emails": [], "other_emails": [], "phones": [], "description": "", "resolved_url": None, "pages_checked": []}

    # 4. Channels: Zoho first, then Google, then the website
    crm_email = clean_email(rec.get("Email") or "") if rec.get("Email") else None
    free_email = free.get("email") if free else None
    found = [x for x in ([free_email] if free_email else []) + site["emails"] if x and x != crm_email]
    found, dead = filter_deliverable(list(dict.fromkeys(found)))
    if dead:
        notes.append("Dropped (domain can't receive email): " + ", ".join(dead[:3]))
    emails = ([crm_email] if crm_email else []) + found
    owners = [display_officer_name(o.name) for o in officers if getattr(o, "is_owner", False)]
    if owners:
        notes.append("Companies House: " + ", ".join(owners[:2]) + (" is" if len(owners) == 1 else " are")
                     + " a director and owner")
    phones: List[str] = []
    for raw in [rec.get("Phone"), rec.get("Mobile"), free.get("phone") if free else None,
                places.get("phone") if places else None] + site["phones"]:
        ph = normalise_uk_phone(raw or "") or ((raw or "").strip() if raw and raw in (rec.get("Phone"), rec.get("Mobile")) else None)
        if ph and ph not in phones:
            phones.append(ph)

    # 5. Auto pitch: the name/Zoho industry wins; otherwise Companies House SIC, Google Maps type, then website text
    sector_note = None
    if auto_sector and vertical == "General Business":
        by_sic = sector_from_sic(sic_codes)
        by_maps = sector_from_place_types(places.get("types", []) if places else [])
        by_site = guess_sector(" ".join(filter(None, [trading, site.get("description") or ""])))
        if by_sic:
            vertical, sector_note = by_sic, f"Pitch: {by_sic} (Companies House SIC {sic_codes[0]})"
        elif by_maps:
            vertical, sector_note = by_maps, f"Pitch: {by_maps} (Google Maps lists it as {places.get('type_label') or 'this type'})"
        elif by_site != "General Business":
            vertical, sector_note = by_site, f"Pitch: {by_site} (from its website)"
        else:
            sector_note = "Pitch: General Business (couldn't tell the sector)"
    elif auto_sector:
        sector_note = f"Pitch: {vertical} (from the company name / Zoho industry)"
    if sector_note:
        notes.append(sector_note)

    lead = ScrapedLead(
        company_name=company,
        company_number=company_number,
        sic_codes=sic_codes,
        sector_guess=vertical,
        registered_address=reg_address or ", ".join(p for p in [rec.get("Street"), town, postcode] if p) or None,
        website_url=site.get("resolved_url") or target,
        phones_found=phones[:5],
        emails_found=emails,
        officers=officers,
        site_meta_description=site.get("description"),
        trading_name=trading,
        website_confidence=confidence if target else None,
        website_reasons=reasons,
        discovery_notes=notes,
        other_emails=site.get("other_emails", []),
        pages_checked=site.get("pages_checked", []),
        # Only a real person's name: Zoho often holds the company in Last Name when the contact is unknown
        contact_name=_full_name(rec) if (rec.get("First_Name") or "").strip() else None,
        contact_role=(rec.get("Designation") or "").strip() or None,
        contact_email=crm_email,
        crm_id=str(rec.get("id")),
        crm_status=rec.get("Lead_Status"),
        crm_source=rec.get("Lead_Source"),
        crm_industry=rec.get("Industry"),
        crm_created=rec.get("Created_Time"),
        crm_original={k: rec.get(k) for k in ZOHO_LEAD_FIELDS},
        email_opt_out=bool(rec.get("Email_Opt_Out")),
    )
    return lead


def zoho_updates(lead: ScrapedLead, item: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
    """Fields worth adding to Zoho: only where Zoho is blank and we found something trustworthy."""
    orig = lead.crm_original or {}
    out: Dict[str, str] = {}
    if not (orig.get("Website") or "").strip() and lead.website_url and lead.website_confidence in ("High", "Medium", "Manual"):
        out["Website"] = lead.website_url
    if not (orig.get("Phone") or "").strip() and lead.phones_found:
        out["Phone"] = lead.phones_found[0]
    best_email = (item or {}).get("to") or (lead.emails_found[0] if lead.emails_found else "")
    if not (orig.get("Email") or "").strip() and best_email:
        out["Email"] = best_email
    officer_used = False
    if not (orig.get("First_Name") or "").strip():
        officer = pick_decision_maker(lead.officers)
        name = lead.contact_name
        if not name and officer:
            name, officer_used = display_officer_name(officer.name), True
        if name and len(name.split()) >= 2:
            out["First Name"] = name.split()[0]
            last = (orig.get("Last_Name") or "").strip()
            # Last Name is mandatory in Zoho, so it often holds the company name as a placeholder
            if not last or _name_similarity(last, lead.company_name) >= 0.5 or last.lower() in lead.company_name.lower():
                out["Last Name"] = name.split()[-1]
    if not (orig.get("Designation") or "").strip():
        officer = pick_decision_maker(lead.officers)
        role = lead.contact_role or (officer.role if officer_used and officer else "")
        if role:
            out["Title"] = role
    return out


# ==========================================
# 4. STREAMLIT APPLICATION
# ==========================================

def render_leads_table(df: pd.DataFrame, key: str):
    """Selectable company table with tidy columns. Works on old and new Streamlit versions."""
    column_config = {
        "Company Name": st.column_config.TextColumn("Company Name", width=200),
        "Contacted": st.column_config.TextColumn("Contacted", width=78, help="Already emailed (from the sent log)"),
        "Company Number": st.column_config.TextColumn("Co. #", width=74),
        "Incorporated": st.column_config.DateColumn("Since", format="MMM YYYY", width=78),
        "Town": st.column_config.TextColumn("Town", width=95),
        "Companies House": st.column_config.LinkColumn(
            "Registry", display_text="View ↗", width=62,
            help="Opens the company's Companies House page in a new tab",
        ),
    }
    column_order = [c for c in column_config if c in df.columns]
    table_height = min(38 + 35 * len(df), 420)  # Grows with rows, scrolls after ~11
    common = dict(
        hide_index=True,
        selection_mode="multi-row",
        on_select="rerun",
        column_config=column_config,
        column_order=column_order,
        height=table_height,
        key=key,
    )
    try:
        return st.dataframe(df, width="stretch", **common)  # Streamlit 1.46+
    except Exception:
        return st.dataframe(df, use_container_width=True, **common)  # Older Streamlit


st.set_page_config(
    page_title=f"{APP_NAME} · Zoho lead enrichment",
    page_icon="🎯",
    layout="wide",
)
inject_css()

for _k, _v in {"stat_searches": 0, "stat_firms": 0, "stat_dossiers": 0}.items():
    st.session_state.setdefault(_k, 0)

hero_slot = st.empty()  # Filled at the end so the progress stepper reflects this run's actions
MAX_BATCH = 25
# ---------- Campaigns made from the news (📰 News radar): drafted with Gemini, approved by a person ----------
CUSTOM_STORE = SentLog("GITHUB_CRM_CUSTOM_CAMPAIGNS_PATH", "crm_custom_campaigns.json", ".crm_custom_campaigns.json")


def get_custom_campaigns(force: bool = False) -> Dict[str, Dict[str, Any]]:
    """{id: campaign} from the shared repo. Cached 5 minutes; saving refreshes it."""
    cached = st.session_state.get("custom_campaigns_cache")
    if force or not cached or time.time() - cached[0] > 300:
        try:
            data = CUSTOM_STORE.load() or {}
        except Exception:
            data = {}
        cached = (time.time(), {str(k): v for k, v in data.items() if isinstance(v, dict)})
        st.session_state["custom_campaigns_cache"] = cached
    return cached[1]


def save_custom_campaign(cid: str, rec: Optional[Dict[str, Any]]) -> Optional[str]:
    """Saves (or deletes, with None) one campaign. Returns an error message, or None."""
    try:
        data = CUSTOM_STORE.apply({cid: rec}, f"Lead Revival: campaign '{(rec or {}).get('name', cid)}' saved")
        st.session_state["custom_campaigns_cache"] = (
            time.time(), {str(k): v for k, v in (data or {}).items() if isinstance(v, dict)})
        return None
    except Exception as exc:
        cache = dict(get_custom_campaigns())
        if rec is None:
            cache.pop(cid, None)
        else:
            cache[cid] = rec
        st.session_state["custom_campaigns_cache"] = (time.time(), cache)
        return (str(exc) if isinstance(exc, RuntimeError) else "Couldn't save to GitHub.") + " Kept for this session only."


def custom_campaign_entry(cid: str, c: Dict[str, Any]) -> Dict[str, Any]:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", c.get("name") or cid).strip("_")[:40] or cid
    why = (c.get("why_text") or "").split(". ")[0].strip()
    return dict(c, **{
        "label": f"{c.get('emoji') or '✨'} {c.get('name') or 'News campaign'}",
        "short": c.get("name") or "news campaign",
        "tag": (c.get("tag") or c.get("name") or "News campaign")[:25],
        "log_secret": "", "log_file": f"crm_campaign_{cid}_sent_log.json", "log_local": f".crm_campaign_{cid}_sent_log.json",
        "hero": f"{c.get('name') or 'News campaign'}: {why}".rstrip(".") + ".",
        "pdf_prefix": f"SY_Communications_{slug}",
        "custom": True, "id": cid,
    })


for _cid, _c in get_custom_campaigns().items():
    if _c.get("status") == "live":
        CAMPAIGNS[f"x_{_cid}"] = custom_campaign_entry(_cid, _c)
if not st.session_state.get("_campaign_qp_checked"):  # A bookmarked ?campaign=x_... link
    st.session_state["_campaign_qp_checked"] = True
    if st.query_params.get("campaign") in CAMPAIGNS:
        st.session_state["w_campaign"] = st.query_params.get("campaign")
if st.session_state.get("w_campaign") not in CAMPAIGNS:  # e.g. a news campaign that has since been retired
    st.session_state["w_campaign"] = "telecoms"

# One log per campaign. Surveys & outreach always uses the standard pitch log (it records survey sends there).
_cur_view = st.session_state.get("w_view") or st.session_state.get("view") or st.query_params.get("view")
_LOG_CK = "telecoms" if _cur_view == "survey" else campaign_key()
SENT_LOG = SentLog(CAMPAIGNS[_LOG_CK]["log_secret"], CAMPAIGNS[_LOG_CK]["log_file"], CAMPAIGNS[_LOG_CK]["log_local"])
_brand = (CAMPAIGNS.get(_LOG_CK) or {}).get("brand")
if _brand:  # e.g. Call Scope campaigns: everything this run is in that brand
    BRAND_OVERRIDE = dict(_brand)
    SENDER_COMPANY = _brand["company"]
    BRAND_WORD1, BRAND_WORD2, BRAND_TAGLINE = _brand["word1"], _brand["word2"], _brand["tagline"]
    SENDER_DEFAULTS = dict(SENDER_DEFAULTS, phone=_brand["phone"], email=_brand["email"], website=_brand["website"],
                           address=_brand["address"], title="")
    BRAND_PURPLE, BRAND_PURPLE_2, BRAND_TEAL = _brand["primary"], _brand["primary2"], _brand["accent"]
if st.session_state.get("sent_log_campaign") != _LOG_CK:  # Campaign switched: load that campaign's log
    st.session_state.pop("sent_log_data", None)
    st.session_state["sent_log_campaign"] = _LOG_CK
    st.session_state["sent_log_ver"] = st.session_state.get("sent_log_ver", 0) + 1
    st.session_state["queue_editor_ver"] = st.session_state.get("queue_editor_ver", 0) + 1
for _k, _v in {"opt_branded": True, "opt_attach": True, "opt_switch": True, "queue_editor_ver": 0, "sent_log_ver": 0}.items():
    st.session_state.setdefault(_k, _v)


def save_log_quietly(store: "SentLog", changes: Dict[str, Any], message: str) -> None:
    """Used when the page is stopping mid-send (e.g. someone switched page): Streamlit calls aren't allowed then,
    so save straight to GitHub and flag every session to reload the log on its next run."""
    import sys as _sys
    try:
        store.apply(changes, message)
    except Exception:
        return
    _sys._sy_log_epoch = getattr(_sys, "_sy_log_epoch", 0) + 1


def _log_epoch() -> int:
    import sys as _sys
    return getattr(_sys, "_sy_log_epoch", 0)


def get_sent_log() -> Dict[str, Any]:
    """Loaded once per session; refreshed after every change (and by the sidebar Refresh button)."""
    if "sent_log_data" not in st.session_state or st.session_state.get("sent_log_data_epoch") != _log_epoch():
        st.session_state["sent_log_data"] = SENT_LOG.load()
        st.session_state["sent_log_data_epoch"] = _log_epoch()
    return st.session_state["sent_log_data"]


# ---- Leads the other app has emailed (MY PA), so a lead is only emailed by both when you choose to ----
OTHER_APP, OTHER_ICON, OTHER_TAG = "MY PA", "🟡", "MY PA Trial Offered"
OTHER_LOG = SentLog("GITHUB_MYPA_LOG_PATH", "mypa_sent_log.json", ".mypa_sent_log.json")
OTHER_LOG.repo = _secret_value("MYPA_GITHUB_REPO", OTHER_LOG.repo)  # Same data repo as this app unless set
OTHER_LOG.token = _secret_value("MYPA_GITHUB_TOKEN", OTHER_LOG.token)
OTHER_LOG.backend = "github" if (OTHER_LOG.token and OTHER_LOG.repo) else "local"


def other_app_contacted() -> Dict[str, str]:
    """{lead id: 'd Mon' (or '' if unknown)} for leads MY PA has emailed: its own log, plus its Zoho tag."""
    cached = st.session_state.get("other_app_sent")
    if not cached or time.time() - cached[0] > 300:
        out: Dict[str, str] = {}
        for k, r in (OTHER_LOG.load() or {}).items():
            if not isinstance(r, dict) or str(r.get("status") or "").startswith("Called"):
                continue
            if not (r.get("to") or r.get("via") == "zoho"):
                continue  # Ticked as handled without an email
            try:
                out[str(k)] = datetime.fromisoformat(str(r.get("sent_at"))).strftime("%d %b").lstrip("0")
            except ValueError:
                out[str(k)] = ""
        cached = (time.time(), out, OTHER_LOG.last_error)
        st.session_state["other_app_sent"] = cached
    out = dict(cached[1])
    if OTHER_TAG:
        for rid, names in (st.session_state.get("lead_tag_map") or {}).items():
            if any(str(n).strip().lower() == OTHER_TAG.lower() for n in names):
                out.setdefault(str(rid), "")
    return out


def cctv_notice_sent() -> Dict[str, Any]:
    """Leads emailed the CCTV notice (its own log), for the broadband follow-up filter. Cached 5 minutes."""
    cached = st.session_state.get("cctv_sent_cache")
    if not cached or time.time() - cached[0] > 300:
        c = CAMPAIGNS["cctv"]
        data = SentLog(c["log_secret"], c["log_file"], c["log_local"]).load() or {}
        cached = (time.time(), {str(k): v for k, v in data.items() if isinstance(v, dict)})
        st.session_state["cctv_sent_cache"] = cached
    return cached[1]


def bump_queue_editor() -> None:
    st.session_state["queue_editor_ver"] = st.session_state.get("queue_editor_ver", 0) + 1


def record_sent(changes: Dict[str, Optional[Dict[str, Any]]]) -> None:
    """Saves sent ticks/unticks to the permanent log and refreshes every view of it."""
    local = dict(get_sent_log())
    try:
        n_on = sum(1 for v in changes.values() if v)
        latest = SENT_LOG.apply(changes, f"Lead Revival: {n_on} marked sent, {len(changes) - n_on} unmarked")
        st.session_state["sent_log_data"] = latest
    except Exception as exc:
        for key, rec in changes.items():  # Keep this session correct even if saving failed
            if rec is None:
                local.pop(key, None)
            else:
                local[key] = rec
        st.session_state["sent_log_data"] = local
        st.session_state["sent_log_error"] = str(exc) if isinstance(exc, RuntimeError) else "Couldn't save the sent log."
    st.session_state["sent_log_ver"] = st.session_state.get("sent_log_ver", 0) + 1
    st.session_state.pop("all_sends_cache", None)
    bump_queue_editor()


# ------------------------------------------------------------------
# GAP BETWEEN CAMPAIGNS: a lead emailed by one campaign isn't emailed by another for a while
# ------------------------------------------------------------------
CAMPAIGN_GAP_OPTIONS = [0, 7, 14, 30, 60, 90]
CAMPAIGN_GAP_DEFAULT = 30


def campaign_gap_days() -> int:
    try:
        v = int(get_tag_settings().get("campaign_gap_days", CAMPAIGN_GAP_DEFAULT))
    except (TypeError, ValueError):
        v = CAMPAIGN_GAP_DEFAULT
    return v if v in CAMPAIGN_GAP_OPTIONS else CAMPAIGN_GAP_DEFAULT


def _all_campaign_defs() -> Dict[str, Dict[str, Any]]:
    """Every campaign whose log can hold sends: the fixed ones, live news campaigns and retired ones."""
    out = dict(CAMPAIGNS)
    for cid, c in get_custom_campaigns().items():
        if c.get("status") in ("live", "retired") and f"x_{cid}" not in out:
            out[f"x_{cid}"] = custom_campaign_entry(cid, c)
    return out


def _email_time(r: Dict[str, Any]) -> Optional[datetime]:
    """When this log record last emailed the lead (pitch/notice or survey), else None."""
    times = []
    if (r.get("to") or r.get("via") == "zoho") and not str(r.get("status") or "").startswith("Called"):
        times.append(r.get("sent_at"))
    times.append(r.get("survey_sent_at"))
    best = None
    for t in times:
        try:
            d = datetime.fromisoformat(str(t)) if t else None
        except ValueError:
            d = None
        if d and d.tzinfo is None:
            d = d.replace(tzinfo=ZoneInfo("Europe/London"))
        if d and (best is None or d > best):
            best = d
    return best


def all_campaign_sends() -> Dict[str, List[Tuple[str, str, datetime]]]:
    """{lead id: [(campaign key, label, when emailed)]} across every campaign's log. Cached 5 minutes."""
    cached = st.session_state.get("all_sends_cache")
    if (not cached or time.time() - cached[0] > 300
            or (st.session_state.get("sent_today_others") or ("",))[0] != now_uk().date().isoformat()):
        out: Dict[str, List[Tuple[str, str, datetime]]] = {}
        today_counts: Dict[str, int] = {}
        for k, c in _all_campaign_defs().items():
            if k == _LOG_CK:
                continue  # The open campaign's log is read live below
            try:
                data = SentLog(c["log_secret"], c["log_file"], c["log_local"]).load() or {}
            except Exception:
                data = {}
            for lid, r in data.items():
                when = _email_time(r) if isinstance(r, dict) else None
                if when:
                    out.setdefault(str(lid), []).append((k, c["label"], when))
            today_counts[k] = _sent_today_in(data)
        st.session_state["sent_today_others"] = (now_uk().date().isoformat(), today_counts)
        cached = (time.time(), out)
        st.session_state["all_sends_cache"] = cached
    out = {k: list(v) for k, v in cached[1].items()}
    cur = CAMPAIGNS.get(_LOG_CK) or {}
    for lid, r in get_sent_log().items():
        when = _email_time(r) if isinstance(r, dict) else None
        if when:
            out.setdefault(str(lid), []).append((_LOG_CK, cur.get("label", _LOG_CK), when))
    return out


def recent_other_campaign(lead_id: str, sends: Optional[Dict[str, Any]] = None) -> Optional[Tuple[str, datetime]]:
    """(label, when) if another campaign emailed this lead within the gap, else None."""
    gap = campaign_gap_days()
    if not gap or not lead_id:
        return None
    sends = all_campaign_sends() if sends is None else sends
    cutoff = now_uk() - timedelta(days=gap)
    hits = [(lbl, w) for k, lbl, w in sends.get(str(lead_id), []) if k != campaign_key() and w >= cutoff]
    return max(hits, key=lambda x: x[1]) if hits else None


# ------------------------------------------------------------------
# CALL LIST (permanent, shared telemarketing database)
# ------------------------------------------------------------------
CALL_STORE = SentLog("GITHUB_CRM_CALLS_PATH", "crm_call_list.json", ".crm_call_list.json")

CALL_OPEN = ["New", "No answer", "Call back"]
CALL_DONE = ["Interested", "Not interested", "Wrong number", "Do not call"]
CALL_STATUSES = CALL_OPEN + CALL_DONE
CALL_STATUS_TONE = {"New": "accent", "No answer": "muted", "Call back": "warn", "Interested": "good",
                    "Not interested": "", "Wrong number": "bad", "Do not call": "bad"}
VERIFIED_WEBSITE = ("High", "Medium", "Manual", "From CRM")


def get_call_list() -> Dict[str, Any]:
    if "call_list_data" not in st.session_state:
        st.session_state["call_list_data"] = CALL_STORE.load()
    return st.session_state["call_list_data"]


def save_calls(changes: Dict[str, Optional[Dict[str, Any]]], message: str) -> None:
    """Writes call-list changes to the permanent store (re-reads first so colleagues' edits survive)."""
    local = dict(get_call_list())
    try:
        st.session_state["call_list_data"] = CALL_STORE.apply(changes, f"Lead Revival calls: {message}")
    except Exception as exc:
        for key, rec in changes.items():
            if rec is None:
                local.pop(key, None)
            else:
                local[key] = rec
        st.session_state["call_list_data"] = local
        st.session_state["call_list_error"] = str(exc) if isinstance(exc, RuntimeError) else "Couldn't save the call list."
    st.session_state["call_ver"] = st.session_state.get("call_ver", 0) + 1


def call_record_from_item(item: Dict[str, Any]) -> Dict[str, Any]:
    """Only what a caller needs: who, which number, and the website if we've verified it."""
    lead: ScrapedLead = item["lead"]
    contact, role = infer_contact_name_and_role(lead, item["vertical"])
    website = lead.website_url if (lead.website_url and lead.website_confidence in VERIFIED_WEBSITE) else ""
    return {
        "company_number": lead.company_number or "",
        "crm_id": lead.crm_id or "",
        "zoho_url": ZOHO.record_url(lead.crm_id) if lead.crm_id else "",
        "firm": lead_display_name(lead),
        "legal_name": lead.company_name,
        "contact": contact,
        "role": role,
        "directors": [display_officer_name(o.name) for o in lead.officers if o.raw_role in DECISION_MAKER_ROLES][:3],
        "phone": (lead.phones_found or [""])[0],
        "other_phones": lead.phones_found[1:3],
        "website": website,
        "linkedin": getattr(lead, "linkedin_url", None) or "",
        "sector": item["vertical"],
        "address": lead.registered_address or "",
        "added_at": now_uk().isoformat(timespec="seconds"),
        "added_by": get_sender().get("name", ""),
        "status": "New",
        "notes": "",
        "callback": "",
        "attempts": 0,
        "last_called": "",
        "last_called_by": "",
        "history": [],
    }


def call_queue(calls: Dict[str, Any]) -> List[str]:
    """Order to work through: callbacks that are due, then new firms, then retries (least recent first)."""
    now = now_uk().replace(tzinfo=None)
    due, new, retry = [], [], []
    for cn, r in calls.items():
        status = r.get("status", "New")
        if status == "Call back":
            try:
                when = datetime.fromisoformat(r.get("callback") or "")
                when = when.replace(tzinfo=None)
            except ValueError:
                when = now
            if when <= now:
                due.append((when, cn))
        elif status == "New":
            new.append((r.get("added_at", ""), cn))
        elif status == "No answer":
            retry.append((r.get("last_called", ""), cn))
    return [c for _, c in sorted(due)] + [c for _, c in sorted(new)] + [c for _, c in sorted(retry)]


def fmt_when(iso: str, with_time: bool = True) -> str:
    try:
        d = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return ""
    return d.strftime("%d %b %H:%M" if with_time else "%d %b").lstrip("0")


# ------------------------------------------------------------------
# CONFIRMED CONTACTS (found by a person, e.g. on LinkedIn; saved permanently)
# ------------------------------------------------------------------
CONTACTS_STORE = SentLog("GITHUB_CRM_CONTACTS_PATH", "crm_contacts.json", ".crm_contacts.json")


def get_contacts() -> Dict[str, Any]:
    if "contacts_data" not in st.session_state:
        st.session_state["contacts_data"] = CONTACTS_STORE.load()
    return st.session_state["contacts_data"]


def apply_contact(item: Dict[str, Any], rec: Dict[str, Any]) -> None:
    """Puts a confirmed contact onto a queued firm: greeting, role, LinkedIn and (if given) email."""
    lead: ScrapedLead = item["lead"]
    lead.contact_name = (rec.get("name") or "").strip() or None
    lead.contact_role = (rec.get("role") or "").strip() or None
    lead.linkedin_url = (rec.get("linkedin") or "").strip() or None
    email = clean_email(rec.get("email") or "") if rec.get("email") else None
    lead.contact_email = email
    if email and not lead.email_opt_out:
        if email not in lead.emails_found:
            lead.emails_found = [email] + list(lead.emails_found)
        if item.get("to") != email:
            item["to"] = email
            item["to_ver"] = item.get("to_ver", 0) + 1
    item["sig"] = None  # Rebuild the draft with the new greeting


def save_contact(cn: str, name: str = "", role: str = "", linkedin: str = "", email: str = "") -> Optional[str]:
    """Saves a confirmed contact permanently and applies it. Returns an error message or None."""
    email = (email or "").strip()
    if email and not clean_email(email):
        return f"'{email}' doesn't look like a valid email address."
    current = dict(get_contacts().get(cn) or {})
    rec = {
        "name": (name or "").strip() or current.get("name", ""),
        "role": (role or "").strip() or current.get("role", ""),
        "linkedin": (linkedin or "").strip() or current.get("linkedin", ""),
        "email": clean_email(email) if email else current.get("email", ""),
        "updated_at": now_uk().isoformat(timespec="seconds"),
        "updated_by": get_sender().get("name", ""),
    }
    item = st.session_state.get("queue", {}).get(cn)
    if item:
        rec["firm"] = item["lead"].company_name
    try:
        st.session_state["contacts_data"] = CONTACTS_STORE.apply({cn: rec}, "contact updated")
    except Exception:
        st.session_state.setdefault("contacts_data", {})[cn] = rec
    if item:
        apply_contact(item, rec)
    bump_queue_editor()
    return None


def linkedin_people_url(lead: ScrapedLead) -> str:
    officer = pick_decision_maker(lead.officers)
    person = display_officer_name(officer.name) if officer else "director"
    return "https://www.linkedin.com/search/results/people/?keywords=" + quote(f"{person} {lead_display_name(lead)}")


def linkedin_company_url(lead: ScrapedLead) -> str:
    return "https://www.linkedin.com/search/results/companies/?keywords=" + quote(lead_display_name(lead))


def suggest_email(full_name: str, lead: ScrapedLead) -> Optional[str]:
    """If the firm's own website shows how staff emails are formed, apply that to a new name.
    e.g. site lists sarah.jones@firm.co.uk -> 'Mark Hughes' becomes mark.hughes@firm.co.uk. Unverified."""
    words = [re.sub(r"[^a-z]", "", w.lower()) for w in (full_name or "").split()]
    words = [w for w in words if w]
    if not words or not lead.website_url or lead.website_confidence not in VERIFIED_WEBSITE:
        return None
    site = domain_of(lead.website_url) or ""
    own = [e for e in lead.emails_found if e.split("@", 1)[1] == site or e.split("@", 1)[1].endswith("." + site)]
    first, last = words[0], (words[-1] if len(words) > 1 else "")
    for e in own:
        local, dom = e.split("@", 1)
        if re.fullmatch(r"[a-z]+\.[a-z]+", local) and last:
            return f"{first}.{last}@{dom}"
    for e in own:
        local, dom = e.split("@", 1)
        if first_name_from_email(e) and re.fullmatch(r"[a-z]+", local):
            return f"{first}@{dom}"
    return None


def sent_record(item: Dict[str, Any]) -> Dict[str, Any]:
    lead: ScrapedLead = item["lead"]
    return {
        "company_name": lead.company_name,
        "to": item.get("to", ""),
        "contact": infer_contact_name_and_role(lead, item["vertical"])[0],
        "vertical": item["vertical"],
        "subject": item.get("subject", ""),
        "sent_at": now_uk().isoformat(timespec="seconds"),
        "sent_by": get_sender().get("name", ""),
        "status": "Emailed" if item.get("to") else "Handled",
    }


def add_to_queue(lead: ScrapedLead, vertical: str) -> None:
    queue = st.session_state.setdefault("queue", {})
    order = st.session_state.setdefault("queue_order", [])
    cn = lead.crm_id or lead.company_number or lead.company_name
    contact, _ = infer_contact_name_and_role(lead, vertical)
    queue[cn] = {
        "lead": lead,
        "vertical": vertical,
        "include": True,
        # Opted out of email in Zoho: never offered for emailing, only calling
        "to": "" if lead.email_opt_out else (pick_primary_email(lead, contact) or ""),
        "to_ver": queue.get(cn, {}).get("to_ver", 0) + 1,
        "subject": None,
        "body": None,
        "sig": None,
    }
    if cn not in order:
        order.append(cn)
    stored = get_contacts().get(cn)
    if stored:
        apply_contact(queue[cn], stored)
    bump_queue_editor()


def run_enrichment(
    rows: List[Dict[str, Any]],
    vertical: str,
    manual_websites: Optional[Dict[str, str]] = None,
) -> None:
    """Enriches firms 4 at a time with a progress bar and adds them to the review queue.
    rows need 'Company Number' and 'Company Name'. manual_websites: {company_number: url}."""
    manual_websites = manual_websites or {}
    progress = st.progress(0.0, text="Starting enrichment…")

    def _enrich(row: Dict[str, Any]) -> ScrapedLead:
        return LeadEnricher(ch_api_key=ch_api_key).enrich_selected_company(
            company_number=row["Company Number"],
            sector_name=vertical,
            manual_website=manual_websites.get(row["Company Number"]) or None,
        )

    results: Dict[str, ScrapedLead] = {}
    failures: List[str] = []
    with ThreadPoolExecutor(max_workers=min(4, len(rows))) as pool:
        futures = {pool.submit(_enrich, row): row for row in rows}
        for done, fut in enumerate(as_completed(futures), start=1):
            row = futures[fut]
            try:
                results[row["Company Number"]] = fut.result()
            except Exception:
                failures.append(friendly_company_name(row["Company Name"]))
            progress.progress(
                done / len(rows),
                text=f"Enriched {done} of {len(rows)} · {friendly_company_name(row['Company Name'])}",
            )
    progress.empty()

    first_cn = None
    for row in rows:  # Keep the table's order in the queue
        cn = row["Company Number"]
        if cn in results:
            add_to_queue(results[cn], vertical)
            first_cn = first_cn or cn
    if first_cn:
        st.session_state["current_cn"] = first_cn
        st.session_state["current_cn_select"] = first_cn
    st.session_state["stat_dossiers"] += len(results)
    if failures:
        st.warning("Couldn't enrich: " + ", ".join(failures))
    if len(rows) > 1 and results:
        with_email = sum(1 for cn in results if results[cn].emails_found)
        st.success(
            f"{len(results)} firms enriched: {with_email} with an email address,"
            f" {len(results) - with_email} without. See Review & send below."
        )


def run_crm_enrichment(
    recs: List[Dict[str, Any]],
    sector_for: Callable[[Dict[str, Any]], Tuple[str, bool]],
    manual_websites: Optional[Dict[str, str]] = None,
) -> None:
    """Enriches Zoho leads 4 at a time and adds them to the review queue. manual_websites: {zoho_id: url}."""
    manual_websites = manual_websites or {}
    progress = st.progress(0.0, text="Starting enrichment…")

    sectors = {sector_for(r)[0] for r in recs}
    sra_data = sra_register() if (sectors & SRA_SECTORS) and _secret_value("SRA_API_KEY") else []

    def _enrich(rec: Dict[str, Any]) -> ScrapedLead:
        rid = str(rec.get("id"))
        sector, auto = sector_for(rec)
        return enrich_crm_lead(rec, sector, ch_api_key, manual_website=manual_websites.get(rid) or None,
                               auto_sector=auto, sra_data=sra_data)

    results: Dict[str, ScrapedLead] = {}
    failures: List[str] = []
    with ThreadPoolExecutor(max_workers=min(4, len(recs))) as pool:
        futures = {pool.submit(_enrich, rec): rec for rec in recs}
        for done, fut in enumerate(as_completed(futures), start=1):
            rec = futures[fut]
            name = rec.get("Company") or _full_name(rec) or "lead"
            try:
                results[str(rec.get("id"))] = fut.result()
            except Exception:
                failures.append(name)
            progress.progress(done / len(recs), text=f"Enriched {done} of {len(recs)} · {name}")
    progress.empty()

    first = None
    for rec in recs:  # Keep the table's order in the queue
        rid = str(rec.get("id"))
        if rid in results:
            add_to_queue(results[rid], results[rid].sector_guess)
            first = first or rid
    if first:
        st.session_state["current_cn"] = first
        st.session_state["current_cn_select"] = first
    st.session_state["stat_dossiers"] += len(results)
    record_research(list(results.values()))
    flash = []
    if failures:
        flash.append(("warning", "Couldn't enrich: " + ", ".join(failures)))
    if results:
        with_email = sum(1 for r in results.values() if r.emails_found and not r.email_opt_out)
        flash.append(("success", f"{len(results)} {'lead' if len(results) == 1 else 'leads'} enriched: {with_email} ready"
                                 f" to email, {len(results) - with_email} to call or research."))
    st.session_state["enrich_flash"] = flash
    st.rerun()  # Redraw so the table hides what was just worked


def quick_crm_lead(rec: Dict[str, Any], vertical: str) -> ScrapedLead:
    """A Zoho lead as it stands, with no web lookups: for big sends to leads that already have an email."""
    company = (rec.get("Company") or _full_name(rec) or "Unknown company").strip()
    crm_email = clean_email(rec.get("Email") or "") if rec.get("Email") else None
    phones = []
    for raw in (rec.get("Phone"), rec.get("Mobile")):
        ph = normalise_uk_phone(raw or "") or (raw or "").strip()
        if ph and ph not in phones:
            phones.append(ph)
    town, postcode = (rec.get("City") or "").strip(), (rec.get("Zip_Code") or "").strip()
    site = (rec.get("Website") or "").strip()
    return ScrapedLead(
        company_name=company, sector_guess=vertical,
        registered_address=", ".join(p for p in [rec.get("Street"), town, postcode] if p) or None,
        website_url=site or None, website_confidence="From CRM" if site else None,
        phones_found=phones[:5], emails_found=[crm_email] if crm_email else [],
        discovery_notes=["Queued straight from Zoho (no enrichment): uses the email already on the lead"],
        contact_name=_full_name(rec) if (rec.get("First_Name") or "").strip() else None,
        contact_role=(rec.get("Designation") or "").strip() or None,
        contact_email=crm_email, crm_id=str(rec.get("id")), crm_status=rec.get("Lead_Status"),
        crm_source=rec.get("Lead_Source"), crm_industry=rec.get("Industry"), crm_created=rec.get("Created_Time"),
        crm_original={k: rec.get(k) for k in ZOHO_LEAD_FIELDS}, email_opt_out=bool(rec.get("Email_Opt_Out")),
    )


def has_zoho_email(rec: Dict[str, Any]) -> bool:
    return bool(rec.get("Email") and clean_email(rec.get("Email") or "")) and not rec.get("Email_Opt_Out")


def queue_without_enrichment(recs: List[Dict[str, Any]],
                             sector_for: Callable[[Dict[str, Any]], Tuple[str, bool]]) -> None:
    """Adds leads that already have an email in Zoho straight to Ready to email, in the table's order."""
    added = 0
    first = None
    for rec in recs:
        if not has_zoho_email(rec):
            continue
        lead = quick_crm_lead(rec, sector_for(rec)[0])
        add_to_queue(lead, lead.sector_guess)
        added += 1
        first = first or str(rec.get("id"))
    if first:
        st.session_state["current_cn"] = first
        st.session_state["current_cn_select"] = first
    st.session_state["enrich_flash"] = [("success", f"{added:,} {'lead' if added == 1 else 'leads'} added to Ready to"
                                                    " email, using the email already in Zoho.")] if added else \
        [("warning", "None of those leads has an email address in Zoho.")]
    st.rerun()


# ------------------------------------------------------------------
# SEND VIA ZOHO (phase 2): send, fill blanks, add a note, move the Lead Status on
# ------------------------------------------------------------------
def _sent_today_in(log: Dict[str, Any]) -> int:
    """Emails one campaign's log shows as sent via Zoho today (pitches/notices plus follow-up surveys)."""
    today = now_uk().date().isoformat()
    return sum(1 for r in log.values() if isinstance(r, dict) and r.get("via") == "zoho"
               and str(r.get("sent_at", "")).startswith(today)) \
        + sum(1 for r in log.values() if isinstance(r, dict) and r.get("survey_kind") == "follow_up"
              and str(r.get("survey_sent_at", "")).startswith(today))


def zoho_sent_today(log: Dict[str, Any]) -> int:
    """Emails sent via Zoho today by this app, across every campaign (the open one read live, others cached 5 min)."""
    all_campaign_sends()  # Refreshes the other campaigns' counts when stale
    others = st.session_state.get("sent_today_others") or (None, {})
    other_total = sum(others[1].values()) if others[0] == now_uk().date().isoformat() else 0
    return other_total + _sent_today_in(log)


def _setting_int(key: str, options: List[int], default: int) -> int:
    try:
        v = int(get_tag_settings().get(key, default))
    except (TypeError, ValueError):
        v = default
    return v if v in options else default


def daily_send_cap() -> int:
    return _setting_int("send_daily_cap", SEND_DAILY_OPTIONS, SEND_DAILY_DEFAULT)


def send_batch_cap() -> int:
    return _setting_int("send_batch_cap", SEND_BATCH_OPTIONS, SEND_BATCH_DEFAULT)


def send_allowance(log: Dict[str, Any], wanted: int) -> Tuple[int, int, str]:
    """(sent today, how many this send may go, warning or ''). Keeps to the daily cap and the batch size."""
    sent_today, cap, batch = zoho_sent_today(log), daily_send_cap(), send_batch_cap()
    left_today = max(0, cap - sent_today)
    allow = min(left_today, batch)
    msg = ""
    if wanted > allow:
        if left_today <= batch:
            msg = (f"Today's limit is {cap:,} emails and {sent_today:,} have gone, so only {allow:,} can be sent"
                   " now. The rest can go tomorrow." if allow else
                   f"Today's limit of {cap:,} emails has been reached. Sending starts again tomorrow.")
        else:
            msg = (f"Emails go in batches of up to {batch:,}, so the first {batch:,} will be sent now. Send the"
                   " next batch once this one finishes.")
    return sent_today, allow, msg


def send_count_caption(sent_today: int) -> str:
    return (f"Sent via Zoho today (all campaigns): {sent_today:,} of {daily_send_cap():,} ·"
            f" batches of up to {send_batch_cap():,}.")


def zoho_senders() -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Addresses Zoho lets us send from (cached). Returns (addresses, error)."""
    if "zoho_from" not in st.session_state:
        try:
            st.session_state["zoho_from"] = ZOHO.from_addresses()
        except ZohoError as exc:
            return [], str(exc)
    return st.session_state["zoho_from"], None


SURVEY_APP = "Lead Revival"


def survey_lead_id(key: str, rec: Dict[str, Any]) -> str:
    k = str(key)  # Lead Revival logs by Zoho lead id
    return k if k.isdigit() and len(k) > 10 else ""


# ---------------- Survey form (hosted on Zoho Forms) ----------------
SURVEY_TAG = _secret_value("SURVEY_TAG", "Survey sent")
SURVEY_DONE_TAG = _secret_value("SURVEY_DONE_TAG", "Survey completed")
SURVEY_DONE_FIELD = _secret_value("SURVEY_DONE_FIELD", "Survey_Completed")
SURVEY_KIND_PITCH = "Pitch email (with PDF)"
SURVEY_KIND_FORM = "Survey form (2-minute questionnaire)"
SURVEY_KIND_INTRO = "Intro + survey form (with PDF)"
SURVEY_BATCH = 25  # Default batch ticked at a time on the Surveys & outreach page
SURVEY_BATCH_OPTIONS = [25, 50]  # Kept small on purpose: steady sending protects the mailbox's reputation


def batch_size_picker(key: str, col) -> int:
    """'Batch of 25 / 50' choice, shared by both survey pages. Changing it starts the selection again."""
    def _reset() -> None:
        for k in ("sv_new_on", "sv_batch_on"):
            st.session_state[k] = False
        for k in ("sv_new_start", "sv_batch_start"):
            st.session_state[k] = 0
    col.selectbox("Batch size", SURVEY_BATCH_OPTIONS, key=key, label_visibility="collapsed",
                  format_func=lambda n: f"Batches of {n}", on_change=_reset,
                  help="How many to tick at a time. 25 is the gentlest; 50 is fine once your sending is warmed up.")
    return int(st.session_state.get(key) or SURVEY_BATCH)
SURVEY_FILTERS = ["Not surveyed yet", "Survey sent, not completed", "Survey completed", "Everyone"]


def survey_form_url() -> str:
    return _secret_value("SURVEY_FORM_URL").strip()


SURVEY_SRC = "lr"


def survey_signed() -> bool:
    return bool(_secret_value("SURVEY_SIGNING_KEY"))


def survey_link(lead_id: str, company: str, contact: str, email: str, phone: str = "") -> str:
    """The form link with the lead's details filled in.
    Our own survey app (SURVEY_SIGNING_KEY set): signed, so the answers go straight onto this lead.
    Zoho Forms: 'field alias' prefill. Anything else (CRM webform, short link): the plain link."""
    base = survey_form_url()
    if not base:
        return ""
    key = _secret_value("SURVEY_SIGNING_KEY")
    if key and lead_id:
        q = {k: v for k, v in {"lid": lead_id, "c": company, "n": contact, "e": email, "p": phone,
                                "src": SURVEY_SRC}.items() if v}
        q["s"] = hmac.new(key.encode(), f"{lead_id}|{(email or '').strip().lower()}".encode(),
                          hashlib.sha256).hexdigest()[:20]
        return base + ("&" if "?" in base else "?") + urlencode(q)
    if not any(h in base for h in ("forms.zohopublic", "forms.zoho.")):
        return base  # CRM webform / short link: it can't prefill, so send the plain link
    q = {"ZohoLeadId": lead_id, "CompanyName": company, "ContactName": contact, "Email": email, "Phone": phone}
    return base + ("&" if "?" in base else "?") + urlencode({k: v for k, v in q.items() if v})


def survey_crm(vertical: Optional[str]) -> str:
    """The sector's best-known system (e.g. Dentally), for the intro email. Blank for general businesses."""
    if not vertical or vertical == "General Business":
        return ""
    try:
        return (VERTICAL_PRESETS.get(vertical) or {}).get("crms", [""])[0]
    except Exception:
        return ""


def survey_email(first: str, company: str, link: str, follow_up: bool, sector_plural: str = "",
                 email: str = "", intro: bool = False, crm: str = "") -> Tuple[str, str]:
    """(subject, plain-text body). The branded HTML turns the 'form: link' line into a button.
    intro=True: a short first-contact introduction with the 2-minute form, sent with the one-page overview PDF."""
    hello = f"Hi {first}," if first and first not in ("Team", "there") else "Hello,"
    if intro:
        who = sector_plural or "businesses"
        software = crm or "the software you already use"
        subject = f"{company}: a quick hello from {SENDER_COMPANY}"
        body = "\n\n".join([
            hello,
            f"I'm getting in touch from {SENDER_COMPANY}. We help {who} like {company} move to modern cloud phones"
            f" that work with {software}.",
            "\n".join([
                f"- Calls inside {crm or 'your software'}: screen-pop and click-to-dial",
                "- One number, anywhere: desk phone, laptop or mobile app",
                "- Never miss a caller: smart queues, voicemail to email and call reports",
            ]),
            "To see if we're a good fit, could you spare two minutes for this short form? It covers your sites, users,"
            " handsets and phone numbers, and lets us send an accurate, no-obligation quote."
            + (f" Please use this email address ({email}) on the form, so your answers link straight to your enquiry."
               if email else ""),
            f"Fill in the 2-minute form: {link}",
            f"I've attached a one-page overview of how we help {who}.",
            "Rather talk it through? Just reply with a good time to call.",
            build_signature(get_sender()),
            "P.S. Not the right time? Just reply \"no thanks\" and I won't chase.",
        ])
        return subject, body
    if follow_up:
        subject = f"A quick 2-minute form for {company}"
        intro = (f"I emailed recently about a phone system that works with the software {company} already uses, "
                 "so calls, contacts and call notes all sit in one place.")
    else:
        subject = f"Your phone system, {company}: a quick 2-minute form"
        who = sector_plural or "businesses"
        intro = (f"We help {who} like {company} move to modern cloud phones that work with the software they "
                 "already use, so calls, contacts and call notes all sit in one place.")
    body = "\n\n".join([
        hello,
        intro,
        "To put together an accurate, no-obligation quote, could you spare two minutes for this short form? "
        "It covers your sites, users, handsets and phone numbers, so we don't need to take up your time with a long call."
        + (f" Please use this email address ({email}) on the form, so your answers link straight to your enquiry."
           if email else ""),
        f"Fill in the 2-minute form: {link}",
        "Rather talk it through? Just reply with a good time to call.",
        build_signature(get_sender()),
        "P.S. Not the right time? Just reply \"no thanks\" and I won't chase.",
    ])
    return subject, body


def survey_status(tags: List[str], done_value: Any = None, rec: Optional[Dict[str, Any]] = None) -> str:
    low = [t.lower() for t in tags or []]
    if any(w in t for t in low for w in BLOCKED_SURVEY_WORDS):
        return "⛔ Not interested"
    if done_value in (True, "true", "Yes", "yes", "TRUE") or SURVEY_DONE_TAG.lower() in low:
        return "✅ Completed"
    if SURVEY_TAG.lower() in low or (rec or {}).get("survey_sent_at"):
        return "📨 Sent"
    return "—"


BLOCKED_SURVEY_WORDS = ("not interested",)


def zoho_survey_info(ids: List[str]) -> Dict[str, Dict[str, Any]]:
    """{lead id: {'tags': [...], 'done': value}} for up to a few hundred leads (100 per call)."""
    out: Dict[str, Dict[str, Any]] = {}
    use_done = True
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        body = None
        if use_done and SURVEY_DONE_FIELD:
            try:
                body = ZOHO._request("GET", "/crm/v8/Leads",
                                     params={"ids": ",".join(chunk), "fields": f"Tag,{SURVEY_DONE_FIELD}"})
            except ZohoError:
                use_done = False  # The 'survey completed' field isn't in Zoho (yet): tags only
        if body is None:
            body = ZOHO._request("GET", "/crm/v8/Leads", params={"ids": ",".join(chunk), "fields": "Tag"})
        for r in (body or {}).get("data") or []:
            out[str(r.get("id"))] = {
                "tags": [str(t.get("name") if isinstance(t, dict) else t) for t in (r.get("Tag") or [])],
                "done": r.get(SURVEY_DONE_FIELD) if use_done else None}
    return out


def zoho_add_tag(record_id: str, tag: str) -> None:
    """Adds a tag to a lead (Zoho creates the tag the first time it's used)."""
    body = ZOHO._request("POST", f"/crm/v8/Leads/{record_id}/actions/add_tags",
                         json={"tags": [{"name": tag}], "over_write": False})
    row = ((body or {}).get("data") or [{}])[0]
    if row.get("status") not in ("success", None) and row.get("code") not in ("SUCCESS", None):
        raise ZohoError(f"Zoho CRM error: {row.get('message') or row.get('code') or 'tag not added'}")


def survey_sent_today(log: Dict[str, Any]) -> int:
    """Survey follow-ups sent today (first-contact surveys are already counted as normal sends)."""
    today = now_uk().date().isoformat()
    return sum(1 for r in log.values() if r.get("survey_kind") == "follow_up"
               and str(r.get("survey_sent_at", "")).startswith(today))


def send_surveys(targets: List[Dict[str, Any]], sender: Optional[Dict[str, Any]], follow_up: bool,
                 origin: str = "survey", new_status: Optional[str] = None, intro: bool = False) -> None:
    """Emails the survey form link from Zoho to each target, adds a note and the 'Survey sent' tag.
    target = {key, lead_id, company, contact, email, phone, sector_plural, record}"""
    done, problems = [], []
    changes: Dict[str, Dict[str, Any]] = {}
    log = get_sent_log()
    who = get_sender().get("name") or SURVEY_APP
    stamp = now_uk().strftime("%d %b %Y %H:%M")
    progress = st.progress(0.0, text="Sending survey forms through Zoho…")
    try:
        for n, t in enumerate(targets, start=1):
            name = t.get("company") or t.get("email") or "Lead"
            progress.progress(n / max(1, len(targets)), text=f"Sending {n} of {len(targets)} · {name}")
            to = (t.get("email") or "").strip()
            if not t.get("lead_id"):
                problems.append(f"{name}: not a Zoho lead, so no survey was sent")
                continue
            if not to or not sender:
                problems.append(f"{name}: no valid email address" if sender else f"{name}: no From address in Zoho")
                continue
            contact = t.get("contact") or ""
            first = contact.split()[0] if contact and contact not in ("Team", "there") else ""
            link = survey_link(t["lead_id"], t.get("company", ""), "" if contact in ("Team", "there") else contact,
                               to, t.get("phone", ""))
            subject, body = survey_email(first, t.get("company", ""), link, follow_up, t.get("sector_plural", ""),
                                          "" if survey_signed() else to, intro=intro, crm=survey_crm(t.get("vertical")))
            try:
                att = []
                if intro:  # The one-page overview PDF, personalised to the firm
                    vert = t.get("vertical") or "General Business"
                    lead_obj = t.get("lead") or ScrapedLead(company_name=t.get("company") or "Your business",
                                                            crm_id=t["lead_id"])
                    pdf = create_sector_overview_pdf(lead_obj, vert if vert in VERTICAL_PRESETS else "General Business")
                    att = [ZOHO.upload_file(f"SY_Communications_overview_{draft_filename_part(t.get('company') or 'you')}.pdf",
                                            pdf)]
                ZOHO.send_mail(t["lead_id"], sender, to, "" if contact in ("Team", "there") else contact,
                               subject, _email_body_html(body, subject), att)
            except ZohoError as exc:
                problems.append(f"{name}: not sent. {exc}")
                continue
            try:
                if new_status:
                    ZOHO.update_lead(t["lead_id"], {"Lead_Status": new_status})
                ZOHO.add_note(t["lead_id"], f"{SURVEY_APP}: {'introduction + ' if intro else ''}survey form emailed",
                              f"{'Introduction with overview PDF and survey form' if intro else 'Survey form'}"
                              f" {'follow-up ' if follow_up else ''}emailed by {who} via {SURVEY_APP} on {stamp}."
                              f"\nTo: {to}\nSubject: {subject}\nForm: {link}")
            except ZohoError as exc:
                problems.append(f"{name}: sent, but the note wasn't added. {exc}")
            try:
                zoho_add_tag(t["lead_id"], SURVEY_TAG)
            except ZohoError as exc:
                problems.append(f"{name}: sent, but the '{SURVEY_TAG}' tag wasn't added. {exc}")
            now_iso = now_uk().isoformat(timespec="seconds")
            rec = dict(log.get(t["key"]) or t.get("record") or {})
            rec.update(survey_sent_at=now_iso, survey_sent_by=who, survey_from=sender.get("email", ""),
                       survey_kind="follow_up" if follow_up else "first", survey_intro=bool(intro))
            if not follow_up:  # First contact: the survey IS the email, so log it like a send
                rec.update(via="zoho", status="Intro + survey sent via Zoho" if intro else "Survey sent via Zoho",
                           subject=subject, sent_at=now_iso, sent_by=who, to=to, from_address=sender.get("email", ""))
            changes[t["key"]] = rec
            if len(changes) >= 5:  # Save as we go
                record_sent(dict(changes))
                changes.clear()
            done.append(name)
    finally:
        if changes:
            try:
                record_sent(dict(changes))
            except BaseException:
                save_log_quietly(SENT_LOG, dict(changes), f"{SURVEY_APP}: surveys saved after the page was interrupted")
                raise
            changes.clear()
    progress.empty()
    st.session_state.pop("survey_info", None)  # Re-read survey status next time
    st.session_state["zoho_push_result"] = {"done": done, "problems": problems, "origin": origin, "prepare": False}


SURVEY_SOURCE = _secret_value("SURVEY_LEAD_SOURCE", "Survey form")
SURVEY_LEAD_ID_FIELD = _secret_value("SURVEY_LEAD_ID_FIELD", "Survey_Lead_ID")


def survey_leftovers() -> List[Dict[str, Any]]:
    """The extra leads the webform leaves behind once its answers have been copied onto the original lead."""
    src = SURVEY_SOURCE.replace("'", "\\'")
    q = (f"select id, Company, Email, Created_Time from Leads where Lead_Source = '{src}' "
         f"and {SURVEY_LEAD_ID_FIELD} is not null order by Created_Time desc limit 0, 200")
    body = ZOHO._request("POST", "/crm/v8/coql", json={"select_query": q})
    return (body or {}).get("data") or []


def delete_zoho_leads(ids: List[str]) -> int:
    """Moves leads to Zoho's recycle bin (restorable there for 60 days). Returns how many went."""
    gone = 0
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        body = ZOHO._request("DELETE", "/crm/v8/Leads", params={"ids": ",".join(chunk)}) or {}
        gone += sum(1 for r in body.get("data") or [] if r.get("status") == "success")
    return gone


def render_survey_tidy() -> None:
    with st.expander("🧹  Tidy up leftover survey leads", expanded=False):
        st.caption(f"Each form submission creates a spare lead (Lead Source '{SURVEY_SOURCE}') once its answers are"
                   " copied onto the original lead. This finds those spares and moves them to Zoho's recycle bin."
                   " Forwarded forms that matched no lead are kept.")
        if st.session_state.get("survey_tidy_msg"):
            st.success(st.session_state.pop("survey_tidy_msg"))
        if st.button("Find leftover survey leads", key="sv_tidy_find"):
            try:
                st.session_state["survey_leftovers"] = survey_leftovers()
            except ZohoError as exc:
                st.session_state.pop("survey_leftovers", None)
                st.error(f"Couldn't search Zoho: {exc}. If the field name differs, set SURVEY_LEAD_ID_FIELD in Secrets"
                         f" to the Survey Lead ID field's API name (currently {SURVEY_LEAD_ID_FIELD}).")
        found = st.session_state.get("survey_leftovers")
        if found is None:
            return
        if not found:
            st.info("Nothing to tidy: no leftover survey leads.")
            return
        st.dataframe(pd.DataFrame([{"Company": r.get("Company") or "", "Email": r.get("Email") or "",
                                    "Submitted": str(r.get("Created_Time") or "")[:16].replace("T", " ")} for r in found]),
                     hide_index=True, **FULL_WIDTH)
        try:
            pop = st.popover(f"🗑  Move {len(found)} to the recycle bin", **FULL_WIDTH)
        except TypeError:
            pop = st.popover(f"🗑  Move {len(found)} to the recycle bin")
        with pop:
            st.markdown(f"Move **{len(found)}** spare survey leads to Zoho's recycle bin?")
            st.caption("The original leads keep the answers. These can be restored from the recycle bin for 60 days.")
            if st.button("Yes, tidy them up", type="primary", key="sv_tidy_go", **FULL_WIDTH):
                try:
                    n = delete_zoho_leads([str(r["id"]) for r in found if r.get("id")])
                    st.session_state["survey_tidy_msg"] = f"{n} leftover survey lead(s) moved to the recycle bin."
                except ZohoError as exc:
                    st.session_state["survey_tidy_msg"] = f"Stopped part way: {exc}"
                st.session_state.pop("survey_leftovers", None)
                st.rerun()


SURVEY_RESPONSES = SentLog("GITHUB_SURVEY_PATH", "survey_responses.json", ".survey_responses.json")


def survey_days_ago(rec: Dict[str, Any]) -> Optional[int]:
    try:
        sent = datetime.fromisoformat(str(rec.get("sent_at")))
        if sent.tzinfo is None:
            sent = sent.replace(tzinfo=now_uk().tzinfo)
        return max(0, (now_uk() - sent).days)
    except Exception:
        return None


# Leads with any tag containing these words are never loaded, in every app (e.g. "Not Interested", "NOT INTERESTED 2025")
BLOCKED_TAG_WORDS = ("not interested",)


# ---- Tags: "Not Interested" is always left out; other tags can be excluded from the dropdown (saved for everyone) ----
TAG_SETTINGS = SentLog("GITHUB_CRM_SETTINGS_PATH", "crm_settings.json", ".crm_settings.json")


def get_tag_settings() -> Dict[str, Any]:
    if "tag_settings_data" not in st.session_state:
        st.session_state["tag_settings_data"] = TAG_SETTINGS.load()
    return st.session_state["tag_settings_data"]


def save_tag_setting(key: str, value: Any) -> Optional[str]:
    try:
        st.session_state["tag_settings_data"] = TAG_SETTINGS.apply({key: value}, f"Lead Revival: {key} updated")
        return None
    except Exception as exc:
        st.session_state.setdefault("tag_settings_data", {})[key] = value
        return str(exc)


def known_lead_tags() -> List[str]:
    names = set(get_tag_settings().get("known_tags") or []) | set(st.session_state.get("seen_tags") or [])
    return sorted(names, key=str.lower)


def excluded_lead_tags() -> List[str]:
    picked = get_tag_settings().get("exclude_tag_names")
    return list(picked) if isinstance(picked, list) else []


def lead_tag_blocked(name: str, picked: Set[str]) -> bool:
    low = name.strip().lower()
    return any(w in low for w in BLOCKED_TAG_WORDS) or low in picked


def remember_lead_tags(seen: Set[str]) -> None:
    st.session_state["seen_tags"] = sorted(set(st.session_state.get("seen_tags") or []) | seen)
    stored = set(get_tag_settings().get("known_tags") or [])
    if seen and not seen <= stored:
        save_tag_setting("known_tags", sorted(stored | seen, key=str.lower))


def _tags_on_every_lead(limit: int = 60000) -> Tuple[Set[str], int, int]:
    """Every tag name used on any lead, read 200 leads at a time with the Get Records API.
    Returns (tag names, leads read, leads carrying at least one tag)."""
    seen: Set[str] = set()
    params: Dict[str, Any] = {"fields": "Last_Name,Tag", "per_page": 200, "page": 1}
    read = tagged = 0
    while read < limit:
        body = ZOHO._request("GET", "/crm/v8/Leads", params=params) or {}
        rows = body.get("data") or []
        for r in rows:
            names = [str(t.get("name") if isinstance(t, dict) else t) for t in (r.get("Tag") or []) if t]
            names = [n for n in names if n and n != "None"]
            tagged += bool(names)
            seen.update(names)
        read += len(rows)
        info = body.get("info") or {}
        if not rows or not info.get("more_records"):
            break
        if info.get("next_page_token"):
            params = {"fields": "Last_Name,Tag", "per_page": 200, "page_token": info["next_page_token"]}
        else:
            params["page"] = params.get("page", 1) + 1
    return seen, read, tagged


def fetch_lead_tag_list() -> str:
    """Fills the tag dropdown and returns a plain-English report of what Zoho sent back.
    1) Zoho's own tag list for Leads (needs the tags permission). 2) If that fails or comes back empty,
    reads the tags off every lead instead. Both are combined, so nothing is missed."""
    seen: Set[str] = set()
    notes: List[str] = []
    try:
        body = ZOHO._request("GET", "/crm/v8/settings/tags", params={"module": "Leads"}) or {}
        listed = {str(t.get("name")) for t in body.get("tags") or [] if isinstance(t, dict) and t.get("name")}
        seen |= listed
        notes.append(f"Zoho's tag list for Leads has {len(listed)} tag{'s' if len(listed) != 1 else ''}.")
    except ZohoError as exc:
        listed = set()
        notes.append("Zoho's tag list wasn't available (" + str(exc).replace("Zoho CRM error: ", "") + ").")
    if not listed:
        try:
            found, read, tagged = _tags_on_every_lead()
            seen |= found
            notes.append(f"Checked {read:,} leads: {tagged:,} carry a tag, using {len(found)} different "
                         f"tag{'s' if len(found) != 1 else ''}.")
        except ZohoError as exc:
            notes.append("Couldn't read the leads either: " + str(exc).replace("Zoho CRM error: ", "") + ".")
    remember_lead_tags(seen)
    if seen:
        shown = sorted(seen, key=str.lower)
        notes.append("Tags found: " + ", ".join(
            t + (" (always left out)" if any(w in t.lower() for w in BLOCKED_TAG_WORDS) else "") for t in shown) + ".")
    return " ".join(notes)


# ---- Existing customers: never emailed as leads (SY Comms, SY Plus and SW Telecoms customers all live in Zoho) ----
# Shared or our own email domains never count as "the customer's domain"
SHARED_EMAIL_DOMAINS = FREE_MAIL_DOMAINS | {
    "outlook.co.uk", "msn.com", "mail.com", "protonmail.com", "proton.me", "ymail.com", "rocketmail.com",
    "plus.net", "plusnet.com", "ntlworld.com", "blueyonder.co.uk", "tiscali.co.uk", "zen.co.uk", "aol.co.uk",
    "onmicrosoft.com", "sycomms.co.uk", "syplus.co.uk", "southwalestelecoms.co.uk", "callscope.co.uk",
    "novalinkhardware.co.uk", "mypaconnect.co.uk",
}
_CO_WORDS = re.compile(r"\b(ltd|limited|plc|llp|llc|inc|the|uk|co|and)\b")


def _norm_company(name: str) -> str:
    s = re.sub(r"[^a-z0-9 ]+", " ", str(name or "").lower().replace("&", " and "))
    s = " ".join(_CO_WORDS.sub(" ", s).split())
    return s if len(s.replace(" ", "")) >= 4 else ""


def _domain_of(value: str) -> str:
    v = str(value or "").strip().lower()
    if "@" in v:
        v = v.split("@")[-1]
    v = re.sub(r"^[a-z]+://", "", v).split("/")[0].split("?")[0]
    v = v[4:] if v.startswith("www.") else v
    if not v or "." not in v or v in SHARED_EMAIL_DOMAINS or v.endswith(".onmicrosoft.com"):
        return ""
    return v


def _norm_phone(value: str) -> str:
    d = re.sub(r"\D", "", str(value or ""))
    if d.startswith("44"):
        d = "0" + d[2:]
    return d[-10:] if len(d) >= 10 else ""


def customer_index(force: bool = False) -> Tuple[Dict[str, Any], Optional[str]]:
    """Emails, email/web domains, company names and phone numbers of every Zoho Account and Contact.
    Cached for an hour. Returns (index, error)."""
    cached = st.session_state.get("customer_index")
    if cached and not force and time.time() - cached[0] < 3600:
        return cached[1], cached[2]
    idx: Dict[str, Any] = {"emails": set(), "domains": set(), "names": set(), "phones": set(), "accounts": 0, "contacts": 0}
    err = None
    plans = (("Accounts", [["Account_Name", "Phone", "Website"], ["Account_Name", "Phone"], ["Account_Name"]],
              "Account_Name is not null"),
             ("Contacts", [["Email", "Secondary_Email", "Phone", "Mobile"], ["Email", "Phone"], ["Email"]],
              "Last_Name is not null"))
    for module, field_sets, where in plans:
        rows, last_exc = None, None
        for fields in field_sets:  # Fall back if a field isn't in this Zoho
            try:
                rows = ZOHO.records(module, fields, where)
                break
            except ZohoError as exc:
                last_exc = exc
                if "permission" in str(exc).lower() or "scope" in str(exc).lower():
                    break
        if rows is None:
            err = f"{module}: {last_exc}"
            continue
        idx["accounts" if module == "Accounts" else "contacts"] = len(rows)
        for r in rows:
            for f in ("Email", "Secondary_Email"):
                e = clean_email(r.get(f) or "") if r.get(f) else None
                if e:
                    idx["emails"].add(e.lower())
                    if _domain_of(e):
                        idx["domains"].add(_domain_of(e))
            if _domain_of(r.get("Website") or ""):
                idx["domains"].add(_domain_of(r.get("Website") or ""))
            if _norm_company(r.get("Account_Name") or ""):
                idx["names"].add(_norm_company(r.get("Account_Name") or ""))
            for f in ("Phone", "Mobile"):
                if _norm_phone(r.get(f) or ""):
                    idx["phones"].add(_norm_phone(r.get(f) or ""))
    if not (idx["accounts"] or idx["contacts"]) and err:
        return idx, err
    st.session_state["customer_index"] = (time.time(), idx, err)
    return idx, err


def customer_match(idx: Dict[str, Any], company: str = "", emails: Optional[List[str]] = None,
                   phones: Optional[List[str]] = None, website: str = "") -> str:
    """Why this looks like an existing customer ('' if it doesn't)."""
    if not idx:
        return ""
    for e in emails or []:
        e = str(e or "").strip().lower()
        if not e:
            continue
        if e in idx["emails"]:
            return f"customer email {e}"
        if _domain_of(e) and _domain_of(e) in idx["domains"]:
            return f"customer domain {_domain_of(e)}"
    if _domain_of(website) and _domain_of(website) in idx["domains"]:
        return f"customer website {_domain_of(website)}"
    if _norm_company(company) and _norm_company(company) in idx["names"]:
        return f"customer account '{company}'"
    for ph in phones or []:
        if _norm_phone(ph) and _norm_phone(ph) in idx["phones"]:
            return f"customer phone {ph}"
    return ""


def lead_customer_reason(rec: Dict[str, Any], idx: Dict[str, Any]) -> str:
    return customer_match(idx, rec.get("Company") or "", [rec.get("Email") or "", rec.get("Secondary_Email") or ""],
                          [rec.get("Phone") or "", rec.get("Mobile") or ""], rec.get("Website") or "")


def drop_customers(recs: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int, Optional[str]]:
    """Leaves out leads that match an existing customer (Zoho Accounts and Contacts). (kept, removed, error)."""
    if not get_tag_settings().get("skip_customers", True):
        return recs, 0, None
    idx, err = customer_index()
    if not (idx.get("accounts") or idx.get("contacts")):
        return recs, 0, err or "no Accounts or Contacts found"
    kept, out = [], []
    for r in recs:
        why = lead_customer_reason(r, idx)
        (out if why else kept).append(r)
    st.session_state["customer_examples"] = [(r.get("Company") or "", lead_customer_reason(r, idx)) for r in out[:5]]
    return kept, len(out), err


def render_customer_check_box(key: str = "cust") -> None:
    """The toggle plus what the customer check found."""
    on = bool(get_tag_settings().get("skip_customers", True))

    def _save() -> None:
        save_tag_setting("skip_customers", bool(st.session_state.get(f"{key}_skip")))
    st.session_state.setdefault(f"{key}_skip", on)
    st.toggle("Leave out existing customers", key=f"{key}_skip", on_change=_save,
              help="Checks each lead against every Account and Contact in Zoho (SY Comms, SY Plus and SW Telecoms"
                   " customers): same email, email domain, website, company name or phone number. Matching leads"
                   " are never loaded or emailed. Shared with everyone.")


def drop_blocked_tags(recs: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int, Optional[str]]:
    """Removes leads tagged Not Interested, or with any tag picked under Excluded tags.
    Returns (kept, number removed, error). Also remembers every tag seen, for the dropdown."""
    ids = [str(r.get("id")) for r in recs if r.get("id")]
    if not ids:
        return recs, 0, None
    try:
        tags = ZOHO.lead_tags(ids)
    except ZohoError as exc:
        return recs, 0, str(exc)
    st.session_state["lead_tag_map"] = tags
    remember_lead_tags({n for names in tags.values() for n in names})
    picked = {t.strip().lower() for t in excluded_lead_tags()}
    blocked = {rid: [n for n in names if lead_tag_blocked(n, picked)] for rid, names in tags.items()}
    blocked = {rid: hits for rid, hits in blocked.items() if hits}
    st.session_state["blocked_tag_names"] = sorted({h for hits in blocked.values() for h in hits}, key=str.lower)
    return [r for r in recs if str(r.get("id")) not in blocked], len(blocked), None


def render_log_repair() -> None:
    """One-off: finds sends that the old 1 MB bug wiped from a campaign's log, and puts them back."""
    with st.expander("🛟  Check sent logs for lost records", expanded=False):
        st.caption("Until 18 Dec, a sent log that grew past 1 MB on GitHub could be wiped by the next save (the IT"
                   " support log was). That's fixed. This checks each campaign's saved history on GitHub and puts any"
                   " lost sends back, so the gap between campaigns, Lead Overview and the weekly summary are right again.")
        if st.button("🔍  Check every campaign's log", key="repair_scan", **FULL_WIDTH):
            found, bar = {}, st.progress(0.0, text="Checking GitHub history…")
            defs = list(_all_campaign_defs().items())
            for n, (k, c) in enumerate(defs, 1):
                log = SentLog(c["log_secret"], c["log_file"], c["log_local"])
                if log.backend != "github":
                    continue
                try:
                    lost, nv = log.lost_records(progress=lambda f, n=n: bar.progress(
                        min(((n - 1) + f) / len(defs), 1.0), text=f"Checking {c['label']} ({n} of {len(defs)})…"))
                except Exception as exc:
                    found[k] = {"label": c["label"], "error": str(exc)}
                    continue
                if lost:
                    found[k] = {"label": c["label"], "lost": lost, "versions": nv}
            bar.empty()
            st.session_state["repair_found"] = found
        found = st.session_state.get("repair_found")
        if found is None:
            return
        rows = [(v["label"], len(v.get("lost") or {}), v.get("error", "")) for v in found.values()]
        if not any(r[1] for r in rows):
            st.success("All campaign logs are complete. Nothing to restore."
                       + (" (Some couldn't be checked: " + "; ".join(f"{r[0]}: {r[2]}" for r in rows if r[2]) + ")"
                          if any(r[2] for r in rows) else ""))
            return
        st.dataframe(pd.DataFrame([{"Campaign": r[0], "Sends to restore": r[1], "Note": r[2]} for r in rows]),
                     hide_index=True, use_container_width=True)
        total = sum(r[1] for r in rows)
        if st.button(f"🛟  Restore {total:,} sends", type="primary", key="repair_go", **FULL_WIDTH):
            errs, done = [], 0
            for k, v in found.items():
                if not v.get("lost"):
                    continue
                c = _all_campaign_defs().get(k)
                if not c:
                    continue
                try:
                    SentLog(c["log_secret"], c["log_file"], c["log_local"]).apply(
                        dict(v["lost"]), f"Lead Revival: restored {len(v['lost'])} sends lost by the 1 MB bug")
                    done += len(v["lost"])
                except Exception as exc:
                    errs.append(f"{v['label']}: {exc}")
            st.session_state.pop("repair_found", None)
            st.session_state.pop("sent_log_data", None)
            st.session_state.pop("all_sends_cache", None)
            (st.warning if errs else st.success)(f"Restored {done:,} sends." + (" " + "; ".join(errs) if errs else ""))


def render_excluded_tags_box() -> None:
    """The 🚫 Excluded tags dropdown (fixed label so it stays open while used)."""
    with st.expander("🚫  Excluded tags", expanded=False):
        all_tags = known_lead_tags()
        now = excluded_lead_tags()
        st.caption("Leads carrying any of these Zoho tags are never loaded. Anything tagged Not Interested is always"
                   " left out as well. Saved for everyone."
                   + ("" if all_tags else " Click the button below (or load leads once) to fill the list."))
        opts = sorted({t for t in set(all_tags) | set(now)  # Not Interested is always excluded, so not offered
                       if not any(w in t.lower() for w in BLOCKED_TAG_WORDS)}, key=str.lower)
        t1, t2 = columns([2.2, 1])
        with t1:
            new = st.multiselect("Leave out anything tagged", opts, default=now, placeholder="Pick tags to exclude",
                                 key=f"lead_excl_{st.session_state.get('lead_excl_ver', 0)}_{abs(hash(tuple(opts + now))) % 10**6}")
        with t2:
            changed = sorted(t.lower() for t in new) != sorted(t.lower() for t in now)
            if st.button("Save", key="lead_excl_save", disabled=not changed, **FULL_WIDTH):
                err = save_tag_setting("exclude_tag_names", list(new))
                st.session_state["lead_excl_ver"] = st.session_state.get("lead_excl_ver", 0) + 1
                st.session_state["lead_excl_msg"] = (f"Saved for this session only: {err}" if err else
                                                     "Saved. Click Load leads again to apply it.")
                st.rerun()
        if st.button("🔄  Get tags from Zoho" if not all_tags else "🔄  Refresh the tag list", key="lead_tags_fetch",
                     disabled=not ZOHO.configured):
            with st.spinner("Reading tags from Zoho (this can take up to a minute the first time)…"):
                tag_report = fetch_lead_tag_list()
            st.session_state["lead_excl_ver"] = st.session_state.get("lead_excl_ver", 0) + 1
            st.session_state["lead_excl_msg"] = tag_report
            st.rerun()
        if st.session_state.get("lead_excl_msg"):
            st.info(st.session_state.pop("lead_excl_msg"))
        if now:
            st.caption("Now excluding: Not Interested, " + ", ".join(now) + ".")


# ---- Areas: UK postcode areas, grouped into regions ----

def load_zoho_meta() -> Optional[str]:
    """Fetches Lead fields/statuses and the org's URL name once per session. Returns an error or None."""
    if "zoho_fields" in st.session_state:
        return None
    try:
        st.session_state["zoho_fields"] = ZOHO.lead_fields()
    except ZohoError as exc:
        return str(exc)
    st.session_state["zoho_org_domain"] = ZOHO.org_domain()
    return None


OUTREACH_MODES = ["✉️  New outreach: leads not emailed yet", "🔁  Follow-ups: leads already emailed"]


def render_survey_page() -> None:
    """Surveys: new outreach straight from Zoho (intro + form), or follow-ups to leads this app has already emailed."""
    if CLEANSE_MODE:
        mode = OUTREACH_MODES[0]
    else:
        mode = st.radio("What would you like to send?", OUTREACH_MODES, key="sv_mode", horizontal=True,
                        label_visibility="collapsed")
    if mode == OUTREACH_MODES[0]:
        render_survey_outreach()
    else:
        render_survey_followups()


def outreach_contact(r: Dict[str, Any]) -> str:
    return " ".join(x for x in ((r.get("First_Name") or "").strip(), (r.get("Last_Name") or "").strip()) if x)


def render_survey_outreach() -> None:
    """Fresh Zoho leads (e.g. Lead Source NWT) that nobody has emailed: send the intro + 2-minute form."""
    section_header("01", "New outreach",
                   "Pick a Lead Source, load the leads nobody has emailed yet, and send each a short introduction with"
                   " the overview PDF and the 2-minute form. Every answer comes straight back onto the lead.")
    if not survey_form_url():
        st.info("Add the form link first: SURVEY_FORM_URL (and SURVEY_SIGNING_KEY) in this app's Secrets, then reboot.")
        return
    if not ZOHO.configured:
        st.warning("Zoho isn't connected, so emails can't be sent.")
        return
    err = load_zoho_meta()
    if err:
        st.error(err)
        return
    show_zoho_push_result("survey_new")
    ss = st.session_state
    fields = ss.get("zoho_fields") or {}
    sources = ZOHO.picklist_values(fields, "Lead_Source") + [NO_VALUE]
    statuses = ZOHO.lead_statuses(fields) + [NO_VALUE]
    if "sv_new_src" not in ss:
        ss["sv_new_src"] = [x for x in sources if x.strip().lower() == "nwt"] or []
    if "sv_new_status" not in ss:
        ss["sv_new_status"] = [x for x in statuses if x.lower() in ("not contacted", "not-contacted")] or [NO_VALUE]
    f1, f2 = st.columns(2)
    f1.multiselect("Lead Source", sources, key="sv_new_src", placeholder="All sources")
    f2.multiselect("Lead Status", statuses, key="sv_new_status",
                   help=f"Which leads to pull. '{NO_VALUE}' means no status set (common after an import).")
    if st.button("Load leads", type="primary", key="sv_new_load", disabled=not ss["sv_new_status"], **FULL_WIDTH):
        with st.spinner("Pulling leads from Zoho…"):
            try:
                recs = ZOHO.leads(ss["sv_new_status"], fields, ss["sv_new_src"], True, order_by="Created_Time")
            except ZohoError as exc:
                st.error(str(exc))
                recs = None
        if recs is not None:
            log = get_sent_log()
            other = other_app_contacted()
            before = len(recs)
            recs = [r for r in recs if str(r.get("id")) not in log and str(r.get("id")) not in other
                    and not r.get("Email_Opt_Out") and (r.get("Email") or "").strip()]
            emailed_out = before - len(recs)
            old_map = dict(ss.get("lead_tag_map") or {})
            recs, n_tagged, tag_err = drop_blocked_tags(recs)
            recs, _n_cu, _cu_err = drop_customers(recs)
            n_tagged += _n_cu
            if _cu_err and get_tag_settings().get("skip_customers", True):
                tag_err = ((tag_err + "; ") if tag_err else "") + f"customer check: {_cu_err}"
            tag_map = ss.get("lead_tag_map") or {}
            ss["lead_tag_map"] = {**old_map, **tag_map}
            recs = [r for r in recs if SURVEY_TAG.lower() not in [t.lower() for t in tag_map.get(str(r.get("id")), [])]]
            for r in recs:
                r["_sector"] = guess_sector(r.get("Company") or "", r.get("Industry") or "", r.get("Description") or "")
            ss["sv_new_recs"] = recs
            ss["sv_new_info"] = (before, emailed_out, n_tagged, tag_err)
            ss["sv_new_start"], ss["sv_new_on"] = 0, False
            ss["sv_new_ver"] = ss.get("sv_new_ver", 0) + 1
    recs = ss.get("sv_new_recs")
    if recs is None:
        st.caption("Pick the Lead Source (e.g. NWT) and status, then Load leads.")
        return
    info = ss.get("sv_new_info") or (0, 0, 0, None)
    st.caption(f"{len(recs):,} leads ready to email, newest first. Left out: {info[1]:,} already emailed (by this app or"
               f" MY PA), opted out or without an email, and {info[2]:,} tagged Not Interested, excluded or existing customers."
               + (f" ⚠️ Couldn't check tags: {info[3]}" if info[3] else ""))
    if not recs:
        return
    find = st.text_input("Search", key="sv_new_find", placeholder="Company, name or email").strip().lower()
    view = [r for r in recs if not find or find in " ".join(
        [r.get("Company") or "", outreach_contact(r), r.get("Email") or ""]).lower()]
    start = ss.get("sv_new_start", 0)
    if start >= len(view):
        start = 0
    b0, b1, b2, b3 = st.columns([1.1, 1, 1.2, 1])
    batch = batch_size_picker("sv_batch_size", b0)
    if b1.button(f"☑  Select {batch}", key="sv_new_first", disabled=not view, **FULL_WIDTH):
        start, ss["sv_new_on"] = 0, True
        ss["sv_new_ver"] = ss.get("sv_new_ver", 0) + 1
    if b2.button(f"Select next {batch}  →", key="sv_new_next", disabled=not view, **FULL_WIDTH):
        start = start + batch if ss.get("sv_new_on") else 0
        if start >= len(view):
            start = 0
        ss["sv_new_on"] = True
        ss["sv_new_ver"] = ss.get("sv_new_ver", 0) + 1
    if b3.button("✕  Clear ticks", key="sv_new_clear", **FULL_WIDTH):
        ss["sv_new_on"] = False
        ss["sv_new_ver"] = ss.get("sv_new_ver", 0) + 1
    ss["sv_new_start"] = start
    picked = {str(r.get("id")) for r in view[start:start + batch]} if ss.get("sv_new_on") else set()
    if picked:
        st.caption(f"Ticked {start + 1}–{start + len(picked)} of {len(view)}. Untick any to skip, or tick extra ones.")
    df = pd.DataFrame([{
        "id": str(r.get("id")), "Send": str(r.get("id")) in picked, "Company": r.get("Company") or "",
        "Contact": outreach_contact(r), "Email": r.get("Email") or "", "Sector": r.get("_sector") or "",
        "Source": r.get("Lead_Source") or "", "Status": r.get("Lead_Status") or "",
        "Added": str(r.get("Created_Time") or "")[:10],
    } for r in view], columns=["id", "Send", "Company", "Contact", "Email", "Sector", "Source", "Status", "Added"])
    edited = st.data_editor(
        df, hide_index=True, key=f"sv_new_tbl_{ss.get('sv_new_ver', 0)}_{find}",
        column_order=["Send", "Company", "Contact", "Email", "Sector", "Source", "Status", "Added"],
        disabled=["Company", "Contact", "Email", "Sector", "Source", "Status", "Added"],
        column_config={"Send": st.column_config.CheckboxColumn("Send", width=60)},
        height=min(38 + 35 * len(df), 460), **FULL_WIDTH)
    chosen_ids = [i for i, v in zip(df["id"], list(edited["Send"])) if v]
    by_id = {str(r.get("id")): r for r in view}
    chosen = [by_id[i] for i in chosen_ids if i in by_id]

    k1, k2 = st.columns([1.3, 1])
    kind = k1.radio("Email", [SURVEY_KIND_INTRO, SURVEY_KIND_FORM], key="sv_new_kind",
                    help="Intro + survey: a short introduction, the overview PDF for their sector and the 2-minute form.")
    st_opts = ZOHO.lead_statuses(fields)
    default_status = next((x for x in st_opts if x.lower() == "attempted to contact"), None)
    new_status = k2.selectbox("Then set Lead Status to", ([default_status] if default_status else [])
                              + [x for x in st_opts if x != default_status] + ["Don't change it"], key="sv_new_set")
    if new_status == "Don't change it":
        new_status = None
    senders, s_err = zoho_senders()
    if s_err or not senders:
        st.error(s_err or "Zoho didn't return any address to send from.")
        return
    if CLEANSE_MODE:
        frm = cleanse_sender(senders)
        if not frm:
            st.error(f"Zoho won't send from {CLEANSE_FROM} yet.")
            return
        st.caption(f"✉️ Sending from **{esc(frm['email'])}**")
    else:
        st.selectbox("Send from", list(range(len(senders))), key="sv_new_from",
                     format_func=lambda i: f"{senders[i].get('user_name') or ''} <{senders[i]['email']}>".strip()
                     + (" · org address" if senders[i].get("type") == "org_email" else ""))
        idx = ss.get("sv_new_from", 0)
        frm = senders[idx] if isinstance(idx, int) and 0 <= idx < len(senders) else senders[0]

    def target(r: Dict[str, Any]) -> Dict[str, Any]:
        vert = r.get("_sector") if r.get("_sector") in VERTICAL_PRESETS else "General Business"
        return {"key": str(r["id"]), "lead_id": str(r["id"]), "company": (r.get("Company") or "").strip(),
                "contact": outreach_contact(r), "email": (r.get("Email") or "").strip(),
                "phone": r.get("Phone") or r.get("Mobile") or "", "sector_plural": survey_sector_plural(vert),
                "vertical": vert,
                "lead": ScrapedLead(company_name=(r.get("Company") or "Your business").strip(), crm_id=str(r["id"])),
                "record": {"company_name": r.get("Company") or "", "to": r.get("Email") or "",
                           "contact": outreach_contact(r) or "Team", "vertical": vert}}

    sample = (chosen or view)[0]
    with st.expander("👀  Preview the email", expanded=False):
        t0 = target(sample)
        subj, body = survey_email((t0["contact"].split() or [""])[0], t0["company"], "https://example.com/form",
                                  False, t0["sector_plural"], intro=(kind == SURVEY_KIND_INTRO),
                                  crm=survey_crm(t0["vertical"]))
        st.caption(f"To {t0['company']} · Subject: {subj}"
                   + (f" · PDF: overview for {t0['vertical']}" if kind == SURVEY_KIND_INTRO else ""))
        components.html(_email_body_html(body, subj), height=760, scrolling=True)

    log = get_sent_log()
    sent_today, left, _lim_msg = send_allowance(log, len(chosen))
    if _lim_msg:
        st.warning(_lim_msg)
        chosen = chosen[:left]
    label = f"✉️  Send to {len(chosen)} {'lead' if len(chosen) == 1 else 'leads'}"
    try:
        pop = st.popover(label, key=f"sv_new_pop_{ss.get('sent_log_ver', 0)}", disabled=not chosen, **FULL_WIDTH)
    except TypeError:
        pop = st.popover(label, disabled=not chosen, **FULL_WIDTH)
    with pop:
        st.markdown(f"Email **{len(chosen)}** new leads now from **{esc(frm['email'])}**?")
        st.caption(f"Each gets the {'introduction, overview PDF and ' if kind == SURVEY_KIND_INTRO else ''}2-minute form,"
                   f" a note and the '{SURVEY_TAG}' tag in Zoho" + (f", and Lead Status '{new_status}'." if new_status else ".")
                   + " This can't be undone.")
        if st.button("Yes, send them now", type="primary", key="sv_new_go", **FULL_WIDTH):
            send_surveys([target(r) for r in chosen], frm, follow_up=False, origin="survey_new",
                         new_status=new_status, intro=(kind == SURVEY_KIND_INTRO))
            gone = {str(r["id"]) for r in chosen}
            ss["sv_new_recs"] = [r for r in recs if str(r.get("id")) not in gone]
            ss["sv_new_start"], ss["sv_new_on"] = 0, False
            ss["sv_new_ver"] = ss.get("sv_new_ver", 0) + 1
            st.rerun()
    st.caption(send_count_caption(sent_today))


def render_survey_followups() -> None:
    """Survey follow-ups: leads this app has already emailed, sent the 2-minute form as a follow-up."""
    section_header("01", "Survey follow-ups",
                   "Send the 2-minute survey form to leads this app has already emailed")
    if not survey_form_url():
        st.info("Add the form link first: in this app's Streamlit Secrets add  SURVEY_FORM_URL = \"https://forms.zohopublic.eu/…\""
                "  (from Zoho Forms → Share → Public link), save, and reboot.")
        return
    if not ZOHO.configured:
        st.warning("Zoho isn't connected, so surveys can't be sent.")
        return
    show_zoho_push_result("survey")
    render_survey_tidy()
    log = get_sent_log()
    rows = []
    for key, r in log.items():
        if not r or not (r.get("to") or "").strip():
            continue
        lead_id = survey_lead_id(key, r)
        if not lead_id:
            continue
        rows.append((key, lead_id, r))
    if not rows:
        st.caption("No emailed Zoho leads in this app's sent log yet.")
        return
    c1, c2, c3 = st.columns([1, 1.4, 1.6])
    with c1:
        min_days = st.number_input("Emailed at least this many days ago", 0, 365, 3, key="sv_days")
    with c2:
        which = st.selectbox("Show", SURVEY_FILTERS, key="sv_filter")
    with c3:
        find = st.text_input("Search", key="sv_find", placeholder="Company, name or email")
    if "survey_info" not in st.session_state or st.button("↻  Re-check survey status in Zoho", key="sv_refresh"):
        with st.spinner("Checking tags in Zoho…"):
            try:
                st.session_state["survey_info"] = zoho_survey_info(sorted({lid for _, lid, _ in rows}))
            except ZohoError as exc:
                st.session_state["survey_info"] = {}
                st.warning(f"Couldn't read survey status from Zoho: {exc}")
    info = st.session_state.get("survey_info") or {}
    if "survey_responses" not in st.session_state or st.session_state.get("sv_refresh"):
        done_by: Dict[str, str] = {}
        for resp in SURVEY_RESPONSES.load().values():
            if isinstance(resp, dict):
                for lid in {str(resp.get("lead_id") or ""), str(resp.get("link_lead_id") or "")} - {""}:
                    done_by[lid] = max(done_by.get(lid, ""), str(resp.get("submitted_at") or ""))
        st.session_state["survey_responses"] = done_by
    responses = st.session_state.get("survey_responses") or {}
    table = []
    for key, lead_id, r in rows:
        days = survey_days_ago(r)
        if days is None or days < min_days:
            continue
        i_ = info.get(lead_id) or {}
        status = survey_status(i_.get("tags") or [], i_.get("done") or bool(responses.get(lead_id)), r)
        if status == "⛔ Not interested":
            continue
        if which == "Not surveyed yet" and status != "—":
            continue
        if which == "Survey sent, not completed" and status != "📨 Sent":
            continue
        if which == "Survey completed" and status != "✅ Completed":
            continue
        hay = " ".join(str(r.get(k, "")) for k in ("company_name", "contact", "to")).lower()
        if find and find.lower() not in hay:
            continue
        table.append({"key": key, "lead_id": lead_id, "Send": False, "Company": r.get("company_name") or "",
                      "Contact": r.get("contact") if r.get("contact") not in ("Team", "there") else "",
                      "Email": r.get("to") or "", "Emailed": str(r.get("sent_at", ""))[:10], "Days": days,
                      "Survey": status, "Sent on": str(r.get("survey_sent_at", ""))[:10]})
    table.sort(key=lambda x: -x["Days"])
    st.caption(f"{len(table)} lead(s) match. Tick the ones to send the survey to. Leads tagged Not Interested are always left out.")
    if not table:
        return
    # Batches of 25: tick the first 25 not yet surveyed, then the next 25, and so on
    eligible = [r["key"] for r in table if r["Survey"] == "—"]
    ss = st.session_state
    start = ss.get("sv_batch_start", 0)
    if start >= len(eligible):
        start = 0
    b0, b1, b2, b3 = st.columns([1.1, 1, 1.2, 1])
    batch = batch_size_picker("sv_batch_size_fu", b0)
    if b1.button(f"☑  Select {batch}", key="sv_b_first", disabled=not eligible, **FULL_WIDTH,
                 help=f"Ticks the first {batch} shown that haven't had the survey yet"):
        start, ss["sv_batch_on"] = 0, True
        ss["sv_sel_ver"] = ss.get("sv_sel_ver", 0) + 1
    if b2.button(f"Select next {batch}  →", key="sv_b_next", **FULL_WIDTH,
                 disabled=bool(not eligible or (ss.get("sv_batch_on") and start + batch >= len(eligible))),
                 help=f"Skips to the following {batch} not yet surveyed"):
        start = start + batch if ss.get("sv_batch_on") else 0
        ss["sv_batch_on"] = True
        ss["sv_sel_ver"] = ss.get("sv_sel_ver", 0) + 1
    if b3.button("✕  Clear ticks", key="sv_b_clear", **FULL_WIDTH):
        ss["sv_batch_on"] = False
        ss["sv_sel_ver"] = ss.get("sv_sel_ver", 0) + 1
    ss["sv_batch_start"] = start
    picked = set(eligible[start:start + batch]) if ss.get("sv_batch_on") else set()
    for row in table:
        row["Send"] = row["key"] in picked
    if picked:
        st.caption(f"Ticked {start + 1}–{start + len(picked)} of {len(eligible)} not yet surveyed."
                   " Untick any you'd rather skip, or tick extra ones yourself.")
    df = pd.DataFrame(table)
    edited = st.data_editor(
        df, hide_index=True,
        key=f"sv_editor_{st.session_state.get('sent_log_ver', 0)}_{ss.get('sv_sel_ver', 0)}_{which}_{min_days}",
        column_order=["Send", "Company", "Contact", "Email", "Emailed", "Days", "Survey", "Sent on"],
        disabled=["Company", "Contact", "Email", "Emailed", "Days", "Survey", "Sent on"],
        column_config={"Send": st.column_config.CheckboxColumn("Send", width=60),
                       "Days": st.column_config.NumberColumn("Days ago", width=70),
                       "Survey": st.column_config.TextColumn("Survey", width=110)},
        height=min(38 + 35 * len(df), 460), **FULL_WIDTH)
    chosen = [table[i] for i, v in enumerate(list(edited["Send"])) if v]
    resend = sum(1 for c in chosen if c["Survey"] != "—")
    if resend:
        st.caption(f"⚠️ {resend} of the ticked leads have already had the survey; they'll get it again.")
    senders, err = zoho_senders()
    if err or not senders:
        st.error(err or "Zoho didn't return any address to send from.")
        return
    st.selectbox("Send from", list(range(len(senders))), key="sv_from",
                 format_func=lambda i: f"{senders[i].get('user_name') or ''} <{senders[i]['email']}>".strip()
                 + (" · org address" if senders[i].get("type") == "org_email" else ""))
    sent_today, left, _lim_msg = send_allowance(log, len(chosen))
    if _lim_msg:
        st.warning(_lim_msg)
        chosen = chosen[:left]
    label = f"📋  Send the survey to {len(chosen)} {'lead' if len(chosen) == 1 else 'leads'}"
    try:
        pop = st.popover(label, key=f"sv_pop_{st.session_state.get('sent_log_ver', 0)}", disabled=not chosen, **FULL_WIDTH)
    except TypeError:
        pop = st.popover(label, disabled=not chosen, **FULL_WIDTH)
    with pop:
        idx = st.session_state.get("sv_from", 0)
        frm = senders[idx] if isinstance(idx, int) and 0 <= idx < len(senders) else senders[0]
        st.markdown(f"Email the survey form to **{len(chosen)}** now from **{esc(frm['email'])}**?")
        st.caption(f"Each lead gets a note and the '{SURVEY_TAG}' tag in Zoho. This can't be undone.")
        if st.button("Yes, send the survey", type="primary", key="sv_confirm", **FULL_WIDTH):
            targets = []
            for c in chosen:
                r = log.get(c["key"]) or {}
                targets.append({"key": c["key"], "lead_id": c["lead_id"], "company": c["Company"],
                                "contact": r.get("contact") or "", "email": c["Email"], "phone": r.get("phone") or "",
                                "sector_plural": survey_sector_plural(r.get("vertical")), "record": r})
            send_surveys(targets, frm, follow_up=True, origin="survey")
            st.session_state["sv_batch_start"], st.session_state["sv_batch_on"] = 0, False
            st.rerun()
    st.caption(send_count_caption(sent_today))


def survey_sector_plural(vertical: Optional[str]) -> str:
    try:
        return SECTOR_COPY.get(vertical or "", {}).get("sector_plural", "")
    except Exception:
        return ""


def cleanse_sender(senders: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The data-cleanse login's fixed From address (CLEANSE_FROM, e.g. vh@sycomms.co.uk) from Zoho's list."""
    for a in senders:
        if (a.get("email") or "").strip().lower() == CLEANSE_FROM:
            return dict(a, user_name=a.get("user_name") or get_sender().get("name") or "")
    return None


def zoho_send_choice() -> Tuple[Optional[Dict[str, Any]], Optional[str], bool]:
    """(from address, status to set after sending, prepare-only) as chosen in the Send via Zoho panel."""
    senders, _ = zoho_senders()
    idx = st.session_state.get("zs_from", 0)
    sender = senders[idx] if senders and isinstance(idx, int) and idx < len(senders) else (senders[0] if senders else None)
    if CLEANSE_MODE:  # Always the one fixed address, never a choice
        sender = cleanse_sender(senders)
    status = st.session_state.get("zs_status", ZS_DEFAULT_STATUS)
    statuses = ZOHO.lead_statuses(st.session_state.get("zoho_fields") or {})
    if status == ZS_DEFAULT_STATUS:
        status = next((s for s in statuses if s.lower() == "attempted to contact"), None)
    elif status == ZS_NO_CHANGE:
        status = None
    return sender, status, bool(st.session_state.get("zs_prepare", False))


ZS_DEFAULT_STATUS = "Attempted to Contact (recommended)"
ZS_NO_CHANGE = "Don't change it"


def push_to_zoho(ids: List[str], sender: Optional[Dict[str, Any]], new_status: Optional[str], prepare_only: bool,
                 origin: str = "panel", survey: bool = False, intro: bool = False) -> None:
    """Sends each lead's email through Zoho (or just prepares it), then fills blank fields and adds a note.
    Results go into st.session_state['zoho_push_result'] for display after the rerun."""
    done, problems = [], []
    if not prepare_only:  # Safety net: never past today's limit or the batch size, whichever page sent it
        _sent, _allow, _msg = send_allowance(get_sent_log(), len(ids))
        if len(ids) > _allow:
            problems.append(f"{len(ids) - _allow} not sent: {_msg}")
            ids = list(ids)[:_allow]
    sent_changes: Dict[str, Optional[Dict[str, Any]]] = {}
    who = get_sender().get("name") or "Lead Revival"
    stamp = now_uk().strftime("%d %b %Y %H:%M")
    if survey and not prepare_only:  # The 2-minute survey form as the email (no PDF)
        targets = []
        for cn in ids:
            item = queue.get(cn)
            if not item:
                continue
            lead_s: ScrapedLead = item["lead"]
            nm = lead_display_name(lead_s)
            ensure_draft(item)
            to_s = (item.get("to") or "").strip()
            if not lead_s.crm_id:
                problems.append(f"{nm}: not a Zoho lead")
                continue
            if lead_s.email_opt_out:
                problems.append(f"{nm}: opted out of email in Zoho, not sent")
                continue
            if get_tag_settings().get("skip_customers", True):
                _cidx = customer_index()[0]
                _cw = customer_match(_cidx, lead_s.company_name, [item.get("to") or ""] + list(lead_s.emails_found or []),
                                     list(lead_s.phones_found or []), lead_s.website_url or "") if _cidx else ""
                if _cw:
                    problems.append(f"{nm}: not sent, looks like an existing customer ({_cw})")
                    continue
            if not to_s or not clean_email(to_s):
                problems.append(f"{nm}: no valid email address")
                continue
            found = zoho_updates(lead_s, item)  # Still fill in blank fields found by enrichment
            fields = {ZOHO_FIELD_API[k]: v for k, v in found.items() if k in ZOHO_FIELD_API}
            if fields:
                try:
                    ZOHO.update_lead(lead_s.crm_id, fields)
                except ZohoError as exc:
                    problems.append(f"{nm}: fields not updated. {exc}")
            targets.append({"key": cn, "lead_id": lead_s.crm_id, "company": nm,
                            "contact": infer_contact_name_and_role(lead_s, item["vertical"])[0], "email": to_s,
                            "phone": (lead_s.phones_found or [""])[0],
                            "sector_plural": survey_sector_plural(item["vertical"]), "record": sent_record(item),
                            "vertical": item["vertical"], "lead": lead_s})
        send_surveys(targets, sender, follow_up=False, origin=origin, new_status=new_status, intro=intro)
        st.session_state["zoho_push_result"]["problems"][:0] = problems
        bump_queue_editor()
        return
    progress = st.progress(0.0, text="Talking to Zoho…")
    try:
        for n, cn in enumerate(ids, start=1):
            item = queue.get(cn)
            if not item:
                continue
            lead: ScrapedLead = item["lead"]
            name = lead_display_name(lead)
            progress.progress(n / len(ids), text=f"{'Preparing' if prepare_only else 'Sending'} {n} of {len(ids)} · {name}")
            if not lead.crm_id:
                problems.append(f"{name}: not a Zoho lead")
                continue
            ensure_draft(item)
            to = (item.get("to") or "").strip()
            contact = infer_contact_name_and_role(lead, item["vertical"])[0]
            if not prepare_only and get_tag_settings().get("skip_customers", True):
                _cidx = customer_index()[0]
                _cw = customer_match(_cidx, lead.company_name, [to] + list(lead.emails_found or []),
                                     list(lead.phones_found or []), lead.website_url or "") if _cidx else ""
                if _cw:
                    problems.append(f"{name}: not sent, looks like an existing customer ({_cw})")
                    continue
            _ro = recent_other_campaign(lead.crm_id) if not prepare_only else None
            if _ro:
                problems.append(f"{name}: not sent, {_ro[0]} emailed them on {_ro[1].strftime('%d %b')}"
                                f" (gap between campaigns: {campaign_gap_days()} days)")
                continue
            if not prepare_only:
                if lead.email_opt_out:
                    problems.append(f"{name}: opted out of email in Zoho, not sent")
                    continue
                if not to or not clean_email(to):
                    problems.append(f"{name}: no valid email address")
                    continue
                if not sender:
                    problems.append(f"{name}: no From address available in Zoho")
                    continue
                try:
                    att = []
                    if st.session_state["opt_attach"]:
                        pdf = campaign_overview_pdf(lead, item["vertical"])
                        att = [ZOHO.upload_file(campaign_pdf_name(lead.company_name, item["vertical"]), pdf)]
                    ZOHO.send_mail(lead.crm_id, sender, to, "" if contact in ("Team", "there") else contact,
                                   item["subject"], _email_body_html(item["body"], item["subject"]), att)
                except ZohoError as exc:
                    problems.append(f"{name}: not sent. {exc}")
                    continue
            # Fill blanks + status + note. The email has gone by now, so a failure here is a warning, not a stop.
            found = zoho_updates(lead, item)
            fields = {ZOHO_FIELD_API[k]: v for k, v in found.items() if k in ZOHO_FIELD_API}
            if new_status and not prepare_only:
                fields["Lead_Status"] = new_status
            if prepare_only:
                note = (f"{campaign()['short'].capitalize() if is_security() else 'Pitch'} prepared by {who} on {stamp} (not sent yet).\nTo: {to or 'no address'}\n"
                        f"Subject: {item['subject']}\n\n{item['body']}")
                title = f"Lead Revival: {campaign()['short']} ready to send"
            else:
                if active_custom():
                    _ac = active_custom()
                    note = (f"{'Campaign' if (_ac.get('crm_key') or _ac.get('it_pitch')) else 'News campaign'} '{_ac.get('name')}' emailed by {who}"
                            f" via Lead Revival on {stamp}."
                            + (f"\nBased on: {_ac.get('source_title')} ({_ac.get('source_url')})" if _ac.get("source_title") else "")
                            + f"\nTo: {to}\nSubject: {item['subject']}"
                            + ("\n(Summary PDF attached)" if st.session_state["opt_attach"] else ""))
                    title = f"Lead Revival: {_ac.get('name')} emailed"
                elif campaign_key() in ("broadband", "combo"):
                    note = (f"{campaign()['short'].capitalize()} emailed by {who} via Lead Revival on {stamp}"
                            " (25% off a second broadband line + free business-grade, fraud-monitored router"
                            + (f"; with the CCTV security notice, {CCTV_CVE})." if campaign_key() == "combo" else ").")
                            + f"\nTo: {to}\nSubject: {item['subject']}"
                            + ("\n(Summary PDF attached)" if st.session_state["opt_attach"] else ""))
                    title = f"Lead Revival: {campaign()['short']} emailed"
                elif campaign_key() == "nursery":
                    note = (f"Nursery CCTV offer (new early years CCTV guidance, free site survey) emailed by {who} via"
                            f" Lead Revival on {stamp}.\nTo: {to}\nSubject: {item['subject']}"
                            + ("\n(Nursery CCTV summary PDF attached)" if st.session_state["opt_attach"] else ""))
                    title = "Lead Revival: nursery CCTV offer emailed"
                elif campaign_key() == "cctv":
                    note = (f"CCTV security notice ({CCTV_CVE}, Hikvision) emailed by {who} via Lead Revival on {stamp}."
                            f"\nTo: {to}\nSubject: {item['subject']}"
                            + ("\n(CCTV security guide PDF attached)" if st.session_state["opt_attach"] else ""))
                    title = "Lead Revival: CCTV security notice emailed"
                else:
                    note = (f"Emailed by {who} via Lead Revival on {stamp}.\nTo: {to}\nSubject: {item['subject']}\n"
                            f"Pitch: {item['vertical']}" + (" (overview PDF attached)" if st.session_state["opt_attach"] else ""))
                    title = "Lead Revival: pitch emailed"
            if found:
                note += "\nFilled in: " + ", ".join(f"{k} ({v})" for k, v in found.items())
            others = [e for e in lead.emails_found if e != to and e != (lead.crm_original or {}).get("Email")]
            if others:
                note += "\nOther addresses found: " + ", ".join(others[:4])
            try:
                ZOHO.update_lead(lead.crm_id, fields)
                lead.crm_original = dict(lead.crm_original or {}, **{k: v for k, v in fields.items()})
                if "Lead_Status" in fields:
                    lead.crm_status = fields["Lead_Status"]
            except ZohoError as exc:
                problems.append(f"{name}: {'sent, but ' if not prepare_only else ''}fields not updated. {exc}")
            try:
                ZOHO.add_note(lead.crm_id, title, note)
            except ZohoError as exc:
                problems.append(f"{name}: note not added. {exc}")
            if not prepare_only and campaign()["tag"]:
                try:
                    zoho_add_tag(lead.crm_id, campaign()["tag"])
                except Exception as exc:
                    problems.append(f"{name}: sent, but the '{campaign()['tag']}' tag wasn't added. {exc}")
            if not prepare_only:
                sent_changes[cn] = dict(sent_record(item), via="zoho", status="Emailed via Zoho",
                                        from_address=sender.get("email") if sender else "")
                if len(sent_changes) >= 5:  # Save as we go, so nothing is lost if the page is interrupted
                    record_sent(dict(sent_changes))
                    sent_changes.clear()
            done.append(name)
    finally:
        # Save whatever was sent even if the run is cut short (e.g. switching page mid-send)
        if sent_changes:
            try:
                record_sent(dict(sent_changes))
            except BaseException:  # Page stopping: save without touching the page, then let it stop
                save_log_quietly(SENT_LOG, dict(sent_changes), "Lead Revival: sends saved after the page was interrupted")
                raise
            sent_changes.clear()
    progress.empty()
    if sent_changes:
        record_sent(sent_changes)
    st.session_state["zoho_push_result"] = {"done": done, "problems": problems, "prepare": prepare_only, "origin": origin}
    bump_queue_editor()


def show_zoho_push_result(origin: str = "panel") -> None:
    res = st.session_state.get("zoho_push_result")
    if not res or res.get("origin") != origin:
        return
    st.session_state.pop("zoho_push_result", None)
    if res["done"]:
        verb = "prepared in Zoho (not sent)" if res["prepare"] else "sent via Zoho"
        st.success(f"{len(res['done'])} {'lead' if len(res['done']) == 1 else 'leads'} {verb}: "
                   + ", ".join(res["done"][:6]) + ("…" if len(res["done"]) > 6 else ""))
    for p in res["problems"]:
        st.warning(p)


def ensure_draft(item: Dict[str, Any]) -> None:
    """(Re)builds a firm's subject/body when first needed or when options/signature change."""
    sig = (campaign_key(), item["vertical"], st.session_state["opt_attach"], st.session_state["opt_switch"],
           tuple(sorted(get_sender().items())),
           getattr(item["lead"], "contact_name", None), getattr(item["lead"], "contact_role", None))
    if item.get("sig") != sig or item.get("body") is None:
        item["subject"] = build_email_subject(item["lead"], item["vertical"])
        item["body"] = build_email_pitch(
            item["lead"], item["vertical"],
            include_attachment_line=st.session_state["opt_attach"],
            include_switchover=st.session_state["opt_switch"],
        )
        item["sig"] = sig



try:
    secret_ch_key = st.secrets.get("COMPANIES_HOUSE_KEY", "")
except Exception:
    secret_ch_key = ""


def columns(spec, **kwargs):
    """st.columns with bottom alignment where supported (Streamlit 1.36+)."""
    try:
        return st.columns(spec, vertical_alignment="bottom", **kwargs)
    except TypeError:
        return st.columns(spec, **kwargs)


# ---------------- Sidebar ----------------
CLEANSE_MODE = st.session_state.get("role") == "cleanse"
CLEANSE_SOURCES = [x.strip() for x in _secret_value("CLEANSE_SOURCES", "Ginger, Silverback").split(",") if x.strip()]
CLEANSE_FROM = _secret_value("CLEANSE_FROM", "vh@sycomms.co.uk").strip().lower()
ORDER_UPDATED = "Recently updated first"

with st.sidebar:
    render_html(
        f'<div class="pe-brand"><div class="pe-logo">{icon("target", 22, 2.2)}</div>'
        f'<div><div class="n">{APP_NAME}</div><div class="s">{APP_TAGLINE}</div></div></div>'
    )
    render_html('<div class="pe-side-h">Campaign</div>')
    st.radio("Campaign", list(CAMPAIGNS), key="w_campaign", label_visibility="collapsed",
             format_func=lambda k: CAMPAIGNS[k]["label"],
             help="Each campaign has its own email, PDF, Zoho tag and sent log, so a lead already pitched can still"
                  " be sent each campaign (once).")
    if st.query_params.get("campaign", "telecoms") != campaign_key():
        if campaign_key() == "telecoms":
            st.query_params.pop("campaign", None)
        else:
            st.query_params["campaign"] = campaign_key()
    if is_security():
        render_html('<div style="font-size:.76rem;color:var(--muted);margin:-2px 0 8px 4px;line-height:1.45">'
                    + esc(CAMPAIGN_HINTS.get(campaign_key()) or (
                        f"{campaign()['label']}: a News radar campaign"
                        + (f" based on \"{campaign().get('source_title')}\"." if campaign().get("source_title") else ".")))
                    + ' Each lead gets it once. Applies to the Zoho leads page and its activity; Surveys &amp;'
                    ' outreach is unchanged.</div>')
    render_html('<div class="pe-side-h">Workspace</div>')
    # ---- Workspace switch (bookmarkable: ?view=calls) ----
    if CLEANSE_MODE:
        st.session_state["view"] = "prospect"
    if "view" not in st.session_state:
        st.session_state["view"] = st.query_params.get("view") if st.query_params.get("view") in ("calls", "activity", "survey", "news") else "prospect"
    _n_to_call = len(call_queue(get_call_list()))
    _views = {"prospect": "🗂  Zoho leads", "calls": "📞  Call list", "survey": "📋  Surveys & outreach",
              "news": "📰  News radar", "activity": "📊  Activity"}
    if st.session_state["view"] not in _views:
        st.session_state["view"] = "prospect"
    if not CLEANSE_MODE:  # Data-cleanse logins only work Zoho leads
        st.session_state["view"] = st.radio(
            "Workspace", list(_views), key="w_view", label_visibility="collapsed",
            index=list(_views).index(st.session_state["view"]), format_func=_views.get,
        )  # Labels stay fixed: a changing label would make Streamlit reset the switch
    if _n_to_call:
        render_html(f'<div style="font-size:.76rem;color:var(--muted);margin:-2px 0 6px 4px">'
                    f'{_n_to_call} {"firm" if _n_to_call == 1 else "firms"} waiting on the call list</div>')
    if st.query_params.get("view", "prospect") != st.session_state["view"]:
        st.query_params["view"] = st.session_state["view"]
    if CLEANSE_MODE:
        ch_api_key = secret_ch_key
        render_html(f'<div class="pe-status">Zoho CRM<span class="st {"ok" if ZOHO.configured else "off"}">'
                    f'{"Connected" if ZOHO.configured else "Not connected"}</span></div>')
    else:
        render_html('<div class="pe-side-h">Connections</div>')
        if secret_ch_key:
            # Key stays server-side: never placed in a widget, so never sent to the browser.
            ch_api_key = secret_ch_key
        else:
            ch_api_key = st.text_input(
                "Companies House API key (optional)",
                type="password",
                help=(
                    "Optional: finds directors and company numbers for your leads. Paste a key for this"
                    " session, or add COMPANIES_HOUSE_KEY to Streamlit Secrets."
                ),
            )
        ch_state = ('ok">Connected' if secret_ch_key else ('idle">Session key' if ch_api_key else 'idle">Optional'))
        zoho_state = ('idle">Setup needed' if ZOHO.can_setup else 'off">Not set up' if not ZOHO.configured else 'ok">Connected' if st.session_state.get("zoho_fields")
                      else 'idle">Ready')
        render_html(
            f'<div class="pe-status">Zoho CRM<span class="st {zoho_state}</span></div>'
            f'<div class="pe-status">Companies House<span class="st {ch_state}</span></div>'
            '<div class="pe-status">Web discovery<span class="st ok">Ready</span></div>'
            '<div class="pe-status">PDF dossiers<span class="st ok">Ready</span></div>'
        )
        get_sent_log()
        if SENT_LOG.last_error or st.session_state.get("sent_log_error"):
            log_state = 'off">Error'
        elif SENT_LOG.backend == "github":
            log_state = 'ok">Saved to GitHub'
        else:
            log_state = 'idle">Temporary'
        render_html(f'<div class="pe-status">Sent log<span class="st {log_state}</span></div>')
        call_state = ('off">Error' if CALL_STORE.last_error else 'ok">Saved to GitHub' if CALL_STORE.backend == "github" else 'idle">Temporary')
        render_html(f'<div class="pe-status">Call list<span class="st {call_state}</span></div>')
        places_state = 'ok">Connected' if _secret_value("GOOGLE_PLACES_API_KEY") else 'idle">Not set up'
        render_html(f'<div class="pe-status">Google Maps lookup<span class="st {places_state}</span></div>')
        fca_state = 'ok">Connected' if _secret_value("FCA_API_KEY") and _secret_value("FCA_API_EMAIL") else 'idle">Add free key'
        sra_state = 'ok">Connected' if _secret_value("SRA_API_KEY") else 'idle">Add free key'
        render_html(
            '<div class="pe-status">OpenStreetMap<span class="st ok">Free · ready</span></div>'
            '<div class="pe-status">Email domain checks<span class="st ok">Free · ready</span></div>'
            '<div class="pe-status">Owners (Companies House)<span class="st ok">Free · ready</span></div>'
            f'<div class="pe-status">FCA register<span class="st {fca_state}</span></div>'
            f'<div class="pe-status">SRA register<span class="st {sra_state}</span></div>'
        )
        if SENT_LOG.last_error or st.session_state.get("sent_log_error"):
            st.caption("⚠️ " + (st.session_state.pop("sent_log_error", None) or SENT_LOG.last_error or ""))
        elif SENT_LOG.backend == "local":
            st.caption("Sent ticks reset when the app restarts. Add GITHUB_TOKEN & GITHUB_REPO to Secrets to keep them permanently.")
        if st.button("↻ Refresh shared data", **FULL_WIDTH, help="Pick up ticks made by colleagues since you opened the app."):
            st.session_state.pop("sent_log_data", None)
            st.session_state.pop("call_list_data", None)
            st.session_state.pop("contacts_data", None)
            st.session_state.pop("zoho_fields", None)
            st.session_state.pop("zoho_from", None)
            st.session_state.pop("research_data", None)
            st.session_state["call_ver"] = st.session_state.get("call_ver", 0) + 1
            st.session_state["sent_log_ver"] = st.session_state.get("sent_log_ver", 0) + 1
            bump_queue_editor()
            st.rerun()
    render_html('<div class="pe-side-h">This session</div>')
    sidebar_stats_slot = st.empty()
    render_html('<div class="pe-side-h">Your email signature</div>')
    with st.expander("Signature details", expanded=not st.session_state.get("sender_profile", {}).get("name")):
        def _secret(key: str, default: str) -> str:
            try:
                return str(st.secrets.get(key, default))
            except Exception:
                return default
        prof = st.session_state.setdefault("sender_profile", {
            "name": st.session_state.get("cleanse_user") or _secret("SENDER_NAME", ""),
            "title": _secret("SENDER_TITLE", SENDER_DEFAULTS["title"]),
            "phone": _secret("SENDER_PHONE", SENDER_DEFAULTS["phone"]),
            "email": _secret("SENDER_EMAIL", SENDER_DEFAULTS["email"]),
        })
        prof["name"] = st.text_input("Your name", value=prof.get("name", ""), placeholder="e.g. Sam",
                                     help="Leave blank to send as the company: \"Hi Mike, it's SY Communications here.\"")
        if not get_sender().get("name"):
            st.caption("No name set: emails open \"It's SY Communications here\" and are signed by the company.")
        prof["title"] = st.text_input("Job title", value=prof.get("title", ""))
        prof["phone"] = st.text_input("Direct phone", value=prof.get("phone", ""))
        prof["email"] = st.text_input("Your email", value=prof.get("email", ""))
        st.session_state["sender_profile"] = prof
    render_html('<div class="pe-side-h">Account</div>')
    if st.button("Log out", **FULL_WIDTH):
        st.session_state["password_correct"] = False
        for _k in ("role", "cleanse_user", "view"):
            st.session_state.pop(_k, None)
        st.rerun()

# ---------------- CALL LIST PAGE ----------------
CALL_CSS = """
<style>
.st-key-card-call-now, .st-key-card-call-list, .st-key-card-call-empty {
  background: linear-gradient(180deg, rgba(22, 31, 51, 0.85) 0%, rgba(17, 24, 39, 0.85) 100%);
  border: 1px solid var(--border) !important; border-radius: var(--radius); padding: 22px 22px 18px 22px;
  box-shadow: 0 1px 0 rgba(255,255,255,0.03) inset, 0 20px 40px -24px rgba(0,0,0,0.6); }
.st-key-card-call-now { border-color: rgba(56,214,245,.35) !important; }
.cl-kpis { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-bottom: 18px; }
@media (max-width: 1100px) { .cl-kpis { grid-template-columns: repeat(3, 1fr); } }
.cl-kpi { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px; border-top: 2px solid var(--c, var(--accent)); }
.cl-kpi .v { font-size: 1.45rem; font-weight: 800; color: var(--text); letter-spacing: -0.02em; }
.cl-kpi .l { font-size: 0.7rem; color: var(--muted); font-weight: 700; text-transform: uppercase; letter-spacing: .07em; }
.cl-firm { font-size: 1.45rem; font-weight: 800; letter-spacing: -0.025em; color: var(--text); line-height: 1.2; }
.cl-legal { font-size: 0.78rem; color: var(--faint); margin-top: 2px; }
.cl-phone { display: flex; align-items: center; gap: 12px; margin: 14px 0 10px 0; padding: 14px 16px; border-radius: 14px;
  background: linear-gradient(135deg, rgba(56,214,245,.14), rgba(124,131,255,.10)); border: 1px solid rgba(56,214,245,.35); }
.cl-phone .ic { width: 40px; height: 40px; border-radius: 12px; background: var(--grad); color: #0A0E1A; display: grid; place-items: center; flex-shrink: 0; }
.cl-phone a { font-size: 1.55rem; font-weight: 800; letter-spacing: -0.01em; color: var(--text) !important; text-decoration: none; }
.cl-phone .alt { font-size: 0.78rem; color: var(--muted); margin-top: 2px; }
.cl-hist { margin-top: 6px; }
.cl-hist .row { display: flex; gap: 10px; font-size: 0.8rem; padding: 6px 0; border-top: 1px solid var(--border); color: var(--muted); }
.cl-hist .row b { color: var(--text); font-weight: 600; }
.cl-hist .row .when { color: var(--faint); white-space: nowrap; min-width: 88px; }
.cl-flash { margin-bottom: 12px; }
.st-key-card-call-now .stButton button { min-height: 44px; }
</style>
"""


def call_hero_html(to_call: int, due: int, interested: int) -> str:
    pills = [
        (str(to_call), "To call", "active"),
        (str(due), "Callbacks due", "done" if due == 0 else ""),
        (str(interested), "Interested", "done"),
    ]
    parts = [f'<div class="pe-step {cls}"><span class="num">{n}</span>{label}</div>' for n, label, cls in pills]
    return (
        '<div class="pe-hero"><div>'
        '<div class="pe-eyebrow"><span class="dot"></span>Shared call list · saved permanently</div>'
        '<div class="pe-title">Call list <span>&amp; dialler</span></div>'
        '<div class="pe-sub">Firms we couldn\'t email, ready to phone. Work top to bottom: every outcome is saved'
        ' for the whole team and shows as contacted in future searches.</div>'
        f'</div><div class="pe-stepper">{"<div class=pe-step-sep></div>".join(parts)}</div></div>'
    )


def log_call(cn: str, outcome: str, notes: str, callback_at: Optional[datetime]) -> None:
    calls = get_call_list()
    if cn not in calls:
        return
    caller = get_sender().get("name", "")
    r = dict(calls[cn])
    stamp = now_uk().isoformat(timespec="seconds")
    entry = {"at": stamp, "by": caller, "outcome": outcome, "note": (notes or "").strip()}
    r["history"] = list(r.get("history") or []) + [entry]
    r.update(status=outcome, notes=notes or "", attempts=int(r.get("attempts") or 0) + 1,
             last_called=stamp, last_called_by=caller,
             callback=callback_at.isoformat(timespec="minutes") if (outcome == "Call back" and callback_at) else "")
    save_calls({cn: r}, f"{r.get('firm', cn)} -> {outcome}")
    if outcome in CALL_DONE:  # Finished with: show as contacted in future prospecting searches
        record_sent({cn: {
            "company_name": r.get("legal_name", r.get("firm", "")), "to": "", "contact": r.get("contact", ""),
            "vertical": r.get("sector", ""), "subject": "", "sent_at": stamp, "sent_by": caller,
            "status": f"Called · {outcome}",
        }})
    st.session_state["call_current"] = None
    st.session_state["call_flash"] = f"{r.get('firm', 'Firm')} logged as {outcome}."


def render_call_page() -> None:
    st.markdown(CALL_CSS, unsafe_allow_html=True)
    calls = get_call_list()
    ver = st.session_state.get("call_ver", 0)
    order = call_queue(calls)
    caller = get_sender().get("name", "")
    today = now_uk().date().isoformat()
    status_counts = {s: sum(1 for r in calls.values() if r.get("status") == s) for s in CALL_STATUSES}
    due_now = sum(1 for cn in order if calls[cn].get("status") == "Call back")
    calls_today = sum(1 for r in calls.values() for h in (r.get("history") or []) if str(h.get("at", "")).startswith(today))

    render_html(
        '<div class="cl-kpis">'
        f'<div class="cl-kpi" style="--c:#38D6F5"><div class="l">To call now</div><div class="v">{len(order)}</div></div>'
        f'<div class="cl-kpi" style="--c:#FBBF24"><div class="l">Callbacks due</div><div class="v">{due_now}</div></div>'
        f'<div class="cl-kpi" style="--c:#7C83FF"><div class="l">Calls today</div><div class="v">{calls_today}</div></div>'
        f'<div class="cl-kpi" style="--c:#34D399"><div class="l">Interested</div><div class="v">{status_counts["Interested"]}</div></div>'
        f'<div class="cl-kpi" style="--c:#5E6A82"><div class="l">On the list</div><div class="v">{len(calls)}</div></div>'
        "</div>"
    )
    if st.session_state.get("call_list_error"):
        st.error(st.session_state.pop("call_list_error"))

    if not calls:
        with st.container(key="card-call-empty"):
            render_html(
                f'<div class="pe-empty"><div style="color:var(--accent-2);display:inline-block;padding:18px;border-radius:20px;'
                f'background:rgba(56,214,245,.1);border:1px solid rgba(56,214,245,.3)">{icon("phone", 40, 1.6)}</div>'
                '<div class="t">The call list is empty</div>'
                '<div class="s">Firms we can phone but not email land here, saved for the whole team.</div>'
                "<ol><li>In Zoho leads, enrich a batch of leads</li><li>Tick firms under <b>&nbsp;No email found</b></li>"
                "<li>Hit <b>&nbsp;Add to the call list</b></li></ol></div>"
            )
        return

    left, right = st.columns([1, 1.35], gap="large")

    # ===== Now calling =====
    with left:
        with st.container(key="card-call-now"):
            section_header("▶", "Now calling", f"{len(order)} in the queue · callbacks first, then new, then retries")
            if st.session_state.get("call_flash"):
                st.success(st.session_state.pop("call_flash"))
            if not caller:
                st.caption("💡 Add your name under **Your email signature** in the sidebar so calls are logged against you.")
            if not order:
                render_html('<div class="pe-hint">Queue clear. Every firm has an outcome or a callback booked for later.</div>')
            else:
                current = st.session_state.get("call_current")
                if current not in order:
                    current = order[0]
                pick = st.selectbox(
                    "Up next", order, index=order.index(current), key=f"call_pick_{ver}",
                    format_func=lambda c: f"{calls[c].get('firm', c)} · {calls[c].get('status', 'New')}"
                    + (f" · {fmt_when(calls[c].get('callback', ''))}" if calls[c].get("status") == "Call back" else ""),
                )
                st.session_state["call_current"] = pick
                r = calls[pick]
                cfg = VERTICAL_PRESETS.get(r.get("sector", ""), VERTICAL_PRESETS["Estate & Lettings Agents"])
                meta = [chip(r.get("status", "New"), CALL_STATUS_TONE.get(r.get("status", "New"), "")),
                        chip(r.get("sector", ""), "accent")]
                if r.get("attempts"):
                    meta.append(chip(f"{r['attempts']} previous call{'s' if r['attempts'] != 1 else ''}", "muted"))
                phone = r.get("phone", "")
                alt = " · ".join(r.get("other_phones") or [])
                site = r.get("website", "")
                directors = ", ".join(r.get("directors") or [])
                render_html(
                    f'<div class="cl-firm">{esc(r.get("firm", ""))}</div>'
                    f'<div class="cl-legal">{esc(r.get("legal_name", ""))}{" · Co. #" + esc(r["company_number"]) if r.get("company_number") else ""}</div>'
                    f'<div class="pe-chips" style="margin-top:10px">{"".join(meta)}</div>'
                    f'<div class="cl-phone"><div class="ic">{icon("phone", 20, 2.2)}</div><div>'
                    f'<a href="tel:{esc(phone.replace(" ", ""))}">{esc(phone or "No number")}</a>'
                    + (f'<div class="alt">Also: {esc(alt)}</div>' if alt else "")
                    + "</div></div>"
                    '<div class="pe-panel"><div class="h">Ask for</div>'
                    f'<div class="pe-contact"><div class="pe-avatar">{esc(initials(r.get("contact", "?")))}</div>'
                    f'<div><div class="n">{esc(r.get("contact", ""))}</div><div class="r">{esc(r.get("role", ""))}'
                    + (f" · directors: {esc(directors)}" if directors else "")
                    + "</div></div></div>"
                    + (f'<div class="pe-row" style="margin-top:10px">{icon("globe", 15)}<a href="{esc(site)}" target="_blank">'
                       f'{esc(site.replace("https://", "").replace("http://", ""))}</a></div>' if site else "")
                    + (f'<div class="pe-row">{icon("pin", 15)}<span>{esc(r.get("address", ""))}</span></div>' if r.get("address") else "")
                    + "</div>"
                    f'<div class="pe-hook"><div class="h">Talking points</div><div class="t">{esc(cfg["primary_hook"])}</div>'
                    "<ul>" + "".join(f"<li>{esc(b)}</li>" for b in cfg["pitch_bullets"][:3])
                    + (f"<li>{esc(active_custom().get('talking_point') or active_custom().get('name') or '')}</li></ul></div>"
                       if active_custom() else
                       "<li>Nursery CCTV: new early years guidance (not compulsory); offer a free site survey and a"
                       " simple, fixed-price package</li></ul></div>" if campaign_key() == "nursery" else
                       "<li>Second broadband line: 25% off the monthly price + a free business-grade,"
                       " fraud-monitored router</li></ul></div>" if campaign_key() == "broadband" else
                       "<li>Hikvision CCTV notice + free CCTV check, and 25% off a second broadband line with a"
                       " free router</li></ul></div>" if campaign_key() == "combo" else
                       "<li>Hikvision CCTV security notice: offer a free 15-minute CCTV check, plus broadband,"
                       " networking and phones</li></ul></div>" if campaign_key() == "cctv" else
                       "<li>BT's analogue lines switch off by January 2027, so now is the time to move</li></ul></div>")
                )
                li_q = f"{(r.get('directors') or [r.get('contact', '')])[0]} {r.get('firm', '')}"
                lb1, lb2 = st.columns(2)
                with lb1:
                    st.link_button("🔎  Find on LinkedIn", r.get("linkedin") or
                                   "https://www.linkedin.com/search/results/people/?keywords=" + quote(li_q),
                                   **FULL_WIDTH, help="Check who you're calling before you dial")
                with lb2:
                    if r.get("zoho_url"):
                        st.link_button("Open in Zoho ↗", r["zoho_url"], **FULL_WIDTH,
                                       help="See the lead's history in Zoho CRM before you call")
                hist = list(reversed(r.get("history") or []))[:3]
                if hist:
                    render_html(
                        '<div class="nl-lines-h" style="font-size:.7rem;font-weight:700;letter-spacing:.08em;'
                        'text-transform:uppercase;color:var(--faint);margin:10px 0 2px 0">Previous calls</div><div class="cl-hist">'
                        + "".join(
                            f'<div class="row"><span class="when">{esc(fmt_when(h.get("at", "")))}</span>'
                            f'<span><b>{esc(h.get("outcome", ""))}</b>{" · " + esc(h.get("by")) if h.get("by") else ""}'
                            f'{" · " + esc(h.get("note")) if h.get("note") else ""}</span></div>'
                            for h in hist)
                        + "</div>"
                    )
                notes = st.text_area("Call notes", value=r.get("notes", ""), key=f"call_note_{pick}_{ver}", height=90,
                                     placeholder="Who you spoke to, current provider, contract end date, number of users…")
                d1, d2 = st.columns(2)
                with d1:
                    cb_day = st.date_input("Call back on", value=now_uk().date() + timedelta(days=1),
                                           key=f"cb_day_{pick}_{ver}", format="DD/MM/YYYY")
                with d2:
                    slots = [dt_time(h, m) for h in range(8, 19) for m in (0, 30) if not (h == 18 and m == 30)]
                    cb_time = st.selectbox("at", slots, index=slots.index(dt_time(10, 0)), key=f"cb_time_{pick}_{ver}",
                                           format_func=lambda t: t.strftime("%H:%M"))
                outcome = None
                buttons = [
                    ("✅  Interested", "Interested", "primary", None),
                    ("📅  Call back", "Call back", "secondary", "Books the date & time above"),
                    ("📵  No answer", "No answer", "secondary", None),
                    ("✋  Not interested", "Not interested", "secondary", None),
                    ("⚠️  Wrong number", "Wrong number", "secondary", None),
                    ("🚫  Do not call", "Do not call", "secondary", "Never offered again. Use when someone asks not to be contacted."),
                ]
                for row_start in range(0, len(buttons), 2):
                    bcols = st.columns(2)
                    for bcol, (label, value, kind, tip) in zip(bcols, buttons[row_start:row_start + 2]):
                        with bcol:
                            if st.button(label, type=kind, key=f"o_{value.replace(' ', '_').lower()}_{pick}",
                                         help=tip, **FULL_WIDTH):
                                outcome = value
                if outcome:
                    log_call(pick, outcome, notes, datetime.combine(cb_day, cb_time) if outcome == "Call back" else None)
                    st.rerun()

    # ===== The whole list =====
    with right:
        with st.container(key="card-call-list"):
            section_header("≡", "The list", "Filter, tweak statuses or notes, then save. Shared with everyone using the app.")
            f1, f2, f3 = st.columns([1.3, 1.2, 1])
            with f1:
                show = st.multiselect("Status", CALL_STATUSES, default=CALL_OPEN, key="call_f_status")
            with f2:
                sectors = sorted({r.get("sector", "") for r in calls.values() if r.get("sector")})
                pick_sec = st.multiselect("Sector", sectors, default=[], key="call_f_sector", placeholder="All sectors")
            with f3:
                q = st.text_input("Search", key="call_f_q", placeholder="Firm, contact or phone").strip().lower()
            rows = []
            for cn, r in calls.items():
                if show and r.get("status", "New") not in show:
                    continue
                if pick_sec and r.get("sector") not in pick_sec:
                    continue
                hay = " ".join([r.get("firm", ""), r.get("contact", ""), r.get("phone", ""), r.get("legal_name", "")]).lower()
                if q and q not in hay:
                    continue
                rows.append({
                    "cn": cn, "Status": r.get("status", "New"), "Firm": r.get("firm", ""), "Contact": r.get("contact", ""),
                    "Phone": r.get("phone", ""), "Website": r.get("website", ""),
                    "Callback": fmt_when(r.get("callback", "")) if r.get("status") == "Call back" else "",
                    "Calls": int(r.get("attempts") or 0), "Last called": fmt_when(r.get("last_called", "")),
                    "Notes": r.get("notes", ""),
                })
            if not rows:
                st.caption("No firms match these filters.")
            else:
                df = pd.DataFrame(rows)
                kwargs = dict(
                    hide_index=True, num_rows="fixed", key=f"call_table_{ver}",
                    height=min(38 + 35 * len(df), 560),
                    column_order=["Status", "Firm", "Contact", "Phone", "Website", "Callback", "Calls", "Last called", "Notes"],
                    disabled=["Firm", "Contact", "Phone", "Website", "Callback", "Calls", "Last called"],
                    column_config={
                        "Status": st.column_config.SelectboxColumn("Status", options=CALL_STATUSES, required=True, width="small"),
                        "Firm": st.column_config.TextColumn("Firm", width="medium"),
                        "Contact": st.column_config.TextColumn("Contact", width="small"),
                        "Phone": st.column_config.TextColumn("Phone", width="small"),
                        "Website": st.column_config.LinkColumn("Website", width="small", display_text="Open ↗"),
                        "Callback": st.column_config.TextColumn("Callback", width="small"),
                        "Calls": st.column_config.NumberColumn("Calls", width="small"),
                        "Last called": st.column_config.TextColumn("Last called", width="small"),
                        "Notes": st.column_config.TextColumn("Notes (editable)", width="large"),
                    },
                )
                try:
                    edited = st.data_editor(df, width="stretch", **kwargs)
                except Exception:
                    edited = st.data_editor(df, use_container_width=True, **kwargs)
                changes: Dict[str, Dict[str, Any]] = {}
                for _, row in edited.iterrows():
                    orig = calls.get(row["cn"])
                    if not orig:
                        continue
                    if row["Status"] != orig.get("status", "New") or (row["Notes"] or "") != (orig.get("notes") or ""):
                        changes[row["cn"]] = {"status": row["Status"], "notes": row["Notes"] or ""}
                s1, s2 = st.columns([1.2, 1])
                with s1:
                    if st.button(f"💾  Save {len(changes)} change{'s' if len(changes) != 1 else ''}" if changes else "💾  No changes to save",
                                 type="primary", disabled=not changes, key="call_save", **FULL_WIDTH):
                        caller_now = get_sender().get("name", "")
                        stamp = now_uk().isoformat(timespec="seconds")
                        updates, handled = {}, {}
                        for cn, ch in changes.items():
                            r = dict(calls[cn])
                            if ch["status"] != r.get("status"):
                                r["history"] = list(r.get("history") or []) + [
                                    {"at": stamp, "by": caller_now, "outcome": f"Set to {ch['status']}", "note": ""}]
                                if ch["status"] in CALL_DONE:
                                    handled[cn] = {"company_name": r.get("legal_name", ""), "to": "", "contact": r.get("contact", ""),
                                                   "vertical": r.get("sector", ""), "subject": "", "sent_at": stamp,
                                                   "sent_by": caller_now, "status": f"Called · {ch['status']}"}
                            r.update(ch)
                            updates[cn] = r
                        save_calls(updates, f"{len(updates)} edited")
                        if handled:
                            record_sent(handled)
                        st.rerun()
                with s2:
                    export = pd.DataFrame([{
                        "Status": r.get("status", ""), "Firm": r.get("firm", ""), "Legal name": r.get("legal_name", ""),
                        "Company number": cn, "Contact": r.get("contact", ""), "Role": r.get("role", ""),
                        "Phone": r.get("phone", ""), "Other phones": "; ".join(r.get("other_phones") or []),
                        "Website": r.get("website", ""), "Sector": r.get("sector", ""), "Address": r.get("address", ""),
                        "Callback": r.get("callback", ""), "Calls": r.get("attempts", 0),
                        "Last called": r.get("last_called", ""), "Last called by": r.get("last_called_by", ""),
                        "Notes": r.get("notes", ""),
                    } for cn, r in calls.items()])
                    st.download_button("⬇  Export call list (.csv)", data=export.to_csv(index=False).encode("utf-8-sig"),
                                       file_name=f"SY_Communications_call_list_{now_uk().strftime('%Y-%m-%d')}.csv",
                                       mime="text/csv", key="call_export", **FULL_WIDTH)




# ==========================================
# ACTIVITY DASHBOARD (this app's emails and leads, read from its own saved log)
# ==========================================
ACT_CSS = """
<style>
.st-key-card-act-chart,.st-key-card-act-table,.st-key-card-act-empty{background:linear-gradient(180deg,rgba(22,31,51,.85) 0%,rgba(17,24,39,.85) 100%);border:1px solid var(--border)!important;border-radius:var(--radius);padding:22px 22px 18px;box-shadow:0 1px 0 rgba(255,255,255,.03) inset,0 20px 40px -24px rgba(0,0,0,.6);margin-bottom:18px}
.lo-kpis{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:14px;margin-bottom:18px}
@media (max-width:1000px){.lo-kpis{grid-template-columns:1fr}}
.lo-kpi{background:linear-gradient(180deg,rgba(22,31,51,.9) 0%,rgba(17,24,39,.9) 100%);border:1px solid var(--border);border-top:3px solid var(--c);border-radius:14px;padding:16px 18px 14px}
.lo-kpi .l{font-size:.95rem;font-weight:700;color:var(--text)}
.lo-kpi .row{display:flex;align-items:flex-end;gap:24px;margin-top:12px}
.lo-kpi .v{font-size:1.9rem;font-weight:800;letter-spacing:-.03em;color:var(--text);line-height:1}
.lo-kpi .v.big{font-size:2.3rem}
.lo-kpi .k{font-size:.72rem;color:var(--muted);margin-top:6px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.lo-kpi .foot{font-size:.78rem;color:var(--muted);margin-top:12px;padding-top:10px;border-top:1px solid var(--border)}
</style>
"""


def _act_when(value: Any) -> Optional[datetime]:
    try:
        d = datetime.fromisoformat(str(value or "").replace("Z", "+00:00"))
    except ValueError:
        return None
    uk = ZoneInfo("Europe/London")
    return d.replace(tzinfo=uk) if d.tzinfo is None else d.astimezone(uk)


def _act_is_email(rec: Dict[str, Any]) -> bool:
    """A real email (sent from Zoho, or a draft ticked as sent). Not a call outcome or a 'handled, no email' tick."""
    if str(rec.get("status") or "").startswith("Called"):
        return False
    return bool(rec.get("to")) or rec.get("via") == "zoho"


def _act_how(rec: Dict[str, Any]) -> str:
    return "Sent from Zoho" if rec.get("via") == "zoho" else "Email draft / ticked"


def render_activity_page(title_html: str, colour: str, events: List[Dict[str, Any]],
                         tiles: List[Tuple[str, List[str], str]], email_acts: List[str]) -> None:
    """events: dicts with When, Activity, Firm, Contact, Email, Detail, By, How, Zoho.
    tiles: (label, activities counted, footnote)."""
    st.markdown(ACT_CSS, unsafe_allow_html=True)
    today = now_uk().date()
    df = pd.DataFrame(events, columns=["When", "Activity", "Firm", "Contact", "Email", "Detail", "By", "How", "Zoho"])
    if not df.empty:
        df = df.sort_values("When", ascending=False, na_position="last").reset_index(drop=True)
    days = df["When"].apply(lambda d: d.date() if d else None) if not df.empty else pd.Series(dtype=object)

    def n(acts: List[str], day=None) -> int:
        if df.empty:
            return 0
        m = df["Activity"].isin(acts)
        if day:
            m &= days == day
        return int(m.sum())

    week_start = today - timedelta(days=today.weekday())
    em_mask = df["Activity"].isin(email_acts) if not df.empty else pd.Series(dtype=bool)
    pills = [
        (n(email_acts, today), "Emails today", "active"),
        (int((em_mask & days.apply(lambda d: bool(d) and d >= week_start)).sum()) if not df.empty else 0, "This week", ""),
        (n(email_acts), "All time", ""),
    ]
    render_html(
        '<div class="pe-hero"><div>'
        '<div class="pe-eyebrow"><span class="dot"></span>Your activity · saved permanently</div>'
        f'<div class="pe-title">{title_html}</div>'
        '<div class="pe-sub">Every email and lead from this app, with a link straight to the record in Zoho.</div></div>'
        '<div class="pe-stepper">'
        + '<div class="pe-step-sep"></div>'.join(f'<div class="pe-step {c}"><span class="num">{v:,}</span>{esc(t)}</div>'
                                                 for v, t, c in pills)
        + "</div></div>",
        target=hero_slot,
    )
    render_html(
        f'<div class="lo-kpis" style="--n:{len(tiles)}">'
        + "".join(
            f'<div class="lo-kpi" style="--c:{colour}"><div class="l">{esc(label)}</div>'
            f'<div class="row"><div><div class="v big">{n(acts, today):,}</div><div class="k">Today</div></div>'
            f'<div><div class="v">{n(acts):,}</div><div class="k">Total</div></div></div>'
            f'<div class="foot">{esc(foot)}</div></div>'
            for label, acts, foot in tiles)
        + "</div>"
    )
    if df.empty:
        with st.container(key="card-act-empty"):
            render_html(
                '<div class="pe-empty"><div class="t">Nothing sent yet</div>'
                '<div class="s">Emails and new Zoho leads appear here as soon as you send them.</div></div>')
        return

    # ---- Emails per day (last 14 days) ----
    with st.container(key="card-act-chart"):
        section_header("01", "Emails per day", "Last 14 days. Hover a bar for the number.")
        start = today - timedelta(days=13)
        em = df[em_mask].copy()
        em["Day"] = em["When"].apply(lambda d: d.date() if d else None)
        counts = em[em["Day"].apply(lambda d: bool(d) and d >= start)].groupby("Day").size()
        daily = pd.DataFrame({"Day": [start + timedelta(days=i) for i in range(14)]})
        daily["Emails"] = daily["Day"].map(counts).fillna(0).astype(int)
        daily["Label"] = pd.to_datetime(daily["Day"]).dt.strftime("%a %d")
        try:
            import altair as alt
            chart = (
                alt.Chart(daily).mark_bar(color=colour, cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=26)
                .encode(
                    x=alt.X("Label:N", sort=list(daily["Label"]), title=None,
                            axis=alt.Axis(labelAngle=0, labelColor="#8C98B0", domainColor="#2A3550", ticks=False)),
                    y=alt.Y("Emails:Q", title=None,
                            axis=alt.Axis(labelColor="#8C98B0", gridColor="#1F2A40", domain=False, ticks=False, tickMinStep=1)),
                    tooltip=[alt.Tooltip("Label:N", title="Day"), alt.Tooltip("Emails:Q")],
                )
                .properties(height=220, background="transparent").configure_view(strokeWidth=0)
            )
            try:
                st.altair_chart(chart, width="stretch")
            except Exception:
                st.altair_chart(chart, use_container_width=True)
        except Exception:
            st.bar_chart(daily.set_index("Label")["Emails"], color=colour)

    # ---- The table ----
    with st.container(key="card-act-table"):
        section_header("02", "All activity", "Newest first. Click Open to go to the record in Zoho.")
        f1, f2, f3 = st.columns([1, 1.3, 1.6])
        with f1:
            period = st.selectbox("Period", ["Today", "Last 7 days", "Last 30 days", "This month", "All time"],
                                  index=4, key="act_period")
        with f2:
            pick = st.multiselect("Activity", sorted(df["Activity"].unique()), default=[], placeholder="All activity",
                                  key="act_kinds")
        with f3:
            q = st.text_input("Search", placeholder="Firm, contact, email or subject", key="act_q").strip().lower()
        view = df.copy()
        vdays = days.copy()
        if period == "Today":
            keep = vdays == today
        elif period == "Last 7 days":
            keep = vdays.apply(lambda d: bool(d) and d >= today - timedelta(days=6))
        elif period == "Last 30 days":
            keep = vdays.apply(lambda d: bool(d) and d >= today - timedelta(days=29))
        elif period == "This month":
            keep = vdays.apply(lambda d: bool(d) and d.year == today.year and d.month == today.month)
        else:
            keep = pd.Series(True, index=view.index)
        view = view[keep]
        if pick:
            view = view[view["Activity"].isin(pick)]
        if q:
            hay = (view["Firm"].astype(str) + " " + view["Contact"].astype(str) + " " + view["Email"].astype(str)
                   + " " + view["Detail"].astype(str) + " " + view["By"].astype(str)).str.lower()
            view = view[hay.str.contains(q, regex=False)]
        st.caption(f"Showing {len(view):,} of {len(df):,}.")
        show = view.copy()
        show["When"] = show["When"].apply(
            lambda d: "" if not d else d.strftime("Today %H:%M") if d.date() == today
            else d.strftime("%a %d %b %H:%M") if d.year == today.year else d.strftime("%d %b %Y"))
        kwargs = dict(
            hide_index=True, height=min(38 + 35 * max(len(show), 1), 600),
            column_order=["When", "Activity", "Firm", "Contact", "Email", "Detail", "By", "How", "Zoho"],
            column_config={
                "When": st.column_config.TextColumn("When", width=128),
                "Activity": st.column_config.TextColumn("Activity", width=125),
                "Firm": st.column_config.TextColumn("Firm / customer", width="medium"),
                "Contact": st.column_config.TextColumn("Contact", width="small"),
                "Email": st.column_config.TextColumn("Email", width="medium"),
                "Detail": st.column_config.TextColumn("Subject / detail", width="large"),
                "By": st.column_config.TextColumn("By", width="small"),
                "How": st.column_config.TextColumn("How", width=150),
                "Zoho": st.column_config.LinkColumn("Zoho", width="small", display_text="Open ↗"),
            },
        )
        try:
            st.dataframe(show, width="stretch", **kwargs)
        except Exception:
            st.dataframe(show, use_container_width=True, **kwargs)
        export = view.copy()
        export["When"] = export["When"].apply(lambda d: d.strftime("%Y-%m-%d %H:%M") if d else "")
        d1, _ = st.columns([1, 3])
        with d1:
            st.download_button("⬇  Download these rows (.csv)", data=export.to_csv(index=False).encode("utf-8-sig"),
                               file_name=f"{APP_NAME.replace(' ', '_')}_activity_{today.isoformat()}.csv",
                               mime="text/csv", key="act_export", **FULL_WIDTH)
    if not st.session_state.get("zoho_org_domain"):
        st.caption("💡 Zoho links open in your default organisation. Connect Zoho in this session to make them exact.")


def build_lr_activity() -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    for key, r in get_sent_log().items():
        if not isinstance(r, dict):
            continue
        link = ZOHO.record_url(key) if str(key).isdigit() else ""
        status = str(r.get("status") or "")
        if status.startswith("Called"):
            events.append({"When": _act_when(r.get("sent_at")), "Activity": "Call logged", "Firm": r.get("company_name") or key,
                           "Contact": r.get("contact") or "", "Email": "", "Detail": status.replace("Called · ", "Outcome: "),
                           "By": r.get("sent_by") or "", "How": "Call list", "Zoho": link})
        elif _act_is_email(r):
            events.append({"When": _act_when(r.get("sent_at")), "Activity": "Emailed", "Firm": r.get("company_name") or key,
                           "Contact": r.get("contact") or "", "Email": r.get("to") or "", "Detail": r.get("subject") or "",
                           "By": r.get("sent_by") or "", "How": _act_how(r), "Zoho": link})
    return events


if st.session_state.get("view") == "activity":
    _ev = build_lr_activity()
    render_activity_page(
        "Lead Revival <span>activity</span>", "#d95926", _ev,
        [("Lead revivals emailed", ["Emailed"], "Old Zoho leads re-contacted"),
         ("Calls logged", ["Call logged"], "Finished calls from the call list")],
        ["Emailed"],
    )
    render_html(
        '<div class="pe-stats">'
        f'<div class="pe-stat"><div class="v">{sum(1 for e in _ev if e["Activity"] == "Emailed")}</div><div class="l">Emailed</div></div>'
        f'<div class="pe-stat"><div class="v">{sum(1 for e in _ev if e["Activity"] == "Call logged")}</div><div class="l">Calls</div></div>'
        f'<div class="pe-stat"><div class="v">{len(call_queue(get_call_list()))}</div><div class="l">To call</div></div>'
        "</div>",
        target=sidebar_stats_slot,
    )
    st.stop()

# ------------------------------------------------------------------
# 🔎 FIND NEW FIRMS: Companies House by sector + area → new Zoho leads → enrich here
# ------------------------------------------------------------------
def campaign_target_sector() -> Optional[str]:
    """The sector a campaign is aimed at, if any (used to pre-fill 'Find new firms')."""
    if campaign_key() == "nursery":
        return "Nurseries & Childcare"
    c = campaign()
    if c.get("custom") and c.get("ch_sector") in VERTICAL_PRESETS:
        return c["ch_sector"]
    return None


def ch_find_firms(ch_key: str, sic_codes: List[str], location: str, limit: int) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Active companies with these SIC codes (optionally in a town or postcode area), with their address parts."""
    e = LeadEnricher(ch_api_key=ch_key)
    params: Dict[str, Any] = {"sic_codes": ",".join(sic_codes), "company_status": "active", "size": min(limit, 500)}
    if location.strip():
        params["location"] = location.strip()
    try:
        resp = requests.get(f"{e.base_url}/advanced-search/companies", headers=e.headers, params=params, timeout=15)
    except requests.exceptions.RequestException as exc:
        return [], f"Couldn't reach Companies House ({exc.__class__.__name__})."
    if resp.status_code == 404:
        return [], None  # Nothing matches
    if resp.status_code != 200:
        return [], _describe_ch_error(resp)
    out = []
    for it in (resp.json() or {}).get("items", []):
        a = it.get("registered_office_address") or {}
        out.append({"company_name": it.get("company_name") or "", "company_number": it.get("company_number") or "",
                    "street": ", ".join(x for x in (a.get("address_line_1"), a.get("address_line_2")) if x),
                    "town": a.get("locality") or "", "postcode": a.get("postal_code") or "",
                    "sic_codes": it.get("sic_codes") or [], "incorporated": it.get("date_of_creation") or ""})
    return out, None


def _norm_name(name: str) -> str:
    n = re.sub(r"\b(limited|ltd|llp|plc|cic|cio|the)\b", " ", (name or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", n).strip()


def zoho_lead_exists(company: str) -> bool:
    safe = company.replace("'", "\\'")
    try:
        body = ZOHO._request("POST", "/crm/v8/coql",
                             json={"select_query": f"select id from Leads where Company = '{safe}' limit 1"})
    except ZohoError:
        return False
    return bool((body or {}).get("data"))


def zoho_create_lead(fields: Dict[str, Any]) -> str:
    body = ZOHO._request("POST", "/crm/v8/Leads", json={"data": [fields]})
    return str(ZohoCRM._row_result(body).get("id") or "")


def render_find_new_firms(recs_all: List[Dict[str, Any]], ch_key: str) -> None:
    target = campaign_target_sector()
    sectors = [k for k, v in VERTICAL_PRESETS.items() if v.get("sic_codes")]
    n_match = sum(1 for r in recs_all if r.get("_sector") == target or
                  (campaign_key() == "nursery" and is_nursery_lead(r))) if target else 0
    for kind, msg in st.session_state.pop("fnf_flash", []):
        (st.success if kind == "success" else st.warning)(msg)
    expanded = bool(st.session_state.get("fnf_results")) or bool(target and recs_all and n_match == 0)
    label = f"🔎 Find new {target.lower() if target else 'firms'} on Companies House"
    with st.expander(label, expanded=expanded):
        if target and recs_all and n_match == 0:
            st.info(f"None of the loaded leads look like {target.lower()}. Find some here, add them to Zoho,"
                    " then enrich them below to get their email, website and decision-maker.")
        st.caption("Active companies registered under a sector's SIC codes, in an area you choose. Ticked firms become"
                   " new Zoho leads and appear straight away in Pick today's leads, ready to enrich.")
        if not ch_key:
            st.warning("This needs COMPANIES_HOUSE_KEY in Secrets (or a key pasted in the sidebar).")
            return
        if "fnf_sector" not in st.session_state or st.session_state.get("fnf_sector_for") != campaign_key():
            st.session_state["fnf_sector"] = target if target in sectors else sectors[0]
            st.session_state["fnf_sector_for"] = campaign_key()
        c1, c2, c3 = columns([1.6, 1.4, 0.8])
        with c1:
            sector = st.selectbox("Sector", sectors, key="fnf_sector")
        with c2:
            where = st.text_input("Town or postcode area", key="fnf_where", placeholder="e.g. Shrewsbury or SY",
                                  help="Matched against the registered office. Leave blank for the whole UK.")
        with c3:
            limit = st.selectbox("How many", [25, 50, 100], key="fnf_limit")
        sic = st.text_input("SIC codes", ", ".join(VERTICAL_PRESETS[sector]["sic_codes"]), key=f"fnf_sic_{sector}",
                            help="Companies House industry codes. Pre-filled for the sector; change them if you like.")
        if st.button("🔎 Search Companies House", key="fnf_go"):
            codes = [x.strip() for x in sic.split(",") if x.strip().isdigit()]
            with st.spinner("Searching Companies House…"):
                found, err = ch_find_firms(ch_key, codes, where, limit)
            if err:
                st.error(err)
            st.session_state["fnf_results"] = {"sector": sector, "items": found, "where": where, "codes": codes}
            st.session_state["fnf_ver"] = st.session_state.get("fnf_ver", 0) + 1
        res = st.session_state.get("fnf_results")
        if not res:
            return
        items = res["items"]
        if not items:
            st.caption("Nothing found. Try a wider area (e.g. a postcode area like SY, or leave it blank).")
            return
        loaded = {_norm_name(r.get("Company") or "") for r in recs_all}
        df = pd.DataFrame([{
            "Add": _norm_name(f["company_name"]) not in loaded,
            "Company": friendly_company_name(f["company_name"]),
            "Town": f["town"], "Postcode": f["postcode"],
            "Since": (f["incorporated"] or "")[:4],
            "Note": "Already in your loaded leads" if _norm_name(f["company_name"]) in loaded else "",
        } for f in items])
        st.caption(f"{len(items)} found for {res['sector']}" + (f" in {res['where']}" if res.get("where") else "")
                   + ". Untick any you don't want.")
        edited = st.data_editor(df, hide_index=True, key=f"fnf_table_{st.session_state.get('fnf_ver', 0)}",
                                disabled=["Company", "Town", "Postcode", "Since", "Note"], **FULL_WIDTH,
                                column_config={"Add": st.column_config.CheckboxColumn("Add", width="small")})
        picked = [items[i] for i in range(len(items)) if bool(edited.iloc[i]["Add"])]
        fields_meta = st.session_state.get("zoho_fields") or {}
        src_opts = ZOHO.picklist_values(fields_meta, "Lead_Source") if fields_meta else []
        s1, s2 = columns([1.4, 1.6])
        with s1:
            src_choice = st.selectbox("Lead Source in Zoho", ["(leave blank)"] + src_opts, key="fnf_source",
                                      index=(src_opts.index("Companies House") + 1) if "Companies House" in src_opts else 0)
        with s2:
            add = st.button(f"➕ Add {len(picked)} to Zoho as new leads", type="primary", disabled=not picked or not ZOHO.configured,
                            key="fnf_add", **FULL_WIDTH)
        if not ZOHO.configured:
            st.caption("Connect Zoho first (see the top of this page).")
        if add:
            statuses = ZOHO.lead_statuses(fields_meta) if fields_meta else []
            new_status = next((s for s in statuses if "not contacted" in s.lower()), None)
            made, skipped, failed = [], [], []
            stamp = now_uk()
            bar = st.progress(0.0, text="Adding to Zoho…")
            for n, f in enumerate(picked, start=1):
                name = friendly_company_name(f["company_name"])
                bar.progress(n / len(picked), text=f"Adding {n} of {len(picked)} · {name}")
                if zoho_lead_exists(f["company_name"]) or zoho_lead_exists(name):
                    skipped.append(name)
                    continue
                fields = {"Company": name, "Last_Name": name[:80], "Street": f["street"], "City": f["town"],
                          "Zip_Code": f["postcode"], "Country": "United Kingdom",
                          "Description": (f"Found on Companies House (company {f['company_number']}, SIC "
                                          f"{', '.join(f['sic_codes'])}) by Lead Revival on {stamp.strftime('%d %b %Y')}"
                                          f" for the {campaign()['label']} campaign.")}
                if src_choice != "(leave blank)":
                    fields["Lead_Source"] = src_choice
                if new_status:
                    fields["Lead_Status"] = new_status
                try:
                    rid = zoho_create_lead(fields)
                except ZohoError as exc:
                    failed.append(f"{name}: {exc}")
                    continue
                rec = dict(fields, id=rid, Created_Time=stamp.isoformat(timespec="seconds"),
                           Modified_Time=stamp.isoformat(timespec="seconds"))
                rec["_area"] = area_of(rec)
                rec["_sector"] = res["sector"]
                made.append(rec)
            bar.empty()
            if made:
                st.session_state["crm_leads"] = made + list(st.session_state.get("crm_leads") or [])
                st.session_state["search_version"] = st.session_state.get("search_version", 0) + 1
                st.session_state.pop("fnf_results", None)
            msgs = []
            if made:
                msgs.append(("success", f"Added {len(made)} new {'lead' if len(made) == 1 else 'leads'} to Zoho. They're at"
                             " the top of Pick today's leads: tick them and click Enrich to find emails and contacts."))
            if skipped:
                msgs.append(("warning", f"{len(skipped)} already in Zoho, so not added again: " + ", ".join(skipped[:6])
                             + ("…" if len(skipped) > 6 else "")))
            for m in failed[:5]:
                msgs.append(("warning", m))
            st.session_state["fnf_flash"] = msgs
            st.rerun()


# ------------------------------------------------------------------
# 📰 NEWS RADAR: UK news that could open a conversation → a campaign drafted with Gemini → approved by a person
# ------------------------------------------------------------------
_GOVUK = "https://www.gov.uk/search/news-and-communications.atom?organisations%5B%5D="
NEWS_FEEDS_DEFAULT = [
    ("GOV.UK: Department for Education", _GOVUK + "department-for-education"),
    ("GOV.UK: Science, Innovation & Technology", _GOVUK + "department-for-science-innovation-and-technology"),
    ("GOV.UK: Business & Trade", _GOVUK + "department-for-business-and-trade"),
    ("GOV.UK: Ofcom", _GOVUK + "ofcom"),
    ("GOV.UK: Information Commissioner's Office", _GOVUK + "information-commissioner-s-office"),
    ("GOV.UK: HMRC", _GOVUK + "hm-revenue-customs"),
    ("NCSC (cyber security)", "https://www.ncsc.gov.uk/api/1/services/v1/all-rss-feed.xml"),
    ("BBC News: Business", "https://feeds.bbci.co.uk/news/business/rss.xml"),
    ("BBC News: Technology", "https://feeds.bbci.co.uk/news/technology/rss.xml"),
]
OFFICIAL_HOSTS = ("gov.uk", "ncsc.gov.uk", "ofcom.org.uk", "ico.org.uk", "parliament.uk")

# What we sell, and the words in a story that point to it
NEWS_OFFERINGS: Dict[str, Tuple[str, ...]] = {
    "CCTV & security": ("cctv", "surveillance", "security camera", "cameras", "hikvision", "intruder", "access control",
                        "safeguarding", "alarm"),
    "Broadband & connectivity": ("broadband", "full fibre", "fibre", "openreach", "outage", "internet", "connectivity",
                                 "gigabit", "leased line", "sogea", "wi-fi", "wifi", "5g"),
    "Phone systems": ("switch-off", "switch off", "pstn", "isdn", "landline", "copper", "digital phone", "voip",
                      "phone line", "telephone", "telecare"),
    "Cyber & networks": ("cyber", "ransomware", "hacker", "hacked", "data breach", "phishing", "malware", "vulnerab",
                         "firewall", "network security", "scam", "fraud", "cyber essentials"),
    "Mobiles": ("mobile", "sim card", "esim", "roaming", "smartphone", "handset", "3g", "2g"),
    "Call answering (MY PA)": ("missed calls", "opening hours", "staff shortage", "receptionist", "customer service",
                               "out of hours", "bank holiday"),
    "Compliance & data": ("gdpr", "data protection", "information commissioner", "compliance", "record keeping",
                          "call recording", "making tax digital"),
}
NEWS_SECTORS: Dict[str, Tuple[str, ...]] = {
    "Nurseries & childcare": ("nursery", "nurseries", "childcare", "early years", "pre-school", "childminder"),
    "Schools & education": ("school", "pupil", "teacher", "academy", "college", "university"),
    "Healthcare": ("gp ", "gp surgery", "nhs", "dental", "dentist", "pharmacy", "clinic", "care home", "social care"),
    "Retail": ("retail", "shop", "high street", "shopper", "store"),
    "Hospitality": ("pub", "restaurant", "hotel", "hospitality", "café", "cafe"),
    "Legal & finance": ("solicitor", "law firm", "accountant", "bank", "mortgage", "insurance", "financial adviser"),
    "Property": ("estate agent", "letting", "landlord", "property", "housing association"),
    "Construction & trades": ("construction", "builder", "tradespeople", "trades"),
    "Farming & rural": ("farm", "farmer", "agricultur", "rural"),
    "Charities": ("charity", "charities", "voluntary"),
    "Small businesses": ("small business", "smes", "sme", "small firms", "self-employed"),
}
NEWS_SIGNALS = ("new rules", "guidance", "consultation", "deadline", "requirement", "required to", "must ", "new law",
                "regulation", "pilot", "funding", "grant", "switch-off", "switch off", "announced", "from april",
                "from january", "comes into force", "warning", "advice")
NEWS_SENSITIVE = ("died", "death", "dead", "killed", "murder", "abuse", "abused", "assault", "rape", "stabbing",
                  "shooting", "tragedy", "funeral", "suicide", "victim", "inquest", "manslaughter", "terror",
                  "child sex", "paedophile", "missing child")


def _hits(text: str, words: Tuple[str, ...]) -> List[str]:
    return [w for w in words if re.search(r"(?<![a-z0-9])" + re.escape(w), text)]


def news_feeds() -> List[Tuple[str, str]]:
    saved = get_tag_settings().get("news_feeds")
    if isinstance(saved, list) and saved:
        return [(str(f[0]), str(f[1])) for f in saved if isinstance(f, (list, tuple)) and len(f) == 2]
    return list(NEWS_FEEDS_DEFAULT)


def _strip_html(raw: str) -> str:
    if not raw:
        return ""
    return re.sub(r"\s+", " ", BeautifulSoup(raw, "html.parser").get_text(" ")).strip()


def _parse_when(raw: str) -> Optional[datetime]:
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        from email.utils import parsedate_to_datetime
        d = parsedate_to_datetime(raw)
    except (TypeError, ValueError, IndexError):
        try:
            d = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=ZoneInfo("Europe/London"))


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_feed(name: str, url: str) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """(stories, error). Works with RSS and Atom. Cached 30 minutes."""
    import xml.etree.ElementTree as ET
    try:
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (Lead Revival news radar)"})
        if resp.status_code != 200:
            return [], f"error {resp.status_code}"
        root = ET.fromstring(resp.content)
    except requests.exceptions.RequestException as exc:
        return [], f"couldn't connect ({exc.__class__.__name__})"
    except ET.ParseError:
        return [], "not a news feed (couldn't read it)"
    out: List[Dict[str, Any]] = []
    for el in root.iter():
        if el.tag.split("}")[-1] not in ("item", "entry"):
            continue
        kids = {ch.tag.split("}")[-1]: ch for ch in el}
        title = _strip_html((kids.get("title").text if kids.get("title") is not None else "") or "")
        link = ""
        for ch in el:
            if ch.tag.split("}")[-1] == "link":
                if ch.get("href") and ch.get("rel", "alternate") == "alternate":
                    link = ch.get("href")
                    break
                if (ch.text or "").strip():
                    link = ch.text.strip()
                    break
        summary = ""
        for k in ("description", "summary", "content"):
            if kids.get(k) is not None and (kids[k].text or "").strip():
                summary = _strip_html(kids[k].text)
                break
        when = None
        for k in ("pubDate", "updated", "published", "date"):
            if kids.get(k) is not None:
                when = _parse_when(kids[k].text or "")
                if when:
                    break
        if title:
            out.append({"title": title, "link": link, "summary": summary[:600], "source": name,
                        "when": when.isoformat() if when else ""})
    return out, None


def score_story(s: Dict[str, Any]) -> Dict[str, Any]:
    text = f" {s['title']} {s['summary']} ".lower()
    offers = {o: _hits(text, w) for o, w in NEWS_OFFERINGS.items()}
    offers = {o: h for o, h in offers.items() if h}
    sectors = [sec for sec, w in NEWS_SECTORS.items() if _hits(text, w)]
    signals = _hits(text, NEWS_SIGNALS)
    host = urlparse(s.get("link") or "").netloc.lower()
    official = any(host == h or host.endswith("." + h) for h in OFFICIAL_HOSTS)
    sensitive = bool(_hits(text, NEWS_SENSITIVE))
    score = 2 * sum(min(len(h), 3) for h in offers.values()) + min(len(sectors), 2) + min(len(signals), 2) \
        + (2 if official else 0)
    return dict(s, offers=list(offers), sectors=sectors, official=official, sensitive=sensitive, score=score,
                why=", ".join(sorted({w for h in offers.values() for w in h}))[:80])


# ---------------- Gemini ----------------
def gemini_settings() -> Tuple[str, str]:
    key = _secret_value("GEMINI_API_KEY") or _secret_value("GOOGLE_API_KEY")
    return key, _secret_value("GEMINI_MODEL", "gemini-2.5-flash")


def gemini_json(prompt: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    key, model = gemini_settings()
    if not key:
        return None, "Add GEMINI_API_KEY to this app's Secrets (the same key the Call QA Engine uses)."
    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            params={"key": key}, timeout=120,
            json={"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                  "generationConfig": {"temperature": 0.4, "responseMimeType": "application/json"}})
    except requests.exceptions.RequestException as exc:
        return None, f"Couldn't reach Gemini ({exc.__class__.__name__}). Try again in a moment."
    if resp.status_code != 200:
        hint = {400: "Gemini didn't accept the request; check GEMINI_API_KEY in Secrets.",
                403: "The Gemini key was refused; check GEMINI_API_KEY in Secrets.",
                404: f"Gemini model '{model}' wasn't found; set GEMINI_MODEL in Secrets to a current model.",
                429: "Gemini's usage limit was reached; try again later."}.get(resp.status_code, "")
        return None, f"Gemini error {resp.status_code}. {hint}".strip()
    try:
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
        data = json.loads(text)
        return (data if isinstance(data, dict) else None), (None if isinstance(data, dict) else "Unexpected reply.")
    except (KeyError, IndexError, ValueError):
        return None, "Gemini's reply couldn't be read. Try again."


def fetch_article_text(url: str) -> str:
    """Best effort: the article's paragraphs (some sites block this; the feed summary is used instead)."""
    if not url:
        return ""
    try:
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (Lead Revival news radar)"})
        if resp.status_code != 200 or "html" not in resp.headers.get("content-type", ""):
            return ""
        soup = BeautifulSoup(resp.text, "html.parser")
        for t in soup(["script", "style", "nav", "header", "footer", "aside", "form"]):
            t.decompose()
        paras = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
        return re.sub(r"\s+", " ", " ".join(p for p in paras if len(p) > 40))[:7000]
    except requests.exceptions.RequestException:
        return ""


CH_SECTOR_CHOICES = [k for k, v in VERTICAL_PRESETS.items() if v.get("sic_codes")]
CH_SECTOR_LIST = "; ".join(CH_SECTOR_CHOICES)
DRAFT_RULES = f"""You write short B2B email campaigns for {SENDER_COMPANY}, a UK business that supplies and supports:
{", ".join(EVERYTHING_WE_DO)}, plus call answering. Turn the news story below into ONE campaign that links the story
to something we sell. House style and rules:
- UK English. Calm, helpful, factual and brief. Urgent where justified, never alarmist or salesy.
- Only state facts that are in the source. Never say something is compulsory, the law or a deadline unless the
  source clearly says so. If it isn't compulsory, it's fine to say so.
- Never mention deaths, victims, abuse, crimes or tragedies, even if the story is about one. Talk about the change,
  guidance or risk instead.
- Don't give away step-by-step technical fixes. Keep what we do high level ("straightforward for us to set up").
- Lists are short card labels: 3 to 6 words each, no full stops.
- Only "subject" and "intro" may contain the placeholder {{company}} (the prospect's business name).
Return JSON only, with exactly these keys:
{{"name": "campaign name, max 30 characters",
 "emoji": "one fitting emoji",
 "offering": "which of our services this is about",
 "target_sectors": ["the kinds of business this suits"],
 "lead_words": ["5 to 12 lower-case words to find matching businesses by company name or industry, e.g. nursery"],
 "subject": "email subject, max 80 characters",
 "intro": "one sentence (max 30 words) that follows 'It's {SENDER_COMPANY} here.', e.g. 'We help ... with ...'",
 "why_title": "2 to 4 words, e.g. What's changing",
 "why_text": "2 or 3 sentences on what the story means for a business like theirs, from the source only",
 "list1_intro": "short lead-in ending with a colon, e.g. Our ... package, kept simple:",
 "list1": ["4 card labels: what we offer"],
 "list2_intro": "short lead-in ending with a colon, e.g. Set up the right way:",
 "list2": ["4 card labels: how we do it / why us"],
 "cta_question": "one short question offering a free call, check or survey",
 "cta_rest": "one sentence, e.g. Just reply with a good time to call and we'll take it from there.",
 "button": "button text, max 35 characters, e.g. Book my free check",
 "talking_point": "one line for telesales staff",
 "ch_sector": "the best match from this list, or empty if none fits: {CH_SECTOR_LIST}",
 "pdf_title": "PDF heading, max 50 characters",
 "pdf_points_intro": "2 to 5 words, e.g. What it means for you",
 "pdf_points": [{{"title": "2 to 5 words", "text": "one short sentence"}}, 3 of these],
 "source_note": "publisher, title and date of the source, one line"}}"""


def draft_campaign_from_story(story: Dict[str, Any], notes: str = "") -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    body = fetch_article_text(story.get("link") or "") or story.get("summary") or ""
    prompt = (DRAFT_RULES + "\n\nSOURCE\nPublisher: " + str(story.get("source") or "") + "\nTitle: "
              + str(story.get("title") or "") + "\nDate: " + str(story.get("when") or "")[:10] + "\nLink: "
              + str(story.get("link") or "") + "\nText: " + body
              + (("\n\nNOTES FROM OUR TEAM (follow these): " + notes) if notes.strip() else ""))
    data, err = gemini_json(prompt)
    if err:
        return None, err
    return normalise_campaign(data, story), None


def normalise_campaign(d: Dict[str, Any], story: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    def s_(k: str, n: int, default: str = "") -> str:
        return re.sub(r"\s+", " ", str(d.get(k) or default)).strip()[:n]

    def l_(k: str, n: int = 4, w: int = 60) -> List[str]:
        v = d.get(k) or []
        v = v if isinstance(v, list) else [x for x in str(v).split("\n")]
        return [re.sub(r"\s+", " ", str(x)).strip().rstrip(".")[:w] for x in v if str(x).strip()][:n]

    pts = []
    for p in (d.get("pdf_points") or [])[:3]:
        if isinstance(p, dict) and p.get("title"):
            pts.append({"title": str(p["title"]).strip()[:40], "text": str(p.get("text") or "").strip()[:140]})
    rec = {
        "name": s_("name", 40, "News campaign"), "emoji": s_("emoji", 4, "✨"), "offering": s_("offering", 60),
        "target_sectors": l_("target_sectors", 6, 40), "lead_words": [w.lower() for w in l_("lead_words", 15, 30)],
        "subject": s_("subject", 100), "intro": s_("intro", 240), "why_title": s_("why_title", 40, "Why it matters"),
        "why_text": s_("why_text", 600), "list1_intro": s_("list1_intro", 80), "list1": l_("list1"),
        "list2_intro": s_("list2_intro", 80), "list2": l_("list2"), "cta_question": s_("cta_question", 140),
        "cta_rest": s_("cta_rest", 160), "button": s_("button", 40, "Book a quick call"),
        "talking_point": s_("talking_point", 200), "pdf_title": s_("pdf_title", 60),
        "ch_sector": s_("ch_sector", 60) if s_("ch_sector", 60) in CH_SECTOR_CHOICES else "", "pdf_points_intro": s_("pdf_points_intro", 40),
        "pdf_points": pts, "source_note": s_("source_note", 200),
    }
    for k in ("list1_intro", "list2_intro"):
        if rec[k] and not rec[k].endswith(":"):
            rec[k] += ":"
    if rec["cta_question"] and not rec["cta_question"].endswith("?"):
        rec["cta_question"] += "?"
    rec["tag"] = (str(d.get("tag") or "") or rec["name"])[:25]
    if story:
        rec.update({"source_title": story.get("title") or "", "source_url": story.get("link") or "",
                    "source_name": story.get("source") or "", "source_date": (story.get("when") or "")[:10]})
    return rec


def new_campaign_id(seed: str) -> str:
    return hashlib.sha1(f"{seed}{time.time()}".encode()).hexdigest()[:8]


def _sample_lead() -> "ScrapedLead":
    return ScrapedLead(company_name="SAMPLE BUSINESS LTD", contact_name="Alex Smith", emails_found=["alex@example.co.uk"])


def render_campaign_editor(cid: str, rec: Dict[str, Any]) -> None:
    ver = st.session_state.get("ce_ver", 0)
    status = rec.get("status") or "draft"
    chip_tone = {"live": "good", "draft": "warn", "retired": "muted"}.get(status, "")
    render_html(f'<div style="display:flex;gap:8px;align-items:center;margin:6px 0 4px 0">'
                f'<span style="font-size:1.05rem;font-weight:700;color:var(--text)">{esc(rec.get("emoji") or "✨")} '
                f'{esc(rec.get("name") or "")}</span>{chip(status.capitalize(), chip_tone)}</div>')
    if rec.get("source_title"):
        render_html(f'<div style="font-size:.8rem;color:var(--muted);margin-bottom:8px">From: '
                    + (f'<a href="{esc(rec.get("source_url"))}" target="_blank">{esc(rec["source_title"])}</a>'
                       if rec.get("source_url") else esc(rec["source_title"]))
                    + f' · {esc(rec.get("source_name") or "")} {esc(rec.get("source_date") or "")}'
                    + (f' · drafted by {esc(rec.get("created_by"))}' if rec.get("created_by") else "")
                    + (f' · approved by {esc(rec.get("approved_by"))}' if rec.get("approved_by") else "") + "</div>")
    if status == "live":
        st.info(f"Live: pick **{rec.get('emoji') or '✨'} {rec.get('name')}** under Campaign in the sidebar, then go to"
                " 🗂 Zoho leads. Edits here change it for everyone straight away.")
    with st.form(f"ce_form_{cid}_{ver}", border=False):
        a1, a2, a3 = st.columns([3, 1, 2])
        name = a1.text_input("Campaign name", rec.get("name") or "", max_chars=40)
        emoji = a2.text_input("Emoji", rec.get("emoji") or "✨", max_chars=4)
        tag = a3.text_input("Zoho tag", rec.get("tag") or "", max_chars=25,
                            help="Added to each lead it's sent to (max 25 characters).")
        subject = st.text_input("Email subject", rec.get("subject") or "", help="{company} becomes the business name.")
        intro = st.text_input("Opening line (after \"It's SY Communications here.\")", rec.get("intro") or "")
        b1, b2 = st.columns([1, 3])
        why_title = b1.text_input("Box heading", rec.get("why_title") or "")
        why_text = b2.text_area("Box text (what's happening)", rec.get("why_text") or "", height=96)
        c1, c2 = st.columns(2)
        list1_intro = c1.text_input("Tick cards: lead-in", rec.get("list1_intro") or "")
        list1 = c1.text_area("Tick cards (one per line)", "\n".join(rec.get("list1") or []), height=110)
        list2_intro = c2.text_input("Navy tiles: lead-in", rec.get("list2_intro") or "")
        list2 = c2.text_area("Navy tiles (one per line)", "\n".join(rec.get("list2") or []), height=110)
        d1, d2, d3 = st.columns([2, 2, 1.3])
        cta_question = d1.text_input("Call to action question", rec.get("cta_question") or "")
        cta_rest = d2.text_input("Under the button", rec.get("cta_rest") or "")
        button = d3.text_input("Button", rec.get("button") or "", max_chars=40)
        talking_point = st.text_input("Talking point for callers", rec.get("talking_point") or "")
        _secs = [""] + CH_SECTOR_CHOICES
        ch_sector = st.selectbox("Target sector (for the likely-sector match and Companies House search)", _secs,
                                 index=_secs.index(rec.get("ch_sector")) if rec.get("ch_sector") in _secs else 0,
                                 format_func=lambda x: x or "(none)")
        lead_words = st.text_input("Find matching leads by these words (comma separated)",
                                   ", ".join(rec.get("lead_words") or []),
                                   help="Used for the 'Only matching leads' switch on the Zoho leads page.")
        with st.expander("PDF wording"):
            pdf_title = st.text_input("PDF heading", rec.get("pdf_title") or "")
            pdf_points_intro = st.text_input("Key points heading", rec.get("pdf_points_intro") or "")
            pdf_points = st.text_area("Key points (one per line: Title | sentence)",
                                      "\n".join(f"{p.get('title', '')} | {p.get('text', '')}" for p in rec.get("pdf_points") or []),
                                      height=90)
            source_note = st.text_input("Source line", rec.get("source_note") or "")
        saved = st.form_submit_button("💾 Save changes", type="primary")
    if saved:
        upd = dict(rec, name=name.strip(), emoji=emoji.strip() or "✨", tag=(tag.strip() or name.strip())[:25],
                   subject=subject.strip(), intro=intro.strip(), why_title=why_title.strip(), why_text=why_text.strip(),
                   list1_intro=list1_intro.strip(), list1=[x.strip() for x in list1.split("\n") if x.strip()][:4],
                   list2_intro=list2_intro.strip(), list2=[x.strip() for x in list2.split("\n") if x.strip()][:4],
                   cta_question=cta_question.strip(), cta_rest=cta_rest.strip(), button=button.strip(),
                   talking_point=talking_point.strip(), ch_sector=ch_sector,
                   lead_words=[w.strip().lower() for w in lead_words.split(",") if w.strip()],
                   pdf_title=pdf_title.strip(), pdf_points_intro=pdf_points_intro.strip(),
                   pdf_points=[{"title": ln.split("|", 1)[0].strip(), "text": (ln.split("|", 1)[1].strip() if "|" in ln else "")}
                               for ln in pdf_points.split("\n") if ln.strip()][:3],
                   source_note=source_note.strip(), updated_at=now_uk().isoformat(timespec="seconds"),
                   updated_by=get_sender().get("name") or "")
        err = save_custom_campaign(cid, upd)
        st.session_state["ce_ver"] = ver + 1
        st.session_state["news_flash"] = ("warning", err) if err else ("success", "Saved.")
        st.rerun()

    # Preview, PDF and approval
    p1, p2, p3, p4 = st.columns([1.2, 1.2, 1.4, 1])
    show_prev = p1.toggle("👀 Preview email", key=f"ce_prev_{cid}")
    _CAMPAIGN_OVERRIDE.clear()
    _CAMPAIGN_OVERRIDE.update(rec)
    try:
        sample = _sample_lead()
        pdf_bytes = create_custom_pdf(sample, rec)
        body = build_custom_pitch(sample, "General Business", True, rec)
        subj = _custom_text(rec, "subject", lead_display_name(sample))
        prev_html = _email_branded_html(body, subj) if show_prev else ""
    finally:
        _CAMPAIGN_OVERRIDE.clear()
    p2.download_button("📄 Sample PDF", data=pdf_bytes, file_name=f"{custom_campaign_entry(cid, rec)['pdf_prefix']}_sample.pdf",
                       mime="application/pdf", key=f"ce_pdf_{cid}", **FULL_WIDTH)
    who = get_sender().get("name") or ""
    if status != "live":
        if p3.button("✅ Approve & make live", type="primary", key=f"ce_live_{cid}", **FULL_WIDTH,
                     help="Adds it to the Campaign list in the sidebar for everyone."):
            missing = [lbl for k, lbl in (("subject", "subject"), ("intro", "opening line"), ("why_text", "box text"),
                                          ("list1", "tick cards"), ("cta_question", "call to action"),
                                          ("button", "button")) if not rec.get(k)]
            if missing:
                st.warning("Fill in the " + ", ".join(missing) + " first.")
            else:
                err = save_custom_campaign(cid, dict(rec, status="live", approved_by=who,
                                                     approved_at=now_uk().isoformat(timespec="seconds")))
                st.session_state["news_flash"] = ("warning", err) if err else (
                    "success", f"{rec.get('emoji')} {rec.get('name')} is live. Pick it under Campaign in the sidebar.")
                st.rerun()
    else:
        if p3.button("⏸ Take it off the list", key=f"ce_retire_{cid}", **FULL_WIDTH,
                     help="Hides it from the Campaign list. Its sent log is kept."):
            err = save_custom_campaign(cid, dict(rec, status="retired"))
            st.session_state["news_flash"] = ("warning", err) if err else ("success", "Taken off the Campaign list.")
            st.rerun()
    if status != "live":
        try:
            pop = p4.popover("🗑 Delete", **FULL_WIDTH)
        except TypeError:
            pop = p4.popover("🗑 Delete")
        with pop:
            st.caption("Deletes this campaign. Anything already sent stays in Zoho.")
            if st.button("Yes, delete it", key=f"ce_del_{cid}", type="primary"):
                save_custom_campaign(cid, None)
                st.rerun()
    if show_prev:
        st.caption(f"Subject: {subj}")
        components.html(prev_html, height=900, scrolling=True)


def render_news_page() -> None:
    render_html(
        '<div class="pe-hero"><div>'
        '<div class="pe-eyebrow"><span class="dot"></span>GOV.UK · NCSC · BBC News · Gemini</div>'
        '<div class="pe-title">News <span>radar</span></div>'
        '<div class="pe-sub">UK news that could open a conversation. Pick a story, draft a campaign with Gemini,'
        ' check every word, then make it live. Nothing is sent until a person approves it.</div>'
        "</div></div>", target=hero_slot)
    flash = st.session_state.pop("news_flash", None)
    if flash:
        (st.success if flash[0] == "success" else st.warning)(flash[1])
    key, model = gemini_settings()

    # ---------------- Campaigns made from the news ----------------
    camps = get_custom_campaigns()
    with st.container(key="card-left"):
        section_header("01", "Campaigns from the news",
                       f"{sum(1 for c in camps.values() if c.get('status') == 'live')} live · "
                       f"{sum(1 for c in camps.values() if (c.get('status') or 'draft') == 'draft')} drafts")
        if not camps:
            st.caption("None yet. Find a story below and click ✨ Draft a campaign.")
        else:
            order = sorted(camps, key=lambda k: ({"draft": 0, "live": 1}.get(camps[k].get("status") or "draft", 2),
                                                 str(camps[k].get("created_at") or "")), reverse=False)
            _goto = st.session_state.pop("_news_goto", None)
            if _goto in camps:
                st.session_state["news_edit_id"] = _goto
            if st.session_state.get("news_edit_id") not in camps:
                st.session_state["news_edit_id"] = order[0]
            st.selectbox("Campaign", order, key="news_edit_id",
                         format_func=lambda k: f"{camps[k].get('emoji') or '✨'} {camps[k].get('name')}  ·  "
                                               f"{(camps[k].get('status') or 'draft').capitalize()}")
            _sel = camps[st.session_state["news_edit_id"]]
            with st.expander("✏️ Check, edit & preview", expanded=bool(_goto) or (_sel.get("status") or "draft") == "draft"):
                render_campaign_editor(st.session_state["news_edit_id"], _sel)

    # ---------------- Today's stories ----------------
    with st.container(key="card-select"):
        section_header("02", "Stories worth a conversation",
                       "Official sources first. Stories about deaths, crimes or abuse are hidden.")
        if not key:
            st.info("To draft campaigns, add `GEMINI_API_KEY = \"...\"` to this app's Secrets (the same key the"
                    " Call QA Engine uses) and reboot. You can still browse the stories.")
        feeds = news_feeds()
        t1, t2 = columns([1, 3])
        with t1:
            if st.button("🔄 Scan again", **FULL_WIDTH, help="Re-reads every feed (otherwise refreshed every 30 minutes)."):
                fetch_feed.clear()
                st.rerun()
        stories: List[Dict[str, Any]] = []
        status_rows = []
        with st.spinner("Reading the news…"):
            for name, url in feeds:
                items, err = fetch_feed(name, url)
                status_rows.append({"Feed": name, "Status": err or "OK", "Stories": len(items)})
                stories += items
        with t2:
            n_ok = sum(1 for r in status_rows if r["Status"] == "OK")
            st.caption(f"{n_ok} of {len(feeds)} feeds read · {len(stories)} stories"
                       + (" · ⚠️ some feeds couldn't be read (see Feeds below)" if n_ok < len(feeds) else ""))
        seen: Set[str] = set()
        scored = []
        for s in stories:
            k_ = (s.get("link") or s["title"]).lower()
            if k_ in seen:
                continue
            seen.add(k_)
            sc = score_story(s)
            if sc["offers"]:
                scored.append(sc)
        f1, f2, f3, f4 = columns([2, 1, 1.1, 1.1])
        with f1:
            want = st.multiselect("Our services", list(NEWS_OFFERINGS), key="news_offers", placeholder="Any")
        with f2:
            days = st.selectbox("From the last", [7, 14, 30, 90], index=1, key="news_days", format_func=lambda d: f"{d} days")
        with f3:
            official_only = st.toggle("Official sources only", key="news_official")
        with f4:
            show_sensitive = st.toggle("Show sensitive stories", key="news_sensitive",
                                       help="Stories mentioning deaths, crimes or abuse. If you use one, the draft"
                                            " never mentions the incident itself.")
        q = st.text_input("Search the stories", key="news_q", placeholder="e.g. broadband, nursery, cyber").strip().lower()
        cutoff = now_uk() - timedelta(days=days)

        def _when(sc: Dict[str, Any]) -> Optional[datetime]:
            try:
                return datetime.fromisoformat(sc["when"]) if sc.get("when") else None
            except ValueError:
                return None

        shown = [sc for sc in scored
                 if (not want or set(want) & set(sc["offers"]))
                 and (not official_only or sc["official"])
                 and (show_sensitive or not sc["sensitive"])
                 and (not q or q in (sc["title"] + " " + sc["summary"]).lower())
                 and (_when(sc) is None or _when(sc) >= cutoff)]
        n_hidden = sum(1 for sc in scored if sc["sensitive"]) if not show_sensitive else 0
        shown.sort(key=lambda sc: (sc["score"], sc.get("when") or ""), reverse=True)
        if n_hidden:
            st.caption(f"🛡 {n_hidden} sensitive {'story' if n_hidden == 1 else 'stories'} hidden.")
        if not shown:
            st.caption("Nothing matching right now. Try a longer time span, or add feeds below.")
        for i, sc in enumerate(shown[:40]):
            w = _when(sc)
            with st.container(border=True):
                chips = "".join(chip(o, "accent") for o in sc["offers"]) + "".join(chip(x, "") for x in sc["sectors"][:3])
                render_html(
                    f'<div style="font-size:.74rem;color:var(--muted);margin-bottom:2px">'
                    f'{"🏛 " if sc["official"] else ""}{esc(sc["source"])}'
                    f'{" · " + w.strftime("%d %b %Y") if w else ""} · score {sc["score"]}'
                    f'{" · ⚠️ sensitive" if sc["sensitive"] else ""}</div>'
                    f'<div style="font-weight:700;font-size:.98rem;margin-bottom:4px">'
                    + (f'<a href="{esc(sc["link"])}" target="_blank" style="color:var(--text);text-decoration:none">'
                       f'{esc(sc["title"])} ↗</a>' if sc.get("link") else esc(sc["title"]))
                    + f'</div><div style="font-size:.84rem;color:var(--muted);margin-bottom:6px">{esc(sc["summary"][:260])}'
                    f'{"…" if len(sc["summary"]) > 260 else ""}</div><div style="display:flex;gap:6px;flex-wrap:wrap">{chips}</div>')
                b1, b2 = columns([1.3, 3])
                with b1:
                    go = st.button("✨ Draft a campaign", key=f"news_draft_{hashlib.sha1(sc['title'].encode()).hexdigest()[:10]}",
                                   disabled=not key, **FULL_WIDTH)
                with b2:
                    st.caption("Matched: " + sc["why"])
                if go:
                    with st.spinner("Reading the story and drafting with Gemini…"):
                        rec, err = draft_campaign_from_story(sc)
                    if err:
                        st.error(err)
                    else:
                        cid = new_campaign_id(sc["title"])
                        rec.update(status="draft", created_by=get_sender().get("name") or "",
                                   created_at=now_uk().isoformat(timespec="seconds"))
                        err = save_custom_campaign(cid, rec)
                        st.session_state["_news_goto"] = cid
                        st.session_state["news_flash"] = ("warning", err) if err else (
                            "success", "Draft ready at the top of the page. Check every word before making it live.")
                        st.rerun()

        with st.expander("✍️ Draft from a link or your own notes"):
            st.caption("For a story the radar didn't pick up, e.g. one a colleague sent you.")
            m_url = st.text_input("Link to the story (optional)", key="news_manual_url")
            m_title = st.text_input("Headline or topic", key="news_manual_title")
            m_notes = st.text_area("Notes for Gemini (optional)", key="news_manual_notes", height=80,
                                   placeholder="e.g. Pitch our CCTV to nurseries. CCTV isn't compulsory; offer a free site survey.")
            if st.button("✨ Draft it", disabled=not key or not (m_url or m_title), key="news_manual_go"):
                story = {"title": m_title or m_url, "link": m_url, "summary": m_notes, "source": urlparse(m_url).netloc if m_url else "Team notes",
                         "when": now_uk().isoformat(timespec="seconds")}
                with st.spinner("Drafting with Gemini…"):
                    rec, err = draft_campaign_from_story(story, m_notes)
                if err:
                    st.error(err)
                else:
                    cid = new_campaign_id(story["title"])
                    rec.update(status="draft", created_by=get_sender().get("name") or "",
                               created_at=now_uk().isoformat(timespec="seconds"))
                    err = save_custom_campaign(cid, rec)
                    st.session_state["_news_goto"] = cid
                    st.session_state["news_flash"] = ("warning", err) if err else (
                        "success", "Draft ready at the top of the page. Check every word before making it live.")
                    st.rerun()

        with st.expander(f"📡 Feeds ({len(feeds)})"):
            st.dataframe(pd.DataFrame(status_rows), hide_index=True, **FULL_WIDTH)
            st.caption("One per line: Name | feed address (RSS or Atom). Any GOV.UK organisation works as "
                       f"{_GOVUK}<organisation-slug>. Shared with everyone using the app.")
            txt = st.text_area("Feeds", "\n".join(f"{n} | {u}" for n, u in feeds), height=200,
                               label_visibility="collapsed", key="news_feeds_txt")
            s1, s2 = st.columns(2)
            if s1.button("💾 Save feeds", key="news_feeds_save"):
                new = [[ln.split("|", 1)[0].strip(), ln.split("|", 1)[1].strip()] for ln in txt.split("\n")
                       if "|" in ln and ln.split("|", 1)[1].strip().startswith("http")]
                err = save_tag_setting("news_feeds", new)
                fetch_feed.clear()
                st.session_state["news_flash"] = ("warning", err) if err else ("success", f"Saved {len(new)} feeds.")
                st.rerun()
            if s2.button("↺ Back to the default feeds", key="news_feeds_reset"):
                err = save_tag_setting("news_feeds", [])
                fetch_feed.clear()
                st.rerun()
    if key:
        st.caption(f"Drafting with Gemini ({model}).")



if st.session_state.get("view") == "news" and not CLEANSE_MODE:
    render_news_page()
    _cc_all = get_custom_campaigns()
    render_html(
        '<div class="pe-stats">'
        f'<div class="pe-stat"><div class="v">{sum(1 for c in _cc_all.values() if c.get("status") == "live")}</div><div class="l">Live</div></div>'
        f'<div class="pe-stat"><div class="v">{sum(1 for c in _cc_all.values() if (c.get("status") or "draft") == "draft")}</div><div class="l">Drafts</div></div>'
        f'<div class="pe-stat"><div class="v">{len(call_queue(get_call_list()))}</div><div class="l">To call</div></div>'
        "</div>",
        target=sidebar_stats_slot,
    )
    st.stop()

if st.session_state.get("view") == "survey" and not CLEANSE_MODE:
    render_survey_page()
    render_html(
        '<div class="pe-stats">'
        f'<div class="pe-stat"><div class="v">{sum(1 for r in get_sent_log().values() if r.get("survey_sent_at"))}</div><div class="l">Surveys sent</div></div>'
        f'<div class="pe-stat"><div class="v">{len(get_sent_log())}</div><div class="l">Handled</div></div>'
        f'<div class="pe-stat"><div class="v">{len(call_queue(get_call_list()))}</div><div class="l">To call</div></div>'
        "</div>",
        target=sidebar_stats_slot,
    )
    st.stop()

if st.session_state.get("view") == "calls":
    render_call_page()
    _calls = get_call_list()
    _order = call_queue(_calls)
    render_html(call_hero_html(len(_order), sum(1 for c in _order if _calls[c].get("status") == "Call back"),
                               sum(1 for r in _calls.values() if r.get("status") == "Interested")), target=hero_slot)
    render_html(
        '<div class="pe-stats">'
        f'<div class="pe-stat"><div class="v">{len(_calls)}</div><div class="l">On list</div></div>'
        f'<div class="pe-stat"><div class="v">{len(_order)}</div><div class="l">To call</div></div>'
        f'<div class="pe-stat"><div class="v">{len(get_sent_log())}</div><div class="l">Handled</div></div>'
        "</div>",
        target=sidebar_stats_slot,
    )
    st.stop()



col_left, col_right = st.columns([1.08, 0.92], gap="large")

# ---------------- Left: Zoho leads ----------------
AUTO_SECTOR = "Auto: match each lead to a sector"


def lead_gaps(rec: Dict[str, Any]) -> List[str]:
    gaps = []
    if not (rec.get("Email") or "").strip():
        gaps.append("Email")
    if not ((rec.get("Phone") or "").strip() or (rec.get("Mobile") or "").strip()):
        gaps.append("Phone")
    if not (rec.get("Website") or "").strip():
        gaps.append("Website")
    if not (rec.get("First_Name") or "").strip():
        gaps.append("Name")
    return gaps


def render_crm_table(df: pd.DataFrame, key: str):
    column_config = {
        "Company": st.column_config.TextColumn("Company", width=170),
        "Area": st.column_config.TextColumn("Area", width=110),
        "Sector": st.column_config.TextColumn("Likely sector", width=120, help="First guess from the name / Zoho industry"),
        "Contact": st.column_config.TextColumn("Contact", width=110),
        "Updated": st.column_config.DatetimeColumn("Updated", format="D MMM, HH:mm", width=96,
                                                   help="Last edited in Zoho, e.g. when an email was added"),
        "Gaps": st.column_config.TextColumn("Missing", width=110, help="What Zoho doesn't have yet. Enrichment tries to fill these."),
        "Contacted": st.column_config.TextColumn("Worked", width=96, help="✓ emailed · 📞 on the call list · 🔎 researched recently"),
        "Email": st.column_config.TextColumn("Email", width=150),
        "Phone": st.column_config.TextColumn("Phone", width=105),
        "Source": st.column_config.TextColumn("Source", width=90),
        "Created": st.column_config.DateColumn("Created", format="D MMM YYYY", width=88),
        "Zoho": st.column_config.LinkColumn("Zoho", display_text="Open ↗", width=58, help="Opens the lead in Zoho CRM"),
    }
    common = dict(
        hide_index=True, selection_mode="multi-row", on_select="rerun",
        column_config=column_config, column_order=[c for c in column_config if c in df.columns],
        height=min(38 + 35 * len(df), 420), key=key,
    )
    try:
        return st.dataframe(df, width="stretch", **common)
    except Exception:
        return st.dataframe(df, use_container_width=True, **common)


def render_zoho_setup(form_key: str = "zoho_setup") -> None:
    """One-off box: swaps a Self Client code for a refresh token, done inside the app."""
    render_html(
        '<div class="pe-panel"><div class="h">One-off Zoho setup</div>'
        '<div style="font-size:.86rem;line-height:1.55;color:var(--muted)">'
        "<b>1.</b> In <b>api-console.zoho.eu</b>, open your Self Client and go to <b>Generate Code</b>.<br>"
        "<b>2.</b> Paste the scope below, pick <b>10 minutes</b>, add any description and click <b>Create</b>.<br>"
        "<b>3.</b> Copy the code it shows (starts <b>1000.</b>), paste it here and click Connect. Be quick: codes expire.</div></div>"
    )
    st.code(ZOHO_SCOPE, language=None)
    with st.form(form_key, border=False):
        zc1, zc2 = columns([2.2, 1])
        with zc1:
            setup_code = st.text_input("Code from Zoho", type="password", placeholder="1000.xxxxxxxx…")
        with zc2:
            setup_go = st.form_submit_button("Connect Zoho", type="primary", **FULL_WIDTH)
    if setup_go:
        if not setup_code.strip():
            st.warning("Paste the code from Zoho first.")
        else:
            with st.spinner("Asking Zoho for a permanent key…"):
                st.session_state["zoho_setup_result"] = ZOHO.exchange_code(setup_code)
    result = st.session_state.get("zoho_setup_result") or {}
    if result.get("error"):
        st.error(result["error"])
    elif result.get("refresh_token"):
        st.success("Connected. Zoho gave us a permanent key. Last step:")
        st.code(f'ZOHO_REFRESH_TOKEN = "{result["refresh_token"]}"', language=None)
        st.caption(
            "Copy that whole line (the copy icon is on the right) into this app's Streamlit Secrets,"
            " save, then reboot the app. This box then disappears. The key is shown only on this screen"
            " and isn't saved anywhere else, so don't share it in emails or chats."
        )

POSTCODE_AREAS = {
    "AB": "Aberdeen", "AL": "St Albans", "B": "Birmingham", "BA": "Bath", "BB": "Blackburn", "BD": "Bradford",
    "BH": "Bournemouth", "BL": "Bolton", "BN": "Brighton", "BR": "Bromley", "BS": "Bristol", "BT": "Belfast",
    "CA": "Carlisle", "CB": "Cambridge", "CF": "Cardiff", "CH": "Chester", "CM": "Chelmsford", "CO": "Colchester",
    "CR": "Croydon", "CT": "Canterbury", "CV": "Coventry", "CW": "Crewe", "DA": "Dartford", "DD": "Dundee",
    "DE": "Derby", "DG": "Dumfries", "DH": "Durham", "DL": "Darlington", "DN": "Doncaster", "DT": "Dorchester",
    "DY": "Dudley", "E": "East London", "EC": "Central London", "EH": "Edinburgh", "EN": "Enfield", "EX": "Exeter",
    "FK": "Falkirk", "FY": "Blackpool", "G": "Glasgow", "GL": "Gloucester", "GU": "Guildford", "GY": "Guernsey",
    "HA": "Harrow", "HD": "Huddersfield", "HG": "Harrogate", "HP": "Hemel Hempstead", "HR": "Hereford",
    "HS": "Outer Hebrides", "HU": "Hull", "HX": "Halifax", "IG": "Ilford", "IM": "Isle of Man", "IP": "Ipswich",
    "IV": "Inverness", "JE": "Jersey", "KA": "Kilmarnock", "KT": "Kingston upon Thames", "KW": "Kirkwall",
    "KY": "Kirkcaldy", "L": "Liverpool", "LA": "Lancaster", "LD": "Llandrindod Wells", "LE": "Leicester",
    "LL": "Llandudno", "LN": "Lincoln", "LS": "Leeds", "LU": "Luton", "M": "Manchester", "ME": "Rochester",
    "MK": "Milton Keynes", "ML": "Motherwell", "N": "North London", "NE": "Newcastle", "NG": "Nottingham",
    "NN": "Northampton", "NP": "Newport", "NR": "Norwich", "NW": "North West London", "OL": "Oldham",
    "OX": "Oxford", "PA": "Paisley", "PE": "Peterborough", "PH": "Perth", "PL": "Plymouth", "PO": "Portsmouth",
    "PR": "Preston", "RG": "Reading", "RH": "Redhill", "RM": "Romford", "S": "Sheffield", "SA": "Swansea",
    "SE": "South East London", "SG": "Stevenage", "SK": "Stockport", "SL": "Slough", "SM": "Sutton",
    "SN": "Swindon", "SO": "Southampton", "SP": "Salisbury", "SR": "Sunderland", "SS": "Southend-on-Sea",
    "ST": "Stoke-on-Trent", "SW": "South West London", "SY": "Shrewsbury", "TA": "Taunton", "TD": "Galashiels",
    "TF": "Telford", "TN": "Tonbridge", "TQ": "Torquay", "TR": "Truro", "TS": "Middlesbrough", "TW": "Twickenham",
    "UB": "Southall", "W": "West London", "WA": "Warrington", "WC": "Central London", "WD": "Watford",
    "WF": "Wakefield", "WN": "Wigan", "WR": "Worcester", "WS": "Walsall", "WV": "Wolverhampton", "YO": "York",
    "ZE": "Shetland",
}
REGIONS = {
    "West Midlands": ["B", "CV", "DY", "WS", "WV", "WR", "TF", "ST", "HR", "SY"],
    "East Midlands": ["DE", "LE", "NG", "NN", "LN"],
    "North West": ["M", "L", "BL", "BB", "CH", "CW", "FY", "LA", "OL", "PR", "SK", "WA", "WN", "CA"],
    "Yorkshire": ["LS", "BD", "HD", "HX", "HG", "HU", "S", "DN", "WF", "YO"],
    "North East": ["NE", "DH", "DL", "SR", "TS"],
    "London": ["E", "EC", "N", "NW", "SE", "SW", "W", "WC", "BR", "CR", "DA", "EN", "HA", "IG", "KT", "RM", "SM", "TW", "UB"],
    "South East": ["BN", "CT", "GU", "ME", "MK", "OX", "PO", "RG", "RH", "SL", "SO", "TN", "HP", "AL", "SG", "WD", "LU"],
    "East of England": ["CB", "CM", "CO", "IP", "NR", "PE", "SS"],
    "South West": ["BA", "BH", "BS", "DT", "EX", "GL", "PL", "SN", "SP", "TA", "TQ", "TR"],
    "Wales": ["CF", "LD", "LL", "NP", "SA"],
    "Scotland": ["AB", "DD", "DG", "EH", "FK", "G", "HS", "IV", "KA", "KW", "KY", "ML", "PA", "PH", "TD", "ZE"],
    "Northern Ireland": ["BT"],
}
_TOWN_TO_AREA = {name.lower(): code for code, name in POSTCODE_AREAS.items() if "London" not in name}
NO_AREA = "Unknown (no postcode)"


def area_of(rec: Dict[str, Any]) -> str:
    """Postcode area code (e.g. 'WS'), or a best guess from the town, or NO_AREA."""
    m = re.match(r"^([A-Z]{1,2})\d", (rec.get("Zip_Code") or "").upper().replace(" ", ""))
    if m and m.group(1) in POSTCODE_AREAS:
        return m.group(1)
    return _TOWN_TO_AREA.get((rec.get("City") or "").strip().lower(), NO_AREA)


def area_label(code: str) -> str:
    return code if code == NO_AREA else f"{code} · {POSTCODE_AREAS.get(code, code)}"


def expand_areas(choices: List[str]) -> Set[str]:
    out: Set[str] = set()
    for c in choices:
        if c.startswith("Region: "):
            out.update(REGIONS.get(c[8:], []))
        else:
            out.add(c)
    return out


# ---- Research memory: leads already enriched, so tomorrow's batch skips them ----
RESEARCH_STORE = SentLog("GITHUB_CRM_RESEARCH_PATH", "crm_researched.json", ".crm_researched.json")
RESEARCH_SKIP_DAYS = 30


def get_research() -> Dict[str, Any]:
    if "research_data" not in st.session_state:
        st.session_state["research_data"] = RESEARCH_STORE.load()
    return st.session_state["research_data"]


def record_research(leads: List[ScrapedLead]) -> None:
    stamp = now_uk().isoformat(timespec="seconds")
    who = get_sender().get("name", "")
    changes = {l.crm_id: {"company": l.company_name, "at": stamp, "by": who, "email": bool(l.emails_found),
                          "sector": l.sector_guess} for l in leads if l.crm_id}
    if not changes:
        return
    try:
        st.session_state["research_data"] = RESEARCH_STORE.apply(changes, f"Lead Revival: {len(changes)} researched")
    except Exception:
        st.session_state.setdefault("research_data", {}).update(changes)


def recently_researched(rid: str) -> Optional[Dict[str, Any]]:
    rec = get_research().get(rid)
    if not rec:
        return None
    try:
        age = now_uk() - datetime.fromisoformat(rec["at"])
    except (KeyError, ValueError):
        return None
    return rec if age.days < RESEARCH_SKIP_DAYS else None


def today_summary() -> str:
    today = now_uk().date().isoformat()
    researched = sum(1 for r in get_research().values() if str(r.get("at", "")).startswith(today))
    emailed = sum(1 for r in get_sent_log().values()
                  if str(r.get("sent_at", "")).startswith(today) and "Emailed" in (r.get("status") or ""))
    called = sum(1 for r in get_call_list().values() if str(r.get("added_at", "")).startswith(today))
    return f"Today, whole team: {researched} researched · {emailed} emailed · {called} added to the call list"


def _qp_list(name: str) -> List[str]:
    raw = st.query_params.get(name, "")
    return [x for x in raw.split("|") if x] if raw else []


def _qp_save(name: str, values: List[str]) -> None:
    joined = "|".join(values)
    if st.query_params.get(name, "") != joined:
        if joined:
            st.query_params[name] = joined
        elif name in st.query_params:
            del st.query_params[name]


with col_left:
    with st.container(key="card-left"):
        section_header("01", "Zoho leads", "Pull leads from your CRM by status, then enrich the gaps.")
        crm_ready = False
        if ZOHO.can_setup:
            render_zoho_setup()
        elif not ZOHO.configured:
            render_html(
                f'<div class="pe-hint">{icon("pointer", 16)}<div>Zoho CRM isn\'t connected yet. Add '
                "<b>ZOHO_CLIENT_ID</b> and <b>ZOHO_CLIENT_SECRET</b> (from your Self Client in api-console.zoho.eu)"
                " to Streamlit Secrets and reboot. A one-off setup box will then appear here.</div></div>"
            )
        else:
            meta_error = load_zoho_meta()
            if meta_error and "invalid_code" in meta_error:
                st.error("The ZOHO_REFRESH_TOKEN in Secrets isn't a working key (it may be the short-lived code"
                         " rather than the permanent key). Get a new one below, then replace that line in Secrets.")
                render_zoho_setup()
            elif meta_error:
                st.error(meta_error)
                if st.button("Try again", key="zoho_retry"):
                    st.session_state.pop("zoho_token", None)
                    st.rerun()
            else:
                crm_ready = True

        if crm_ready:
            statuses = (ZOHO.lead_statuses(st.session_state["zoho_fields"]) or ["Not Contacted"]) + [NO_VALUE]
            remembered = [x for x in _qp_list("status") if x in statuses]
            default_status = remembered or [s for s in statuses if s.lower() == "not contacted"] or statuses[:1]
            if CLEANSE_MODE and not remembered:  # Cleansed leads can be in any open status, or none
                default_status = [s for s in statuses if not any(w in s.lower() for w in ("junk", "lost", "not qualified"))]
            # Keyed widget, set up once: clearing it and picking one status keeps just that status
            if "f_status" not in st.session_state:
                st.session_state["f_status"] = default_status
            else:
                st.session_state["f_status"] = [x for x in st.session_state["f_status"] if x in statuses]
            # Every Lead Source set up in Zoho (read from the field itself, not just the leads loaded so far)
            all_sources = ZOHO.picklist_values(st.session_state["zoho_fields"], "Lead_Source") + [NO_VALUE]
            if "f_load_sources" not in st.session_state:
                st.session_state["f_load_sources"] = [x for x in _qp_list("lsrc") if x in all_sources]
                if CLEANSE_MODE and not st.session_state["f_load_sources"]:  # Their batches, e.g. Ginger and Silverback
                    wanted = {w.lower() for w in CLEANSE_SOURCES}
                    st.session_state["f_load_sources"] = [x for x in all_sources if x.lower() in wanted]
            else:
                st.session_state["f_load_sources"] = [x for x in st.session_state["f_load_sources"] if x in all_sources]
            s_col1, s_col2 = st.columns(2)
            with s_col1:
                chosen_statuses = st.multiselect("Lead Status", statuses, key="f_status",
                                                 help="Which Zoho leads to pull. Start with Not Contacted."
                                                      f" '{NO_VALUE}' means leads with no status set (common after an import).")
            with s_col2:
                chosen_sources = st.multiselect("Lead Source", all_sources, key="f_load_sources", placeholder="All sources",
                                                help="Every Lead Source in your Zoho. Leave empty for all, or pick the"
                                                     f" batches you want to work, e.g. Ginger or Silverback. '{NO_VALUE}'"
                                                     " means leads with no source set.")
            if "f_email_only" not in st.session_state:
                st.session_state["f_email_only"] = CLEANSE_MODE or _qp_list("email") != ["all"]
            email_only = st.toggle("Only leads with an email in Zoho", key="f_email_only",
                                   help="On: loads just the leads that already have an email address, like the MY PA"
                                        " engine, so every batch can be emailed. Off: loads every lead, and enrichment"
                                        " tries to find missing emails on their websites.")
            render_customer_check_box("cust_main")
            load_btn = st.button("Load leads", type="primary", disabled=not chosen_statuses, **FULL_WIDTH)
            _qp_save("email", [] if email_only else ["all"])
            _qp_save("status", chosen_statuses)
            _qp_save("lsrc", chosen_sources)
            if load_btn:
                with st.spinner("Pulling leads from Zoho CRM…"):
                    try:
                        recs = ZOHO.leads(chosen_statuses, st.session_state["zoho_fields"], chosen_sources, email_only,
                                          order_by="Modified_Time" if CLEANSE_MODE else "Created_Time",
                                          extra_fields=[get_tag_settings().get("crm_field") or ""])
                        load_error = None
                    except ZohoError as exc:
                        recs, load_error = [], str(exc)
                if not load_error:
                    with st.spinner("Checking tags (Not Interested and any excluded tags)…"):
                        recs, n_blocked, tag_err = drop_blocked_tags(recs)
                    st.session_state["n_not_interested"] = n_blocked
                    st.session_state["tag_check_error"] = tag_err
                    with st.spinner("Leaving out existing customers (Zoho Accounts and Contacts)…"):
                        recs, n_cust, cust_err = drop_customers(recs)
                    st.session_state["n_customers"] = n_cust
                    st.session_state["customer_check_error"] = cust_err
                if load_error:
                    st.error(load_error)
                else:
                    for r in recs:
                        r["id"] = str(r.get("id"))
                        r["_area"] = area_of(r)
                        r["_sector"] = guess_sector(r.get("Company") or "", r.get("Industry") or "", r.get("Description") or "")
                    st.session_state["crm_leads"] = recs
                    st.session_state["crm_statuses_loaded"] = list(chosen_statuses) + (
                        [f"source: {', '.join(chosen_sources)}"] if chosen_sources else []) + (
                        ["with an email"] if email_only else [])
                    st.session_state["search_version"] = st.session_state.get("search_version", 0) + 1
                    st.session_state["stat_searches"] += 1
                    st.session_state["stat_firms"] = len(recs)
                    st.session_state.pop("research_data", None)  # Pick up colleagues' work
                    if not recs:
                        st.warning("No leads in Zoho with that status" + (" and source" if chosen_sources else "")
                                   + (" that have an email. Turn off 'Only leads with an email in Zoho' to load"
                                      " the rest." if email_only else "."))
                    elif len(recs) >= ZOHO_MAX_LEADS:
                        st.info(f"Showing the newest {ZOHO_MAX_LEADS:,} leads.")

            recs_all = st.session_state.get("crm_leads") or []
            if recs_all:
                n_email = sum(1 for r in recs_all if (r.get("Email") or "").strip())
                n_opt = sum(1 for r in recs_all if r.get("Email_Opt_Out"))
                n_known = sum(1 for r in recs_all if r["_sector"] != "General Business")
                render_html(
                    '<div class="pe-stats" style="margin-top:6px">'
                    f'<div class="pe-stat"><div class="v">{len(recs_all):,}</div><div class="l">Leads</div></div>'
                    f'<div class="pe-stat"><div class="v">{len(recs_all) - n_email:,}</div><div class="l">No email</div></div>'
                    f'<div class="pe-stat"><div class="v">{n_known:,}</div><div class="l">Sector known</div></div>'
                    "</div>"
                )
                _n_ni = st.session_state.get("n_not_interested") or 0
                st.caption(("🚫 " + f"{n_opt} opted out of email · " if n_opt else "")
                           + (f"⛔ {_n_ni:,} left out by tag ("
                              + ", ".join(st.session_state.get("blocked_tag_names") or ["Not Interested"]) + ") · " if _n_ni else "") + today_summary())
                if st.session_state.get("tag_check_error"):
                    st.error("⚠️ Couldn't check Zoho tags, so leads tagged Not Interested may be included. Load the"
                             " leads again before sending. (" + str(st.session_state["tag_check_error"]) + ")")
                _n_cu = st.session_state.get("n_customers") or 0
                if _n_cu:
                    _ex = st.session_state.get("customer_examples") or []
                    st.caption(f"🤝 {_n_cu:,} left out as existing customers, e.g. "
                               + "; ".join(f"{c} ({w})" for c, w in _ex[:3]))
                _cerr = st.session_state.get("customer_check_error")
                if _cerr and get_tag_settings().get("skip_customers", True):
                    if "permission" in _cerr.lower() or "scope" in _cerr.lower():
                        st.warning("⚠️ Couldn't check for existing customers yet: Zoho needs a one-off extra"
                                   " permission to read Accounts and Contacts. Generate a new code with the scope"
                                   " below, connect, replace ZOHO_REFRESH_TOKEN in Secrets and reboot. Until then,"
                                   " customers who are also leads may be included.")
                        with st.expander("Upgrade Zoho permissions", expanded=False):
                            render_zoho_setup("zoho_setup_cust")
                    else:
                        st.warning("⚠️ Couldn't fully check for existing customers, so some may be included."
                                   f" Load the leads again before sending. ({_cerr})")
            render_excluded_tags_box()
            render_log_repair()
        if crm_ready and not CLEANSE_MODE:
            render_find_new_firms(st.session_state.get("crm_leads") or [], ch_api_key)

    recs_all = st.session_state.get("crm_leads") or []
    if recs_all:
        with st.container(key="card-select"):
            log_now = get_sent_log()
            calls_now = get_call_list()
            queued = st.session_state.get("queue", {})
            section_header(
                "02", "Pick today's leads",
                f"{len(recs_all):,} {'lead' if len(recs_all) == 1 else 'leads'} · "
                + ", ".join(st.session_state.get("crm_statuses_loaded", []))
                + " · narrow by area and sector, then enrich the next batch",
            )
            for kind, msg in st.session_state.pop("enrich_flash", []):
                (st.success if kind == "success" else st.warning)(msg + (" See Review & send below." if kind == "success" else ""))

            # --- Area + sector (remembered in the page link, so a bookmark reopens the same patch) ---
            area_counts: Dict[str, int] = {}
            for r in recs_all:
                area_counts[r["_area"]] = area_counts.get(r["_area"], 0) + 1
            region_opts = [f"Region: {rg}" for rg, codes in REGIONS.items()
                           if any(area_counts.get(c) for c in codes)]
            area_opts = region_opts + sorted([a for a in area_counts if a != NO_AREA], key=lambda a: -area_counts[a]) \
                + ([NO_AREA] if NO_AREA in area_counts else [])

            def _area_fmt(opt: str) -> str:
                if opt.startswith("Region: "):
                    n = sum(area_counts.get(c, 0) for c in REGIONS[opt[8:]])
                    return f"🗺 {opt[8:]} ({n:,})"
                return f"{area_label(opt)} ({area_counts.get(opt, 0):,})"

            sector_counts: Dict[str, int] = {}
            for r in recs_all:
                sector_counts[r["_sector"]] = sector_counts.get(r["_sector"], 0) + 1
            sector_opts = sorted(sector_counts, key=lambda x: (x == "General Business", -sector_counts[x]))
            for _k, _opts in (("f_areas", area_opts), ("f_sectors", sector_opts)):
                if _k in st.session_state:  # Drop choices that no longer exist after a reload
                    st.session_state[_k] = [x for x in st.session_state[_k] if x in _opts]
            if "f_areas" not in st.session_state:
                st.session_state["f_areas"] = [a for a in _qp_list("areas") if a in area_opts]
            if "f_sectors" not in st.session_state:
                st.session_state["f_sectors"] = [x for x in _qp_list("sectors") if x in sector_opts]
            a1, a2 = st.columns([1.3, 1])
            with a1:
                st.multiselect("Area", area_opts, key="f_areas", format_func=_area_fmt, placeholder="Anywhere",
                               help="Postcode areas (or whole regions) from each lead's postcode. Leads without a"
                                    " postcode are placed by town where possible.")
            with a2:
                st.multiselect("Likely sector", sector_opts, key="f_sectors", placeholder="All sectors",
                               format_func=lambda x: f"{'Unknown / general' if x == 'General Business' else x} ({sector_counts[x]:,})",
                               help="A first guess from the company name and Zoho industry. Enrichment checks it"
                                    " against Companies House, Google Maps and the website before pitching.")
            _qp_save("areas", st.session_state["f_areas"])
            _qp_save("sectors", st.session_state["f_sectors"])

            f1, f2, f3 = columns([1.4, 1.2, 1])
            with f1:
                q = st.text_input("Search", placeholder="Company, contact or town").strip().lower()
            with f2:
                sources = sorted({r.get("Lead_Source") or "—" for r in recs_all})
                src = st.multiselect("Lead source", sources, placeholder="All sources")
            with f3:
                order = st.selectbox("Order", [ORDER_UPDATED, "Newest first", "Oldest first"],
                                     index=0 if CLEANSE_MODE else 1, key="f_order",
                                     help="Which end of the list today's batch comes from.")
            g3, g4 = st.columns(2)
            with g4:
                _gap_now = campaign_gap_days()

                def _save_gap() -> None:
                    save_tag_setting("campaign_gap_days", int(st.session_state["f_campaign_gap"]))
                    st.session_state.pop("all_sends_cache", None)
                st.session_state.setdefault("f_campaign_gap", _gap_now)
                st.selectbox("Gap between campaigns", CAMPAIGN_GAP_OPTIONS, key="f_campaign_gap", on_change=_save_gap,
                             format_func=lambda d: "Off: allow back-to-back campaigns" if d == 0 else f"{d} days",
                             help="A lead emailed by any campaign in this app isn't emailed by a different campaign until"
                                  " this many days have passed. Shared with everyone using the app.")
            g5, g6 = st.columns(2)
            with g5:
                def _save_daily() -> None:
                    save_tag_setting("send_daily_cap", int(st.session_state["f_send_daily"]))
                st.session_state.setdefault("f_send_daily", daily_send_cap())
                st.selectbox("Daily email limit (all campaigns)", SEND_DAILY_OPTIONS, key="f_send_daily",
                             on_change=_save_daily, format_func=lambda n: f"{n:,} a day",
                             help="The most this app sends via Zoho in a day, across every campaign and everyone"
                                  " using it. Zoho's own limit is 3,000 a day, shared with the other apps, so keeping"
                                  " to about 1,500 leaves room for everything else. Shared with everyone.")
            with g6:
                def _save_batch() -> None:
                    save_tag_setting("send_batch_cap", int(st.session_state["f_send_batch"]))
                st.session_state.setdefault("f_send_batch", send_batch_cap())
                st.selectbox("Most emails per send", SEND_BATCH_OPTIONS, key="f_send_batch", on_change=_save_batch,
                             format_func=lambda n: f"{n:,} at a time",
                             help="Each click of Send goes out in a batch of up to this many. Steady batches are"
                                  " kinder to the sending domain's reputation. Shared with everyone.")
            sends_all = all_campaign_sends()
            with g3:
                other_mode = st.selectbox(
                    f"Already emailed by {OTHER_APP}", ["Leave out", "Include", "Only these"],
                    key="f_other_app" if campaign_key() == "telecoms" else f"f_other_app_{campaign_key()}",
                    index=0 if campaign_key() == "telecoms" else 1,
                    help=f"Leads already emailed by the {OTHER_APP} app (from its log and Zoho). Leave out stops a lead"
                         f" getting both emails. Pick Only these to come back to them later; {OTHER_APP} sets them to"
                         " Attempted to Contact, so add that status above and load again.")
            other_sent = other_app_contacted()
            g1, g2 = st.columns(2)
            with g1:
                hide_done = st.toggle("Hide already-worked leads", value=True,
                                      help=f"Hides leads already emailed, on the call list, or enriched in the last {RESEARCH_SKIP_DAYS}"
                                           " days (by anyone), so each day starts where the last one finished.")
            with g2:
                gaps_only = st.toggle("Only leads with gaps", value=False,
                                      help="Hide leads that already have an email, phone, website and name in Zoho.")
            nursery_only = False
            if campaign_key() == "nursery":
                nursery_only = st.toggle("Only nurseries & childcare", value=True, key="f_nursery_only",
                                         help="Leads whose company name, industry or description mentions a nursery,"
                                              " pre-school, childcare, day care, Montessori, early years and similar.")
                st.caption(f"🧸 {sum(1 for r in recs_all if is_nursery_lead(r)):,} of the loaded leads look like"
                           " nurseries or childcare.")
            match_only = False
            if campaign().get("crm_match"):
                _fm = st.session_state.get("zoho_fields") or {}
                _opts = [""] + sorted(_fm)
                _cur = get_tag_settings().get("crm_field") or ""

                def _save_crm_field() -> None:
                    save_tag_setting("crm_field", st.session_state.get("f_crm_field") or "")
                st.session_state.setdefault("f_crm_field", _cur if _cur in _opts else "")
                st.selectbox("Zoho field that holds the lead's CRM", _opts, key="f_crm_field", on_change=_save_crm_field,
                             format_func=lambda f: f or "(search all the lead's fields)",
                             help="Pick the field your bought-in data puts the CRM in, then click Load leads again."
                                  " Shared with everyone using the app.")
            _cw = [w for w in (campaign().get("lead_words") or []) if str(w).strip()] if campaign().get("custom") else []
            _csec = campaign().get("ch_sector") if campaign().get("custom") else None

            def _cmatch(r: Dict[str, Any]) -> bool:
                return (bool(_csec) and r.get("_sector") == _csec) or lead_matches_words(r, _cw)
            if _cw or _csec:
                match_only = st.toggle("Only matching leads", value=True, key=f"f_match_{campaign_key()}",
                                       help="Leads whose company name, industry or description mentions: " + ", ".join(_cw))
                st.caption(f"🎯 {sum(1 for r in recs_all if _cmatch(r)):,} of the loaded leads match"
                           + (f" ({_csec}" + ("; " if _cw else ")") if _csec else ": ")
                           + ", ".join(_cw[:8]) + ("…" if len(_cw) > 8 else "") + (")" if _csec and _cw else ""))
            cctv_only, cctv_sent = False, {}
            if campaign_key() == "broadband":
                cctv_only = st.toggle("Only leads sent the CCTV notice", value=False, key="f_cctv_only",
                                      help="Send the broadband offer as a follow-up to leads that had the 📹 CCTV"
                                           " security notice (or the combined email isn't counted).")
                if cctv_only:
                    cctv_sent = cctv_notice_sent()
                    st.caption(f"📹 {len(cctv_sent):,} {'lead has' if len(cctv_sent) == 1 else 'leads have'} had the CCTV notice.")

            wanted_areas = expand_areas(st.session_state["f_areas"])
            wanted_sectors = set(st.session_state["f_sectors"])

            def _done(r: Dict[str, Any]) -> bool:
                if recent_other_campaign(r["id"], sends_all):
                    return True  # Another campaign emailed them recently
                if is_security():  # Earlier pitches don't count: only this notice, or a firm 'no' on the call list
                    return r["id"] in log_now or (calls_now.get(r["id"]) or {}).get("status") in CALL_DONE[1:]
                return r["id"] in log_now or r["id"] in calls_now or bool(recently_researched(r["id"]))

            recs = [
                r for r in recs_all
                if (not wanted_areas or r["_area"] in wanted_areas)
                and (not wanted_sectors or r["_sector"] in wanted_sectors)
                and (not q or q in " ".join(str(r.get(k) or "") for k in ("Company", "First_Name", "Last_Name", "City", "Email", "Zip_Code")).lower())
                and (not src or (r.get("Lead_Source") or "—") in src)
                and (not gaps_only or lead_gaps(r))
                and (not hide_done or not _done(r))
                and (other_mode == "Include" or ((r["id"] in other_sent) == (other_mode == "Only these")))
                and (not cctv_only or r["id"] in cctv_sent)
                and (not nursery_only or is_nursery_lead(r))
                and (not match_only or _cmatch(r))
            ]
            if order == ORDER_UPDATED:  # e.g. leads where someone has just added an email in Zoho
                recs.sort(key=lambda r: r.get("Modified_Time") or "", reverse=True)
            else:
                recs.sort(key=lambda r: r.get("Created_Time") or "", reverse=(order == "Newest first"))

            def _status_label(r: Dict[str, Any]) -> str:
                if r["id"] in log_now:
                    return sent_label(log_now[r["id"]])
                _ro = recent_other_campaign(r["id"], sends_all)
                if _ro:
                    return f"⏸ {_ro[0]} {_ro[1].strftime('%d %b').lstrip('0')}"
                if r["id"] in calls_now:
                    return "📞 Call list"
                rr = recently_researched(r["id"])
                if rr:
                    try:
                        return "🔎 " + datetime.fromisoformat(rr["at"]).strftime("%d %b").lstrip("0")
                    except ValueError:
                        return "🔎 Researched"
                if r["id"] in other_sent:
                    return f"{OTHER_ICON} {OTHER_APP} " + (other_sent[r["id"]] or "emailed")
                return "🚫 Opted out" if r.get("Email_Opt_Out") else ""

            n_other_hidden = sum(1 for r in recs_all if r["id"] in other_sent) if other_mode == "Leave out" else 0
            if n_other_hidden:
                st.caption(f"{OTHER_ICON} {n_other_hidden:,} loaded {'lead has' if n_other_hidden == 1 else 'leads have'}"
                           f" already been emailed by {OTHER_APP}, so {'it is' if n_other_hidden == 1 else 'they are'}"
                           f" left out. Change 'Already emailed by {OTHER_APP}' to see them.")
            if not recs and other_mode == "Only these":
                st.caption(f"{OTHER_APP} moves the leads it emails to Attempted to Contact. Add that status at the top"
                           " and click Load leads to see them here.")
            if not recs:
                st.caption("No leads match these filters." + (" Everything here has already been worked. Turn off"
                           " 'Hide already-worked leads' to see them." if hide_done else ""))
            else:
                df = pd.DataFrame([{
                    "Company": r.get("Company") or _full_name(r),
                    "Contact": _full_name(r) if (r.get("First_Name") or "").strip() else "",
                    "Area": "" if r["_area"] == NO_AREA else area_label(r["_area"]),
                    "Sector": "" if r["_sector"] == "General Business" else r["_sector"],
                    "Gaps": ", ".join(lead_gaps(r)) or "—",
                    "Contacted": _status_label(r),
                    "Email": r.get("Email") or "",
                    "Phone": r.get("Phone") or r.get("Mobile") or "",
                    "Source": r.get("Lead_Source") or "",
                    "Created": pd.to_datetime(r.get("Created_Time"), errors="coerce", utc=True),
                    "Updated": pd.to_datetime(r.get("Modified_Time"), errors="coerce", utc=True),
                    "Zoho": ZOHO.record_url(r["id"]),
                } for r in recs])
                df["Created"] = pd.to_datetime(df["Created"], errors="coerce", utc=True).dt.tz_localize(None)
                df["Updated"] = pd.to_datetime(df["Updated"], errors="coerce", utc=True).dt.tz_convert("Europe/London").dt.tz_localize(None)
                filt_sig = abs(hash((q, tuple(src), gaps_only, hide_done, order, tuple(sorted(wanted_areas)),
                                     tuple(sorted(wanted_sectors))))) % 10**6
                table_event = render_crm_table(df, key=f"crm_table_{st.session_state.get('search_version', 0)}_{filt_sig}")
                sel_idx = [i for i in (table_event.selection.rows if table_event else []) if i < len(recs)]
                selected = [recs[i] for i in sel_idx]
                st.session_state["selected_rows_data"] = selected

                p1, p2 = columns([2, 1])
                with p1:
                    pitch_choice = st.selectbox(
                        "Pitch as", [AUTO_SECTOR] + list(VERTICAL_PRESETS.keys()),
                        help="Auto checks each lead's name and Zoho industry, then Companies House, Google Maps"
                             " and its website to pick the sector pitch. Unclear ones get the general business pitch."
                             " You can change it per lead afterwards.",
                    )
                with p2:
                    batch_size = st.selectbox("Batch size", [10, 15, 20, 25], index=3,
                                              help="25 a day keeps Google Maps inside the free daily cap.")

                def sector_for(rec: Dict[str, Any]) -> Tuple[str, bool]:
                    if pitch_choice != AUTO_SECTOR:
                        return pitch_choice, False
                    return rec.get("_sector") or guess_sector(rec.get("Company") or "", rec.get("Industry") or ""), True

                batch_to_run: List[Dict[str, Any]] = []
                website_override = ""
                if not selected:
                    fresh = [r for r in recs if not _done(r) and r["id"] not in queued]
                    n_next = min(len(fresh), batch_size)
                    render_html(
                        f'<div class="pe-hint">{icon("pointer", 16)}'
                        f"{len(fresh):,} fresh {'lead' if len(fresh) == 1 else 'leads'} in this view. Enrich the next"
                        f" {n_next} in one go, or tick specific leads.</div>"
                    )
                    if st.button(f"⚡ Enrich the next {n_next} leads", type="primary", disabled=not fresh, **FULL_WIDTH,
                                 help="Finds contacts for the next batch in the order shown, then sorts them into"
                                      " Ready to email / No email below. Tomorrow's batch carries on from here."):
                        batch_to_run = fresh[:batch_size]
                    _with_email = [r for r in fresh if has_zoho_email(r)]
                    _n_quick = min(len(_with_email), send_batch_cap())
                    if st.button(f"📬 Queue the next {_n_quick:,} with an email in Zoho (no enrichment)",
                                 disabled=not _with_email, **FULL_WIDTH, key="quick_queue_next",
                                 help="For big sends: skips the website and Companies House lookups and uses the email"
                                      " already on each Zoho lead, so a whole batch is ready to send in seconds."
                                      f" {len(_with_email):,} fresh leads in this view have one."):
                        queue_without_enrichment(_with_email[:_n_quick], sector_for)
                else:
                    n_sel = len(selected)
                    first_name = selected[0].get("Company") or _full_name(selected[0])
                    names = ", ".join(esc(r.get("Company") or _full_name(r)) for r in selected[:3])
                    more = f" + {n_sel - 3} more" if n_sel > 3 else ""
                    meta = (esc(" · ".join(x for x in [_full_name(selected[0]), selected[0].get("City") or "",
                                                        selected[0].get("Lead_Status") or ""] if x))
                            if n_sel == 1 else f"{names}{more}")
                    render_html(
                        f'<div class="pe-selected"><div><div class="n">'
                        f'{esc(first_name) if n_sel == 1 else f"{n_sel} leads selected"}</div>'
                        f'<div class="m">{meta}</div></div>{chip(f"{n_sel} selected", "accent")}</div>'
                    )
                    worked = [r for r in selected if _done(r)]
                    if worked:
                        st.caption(f"⚠️ {len(worked)} of these already worked: "
                                   + ", ".join((r.get("Company") or _full_name(r)) for r in worked[:4])
                                   + ("…" if len(worked) > 4 else ""))
                    if n_sel > MAX_BATCH:
                        st.warning(f"Batches are capped at {MAX_BATCH} leads. Only the first {MAX_BATCH} will be enriched.")
                    if n_sel == 1:
                        e_col1, e_col2 = columns([1.6, 1])
                        with e_col1:
                            website_override = st.text_input(
                                "Website (optional)",
                                placeholder=selected[0].get("Website") or "Leave blank to auto-discover",
                            )
                        with e_col2:
                            if st.button("Enrich & build dossier", type="primary", **FULL_WIDTH):
                                batch_to_run = selected[:1]
                    else:
                        if st.button(f"Enrich {min(n_sel, MAX_BATCH)} leads & add to review", type="primary", **FULL_WIDTH):
                            batch_to_run = selected[:MAX_BATCH]
                        _sel_email = [r for r in selected if has_zoho_email(r)][:send_batch_cap()]
                        if st.button(f"📬 Queue {len(_sel_email):,} with an email in Zoho (no enrichment)",
                                     disabled=not _sel_email, **FULL_WIDTH, key="quick_queue_sel",
                                     help="Uses the email already on each Zoho lead, with no website lookups."):
                            queue_without_enrichment(_sel_email, sector_for)

                if batch_to_run:
                    run_crm_enrichment(
                        batch_to_run, sector_for,
                        manual_websites={batch_to_run[0]["id"]: website_override} if website_override else None,
                    )


# ---------------- Right: Dossier ----------------
queue: Dict[str, Dict[str, Any]] = st.session_state.setdefault("queue", {})
queue_order: List[str] = [cn for cn in st.session_state.setdefault("queue_order", []) if cn in queue]

with col_right:
    with st.container(key="card-right"):
        if not queue:
            render_html(
                f'<div class="pe-empty"><div style="color:var(--accent);display:inline-block;'
                f'padding:18px;border-radius:20px;background:var(--accent-soft);border:1px solid rgba(124,131,255,.3)">'
                f'{icon("target", 40, 1.6)}</div>'
                '<div class="t">Your dossier will appear here</div>'
                '<div class="s">Every enriched firm gets a contact card, verified channels,'
                ' a sector integration pitch and a one-page PDF.</div>'
                "<ol><li>Load your Zoho leads</li><li>Tick one or more leads</li>"
                "<li>Hit <b>&nbsp;Enrich</b></li></ol></div>"
            )
        else:
            log_now = get_sent_log()
            if st.session_state.get("current_cn") not in queue:
                st.session_state["current_cn"] = queue_order[0]
            if len(queue_order) > 1:
                if st.session_state.get("current_cn_select") not in queue:
                    st.session_state["current_cn_select"] = st.session_state["current_cn"]
                st.selectbox(
                    f"Viewing firm ({len(queue_order)} in queue)",
                    options=queue_order,
                    key="current_cn_select",
                    format_func=lambda c: ("✓ " if c in log_now else "") + lead_display_name(queue[c]["lead"]),
                )
                st.session_state["current_cn"] = st.session_state["current_cn_select"]
            cn = st.session_state["current_cn"]
            item = queue[cn]
            lead: ScrapedLead = item["lead"]
            current_vert_name = item["vertical"]
            vert_cfg = VERTICAL_PRESETS[current_vert_name]
            contact_name, contact_role = infer_contact_name_and_role(lead, current_vert_name)
            primary_email = pick_primary_email(lead, contact_name)
            is_sent = cn in log_now

            section_header("03", "Lead dossier", "Review, tailor the pitch and send.")

            # Firm header
            meta = [chip(lead.crm_status or "Zoho lead")]
            if lead.crm_source:
                meta.append(chip(lead.crm_source, "muted"))
            if lead.company_number:
                meta.append(chip(f"Co. #{lead.company_number}", "muted"))
            if lead.email_opt_out:
                meta.append(chip("Opted out of email", "risk"))
            meta.append(confidence_chip(lead.website_confidence if lead.website_url else None))
            if is_sent:
                meta.append(chip(f"Sent {sent_label(log_now[cn])[2:]}", "good"))
            blurb = (
                f'<div class="blurb">“{esc(lead.site_meta_description[:220])}'
                f'{"…" if len(lead.site_meta_description) > 220 else ""}”</div>'
                if lead.site_meta_description else ""
            )
            render_html(
                f'<div class="pe-firm"><div><div class="name">{esc(lead.company_name)}</div>'
                f'<div class="meta">{"".join(meta)}</div>{blurb}</div></div>'
            )
            z1, z2 = columns([1.7, 1])
            with z1:
                sectors = list(VERTICAL_PRESETS.keys())
                new_vert = st.selectbox(
                    "Pitch as", sectors, index=sectors.index(current_vert_name) if current_vert_name in sectors else 0,
                    key=f"pitch_as_{cn}", help="Which sector pitch and PDF this lead gets.",
                )
                if new_vert != current_vert_name:
                    item["vertical"] = new_vert
                    item["sig"] = None
                    bump_queue_editor()
                    st.rerun()
            with z2:
                if lead.crm_id:
                    st.link_button("Open in Zoho ↗", ZOHO.record_url(lead.crm_id), **FULL_WIDTH)
            found_new = zoho_updates(lead, item)
            if found_new:
                render_html(
                    '<div class="pe-panel"><div class="h">New info for Zoho</div><div class="pe-chips">'
                    + "".join(chip(f"{k}: {v}", "good") for k, v in found_new.items())
                    + '</div><div style="font-size:.78rem;color:var(--muted);margin-top:8px">'
                    "Zoho has these fields blank. They're included in the Zoho update file under Review &amp; send.</div></div>"
                )
            if lead.email_opt_out:
                st.error("This lead has opted out of email in Zoho, so it won't be offered for emailing. You can still call them.")

            if not lead.website_url and getattr(lead, "contact_email", None):
                pass  # A person has confirmed the contact, so the missing website no longer matters
            elif not lead.website_url:
                st.warning(
                    "Couldn't confidently find this firm's website. Tick just this lead on the left,"
                    " paste its website and re-run to pull contacts."
                )
            elif lead.website_confidence == "Low":
                st.warning(
                    "Weak website match. Check it's the right firm before sending, or tick just this"
                    " lead on the left, paste the correct website and re-run."
                )

            reg = register_link(current_vert_name, lead.company_name)
            if reg:
                st.link_button(f"🔎 Check on the {reg[0]} ↗", reg[1],
                               help="Official register: confirms the firm and often lists its website, phone and manager.")

            tab1, tab2 = st.tabs(["Overview", "Pitch & send"])

            with tab1:
                # Contact + channels
                email_rows = "".join(
                    f'<div class="pe-row">{icon("mail", 15)}<a class="trunc" title="{esc(e)}" href="mailto:{esc(e)}">{esc(e)}</a>'
                    + ('<span class="tag" title="Used in the email &amp; PDF">★ Primary</span>' if e == primary_email else "")
                    + "</div>"
                    for e in lead.emails_found[:5]
                ) or '<div class="pe-none">No emails found</div>'
                phone_rows = "".join(
                    f'<div class="pe-row">{icon("phone", 15)}'
                    f'<a href="tel:{esc(p.replace(" ", ""))}">{esc(p)}</a>'
                    + ('<span class="tag">Main</span>' if i == 0 else "")
                    + "</div>"
                    for i, p in enumerate(lead.phones_found[:4])
                ) or '<div class="pe-none">No phone numbers found</div>'
                site_row = (
                    f'<div class="pe-row">{icon("globe", 15)}<a href="{esc(lead.website_url)}" target="_blank">'
                    f'{esc(lead.website_url.replace("https://", "").replace("http://", ""))}</a></div>'
                    if lead.website_url else ""
                )
                addr_row = (
                    f'<div class="pe-row">{icon("pin", 15)}<span>{esc(lead.registered_address)}</span>'
                    '<span class="tag">Reg. office</span></div>'
                    if lead.registered_address else ""
                )
                li_row = (
                    f'<div class="pe-row"><span class="li-mini">in</span><a class="trunc" href="{esc(lead.linkedin_url)}" target="_blank">'
                    'LinkedIn profile</a></div>' if getattr(lead, "linkedin_url", None) else ""
                )
                render_html(
                    '<div class="pe-panel"><div class="h">Decision-maker</div>'
                    f'<div class="pe-contact"><div class="pe-avatar">{esc(initials(contact_name))}</div>'
                    f'<div><div class="n">{esc(contact_name)}</div><div class="r">{esc(contact_role)}</div></div></div>'
                    f'<div style="margin-top:12px">{site_row}{addr_row}{li_row}</div></div>'
                    '<div class="pe-panel"><div class="h">Channels</div><div class="pe-cols">'
                    f'<div>{email_rows}</div><div>{phone_rows}</div></div></div>'
                )

                # ---- LinkedIn: a person looks, then brings the right contact back ----
                with st.container(key="card-linkedin"):
                    have = bool(getattr(lead, "contact_name", None))
                    render_html(
                        '<div class="li-head"><span class="li-badge">in</span><div><div class="t">'
                        + ("Contact confirmed" if have else "Find the right person on LinkedIn")
                        + '</div><div class="s">'
                        + (f"{esc(lead.contact_name)}{' · ' + esc(lead.contact_role) if lead.contact_role else ''}"
                           f"{' · updated by ' + esc(get_contacts().get(cn, {}).get('updated_by')) if get_contacts().get(cn, {}).get('updated_by') else ''}"
                           if have else "Search in your own LinkedIn, then paste who you find below. The email and PDF update instantly.")
                        + "</div></div></div>"
                    )
                    lk1, lk2 = st.columns(2)
                    with lk1:
                        st.link_button("🔎  Find people on LinkedIn", linkedin_people_url(lead), **FULL_WIDTH,
                                       help="Opens LinkedIn in a new tab, searching for the director at this firm")
                    with lk2:
                        st.link_button("🏢  Company page", linkedin_company_url(lead), **FULL_WIDTH)
                    with st.form(key=f"li_form_{cn}", border=False):
                        a1, a2 = st.columns(2)
                        with a1:
                            f_name = st.text_input("Contact name", value=getattr(lead, "contact_name", None) or "",
                                                   placeholder="e.g. Sarah Jones")
                        with a2:
                            f_role = st.text_input("Job title", value=getattr(lead, "contact_role", None) or "",
                                                   placeholder="e.g. Practice Manager")
                        a3, a4 = st.columns(2)
                        with a3:
                            f_li = st.text_input("LinkedIn profile link", value=getattr(lead, "linkedin_url", None) or "",
                                                 placeholder="https://www.linkedin.com/in/…")
                        with a4:
                            hint = suggest_email(getattr(lead, "contact_name", None) or "", lead)
                            f_email = st.text_input("Business email (if known)", value=getattr(lead, "contact_email", None) or "",
                                                    placeholder=f"Likely: {hint}" if hint else "name@firm.co.uk")
                        saved = st.form_submit_button("Save contact", type="primary", **FULL_WIDTH)
                    if hint and not getattr(lead, "contact_email", None):
                        st.caption(f"💡 Their website uses addresses like this, so **{hint}** is likely, but unverified."
                                   " Only use it if you're comfortable it's right.")
                    elif getattr(lead, "contact_name", None) is None:
                        st.caption("Tip: type the name and save first. If their website shows how emails are formed,"
                                   " a likely address will be suggested.")
                    if saved:
                        err = save_contact(cn, f_name, f_role, f_li, f_email)
                        if err:
                            st.error(err)
                        else:
                            st.session_state["li_flash"] = "Contact saved" + (
                                ". This firm is now in Ready to email." if f_email.strip() else ".")
                            st.rerun()
                    if st.session_state.get("li_flash"):
                        st.success(st.session_state.pop("li_flash"))

                # Officers + integration hook
                officer_rows = "".join(
                    f'<div class="pe-officer"><span><span class="who">{esc(display_officer_name(o.name))}</span>'
                    f' <span style="color:var(--muted)">· {esc(o.role)}</span></span>'
                    f'<span class="since">since {esc((o.appointed_on or "N/A")[:4])}</span></div>'
                    for o in lead.officers[:6]
                ) or '<div class="pe-none">No active officers returned</div>'
                hook_items = "".join(f"<li>{esc(b)}</li>" for b in vert_cfg["pitch_bullets"])
                render_html(
                    f'<div class="pe-hook"><div class="h">Integration hook</div>'
                    f'<div class="t">{esc(vert_cfg["primary_hook"])}</div><ul>{hook_items}</ul></div>'
                    f'<div class="pe-panel"><div class="h">Registered officers ({len(lead.officers)})</div>{officer_rows}</div>'
                )

                if lead.website_reasons or lead.discovery_notes or lead.other_emails or lead.pages_checked:
                    with st.expander("How this was found"):
                        if lead.website_reasons:
                            st.markdown("**Website match:** " + "; ".join(lead.website_reasons))
                        for note in lead.discovery_notes:
                            st.markdown(f"- {note}")
                        if lead.other_emails:
                            st.markdown(
                                "**Third-party emails ignored** (agencies, regulators, portals): "
                                + ", ".join(f"`{e}`" for e in lead.other_emails)
                            )
                        if lead.pages_checked:
                            st.markdown("**Pages checked:** " + " · ".join(lead.pages_checked))

            with tab2:
                o1, o2 = st.columns(2)
                with o1:
                    st.session_state["opt_attach"] = st.toggle(
                        "Attach sector overview", value=st.session_state["opt_attach"], key="w_opt_attach",
                        help="Adds a line to the email and attaches the branded PDF to drafts.")
                with o2:
                    if not is_security():  # The security campaigns have their own fixed wording
                        st.session_state["opt_switch"] = st.toggle(
                            "Mention Jan 2027 switch-off", value=st.session_state["opt_switch"], key="w_opt_switch")
                st.session_state["opt_branded"] = st.toggle(
                    "Branded email design", value=st.session_state["opt_branded"], key="w_opt_branded",
                    help="On: SY Communications header, feature tiles, switch-off callout and a demo button."
                         " Off: a plain, personal-looking email. Applies to drafts and Zoho sends.")
                attach_overview = st.session_state["opt_attach"]

                ensure_draft(item)
                # Push this firm's saved draft into the editor when switching firms or after a rebuild
                widget_sig = (cn, item["sig"], item.get("to_ver", 0))
                if st.session_state.get("email_widget_sig") != widget_sig:
                    st.session_state["email_to"] = item["to"]
                    st.session_state["email_subject"] = item["subject"]
                    st.session_state["email_body"] = item["body"]
                    st.session_state["email_widget_sig"] = widget_sig

                email_to = st.text_input("To", key="email_to", placeholder="name@firm.co.uk", disabled=lead.email_opt_out)
                if lead.email_opt_out:
                    email_to = ""
                email_subject = st.text_input("Subject", key="email_subject")
                edited_pitch = st.text_area("Email body", key="email_body", height=380)
                if email_to != item["to"]:
                    bump_queue_editor()  # Keep the review table in step with the To box
                item.update(to=email_to, subject=email_subject, body=edited_pitch)
                if lead.emails_found and len(lead.emails_found) > 1:
                    st.caption("Other addresses found: " + ", ".join(e for e in lead.emails_found if e != email_to))
                with st.expander("👀  Preview the email as they'll see it"):
                    components.html(_email_body_html(edited_pitch, email_subject), height=820, scrolling=True)

                mailto_url = build_mailto(email_to, email_subject, edited_pitch)
                friendly = draft_filename_part(lead.company_name)
                sector_slug = re.sub(r"[^A-Za-z0-9]+", "_", SECTOR_COPY.get(current_vert_name, {}).get("sector_plural", "sector")).strip("_")

                overview_name = campaign_pdf_name(lead.company_name, current_vert_name)
                overview_bytes = campaign_overview_pdf(lead, current_vert_name) if attach_overview else None
                eml_bytes = build_eml_draft(
                    email_to, email_subject, edited_pitch,
                    attachments=[(overview_name, overview_bytes)] if overview_bytes else None,
                )
                st.download_button(
                    label=("📎  Email draft with PDF attached" if attach_overview else "📎  Email draft (.eml)"),
                    data=eml_bytes,
                    file_name=f"Email_to_{friendly}.eml",
                    mime="message/rfc822",
                    type="primary",
                    help="Downloads a ready-to-send draft. Click the downloaded file to open it in Outlook with the PDF attached.",
                    **FULL_WIDTH,
                )
                st.caption(
                    "Click the downloaded file to open it in Outlook as a new draft with the PDF attached,"
                    " then check it and hit Send. (Apple Mail: open it, then Message → Send Again.)"
                )
                b1, b2, b3 = st.columns(3)
                with b1:
                    st.link_button("✉️ Email only", mailto_url, **FULL_WIDTH,
                                   help="Opens your email app with the text filled in (no attachment). Handy for Gmail.")
                with b2:
                    if overview_bytes:
                        st.download_button(
                            label="⬇ Overview PDF",
                            data=overview_bytes,
                            file_name=overview_name,
                            mime="application/pdf",
                            **FULL_WIDTH,
                        )
                with b3:
                    st.download_button(
                        label="⬇ Lead dossier",
                        data=bytes(create_pdf_dossier(
                            lead=lead,
                            vertical_name=current_vert_name,
                            pitch_text=edited_pitch,
                            target_crms=vert_cfg["crms"],
                        )),
                        file_name=f"dossier_{friendly.lower()}.pdf",
                        mime="application/pdf",
                        **FULL_WIDTH,
                    )

                # Send this one lead through Zoho (uses the From/Status chosen under Review & send)
                if lead.crm_id and not lead.email_opt_out and not is_sent:
                    zs_sender, zs_status, _ = zoho_send_choice()
                    try:
                        zpop = st.popover("🚀  Send this email via Zoho", key=f"zs1_{cn}_{st.session_state.get('sent_log_ver', 0)}",
                                          disabled=not email_to, **FULL_WIDTH)
                    except TypeError:
                        zpop = st.popover("🚀  Send this email via Zoho", disabled=not email_to, **FULL_WIDTH)
                    with zpop:
                        if not zs_sender:
                            st.caption("Set up sending under Review & send first (Send via Zoho).")
                        else:
                            st.markdown(f"Send to **{esc(email_to)}** from **{esc(zs_sender['email'])}**?")
                            st.caption("Logged on the Zoho lead, with a note"
                                       + (f"; Lead Status becomes {zs_status}." if zs_status else "."))
                            if st.button("Yes, send it now", type="primary", key=f"zs1_go_{cn}", **FULL_WIDTH):
                                push_to_zoho([cn], zs_sender, zs_status, False, origin="dossier")
                                st.rerun()
                show_zoho_push_result("dossier")

                # Sent tick: saved to the permanent log, so it's there next time anyone opens the app
                sent_now = st.checkbox(
                    "✅  Handled: tick once this email has gone",
                    value=is_sent,
                    key=f"sent_chk_{cn}_{st.session_state.get('sent_log_ver', 0)}",
                    help="Saved permanently, and shows as Contacted in future searches.",
                )
                if sent_now != is_sent:
                    record_sent({cn: sent_record(item) if sent_now else None})
                    st.rerun()
                if is_sent:
                    rec = log_now[cn]
                    who = f" by {rec['sent_by']}" if rec.get("sent_by") else ""
                    st.caption(f"Marked sent{who} on {sent_label(rec)[2:]} to {rec.get('to') or 'unknown address'}.")

                tips = []
                if len(mailto_url) > 1900:
                    tips.append("This email is long, so the 'Email only' button may cut it short in some apps. The draft file isn't affected.")
                if not email_to:
                    tips.append("No email address found. Add one in the To box first.")
                for tip in tips:
                    st.caption("💡 " + tip)

                if st.toggle("Show copy-ready email", value=False, key="opt_copy"):
                    st.caption("Use the copy icon at the top-right of each box.")
                    st.code(email_subject, language=None)
                    st.code(edited_pitch, language=None)


# ---------------- Review queue (full width) ----------------
def _data_editor(df: pd.DataFrame, **kwargs):
    try:
        return st.data_editor(df, width="stretch", **kwargs)
    except Exception:
        return st.data_editor(df, use_container_width=True, **kwargs)


def _website_label(lead: ScrapedLead) -> str:
    return (lead.website_confidence or "Not found") if lead.website_url else "Not found"


def _mark_handled_popover(ids: List[str], label_noun: str, key: str) -> None:
    pop_kwargs = dict(disabled=not ids, **FULL_WIDTH)
    label = f"✅  Mark {len(ids)} as handled"
    try:  # A fresh key after each save closes the pop-up
        pop = st.popover(label, key=f"{key}_{st.session_state.get('sent_log_ver', 0)}", **pop_kwargs)
    except TypeError:
        pop = st.popover(label, **pop_kwargs)
    with pop:
        st.markdown(f"Mark **{len(ids)} selected {label_noun}** as handled?")
        st.caption("They'll show as contacted in future searches. You can untick any of them afterwards.")
        if st.button("Yes, mark as handled", type="primary", key=f"{key}_confirm", **FULL_WIDTH):
            record_sent({c: sent_record(queue[c]) for c in ids})
            st.rerun()


def _apply_editor(edited: pd.DataFrame, log_now: Dict[str, Any]) -> None:
    """Writes table edits back to the queue (selection, email, website, handled tick)."""
    sent_changes: Dict[str, Optional[Dict[str, Any]]] = {}
    moved = False
    for _, row in edited.iterrows():
        c = row["cn"]
        if c not in queue:
            continue
        if "Select" in row:
            queue[c]["include"] = bool(row["Select"])
        if "Contact" in row:
            shown = infer_contact_name_and_role(queue[c]["lead"], queue[c]["vertical"])[0]
            new_name = str(row["Contact"] or "").strip()
            if new_name and new_name != shown:
                save_contact(c, name=new_name)
                moved = True
        if "Email" in row:
            new_to = str(row["Email"] or "").strip()
            if new_to and queue[c]["lead"].email_opt_out:
                st.session_state["table_error"] = (f"{lead_display_name(queue[c]['lead'])} has opted out of email in Zoho,"
                                                   " so it can't be emailed. Call them instead.")
                bump_queue_editor()
                st.rerun()
            if new_to != queue[c]["to"]:
                if bool(new_to) != bool(queue[c]["to"]):
                    moved = True  # Firm changes group: redraw straight away
                if new_to:
                    err = save_contact(c, email=new_to)  # Saved permanently, like LinkedIn finds
                    if err:
                        st.session_state["table_error"] = err
                        moved = True
                        continue
                moved = moved or (bool(new_to) != bool(queue[c]["to"]))
                queue[c]["to"] = new_to
                queue[c]["to_ver"] = queue[c].get("to_ver", 0) + 1
        if "Website" in row:
            queue[c]["website_input"] = str(row["Website"] or "").strip()
        if bool(row["Handled"]) != (c in log_now):
            sent_changes[c] = sent_record(queue[c]) if row["Handled"] else None
    if sent_changes:
        record_sent(sent_changes)
        st.rerun()
    if moved:  # An email was added/removed, so the firm changes group
        bump_queue_editor()
        st.rerun()



def render_zoho_send_panel(ready_sel: List[str], log_now: Dict[str, Any]) -> None:
    """Send the selected Ready-to-email leads through Zoho CRM, logged on each lead."""
    with st.container(key="card-zoho-send"):
        render_html(
            '<div style="display:flex;align-items:center;gap:10px;margin:4px 0 2px 0">'
            f'<span style="font-weight:700;color:var(--text)">🚀 Send via Zoho</span>{chip("Logged on each lead", "accent")}</div>'
            '<div style="font-size:.8rem;color:var(--muted);margin-bottom:6px">Sends each email from Zoho CRM with its PDF,'
            " fills blank fields, adds a note and moves the Lead Status on.</div>"
        )
        senders, err = zoho_senders()
        if err:
            if "permission" in err.lower() or "scope" in err.lower():
                st.info("Sending needs extra Zoho permissions (a one-off). Generate a new code with the scope below"
                        " and connect again, then replace ZOHO_REFRESH_TOKEN in Secrets and reboot.")
                with st.expander("Upgrade Zoho permissions", expanded=False):
                    render_zoho_setup("zoho_setup_send")
            else:
                st.error(err)
                if st.button("Try again", key="zs_retry"):
                    st.session_state.pop("zoho_from", None)
                    st.rerun()
            return
        if not senders:
            st.warning("Zoho didn't return any address to send from. Check your email settings in Zoho CRM.")
            return
        statuses = ZOHO.lead_statuses(st.session_state.get("zoho_fields") or {})
        status_opts = ([ZS_DEFAULT_STATUS] if any(s.lower() == "attempted to contact" for s in statuses) else []) \
            + [s for s in statuses if s.lower() != "attempted to contact"] + [ZS_NO_CHANGE]
        if CLEANSE_MODE and not cleanse_sender(senders):
            st.error(f"Zoho won't send from {CLEANSE_FROM} yet, so nothing can be sent. Sam needs to add it in Zoho CRM:"
                     " Setup → Channels → Email → Organization Emails → Add, then click the link in the verification"
                     " email that arrives in that inbox.")
            return
        c1, c2 = st.columns(2)
        with c1:
            if CLEANSE_MODE:
                st.caption(f"✉️ Sending from **{esc(CLEANSE_FROM)}**")
            else:
                st.selectbox("Send from", list(range(len(senders))), key="zs_from",
                             format_func=lambda i: f"{senders[i].get('user_name') or ''} <{senders[i]['email']}>".strip()
                             + (" · org address" if senders[i].get("type") == "org_email" else ""),
                             help="Addresses your Zoho account can send from. Replies come back to this address.")
        with c2:
            st.selectbox("Then set Lead Status to", status_opts, key="zs_status")
        st.toggle("Prepare only: update Zoho and add the pitch as a note, but don't send", key="zs_prepare",
                  help="For when someone wants to check the pitch in Zoho first.")
        prepare_only = bool(st.session_state.get("zs_prepare"))
        if is_security():  # The security campaigns only ever send their own email, never a survey
            _what = {"cctv": "📹 CCTV security notice (with the one-page summary PDF)",
                     "broadband": "🌐 Second broadband offer (with the one-page offer PDF)",
                     "nursery": "🧸 Nursery CCTV offer (with the one-page summary PDF)",
                     "combo": "🛡 CCTV notice + broadband offer (with the two-page summary PDF)"}.get(campaign_key(), f"{campaign()['label']} (with the one-page summary PDF)")
            render_html('<div style="font-size:.76rem;font-weight:600;color:var(--muted);text-transform:uppercase;'
                        'letter-spacing:.06em;margin:4px 0 4px 0">Email to send</div>'
                        f'<div style="font-size:.9rem;color:var(--text);margin-bottom:8px">{_what}</div>')
            survey, survey_intro = False, False
        else:
            st.radio("Email to send", [SURVEY_KIND_PITCH, SURVEY_KIND_INTRO, SURVEY_KIND_FORM], key="zs_kind",
                     horizontal=True, disabled=prepare_only,
                     help="The survey is a short form (sites, users, handsets, numbers) that fills in the lead in Zoho."
                          " Intro + survey: a short introduction with the overview PDF and the form, in one email.")
            survey = st.session_state.get("zs_kind") in (SURVEY_KIND_FORM, SURVEY_KIND_INTRO) and not prepare_only
            survey_intro = st.session_state.get("zs_kind") == SURVEY_KIND_INTRO
        if survey and not survey_form_url():
            st.warning("The survey form link isn't set up yet: add SURVEY_FORM_URL to this app's Secrets.")
            return
        ids = [c for c in ready_sel if not queue[c]["lead"].email_opt_out]
        sent_today, left, _lim_msg = send_allowance(log_now, len(ids))
        if not prepare_only and _lim_msg:
            st.warning(_lim_msg)
            ids = ids[:left]
        label = (f"📝  Prepare {len(ids)} in Zoho" if prepare_only
                 else f"📋  Send the survey to {len(ids)} via Zoho" if survey
                 else f"🚀  Send {len(ids)} {'email' if len(ids) == 1 else 'emails'} via Zoho")
        pop_kwargs = dict(disabled=not ids, **FULL_WIDTH)
        try:
            pop = st.popover(label, key=f"zs_pop_{st.session_state.get('sent_log_ver', 0)}", **pop_kwargs)
        except TypeError:
            pop = st.popover(label, **pop_kwargs)
        with pop:
            sender, status, _ = zoho_send_choice()
            if BRAND_OVERRIDE and sender and BRAND_OVERRIDE.get("domain", "") not in str(sender.get("email", "")).lower():
                st.warning(f"This campaign is from {BRAND_OVERRIDE['company']}, so send it from a"
                           f" {BRAND_OVERRIDE['domain']} address (e.g. {BRAND_OVERRIDE['email']}). If it isn't in the"
                           " Send from list, add it as a verified From address in Zoho first.")
            if prepare_only:
                st.markdown(f"Update **{len(ids)} leads** in Zoho and add each pitch as a note? Nothing is emailed.")
            else:
                st.markdown(f"Send **{len(ids)} {'survey forms' if survey else 'emails'}** now from"
                            f" **{esc(sender['email']) if sender else '?'}**?")
                st.caption("Keep this page open until it finishes. This can't be undone. Each email is logged on its Zoho lead"
                           + (f", and the Lead Status becomes {status}." if status else "."))
            if st.button("Yes, prepare them" if prepare_only else "Yes, send them now", type="primary",
                         key="zs_confirm", **FULL_WIDTH):
                push_to_zoho(ids, sender, status, prepare_only, survey=survey, intro=survey_intro)
                st.rerun()
        st.caption(send_count_caption(sent_today))


def _group_title(emoji: str, title: str, count: int, tone: str) -> None:
    render_html(
        f'<div style="display:flex;align-items:center;gap:10px;margin:18px 0 8px 0">'
        f'<span style="font-size:1.05rem">{emoji}</span>'
        f'<span style="font-weight:700;color:var(--text)">{esc(title)}</span>{chip(str(count), tone)}</div>'
    )


if queue:
    with st.container(key="card-queue"):
        log_now = get_sent_log()
        for c in queue_order:
            ensure_draft(queue[c])
        _sends_q = all_campaign_sends()
        held = {c: recent_other_campaign(queue[c]["lead"].crm_id or c, _sends_q) for c in queue_order if c not in log_now}
        held = {c: v for c, v in held.items() if v}
        ready_all = [c for c in queue_order if c not in log_now and c not in held and queue[c]["to"]]
        noemail_all = [c for c in queue_order if c not in log_now and c not in held and not queue[c]["to"]]
        handled_all = [c for c in queue_order if c in log_now]
        ver = st.session_state.get("queue_editor_ver", 0)
        stamp = now_uk().strftime("%Y-%m-%d_%H%M")

        section_header(
            "04", "Review & send",
            f"{len(queue_order)} enriched · {len(ready_all)} ready to email · {len(noemail_all)} no email found"
            f" · {len(handled_all)} handled" + (f" · {len(held)} held back" if held else ""),
        )
        if held:
            _gap = campaign_gap_days()
            with st.expander(f"⏸ {len(held)} held back: emailed by another campaign in the last {_gap} days"):
                st.caption("They won't be emailed by this campaign until the gap has passed. Change the gap under"
                           " 'Gap between campaigns' in Pick today's leads.")
                st.dataframe(pd.DataFrame([{
                    "Firm": lead_display_name(queue[c]["lead"]), "Emailed by": v[0],
                    "When": v[1].strftime("%d %b %Y"),
                    "Free from": (v[1] + timedelta(days=_gap)).strftime("%d %b %Y"),
                } for c, v in held.items()]), hide_index=True, **FULL_WIDTH)

        # ===== 1. Ready to email =====
        _group_title("✉️", "Ready to email", len(ready_all), "good")
        show_zoho_push_result()
        if not ready_all:
            st.caption("No firms with an email address yet. Check the No email found list below.")
        else:
            st.caption("These firms have an email address. Untick any you don't want, fix addresses inline, then export.")
            rdf = pd.DataFrame([{
                "cn": c,
                "Select": bool(queue[c]["include"]),
                "Handled": False,
                "Firm": lead_display_name(queue[c]["lead"]),
                "Contact": infer_contact_name_and_role(queue[c]["lead"], queue[c]["vertical"])[0],
                "Email": queue[c]["to"],
                "Phone": (queue[c]["lead"].phones_found or [""])[0],
                "LinkedIn": getattr(queue[c]["lead"], "linkedin_url", None) or linkedin_people_url(queue[c]["lead"]),
                "Website match": _website_label(queue[c]["lead"]),
            } for c in ready_all])
            edited = _data_editor(
                rdf, hide_index=True, num_rows="fixed", key=f"q_ready_{ver}",
                height=min(38 + 35 * len(rdf), 390),
                column_order=["Select", "Handled", "Firm", "Contact", "Email", "LinkedIn", "Phone", "Website match"],
                disabled=["Firm", "Phone", "LinkedIn", "Website match"],
                column_config={
                    "Select": st.column_config.CheckboxColumn("Select", width="small"),
                    "Handled": st.column_config.CheckboxColumn("Handled ✓", width="small", help="Tick once emailed. Saved permanently."),
                    "Firm": st.column_config.TextColumn("Firm", width="medium"),
                    "Contact": st.column_config.TextColumn("Contact ✎", width="small", help="Type the right first name or full name. Saved permanently."),
                    "Email": st.column_config.TextColumn("Email ✎", width="medium", help="Clear it to move the firm to No email found"),
                    "LinkedIn": st.column_config.LinkColumn("LinkedIn", width="small", display_text="Find ↗"),
                    "Phone": st.column_config.TextColumn("Phone", width="small"),
                    "Website match": st.column_config.TextColumn("Website", width="small"),
                },
            )
            _apply_editor(edited, log_now)
            ready_sel = [c for c in ready_all if queue[c]["include"]]
            r1, r2 = st.columns([1.4, 1])
            with r1:
                if ready_sel:
                    zip_bytes, n_written, _ = build_drafts_zip([queue[c] for c in ready_sel], st.session_state["opt_attach"])
                    st.download_button(
                        f"📦  Download {n_written} email {'draft' if n_written == 1 else 'drafts'} (.zip)",
                        data=zip_bytes,
                        file_name=f"Lead_Revival_drafts_{stamp}.zip",
                        mime="application/zip", type="primary",
                        help="One ready-to-send Outlook draft per selected firm, each with its PDF attached.",
                        **FULL_WIDTH,
                    )
                else:
                    st.button("📦  Select firms to export", disabled=True, **FULL_WIDTH)
            with r2:
                _mark_handled_popover(ready_sel, "firms", "pop_ready")
            render_zoho_send_panel(ready_sel, log_now)

        # ===== 2. No email found =====
        _group_title("📞", "No email found", len(noemail_all), "warn")
        if not noemail_all:
            st.caption("Every enriched firm has an email address.")
        else:
            st.caption(
                "Click **Find ↗** to look the firm up on LinkedIn, then type the right contact and business email"
                " straight into the row: the firm moves up to Ready to email with a personalised draft. Or send them"
                " to the shared call list, or paste their real website and hit Retry."
            )
            if st.session_state.get("table_error"):
                st.error(st.session_state.pop("table_error"))
            calls_now = get_call_list()
            ndf = pd.DataFrame([{
                "cn": c,
                "Select": bool(queue[c]["include"]),
                "Handled": False,
                "Firm": lead_display_name(queue[c]["lead"]),
                "Contact": infer_contact_name_and_role(queue[c]["lead"], queue[c]["vertical"])[0],
                "Phone": (queue[c]["lead"].phones_found or [""])[0],
                "LinkedIn": getattr(queue[c]["lead"], "linkedin_url", None) or linkedin_people_url(queue[c]["lead"]),
                "Email": "",
                "Website": queue[c].get("website_input") or (queue[c]["lead"].website_url or ""),
                "Why": ("🚫 Opted out of email" if queue[c]["lead"].email_opt_out
                        else "📞 In call list" if c in calls_now else "No website" if not queue[c]["lead"].website_url
                        else "No email on site"),
            } for c in noemail_all])
            edited = _data_editor(
                ndf, hide_index=True, num_rows="fixed", key=f"q_noemail_{ver}",
                height=min(38 + 35 * len(ndf), 390),
                column_order=["Select", "Handled", "Firm", "LinkedIn", "Contact", "Email", "Phone", "Website", "Why"],
                disabled=["Firm", "Phone", "LinkedIn", "Why"],
                column_config={
                    "Select": st.column_config.CheckboxColumn("Select", width="small"),
                    "Handled": st.column_config.CheckboxColumn("Handled ✓", width="small", help="Tick once called or dealt with."),
                    "Firm": st.column_config.TextColumn("Firm", width="medium"),
                    "LinkedIn": st.column_config.LinkColumn("LinkedIn", width="small", display_text="Find ↗",
                                                            help="Opens a LinkedIn search for this firm's director in a new tab"),
                    "Contact": st.column_config.TextColumn("Contact ✎", width="small", help="Type the name you found. Saved permanently."),
                    "Phone": st.column_config.TextColumn("Phone", width="small"),
                    "Email": st.column_config.TextColumn("Add email ✎", width="medium", help="Type an address to move this firm to Ready to email"),
                    "Website": st.column_config.TextColumn("Website (editable)", width="medium", help="Paste the right website, then Retry"),
                    "Why": st.column_config.TextColumn("Why", width="small"),
                },
            )
            _apply_editor(edited, log_now)
            noemail_sel = [c for c in noemail_all if queue[c]["include"]]
            retry_ids = [
                c for c in noemail_sel
                if queue[c].get("website_input") and domain_of(queue[c]["website_input"]) != domain_of(queue[c]["lead"].website_url or "")
            ]
            to_call = [c for c in noemail_sel if c not in calls_now and queue[c]["lead"].phones_found]
            no_phone = [c for c in noemail_sel if c not in calls_now and not queue[c]["lead"].phones_found]
            if st.button(
                f"📞  Add {len(to_call)} to the call list" if to_call else "📞  Nothing new to add to the call list",
                type="primary", disabled=not to_call, key="add_to_calls", **FULL_WIDTH,
                help="Saves the selected firms (contact, phone and verified website) to the shared call list page.",
            ):
                save_calls({c: call_record_from_item(queue[c]) for c in to_call}, f"{len(to_call)} added")
                for c in to_call:
                    queue[c]["include"] = False
                bump_queue_editor()
                st.session_state["calls_flash"] = f"{len(to_call)} firms added to the call list."
                st.rerun()
            if st.session_state.get("calls_flash"):
                st.success(st.session_state.pop("calls_flash") + " Open **Call list** in the sidebar to start calling.")
            if no_phone:
                st.caption(f"💡 {len(no_phone)} selected {'firm has' if len(no_phone) == 1 else 'firms have'} no phone number,"
                           " so can't go on the call list. Paste their website and hit Retry to look again.")
            n1, n2, n3 = st.columns(3)
            with n1:
                if st.button(f"🔁  Retry {len(retry_ids)} with new website", disabled=not retry_ids, **FULL_WIDTH,
                             help="Re-scrapes the selected firms whose website you've changed."):
                    run_crm_enrichment(
                        [dict(queue[c]["lead"].crm_original or {}, id=queue[c]["lead"].crm_id) for c in retry_ids],
                        lambda rec, _v={c: queue[c]["vertical"] for c in retry_ids}: (_v.get(str(rec.get("id")), "General Business"), False),
                        manual_websites={c: queue[c]["website_input"] for c in retry_ids},
                    )
                    st.rerun()
            with n2:
                st.download_button(
                    f"📋  Call list: {len(noemail_sel)} (.csv)",
                    data=build_lead_list_csv([queue[c] for c in noemail_sel], log_now),
                    file_name=f"Lead_Revival_call_list_{stamp}.csv",
                    mime="text/csv", disabled=not noemail_sel,
                    help="Selected firms with phone numbers, directors and websites. Opens in Excel.",
                    **FULL_WIDTH,
                )
            with n3:
                _mark_handled_popover(noemail_sel, "firms", "pop_noemail")

        # ===== 3. Handled =====
        if handled_all:
            with st.expander(f"✓ Handled ({len(handled_all)})"):
                hdf = pd.DataFrame([{
                    "cn": c,
                    "Handled": True,
                    "Status": f"{log_now[c].get('status') or 'Emailed'} {sent_label(log_now[c])[2:]}",
                    "Firm": lead_display_name(queue[c]["lead"]),
                    "Sent to": log_now[c].get("to") or "",
                    "By": log_now[c].get("sent_by") or "",
                } for c in handled_all])
                edited = _data_editor(
                    hdf, hide_index=True, num_rows="fixed", key=f"q_handled_{ver}",
                    column_order=["Handled", "Status", "Firm", "Sent to", "By"],
                    disabled=["Status", "Firm", "Sent to", "By"],
                    column_config={"Handled": st.column_config.CheckboxColumn("Handled ✓", width="small", help="Untick to move it back")},
                )
                _apply_editor(edited, log_now)

        # ===== Footer =====
        st.write("")
        zoho_csv, n_zoho = build_zoho_update_csv([queue[c] for c in queue_order])
        f1, f3, f2 = st.columns([1.2, 1.2, 0.7])
        with f1:
            st.download_button(
                f"📋  Full lead list: {len(queue_order)} leads (.csv)",
                data=build_lead_list_csv([queue[c] for c in queue_order], log_now),
                file_name=f"Lead_Revival_lead_list_{stamp}.csv",
                mime="text/csv", **FULL_WIDTH,
            )
        with f3:
            st.download_button(
                f"🔄  Zoho update file: {n_zoho} {'lead' if n_zoho == 1 else 'leads'} (.csv)",
                data=zoho_csv, file_name=f"Zoho_lead_updates_{stamp}.csv", mime="text/csv",
                disabled=not n_zoho, **FULL_WIDTH,
                help="Only fields that are blank in Zoho. In Zoho: Leads → Import → From file, choose"
                     " 'Update existing leads only', match on Record Id, and leave 'don't update empty values' ticked.",
            )
        with f2:
            if st.button("Clear queue", **FULL_WIDTH, help="Empty the review queue (handled ticks are kept)."):
                st.session_state["queue"] = {}
                st.session_state["queue_order"] = []
                bump_queue_editor()
                st.rerun()


# ---------------- Late-rendered pieces (reflect this run's state) ----------------
if queue:
    active_step = 4
elif st.session_state.get("selected_rows_data"):
    active_step = 3
elif st.session_state.get("crm_leads"):
    active_step = 2
else:
    active_step = 1
render_html(hero_html(active_step), target=hero_slot)
render_html(
    '<div class="pe-stats">'
    f'<div class="pe-stat"><div class="v">{st.session_state["stat_firms"]}</div><div class="l">Leads</div></div>'
    f'<div class="pe-stat"><div class="v">{len(queue)}</div><div class="l">Enriched</div></div>'
    f'<div class="pe-stat"><div class="v">{len(get_sent_log())}</div><div class="l">Handled</div></div>'
    "</div>",
    target=sidebar_stats_slot,
)
