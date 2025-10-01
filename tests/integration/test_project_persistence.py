"""
Integration test for project persistence
Tests save/load project functionality and data integrity
"""

import pytest
import json
import os
import tempfile
from src.lib.project_manager import ProjectManager
from src.models.project import Project
from src.models.bounding_box import BoundingBox


class TestProjectPersistence:
    """Integration test: Save project → Close → Reload → Verify data integrity"""
    
    def test_project_save_load_cycle(self):
        """Test complete save/load cycle with data integrity verification"""
        # This test MUST fail until ProjectManager is implemented
        project_mgr = ProjectManager()
        
        # Create project with annotations
        project = project_mgr.create_project("Wildlife Survey", "/test/data/forest.jpg")
        
        # Add multiple annotations to test data integrity
        bbox1 = project.add_annotation(0.1, 0.2, 0.3, 0.4, "deer")
        bbox2 = project.add_annotation(0.5, 0.6, 0.7, 0.8, "bird") 
        bbox3 = project.add_annotation(0.15, 0.25, 0.45, 0.65, "tree")
        
        original_count = len(project.annotations)
        original_labels = [bbox.label for bbox in project.annotations]
        original_coords = [(bbox.x1, bbox.y1, bbox.x2, bbox.y2) for bbox in project.annotations]
        
        # Save project to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            project_path = f.name
        
        project_mgr.save_project(project, project_path)
        
        # Verify file exists and has expected structure
        assert os.path.exists(project_path)
        
        with open(project_path, 'r') as f:
            saved_data = json.load(f)
        
        assert saved_data['project']['name'] == "Wildlife Survey"
        assert saved_data['image']['path'] == "/test/data/forest.jpg" 
        assert len(saved_data['annotations']) == 3
        
        # Clear current project (simulate application restart)
        project_mgr.clear_current_project()
        
        # Load project from file
        loaded_project = project_mgr.load_project(project_path)
        
        # Verify data integrity after reload
        assert loaded_project.name == "Wildlife Survey"
        assert loaded_project.image_path == "/test/data/forest.jpg"
        assert len(loaded_project.annotations) == original_count
        
        # Verify all annotations preserved exactly
        loaded_labels = [bbox.label for bbox in loaded_project.annotations]
        loaded_coords = [(bbox.x1, bbox.y1, bbox.x2, bbox.y2) for bbox in loaded_project.annotations]
        
        assert set(loaded_labels) == set(original_labels)
        assert set(loaded_coords) == set(original_coords)
        
        # Cleanup
        os.unlink(project_path)
    
    def test_project_metadata_persistence(self):
        """Test that project metadata is correctly preserved"""
        # This test MUST fail until Project model is implemented
        project_mgr = ProjectManager()
        
        # Create project with metadata
        project = project_mgr.create_project(
            name="Test Project",
            image_path="/test/image.jpg",
            description="Test description for persistence"
        )
        
        original_created_at = project.created_at
        original_id = project.id
        
        # Save and reload
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            project_path = f.name
        
        project_mgr.save_project(project, project_path)
        loaded_project = project_mgr.load_project(project_path)
        
        # Verify metadata preservation
        assert loaded_project.id == original_id
        assert loaded_project.name == "Test Project"
        assert loaded_project.description == "Test description for persistence"
        assert loaded_project.created_at == original_created_at
        assert loaded_project.last_saved is not None
        
        # Cleanup
        os.unlink(project_path)
    
    def test_invalid_project_file_handling(self):
        """Test handling of corrupted or invalid project files"""
        # This test MUST fail until error handling is implemented
        project_mgr = ProjectManager()
        
        # Test malformed JSON
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{ invalid json syntax")
            malformed_path = f.name
        
        with pytest.raises(ValueError, match="Invalid project file format"):
            project_mgr.load_project(malformed_path)
        
        os.unlink(malformed_path)
        
        # Test missing required fields
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"incomplete": "data"}, f)
            incomplete_path = f.name
        
        with pytest.raises(ValueError, match="Missing required project fields"):
            project_mgr.load_project(incomplete_path)
        
        os.unlink(incomplete_path)
    
    def test_missing_image_file_handling(self):
        """Test graceful handling when referenced image file is missing"""
        # This test MUST fail until missing file handling is implemented
        project_mgr = ProjectManager()
        
        # Create valid project data but with non-existent image
        project_data = {
            "version": "1.0",
            "project": {
                "id": "test-proj-123",
                "name": "Missing Image Test",
                "created_at": "2025-10-01T10:00:00Z",
                "last_saved": "2025-10-01T10:30:00Z"
            },
            "image": {
                "path": "/nonexistent/path/missing.jpg",
                "width": 1920,
                "height": 1080,
                "format": "JPEG"
            },
            "annotations": []
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(project_data, f)
            project_path = f.name
        
        # Should load project but mark image as unavailable
        project = project_mgr.load_project(project_path)
        
        assert project.name == "Missing Image Test"
        assert project.image_available == False
        assert "not found" in project.error_message.lower()
        
        # Cleanup
        os.unlink(project_path)
    
    def test_auto_backup_on_save(self):
        """Test that backup files are created when saving over existing projects"""
        # This test MUST fail until backup functionality is implemented
        project_mgr = ProjectManager()
        
        # Create and save initial project
        project = project_mgr.create_project("Backup Test", "/test/image.jpg")
        project.add_annotation(0.1, 0.1, 0.2, 0.2, "original")
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            project_path = f.name
        
        project_mgr.save_project(project, project_path)
        
        # Modify and save again
        project.add_annotation(0.3, 0.3, 0.4, 0.4, "updated")
        project_mgr.save_project(project, project_path)
        
        # Backup file should exist
        backup_path = project_path + ".backup"
        assert os.path.exists(backup_path)
        
        # Backup should contain original version (1 annotation)
        with open(backup_path, 'r') as f:
            backup_data = json.load(f)
        
        assert len(backup_data['annotations']) == 1
        assert backup_data['annotations'][0]['label'] == "original"
        
        # Current file should have updated version (2 annotations)
        with open(project_path, 'r') as f:
            current_data = json.load(f)
        
        assert len(current_data['annotations']) == 2
        
        # Cleanup
        os.unlink(project_path)
        os.unlink(backup_path)