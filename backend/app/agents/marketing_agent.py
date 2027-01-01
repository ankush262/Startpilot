# marketing_agent.py — Sana, Marketing & Growth.
# Generates LinkedIn posts (LLM when a key is configured, strong templates
# otherwise), a 7-day calendar, rewrites, and publishes ONLY through the
# official LinkedIn API with an OAuth token from the environment.
# No scraping, no browser automation, no passwords — ever.
# Without LINKEDIN_ACCESS_TOKEN + LINKEDIN_PERSON_URN it runs in dummy mode:
# publish is simulated and clearly labelled, so a dummy account can be
# checked safely before connecting a real one.
import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

import httpx

from app.schemas.marketing import (
    CalendarIdea, GeneratePostRequest, PostVariant, QueueItem, StartupProfileIn, TopicIdea,
)

BEST_TIMES = {
    "story": "Tue–Thu, 8:00–9:00 AM IST",
    "educational": "Tue–Thu, 12:00–1:00 PM IST",
    "announcement": "Mon–Wed, 9:00–10:00 AM IST",
}
GOAL_CTA = {
    "awareness": "Follow along — I share what we learn every week.",
    "engagement": "What would you do differently? Tell me in the comments.",
    "leads": "DM me 'demo' and I'll show you how it works.",
    "hiring": "Know someone who'd love this? Tag them below.",
    "launch": "Try it and tell me what breaks first — honest feedback welcome.",
}


def _hashtags(req: GeneratePostRequest) -> list[str]:
    tags = ["#BuildInPublic", "#StartupsIndia", "#FounderLife"]
    sector = re.sub(r"[^A-Za-z]", "", (req.profile.sector or "").split("/")[0])
    if sector:
        tags.append("#" + sector)
    if req.goal == "hiring":
        tags.append("#Hiring")
    if req.goal == "launch":
        tags.append("#ProductLaunch")
    return tags[:5]


def _variant(kind: str, hook: str, lines: list[str], tags: list[str]) -> PostVariant:
    body = "\n\n".join([hook] + lines + [" ".join(tags)])
    return PostVariant(kind=kind, hook=hook, body=body, hashtags=tags,
                       char_count=len(body), best_time_ist=BEST_TIMES[kind])


def template_variants(req: GeneratePostRequest) -> list[PostVariant]:
    p = req.profile if req.use_profile else type(req.profile)()
    name, topic = p.name or "our startup", req.topic.strip()
    subject = topic or p.pitch or f"building {name}"
    cta = GOAL_CTA.get(req.goal, GOAL_CTA["awareness"])
    tags = _hashtags(req)
    story = _variant("story",
        f"I almost didn't start {name}. Here's what changed my mind.",
        [f"The problem kept showing up: {p.problem or subject}",
         f"So we started building — {p.solution or subject}",
         f"We're at {p.stage or 'an early stage'} in {p.location}, learning in public, one honest week at a time.",
         cta], tags)
    edu = _variant("educational",
        f"3 things I learned about {subject} (that nobody told me):",
        ["1. Talk to users before you build. Opinions are cheap; behaviour is truth.",
         f"2. Your first audience is specific: {p.customer or req.audience}. Serve them first, expand later.",
         "3. Ship small, measure honestly, iterate weekly. Momentum beats perfection.",
         cta], tags)
    announce = _variant("announcement",
        f"Excited to share: {subject} 🚀",
        [f"{name} — {p.pitch or subject}",
         f"Built for {p.customer or req.audience}.",
         cta], tags)
    return [story, edu, announce]


async def generate_posts(req: GeneratePostRequest) -> tuple[str, list[PostVariant], str]:
    """LLM variants when configured; template fallback otherwise."""
    try:
        from app.core.config import get_settings
        from app.integrations.llm_provider import DefaultLLMProvider
        provider = DefaultLLMProvider(get_settings())
        result = await provider.generate_json(
            system_prompt=("You are Sana, a LinkedIn ghostwriter for Indian founders. "
                           "Return JSON {variants:[{kind,hook,body,hashtags}]} with exactly "
                           "3 variants: story, educational, announcement. Hook first line, "
                           "short paragraphs, one CTA, max 5 hashtags, under 1300 chars each."),
            user_prompt=req.model_dump_json())
        if result.status == "live" and result.content:
            variants = []
            for v in result.content.get("variants", [])[:3]:
                body = str(v.get("body", "")).strip()
                if not body:
                    continue
                kind = v.get("kind", "story")
                variants.append(PostVariant(
                    kind=kind, hook=str(v.get("hook", body.splitlines()[0])),
                    body=body, hashtags=list(v.get("hashtags", []))[:5],
                    char_count=len(body),
                    best_time_ist=BEST_TIMES.get(kind, BEST_TIMES["story"])))
            if len(variants) == 3:
                return "llm", variants, "Generated with your configured LLM."
    except Exception:
        pass
    return "template", template_variants(req), \
        "Template mode — add an LLM key in Vercel env for AI-written variants."


