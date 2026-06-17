from __future__ import annotations

import hashlib
import math
import os
import random
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Job Agent · Lyndsey",
    page_icon="🦄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Sailor Moon · Unicorn · Mermaid theme ──────────────────────────────
st.markdown("""
<style>
#MainMenu, footer, header { visibility: hidden; }

/* ── title: hot pink → violet → aqua (transformation sequence) */
.unicorn-title {
    background: linear-gradient(135deg,
        #f472b6 0%, #c084fc 35%, #818cf8 60%, #22d3ee 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 1.7rem;
    font-weight: 800;
    letter-spacing: -0.3px;
}

/* ── quote card: iridescent bubble */
.manifestation-card {
    background: linear-gradient(135deg,
        rgba(232,121,176,0.12) 0%,
        rgba(192,132,252,0.12) 40%,
        rgba(34,211,238,0.10) 100%);
    border: 1px solid rgba(232,121,176,0.28);
    border-radius: 16px;
    padding: 0.9rem 1.5rem;
    margin-bottom: 0.4rem;
    text-align: center;
    position: relative;
}
.manifestation-quote {
    color: #e8d8f8;
    font-size: 0.94rem;
    font-style: italic;
    line-height: 1.65;
}
.manifestation-icon { font-size: 1.15rem; margin-right: 0.45rem; }

/* ── active nav button: pink → violet */
div[data-testid="stButton"] button[kind="primary"] {
    background: linear-gradient(135deg, #be185d, #7c3aed) !important;
    border: none !important;
    box-shadow: 0 0 14px rgba(232,121,176,0.22) !important;
    color: #fce7f3 !important;
    font-weight: 600 !important;
}
div[data-testid="stButton"] button[kind="primary"]:hover {
    box-shadow: 0 0 20px rgba(232,121,176,0.32) !important;
}

/* ── secondary nav: lilac outline */
div[data-testid="stButton"] button[kind="secondary"] {
    border-color: rgba(192,132,252,0.35) !important;
    color: #c084fc !important;
    background: transparent !important;
}
div[data-testid="stButton"] button[kind="secondary"]:hover {
    background: rgba(192,132,252,0.09) !important;
    border-color: rgba(192,132,252,0.6) !important;
    color: #dda8fc !important;
}

/* ── link buttons: mermaid aqua */
div[data-testid="stLinkButton"] a {
    border-color: rgba(34,211,238,0.35) !important;
    color: #67e8f9 !important;
    background: transparent !important;
}
div[data-testid="stLinkButton"] a:hover {
    background: rgba(34,211,238,0.09) !important;
    border-color: rgba(34,211,238,0.6) !important;
}

/* ── cards: dark navy, pink border shimmer */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: rgba(232,121,176,0.20) !important;
    border-radius: 14px !important;
    background: rgba(10,12,32,0.97) !important;
}

/* ── metric values: pink */
div[data-testid="stMetricValue"] {
    font-size: 1.9rem;
    font-weight: 800;
    color: #f0abcf !important;
}
div[data-testid="stMetricLabel"] { font-size: 0.77rem; color: #7060a0; }

/* ── tabs: lavender selected */
div[data-testid="stTabs"] button[data-baseweb="tab"] {
    color: #7060a0 !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
    color: #c084fc !important;
    border-bottom-color: #c084fc !important;
}

/* ── inputs: deep navy, pink border */
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stNumberInput"] input {
    background: #080920 !important;
    border-color: rgba(192,132,252,0.28) !important;
    color: #ede9fe !important;
}
div[data-testid="stMultiSelect"] > div {
    background: #080920 !important;
    border-color: rgba(192,132,252,0.28) !important;
}

/* ── slider: pink thumb */
div[data-testid="stSlider"] div[data-baseweb="slider"] div[role="slider"] {
    background: #e879b0 !important;
}

/* ── progress: pink → violet */
div[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #be185d, #7c3aed) !important;
}

/* ── divider */
hr { border-color: rgba(192,132,252,0.18) !important; }

/* ── alerts */
div[data-testid="stAlert"] { border-radius: 11px !important; }

/* ── expander */
details summary { color: #b07adc !important; }
</style>
""", unsafe_allow_html=True)

# ── Manifestation quotes ───────────────────────────────────────────────
_QUOTES = [
    ("The right role is already moving toward you.", "🌙"),
    ("You don't chase opportunities — you become magnetic to them.", "🦄"),
    ("Every wave you send out returns as an offer letter.", "🧜‍♀️"),
    ("In the name of the moon, you will get this job.", "🌙"),
    ("You are exactly what they've been searching for.", "✨"),
    ("The ocean of opportunity is deep, and you know how to swim.", "🌊"),
    ("Aligned doors open before you even reach for the handle.", "🦄"),
    ("Rejection is redirection — something better is already en route.", "🌸"),
    ("Your dream role exists. You are closing the distance right now.", "💫"),
    ("Abundance flows to those who believe they deserve it. You do.", "🌙"),
    ("You bring something rare to every room — and every Zoom call.", "✨"),
    ("The universe is conspiring to place you exactly where you belong.", "🌊"),
    ("Your skills are not common. The company that gets you is lucky.", "🧜‍♀️"),
    ("This is your season. Watch the yeses arrive.", "🌸"),
    ("Trust the current. It knows where it's carrying you.", "🌊"),
    ("Everything you've built has been preparing you for this moment.", "💫"),
    ("Your next chapter is already written. You are turning the page.", "🌙"),
    ("The best opportunities are drawn to clarity and calm — you have both.", "🦄"),
    ("You are not waiting to be chosen. You are choosing yourself daily.", "✨"),
    ("Pearl forms under pressure. So does your breakthrough.", "🧜‍♀️"),
    ("Even the tide answers to the moon. So will the right recruiter.", "🌙"),
    ("Your energy precedes your resume. It's already working.", "💫"),
    ("One aligned yes is worth a thousand misaligned maybes.", "🌸"),
    ("You are the main character in this story. And it ends well.", "🦄"),
]

_q_icon, _q_text = random.choice(_QUOTES)

# ── Constants ─────────────────────────────────────────────────────────

INDUSTRIES = [
    "EdTech", "FinTech", "HealthTech", "AI / ML", "Developer Tools",
    "B2C SaaS", "Cybersecurity", "LegalTech", "HRTech", "PropTech",
    "InsurTech", "CleanTech",
]

FOLLOWUP_DAYS_DEFAULT = 3

STATUS_ICON = {
    "new": "🆕", "reviewed": "👀", "draft_generated": "📝",
    "applied": "✉️", "interview": "🎉", "offer": "🏆", "rejected": "✗",
}
STATUS_LABEL = {
    "new": "New", "reviewed": "Reviewed", "draft_generated": "Draft Ready",
    "applied": "Sent / Applied", "interview": "Interview",
    "offer": "Offer 🏆", "rejected": "Rejected",
}

