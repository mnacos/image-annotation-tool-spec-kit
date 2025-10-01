"""
Integration test for complete GUI workflow
End-to-end testing of image loading, annotation, and export through GUI
"""

import pytest
import os
import time
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
from src.gui.main_window import MainWindow


@pytest.fixture
def app():
    """QApplication fixture for GUI tests"""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app
    app.quit()


@pytest.fixture
def main_window(app):
    """MainWindow fixture"""
    window = MainWindow()
    window.show()
    return window


class TestCompleteGUIWorkflow:
    """Integration test: Load image → Annotate → Save → Export → Verify"""
    
    @pytest.mark.gui
    def test_complete_gui_workflow(self, main_window):
        """End-to-end GUI workflow test - MUST FAIL until GUI is implemented"""
        # This test MUST fail until GUI components are implemented
        
        # Load image
        main_window.load_image("/test/data/sample.jpg")
        QTest.qWait(100)  # Allow UI to update
        assert main_window.current_image is not None
        
        # Create annotation via GUI interaction
        annotation_view = main_window.annotation_view
        
        # Simulate mouse drag to create bounding box
        start_point = annotation_view.mapFromScene(0.25 * 800, 0.30 * 600)
        end_point = annotation_view.mapFromScene(0.75 * 800, 0.80 * 600)
        
        QTest.mousePressAndWait(annotation_view, Qt.LeftButton, pos=start_point, delay=50)
        QTest.mouseMoveAndWait(annotation_view, pos=end_point, delay=50)
        QTest.mouseReleaseAndWait(annotation_view, Qt.LeftButton, pos=end_point, delay=50)
        
        # Add label through dialog
        main_window.current_annotation_label = "test_object"
        main_window.confirm_current_annotation()
        
        assert len(main_window.current_project.annotations) == 1
        
        # Save project
        project_path = "/tmp/test_project.json"
        main_window.save_project(project_path)
        assert os.path.exists(project_path)
        
        # Export CSV
        csv_path = "/tmp/test_export.csv"
        main_window.export_csv(csv_path)
        assert os.path.exists(csv_path)
        
        # Verify CSV content
        with open(csv_path, 'r') as f:
            content = f.read()
            assert "test_object" in content
            assert "0.25" in content and "0.30" in content
    
    @pytest.mark.gui
    def test_image_display_scaling(self, main_window):
        """Test that large images are properly scaled to fit window"""
        # This test MUST fail until image scaling is implemented
        
        # Load a large image that exceeds window size
        main_window.load_image("/test/data/large_image_5000x4000.jpg")
        QTest.qWait(200)  # Allow image processing
        
        annotation_view = main_window.annotation_view
        displayed_size = annotation_view.get_displayed_image_size()
        
        # Image should be scaled to fit window while maintaining aspect ratio
        assert displayed_size.width <= annotation_view.width()
        assert displayed_size.height <= annotation_view.height()
        
        # Aspect ratio should be preserved
        original_ratio = 5000 / 4000  # 1.25
        displayed_ratio = displayed_size.width / displayed_size.height
        assert abs(original_ratio - displayed_ratio) < 0.01
    
    @pytest.mark.gui
    def test_annotation_editing(self, main_window):
        """Test editing existing annotations through GUI"""
        # This test MUST fail until annotation editing is implemented
        
        # Load image and create initial annotation
        main_window.load_image("/test/data/sample.jpg")
        QTest.qWait(100)
        
        # Create bounding box programmatically for test setup
        bbox_id = main_window.create_annotation(0.2, 0.3, 0.6, 0.7, "original_label")
        
        # Select the annotation by clicking on it
        annotation_view = main_window.annotation_view
        bbox_center = annotation_view.mapFromScene(0.4 * 800, 0.5 * 600)
        QTest.mouseClickAndWait(annotation_view, Qt.LeftButton, pos=bbox_center, delay=50)
        
        # Verify annotation is selected
        assert main_window.selected_annotation_id == bbox_id
        
        # Edit the label
        main_window.edit_annotation_label(bbox_id, "edited_label")
        
        # Verify label was changed
        updated_annotation = main_window.get_annotation(bbox_id)
        assert updated_annotation.label == "edited_label"
    
    @pytest.mark.gui
    def test_empty_export_prevention(self, main_window):
        """Test that export is prevented when no annotations exist"""
        # This test MUST fail until export validation is implemented
        
        # Load image but don't create any annotations
        main_window.load_image("/test/data/sample.jpg")
        QTest.qWait(100)
        
        # Attempt to export - should show warning dialog
        export_result = main_window.attempt_export("/tmp/empty_export.csv")
        
        # Should return False and show warning
        assert export_result is False
        assert main_window.last_warning_message == "Please add at least one annotation before exporting"
        
        # CSV file should not be created
        assert not os.path.exists("/tmp/empty_export.csv")