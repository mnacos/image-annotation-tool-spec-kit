"""
Unit tests for core data models
Tests Image, BoundingBox, Project, and ExportResult models
"""

import pytest
from datetime import datetime, timedelta
from pathlib import Path

import sys
sys.path.append('.')

from src.models.image import Image, ImageState
from src.models.bounding_box import BoundingBox, BoundingBoxState
from src.models.project import Project, ProjectState
from src.models.export_result import ExportResult


class TestImage:
    """Unit tests for Image model"""
    
    def test_image_creation(self):
        """Test basic image model creation"""
        image = Image(
            path="/test/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            file_size=2048000,
            last_modified=datetime.now()
        )
        
        assert image.path == "/test/image.jpg"
        assert image.width == 1920
        assert image.height == 1080
        assert image.format == "JPEG"
        assert image.file_size == 2048000
        assert image.state == ImageState.NEW
    
    def test_image_validation(self):
        """Test image model validation"""
        # Test negative dimensions
        with pytest.raises(ValueError, match="Width must be positive"):
            Image("/test/image.jpg", -100, 1080, "JPEG")
        
        with pytest.raises(ValueError, match="Height must be positive"):
            Image("/test/image.jpg", 1920, -100, "JPEG")
        
        # Test empty path
        with pytest.raises(ValueError, match="Path cannot be empty"):
            Image("", 1920, 1080, "JPEG")
        
        # Test invalid format
        with pytest.raises(ValueError, match="Unsupported image format"):
            Image("/test/image.txt", 1920, 1080, "TXT")
    
    def test_image_properties(self):
        """Test calculated properties"""
        image = Image("/test/image.jpg", 1920, 1080, "JPEG", 2048000)
        
        # Test aspect ratio
        assert image.aspect_ratio == pytest.approx(1920/1080, rel=1e-3)
        
        # Test megapixels
        expected_mp = (1920 * 1080) / 1_000_000
        assert image.megapixels == pytest.approx(expected_mp, rel=1e-3)
        
        # Test filename
        assert image.filename == "image.jpg"
        
        # Test file size MB
        expected_mb = 2048000 / (1024 * 1024)
        assert image.file_size_mb == pytest.approx(expected_mb, rel=1e-3)
    
    def test_image_state_management(self):
        """Test image state transitions"""
        image = Image("/test/image.jpg", 1920, 1080, "JPEG")
        
        # Test initial state
        assert image.state == ImageState.NEW
        
        # Test state transitions
        image.set_state(ImageState.LOADING)
        assert image.state == ImageState.LOADING
        
        image.set_state(ImageState.LOADED)
        assert image.state == ImageState.LOADED
        
        image.set_state(ImageState.ERROR)
        assert image.state == ImageState.ERROR
    
    def test_image_serialization(self):
        """Test image model serialization"""
        now = datetime.now()
        image = Image("/test/image.jpg", 1920, 1080, "JPEG", 2048000, now)
        
        # Test to_dict
        data = image.to_dict()
        assert data["path"] == "/test/image.jpg"
        assert data["width"] == 1920
        assert data["height"] == 1080
        assert data["format"] == "JPEG"
        assert data["file_size"] == 2048000
        
        # Test from_dict
        restored = Image.from_dict(data)
        assert restored.path == image.path
        assert restored.width == image.width
        assert restored.height == image.height
        assert restored.format == image.format


