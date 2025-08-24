from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from app.core.config import settings
from app.models.qa.rag_system import RAGSystem
import shutil
from pathlib import Path

router = APIRouter()

# Pydantic models for request/response
class CircularResponse(BaseModel):
    circular_id: str
    status: str
    num_chunks: Optional[int] = None
    num_sections: Optional[int] = None
    team_relevance: Optional[dict] = None

class ProcessingStatus(BaseModel):
    total_files: int
    processed_files: int
    failed_files: int
    details: List[CircularResponse]

class CircularSummary(BaseModel):
    circular_id: str
    summary: str
    metadata: dict

@router.post("/upload", response_model=CircularResponse)
async def upload_circular(
    file: UploadFile = File(...),
    rag_system: RAGSystem = Depends(lambda: RAGSystem(llm_provider="mistral", embedding_provider="local"))
):
    """Upload and process a new circular PDF."""
    try:
        # Validate file extension
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        # Generate circular ID from filename
        circular_id = Path(file.filename).stem.upper()
        file_path = settings.PDF_DIR / file.filename
        
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process the PDF
        result = rag_system.process_pdf_file(str(file_path), circular_id)
        
        if result["status"] == "already_processed":
            return CircularResponse(
                circular_id=circular_id,
                status="already_processed",
                **result.get("existing_metadata", {})
            )
        
        return CircularResponse(
            circular_id=circular_id,
            status="processed",
            num_chunks=result["result"]["num_chunks"],
            num_sections=result["pdf_metadata"]["num_sections"],
            team_relevance=result["result"].get("team_relevance", {})
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status", response_model=ProcessingStatus)
async def get_processing_status(
    rag_system: RAGSystem = Depends(lambda: RAGSystem(llm_provider="mistral", embedding_provider="local"))
):
    """Get status of all processed circulars."""
    try:
        status = rag_system.get_processing_status()
        stats = status.get("statistics", {})
        pdfs = status.get("processed_pdfs", [])
        
        return ProcessingStatus(
            total_files=stats.get("total_processed", 0),
            processed_files=stats.get("total_processed", 0),
            failed_files=0,  # We'll implement error tracking later
            details=[
                CircularResponse(
                    circular_id=pdf["circular_id"],
                    status="processed",
                    num_chunks=pdf.get("processing_metadata", {}).get("num_chunks", 0),
                    num_sections=pdf.get("processing_metadata", {}).get("num_sections", 0)
                )
                for pdf in pdfs
            ]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reprocess/{circular_id}", response_model=CircularResponse)
async def reprocess_circular(
    circular_id: str,
    rag_system: RAGSystem = Depends(lambda: RAGSystem(llm_provider="mistral", embedding_provider="local"))
):
    """Force reprocessing of a specific circular."""
    try:
        # Find the PDF file
        pdf_files = list(settings.PDF_DIR.glob(f"{circular_id.lower()}.*"))
        if not pdf_files:
            raise HTTPException(status_code=404, detail="Circular PDF not found")
        
        # Reprocess the PDF
        result = rag_system.reprocess_pdf(circular_id, str(pdf_files[0]))
        
        return CircularResponse(
            circular_id=circular_id,
            status="reprocessed",
            num_chunks=result["result"]["num_chunks"],
            num_sections=result["pdf_metadata"]["num_sections"],
            team_relevance=result["result"].get("team_relevance", {})
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/latest/summary", response_model=CircularSummary)
async def get_latest_circular_summary(
    rag_system: RAGSystem = Depends(lambda: RAGSystem(llm_provider="mistral", embedding_provider="local"))
):
    """Get a comprehensive summary of the most recently processed circular."""
    try:
        # Get detailed logging
        import logging
        logger = logging.getLogger(__name__)
        logger.info("Getting latest circular summary")
        
        # Get the summary
        result = rag_system.get_latest_circular_summary()
        logger.info(f"Result from get_latest_circular_summary: {result}")
        
        if "error" in result:
            logger.error(f"Error in result: {result['error']}")
            raise HTTPException(status_code=404, detail=result["error"])
            
        # Validate response structure
        if "circular_id" not in result or "summary" not in result or "metadata" not in result:
            logger.error(f"Invalid response structure: {result}")
            raise HTTPException(status_code=500, detail="Invalid response structure from RAG system")
        
        # Return the summary
        return CircularSummary(
            circular_id=result["circular_id"],
            summary=result["summary"],
            metadata=result["metadata"]
        )
        
    except Exception as e:
        import traceback
        logger = logging.getLogger(__name__)
        logger.error(f"Error getting latest circular summary: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/team/{team_name}", response_model=List[CircularResponse])
async def get_team_circulars(
    team_name: str,
    min_relevance: float = 0.5,
    rag_system: RAGSystem = Depends(lambda: RAGSystem(llm_provider="mistral", embedding_provider="local"))
):
    """Get circulars relevant to a specific team."""
    if team_name not in settings.AVAILABLE_TEAMS:
        raise HTTPException(status_code=400, detail="Invalid team name")
    
    try:
        # Get team-specific circulars
        status = rag_system.get_processing_status()
        team_circulars = []
        
        for pdf in status["processed_pdfs"]:
            # Check team relevance
            relevance = pdf["processing_metadata"].get("team_relevance", {}).get(team_name, 0)
            if relevance >= min_relevance:
                team_circulars.append(
                    CircularResponse(
                        circular_id=pdf["circular_id"],
                        status="processed",
                        num_chunks=pdf["processing_metadata"]["num_chunks"],
                        num_sections=pdf["processing_metadata"].get("num_sections", 0),
                        team_relevance={team_name: relevance}
                    )
                )
        
        return team_circulars
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
