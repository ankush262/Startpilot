# Tests for Sana marketing agent: variants, queue gate, dummy publish.
import asyncio
import os

os.environ["MARKETING_DB_PATH"] = "/tmp/test_marketing_queue.sqlite3"
os.environ.pop("LINKEDIN_ACCESS_TOKEN", None)
os.environ.pop("LINKEDIN_PERSON_URN", None)

from app.agents import marketing_agent as sana  # noqa: E402
from app.schemas.marketing import GeneratePostRequest, StartupProfileIn  # noqa: E402


def _req():
    return GeneratePostRequest(
        topic="launching our campus marketplace pilot", goal="launch",
        profile=StartupProfileIn(name="CampusKart", pitch="Campus marketplace for students",
                                 problem="Students waste money each semester",
                                 solution="Verified college-only marketplace",
                                 customer="College students in Pune",
                                 sector="EdTech", stage="Idea / prototype"))


def test_template_variants_three_kinds_with_hashtags():
    variants = sana.template_variants(_req())
    assert [v.kind for v in variants] == ["story", "educational", "announcement"]
    for v in variants:
        assert v.char_count == len(v.body) and v.char_count < 3000
        assert v.hashtags and "#" in v.body
        assert "IST" in v.best_time_ist


def test_calendar_seven_days():
    days = sana.calendar_ideas("CampusKart")
    assert len(days) == 7 and days[0].day == "Monday"


def test_rewrite_adds_cta_and_hashtags():
    out = sana.rewrite_post("We launched today\nIt was hard", "founder", "sharper")
    assert "#" in out and "comment" in out.lower()


def test_queue_approve_publish_dummy_mode():
    if os.path.exists("/tmp/test_marketing_queue.sqlite3"):
        os.remove("/tmp/test_marketing_queue.sqlite3")
    item = sana.queue_add("Hello LinkedIn #BuildInPublic", None, auto_approve=False)
    assert item.status == "draft"
    approved = sana.queue_update(item.id, status="approved")
    assert approved.status == "approved"
    mode, post_id, message = asyncio.run(sana.publish_to_linkedin(approved.body))
    assert mode == "dummy" and post_id.startswith("dummy-")
    assert "Dummy mode" in message
    assert sana.queue_delete(item.id) is True


def test_linkedin_not_configured_without_env():
    assert sana.linkedin_configured() is False


def test_topic_ideas_auto_from_profile_and_findings():
    from app.schemas.marketing import StartupProfileIn
    profile = StartupProfileIn(
        name="CampusKart", pitch="Campus marketplace for students",
        problem="Students waste money each semester",
        solution="Verified college-only marketplace",
        customer="College students in Pune", sector="EdTech",
        stage="Idea / prototype", location="Pune, India",
        revenue_model="Commission on sales")
    topics = sana.topic_ideas(profile, ["WhatsApp groups are the free incumbent"])
    assert 8 <= len(topics) <= 12
    cats = {t.category for t in topics}
    assert {"founder story", "problem education", "build-in-public",
            "customer pain", "market insight", "product update"} <= cats
    assert all(t.title and t.hook and t.angle and t.goal and t.format for t in topics)
    assert any("CampusKart" in t.title for t in topics)
    assert any("research" in t.title.lower() for t in topics)
