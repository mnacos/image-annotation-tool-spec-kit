"""
Image data model for the annotation tool
Represents a source photograph file for annotation
"""

from datetime import datetime
from pathlib import Path
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional


class ImageState(Enum):
    """Image loading states"""
    LOADING = "loading"
    LOADED = "loaded"
    DISPLAYED = "displayed"
    ERROR = "error"


@dataclass
class Image:
    """
    Represents a source photograph file for annotation
    
    Fields:
    - path: Absolute filesystem path to the image file
    - width: Image width in pixels
    - height: Image height in pixels
    - format: Image format (PNG, JPEG)
    - file_size: File size in bytes
    - created_at: When image was first loaded
    - last_modified: File system last modified timestamp
    """
    
    path: str
    width: int
    height: int
    format: str
    file_size: int
    created_at: datetime = field(default_factory=datetime.now)
    last_modified: Optional[datetime] = None
    state: ImageState = ImageState.LOADING
    error_message: Optional[str] = None
    
    def __post_init__(self):
        """Validate image data after initialization"""
        self._validate()
    
    def _validate(self):
        """Validate image data according to business rules"""
        # Path must exist and be readable
        if not Path(self.path).exists():
            raise ValueError(f"Image path does not exist: {self.path}")
        
        if not Path(self.path).is_file():
            raise ValueError(f"Image path is not a file: {self.path}")
        
        # Format must be PNG or JPEG only
        if self.format not in ["PNG", "JPEG"]:
            raise ValueError(f"Unsupported image format: {self.format}")
        
        # Width and height must be positive integers
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Image width and height must be positive integers")
        
        # File size must be > 0
        if self.file_size <= 0:
            raise ValueError("File size must be greater than 0")
    
    @property
    def aspect_ratio(self) -> float:
        """Calculate image aspect ratio (width/height)"""
        return self.width / self.height
    
    @property
    def megapixels(self) -> float:
        """Calculate image size in megapixels"""
        return (self.width * self.height) / 1_000_000
    
    def set_state(self, state: ImageState, error_message: Optional[str] = None):
        """Update image state with optional error message"""
        self.state = state
        if error_message:
            self.error_message = error_message
    
    def is_large_image(self, threshold_mp: float = 50.0) -> bool:
        """Check if image is considered large (default: >50MP)"""
        return self.megapixels > threshold_mp
    
    def __str__(self) -> str:
        return f"Image({Path(self.path).name}, {self.width}x{self.height}, {self.format})"