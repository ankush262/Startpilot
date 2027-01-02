# feedback.py — teammate result feedback (helpful/not + note), sqlite ephemeral.
import os, sqlite3
from datetime import datetime, timezone
from fastapi import APIRouter
from pydantic import BaseModel, Field
router=APIRouter(prefix="/agents/feedback",tags=["Feedback"])
DB=os.environ.get("FEEDBACK_DB_PATH","/tmp/startpilot_feedback.sqlite3")
class FeedbackIn(BaseModel):
    teammate:str; helpful:bool; note:str=Field(default="",max_length=1000); context:str=""
def _db():
    c=sqlite3.connect(DB);c.execute("CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY,teammate TEXT,helpful INT,note TEXT,context TEXT,created_at TEXT)");return c
@router.post("")
async def add(f:FeedbackIn):
    c=_db();cur=c.execute("INSERT INTO feedback(teammate,helpful,note,context,created_at) VALUES(?,?,?,?,?)",(f.teammate,int(f.helpful),f.note,f.context,datetime.now(timezone.utc).isoformat()));c.commit();return {"id":cur.lastrowid,"stored":True}
@router.get("")
async def list_feedback():
    c=_db();rows=c.execute("SELECT id,teammate,helpful,note,context,created_at FROM feedback ORDER BY id DESC LIMIT 100").fetchall()
    return [{"id":r[0],"teammate":r[1],"helpful":bool(r[2]),"note":r[3],"context":r[4],"created_at":r[5]} for r in rows]
