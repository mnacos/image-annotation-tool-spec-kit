"""
Project data model for the annotation tool
Container for an annotation session with save/resume capability
"""

import uuid
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from pathlib import Path

# Import will work once BoundingBox is available
try:
    from src.models.bounding_box import BoundingBox
except ImportError:
    # Forward reference for development
    BoundingBox = 'BoundingBox'

from typing import List, Optional, Dict, Any


class ProjectState(Enum):
    """Project states during workflow"""
    NEW = "new"
    ACTIVE = "active"
    SAVED = "saved"
    EXPORTED = "exported"


@dataclass
class Project:
    """
    Container for an annotation session with save/resume capability
    
    Fields:
    - id: Unique project identifier
    - name: Human-readable project name
    - description: Optional project description
    - image_path: Path to the associated image file
    - bounding_boxes: Collection of BoundingBox objects
    - created_at: Project creation timestamp
    - last_saved: Last save timestamp
    - version: Project file format version
    """
    
    name: str
    image_path: str
    description: str = ""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    bounding_boxes: List['BoundingBox'] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_saved: Optional[datetime] = None
    version: str = "1.0"
    state: ProjectState = ProjectState.NEW
    image_available: bool = True
    error_message: Optional[str] = None
    
    def __post_init__(self):
        """Validate project data after initialization"""
        self._validate()
        # Set image_id for all bounding boxes
        for bbox in self.bounding_boxes:
            bbox.image_id = self.id
    
    def _validate(self):
        """Validate project data according to business rules"""
        # Name must be non-empty, max 100 characters
        if not self.name or self.name.isspace():
            raise ValueError("Project name cannot be empty")
        
        if len(self.name) > 100:
            raise ValueError("Project name cannot exceed 100 characters")
        
        # Image path must be valid and accessible
        if not self.image_path:
            raise ValueError("Image path cannot be empty")
        
        # Check if image file exists (sets image_available flag)
        image_file = Path(self.image_path)
        if not image_file.exists():
            self.image_available = False
            self.error_message = f"Referenced image file not found: {self.image_path}"
        elif not image_file.is_file():
            self.image_available = False
            self.error_message = f"Image path is not a file: {self.image_path}"
        
        # All bounding boxes must reference this project's image
        for bbox in self.bounding_boxes:
            if bbox.image_id and bbox.image_id != self.id:
                raise ValueError("All bounding boxes must reference the project's image")
        
        # Version must match current format specification
        if self.version not in ["1.0"]:
            raise ValueError(f"Unsupported project file version: {self.version}")
    
    def add_annotation(self, x1: float, y1: float, x2: float, y2: float, label: str) -> str:
        """Add a new bounding box annotation and return its ID"""
        bbox = BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2, label=label, image_id=self.id)
        self.bounding_boxes.append(bbox)
        self.state = ProjectState.ACTIVE
        return bbox.id
    
    def remove_annotation(self, bbox_id: str) -> bool:
        """Remove bounding box by ID. Returns True if found and removed."""
        for i, bbox in enumerate(self.bounding_boxes):
            if bbox.id == bbox_id:
                bbox.set_state(BoundingBox.BoundingBoxState.DELETED)
                self.bounding_boxes.pop(i)
                self.state = ProjectState.ACTIVE
                return True
        return False
    
    def get_annotation(self, bbox_id: str) -> Optional[BoundingBox]:
        """Get bounding box by ID"""
        for bbox in self.bounding_boxes:
            if bbox.id == bbox_id:
                return bbox
        return None
    
    def update_annotation_label(self, bbox_id: str, new_label: str) -> bool:
        """Update label for specific bounding box"""
        bbox = self.get_annotation(bbox_id)
        if bbox:
            bbox.update_label(new_label)
            self.state = ProjectState.ACTIVE
            return True
        return False
    
    def move_annotation(self, bbox_id: str, new_x1: float, new_y1: float) -> bool:
        """Move bounding box to new position"""
        bbox = self.get_annotation(bbox_id)
        if bbox:
            bbox.move_to(new_x1, new_y1)
            self.state = ProjectState.ACTIVE
            return True
        return False
    
    def resize_annotation(self, bbox_id: str, new_x2: float, new_y2: float) -> bool:
        """Resize bounding box"""
        bbox = self.get_annotation(bbox_id)
        if bbox:
            bbox.resize_to(new_x2, new_y2)
            self.state = ProjectState.ACTIVE
            return True
        return False
    
    def clear_annotations(self):
        """Remove all annotations"""
        self.bounding_boxes.clear()
        self.state = ProjectState.ACTIVE
    
    @property
    def annotation_count(self) -> int:
        """Get count of annotations"""
        return len(self.bounding_boxes)
    
    @property
    def annotations(self) -> List[BoundingBox]:
        """Get list of annotations (alias for bounding_boxes)"""
        return self.bounding_boxes
    
    @property
    def has_annotations(self) -> bool:
        """Check if project has any annotations"""
        return len(self.bounding_boxes) > 0
    
    @property
    def image_filename(self) -> str:
        """Get just the filename from image path"""
        return Path(self.image_path).name
    
    def set_state(self, state: ProjectState):
        """Update project state"""
        self.state = state
        if state == ProjectState.SAVED:
            self.last_saved = datetime.now()
    
    def mark_exported(self):
        """Mark project as exported"""
        self.state = ProjectState.EXPORTED
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "version": self.version,
            "project": {
                "id": self.id,
                "name": self.name,
                "description": self.description,
                "created_at": self.created_at.isoformat(),
                "last_saved": self.last_saved.isoformat() if self.last_saved else None,
                "state": self.state.value
            },
            "image": {
                "path": self.image_path,
                "available": self.image_available,
                "error_message": self.error_message
            },
            "annotations": [bbox.to_dict() for bbox in self.bounding_boxes]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Project':
        """Create Project from dictionary"""
        project_data = data["project"]
        image_data = data["image"]
        
        # Create project
        project = cls(
            id=project_data["id"],
            name=project_data["name"],
            description=project_data.get("description", ""),
            image_path=image_data["path"],
            created_at=datetime.fromisoformat(project_data["created_at"]),
            version=data.get("version", "1.0")
        )
        
        # Set optional fields
        if project_data.get("last_saved"):
            project.last_saved = datetime.fromisoformat(project_data["last_saved"])
        
        if "state" in project_data:
            project.state = ProjectState(project_data["state"])
        
        if "available" in image_data:
            project.image_available = image_data["available"]
        
        if "error_message" in image_data:
            project.error_message = image_data["error_message"]
        
        # Add annotations
        for bbox_data in data.get("annotations", []):
            bbox = BoundingBox.from_dict(bbox_data)
            project.bounding_boxes.append(bbox)
        
        return project
    
    def validate_export_ready(self) -> tuple[bool, str]:
        """Check if project is ready for export"""
        if not self.has_annotations:
            return False, "Cannot export project with no annotations"
        
        if not self.image_available:
            return False, f"Cannot export project with missing image: {self.error_message}"
        
        return True, "Project is ready for export"
    
    def get_export_filename(self, timestamp: bool = True) -> str:
        """Generate filename for CSV export"""
        base_name = self.name.replace(" ", "_").lower()
        if timestamp:
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            return f"{base_name}_annotations_{timestamp_str}.csv"
        else:
            return f"{base_name}_annotations.csv"
    
    def __str__(self) -> str:
        return f"Project('{self.name}', {self.annotation_count} annotations)"