# ── Helpers ───────────────────────────────────────────────────────────

def _sal_ok(v) -> bool:
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def fmt_salary(lo, hi) -> str:
    def k(v) -> str:
        return f"${int(v / 1000)}K" if v >= 1000 else f"${int(v)}"
    if _sal_ok(lo) and _sal_ok(hi):
        return f"{k(lo)} – {k(hi)}"
    if _sal_ok(lo):
        return f"{k(lo)}+"
    if _sal_ok(hi):
        return f"up to {k(hi)}"
    return ""


def score_badge(s: int) -> str:
    if s >= 75:  # teal/seafoam — mermaid strong match
        bg, fg = "rgba(34,211,238,0.14)", "#67e8f9"
    elif s >= 60:  # violet — unicorn good match
        bg, fg = "rgba(192,132,252,0.16)", "#c084fc"
    else:  # pink — needs work
        bg, fg = "rgba(232,121,176,0.14)", "#f0abcf"
    return (
        f'<span style="background:{bg};color:{fg};padding:3px 12px;'
        f'border-radius:20px;font-weight:600;font-size:0.82rem;'
        f'border:1px solid {fg}55">{s}/100</span>'
    )


def urgency_badge(days: int) -> str:
    if days >= 7:
        return (f'<span style="background:rgba(244,63,94,0.16);color:#fb7185;padding:2px 10px;'
                f'border-radius:20px;font-size:0.78rem;border:1px solid rgba(251,113,133,0.35)">✦ {days}d overdue</span>')
    elif days >= 3:
        return (f'<span style="background:rgba(251,191,36,0.13);color:#fcd34d;padding:2px 10px;'
                f'border-radius:20px;font-size:0.78rem;border:1px solid rgba(252,211,77,0.32)">✦ {days}d — follow up</span>')
    else:
        return (f'<span style="background:rgba(34,211,238,0.12);color:#67e8f9;padding:2px 10px;'
                f'border-radius:20px;font-size:0.78rem;border:1px solid rgba(103,232,249,0.30)">✦ {days}d</span>')


def _db_to_df() -> pd.DataFrame:
    from db.database import get_all_listings, init_db
    init_db()
    rows = []
    for l in get_all_listings():
        rows.append({
            "id": l.id,
            "Score": l.score or 0,
            "Title": l.title or "",
            "Company": l.company or "",
            "Location": l.location or "Remote",
            "Remote": bool(l.is_remote),
            "Posted": str(l.date_posted) if l.date_posted else "",
            "Status": l.status or "new",
            "Draft": bool(l.draft_path),
            "draft_path": l.draft_path or "",
            "URL": l.job_url or "",
            "min_salary": l.min_salary,
            "max_salary": l.max_salary,
            "updated_at": l.updated_at,
            "notes": l.notes or "",
        })
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).sort_values("Score", ascending=False).reset_index(drop=True)


@st.cache_data(ttl=10)
def get_df() -> pd.DataFrame:
    return _db_to_df()


def update_status(job_id: str, status_val: str) -> None:
    from agent.models import ApplicationStatus
    from db.database import update_listing_status
    update_listing_status(job_id, ApplicationStatus(status_val))
    get_df.clear()


def save_notes(job_id: str, notes: str) -> None:
    from db.database import update_listing_notes
    update_listing_notes(job_id, notes)
    get_df.clear()


def db_listing_to_model(db_l):
    from agent.models import JobListing
    return JobListing(
        id=db_l.id, site=db_l.site or "", job_url=db_l.job_url,
        title=db_l.title, company=db_l.company, location=db_l.location,
        is_remote=db_l.is_remote, description=db_l.description,
        date_posted=db_l.date_posted, job_type=db_l.job_type,
        min_salary=db_l.min_salary, max_salary=db_l.max_salary,
        scraped_at=db_l.scraped_at or datetime.utcnow(),
    )


def generate_draft_for(job_id: str) -> str:
    from agent.llm_client import LLMClient
    from agent.models import ApplicationStatus
    from config.loader import load_profile
    from db.database import get_listing_by_id, update_listing_status
    profile = load_profile()
    db_l = get_listing_by_id(job_id)
    listing = db_listing_to_model(db_l)
    llm = LLMClient()
    path = llm.generate_draft(listing, profile)
    update_listing_status(job_id, ApplicationStatus.DRAFT_GENERATED, draft_path=path)
    get_df.clear()
    return path


def generate_followup_messages(company: str, title: str, days_ago: int, profile) -> dict:
    """Returns dict with 'email', 'linkedin', 'subject' keys."""
    from agent.llm_client import LLMClient
    llm = LLMClient()
    prompt = f"""Write two versions of a professional follow-up for a job application.

Applicant: {profile.personal.name}
Role: {title} at {company}
Days since applying: {days_ago}

Return EXACTLY this format with these section headers and nothing else:

SUBJECT: [one-line email subject]

EMAIL:
[4-5 sentence email body. Warm, specific, not templated. Reference the role. Ask about next steps. Sign off as {profile.personal.name}. Start with "Hi there,"]

LINKEDIN:
[2-3 sentences max. Concise InMail or connection request note. Under 300 chars. Very warm, human tone. No sign-off needed.]
"""
    raw = llm._call(prompt, max_tokens=600)
    result = {"subject": f"Following up — {title} application", "email": raw, "linkedin": ""}
    try:
        if "SUBJECT:" in raw:
            result["subject"] = raw.split("SUBJECT:")[1].split("\n")[0].strip()
        if "EMAIL:" in raw:
            email_part = raw.split("EMAIL:")[1]
            if "LINKEDIN:" in email_part:
                email_part = email_part.split("LINKEDIN:")[0]
            result["email"] = email_part.strip()
        if "LINKEDIN:" in raw:
            result["linkedin"] = raw.split("LINKEDIN:")[1].strip()
    except Exception:
        pass
    return result


def parse_draft(content: str):
    cover = resume = ""
    if "## Cover Letter" in content:
        cover = content.split("## Cover Letter", 1)[1].strip()
    if "## Tailored Resume Summary" in content:
        parts = content.split("## Tailored Resume Summary", 1)
        resume = parts[1].split("\n##")[0].strip()
        if "## Cover Letter" in resume:
            resume = resume.split("## Cover Letter")[0].strip()
    return cover, resume


