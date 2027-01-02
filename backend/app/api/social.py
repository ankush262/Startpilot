# social.py — Social Intelligence layer: news/blogs/social/discussions/web.
# Public web results only. No login-walled scraping, no fabricated posts.
# Honest empty state + unknowns when search providers fail.
import re
from collections import Counter
from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.agents.quality import provenance
from app.core.config import get_settings
from app.tools.research_tools import DefaultResearchDataProvider
router=APIRouter(prefix="/agents/social",tags=["Social Intelligence"])
class SocialRequest(BaseModel):
    query:str=""; idea_name:str=""; sector:str=""; customer:str=""; location:str="India"
    competitors:list[str]=Field(default_factory=list)
    source_types:list[str]=Field(default_factory=lambda:["news","blogs","social","discussions","web"])
    max_items:int=Field(default=24,ge=1,le=50)
def classify(url,title=""):
    u=(url or "").lower()
    if any(x in u for x in ["reddit.com","news.ycombinator.com","quora.com","indiehackers.com","producthunt.com"]): return "discussions"
    if any(x in u for x in ["linkedin.com","x.com","twitter.com","facebook.com","instagram.com","youtube.com"]): return "social"
    if any(x in u for x in ["medium.com","substack.com","dev.to","hashnode","blog"]): return "blogs"
    if any(x in u for x in ["news","times","hindu","express","mint","inc42","yourstory","entrackr","techcrunch","reuters","bloomberg"]): return "news"
    return "web"
POS={"growth","launch","funding","profit","success","opportunity","demand","rising","win","best"}
NEG={"fail","loss","complaint","problem","expensive","fraud","decline","risk","challenge","struggle"}
def sentiment(text):
    w=set(re.findall(r"[a-z]+",text.lower())); p=len(w&POS);n=len(w&NEG)
    return ("positive" if p>n else "negative" if n>p else "neutral", round((p-n)/max(1,p+n),2))
@router.get("/status")
async def status():
    s=get_settings(); return {"agent":"Social Intelligence","sources":["news","blogs","social","discussions","web"],
      "search_provider":"serper/tavily if configured, else free public fallback","serper_configured":bool(s.serper_api_key),
      "note":"Public web results only; no login-walled scraping; empty means search failed, not invented news."}
@router.post("/run")
async def run(req:SocialRequest):
    base=req.query.strip() or " ".join(x for x in [req.idea_name,req.sector,req.customer,req.location] if x) or "startup India"
    queries={"news":f"{base} news","blogs":f"{base} blog article insights","social":f"{base} LinkedIn OR Twitter OR YouTube discussion",
      "discussions":f"{base} reddit OR forum OR community discussion","web":base}
    provider=DefaultResearchDataProvider(get_settings()); items=[]; warnings=[]; seen=set()
    for st in req.source_types:
        if st not in queries: continue
        try:
            res=await (provider.search_news(queries[st],6) if st=="news" else provider.search_web(queries[st],6))
            warnings += list(getattr(res,"warnings",[]) or [])
            for it in getattr(res,"items",[]) or []:
                url=it.get("url"); title=(it.get("title") or "").strip()
                if not title or url in seen: continue
                seen.add(url); text=f"{title} {it.get('snippet','')}"
                label,score=sentiment(text); actual=classify(url,title)
                items.append({"title":title,"url":url,"snippet":it.get("snippet",""),"publisher":it.get("publisher"),
                  "published_at":str(it.get("published_at")) if it.get("published_at") else None,
                  "source_type":actual,"requested_type":st,"sentiment":label,"sentiment_score":score,
                  "competitor_mentions":[c for c in req.competitors if c.lower() in text.lower()]})
        except Exception as e: warnings.append(f"{st} search failed: {type(e).__name__}")
    items=items[:req.max_items]
    words=Counter(w for i in items for w in re.findall(r"[a-z]{4,}",(i["title"]+" "+i["snippet"]).lower())
                  if w not in {"with","from","that","this","your","startup","india","about"})
    themes=[w for w,_ in words.most_common(8)]
    counts=Counter(i["sentiment"] for i in items)
    unknowns=[] if items else ["No live results returned — search provider/key may have failed. No news was fabricated; check Serper key in Vercel or retry."]
    if not any(i["source_type"]=="discussions" for i in items): unknowns.append("No public discussion/forum results found for this query.")
    return {"agent":"Social Intelligence","query":base,"items":items,"themes":themes,
      "pain_points":[i["title"] for i in items if i["sentiment"]=="negative"][:5],
      "trending_topics":themes[:5],"sentiment_counts":dict(counts),"warnings":warnings[:8],
      "unknowns":unknowns,"provenance":provenance("deterministic",req,sources_count=len(items),
        confidence=round(min(.85,.2+len(items)*.03),2) if items else 0,
        basis="Confidence reflects number of openable public sources returned; sentiment is keyword-based estimate.")}
