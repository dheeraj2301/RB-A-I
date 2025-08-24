from typing import List, Dict, Optional, Any
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import logging
from pathlib import Path
from datetime import datetime
import json
from langchain.schema import Document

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
            metadata={"description": "RBI Circulars and their embeddings"}
        )
        
        self.logger = logging.getLogger(__name__)

    def add_documents(
        self,
        documents: List[Document],
        embeddings: List[List[float]],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        Add documents and their embeddings to the vector store.
        
        Args:
            documents: List of LangChain Document objects
            embeddings: List of embedding vectors
            ids: Optional list of IDs for the documents
            
        Returns:
            List of IDs for the added documents
        """
        try:
            if not ids:
                # Generate IDs if not provided
                ids = [
                    f"{doc.metadata['circular_id']}_{doc.metadata['chunk_index']}"
                    for doc in documents
                ]
            
            # Prepare documents for ChromaDB
            metadatas = [doc.metadata for doc in documents]
            documents_text = [doc.page_content for doc in documents]
            
            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=documents_text,
                metadatas=metadatas,
                ids=ids
            )
            
            self.logger.info(f"Added {len(documents)} documents to vector store")
            return ids
            
        except Exception as e:
            self.logger.error(f"Error adding documents to vector store: {str(e)}")
            raise

    def query_similar(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Query the vector store for similar documents.
        
        Args:
            query_embedding: The query embedding vector
            n_results: Number of results to return
            where: Optional filter conditions
            
        Returns:
            Dictionary containing results with documents, distances, and metadata
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )
            
            return {
                "ids": results["ids"][0],
                "documents": results["documents"][0],
                "distances": results["distances"][0],
                "metadatas": results["metadatas"][0]
            }
            
        except Exception as e:
            self.logger.error(f"Error querying vector store: {str(e)}")
            raise

    def get_documents_by_circular(self, circular_id: str) -> List[Document]:
        """
        Retrieve all documents for a specific circular.
        
        Args:
            circular_id: ID of the circular
            
        Returns:
            List of LangChain Document objects
        """
        try:
            results = self.collection.get(
                where={"circular_id": circular_id}
            )
            
            documents = []
            for doc_text, metadata in zip(results["documents"], results["metadatas"]):
                doc = Document(
                    page_content=doc_text,
                    metadata=metadata
                )
                documents.append(doc)
            
            return documents
            
        except Exception as e:
            self.logger.error(
                f"Error retrieving documents for circular {circular_id}: {str(e)}"
            )
            raise

    def get_documents_by_team(self, team: str, min_relevance: float = 0.5) -> List[Document]:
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
            # since ChromaDB metadata filtering with complex patterns can be tricky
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
