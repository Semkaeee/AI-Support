from fastapi import APIRouter

from app.api.v1.endpoints import health, knowledge, requests

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"])
api_router.include_router(requests.router, prefix="/requests", tags=["requests"])