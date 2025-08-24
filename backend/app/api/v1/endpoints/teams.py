from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from pydantic import BaseModel
from app.core.config import settings
from app.models.qa.rag_system import RAGSystem

router = APIRouter()

class TeamSummary(BaseModel):
    team: str
    summary: str
    relevant_sections: List[dict]

@router.get("/{team_name}/summary/{circular_id}", response_model=TeamSummary)
async def get_team_summary(
    team_name: str,
    circular_id: str,
    min_relevance: float = 0.3,
    rag_system: RAGSystem = Depends(lambda: RAGSystem("mistral"))
):
    """Get team-specific summary for a circular."""
    if team_name not in settings.AVAILABLE_TEAMS:
        raise HTTPException(status_code=400, detail="Invalid team name")
    
    try:
        result = rag_system.get_team_summary(
            circular_id=circular_id,
            team=team_name,
            min_relevance=min_relevance
        )
        
        return TeamSummary(
            team=team_name,
            summary=result["summary"],
            relevant_sections=result["sections"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[str])
async def list_teams():
    """Get list of available teams."""
    return settings.AVAILABLE_TEAMS
