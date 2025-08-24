import json
import hashlib
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

class PDFTracker:
    """Tracks processed PDFs to avoid duplicate processing."""
    
    def __init__(self, tracking_file: str = "data/tracking/processed_pdfs.json"):
        self.tracking_file = Path(tracking_file)
        self.tracking_file.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
        # Load existing tracking data
        self.tracking_data = self._load_tracking_data()

    def _load_tracking_data(self) -> Dict:
        """Load tracking data from JSON file."""
        if self.tracking_file.exists():
            try:
                with open(self.tracking_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Error loading tracking data: {str(e)}")
                return {}
        return {}

    def _save_tracking_data(self) -> None:
        """Save tracking data to JSON file."""
        try:
            with open(self.tracking_file, 'w', encoding='utf-8') as f:
                json.dump(self.tracking_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error saving tracking data: {str(e)}")

    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA256 hash of a file."""
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            return sha256_hash.hexdigest()
        except Exception as e:
            self.logger.error(f"Error calculating hash for {file_path}: {str(e)}")
            return ""

    def is_pdf_processed(self, file_path: str, circular_id: str) -> Tuple[bool, Optional[Dict]]:
        """Check if a PDF has already been processed."""
        try:
            if not os.path.exists(file_path):
                return False, None
            
            # Calculate current file hash
            current_hash = self._calculate_file_hash(file_path)
            if not current_hash:
                return False, None
            
            # Check if circular_id exists in tracking data
            if circular_id in self.tracking_data:
                stored_data = self.tracking_data[circular_id]
                stored_hash = stored_data.get("file_hash", "")
                
                # If hash matches, PDF hasn't changed
                if stored_hash == current_hash:
                    self.logger.info(f"PDF {circular_id} already processed and unchanged")
                    return True, stored_data
                else:
                    self.logger.info(f"PDF {circular_id} has been modified, will reprocess")
                    return False, stored_data
            
            return False, None
            
        except Exception as e:
            self.logger.error(f"Error checking if PDF is processed: {str(e)}")
            return False, None

    def mark_pdf_processed(
        self,
        file_path: str,
        circular_id: str,
        processing_metadata: Dict
    ) -> None:
        """Mark a PDF as processed and store its metadata."""
        try:
            file_hash = self._calculate_file_hash(file_path)
            file_stats = os.stat(file_path)
            
            tracking_entry = {
                "file_path": str(file_path),
                "file_hash": file_hash,
                "file_size": file_stats.st_size,
                "processed_at": datetime.utcnow().isoformat(),
                "processing_metadata": processing_metadata
            }
            
            self.tracking_data[circular_id] = tracking_entry
            self._save_tracking_data()
            
            self.logger.info(f"Marked PDF {circular_id} as processed")
            
        except Exception as e:
            self.logger.error(f"Error marking PDF as processed: {str(e)}")

    def get_processed_pdfs(self) -> List[Dict]:
        """Get list of all processed PDFs."""
        return [
            {
                "circular_id": circular_id,
                **data
            }
            for circular_id, data in self.tracking_data.items()
        ]

    def get_processing_stats(self) -> Dict:
        """Get statistics about processed PDFs."""
        total_processed = len(self.tracking_data)
        
        # Calculate total file size
        total_size = sum(
            data.get("file_size", 0) 
            for data in self.tracking_data.values()
        )
        
        # Calculate total chunks
        total_chunks = sum(
            data.get("processing_metadata", {}).get("num_chunks", 0)
            for data in self.tracking_data.values()
        )
        
        return {
            "total_processed": total_processed,
            "total_file_size_bytes": total_size,
            "total_file_size_mb": round(total_size / (1024 * 1024), 2),
            "total_chunks": total_chunks,
            "average_chunks_per_pdf": round(total_chunks / max(total_processed, 1), 2)
        }

    def remove_pdf_tracking(self, circular_id: str) -> bool:
        """Remove tracking information for a specific PDF."""
        try:
            if circular_id in self.tracking_data:
                del self.tracking_data[circular_id]
                self._save_tracking_data()
                self.logger.info(f"Removed tracking for PDF {circular_id}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error removing PDF tracking: {str(e)}")
            return False