from typing import List, Dict, Optional, Any, Tuple
import chromadb
from chromadb.config import Settings
import logging
from pathlib import Path
from datetime import datetime
from langchain.schema import Document
from langchain.embeddings.base import Embeddings

class VectorStore:
    """Manages document embeddings using ChromaDB."""
    
    def __init__(
        self,
        persist_directory: str = "data/vectorstore",
        collection_name: str = "rbi_circulars"
    ):
        self.persist_directory = persist_directory
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                allow_reset=True,
                anonymized_telemetry=False
            )
        )
        
        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "RBI Circulars and their embeddings"},
            embedding_function=None  # Let ChromaDB use its own embedding function
        )
        
        self.logger = logging.getLogger(__name__)

    def add_documents(
        self,
        documents: List[Document],
        embeddings: Optional[List[List[float]]] = None
    ) -> List[str]:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of LangChain Document objects
            
        Returns:
            List of document IDs
        """
        try:
            if not documents:
                return []
            
            # Generate IDs
            ids = [
                f"{doc.metadata.get('circular_id', 'unknown')}_{i}"
                for i, doc in enumerate(documents)
            ]
            
            # Add to collection
            # Debug logging
            self.logger.info(f"Adding documents with IDs: {ids}")
            for doc in documents:
                self.logger.info(f"Document metadata: {doc.metadata}")
            
            # Add to collection
            doc_contents = [doc.page_content for doc in documents]
            doc_metadatas = [{
                "circular_id": doc.metadata.get("circular_id", "unknown"),
                **{k: v for k, v in doc.metadata.items() if isinstance(v, (str, int, float, bool))}
            } for doc in documents]
            
            # Add to collection with or without embeddings
            if embeddings:
                self.logger.info(f"Using provided embeddings of length {len(embeddings)}")
                self.collection.add(
                    documents=doc_contents,
                    metadatas=doc_metadatas,
                    embeddings=embeddings,
                    ids=ids
                )
            else:
                self.logger.info("No embeddings provided, using ChromaDB's internal embedding")
                self.collection.add(
                    documents=doc_contents,
                    metadatas=doc_metadatas,
                    ids=ids
                )
            
            self.logger.info(f"Added {len(documents)} documents to vector store")
            return ids
            
        except Exception as e:
            self.logger.error(f"Error adding documents to vector store: {str(e)}")
            raise

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict] = None
    ) -> List[Tuple[Document, float]]:
        """
        Search for similar documents with similarity scores.
        
        Args:
            query: Query text
            k: Number of results to return
            filter: Optional filter conditions
            
        Returns:
            List of (Document, score) tuples
        """
        try:
            # Query ChromaDB
            results = self.collection.query(
                query_texts=[query],
                n_results=k,
                where=filter["metadata"] if filter and "metadata" in filter else None
            )
            
            # Format results
            documents_and_scores = []
            if results["ids"] and results["ids"][0]:  # Check if we have results
                for doc, metadata, distance in zip(
                    results["documents"][0],
                    results["metadatas"][0],
                    results["distances"][0]
                ):
                    document = Document(
                        page_content=doc,
                        metadata=metadata
                    )
                    # Convert distance to similarity score (1 - distance)
                    similarity = 1 - distance
                    documents_and_scores.append((document, similarity))
            
            return documents_and_scores
            
        except Exception as e:
            self.logger.error(f"Error in similarity search: {str(e)}")
            self.logger.exception("Full traceback:")
            return []  # Return empty list on error
            
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict] = None
    ) -> List[Document]:
        """
        Search for similar documents (without scores).
        
        Args:
            query: Query text
            k: Number of results to return
            filter: Optional filter conditions
            
        Returns:
            List of Documents
        """
        docs_and_scores = self.similarity_search_with_score(query, k, filter)
        return [doc for doc, _ in docs_and_scores]

    def get_documents_by_team(
        self,
        team: str,
        min_relevance: float = 0.5
    ) -> List[Document]:
        """
        Retrieve documents relevant to a specific team.
        
        Args:
            team: Team name
            min_relevance: Minimum relevance score (0-1)
            
        Returns:
            List of LangChain Document objects
        """
        try:
            # Get all documents and filter by team relevance manually
            results = self.collection.get()
            
            documents = []
            for doc_text, metadata in zip(results["documents"], results["metadatas"]):
                # Check if any team relevance score for this team meets the threshold
                team_relevant = False
                for key, value in metadata.items():
                    if key.endswith(f"__{team}_relevance") and isinstance(value, (int, float)):
                        if value >= min_relevance:
                            team_relevant = True
                            break
                
                if team_relevant:
                    doc = Document(
                        page_content=doc_text,
                        metadata=metadata
                    )
                    documents.append(doc)
            
            return documents
            
        except Exception as e:
            self.logger.error(
                f"Error retrieving documents for team {team}: {str(e)}"
            )
            raise

    def delete_circular(self, circular_id: str) -> None:
        """
        Delete all documents related to a specific circular.
        
        Args:
            circular_id: ID of the circular to delete
        """
        try:
            self.collection.delete(
                where={"circular_id": circular_id}
            )
            self.logger.info(f"Deleted all documents for circular {circular_id}")
            
        except Exception as e:
            self.logger.error(
                f"Error deleting documents for circular {circular_id}: {str(e)}"
            )
            raise