def add_manual_job(company, title, url, location, is_remote, min_salary, max_salary, status, notes):
    from agent.models import ApplicationStatus, JobListing, ScoredListing
    from db.database import update_listing_status, upsert_scored_listing
    uid = hashlib.md5(f"manual:{company}:{title}:{url}".encode()).hexdigest()[:16]
    listing = JobListing(
        id=uid, site="manual",
        job_url=url or f"https://www.linkedin.com/search/results/companies/?keywords={company}",
        title=title, company=company, location=location or "Remote",
        is_remote=is_remote, min_salary=min_salary or None, max_salary=max_salary or None,
    )
    scored = ScoredListing(listing=listing, score=75, score_breakdown={"manual": 75})
    upsert_scored_listing(scored)
    update_listing_status(uid, ApplicationStatus(status))
    if notes:
        save_notes(uid, notes)


# ── Preference learning ───────────────────────────────────────────────

_PREF_STOPWORDS = {
    "the","and","for","with","this","that","have","are","you","your",
    "our","from","senior","product","manager","management","lead","head",
    "director","vice","president","principal","staff","associate",
}

def _get_preference_profile() -> dict | None:
    """Analyse liked vs passed jobs; return signals or None if not enough data."""
    df = get_df()
    if df.empty:
        return None
    liked = df[df["Status"].isin(["applied", "interview", "offer"])]
    passed = df[df["Status"] == "rejected"]
    if len(liked) + len(passed) < 2:
        return None

    def _words(subset):
        words = []
        for title in subset["Title"]:
            words += [w for w in re.findall(r'\b[a-z]{3,}\b', title.lower())
                      if w not in _PREF_STOPWORDS]
        return Counter(words)

    n_liked  = max(len(liked),  1)
    n_passed = max(len(passed), 1)
    lw = _words(liked)
    pw = _words(passed)

    liked_signals, passed_signals = [], []
    for word in set(lw) | set(pw):
        lr = lw.get(word, 0) / n_liked
        pr = pw.get(word, 0) / n_passed
        if lr - pr > 0.15 and lw.get(word, 0) >= 1:
            liked_signals.append((word, lr - pr))
        elif pr - lr > 0.15 and pw.get(word, 0) >= 1:
            passed_signals.append((word, pr - lr))

    liked_signals  = [w for w, _ in sorted(liked_signals,  key=lambda x: -x[1])[:10]]
    passed_signals = [w for w, _ in sorted(passed_signals, key=lambda x: -x[1])[:10]]

    return {
        "liked_count":    len(liked),
        "passed_count":   len(passed),
        "liked_signals":  liked_signals,
        "passed_signals": passed_signals,
        "liked_companies":  liked["Company"].tolist(),
        "passed_companies": passed["Company"].tolist(),
        "avg_liked_score":  round(liked["Score"].mean(),  1) if not liked.empty  else None,
        "avg_passed_score": round(passed["Score"].mean(), 1) if not passed.empty else None,
    }


def _personalized_score(row, pref: dict | None) -> int:
    """Boost / penalise a row's score using learned preference signals."""
    if pref is None:
        return int(row["Score"])
    score = int(row["Score"])
    title   = row["Title"].lower()
    company = row["Company"].lower()

    for word in pref["liked_signals"]:
        if re.search(r'\b' + word + r'\b', title):
            score += 7
    for word in pref["passed_signals"]:
        if re.search(r'\b' + word + r'\b', title):
            score -= 10
    for co in pref["liked_companies"]:
        if co.lower() in company or company in co.lower():
            score += 12
    for co in pref["passed_companies"]:
        if co.lower() in company or company in co.lower():
            score -= 18

    return max(0, min(100, score))


# ── Job card ──────────────────────────────────────────────────────────

def _render_job_card(row, key_prefix: str = "", show_reject: bool = True,
                     display_score: int | None = None):
    with st.container(border=True):
        c1, c2 = st.columns([5, 2])
        with c1:
            sal = fmt_salary(row["min_salary"], row["max_salary"])
            remote_tag = "🌐 Remote" if row["Remote"] else row["Location"]
            detail = f"**{row['Company']}**  ·  {remote_tag}"
            if sal:
                detail += f"  ·  💰 {sal}"
            icon = STATUS_ICON.get(row["Status"], "•")
            draft_tag = "  ·  📝 Draft" if row["Draft"] else ""
            shown_score = display_score if display_score is not None else row["Score"]
            st.markdown(f"**{row['Title']}** &nbsp; {score_badge(shown_score)}",
                        unsafe_allow_html=True)
            st.markdown(detail)
            st.caption(f"{icon} {STATUS_LABEL.get(row['Status'], row['Status'])}{draft_tag}  ·  {row['Posted']}")
        with c2:
            if row["URL"]:
                st.link_button("Open Job ↗", url=row["URL"], use_container_width=True)
            if st.button("Review & Apply →", key=f"{key_prefix}_rv_{row['id']}",
                         type="primary", use_container_width=True):
                st.session_state.selected_job_id = row["id"]
                st.session_state.page = "apply"
                st.rerun()
            if show_reject:
                if st.button("Pass ✗", key=f"{key_prefix}_rj_{row['id']}",
                             use_container_width=True):
                    update_status(row["id"], "rejected")
                    st.rerun()


# ── Session state ─────────────────────────────────────────────────────

if "page" not in st.session_state:
    st.session_state.page = "home"
if "selected_job_id" not in st.session_state:
    st.session_state.selected_job_id = None
if "followup_job_id" not in st.session_state:
    st.session_state.followup_job_id = None


def go(p: str):
    st.session_state.page = p
    st.rerun()


# ── Header ────────────────────────────────────────────────────────────

st.markdown(
    '<div class="unicorn-title">🦄 Job Agent'
    '&nbsp;<span style="font-size:0.88rem;font-weight:400;'
    'background:linear-gradient(135deg,#c084fc,#22d3ee);'
    '-webkit-background-clip:text;-webkit-text-fill-color:transparent;'
    'background-clip:text">Lyndsey Reed · AI / EdTech / FinTech</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="manifestation-card">'
    f'<span class="manifestation-icon">{_q_icon}</span>'
    f'<span class="manifestation-quote">{_q_text}</span>'
    f'</div>',
    unsafe_allow_html=True,
)
st.markdown("")

NAV_ITEMS = [
    ("home",     "🏠 Home & Search"),
    ("apply",    "✍️ Review & Apply"),
    ("add",      "➕ Add Application"),
    ("sent",     "📨 Tracker"),
    ("followup", "🔔 Follow-ups"),
    ("settings", "⚙️ Settings"),
]

nav_cols = st.columns(len(NAV_ITEMS))
for col, (key, label) in zip(nav_cols, NAV_ITEMS):
    active = st.session_state.page == key
    if col.button(
        label, key=f"nav_{key}",
        use_container_width=True,
        type="primary" if active else "secondary",
    ):
        st.session_state.page = key
        st.rerun()

st.divider()
page = st.session_state.page


# ═══════════════════════════════════════════════════════════════════════
# HOME & SEARCH
# ═══════════════════════════════════════════════════════════════════════