class TestBoundingBox:
    """Unit tests for BoundingBox model"""
    
    def test_bbox_creation(self):
        """Test basic bounding box creation"""
        bbox = BoundingBox(0.1, 0.2, 0.7, 0.8, "test_object")
        
        assert bbox.x1 == 0.1
        assert bbox.y1 == 0.2
        assert bbox.x2 == 0.7
        assert bbox.y2 == 0.8
        assert bbox.label == "test_object"
        assert bbox.state == BoundingBoxState.NEW
        assert bbox.bbox_id is not None
    
    def test_bbox_validation(self):
        """Test bounding box validation"""
        # Test coordinate bounds
        with pytest.raises(ValueError, match="Coordinates must be between 0.0 and 1.0"):
            BoundingBox(-0.1, 0.2, 0.7, 0.8, "test")
        
        with pytest.raises(ValueError, match="Coordinates must be between 0.0 and 1.0"):
            BoundingBox(0.1, 1.2, 0.7, 0.8, "test")
        
        # Test box validity
        with pytest.raises(ValueError, match="x2 must be greater than x1"):
            BoundingBox(0.7, 0.2, 0.1, 0.8, "test")
        
        with pytest.raises(ValueError, match="y2 must be greater than y1"):
            BoundingBox(0.1, 0.8, 0.7, 0.2, "test")
        
        # Test minimum size
        with pytest.raises(ValueError, match="Bounding box too small"):
            BoundingBox(0.1, 0.2, 0.101, 0.201, "test")
    
    def test_bbox_properties(self):
        """Test calculated properties"""
        bbox = BoundingBox(0.1, 0.2, 0.7, 0.8, "test_object")
        
        # Test dimensions
        assert bbox.width == pytest.approx(0.6, rel=1e-3)
        assert bbox.height == pytest.approx(0.6, rel=1e-3)
        assert bbox.area == pytest.approx(0.36, rel=1e-3)
        
        # Test center
        center = bbox.center
        assert center[0] == pytest.approx(0.4, rel=1e-3)  # (0.1 + 0.7) / 2
        assert center[1] == pytest.approx(0.5, rel=1e-3)  # (0.2 + 0.8) / 2
    
    def test_bbox_operations(self):
        """Test bounding box operations"""
        bbox1 = BoundingBox(0.1, 0.2, 0.5, 0.6, "object1")
        bbox2 = BoundingBox(0.3, 0.4, 0.7, 0.8, "object2")
        
        # Test overlap detection
        assert bbox1.overlaps_with(bbox2)
        
        # Test non-overlapping boxes
        bbox3 = BoundingBox(0.8, 0.8, 0.9, 0.9, "object3")
        assert not bbox1.overlaps_with(bbox3)
        
        # Test distance calculation
        distance = bbox1.distance_to(bbox3)
        assert distance > 0
    
    def test_bbox_serialization(self):
        """Test bounding box serialization"""
        bbox = BoundingBox(0.1, 0.2, 0.7, 0.8, "test_object")
        
        # Test to_dict
        data = bbox.to_dict()
        assert data["x1"] == 0.1
        assert data["y1"] == 0.2
        assert data["x2"] == 0.7
        assert data["y2"] == 0.8
        assert data["label"] == "test_object"
        
        # Test from_dict
        restored = BoundingBox.from_dict(data)
        assert restored.x1 == bbox.x1
        assert restored.y1 == bbox.y1
        assert restored.x2 == bbox.x2
        assert restored.y2 == bbox.y2
        assert restored.label == bbox.label


class TestProject:
    """Unit tests for Project model"""
    
    def test_project_creation(self):
        """Test basic project creation"""
        project = Project("Test Project", "/test/image.jpg")
        
        assert project.name == "Test Project"
        assert project.image_path == "/test/image.jpg"
        assert project.state == ProjectState.NEW
        assert len(project.annotations) == 0
        assert project.image_available == True
    
    def test_project_validation(self):
        """Test project validation"""
        # Test empty name
        with pytest.raises(ValueError, match="Project name cannot be empty"):
            Project("", "/test/image.jpg")
        
        # Test long name
        with pytest.raises(ValueError, match="Project name too long"):
            Project("x" * 101, "/test/image.jpg")
        
        # Test empty image path
        with pytest.raises(ValueError, match="Image path cannot be empty"):
            Project("Test", "")
    
    def test_annotation_management(self):
        """Test annotation operations"""
        project = Project("Test Project", "/test/image.jpg")
        
        # Add annotation
        bbox_id = project.add_annotation(0.1, 0.2, 0.3, 0.4, "object1")
        assert len(project.annotations) == 1
        
        # Find annotation
        bbox = project.get_annotation(bbox_id)
        assert bbox is not None
        assert bbox.label == "object1"
        
        # Update annotation
        project.update_annotation(bbox_id, label="updated_object")
        bbox = project.get_annotation(bbox_id)
        assert bbox.label == "updated_object"
        
        # Remove annotation
        project.remove_annotation(bbox_id)
        assert len(project.annotations) == 0
    
    def test_project_serialization(self):
        """Test project serialization"""
        project = Project("Test Project", "/test/image.jpg", "Test description")
        project.add_annotation(0.1, 0.2, 0.3, 0.4, "object1")
        
        # Test to_dict
        data = project.to_dict()
        assert data["name"] == "Test Project"
        assert data["image_path"] == "/test/image.jpg"
        assert data["description"] == "Test description"
        assert len(data["annotations"]) == 1
        
        # Test from_dict
        restored = Project.from_dict(data)
        assert restored.name == project.name
        assert restored.image_path == project.image_path
        assert restored.description == project.description
        assert len(restored.annotations) == 1


