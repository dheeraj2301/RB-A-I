from typing import List, Dict, Optional
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
import logging

class DocumentProcessor:
    """Handles document chunking and preparation for embedding."""
    
    def __init__(self, chunk_size: int = 2000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
        self.logger = logging.getLogger(__name__)

    def process_circular(
        self,
        circular_id: str,
        text: str,
        metadata: Dict
    ) -> List[Document]:
        """
        Process a circular text into chunks with metadata.
        
        Args:
            circular_id: Unique identifier for the circular
            text: The circular text content
            metadata: Additional metadata about the circular
            
        Returns:
            List of LangChain Document objects
        """
        try:
            # Ensure required metadata fields
            base_metadata = {
                "circular_id": circular_id,
                "source_type": "rbi_circular",
                **metadata
            }
            
            # Split text into chunks
            texts = self.text_splitter.split_text(text)
            
            # Create documents with metadata
            documents = []
            for i, chunk in enumerate(texts):
                chunk_metadata = {
                    **base_metadata,
                    "chunk_index": i,
                    "chunk_total": len(texts)
                }
                
                doc = Document(
                    page_content=chunk,
                    metadata=chunk_metadata
                )
                documents.append(doc)
            
            self.logger.info(
                f"Processed circular {circular_id} into {len(documents)} chunks"
            )
            
            return documents
            
        except Exception as e:
            self.logger.error(f"Error processing circular {circular_id}: {str(e)}")
            raise

    def process_sections(
        self,
        circular_id: str,
        sections: Dict[str, str],
        metadata: Dict
    ) -> List[Document]:
        """
        Process circular sections into chunks.
        
        Args:
            circular_id: Unique identifier for the circular
            sections: Dictionary mapping section names to their content
            metadata: Additional metadata about the sections
            
        Returns:
            List of LangChain Document objects
        """
        try:
            documents = []
            
            for section_name, content in sections.items():
                # Process each section
                section_metadata = {
                    **metadata,
                    "circular_id": circular_id,
                    "section": section_name
                }
                
                # Split section into chunks
                section_docs = self.process_circular(
                    circular_id=circular_id,
                    text=content,
                    metadata=section_metadata
                )
                
                documents.extend(section_docs)
            
            return documents
            
        except Exception as e:
            self.logger.error(
                f"Error processing sections for circular {circular_id}: {str(e)}"
            )
            raise