def rewrite_post(text: str, tone: str, instruction: str) -> str:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        return text
    hook = lines[0].rstrip(".") + "."
    rest = lines[1:]
    out = [hook, ""] + rest
    if not any("#" in ln for ln in lines):
        out += ["", "#BuildInPublic #StartupsIndia #FounderLife"]
    if not any("?" in ln or "comment" in ln.lower() or "DM" in ln for ln in lines):
        out.insert(-2, "What do you think? Tell me in the comments.")
    return "\n".join(out)


def topic_ideas(profile: StartupProfileIn, findings: list[str] | None = None) -> list[TopicIdea]:
    """8-12 LinkedIn topics auto-derived from the idea profile (+ report findings).
    Deterministic so it works keyless; every topic names the actual idea."""
    p = profile
    name = p.name or "our startup"
    cust = p.customer or "our first customers"
    loc = p.location or "India"
    rows = [
        ("Why I started " + name, f"I almost didn't start {name}. Here's the moment that changed my mind.",
         f"Founder story anchored in the problem: {p.problem or p.pitch}", "founder story", "awareness", "Story post"),
        (f"The hidden cost {cust} pay every cycle", f"Nobody talks about what {cust.lower()} quietly waste — until you add it up.",
         f"Problem education using: {p.problem}", "problem education", "engagement", "Carousel/list"),
        (f"Building {name} in public — week one honest notes", f"Week 1 of building {name} in {loc}. What worked, what flopped:",
         f"Build-in-public from stage '{p.stage or 'idea'}'; built so far: {p.built or 'prototype'}", "build-in-public", "awareness", "Text post + screenshot"),
        (f"What {cust} told us when we actually asked", f"We asked {cust.lower()} one question. The answers broke our first plan.",
         "Customer pain in their words; end with a question to spark comments", "customer pain", "engagement", "Quote + takeaway"),
        (f"Why now is the right time for {p.sector or 'this market'} in {loc}", f"{p.sector or 'This market'} in {loc} is changing faster than people think.",
         f"Market insight for {cust}; cite one number you can defend", "market insight", "awareness", "Educational post"),
        (f"Introducing {name}: {p.pitch or 'what we are building'}", f"Excited to share what we're building: {name} 🚀",
         f"Product update — solution: {p.solution or p.pitch}", "product update", "launch", "Announcement + demo"),
        ("3 lessons from validating before building", "I was wrong about validation. It cost us weeks — here's the cheaper way:",
         "Lesson learned: interviews, priced offer, paid commitments over praise", "lesson learned", "engagement", "List post"),
        (f"How {name} will make money (honestly)", f"Our revenue model, in plain words: {p.revenue_model or 'still testing pricing'}",
         "Transparent unit-economics post; invite pricing feedback", "market insight", "leads", "Educational post"),
        (f"Calling {cust}: help us get this right", f"If you're one of {cust.lower()}, I need 15 minutes of your honesty.",
         "Community/recruiting pilot users with a clear DM call-to-action", "community", "leads", "Question post"),
        (f"From {p.stage or 'idea'} to first pilot in {loc}", f"The 30-day plan to take {name} from {p.stage or 'idea'} to a real pilot:",
         "Roadmap transparency; weekly progress updates to follow", "build-in-public", "awareness", "Roadmap post"),
    ]
    topics = [TopicIdea(title=t, hook=h, angle=a, category=c, goal=g, format=f)
              for t, h, a, c, g, f in rows]
    for finding in (findings or [])[:2]:
        topics.append(TopicIdea(
            title=f"What our research found: {finding[:70]}",
            hook=f"Our research on {name} surfaced something we didn't expect:",
            angle=f"Report finding — {finding}", category="market insight",
            goal="engagement", format="Research insight post"))
    return topics[:12]