class TestExportResult:
    """Unit tests for ExportResult model"""
    
    def test_export_result_creation(self):
        """Test basic export result creation"""
        result = ExportResult(
            project_id="test_project",
            file_path="/tmp/export.csv",
            record_count=5
        )
        
        assert result.project_id == "test_project"
        assert result.file_path == "/tmp/export.csv"
        assert result.record_count == 5
        assert result.format_version == "1.0"
        assert result.success == True
    
    def test_export_result_validation(self):
        """Test export result validation"""
        # Test negative record count
        with pytest.raises(ValueError, match="Record count cannot be negative"):
            ExportResult("test", "/tmp/export.csv", -1)
        
        # Test empty file path
        with pytest.raises(ValueError, match="File path cannot be empty"):
            ExportResult("test", "", 5)
        
        # Test zero records for successful export
        with pytest.raises(ValueError, match="Cannot export project with no annotations"):
            ExportResult("test", "/tmp/export.csv", 0, success=True)
    
    def test_export_result_properties(self):
        """Test export result properties"""
        result = ExportResult("test", "/tmp/test_export.csv", 10)
        
        # Test filename extraction
        assert result.filename == "test_export.csv"
        
        # Test CSV schema
        schema = result.get_csv_schema()
        expected_columns = ["image_path", "bbox_id", "x1", "y1", "x2", "y2", 
                          "width", "height", "label", "created_at"]
        assert schema == expected_columns
    
    def test_export_result_error_handling(self):
        """Test export result error handling"""
        result = ExportResult("test", "/tmp/export.csv", 5)
        
        # Mark as failed
        result.mark_failed("Export error occurred")
        
        assert result.success == False
        assert result.error_message == "Export error occurred"
        assert result.record_count == 0
    
    def test_export_result_serialization(self):
        """Test export result serialization"""
        result = ExportResult("test_project", "/tmp/export.csv", 15)
        
        # Test to_dict
        data = result.to_dict()
        assert data["project_id"] == "test_project"
        assert data["file_path"] == "/tmp/export.csv"
        assert data["record_count"] == 15
        assert data["format_version"] == "1.0"
        
        # Test from_dict
        restored = ExportResult.from_dict(data)
        assert restored.project_id == result.project_id
        assert restored.file_path == result.file_path
        assert restored.record_count == result.record_count


# Helper function to run tests without pytest
def run_basic_tests():
    """Run basic unit tests without pytest framework"""
    print("=== Running Unit Tests ===")
    
    # Test Image model
    try:
        image = Image("/test/image.jpg", 1920, 1080, "JPEG")
        assert image.aspect_ratio == pytest.approx(1920/1080, rel=1e-3)
        print("✓ Image model tests passed")
    except Exception as e:
        print(f"✗ Image model tests failed: {e}")
    
    # Test BoundingBox model
    try:
        bbox = BoundingBox(0.1, 0.2, 0.7, 0.8, "test")
        assert bbox.width == pytest.approx(0.6, rel=1e-3)
        print("✓ BoundingBox model tests passed")
    except Exception as e:
        print(f"✗ BoundingBox model tests failed: {e}")
    
    # Test Project model
    try:
        project = Project("Test", "/test/image.jpg")
        bbox_id = project.add_annotation(0.1, 0.2, 0.3, 0.4, "object")
        assert len(project.annotations) == 1
        print("✓ Project model tests passed")
    except Exception as e:
        print(f"✗ Project model tests failed: {e}")
    
    # Test ExportResult model
    try:
        result = ExportResult("test", "/tmp/export.csv", 5)
        assert result.filename == "export.csv"
        print("✓ ExportResult model tests passed")
    except Exception as e:
        print(f"✗ ExportResult model tests failed: {e}")
    
    print("=== Unit Tests Complete ===")


if __name__ == "__main__":
    # Define a minimal pytest.approx for basic testing
    class ApproxComparer:
        def __init__(self, expected, rel=1e-6):
            self.expected = expected
            self.rel = rel
        
        def __eq__(self, actual):
            return abs(actual - self.expected) <= self.rel * abs(self.expected)
    
    pytest.approx = ApproxComparer
    
    run_basic_tests()