if page == "home":
    try:
        from config.loader import load_profile
        profile = load_profile()
    except FileNotFoundError:
        st.error("Profile not found at `config/profile.yaml`.")
        st.stop()

    with st.container(border=True):
        st.markdown("### 🔍 Search Remote Jobs")

        # ── Job titles: predefined + custom ──
        col_t1, col_t2 = st.columns([1, 1])
        with col_t1:
            selected_titles = st.multiselect(
                "Select from your saved titles",
                options=profile.target_roles.titles,
                default=profile.target_roles.titles,
            )
        with col_t2:
            custom_titles_raw = st.text_area(
                "Or type any title (one per line)",
                placeholder="Head of Product AI\nSenior AI PM\nVP Product FinTech",
                height=110,
                help="Add any title not in your saved list",
            )
        custom_titles = [t.strip() for t in custom_titles_raw.splitlines() if t.strip()]
        all_titles = list(dict.fromkeys(selected_titles + custom_titles))  # dedup, preserve order

        # ── Industries ──
        st.markdown("**Target industries** — cross-searches each title × each industry")
        selected_industries = st.multiselect(
            "Industries",
            options=INDUSTRIES,
            default=["EdTech", "FinTech"],
            label_visibility="collapsed",
        )

        # Build search term list
        if selected_industries:
            cross = [f"{t} {ind}" for t in all_titles for ind in selected_industries]
        else:
            cross = list(all_titles)

        # ── Controls ──
        r1, r2, r3 = st.columns(3)
        hours_old = r1.slider("Posted within", 24, 168, 72, step=24, format="%d hrs")
        results_per = r2.slider("Results per search", 10, 50, 25, step=5)
        min_score_show = r3.slider("Min score to show", 0, 90, 0, step=5)

        r4, r5 = st.columns([3, 1])
        salary_range = r4.slider("Salary filter ($)", 0, 500000, (0, 500000), step=10000, format="$%d")
        remote_only = r5.toggle("Remote only", value=True)

        with st.expander("✨ Auto-generate cover letters after search"):
            gen_drafts = st.checkbox("Generate cover letters for top matches", value=False)
            draft_min_score = profile.target_roles.min_score
            if gen_drafts:
                draft_min_score = st.slider("Draft for score ≥", 50, 95, profile.target_roles.min_score)

        if all_titles:
            st.caption(f"Will run **{len(cross)} searches**: {', '.join(cross[:5])}{'…' if len(cross) > 5 else ''}")
        else:
            st.caption("Select or type at least one job title above.")

        search_clicked = st.button("🔍 Search Now", type="primary", use_container_width=True)

    # ── Execute search ────────────────────────────────────────────────
    if search_clicked:
        if not all_titles:
            st.error("Add at least one job title.")
            st.stop()

        from agent.scorer import score_listing
        from db.database import init_db, upsert_scored_listing
        from scrapers.jobspy_scraper import scrape

        init_db()
        total, above, errors = 0, 0, []
        bar = st.progress(0, text="Starting…")

        for i, term in enumerate(cross):
            bar.progress(i / len(cross), text=f"Searching: {term}…")
            try:
                listings = scrape(
                    search_term=term, location="United States",
                    hours_old=hours_old, results_wanted=results_per,
                    remote_only=remote_only,
                )
                for listing in listings:
                    scored = score_listing(listing, profile)
                    upsert_scored_listing(scored)
                    total += 1
                    if scored.score >= profile.target_roles.min_score:
                        above += 1
            except Exception as e:
                errors.append(str(e))

        bar.progress(1.0, text="Done!")
        get_df.clear()
        st.success(f"Found **{total}** listings · **{above}** above your threshold.")
        for err in errors:
            st.warning(err)

        if gen_drafts:
            from agent.llm_client import LLMClient
            from agent.models import ApplicationStatus
            from db.database import get_listings_above_threshold, update_listing_status
            top = [l for l in get_listings_above_threshold(draft_min_score) if not l.draft_path]
            if top:
                llm = LLMClient()
                dbar = st.progress(0)
                for i, db_l in enumerate(top):
                    dbar.progress(i / len(top), text=f"{db_l.title} @ {db_l.company}")
                    try:
                        listing = db_listing_to_model(db_l)
                        path = llm.generate_draft(listing, profile)
                        update_listing_status(db_l.id, ApplicationStatus.DRAFT_GENERATED, draft_path=path)
                    except Exception as e:
                        st.warning(f"Draft failed — {db_l.title}: {e}")
                dbar.progress(1.0, text="Drafts done!")
                get_df.clear()
        st.rerun()

    # ── Stats + results ───────────────────────────────────────────────
    df = get_df()
    if df.empty:
        st.info("No jobs yet — run a search above, or use **➕ Add Application** to track jobs you've already applied for.")
        st.stop()

    mc1, mc2, mc3, mc4, mc5 = st.columns(5)
    mc1.metric("Total", int((df["Status"] != "rejected").sum()))
    mc2.metric("Strong (60+)", int((df["Score"] >= 60).sum()))
    mc3.metric("Drafts", int(df["Draft"].sum()))
    mc4.metric("Sent", int((df["Status"] == "applied").sum()))
    mc5.metric("Interviews 🎉", int((df["Status"] == "interview").sum()))
    st.write("")

    # ── Preference learning panel ──────────────────────────────────────
    pref = _get_preference_profile()
    if pref:
        with st.expander(
            f"🧠 Personalization · learned from {pref['liked_count']} liked"
            f" / {pref['passed_count']} passed",
            expanded=False,
        ):
            pa, pb, pc = st.columns(3)
            with pa:
                st.markdown("**Signals you like**")
                if pref["liked_signals"]:
                    tags = "  ".join(
                        f'<span style="background:rgba(34,211,238,0.14);color:#67e8f9;'
                        f'padding:2px 9px;border-radius:20px;font-size:0.82rem;'
                        f'border:1px solid #67e8f955">{w}</span>'
                        for w in pref["liked_signals"]
                    )
                    st.markdown(tags, unsafe_allow_html=True)
                else:
                    st.caption("Apply to more jobs to build signals.")
            with pb:
                st.markdown("**Signals you pass on**")
                if pref["passed_signals"]:
                    tags = "  ".join(
                        f'<span style="background:rgba(244,63,94,0.13);color:#fb7185;'
                        f'padding:2px 9px;border-radius:20px;font-size:0.82rem;'
                        f'border:1px solid #fb718555">{w}</span>'
                        for w in pref["passed_signals"]
                    )
                    st.markdown(tags, unsafe_allow_html=True)
                else:
                    st.caption("Pass on more jobs to build signals.")
            with pc:
                st.markdown("**Score averages**")
                if pref["avg_liked_score"] is not None:
                    st.caption(f"Jobs you liked: avg **{pref['avg_liked_score']}**")
                if pref["avg_passed_score"] is not None:
                    st.caption(f"Jobs you passed: avg **{pref['avg_passed_score']}**")
                st.caption("Scores shown below are personalized.")

    # ── Filter & rank results ──────────────────────────────────────────
    from scrapers.jobspy_scraper import _is_us_compatible
    _hide = {"rejected", "applied", "interview", "offer"}
    filtered = df[~df["Status"].isin(_hide)].copy()
    filtered = filtered[filtered["Location"].apply(_is_us_compatible)]  # US/worldwide only
    if remote_only:
        filtered = filtered[filtered["Remote"] == True]
    if min_score_show > 0:
        filtered = filtered[filtered["Score"] >= min_score_show]
    lo, hi = salary_range
    if (lo, hi) != (0, 500000):
        has_sal = filtered["min_salary"].notna() | filtered["max_salary"].notna()
        in_range = (filtered["min_salary"].fillna(0) <= hi) & (filtered["max_salary"].fillna(999999) >= lo)
        filtered = filtered[~has_sal | in_range]

    # Apply personalized scores and re-sort
    if pref:
        filtered = filtered.copy()
        filtered["_pscore"] = filtered.apply(lambda r: _personalized_score(r, pref), axis=1)
        filtered = filtered.sort_values("_pscore", ascending=False)
    else:
        filtered["_pscore"] = filtered["Score"]

    st.markdown(
        f"**{len(filtered)}** jobs"
        + (" · ✨ ranked by your preferences" if pref else "")
    )
    st.write("")
    for _, row in filtered.iterrows():
        _render_job_card(row, key_prefix="h", show_reject=True,
                         display_score=int(row["_pscore"]))


