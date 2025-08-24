from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def generate_summary(self, text: str, team_context: Optional[str] = None) -> str:
        """Generate a summary of the given text."""
        pass
    
    @abstractmethod
    def generate_response(self, query: str, context: List[str]) -> str:
        """Generate a response based on the query and context."""
        pass
    
    @abstractmethod
    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for the given texts."""
        pass

class ModelConfig:
    """Configuration for LLM models."""
    
    # OpenAI Models
    OPENAI_COMPLETION_MODEL = "gpt-4-turbo-preview"  # or "gpt-3.5-turbo"
    OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
    
    # Mistral Models
    MISTRAL_COMPLETION_MODEL = "mistral-small-latest"  # or "mistral-small", "mistral-large"
    MISTRAL_EMBEDDING_MODEL = "mistral-embed"
    
    # Chunk sizes
    CHUNK_SIZE = 2000
    CHUNK_OVERLAP = 200
    
    # System prompts for different teams
    TEAM_PROMPTS = {
        "credit": """You are a credit risk analyst at an NBFC. 
        Analyze and summarize the RBI circular focusing on aspects related to:
        - Lending guidelines and restrictions
        - Credit risk assessment
        - Asset classification
        - Provisioning requirements
        - Exposure limits
        Only include information relevant to credit operations.""",
        
        "risk": """You are a risk management specialist at an NBFC.
        Analyze and summarize the RBI circular focusing on aspects related to:
        - Risk management framework
        - Compliance requirements
        - Regulatory reporting
        - Capital adequacy
        - Governance structure
        Only include information relevant to risk management.""",
        
        "operations": """You are an operations manager at an NBFC.
        Analyze and summarize the RBI circular focusing on aspects related to:
        - Operational procedures
        - Process changes
        - Reporting requirements
        - Documentation needs
        - System updates
        Only include information relevant to operations.""",
        
        "treasury": """You are a treasury manager at an NBFC.
        Analyze and summarize the RBI circular focusing on aspects related to:
        - Liquidity management
        - Investment guidelines
        - Asset-liability management
        - Funding restrictions
        - Interest rate related guidelines
        Only include information relevant to treasury operations."""
    }
    
    # RAG prompt template
    RAG_PROMPT_TEMPLATE = """You are an AI assistant helping with understanding RBI circulars for NBFCs.
    Use the following pieces of context to answer the question at the end.
    If you don't know the answer, just say that you don't know. Don't try to make up an answer.
    
    Context:
    {context}
    
    Question: {question}
    
    Answer:"""
