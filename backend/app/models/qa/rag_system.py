from typing import List, Dict, Optional, Any
from pathlib import Path
import logging
from datetime import datetime

from ..embeddings.document_processor import DocumentProcessor
from ..embeddings.vector_store import VectorStore
from ..llm.factory import LLMFactory
from ..llm.base import LLMProvider
from ..tracking.pdf_tracker import PDFTracker

class RAGSystem:
    """
    Retrieval-Augmented Generation system for circular Q&A.
    Combines document processing, vector storage, and LLM components.
    """
    
    def __init__(
        self,
        llm_provider: str = "openai",
        persist_directory: str = "data/vectorstore",
        collection_name: str = "rbi_circulars",
        embedding_provider: str = "local"
    ):
        # Initialize components
        self.doc_processor = DocumentProcessor()
        self.llm = LLMFactory.create_provider(llm_provider)
        self.embedding_model = LLMFactory.create_provider(embedding_provider)
        self.pdf_tracker = PDFTracker()
        self.logger = logging.getLogger(__name__)
        
        # Initialize vector store
        self.vector_store = VectorStore(
            persist_directory=persist_directory,
            collection_name=collection_name
        )

    def embed_sections(self, sections: Dict[str, str]) -> Dict[str, List[float]]:
        """
        Generate embeddings for all sections in a self-contained manner.
        
        Args:
            sections: Dictionary of section name to content
            
        Returns:
            Dictionary mapping section names to their embeddings
        """
        try:
            section_embeddings = {}
            
            for section_name, section_content in sections.items():
                if section_content.strip():  # Only embed non-empty sections
                    embedding = self.embedding_model.get_embeddings([section_content])[0]
                    section_embeddings[section_name] = embedding
            
            self.logger.info(f"Generated embeddings for {len(section_embeddings)} sections")
            return section_embeddings
            
        except Exception as e:
            self.logger.error(f"Error generating section embeddings: {str(e)}")
            raise

    def compute_team_relevance(self, sections: Dict[str, str], team_domains: Dict[str, str]) -> Dict[str, Dict[str, float]]:
        """
        Compute team relevance using embedding similarity instead of keyword matching.
        
        Args:
            sections: Dictionary of section name to content
            team_domains: Dictionary of team name to domain description
            
        Returns:
            Dictionary mapping section names to team relevance scores
        """
        try:
            # Get embeddings for team domain descriptions
            team_descriptions = list(team_domains.values())
            team_embeddings = self.embedding_model.get_embeddings(team_descriptions)
            team_names = list(team_domains.keys())
            
            section_relevance = {}
            
            for section_name, section_content in sections.items():
                # Get embedding for this section
                section_embedding = self.embedding_model.get_embeddings([section_content])[0]
                
                # Compute similarity with each team domain
                team_scores = {}
                for i, team_name in enumerate(team_names):
                    # Compute cosine similarity
                    similarity = self._cosine_similarity(section_embedding, team_embeddings[i])
                    team_scores[team_name] = max(0.0, similarity)  # Ensure non-negative
                
                section_relevance[section_name] = team_scores
            
            return section_relevance
            
        except Exception as e:
            self.logger.error(f"Error computing team relevance: {str(e)}")
            raise

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity between two vectors."""
        import math
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a * a for a in vec1))
        magnitude2 = math.sqrt(sum(a * a for a in vec2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0
        
        return dot_product / (magnitude1 * magnitude2)

    def _flatten_team_relevance(self, team_relevance: Dict[str, Dict[str, float]]) -> Dict[str, float]:
        """
        Flatten nested team relevance dictionary for ChromaDB compatibility.
        
        Args:
            team_relevance: Nested dictionary of section -> team -> score
            
        Returns:
            Flattened dictionary with keys like "section_name__team_name"
        """
        flattened = {}
        for section_name, team_scores in team_relevance.items():
            for team_name, score in team_scores.items():
                key = f"{section_name}__{team_name}_relevance"
                flattened[key] = float(score)
        return flattened

    def process_circular(
        self,
        circular_id: str,
        text: str,
        metadata: Dict,
        sections: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Process a circular for RAG system with embedding-based team relevance.
        
        Args:
            circular_id: Unique identifier for the circular
            text: The circular text content
            metadata: Additional metadata about the circular
            sections: Optional pre-extracted sections
            
        Returns:
            Dictionary containing processing results
        """
        try:
            team_relevance = {}
            
            # If sections are provided, use them and compute team relevance
            if sections:
                # Import here to avoid circular imports
                from ..pdf.processor import PDFProcessor
                processor = PDFProcessor()
                team_domains = processor.get_team_domain_descriptions()
                
                # Compute team relevance using embeddings
                team_relevance = self.compute_team_relevance(sections, team_domains)
                
                # Flatten team relevance for ChromaDB compatibility
                flattened_relevance = self._flatten_team_relevance(team_relevance)
                
                # Debug team relevance
                self.logger.info(f"Original team relevance: {team_relevance}")
                self.logger.info(f"Flattened team relevance: {flattened_relevance}")
                
                # Add flattened team relevance to metadata
                metadata.update(flattened_relevance)
                metadata["sections_json"] = str(sections)  # Store sections as string
            
            # Process document into chunks
            documents = self.doc_processor.process_circular(
                circular_id=circular_id,
                text=text,
                metadata=metadata
            )
            
            self.logger.info(f"Created {len(documents)} chunks for processing")
            
            # Generate embeddings for all chunks
            texts = [doc.page_content for doc in documents]
            
            try:
                embeddings = self.embedding_model.get_embeddings(texts)
                self.logger.info(f"Generated {len(embeddings)} embeddings")
                
                # Store in vector store
                # Debug logging
                self.logger.info(f"Storing {len(documents)} documents with metadata")
                for doc in documents:
                    self.logger.info(f"Document metadata: {doc.metadata}")
                
                # Add documents to vector store
                self.logger.info("About to store documents in vector store")
                ids = self.vector_store.add_documents(
                    documents=documents,
                    embeddings=embeddings
                )
                self.logger.info(f"Successfully stored {len(ids)} documents in vector store")
                
                # Verify documents were stored
                try:
                    collection_info = self.vector_store.collection.count()
                    self.logger.info(f"Collection now contains {collection_info} documents")
                    
                    # Get a sample document to verify
                    sample = self.vector_store.collection.get(limit=1)
                    if sample and sample.get("ids"):
                        self.logger.info(f"Sample document ID: {sample['ids'][0]}")
                    else:
                        self.logger.warning("No documents found in collection after adding")
                except Exception as e:
                    self.logger.error(f"Error verifying document storage: {str(e)}")
                
            except Exception as e:
                self.logger.error(f"Error in embedding/storage: {str(e)}")
                raise
            
            return {
                "circular_id": circular_id,
                "num_chunks": len(documents),
                "document_ids": ids,
                "team_relevance": team_relevance  # Return original nested format for display
            }
            
        except Exception as e:
            self.logger.error(f"Error processing circular {circular_id}: {str(e)}")
            raise

    def process_sections(
        self,
        circular_id: str,
        sections: Dict[str, str],
        metadata: Dict
    ) -> Dict[str, Any]:
        """
        Process circular sections separately.
        
        Args:
            circular_id: Unique identifier for the circular
            sections: Dictionary mapping section names to their text content
            metadata: Additional metadata about the sections
            
        Returns:
            Dictionary containing processing results
        """
        try:
            all_documents = []
            all_texts = []
            
            # Process each section
            for section_name, section_text in sections.items():
                documents = self.doc_processor.process_section(
                    circular_id=circular_id,
                    section_name=section_name,
                    text=section_text,
                    metadata=metadata
                )
                all_documents.extend(documents)
                all_texts.extend([doc.page_content for doc in documents])
            
            # Generate embeddings for all chunks
            embeddings = self.embedding_model.get_embeddings(all_texts)
            
            # Store in vector store
            ids = self.vector_store.add_documents(
                documents=all_documents,
                embeddings=embeddings
            )
            
            return {
                "circular_id": circular_id,
                "num_sections": len(sections),
                "num_chunks": len(all_documents),
                "document_ids": ids
            }
            
        except Exception as e:
            self.logger.error(
                f"Error processing sections for circular {circular_id}: {str(e)}"
            )
            raise

    def query(
        self,
        query: str,
        team: Optional[str] = None,
        circular_id: Optional[str] = None,
        n_results: int = 5
    ) -> Dict[str, Any]:
        """
        Query the RAG system.
        
        Args:
            query: User's question
            team: Optional team context
            circular_id: Optional specific circular to query
            n_results: Number of similar documents to retrieve
            
        Returns:
            Dictionary containing query results and response
        """
        try:
            # Log query parameters for debugging
            self.logger.info(f"Processing query: {query}")
            self.logger.info(f"Team context: {team}")
            self.logger.info(f"Circular ID: {circular_id}")
            
            # Generate query embedding
            query_embedding = self.embedding_model.get_embeddings([query])[0]
            
            # Completely disable filtering for now
            filter_dict = None
            self.logger.info("Team filtering completely disabled to ensure basic query functionality")
            
            # Search similar documents using ChromaDB
            self.logger.info(f"Querying ChromaDB with filter: {filter_dict}")
            
            # Debug: List all available IDs in the collection
            try:
                all_ids = self.vector_store.collection.get()
                self.logger.info(f"Total documents in collection: {len(all_ids.get('ids', []))}")
                self.logger.info(f"Sample IDs: {all_ids.get('ids', [])[:5]}")
            except Exception as e:
                self.logger.error(f"Error getting all IDs: {str(e)}")
            
            # Perform the query
            results = self.vector_store.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=filter_dict if filter_dict else None
            )
            
            # Log detailed results
            self.logger.info(f"Query returned {len(results['ids'][0]) if results['ids'] and results['ids'][0] else 0} results")
            if results['ids'] and results['ids'][0]:
                self.logger.info(f"First result ID: {results['ids'][0][0]}")
                self.logger.info(f"First result distance: {results['distances'][0][0]}")
            else:
                self.logger.warning("No results found for query")
            
            if not results["documents"] or not results["documents"][0]:
                return {
                    "query": query,
                    "response": "No relevant information found in the circulars.",
                    "sources": [],
                    "team_context": team if team else "general"
                }
            
            # Format context for LLM
            context_texts = results["documents"][0]
            sources = []
            
            for doc, meta, distance in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            ):
                # Add to sources with metadata
                sources.append({
                    "content": doc,
                    "metadata": meta,
                    "similarity": 1 - distance  # Convert distance to similarity score
                })
            
            # Join context texts
            context = "\n\n".join(context_texts)
            
            # Generate response using retrieved context
            prompt = f"""Based on the following context from RBI circulars, answer the question.
            If the answer cannot be found in the context, say that you don't have enough information.
            
            Context:
            {context}
            
            Question: {query}
            
            Answer:"""
            
            response = self.llm.generate_response(prompt, context_texts)
            
            return {
                "query": query,
                "response": response,
                "sources": sources,
                "team_context": team if team else "general"
            }
            
        except Exception as e:
            self.logger.error(f"Error processing query: {str(e)}")
            self.logger.exception("Full traceback:")
            return {
                "query": query,
                "response": f"Error processing query: {str(e)}",
                "sources": [],
                "team_context": team if team else "general"
            }

    def get_team_summary(
        self,
        circular_id: str,
        team: str,
        min_relevance: float = 0.5
    ) -> Dict[str, Any]:
        """
        Generate a team-specific summary for a circular.
        
        Args:
            circular_id: ID of the circular
            team: Team name
            min_relevance: Minimum relevance score for team-specific content
            
        Returns:
            Dictionary containing the summary and relevant sections
        """
        try:
            # Get team-specific documents
            documents = self.vector_store.get_documents_by_team(
                team=team,
                min_relevance=min_relevance
            )
            
            if not documents:
                return {
                    "circular_id": circular_id,
                    "team": team,
                    "summary": "No relevant content found for this team.",
                    "sections": []
                }
            
            # Combine relevant content
            content = "\n\n".join([doc.page_content for doc in documents])
            
            # Generate team-specific summary
            summary = self.llm.generate_summary(content, team)
            
            return {
                "circular_id": circular_id,
                "team": team,
                "summary": summary,
                "sections": [
                    {
                        "content": doc.page_content,
                        "metadata": doc.metadata
                    }
                    for doc in documents
                ]
            }
            
        except Exception as e:
            self.logger.error(
                f"Error generating summary for team {team}, "
                f"circular {circular_id}: {str(e)}"
            )
            raise

    def process_pdf_file(self, pdf_path: str, circular_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a PDF file with tracking to avoid duplicate processing.
        
        Args:
            pdf_path: Path to the PDF file
            circular_id: Optional circular ID (will be generated from filename if not provided)
            
        Returns:
            Dictionary containing processing results
        """
        try:
            # Generate circular_id from filename if not provided
            if not circular_id:
                circular_id = Path(pdf_path).stem.upper()
            
            # Check if PDF is already processed
            is_processed, existing_metadata = self.pdf_tracker.is_pdf_processed(pdf_path, circular_id)
            
            if is_processed:
                self.logger.info(f"PDF {circular_id} already processed, skipping...")
                return {
                    "circular_id": circular_id,
                    "status": "already_processed",
                    "existing_metadata": existing_metadata
                }
            
            # Process PDF
            from ..pdf.processor import PDFProcessor
            processor = PDFProcessor()
            metadata = processor.process_pdf(pdf_path, circular_id)
            
            if not metadata:
                raise Exception("Failed to process PDF")
            
            # Process with RAG system
            result = self.process_circular(
                circular_id=circular_id,
                text=metadata['full_text'],
                metadata={
                    "circular_id": circular_id,  # Store circular_id directly in metadata
                    "title": f"RBI Circular {circular_id}",
                    "source_file": pdf_path,
                    "processed_at": datetime.utcnow().isoformat()
                },
                sections=metadata['sections']
            )
            
            # Mark as processed in tracker
            tracking_metadata = {
                "num_chunks": result["num_chunks"],
                "num_sections": metadata["num_sections"],
                "processing_method": metadata["processing_method"],
                "document_ids": result["document_ids"]
            }
            
            self.pdf_tracker.mark_pdf_processed(pdf_path, circular_id, tracking_metadata)
            
            return {
                "circular_id": circular_id,
                "status": "newly_processed",
                "result": result,
                "pdf_metadata": metadata
            }
            
        except Exception as e:
            self.logger.error(f"Error processing PDF file {pdf_path}: {str(e)}")
            raise

    def process_pdf_directory(self, pdf_directory: str) -> Dict[str, Any]:
        """
        Process all PDF files in a directory, skipping already processed ones.
        
        Args:
            pdf_directory: Directory containing PDF files
            
        Returns:
            Dictionary containing processing results for all PDFs
        """
        try:
            # Scan directory for PDFs
            pdf_files = self.pdf_tracker.scan_pdf_directory(pdf_directory)
            
            results = {
                "total_files": len(pdf_files),
                "already_processed": 0,
                "newly_processed": 0,
                "failed": 0,
                "details": []
            }
            
            for pdf_info in pdf_files:
                try:
                    if pdf_info["is_processed"]:
                        self.logger.info(f"Skipping already processed: {pdf_info['file_name']}")
                        results["already_processed"] += 1
                        results["details"].append({
                            "file_name": pdf_info["file_name"],
                            "status": "skipped_already_processed"
                        })
                    else:
                        self.logger.info(f"Processing new PDF: {pdf_info['file_name']}")
                        result = self.process_pdf_file(
                            pdf_info["file_path"],
                            pdf_info["circular_id"]
                        )
                        results["newly_processed"] += 1
                        results["details"].append({
                            "file_name": pdf_info["file_name"],
                            "status": "newly_processed",
                            "result": result
                        })
                        
                except Exception as e:
                    self.logger.error(f"Failed to process {pdf_info['file_name']}: {str(e)}")
                    results["failed"] += 1
                    results["details"].append({
                        "file_name": pdf_info["file_name"],
                        "status": "failed",
                        "error": str(e)
                    })
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error processing PDF directory {pdf_directory}: {str(e)}")
            raise

    def get_processing_status(self) -> Dict[str, Any]:
        """Get comprehensive status of all processed PDFs."""
        try:
            stats = self.pdf_tracker.get_processing_stats()
            processed_pdfs = self.pdf_tracker.get_processed_pdfs()
            
            return {
                "statistics": stats,
                "processed_pdfs": processed_pdfs
            }
            
        except Exception as e:
            self.logger.error(f"Error getting processing status: {str(e)}")
            raise

    def get_latest_circular_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the most recently processed circular.
        
        Returns:
            Dictionary containing the summary and metadata of the latest circular
        """
        try:
            # Get all processed PDFs
            self.logger.info("Getting processing status...")
            status = self.get_processing_status()
            self.logger.info(f"Processing status: {status}")
            
            processed_pdfs = status.get("processed_pdfs", [])
            
            if not processed_pdfs:
                return {
                    "error": "No circulars found in the system"
                }
            
            # Sort by processing time and get the latest
            self.logger.info("Finding latest PDF...")
            try:
                latest_pdf = max(
                    processed_pdfs,
                    key=lambda x: x.get("processing_metadata", {}).get("processed_at", "")
                )
                self.logger.info(f"Latest PDF: {latest_pdf}")
            except Exception as e:
                self.logger.error(f"Error finding latest PDF: {str(e)}")
                self.logger.error(f"Processed PDFs: {processed_pdfs}")
                raise
            
            # Get the full text of the latest circular
            # Debug logging
            circular_id = latest_pdf.get("circular_id")
            if not circular_id:
                self.logger.error("No circular_id found in latest PDF data")
                return {"error": "Invalid circular data in tracking system"}
                
            self.logger.info(f"Looking for circular with ID: {circular_id}")
            
            # Query with metadata filter
            where_clause = {
                "circular_id": {"$eq": circular_id}
            }
            self.logger.info(f"Using where clause: {where_clause}")
            
            # Get all chunks for this circular
            results = self.vector_store.collection.get(
                where=where_clause,
                limit=100  # Get all chunks
            )
            
            if not results or not results["ids"]:
                return {
                    "error": f"Could not find content for circular {latest_pdf['circular_id']}"
                }
            
            # Check if we have documents
            if not results["documents"]:
                self.logger.error("No documents found in results")
                return {"error": "No document content found for this circular"}
            
            # Combine all chunks
            full_text = "\n\n".join(results["documents"])
            
            # Debug logging
            self.logger.info(f"Retrieved {len(results['documents'])} chunks for summarization")
            
            try:
                # Generate a comprehensive summary
                summary_prompt = """Please provide a comprehensive summary of this RBI circular. Include:
                1. Main purpose and objectives
                2. Key requirements and guidelines
                3. Important deadlines or dates
                4. Major implications for NBFCs
                
                Circular text:
                {text}
                
                Summary:"""
                
                summary = self.llm.generate_response(summary_prompt.format(text=full_text), [full_text])
                self.logger.info("Successfully generated summary")
            except Exception as e:
                self.logger.error(f"Error generating summary: {str(e)}")
                # Provide a fallback summary
                summary = "Error generating summary. Please try again later."
            
            return {
                "circular_id": latest_pdf["circular_id"],
                "summary": summary,
                "metadata": {
                    "processed_at": latest_pdf.get("processing_metadata", {}).get("processed_at", ""),
                    "num_chunks": latest_pdf.get("processing_metadata", {}).get("num_chunks", 0),
                    "num_sections": latest_pdf.get("processing_metadata", {}).get("num_sections", 0)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error getting latest circular summary: {str(e)}")
            raise

    def reprocess_pdf(self, circular_id: str, pdf_path: str) -> Dict[str, Any]:
        """
        Force reprocessing of a PDF even if it was already processed.
        
        Args:
            circular_id: Circular ID to reprocess
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing processing results
        """
        try:
            # Remove from tracking to force reprocessing
            self.pdf_tracker.remove_pdf_tracking(circular_id)
            
            # Delete existing documents from vector store
            self.vector_store.delete_circular(circular_id)
            
            # Process again
            return self.process_pdf_file(pdf_path, circular_id)
            
        except Exception as e:
            self.logger.error(f"Error reprocessing PDF {circular_id}: {str(e)}")
            raise