# ═══════════════════════════════════════════════════════════════════════
# BROWSE JOBS
# ═══════════════════════════════════════════════════════════════════════



# ═══════════════════════════════════════════════════════════════════════
# REVIEW & APPLY
# ═══════════════════════════════════════════════════════════════════════

elif page == "apply":
    job_id = st.session_state.get("selected_job_id")
    if not job_id:
        st.info("Select a job from Home or Browse Jobs.")
        if st.button("← Home"):
            go("home")
        st.stop()

    df = get_df()
    matches = df[df["id"] == job_id]
    if matches.empty:
        st.warning("Job not found.")
        st.stop()
    row = matches.iloc[0]

    if st.button("← Back"):
        go("home")

    sal = fmt_salary(row["min_salary"], row["max_salary"])
    remote_tag = "🌐 Remote" if row["Remote"] else row["Location"]

    with st.container(border=True):
        hc1, hc2 = st.columns([4, 2])
        with hc1:
            st.markdown(f"## {row['Title']}")
            detail = f"**{row['Company']}**  ·  {remote_tag}"
            if sal:
                detail += f"  ·  💰 {sal}"
            st.markdown(detail)
            st.markdown(
                score_badge(row["Score"]) + f"&nbsp;&nbsp;**{STATUS_LABEL.get(row['Status'], row['Status'])}**",
                unsafe_allow_html=True,
            )
        with hc2:
            st.write("")
            if row["URL"]:
                st.link_button("🚀 Open Job Application ↗", url=row["URL"], use_container_width=True, type="primary")
            status = row["Status"]
            if status not in ("applied", "interview", "offer"):
                if st.button("✉️ Mark as Sent", use_container_width=True):
                    update_status(job_id, "applied"); st.success("Marked as sent! 🤞"); st.rerun()
            if status == "applied":
                if st.button("🎉 Got Interview!", use_container_width=True):
                    update_status(job_id, "interview"); st.balloons(); st.rerun()
            if status == "interview":
                if st.button("🏆 Got Offer!", use_container_width=True, type="primary"):
                    update_status(job_id, "offer"); st.balloons(); st.rerun()
            if status not in ("rejected",):
                if st.button("Pass ✗", use_container_width=True):
                    update_status(job_id, "rejected")
                    go("home")

    st.write("")

    if row["Draft"] and row["draft_path"] and Path(row["draft_path"]).exists():
        content = Path(row["draft_path"]).read_text(encoding="utf-8")
        cover, resume = parse_draft(content)
        t1, t2, t3 = st.tabs(["📄 Cover Letter", "📋 Resume Summary", "⬇️ Download"])
        with t1:
            txt = cover or content
            st.markdown(txt)
            st.divider()
            st.caption("Select all → copy to paste into your application:")
            st.text_area("Copy cover letter", value=txt, height=260, label_visibility="collapsed")
        with t2:
            if resume:
                st.markdown(resume)
                st.divider()
                st.text_area("Copy resume summary", value=resume, height=130, label_visibility="collapsed")
            else:
                st.info("See Cover Letter tab for full content.")
        with t3:
            fname = Path(row["draft_path"]).name
            st.download_button("⬇️ Download .md", data=content, file_name=fname, mime="text/markdown", use_container_width=True)
    else:
        st.subheader("Application Materials")
        if not os.environ.get("ANTHROPIC_API_KEY"):
            st.error("Add `ANTHROPIC_API_KEY` to `.env`.")
        else:
            st.info("No draft yet — generate a tailored cover letter and resume summary.")
            if st.button("✨ Generate Cover Letter + Resume Summary", type="primary", use_container_width=True):
                with st.spinner(f"Writing for {row['Title']} at {row['Company']}… (30–90 sec)"):
                    try:
                        path = generate_draft_for(job_id)
                        st.success(f"Done! `{path}`")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed: {e}")


# ═══════════════════════════════════════════════════════════════════════
# ADD APPLICATION
# ═══════════════════════════════════════════════════════════════════════

