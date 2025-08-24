from fastapi import APIRouter
from .endpoints import circulars, chat, teams

api_router = APIRouter()

# Include routers for different endpoints
api_router.include_router(circulars.router, prefix="/circulars", tags=["circulars"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(teams.router, prefix="/teams", tags=["teams"])
