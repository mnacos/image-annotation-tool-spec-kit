"""
BoundingBox data model for the annotation tool
Represents a rectangular annotation region on an image
"""

import uuid
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional


class BoundingBoxState(Enum):
    """BoundingBox states during annotation workflow"""
    DRAWING = "drawing"
    CREATED = "created"
    LABELED = "labeled"
    FINALIZED = "finalized"
    EDITING = "editing"
    DELETED = "deleted"


@dataclass
class BoundingBox:
    """
    Represents a rectangular annotation region on an image
    
    Fields:
    - id: Unique identifier (UUID)
    - x1: Normalized left coordinate (0-1)
    - y1: Normalized top coordinate (0-1)
    - x2: Normalized right coordinate (0-1)
    - y2: Normalized bottom coordinate (0-1)
    - label: Text description/category
    - created_at: When annotation was created
    - modified_at: When last modified
    - image_id: Reference to parent Image
    """
    
    x1: float
    y1: float
    x2: float
    y2: float
    label: str
    image_id: Optional[str] = None
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    state: BoundingBoxState = BoundingBoxState.CREATED
    
    def __post_init__(self):
        """Validate bounding box data after initialization"""
        self._validate()
    
    def _validate(self):
        """Validate bounding box data according to business rules"""
        # All coordinates must be between 0.0 and 1.0
        if not (0.0 <= self.x1 <= 1.0 and 0.0 <= self.y1 <= 1.0 and 
                0.0 <= self.x2 <= 1.0 and 0.0 <= self.y2 <= 1.0):
            raise ValueError("Coordinates must be between 0 and 1")
        
        # x2 must be > x1, y2 must be > y1 (valid rectangle)
        if self.x2 <= self.x1 or self.y2 <= self.y1:
            raise ValueError("Invalid rectangle - x2 must be > x1 and y2 must be > y1")
        
        # Label must be non-empty string, max 255 characters
        if not self.label or self.label.isspace():
            raise ValueError("Label cannot be empty")
        
        if len(self.label) > 255:
            raise ValueError("Label cannot exceed 255 characters")
        
        # Width and height must be >= 0.01 (minimum 1% of image)
        if self.width < 0.01 or self.height < 0.01:
            raise ValueError("Bounding box must be at least 1% of image size")
    
    @property
    def width(self) -> float:
        """Calculate normalized width of bounding box"""
        return self.x2 - self.x1
    
    @property
    def height(self) -> float:
        """Calculate normalized height of bounding box"""
        return self.y2 - self.y1
    
    @property
    def area(self) -> float:
        """Calculate normalized area of bounding box"""
        return self.width * self.height
    
    @property
    def center_x(self) -> float:
        """Calculate normalized center x coordinate"""
        return (self.x1 + self.x2) / 2
    
    @property
    def center_y(self) -> float:
        """Calculate normalized center y coordinate"""
        return (self.y1 + self.y2) / 2
    
    def move_to(self, new_x1: float, new_y1: float):
        """Move bounding box to new position while maintaining size"""
        width = self.width
        height = self.height
        
        self.x1 = new_x1
        self.y1 = new_y1
        self.x2 = new_x1 + width
        self.y2 = new_y1 + height
        
        self.modified_at = datetime.now()
        self._validate()
    
    def resize_to(self, new_x2: float, new_y2: float):
        """Resize bounding box by changing bottom-right corner"""
        self.x2 = new_x2
        self.y2 = new_y2
        self.modified_at = datetime.now()
        self._validate()
    
    def update_label(self, new_label: str):
        """Update the label text"""
        old_label = self.label
        self.label = new_label
        self.modified_at = datetime.now()
        
        try:
            self._validate()
        except ValueError:
            # Revert if validation fails
            self.label = old_label
            raise
    
    def set_state(self, state: BoundingBoxState):
        """Update bounding box state"""
        self.state = state
        self.modified_at = datetime.now()
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "id": self.id,
            "x1": self.x1,
            "y1": self.y1,
            "x2": self.x2,
            "y2": self.y2,
            "label": self.label,
            "image_id": self.image_id,
            "created_at": self.created_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "state": self.state.value
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'BoundingBox':
        """Create BoundingBox from dictionary"""
        bbox = cls(
            x1=data["x1"],
            y1=data["y1"],
            x2=data["x2"],
            y2=data["y2"],
            label=data["label"],
            image_id=data.get("image_id"),
            id=data["id"],
            created_at=datetime.fromisoformat(data["created_at"]),
            modified_at=datetime.fromisoformat(data["modified_at"])
        )
        
        if "state" in data:
            bbox.state = BoundingBoxState(data["state"])
        
        return bbox
    
    def __str__(self) -> str:
        return f"BoundingBox('{self.label}', {self.x1:.2f},{self.y1:.2f} -> {self.x2:.2f},{self.y2:.2f})"