elif page == "add":
    st.markdown("### ➕ Add an Application Manually")
    st.caption("Track a job you applied for outside this tool — referrals, LinkedIn DMs, cold outreach.")

    with st.form("add_job_form", clear_on_submit=True):
        ac1, ac2 = st.columns(2)
        company = ac1.text_input("Company *", placeholder="e.g. Coursera")
        title = ac2.text_input("Job title *", placeholder="e.g. AI Product Manager")
        job_url = st.text_input("Job posting URL (optional)", placeholder="https://…")
        ac3, ac4 = st.columns([2, 1])
        location = ac3.text_input("Location", value="Remote")
        is_remote = ac4.toggle("Remote", value=True)
        sc1, sc2 = st.columns(2)
        min_sal_input = sc1.number_input("Min salary ($)", 0, 1000000, 0, step=5000)
        max_sal_input = sc2.number_input("Max salary ($)", 0, 1000000, 0, step=5000)
        status_choice = st.selectbox(
            "Current status",
            options=["applied", "interview", "offer", "rejected"],
            format_func=lambda s: STATUS_LABEL.get(s, s),
        )
        notes = st.text_area("Notes (recruiter name, referral, deadline…)", height=80)
        submitted = st.form_submit_button("Save Application", type="primary", use_container_width=True)

    if submitted:
        if not company or not title:
            st.error("Company and title are required.")
        else:
            try:
                add_manual_job(
                    company=company.strip(), title=title.strip(),
                    url=job_url.strip() if job_url else "",
                    location=location.strip(), is_remote=is_remote,
                    min_salary=min_sal_input if min_sal_input > 0 else None,
                    max_salary=max_sal_input if max_sal_input > 0 else None,
                    status=status_choice, notes=notes.strip(),
                )
                st.success(f"Saved: **{title}** at **{company}** — {STATUS_LABEL[status_choice]}")
                if status_choice == "offer":
                    st.balloons()
            except Exception as e:
                st.error(f"Failed: {e}")

    st.divider()
    st.subheader("Recent applications")
    df = get_df()
    recent = df[df["Status"].isin(["applied", "interview", "offer"])].head(10)
    if recent.empty:
        st.info("Nothing tracked yet.")
    else:
        for _, row in recent.iterrows():
            _render_job_card(row, key_prefix="add")


# ═══════════════════════════════════════════════════════════════════════
# TRACKER (SENT)
# ═══════════════════════════════════════════════════════════════════════

elif page == "sent":
    st.markdown("### 📨 Application Tracker")

    df = get_df()
    sent_df = df[df["Status"].isin(["applied", "interview", "offer"])].copy()

    if sent_df.empty:
        st.info("Nothing tracked yet — applications you send will appear here.")
        bc1, bc2 = st.columns(2)
        if bc1.button("Browse Jobs →"):
            go("jobs")
        if bc2.button("➕ Add Manually →"):
            go("add")
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("✉️ Sent", int((sent_df["Status"] == "applied").sum()))
    c2.metric("🎉 Interviews", int((sent_df["Status"] == "interview").sum()))
    c3.metric("🏆 Offers", int((sent_df["Status"] == "offer").sum()))

    st.divider()

    tabs = st.tabs(["All", "✉️ Sent", "🎉 Interview", "🏆 Offer"])
    subsets = [
        sent_df,
        sent_df[sent_df["Status"] == "applied"],
        sent_df[sent_df["Status"] == "interview"],
        sent_df[sent_df["Status"] == "offer"],
    ]

    for ti, (tab, subset) in enumerate(zip(tabs, subsets)):
        with tab:
            if subset.empty:
                st.info("Nothing here yet.")
                continue
            for _, row in subset.iterrows():
                jid = row["id"]
                pfx = f"t{ti}_{jid}"          # unique per tab × job
                with st.container(border=True):
                    c1, c2 = st.columns([4, 2])
                    with c1:
                        sal = fmt_salary(row["min_salary"], row["max_salary"])
                        remote_tag = "🌐 Remote" if row["Remote"] else row["Location"]
                        icon = STATUS_ICON.get(row["Status"], "•")
                        sent_date = ""
                        if row.get("updated_at") is not None:
                            try:
                                sent_date = f"  ·  {pd.Timestamp(row['updated_at']).strftime('%b %d, %Y')}"
                            except Exception:
                                pass
                        st.markdown(f"**{row['Title']}** &nbsp; {score_badge(row['Score'])}", unsafe_allow_html=True)
                        st.markdown(f"**{row['Company']}**  ·  {remote_tag}" + (f"  ·  💰 {sal}" if sal else ""))
                        st.caption(f"{icon} {STATUS_LABEL.get(row['Status'], row['Status'])}{sent_date}")

                        # ── Inline notes editor ──
                        current_notes = row.get("notes", "") or ""
                        preview = (current_notes[:40] + "…") if len(current_notes) > 40 else current_notes
                        label = f"📌 Notes{f' · {preview}' if preview else ''}"
                        with st.expander(label):
                            new_notes = st.text_area(
                                "Notes",
                                value=current_notes,
                                height=90,
                                placeholder="Recruiter name, contact email, interview notes…",
                                key=f"ntxt_{pfx}",
                                label_visibility="collapsed",
                            )
                            if st.button("💾 Save notes", key=f"nsav_{pfx}"):
                                save_notes(jid, new_notes)
                                st.success("Saved!")
                                st.rerun()

                    with c2:
                        if row["URL"]:
                            st.link_button("Open Job ↗", url=row["URL"], use_container_width=True)
                        if st.button("Review →", key=f"rv_{pfx}", use_container_width=True):
                            st.session_state.selected_job_id = jid
                            go("apply")
                        sc1, sc2, sc3 = st.columns(3)
                        if row["Status"] not in ("interview", "offer"):
                            if sc1.button("🎉", key=f"ti_{pfx}", help="Interview", use_container_width=True):
                                update_status(jid, "interview"); st.rerun()
                        if row["Status"] == "interview":
                            if sc2.button("🏆", key=f"to_{pfx}", help="Offer!", use_container_width=True):
                                update_status(jid, "offer"); st.rerun()
                        if row["Status"] != "rejected":
                            if sc3.button("✗", key=f"tr_{pfx}", help="Reject", use_container_width=True):
                                update_status(jid, "rejected"); st.rerun()


# ═══════════════════════════════════════════════════════════════════════
# FOLLOW-UP PAGE
# ═══════════════════════════════════════════════════════════════════════

