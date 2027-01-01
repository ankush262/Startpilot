# marketing.py — Sana (Marketing & Growth) LinkedIn agent schemas.
from pydantic import BaseModel, Field


class StartupProfileIn(BaseModel):
    name: str = "StartPilot"
    pitch: str = ""
    problem: str = ""
    solution: str = ""
    customer: str = ""
    sector: str = ""
    stage: str = ""
    location: str = "Pune, India"


class GeneratePostRequest(BaseModel):
    topic: str = Field(default="", max_length=500)
    goal: str = "awareness"  # awareness|engagement|leads|hiring|launch
    tone: str = "founder"  # founder|educational|bold|warm|professional
    audience: str = "founders and students in India"
    profile: StartupProfileIn = StartupProfileIn()
    use_profile: bool = True


class PostVariant(BaseModel):
    kind: str  # story|educational|announcement
    hook: str
    body: str
    hashtags: list[str]
    char_count: int
    best_time_ist: str


class GeneratePostResponse(BaseModel):
    agent: str = "Sana · Marketing & Growth"
    source: str  # llm|template
    variants: list[PostVariant]
    note: str = ""


class RewriteRequest(BaseModel):
    text: str = Field(max_length=5000)
    tone: str = "founder"
    instruction: str = "Make it sharper, keep my voice"


class CalendarIdea(BaseModel):
    day: str
    theme: str
    hook: str
    format: str
    best_time_ist: str


class QueueCreate(BaseModel):
    body: str = Field(max_length=5000)
    scheduled_for: str | None = None  # ISO datetime; None = draft
    auto_approve: bool = False


class QueueItem(BaseModel):
    id: int
    body: str
    status: str  # draft|scheduled|approved|published|failed
    scheduled_for: str | None = None
    linkedin_post_id: str | None = None
    mode: str | None = None  # dummy|live
    created_at: str
    published_at: str | None = None


class PublishResult(BaseModel):
    id: int
    status: str
    mode: str  # dummy|live
    linkedin_post_id: str
    message: str
