"""
Exporter library for the annotation tool
Handles CSV export of annotation data with normalized coordinates
"""

import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from src.models.export_result import ExportResult


class Exporter:
    """
    Handles exporting annotation data to CSV format
    
    CSV Format (v1.0):
    - image_path: Full path to source image
    - bbox_id: Unique identifier for bounding box
    - x1, y1: Top-left corner (normalized 0.0-1.0)
    - x2, y2: Bottom-right corner (normalized 0.0-1.0) 
    - width, height: Calculated dimensions (normalized 0.0-1.0)
    - label: Classification label
    - created_at: Timestamp when annotation was created
    """
    
    def __init__(self):
        self.format_version = "1.0"
    
    def export_to_csv(self, project_data: Dict[str, Any], export_path: str) -> ExportResult:
        """
        Export project annotations to CSV file
        
        Args:
            project_data: Dictionary containing image_path and annotations
            export_path: Path where CSV file should be saved
            
        Returns:
            ExportResult with export details and status
            
        Raises:
            ValueError: If project has no annotations or invalid data
            IOError: If unable to write to export path
        """
        # Validate input data
        if not project_data:
            raise ValueError("Project data cannot be empty")
        
        if 'annotations' not in project_data:
            raise ValueError("Project data must contain annotations")
        
        annotations = project_data['annotations']
        if not annotations:
            raise ValueError("Cannot export project with no annotations")
        
        image_path = project_data.get('image_path', '')
        if not image_path:
            raise ValueError("Project data must contain image_path")
        
        # Validate export path
        export_file = Path(export_path)
        if not export_file.parent.exists():
            raise ValueError(f"Export directory does not exist: {export_file.parent}")
        
        try:
            # Write CSV file
            with open(export_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'image_path', 'bbox_id', 'x1', 'y1', 'x2', 'y2',
                    'width', 'height', 'label', 'created_at'
                ]
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                # Write each annotation
                for i, annotation in enumerate(annotations):
                    # Calculate width and height from coordinates
                    x1 = float(annotation['x1'])
                    y1 = float(annotation['y1']) 
                    x2 = float(annotation['x2'])
                    y2 = float(annotation['y2'])
                    
                    width = x2 - x1
                    height = y2 - y1
                    
                    # Validate normalized coordinates
                    if not (0.0 <= x1 <= 1.0 and 0.0 <= y1 <= 1.0 and 
                           0.0 <= x2 <= 1.0 and 0.0 <= y2 <= 1.0):
                        raise ValueError(f"Coordinates must be normalized (0.0-1.0): {annotation}")
                    
                    if width <= 0 or height <= 0:
                        raise ValueError(f"Invalid bounding box dimensions: {annotation}")
                    
                    row = {
                        'image_path': image_path,
                        'bbox_id': f"{Path(image_path).stem}_{i:04d}",
                        'x1': x1,
                        'y1': y1,
                        'x2': x2,
                        'y2': y2,
                        'width': width,
                        'height': height,
                        'label': annotation.get('label', ''),
                        'created_at': annotation.get('created_at', datetime.now().isoformat())
                    }
                    
                    writer.writerow(row)
            
            # Create successful export result
            project_id = project_data.get('project_id', Path(image_path).stem)
            result = ExportResult(
                project_id=project_id,
                file_path=export_path,
                record_count=len(annotations),
                format_version=self.format_version
            )
            
            return result
            
        except (IOError, OSError) as e:
            raise IOError(f"Unable to write CSV file: {e}")
    
    def validate_export_data(self, project_data: Dict[str, Any]) -> List[str]:
        """
        Validate project data before export
        
        Args:
            project_data: Dictionary containing image_path and annotations
            
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        if not project_data:
            errors.append("Project data cannot be empty")
            return errors
        
        if 'annotations' not in project_data:
            errors.append("Project data must contain annotations")
            return errors
        
        annotations = project_data['annotations']
        if not annotations:
            errors.append("Cannot export project with no annotations")
        
        if not project_data.get('image_path'):
            errors.append("Project data must contain image_path")
        
        # Validate each annotation
        for i, annotation in enumerate(annotations):
            required_fields = ['x1', 'y1', 'x2', 'y2']
            for field in required_fields:
                if field not in annotation:
                    errors.append(f"Annotation {i} missing required field: {field}")
                    continue
                
                try:
                    value = float(annotation[field])
                    if not (0.0 <= value <= 1.0):
                        errors.append(f"Annotation {i} field {field} must be normalized (0.0-1.0): {value}")
                except (ValueError, TypeError):
                    errors.append(f"Annotation {i} field {field} must be numeric: {annotation[field]}")
            
            # Check bounding box validity
            if all(field in annotation for field in required_fields):
                try:
                    x1, y1, x2, y2 = [float(annotation[f]) for f in required_fields]
                    if x2 <= x1 or y2 <= y1:
                        errors.append(f"Annotation {i} has invalid bounding box dimensions")
                except (ValueError, TypeError):
                    pass  # Already caught above
        
        return errors
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported export formats"""
        return ["csv"]
    
    def get_csv_schema(self) -> List[str]:
        """Get CSV column schema"""
        return [
            "image_path", "bbox_id", "x1", "y1", "x2", "y2",
            "width", "height", "label", "created_at"
        ]