def calendar_ideas(profile_name: str = "StartPilot") -> list[CalendarIdea]:
    rows = [
        ("Monday", "Week goal", f"This week at {profile_name}, we're focused on one thing:", "Text post"),
        ("Tuesday", "Lesson learned", "I was wrong about this, and it cost us a week:", "Story"),
        ("Wednesday", "User insight", "A user said something today that changed our roadmap:", "Quote + takeaway"),
        ("Thursday", "How-to", "How we do this in 30 minutes (step by step):", "Carousel/list"),
        ("Friday", "Build update", "Shipped this week 🚀 — here's what changed:", "Demo/screenshot"),
        ("Saturday", "Founder reflection", "Building a startup as a student is weird. Honest notes:", "Personal story"),
        ("Sunday", "Community question", "Founders: what's your hardest problem right now?", "Poll/question"),
    ]
    return [CalendarIdea(day=d, theme=t, hook=h, format=f,
                         best_time_ist=BEST_TIMES["educational"] if d in ("Tuesday", "Thursday")
                         else BEST_TIMES["story"]) for d, t, h, f in rows]


# ---------- Queue (sqlite, /tmp-compatible, ephemeral on serverless) ----------
def _db_path() -> Path:
    env = os.getenv("MARKETING_DB_PATH")
    if env:
        return Path(env)
    try:
        from app.core.config import get_settings
        base = Path(get_settings().agent_runs_db_path)
        return base.with_name("marketing_queue.sqlite3")
    except Exception:
        return Path("/tmp/marketing_queue.sqlite3")


def _conn() -> sqlite3.Connection:
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS marketing_queue(
        id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL,
        status TEXT NOT NULL, scheduled_for TEXT, linkedin_post_id TEXT,
        mode TEXT, created_at TEXT NOT NULL, published_at TEXT)""")
    return conn


def _row(r: sqlite3.Row) -> QueueItem:
    return QueueItem(**dict(r))


def queue_add(body: str, scheduled_for: str | None, auto_approve: bool) -> QueueItem:
    status = "approved" if auto_approve else ("scheduled" if scheduled_for else "draft")
    if scheduled_for and not auto_approve:
        status = "scheduled"
    now = datetime.now(timezone.utc).isoformat()
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO marketing_queue(body,status,scheduled_for,created_at) VALUES(?,?,?,?)",
            (body, status, scheduled_for, now))
        row = c.execute("SELECT * FROM marketing_queue WHERE id=?", (cur.lastrowid,)).fetchone()
    return _row(row)


def queue_list() -> list[QueueItem]:
    with _conn() as c:
        rows = c.execute("SELECT * FROM marketing_queue ORDER BY id DESC LIMIT 100").fetchall()
    return [_row(r) for r in rows]


def queue_get(item_id: int) -> QueueItem | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM marketing_queue WHERE id=?", (item_id,)).fetchone()
    return _row(row) if row else None


def queue_update(item_id: int, **fields) -> QueueItem | None:
    if not fields:
        return queue_get(item_id)
    sets = ", ".join(f"{k}=?" for k in fields)
    with _conn() as c:
        c.execute(f"UPDATE marketing_queue SET {sets} WHERE id=?",
                  (*fields.values(), item_id))
    return queue_get(item_id)


def queue_delete(item_id: int) -> bool:
    with _conn() as c:
        cur = c.execute("DELETE FROM marketing_queue WHERE id=?", (item_id,))
    return cur.rowcount > 0


def linkedin_configured() -> bool:
    return bool(os.getenv("LINKEDIN_ACCESS_TOKEN") and os.getenv("LINKEDIN_PERSON_URN"))


async def publish_to_linkedin(body: str) -> tuple[str, str, str]:
    """Returns (mode, post_id, message). Official API only; dummy otherwise."""
    if not linkedin_configured():
        return "dummy", f"dummy-{uuid.uuid4().hex[:12]}", \
            "Dummy mode: simulated publish. Connect LinkedIn via official OAuth + Vercel env to post for real."
    token, urn = os.environ["LINKEDIN_ACCESS_TOKEN"], os.environ["LINKEDIN_PERSON_URN"]
    payload = {"author": urn, "commentary": body, "visibility": "PUBLIC",
               "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                                "thirdPartyDistributionChannels": []},
               "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(
            "https://api.linkedin.com/rest/posts", json=payload,
            headers={"Authorization": f"Bearer {token}",
                     "LinkedIn-Version": "202401",
                     "X-Restli-Protocol-Version": "2.0.0",
                     "Content-Type": "application/json"})
    resp.raise_for_status()
    return "live", resp.headers.get("x-restli-id", "published"), "Posted to LinkedIn."
