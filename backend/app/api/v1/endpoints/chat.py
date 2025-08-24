from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from pydantic import BaseModel
from app.core.config import settings
from app.models.qa.rag_system import RAGSystem

router = APIRouter()

class ChatQuery(BaseModel):
    query: str
    team: Optional[str] = None
    circular_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    sources: List[dict]
    team_context: Optional[str] = None

@router.post("/query", response_model=ChatResponse)
async def chat_query(
    query: ChatQuery,
    rag_system: RAGSystem = Depends(lambda: RAGSystem(llm_provider="mistral", embedding_provider="local"))
):
    """Query the chatbot about RBI circulars."""
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"Received chat query: {query.query}")
        logger.info(f"Team context: {query.team}")
        
        # Validate input
        if not query.query.strip():
            logger.error("Empty query received")
            raise HTTPException(status_code=400, detail="Query cannot be empty")
            
        if query.team and query.team not in ["risk", "credit", "operations", "treasury"]:
            logger.error(f"Invalid team specified: {query.team}")
            raise HTTPException(status_code=400, detail="Invalid team specified")
        
        # Process query (circular_id is optional)
        logger.info("Sending query to RAG system")
        result = rag_system.query(
            query=query.query,
            team=query.team
        )
        logger.info("Received response from RAG system")
        
        # Format response
        response = ChatResponse(
            response=result["response"],
            sources=result["sources"],
            team_context=query.team
        )
        
        return response
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/teams")
async def get_available_teams():
    """Get list of available teams for context filtering."""
    return {"teams": settings.AVAILABLE_TEAMS}
