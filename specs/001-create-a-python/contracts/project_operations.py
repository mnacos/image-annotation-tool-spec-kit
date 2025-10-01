"""
Contract Tests for Project Operations
Tests project save/load and session management functionality
"""

class TestProjectManagerContract:
    """Contract tests for Project save/load operations"""
    
    def test_save_project_to_json(self):
        """MUST save project data to JSON format with all annotations"""
        # This test MUST fail until ProjectManager is implemented
        from src.lib.project_manager import ProjectManager
        
        project_mgr = ProjectManager()
        project = project_mgr.create_project("Test Project", "/test/image.jpg")
        
        # Add some annotations
        project.add_annotation(0.2, 0.3, 0.6, 0.7, "test_label")
        
        # Save to file
        save_path = "/tmp/test_project.json"
        project_mgr.save_project(project, save_path)
        
        # Verify file exists and contains expected data
        import json
        with open(save_path, 'r') as f:
            data = json.load(f)
        
        assert data['project']['name'] == "Test Project"
        assert data['image']['path'] == "/test/image.jpg"
        assert len(data['annotations']) == 1
        assert data['annotations'][0]['label'] == "test_label"
    
    def test_load_project_from_json(self):
        """MUST load project data from JSON file and restore all annotations"""
        # This test MUST fail until ProjectManager is implemented
        from src.lib.project_manager import ProjectManager
        
        project_mgr = ProjectManager()
        
        # Load project from file
        project = project_mgr.load_project("/test/data/sample_project.json")
        
        assert project.name == "Sample Project"
        assert project.image_path == "/test/data/sample.jpg"
        assert len(project.annotations) > 0
    
    def test_reject_invalid_project_file(self):
        """MUST reject malformed or invalid project files"""
        # This test MUST fail until validation is implemented
        from src.lib.project_manager import ProjectManager
        
        project_mgr = ProjectManager()
        
        # Should raise specific error for invalid JSON
        with pytest.raises(ValueError, match="Invalid project file format"):
            project_mgr.load_project("/test/data/invalid.json")
    
    def test_handle_missing_image_file(self):
        """MUST handle projects where referenced image file is missing"""
        # This test MUST fail until error handling is implemented
        from src.lib.project_manager import ProjectManager
        
        project_mgr = ProjectManager()
        project = project_mgr.load_project("/test/data/missing_image_project.json")
        
        # Project should load but mark image as unavailable
        assert project.name is not None
        assert project.image_available == False
        assert project.error_message == "Referenced image file not found"

class TestExportOperationsContract:
    """Contract tests for CSV export functionality"""
    
    def test_export_annotations_to_csv(self):
        """MUST export all project annotations to CSV with normalized coordinates"""
        # This test MUST fail until Exporter is implemented
        from src.lib.exporter import Exporter
        
        exporter = Exporter()
        
        # Create mock project with annotations
        project_data = {
            'image_path': '/test/image.jpg',
            'annotations': [
                {'x1': 0.25, 'y1': 0.30, 'x2': 0.75, 'y2': 0.80, 'label': 'object1'},
                {'x1': 0.10, 'y1': 0.50, 'x2': 0.40, 'y2': 0.90, 'label': 'object2'}
            ]
        }
        
        export_path = "/tmp/test_export.csv"
        exporter.export_to_csv(project_data, export_path)
        
        # Verify CSV format and content
        import csv
        with open(export_path, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 2
        assert rows[0]['image_path'] == '/test/image.jpg'
        assert rows[0]['label'] == 'object1'
        assert float(rows[0]['x1']) == 0.25
    
    def test_prevent_empty_export(self):
        """MUST prevent exporting projects with no annotations"""
        # This test MUST fail until validation is implemented
        from src.lib.exporter import Exporter
        
        exporter = Exporter()
        
        empty_project = {
            'image_path': '/test/image.jpg',
            'annotations': []
        }
        
        with pytest.raises(ValueError, match="Cannot export project with no annotations"):
            exporter.export_to_csv(empty_project, "/tmp/empty.csv")