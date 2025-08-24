import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Load environment variables
load_dotenv()

from app.qa.rag_system import RAGSystem

def test_document_processing():
    """Test circular processing and embedding."""
    print("\nTesting document processing...")
    
    # Sample circular text
    circular_text = """
    The Reserve Bank of India hereby specifies that Non-Banking Financial Companies (NBFCs) 
    shall maintain a Liquidity Coverage Ratio (LCR). All non-deposit taking NBFCs with asset 
    size of ₹5000 crore and above, and all deposit taking NBFCs irrespective of their asset 
    size, shall maintain a liquidity buffer in terms of LCR which will promote resilience of 
    NBFCs to potential liquidity disruptions by ensuring that they have sufficient High Quality 
    Liquid Asset (HQLA) to survive any acute liquidity stress scenario lasting for 30 days.
    
    The LCR requirement aims to ensure that NBFCs have sufficient HQLA to survive a significant 
    stress scenario lasting for 30 days. This will promote resilience of NBFCs to potential 
    liquidity disruptions by ensuring they have sufficient HQLA to survive an acute liquidity 
    stress scenario.
    
    For the purpose of LCR, HQLAs mean liquid assets that can be readily sold or immediately 
    converted into cash at little or no loss of value or used as collateral to obtain funds in 
    stress scenarios.
    """
    
    # Sample metadata
    metadata = {
        "title": "Liquidity Coverage Ratio (LCR) for NBFCs",
        "date": "2023-12-01",
        "team_relevance": {
            "treasury": 0.9,
            "risk": 0.8,
            "operations": 0.6,
            "credit": 0.4
        }
    }
    
    try:
        # Initialize RAG system
        rag = RAGSystem(llm_provider="mistral")  # or "openai"
        
        # Process circular
        print("Processing circular...")
        result = rag.process_circular(
            circular_id="TEST001",
            text=circular_text,
            metadata=metadata
        )
        print(f"Processed {result['num_chunks']} chunks")
        
        # Process sections
        print("\nProcessing sections...")
        sections = {
            "introduction": circular_text[:500],
            "requirements": circular_text[500:1000],
            "definitions": circular_text[1000:]
        }
        
        result = rag.process_sections(
            circular_id="TEST001",
            sections=sections,
            metadata=metadata
        )
        print(f"Processed {result['num_chunks']} chunks from {result['num_sections']} sections")
        
    except Exception as e:
        print(f"Error in document processing test: {str(e)}")

def test_querying():
    """Test RAG querying functionality."""
    print("\nTesting RAG queries...")
    
    try:
        # Initialize RAG system
        rag = RAGSystem(llm_provider="openai")  # or "mistral"
        
        # Test queries
        queries = [
            "What is the LCR requirement for NBFCs?",
            "How is HQLA defined in the circular?",
            "What are the compliance requirements for treasury department?"
        ]
        
        for query in queries:
            print(f"\nQuery: {query}")
            
            # Test general query
            result = rag.query(query)
            print(f"Response: {result['response']}")
            print(f"Found {len(result['sources'])} relevant sources")
            
            # Test team-specific query
            team_result = rag.query(query, team="treasury")
            print(f"\nTreasury-specific response: {team_result['response']}")
            
    except Exception as e:
        print(f"Error in querying test: {str(e)}")

def test_team_summaries():
    """Test team-specific summary generation."""
    print("\nTesting team summaries...")
    
    try:
        # Initialize RAG system
        rag = RAGSystem(llm_provider="openai")  # or "mistral"
        
        # Test summary generation for different teams
        teams = ["treasury", "risk", "operations", "credit"]
        
        for team in teams:
            print(f"\nGenerating summary for {team} team...")
            result = rag.get_team_summary(
                circular_id="TEST001",
                team=team
            )
            print(f"Summary: {result['summary']}")
            print(f"Found {len(result['sections'])} relevant sections")
            
    except Exception as e:
        print(f"Error in team summaries test: {str(e)}")

if __name__ == "__main__":
    print("Starting RAG System Tests")
    print("=" * 50)
    
    # Create necessary directories
    Path("data/vectorstore").mkdir(parents=True, exist_ok=True)
    
    # Run tests
    test_document_processing()
    test_querying()
    test_team_summaries()
    
    print("\nTests completed.")
