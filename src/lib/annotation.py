"""
Annotation operations library for the annotation tool
Bounding box operations and editing functionality
"""

from typing import List, Optional, Dict, Any
from uuid import uuid4
import logging

logger = logging.getLogger(__name__)


class AnnotationEditor:
    """
    Core annotation editing operations library
    
    Handles:
    - Creating bounding boxes
    - Moving and resizing annotations
    - Label management
    - Validation and constraints
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".AnnotationEditor")
        self._bounding_boxes: Dict[str, Dict[str, Any]] = {}
    
    def create_bbox(self, x1: float, y1: float, x2: float, y2: float, label: str) -> str:
        """
        Create a new bounding box annotation
        
        Args:
            x1: Normalized left coordinate (0-1)
            y1: Normalized top coordinate (0-1) 
            x2: Normalized right coordinate (0-1)
            y2: Normalized bottom coordinate (0-1)
            label: Text label for the annotation
            
        Returns:
            str: Unique ID of the created bounding box
            
        Raises:
            ValueError: If coordinates are invalid or label is empty
        """
        # Validate coordinates
        self._validate_coordinates(x1, y1, x2, y2)
        
        # Validate label
        if not label or label.isspace():
            raise ValueError("Label cannot be empty")
        
        if len(label) > 255:
            raise ValueError("Label cannot exceed 255 characters")
        
        # Generate unique ID
        bbox_id = str(uuid4())
        
        # Create bounding box data
        bbox_data = {
            "id": bbox_id,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "label": label,
            "created_at": "2025-10-01T10:00:00",  # Would use datetime in real implementation
            "modified_at": "2025-10-01T10:00:00"
        }
        
        self._bounding_boxes[bbox_id] = bbox_data
        
        self.logger.info(f"Created bounding box: {label} at ({x1:.3f},{y1:.3f})-({x2:.3f},{y2:.3f})")
        
        return bbox_id
    
    def move_bbox(self, bbox_id: str, new_x1: float, new_y1: float) -> bool:
        """
        Move existing bounding box to new position while maintaining size
        
        Args:
            bbox_id: ID of bounding box to move
            new_x1: New left coordinate
            new_y1: New top coordinate
            
        Returns:
            bool: True if successfully moved
            
        Raises:
            ValueError: If coordinates are invalid
        """
        if bbox_id not in self._bounding_boxes:
            return False
        
        bbox = self._bounding_boxes[bbox_id]
        
        # Calculate current size
        width = bbox["x2"] - bbox["x1"]
        height = bbox["y2"] - bbox["y1"]
        
        # Calculate new bottom-right coordinates
        new_x2 = new_x1 + width
        new_y2 = new_y1 + height
        
        # Validate new coordinates
        self._validate_coordinates(new_x1, new_y1, new_x2, new_y2)
        
        # Update coordinates
        bbox["x1"] = new_x1
        bbox["y1"] = new_y1
        bbox["x2"] = new_x2
        bbox["y2"] = new_y2
        bbox["modified_at"] = "2025-10-01T10:05:00"
        
        self.logger.debug(f"Moved bounding box {bbox_id} to ({new_x1:.3f},{new_y1:.3f})")
        
        return True
    
    def resize_bbox(self, bbox_id: str, new_x2: float, new_y2: float) -> bool:
        """
        Resize existing bounding box by changing bottom-right corner
        
        Args:
            bbox_id: ID of bounding box to resize
            new_x2: New right coordinate
            new_y2: New bottom coordinate
            
        Returns:
            bool: True if successfully resized
            
        Raises:
            ValueError: If coordinates are invalid
        """
        if bbox_id not in self._bounding_boxes:
            return False
        
        bbox = self._bounding_boxes[bbox_id]
        
        # Validate new coordinates with existing top-left
        self._validate_coordinates(bbox["x1"], bbox["y1"], new_x2, new_y2)
        
        # Update coordinates
        bbox["x2"] = new_x2
        bbox["y2"] = new_y2
        bbox["modified_at"] = "2025-10-01T10:05:00"
        
        self.logger.debug(f"Resized bounding box {bbox_id} to ({new_x2:.3f},{new_y2:.3f})")
        
        return True
    
    def update_label(self, bbox_id: str, new_label: str) -> bool:
        """
        Update the label of an existing bounding box
        
        Args:
            bbox_id: ID of bounding box
            new_label: New label text
            
        Returns:
            bool: True if successfully updated
            
        Raises:
            ValueError: If label is invalid
        """
        if bbox_id not in self._bounding_boxes:
            return False
        
        # Validate label
        if not new_label or new_label.isspace():
            raise ValueError("Label cannot be empty")
        
        if len(new_label) > 255:
            raise ValueError("Label cannot exceed 255 characters")
        
        # Update label
        bbox = self._bounding_boxes[bbox_id]
        old_label = bbox["label"]
        bbox["label"] = new_label
        bbox["modified_at"] = "2025-10-01T10:05:00"
        
        self.logger.info(f"Updated bounding box {bbox_id} label: '{old_label}' -> '{new_label}'")
        
        return True
    
    def delete_bbox(self, bbox_id: str) -> bool:
        """
        Delete an existing bounding box
        
        Args:
            bbox_id: ID of bounding box to delete
            
        Returns:
            bool: True if successfully deleted
        """
        if bbox_id not in self._bounding_boxes:
            return False
        
        bbox = self._bounding_boxes[bbox_id]
        label = bbox["label"]
        
        del self._bounding_boxes[bbox_id]
        
        self.logger.info(f"Deleted bounding box: {label} ({bbox_id})")
        
        return True
    
    def get_bbox(self, bbox_id: str) -> Optional[Dict[str, Any]]:
        """
        Get bounding box data by ID
        
        Args:
            bbox_id: ID of bounding box
            
        Returns:
            Dict containing bounding box data or None if not found
        """
        return self._bounding_boxes.get(bbox_id)
    
    def bbox_exists(self, bbox_id: str) -> bool:
        """
        Check if bounding box exists
        
        Args:
            bbox_id: ID of bounding box
            
        Returns:
            bool: True if exists
        """
        return bbox_id in self._bounding_boxes
    
    def get_all_bboxes(self) -> List[Dict[str, Any]]:
        """
        Get all bounding boxes
        
        Returns:
            List of all bounding box data dictionaries
        """
        return list(self._bounding_boxes.values())
    
    def clear_all(self):
        """Clear all bounding boxes"""
        count = len(self._bounding_boxes)
        self._bounding_boxes.clear()
        self.logger.info(f"Cleared {count} bounding boxes")
    
    def get_bbox_count(self) -> int:
        """Get count of bounding boxes"""
        return len(self._bounding_boxes)
    
    def find_overlapping_bboxes(self, x1: float, y1: float, x2: float, y2: float, 
                              threshold: float = 0.1) -> List[str]:
        """
        Find bounding boxes that overlap with given coordinates
        
        Args:
            x1, y1, x2, y2: Coordinates to check
            threshold: Minimum overlap area to consider overlapping
            
        Returns:
            List of bbox IDs that overlap
        """
        overlapping = []
        
        for bbox_id, bbox in self._bounding_boxes.items():
            overlap_area = self._calculate_overlap(
                x1, y1, x2, y2,
                bbox["x1"], bbox["y1"], bbox["x2"], bbox["y2"]
            )
            
            if overlap_area > threshold:
                overlapping.append(bbox_id)
        
        return overlapping
    
    def _validate_coordinates(self, x1: float, y1: float, x2: float, y2: float):
        """
        Validate normalized coordinates
        
        Args:
            x1, y1, x2, y2: Coordinates to validate
            
        Raises:
            ValueError: If coordinates are invalid
        """
        # All coordinates must be between 0.0 and 1.0
        if not (0.0 <= x1 <= 1.0 and 0.0 <= y1 <= 1.0 and 
                0.0 <= x2 <= 1.0 and 0.0 <= y2 <= 1.0):
            raise ValueError("Coordinates must be between 0 and 1")
        
        # x2 must be > x1, y2 must be > y1 (valid rectangle)
        if x2 <= x1 or y2 <= y1:
            raise ValueError("Invalid rectangle - x2 must be > x1 and y2 must be > y1")
        
        # Minimum size check (1% of image)
        width = x2 - x1
        height = y2 - y1
        if width < 0.01 or height < 0.01:
            raise ValueError("Bounding box must be at least 1% of image size")
    
    def _calculate_overlap(self, x1_a: float, y1_a: float, x2_a: float, y2_a: float,
                          x1_b: float, y1_b: float, x2_b: float, y2_b: float) -> float:
        """
        Calculate overlap area between two rectangles
        
        Returns:
            float: Overlap area (0.0 to 1.0)
        """
        # Calculate intersection rectangle
        left = max(x1_a, x1_b)
        top = max(y1_a, y1_b)
        right = min(x2_a, x2_b)
        bottom = min(y2_a, y2_b)
        
        # No intersection if rectangles don't overlap
        if left >= right or top >= bottom:
            return 0.0
        
        # Calculate intersection area
        intersection = (right - left) * (bottom - top)
        
        return intersection
    
    def add_annotation(self, bbox_obj):
        """Add annotation from BoundingBox object - compatibility method"""
        return self.create_bbox(bbox_obj.x1, bbox_obj.y1, bbox_obj.x2, bbox_obj.y2, bbox_obj.label)
    
    def get_annotations(self):
        """Get all annotations - compatibility method"""
        return self.get_all_bboxes()
    
    def __str__(self) -> str:
        return f"AnnotationEditor({self.get_bbox_count()} bounding boxes)"


# Alias for backward compatibility and testing
AnnotationManager = AnnotationEditor