elif page == "followup":
    st.markdown("### 🔔 Follow-up Reminders")

    df = get_df()
    sent_df = df[df["Status"].isin(["applied", "interview"])].copy()

    # Compute days since sent
    now = datetime.utcnow()

    def _days_since(row):
        try:
            if row["updated_at"] is None:
                return 0
            ts = pd.Timestamp(row["updated_at"])
            if ts.tzinfo is not None:
                ts = ts.tz_localize(None)
            return max(0, (now - ts.to_pydatetime()).days)
        except Exception:
            return 0

    if not sent_df.empty:
        sent_df = sent_df.copy()
        sent_df["days_since"] = sent_df.apply(_days_since, axis=1)
        # Filter: "followed up" tag in notes means skip
        sent_df["followed_up"] = sent_df["notes"].str.contains("✓ Followed up", na=False)

    # Follow-up threshold control
    with st.container(border=True):
        fc1, fc2 = st.columns([2, 3])
        followup_days = fc1.slider(
            "Send follow-up after N days",
            min_value=1, max_value=14,
            value=FOLLOWUP_DAYS_DEFAULT,
        )
        fc2.markdown(
            f"<br><span style='color:#7c6fa0'>The rule: if you applied and haven't heard back in "
            f"**{followup_days} days**, send a follow-up. Interviews: follow up after **5 days**.</span>",
            unsafe_allow_html=True,
        )

    if sent_df.empty:
        st.info("No sent applications to track. Apply to some jobs first!")
        if st.button("Browse Jobs →"):
            go("jobs")
        st.stop()

    # Segment
    due = sent_df[
        ~sent_df["followed_up"] &
        (
            ((sent_df["Status"] == "applied") & (sent_df["days_since"] >= followup_days)) |
            ((sent_df["Status"] == "interview") & (sent_df["days_since"] >= 5))
        )
    ].sort_values("days_since", ascending=False)

    not_yet = sent_df[
        ~sent_df["followed_up"] &
        ~sent_df.index.isin(due.index)
    ].sort_values("days_since", ascending=False)

    done = sent_df[sent_df["followed_up"]]

    # Summary metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("🔴 Follow up now", len(due))
    m2.metric("⏳ Not yet due", len(not_yet))
    m3.metric("✅ Done", len(done))

    st.write("")

    # ── Due now ──────────────────────────────────────────────────────
    if not due.empty:
        st.markdown("#### Follow up now")
        for _, row in due.iterrows():
            jid = row["id"]
            days = int(row["days_since"])
            sal = fmt_salary(row["min_salary"], row["max_salary"])
            company = row["Company"]
            title = row["Title"]

            # Contact search URLs
            li_people = f"https://www.linkedin.com/search/results/people/?keywords={company.replace(' ','%20')}%20recruiter%20talent%20acquisition"
            li_company = f"https://www.linkedin.com/company/{company.lower().replace(' ','-')}/people/"
            # Common email format suggestions
            co_domain_guess = company.lower().replace(" ", "").replace(",", "") + ".com"

            with st.container(border=True):
                h1, h2 = st.columns([5, 2])
                with h1:
                    st.markdown(
                        f"**{title}** &nbsp; {score_badge(row['Score'])} &nbsp; {urgency_badge(days)}",
                        unsafe_allow_html=True,
                    )
                    detail = f"**{company}**  ·  🌐 Remote"
                    if sal:
                        detail += f"  ·  💰 {sal}"
                    st.markdown(detail)
                    sent_str = ""
                    if row.get("updated_at") is not None:
                        try:
                            sent_str = pd.Timestamp(row["updated_at"]).strftime("Applied %b %d")
                        except Exception:
                            pass
                    st.caption(f"✉️ {sent_str}  ·  {days} days ago")

                with h2:
                    if row["URL"]:
                        st.link_button("Job posting ↗", url=row["URL"], use_container_width=True)
                    if st.button("✅ Mark followed up", key=f"fu_done_{jid}", use_container_width=True):
                        current = row.get("notes", "") or ""
                        date_str = datetime.now().strftime("%b %d")
                        save_notes(jid, f"{current}\n✓ Followed up: {date_str}".strip())
                        st.success("Marked!")
                        st.rerun()

                # ── Contact panel ──────────────────────────────────────
                st.divider()
                st.markdown("**📬 Find your contact**")
                cp1, cp2, cp3 = st.columns(3)
                cp1.link_button("🔍 Find recruiter on LinkedIn ↗", url=li_people, use_container_width=True)
                cp2.link_button("🏢 Browse company people ↗", url=li_company, use_container_width=True)
                # mailto with subject pre-filled
                subject = f"Following up — {title} application"
                mailto = f"mailto:?subject={subject.replace(' ', '%20')}"
                cp3.link_button("📧 Open email draft ↗", url=mailto, use_container_width=True)

                st.markdown(
                    f"<small style='color:#6b5f84'>Email format guess: "
                    f"<code>firstname.lastname@{co_domain_guess}</code> &nbsp;·&nbsp; "
                    f"<code>flastname@{co_domain_guess}</code></small>",
                    unsafe_allow_html=True,
                )

                # ── AI messages ────────────────────────────────────────
                msg_key = f"fu_msgs_{jid}"
                st.write("")

                if msg_key in st.session_state:
                    msgs = st.session_state[msg_key]
                    et, lt = st.tabs(["📧 Email version", "💼 LinkedIn InMail"])

                    with et:
                        subj = msgs.get("subject", subject)
                        st.markdown(f"**Subject:** `{subj}`")
                        st.write("")
                        st.markdown(
                            f'<div style="background:#0c0c1e;border:1px solid rgba(109,40,217,0.25);'
                            f'border-radius:10px;padding:1.1rem 1.3rem;line-height:1.75;color:#ddd6fe;'
                            f'font-size:0.92rem;white-space:pre-wrap">{msgs.get("email","")}</div>',
                            unsafe_allow_html=True,
                        )
                        st.write("")
                        ec1, ec2 = st.columns([3, 1])
                        ec1.text_area("Copy email", value=msgs.get("email", ""), height=140,
                                      label_visibility="collapsed", key=f"ecopy_{jid}")
                        if ec2.button("🔄 Regenerate", key=f"fu_reg_{jid}", use_container_width=True):
                            del st.session_state[msg_key]; st.rerun()
                        if ec2.button("✅ Done", key=f"fu_done2_{jid}", use_container_width=True, type="primary"):
                            current = row.get("notes", "") or ""
                            date_str = datetime.now().strftime("%b %d")
                            save_notes(jid, f"{current}\n✓ Followed up: {date_str}".strip())
                            del st.session_state[msg_key]; st.rerun()

                    with lt:
                        li_msg = msgs.get("linkedin", "")
                        char_count = len(li_msg)
                        color = "#fca5a5" if char_count > 300 else "#86efac"
                        st.markdown(
                            f'<div style="background:#0c0c1e;border:1px solid rgba(109,40,217,0.25);'
                            f'border-radius:10px;padding:1.1rem 1.3rem;line-height:1.75;color:#ddd6fe;'
                            f'font-size:0.92rem;white-space:pre-wrap">{li_msg}</div>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f'<small style="color:{color}">{char_count}/300 chars '
                            f'{"— trim for InMail" if char_count > 300 else "✓ fits InMail"}</small>',
                            unsafe_allow_html=True,
                        )
                        st.write("")
                        lc1, lc2 = st.columns([3, 1])
                        lc1.text_area("Copy LinkedIn message", value=li_msg, height=110,
                                      label_visibility="collapsed", key=f"lcopy_{jid}")
                        lc2.link_button("Open LinkedIn ↗", url=li_people, use_container_width=True)

                else:
                    if not os.environ.get("ANTHROPIC_API_KEY"):
                        st.caption("Add an API key in Settings to generate AI follow-up messages.")
                    else:
                        if st.button("✨ Write follow-up message (email + LinkedIn)", key=f"gen_fu_{jid}",
                                     type="primary", use_container_width=True):
                            try:
                                from config.loader import load_profile
                                _profile = load_profile()
                                with st.spinner(f"Writing for {title} at {company}…"):
                                    msgs = generate_followup_messages(
                                        company=company, title=title,
                                        days_ago=days, profile=_profile,
                                    )
                                    st.session_state[msg_key] = msgs
                                    st.rerun()
                            except Exception as e:
                                st.error(f"Failed: {e}")

        st.write("")

    # ── Not yet due ───────────────────────────────────────────────────
    if not not_yet.empty:
        with st.expander(f"⏳ Not yet due ({len(not_yet)} jobs)"):
            for _, row in not_yet.iterrows():
                days = int(row["days_since"])
                threshold = followup_days if row["Status"] == "applied" else 5
                days_left = threshold - days
                sal = fmt_salary(row["min_salary"], row["max_salary"])
                with st.container(border=True):
                    nc1, nc2 = st.columns([5, 1])
                    with nc1:
                        st.markdown(f"**{row['Title']}** at **{row['Company']}**")
                        st.caption(f"Applied {days}d ago · Follow up in {days_left} day{'s' if days_left != 1 else ''}" + (f"  ·  💰 {sal}" if sal else ""))
                    with nc2:
                        if row["URL"]:
                            st.link_button("↗", url=row["URL"], use_container_width=True)

    # ── Already followed up ───────────────────────────────────────────
    if not done.empty:
        with st.expander(f"✅ Already followed up ({len(done)} jobs)"):
            for _, row in done.iterrows():
                st.markdown(f"**{row['Title']}** at **{row['Company']}**  ·  {row['Status']}")


