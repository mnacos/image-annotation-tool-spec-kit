"""
ExportResult data model for the annotation tool
Represents a CSV export of annotation data
"""

from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path


@dataclass
class ExportResult:
    """
    Represents a CSV export of annotation data
    
    Fields:
    - project_id: Reference to source project
    - file_path: Path where CSV was saved
    - format_version: CSV format specification version
    - exported_at: Export timestamp
    - record_count: Number of bounding boxes exported
    """
    
    project_id: str
    file_path: str
    record_count: int
    format_version: str = "1.0"
    exported_at: datetime = field(default_factory=datetime.now)
    success: bool = True
    error_message: Optional[str] = None
    
    def __post_init__(self):
        """Validate export result data after initialization"""
        self._validate()
    
    def _validate(self):
        """Validate export result according to business rules"""
        # Must have at least one bounding box to export
        if self.record_count < 0:
            raise ValueError("Record count cannot be negative")
        
        if self.success and self.record_count == 0:
            raise ValueError("Cannot export project with no annotations")
        
        # File path must be writable location
        if not self.file_path:
            raise ValueError("File path cannot be empty")
        
        file_path = Path(self.file_path)
        
        # Check if parent directory exists
        if not file_path.parent.exists():
            raise ValueError(f"Export directory does not exist: {file_path.parent}")
        
        # Format must follow normalized coordinate specification
        if self.format_version not in ["1.0"]:
            raise ValueError(f"Unsupported export format version: {self.format_version}")
    
    @property
    def filename(self) -> str:
        """Get just the filename from file path"""
        return Path(self.file_path).name
    
    @property
    def file_size_bytes(self) -> Optional[int]:
        """Get file size in bytes if file exists"""
        file_path = Path(self.file_path)
        if file_path.exists():
            return file_path.stat().st_size
        return None
    
    @property
    def file_exists(self) -> bool:
        """Check if exported file still exists"""
        return Path(self.file_path).exists()
    
    def mark_failed(self, error_message: str):
        """Mark export as failed with error message"""
        self.success = False
        self.error_message = error_message
        self.record_count = 0
    
    def get_csv_schema(self) -> list[str]:
        """Get expected CSV column headers"""
        return [
            "image_path",
            "bbox_id", 
            "x1",
            "y1",
            "x2", 
            "y2",
            "width",
            "height",
            "label",
            "created_at"
        ]
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "project_id": self.project_id,
            "file_path": self.file_path,
            "format_version": self.format_version,
            "exported_at": self.exported_at.isoformat(),
            "record_count": self.record_count,
            "success": self.success,
            "error_message": self.error_message,
            "file_size_bytes": self.file_size_bytes
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ExportResult':
        """Create ExportResult from dictionary"""
        result = cls(
            project_id=data["project_id"],
            file_path=data["file_path"],
            record_count=data["record_count"],
            format_version=data.get("format_version", "1.0"),
            exported_at=datetime.fromisoformat(data["exported_at"]),
            success=data.get("success", True),
            error_message=data.get("error_message")
        )
        return result
    
    def __str__(self) -> str:
        status = "SUCCESS" if self.success else "FAILED"
        return f"ExportResult({self.filename}, {self.record_count} records, {status})"