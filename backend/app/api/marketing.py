# marketing.py — Sana LinkedIn agent endpoints.
# Approval gate: nothing publishes until approved (or auto_approve explicitly on).
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.agents import marketing_agent as sana
from app.agents.quality import provenance
from app.schemas.marketing import (
    CalendarIdea, GeneratePostRequest, GeneratePostResponse, PublishResult,
    QueueCreate, QueueItem, RewriteRequest, TopicsRequest, TopicsResponse,
)

router = APIRouter(prefix="/agents/marketing", tags=["Marketing Agent · Sana"])


@router.get("/status")
async def status() -> dict:
    live = sana.linkedin_configured()
    return {"agent": "Sana · Marketing & Growth", "linkedin_connected": live,
            "mode": "live" if live else "dummy",
            "note": "Official LinkedIn API only. Token lives in Vercel env, never in chat/GitHub."}


@router.post("/topics", response_model=TopicsResponse)
async def topics(req: TopicsRequest) -> TopicsResponse:
    """Auto topics from the idea profile (+ report findings if provided)."""
    return TopicsResponse(
        source="profile+report" if req.findings else "profile",
        topics=sana.topic_ideas(req.profile, req.findings), provenance=provenance("deterministic", req.profile, sources_count=len(req.findings)))


@router.get("/topics", response_model=TopicsResponse)
async def topics_simple(name: str = "StartPilot", pitch: str = "", customer: str = "",
                        sector: str = "", location: str = "Pune, India") -> TopicsResponse:
    from app.schemas.marketing import StartupProfileIn
    profile = StartupProfileIn(name=name, pitch=pitch, customer=customer,
                               sector=sector, location=location)
    return TopicsResponse(topics=sana.topic_ideas(profile), provenance=provenance("deterministic", profile))


@router.post("/generate-post", response_model=GeneratePostResponse)
async def generate(req: GeneratePostRequest) -> GeneratePostResponse:
    source, variants, note = await sana.generate_posts(req)
    return GeneratePostResponse(source=source, variants=variants, note=note, provenance=provenance(source, req.profile))


@router.post("/rewrite")
async def rewrite(req: RewriteRequest) -> dict:
    text = sana.rewrite_post(req.text, req.tone, req.instruction)
    return {"text": text, "char_count": len(text)}


@router.get("/calendar", response_model=list[CalendarIdea])
async def calendar(name: str = "StartPilot") -> list[CalendarIdea]:
    return sana.calendar_ideas(name)


@router.post("/queue", response_model=QueueItem)
async def queue_add(req: QueueCreate) -> QueueItem:
    return sana.queue_add(req.body, req.scheduled_for, req.auto_approve)


@router.get("/queue", response_model=list[QueueItem])
async def queue_list() -> list[QueueItem]:
    # Serverless has no guaranteed cron: due approved posts publish on check.
    now = datetime.now(timezone.utc).isoformat()
    for item in sana.queue_list():
        if item.status == "approved" and item.scheduled_for and item.scheduled_for <= now:
            await _publish(item)
    return sana.queue_list()


@router.post("/queue/{item_id}/approve", response_model=QueueItem)
async def approve(item_id: int) -> QueueItem:
    item = sana.queue_get(item_id)
    if not item:
        raise HTTPException(404, "Queue item not found")
    return sana.queue_update(item_id, status="approved")


async def _publish(item: QueueItem) -> PublishResult:
    if item.status not in ("approved", "scheduled"):
        raise HTTPException(409, "Approve the post before publishing (approval gate).")
    try:
        mode, post_id, message = await sana.publish_to_linkedin(item.body)
    except Exception as exc:  # LinkedIn API error — surface, don't fake success
        sana.queue_update(item.id, status="failed")
        raise HTTPException(502, f"LinkedIn publish failed: {type(exc).__name__}") from exc
    sana.queue_update(item.id, status="published", mode=mode, linkedin_post_id=post_id,
                      published_at=datetime.now(timezone.utc).isoformat())
    return PublishResult(id=item.id, status="published", mode=mode,
                         linkedin_post_id=post_id, message=message)


@router.post("/queue/{item_id}/publish", response_model=PublishResult)
async def publish(item_id: int) -> PublishResult:
    item = sana.queue_get(item_id)
    if not item:
        raise HTTPException(404, "Queue item not found")
    if item.status == "published":
        return PublishResult(id=item.id, status="published", mode=item.mode or "dummy",
                             linkedin_post_id=item.linkedin_post_id or "",
                             message="Already published.")
    return await _publish(item)


@router.delete("/queue/{item_id}")
async def delete(item_id: int) -> dict:
    if not sana.queue_delete(item_id):
        raise HTTPException(404, "Queue item not found")
    return {"deleted": item_id}
