import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Load environment variables
load_dotenv()

from app.llm import LLMFactory

def test_summarization(provider_name: str = "openai"):
    """Test PDF summarization with the specified provider."""
    print(f"\nTesting summarization with {provider_name}...")
    
    # Sample text for testing
    test_text = """
    The Reserve Bank of India hereby specifies that Non-Banking Financial Companies (NBFCs) 
    shall maintain a Liquidity Coverage Ratio (LCR). All non-deposit taking NBFCs with asset 
    size of ₹5000 crore and above, and all deposit taking NBFCs irrespective of their asset 
    size, shall maintain a liquidity buffer in terms of LCR which will promote resilience of 
    NBFCs to potential liquidity disruptions by ensuring that they have sufficient High Quality 
    Liquid Asset (HQLA) to survive any acute liquidity stress scenario lasting for 30 days.
    """
    
    try:
        # Create LLM provider
        provider = LLMFactory.create_provider(provider_name)
        
        # Test general summary
        print("\nGenerating general summary...")
        summary = provider.generate_summary(test_text)
        print(f"Summary:\n{summary}")
        
        # Test team-specific summaries
        for team in ["credit", "risk", "treasury", "operations"]:
            print(f"\nGenerating {team} team summary...")
            team_summary = provider.generate_summary(test_text, team)
            print(f"{team.capitalize()} Summary:\n{team_summary}")
            
    except Exception as e:
        print(f"Error during summarization test: {str(e)}")

def test_qa(provider_name: str = "openai"):
    """Test Q&A functionality with the specified provider."""
    print(f"\nTesting Q&A with {provider_name}...")
    
    # Sample context for testing
    context = [
        """NBFCs shall maintain a Liquidity Coverage Ratio (LCR). All non-deposit taking NBFCs 
        with asset size of ₹5000 crore and above must maintain a liquidity buffer.""",
        
        """The LCR requirement aims to promote resilience of NBFCs to potential liquidity 
        disruptions by ensuring sufficient High Quality Liquid Asset (HQLA)."""
    ]
    
    # Test questions
    questions = [
        "What is the minimum asset size requirement for non-deposit taking NBFCs to maintain LCR?",
        "What is the purpose of the LCR requirement?",
    ]
    
    try:
        # Create LLM provider
        provider = LLMFactory.create_provider(provider_name)
        
        # Test Q&A
        for question in questions:
            print(f"\nQuestion: {question}")
            answer = provider.generate_response(question, context)
            print(f"Answer: {answer}")
            
    except Exception as e:
        print(f"Error during Q&A test: {str(e)}")

def test_embeddings(provider_name: str = "openai"):
    """Test embedding generation with the specified provider."""
    print(f"\nTesting embedding generation with {provider_name}...")
    
    # Sample texts for testing
    texts = [
        "NBFCs shall maintain a Liquidity Coverage Ratio (LCR).",
        "The LCR requirement aims to promote resilience of NBFCs."
    ]
    
    try:
        # Create LLM provider
        provider = LLMFactory.create_provider(provider_name)
        
        # Generate embeddings
        embeddings = provider.get_embeddings(texts)
        
        print(f"Generated {len(embeddings)} embeddings")
        print(f"Embedding dimension: {len(embeddings[0])}")
        
    except Exception as e:
        print(f"Error during embedding test: {str(e)}")

if __name__ == "__main__":
    print("Starting LLM Integration Tests")
    print("=" * 50)
    
    # Test with OpenAI
    # if os.getenv("OPENAI_API_KEY"):
    #     test_summarization("openai")
    #     test_qa("openai")
    #     test_embeddings("openai")
    # else:
    #     print("\nSkipping OpenAI tests - API key not found")
    
    # Test with Mistral
    if os.getenv("MISTRAL_API_KEY"):
        test_summarization("mistral")
        test_qa("mistral")
        test_embeddings("mistral")
    else:
        print("\nSkipping Mistral tests - API key not found")
    
    print("\nTests completed.")
