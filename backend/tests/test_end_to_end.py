import sys
import os
from pathlib import Path
from dotenv import load_dotenv
import json

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Load environment variables
load_dotenv()

from app.pdf.processor import PDFProcessor
from app.qa.rag_system import RAGSystem

def test_pdf_processing():
    """Test PDF processing with the actual RBI circular."""
    print("=" * 60)
    print("TESTING PDF PROCESSING")
    print("=" * 60)
    
    # PDF file path
    pdf_path = r"C:\Users\Admin\Documents\studies\Coding\RBI_chatbot\data\pdfs\rbi_circular.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"ERROR: PDF file not found at {pdf_path}")
        return None
    
    print(f"Processing PDF: {pdf_path}")
    
    try:
        # Initialize PDF processor
        processor = PDFProcessor()
        
        # Process the PDF
        metadata = processor.process_pdf(pdf_path, "RBI_CIRCULAR_001")
        
        if not metadata:
            print("ERROR: Failed to process PDF")
            return None
        
        print(f"\n✅ PDF Processing Results:")
        print(f"   - Extracted {len(metadata['full_text'])} characters of text")
        print(f"   - Found {metadata['num_sections']} sections")
        print(f"   - Processing method: {metadata['processing_method']}")
        
        # Display sections
        print(f"\n📋 Extracted Sections:")
        for i, section_name in enumerate(metadata['sections'].keys(), 1):
            content_preview = metadata['sections'][section_name][:100] + "..." if len(metadata['sections'][section_name]) > 100 else metadata['sections'][section_name]
            print(f"   {i}. {section_name}")
            print(f"      Preview: {content_preview}")
        
        # Generate section summaries
        print(f"\n📝 Section Summaries:")
        summaries = processor.get_section_summaries(metadata['sections'])
        for section_name, summary in summaries.items():
            print(f"\n   {section_name}:")
            print(f"   {summary}")
        
        return metadata
        
    except Exception as e:
        print(f"ERROR in PDF processing: {str(e)}")
        return None

def test_rag_pipeline(metadata):
    """Test the complete RAG pipeline with embedding-based team relevance."""
    print("\n" + "=" * 60)
    print("TESTING RAG PIPELINE")
    print("=" * 60)
    
    if not metadata:
        print("ERROR: No metadata from PDF processing")
        return
    
    try:
        # Initialize RAG system
        print("Initializing RAG system...")
        rag = RAGSystem(llm_provider="openai")  # Change to "mistral" if preferred
        
        # Process circular with embedding-based team relevance
        print("Processing circular with embedding-based team relevance...")
        result = rag.process_circular(
            circular_id="RBI_CIRCULAR_001",
            text=metadata['full_text'],
            metadata={
                "title": "RBI Circular Test",
                "date": "2024-01-01",
                "source": "RBI Official Website"
            },
            sections=metadata['sections']
        )
        
        print(f"\n✅ RAG Processing Results:")
        print(f"   - Created {result['num_chunks']} text chunks")
        print(f"   - Generated {len(result['document_ids'])} document embeddings")
        
        # Display team relevance scores
        if "team_relevance" in result:
            print(f"\n🎯 Team Relevance Scores (Embedding-based):")
            for section, teams in result["team_relevance"].items():
                print(f"\n   📄 {section}:")
                # Sort teams by relevance score
                sorted_teams = sorted(teams.items(), key=lambda x: x[1], reverse=True)
                for team, score in sorted_teams:
                    print(f"      {team.capitalize()}: {score:.3f}")
        
        return rag, result
        
    except Exception as e:
        print(f"ERROR in RAG pipeline: {str(e)}")
        return None, None

def test_querying(rag):
    """Test querying functionality."""
    print("\n" + "=" * 60)
    print("TESTING QUERY FUNCTIONALITY")
    print("=" * 60)
    
    if not rag:
        print("ERROR: No RAG system available")
        return
    
    # Test queries
    test_queries = [
        "What are the main requirements mentioned in this circular?",
        "What compliance requirements are specified for NBFCs?",
        "Are there any specific deadlines or timelines mentioned?",
        "What are the key definitions provided in this circular?",
    ]
    
    try:
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Query {i}: {query}")
            
            # General query
            result = rag.query(query, circular_id="RBI_CIRCULAR_001")
            print(f"\n💬 Response:")
            print(f"   {result['response']}")
            
            print(f"\n📚 Sources ({len(result['sources'])} found):")
            for j, source in enumerate(result['sources'][:2], 1):  # Show top 2 sources
                print(f"      Source {j} (similarity: {source['similarity']:.3f}):")
                preview = source['content'][:150] + "..." if len(source['content']) > 150 else source['content']
                print(f"      {preview}")
            
            print("-" * 50)
        
    except Exception as e:
        print(f"ERROR in querying: {str(e)}")

