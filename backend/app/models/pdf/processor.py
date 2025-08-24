from PyPDF2 import PdfReader
from pathlib import Path
import re
import logging
from typing import List, Dict, Optional, Tuple
import json

class PDFProcessor:
    """Handles document chunking and preparation for embedding."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.metadata_dir = Path("data/metadata")
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        
        # Team domain descriptions for embedding-based relevance
        self.team_domains = {
            "credit": "Credit risk management, lending policies, asset classification, NPA management, provisioning requirements, exposure limits, loan approval processes, credit assessment guidelines",
            "risk": "Risk management framework, regulatory compliance, capital adequacy, governance structure, internal controls, audit requirements, supervision guidelines, risk assessment methodologies",
            "operations": "Operational procedures, process documentation, reporting requirements, system implementations, workflow management, documentation standards, filing procedures, operational compliance",
            "treasury": "Liquidity management, asset liability management, investment guidelines, funding strategies, interest rate risk, cash flow management, treasury operations, market risk"
        }

    def extract_text(self, pdf_path: str) -> Optional[str]:
        """Extract text content from PDF file."""
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return self._preprocess_text(text)
        except Exception as e:
            self.logger.error(f"Error extracting text from PDF {pdf_path}: {str(e)}")
            return None

    def _preprocess_text(self, text: str) -> str:
        """Clean and preprocess extracted text."""
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Remove page numbers
        text = re.sub(r'\b\d+\s*of\s*\d+\b', '', text)
        
        # Remove footer/header patterns
        text = re.sub(r'Reserve Bank of India.+?www\.rbi\.org\.in', '', text, flags=re.IGNORECASE)
        text = re.sub(r'RBI/\d{4}-\d{2}/\d+', '', text, flags=re.IGNORECASE)
        text = re.sub(r'Department of Non-Banking Supervision', '', text, flags=re.IGNORECASE)
        
        return text

    def extract_sections_by_headings(self, text: str) -> Dict[str, str]:
        """Extract sections using a two-pass approach."""
        sections = {}
        lines = text.split('\n')
        
        # First pass: Find numbered sections
        numbered_sections = self._extract_numbered_sections(lines)
        
        # Second pass: Find named sections within each numbered section
        final_sections = {}
        
        for section_key, section_text in numbered_sections.items():
            named_subsections = self._extract_named_sections(section_text)
            
            if len(named_subsections) > 1:
                # If we found named subsections, use them
                for name, content in named_subsections.items():
                    final_key = f"{section_key}_{name}" if section_key != "preamble" else name
                    final_sections[final_key] = content
            else:
                # Otherwise, use the whole section
                final_sections[section_key] = section_text
        
        return final_sections

    def _extract_numbered_sections(self, lines: List[str]) -> Dict[str, str]:
        """Extract numbered sections (1., 2., 1.1, etc.)"""
        sections = {}
        current_section = "preamble"
        current_content = []
        
        # Patterns for numbered headings
        numbered_patterns = [
            r'^\s*(\d+)\.\s*(.+)$',      # "1. Introduction"
            r'^\s*(\d+\.\d+)\s*(.+)$',   # "2.1 Subsection"
            r'^\s*(\d+\.\d+\.\d+)\s*(.+)$'  # "2.1.1 Sub-subsection"
        ]
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            section_found = False
            for pattern in numbered_patterns:
                match = re.match(pattern, line)
                if match:
                    # Save previous section
                    if current_content:
                        sections[current_section] = '\n'.join(current_content).strip()
                    
                    # Start new section
                    section_number = match.group(1)
                    section_title = match.group(2).strip()
                    current_section = f"{section_number}_{self._clean_section_name(section_title)}"
                    current_content = [line]
                    section_found = True
                    break
            
            if not section_found:
                current_content.append(line)
        
        # Save the last section
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()
        
        return sections

    def _extract_named_sections(self, text: str) -> Dict[str, str]:
        """Extract named sections like ANNEX, CONCLUSION, etc."""
        sections = {}
        lines = text.split('\n')
        
        # Patterns for named sections
        named_patterns = [
            r'^\s*(ANNEX|ANNEXURE)\s*:?\s*(.*)$',
            r'^\s*(CONCLUSION|SUMMARY|IMPLEMENTATION)\s*:?\s*(.*)$',
            r'^\s*(BACKGROUND|OBJECTIVE|SCOPE|DEFINITION|DEFINITIONS)\s*:?\s*(.*)$'
        ]
        
        current_section = "main_content"
        current_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            section_found = False
            for pattern in named_patterns:
                match = re.match(pattern, line, re.IGNORECASE)
                if match:
                    # Save previous section
                    if current_content:
                        sections[current_section] = '\n'.join(current_content).strip()
                    
                    # Start new section
                    section_name = match.group(1).lower()
                    section_title = match.group(2).strip() if match.group(2) else ""
                    current_section = f"{section_name}_{self._clean_section_name(section_title)}" if section_title else section_name
                    current_content = [line]
                    section_found = True
                    break
            
            if not section_found:
                current_content.append(line)
        
        # Save the last section
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()
        
        return sections

    def _clean_section_name(self, name: str) -> str:
        """Clean and normalize section names."""
        cleaned = re.sub(r'[^\w\s]', '', name)
        cleaned = re.sub(r'\s+', '_', cleaned)
        return cleaned.lower()[:50]

    def get_team_domain_descriptions(self) -> Dict[str, str]:
        """Return team domain descriptions for embedding-based relevance."""
        return self.team_domains

    def process_pdf(self, pdf_path: str, circular_id: str) -> Dict:
        """Process PDF file using improved section extraction."""
        try:
            # Extract text
            text = self.extract_text(pdf_path)
            if not text:
                raise Exception("Failed to extract text from PDF")
            
            # Extract sections using heading-based approach
            sections = self.extract_sections_by_headings(text)
            
            # Create metadata
            metadata = {
                "circular_id": circular_id,
                "pdf_path": pdf_path,
                "sections": sections,
                "full_text": text,
                "processing_method": "heading_based_extraction",
                "num_sections": len(sections)
            }
            
            # Save metadata
            metadata_path = self.metadata_dir / f"{circular_id}.json"
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Processed PDF {pdf_path} into {len(sections)} sections")
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
            return None

    def get_section_summaries(self, sections: Dict[str, str]) -> Dict[str, str]:
        """Generate intelligent summaries for each section."""
        summaries = {}
        for section_name, content in sections.items():
            summary = self._extract_key_sentences(content, max_sentences=3)
            summaries[section_name] = summary
        
        return summaries

    def _extract_key_sentences(self, text: str, max_sentences: int = 3) -> str:
        """Extract key sentences from text for better summaries."""
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if len(sentences) <= max_sentences:
            return '. '.join(sentences) + '.'
        
        # Score sentences based on key indicators
        scored_sentences = []
        for i, sentence in enumerate(sentences):
            score = 0
            
            # First and last sentences are often important
            if i == 0 or i == len(sentences) - 1:
                score += 2
            
            # Sentences with RBI/NBFC keywords
            nbfc_keywords = ['nbfc', 'reserve bank', 'rbi', 'circular', 'requirement', 'shall', 'must']
            for keyword in nbfc_keywords:
                if keyword.lower() in sentence.lower():
                    score += 1
            
            # Sentences with numbers/percentages
            if re.search(r'[\d,]+\s*crore|[\d.]+%|\d+\.\d+', sentence):
                score += 1
            
            # Avoid very short or very long sentences
            if 30 <= len(sentence) <= 200:
                score += 1
            
            scored_sentences.append((score, sentence))
        
        # Sort by score and take top sentences
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        top_sentences = [sent[1] for sent in scored_sentences[:max_sentences]]
        
        return '. '.join(top_sentences) + '.'