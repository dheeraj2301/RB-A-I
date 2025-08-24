from pathlib import Path
import os
from typing import Optional, Set, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "RBI Circular Chatbot"
    
    # Directory Settings
    DATA_DIR: Path = Path("data")
    PDF_DIR: Path = DATA_DIR / "pdfs"
    VECTORSTORE_DIR: Path = DATA_DIR / "vectorstore"
    TRACKING_DIR: Path = DATA_DIR / "tracking"
    
    # LLM Settings
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    MISTRAL_API_KEY: Optional[str] = os.getenv("MISTRAL_API_KEY")
    DEFAULT_LLM_PROVIDER: str = os.getenv("DEFAULT_LLM_PROVIDER", "mistral")
    
    # PDF Processing Settings
    MAX_PDF_SIZE_MB: int = int(os.getenv("MAX_PDF_SIZE_MB", "50"))
    ALLOWED_EXTENSIONS: Set[str] = {"pdf"}
    
    # Vector Store Settings
    COLLECTION_NAME: str = "rbi_circulars"
    
    # Team Settings
    AVAILABLE_TEAMS: List[str] = ["credit", "risk", "operations", "treasury"]

    def setup_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.DATA_DIR.mkdir(exist_ok=True)
        self.PDF_DIR.mkdir(exist_ok=True)
        self.VECTORSTORE_DIR.mkdir(exist_ok=True)
        self.TRACKING_DIR.mkdir(exist_ok=True)

# Create global settings instance
settings = Settings()
settings.setup_directories()