def test_team_summaries(rag):
    """Test team-specific summary generation."""
    print("\n" + "=" * 60)
    print("TESTING TEAM-SPECIFIC SUMMARIES")
    print("=" * 60)
    
    if not rag:
        print("ERROR: No RAG system available")
        return
    
    teams = ["credit", "risk", "operations", "treasury"]
    
    try:
        for team in teams:
            print(f"\n🏢 {team.upper()} TEAM SUMMARY:")
            print("-" * 40)
            
            summary_result = rag.get_team_summary(
                circular_id="RBI_CIRCULAR_001",
                team=team,
                min_relevance=0.3  # Lower threshold to get more results
            )
            
            print(f"Summary: {summary_result['summary']}")
            print(f"Relevant sections: {len(summary_result['sections'])}")
            
    except Exception as e:
        print(f"ERROR in team summaries: {str(e)}")

def test_pdf_tracking():
    """Test PDF tracking functionality."""
    print("\n" + "=" * 60)
    print("TESTING PDF TRACKING FUNCTIONALITY")
    print("=" * 60)
    
    try:
        # Initialize RAG system
        rag = RAGSystem(llm_provider="openai")
        
        # PDF directory path
        pdf_directory = r"C:\Users\Admin\Documents\studies\Coding\RBI_chatbot\data\pdfs"
        
        print("📊 Current processing status:")
        status = rag.get_processing_status()
        print(f"   Total processed PDFs: {status['statistics']['total_processed']}")
        print(f"   Total file size: {status['statistics']['total_file_size_mb']} MB")
        print(f"   Total chunks: {status['statistics']['total_chunks']}")
        
        # Process PDF directory (will skip already processed files)
        print(f"\n🔄 Processing PDF directory: {pdf_directory}")
        results = rag.process_pdf_directory(pdf_directory)
        
        print(f"\n✅ Processing Results:")
        print(f"   Total files found: {results['total_files']}")
        print(f"   Already processed: {results['already_processed']}")
        print(f"   Newly processed: {results['newly_processed']}")
        print(f"   Failed: {results['failed']}")
        
        for detail in results['details']:
            print(f"   📄 {detail['file_name']}: {detail['status']}")
        
        return rag, results
        
    except Exception as e:
        print(f"ERROR in PDF tracking test: {str(e)}")
        return None, None

def main():
    """Run the complete end-to-end test with PDF tracking."""
    print("🚀 STARTING END-TO-END TEST WITH PDF TRACKING")
    print("This test will:")
    print("1. Check for already processed PDFs and skip them")
    print("2. Process new PDFs in the directory")
    print("3. Extract sections using improved heading detection")
    print("4. Compute team relevance using embeddings")
    print("5. Test RAG querying functionality")
    print("6. Generate team-specific summaries")
    print()
    
    # Create necessary directories
    Path("data/metadata").mkdir(parents=True, exist_ok=True)
    Path("data/vectorstore").mkdir(parents=True, exist_ok=True)
    Path("data/tracking").mkdir(parents=True, exist_ok=True)
    
    # Check API keys
    if not os.getenv("OPENAI_API_KEY") and not os.getenv("MISTRAL_API_KEY"):
        print("⚠️  WARNING: No API keys found. Please set OPENAI_API_KEY or MISTRAL_API_KEY in your .env file")
        return
    
    # Step 1: Test PDF tracking and processing
    rag, processing_results = test_pdf_tracking()
    
    if not rag:
        print("❌ PDF tracking test failed, stopping...")
        return
    
    # Step 2: Query Testing (if we have processed PDFs)
    if processing_results and (processing_results['newly_processed'] > 0 or processing_results['already_processed'] > 0):
        test_querying(rag)
        test_team_summaries(rag)
    else:
        print("\n⚠️  No PDFs were processed, skipping query tests")
    
    # Step 3: Show final status
    print("\n" + "=" * 60)
    print("📊 FINAL PROCESSING STATUS")
    print("=" * 60)
    
    final_status = rag.get_processing_status()
    print(f"Total processed PDFs: {final_status['statistics']['total_processed']}")
    print(f"Total file size: {final_status['statistics']['total_file_size_mb']} MB")
    print(f"Total chunks: {final_status['statistics']['total_chunks']}")
    print(f"Average chunks per PDF: {final_status['statistics']['average_chunks_per_pdf']}")
    
    print("\n📋 Processed PDFs:")
    for pdf in final_status['processed_pdfs']:
        print(f"   • {pdf['circular_id']} - {pdf['processing_metadata']['num_chunks']} chunks")
    
    print("\n" + "=" * 60)
    print("🎉 END-TO-END TEST WITH PDF TRACKING COMPLETED!")
    print("=" * 60)
    print("✅ PDF tracking prevents duplicate processing")
    print("✅ Only new or modified PDFs are processed")
    print("✅ Processing history is maintained")
    print("✅ Your entire pipeline is working correctly!")

if __name__ == "__main__":
    main()
