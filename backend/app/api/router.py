from fastapi import APIRouter

from app.api.intelligence import router as intelligence_router
from app.api.legal import router as legal_router
from app.api.marketing import router as marketing_router
from app.api.planning import router as planning_router
from app.api.rag import router as rag_router
from app.api.feedback import router as feedback_router
from app.api.social import router as social_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(intelligence_router)
api_router.include_router(rag_router)
api_router.include_router(marketing_router)
api_router.include_router(planning_router)
api_router.include_router(legal_router)
api_router.include_router(feedback_router)
api_router.include_router(social_router)