# ═══════════════════════════════════════════════════════════════════════
# SETTINGS
# ═══════════════════════════════════════════════════════════════════════

elif page == "settings":
    st.markdown("### ⚙️ Settings")

    db_path = Path("jobs.db")
    with st.container(border=True):
        st.subheader("💾 Your Data")
        if db_path.exists():
            size_kb = db_path.stat().st_size / 1024
            st.success(f"Database: `{db_path.absolute()}` · {size_kb:.1f} KB — persists automatically")
        st.markdown("""
Your job data lives in **`jobs.db`** on your Mac and never disappears unless you delete it.

**To open the app any time:** double-click **`Launch Job Agent.command`** in your `job-agent` folder.
        """)
        col1, col2 = st.columns(2)
        if col1.button("Create desktop launcher", type="primary"):
            launcher = Path("/Users/lyndseyreed/job-agent/Launch Job Agent.command")
            launcher.write_text(
                "#!/bin/bash\ncd /Users/lyndseyreed/job-agent\n"
                "source venv/bin/activate\nstreamlit run app.py\n"
            )
            launcher.chmod(0o755)
            st.success("Created! Double-click `Launch Job Agent.command` to open anytime.")
        if col2.button("Backup database"):
            import shutil
            backup = Path(f"jobs_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
            shutil.copy(db_path, backup)
            st.success(f"Backed up to `{backup}`")

    st.divider()

    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if api_key:
        st.success(f"Anthropic API key set  (ends `…{api_key[-6:]}`)")
    else:
        st.error("No `ANTHROPIC_API_KEY` in `.env` — AI features will fail.")

    st.divider()

    profile_path = Path("config/profile.yaml")
    if not profile_path.exists():
        st.error("`config/profile.yaml` not found.")
        st.stop()

    import yaml as _yaml
    try:
        from config.loader import load_profile
        p = load_profile()
        raw = _yaml.safe_load(profile_path.read_text())
    except Exception as e:
        st.error(f"Error loading profile: {e}")
        st.stop()

    st.subheader("✏️ Edit Profile")
    st.caption("Changes save directly to `config/profile.yaml`.")

    with st.form("profile_edit"):
        st.markdown("**Personal**")
        pc1, pc2 = st.columns(2)
        new_name = pc1.text_input("Name", value=p.personal.name)
        new_email = pc2.text_input("Email", value=p.personal.email)
        pc3, pc4 = st.columns(2)
        new_linkedin = pc3.text_input("LinkedIn URL", value=p.personal.linkedin or "")
        new_github = pc4.text_input("GitHub URL", value=p.personal.github or "")

        st.markdown("**Target roles**")
        rc1, rc2 = st.columns(2)
        new_location = rc1.text_input("Location preference", value=p.target_roles.location)
        new_min_score = rc2.slider("Draft threshold score", 40, 95, p.target_roles.min_score)
        new_titles = st.text_area(
            "Job titles (one per line)",
            value="\n".join(p.target_roles.titles),
            height=150,
        )

        st.markdown("**Keywords**")
        kc1, kc2, kc3 = st.columns(3)
        new_required = kc1.text_area("Required (one per line)", value="\n".join(p.target_roles.keywords.required), height=120)
        new_preferred = kc2.text_area("Preferred (one per line)", value="\n".join(p.target_roles.keywords.preferred), height=120)
        new_excluded = kc3.text_area("Excluded (one per line)", value="\n".join(p.target_roles.keywords.excluded), height=120)

        st.markdown("**Industries & companies**")
        ic1, ic2 = st.columns(2)
        new_industries = ic1.text_area("Industries (one per line)", value="\n".join(p.target_roles.industries), height=120)
        new_companies = ic2.text_area("Preferred companies (one per line)", value="\n".join(p.target_companies.preferred), height=120)

        saved = st.form_submit_button("💾 Save Profile", type="primary", use_container_width=True)

    if saved:
        def _lines(text: str) -> list:
            return [l.strip() for l in text.splitlines() if l.strip()]
        try:
            raw["personal"]["name"] = new_name.strip()
            raw["personal"]["email"] = new_email.strip()
            raw["personal"]["linkedin"] = new_linkedin.strip() or None
            raw["personal"]["github"] = new_github.strip() or None
            raw["target_roles"]["location"] = new_location.strip()
            raw["target_roles"]["min_score"] = int(new_min_score)
            raw["target_roles"]["titles"] = _lines(new_titles)
            raw["target_roles"]["keywords"]["required"] = _lines(new_required)
            raw["target_roles"]["keywords"]["preferred"] = _lines(new_preferred)
            raw["target_roles"]["keywords"]["excluded"] = _lines(new_excluded)
            raw["target_roles"]["industries"] = _lines(new_industries)
            raw["target_companies"]["preferred"] = _lines(new_companies)
            profile_path.write_text(
                _yaml.dump(raw, allow_unicode=True, sort_keys=False, default_flow_style=False)
            )
            st.success("Profile saved! Changes take effect on next search.")
        except Exception as e:
            st.error(f"Save failed: {e}")

    st.divider()
    with st.expander("View raw profile.yaml"):
        st.code(profile_path.read_text(), language="yaml")
