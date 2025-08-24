from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
import os
import json
from app.scraper.rbi_scraper import RBICircularScraper
from app.pdf.processor import PDFProcessor
from typing import Optional

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="RBI Circular Summarization Bot",
    description="API for processing and querying RBI circulars for NBFCs",
    version="1.0.0"
)

# Initialize components
scraper = RBICircularScraper()
pdf_processor = PDFProcessor()

@app.get("/")
async def root():
    return {"message": "Welcome to RBI Circular Summarization Bot"}

@app.get("/circulars/latest")
async def get_latest_circulars():
    """
    Fetch and process the latest NBFC-related circulars from RBI website.
    Returns a list of circulars with their metadata and local storage paths.
    """
    try:
        circulars = scraper.process_latest_circulars()
        if not circulars:
            return {"message": "No new NBFC-related circulars found", "circulars": []}
        return {"message": "Successfully fetched circulars", "circulars": circulars}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/circulars/{circular_id}/process")
async def process_circular(circular_id: str):
    """
    Process a specific circular's PDF and extract its content and metadata.
    """
    try:
        # Find the PDF path for the given circular_id
        pdf_path = f"data/pdfs/{circular_id}.pdf"
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=404, detail="Circular PDF not found")
        
        # Process the PDF
        metadata = pdf_processor.process_pdf(pdf_path, circular_id)
        if not metadata:
            raise HTTPException(status_code=500, detail="Failed to process PDF")
        
        return {
            "message": "Successfully processed circular",
            "metadata": metadata
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/circulars/{circular_id}/team/{team}")
async def get_team_relevance(circular_id: str, team: str):
    """
    Get team-specific relevance score and content for a circular.
    """
    try:
        metadata_path = f"data/metadata/{circular_id}.json"
        if not os.path.exists(metadata_path):
            raise HTTPException(status_code=404, detail="Circular metadata not found")
        
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        team_relevance = metadata.get("team_relevance", {}).get(team.lower())
        if team_relevance is None:
            raise HTTPException(status_code=400, detail=f"Team '{team}' not recognized")
        
        return {
            "circular_id": circular_id,
            "team": team,
            "relevance_score": team_relevance,
            "sections": metadata.get("sections", {})
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
