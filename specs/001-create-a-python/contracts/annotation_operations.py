"""
Contract Tests for Annotation Operations  
Tests bounding box creation, editing, and validation
"""

class TestBoundingBoxContract:
    """Contract tests for BoundingBox operations"""
    
    def test_create_valid_bounding_box(self):
        """MUST create BoundingBox with normalized coordinates"""
        # This test MUST fail until BoundingBox is implemented
        from src.models.bounding_box import BoundingBox
        
        bbox = BoundingBox(
            x1=0.25, y1=0.30,
            x2=0.75, y2=0.80,
            label="test_object"
        )
        
        assert bbox.x1 == 0.25
        assert bbox.y1 == 0.30
        assert bbox.x2 == 0.75
        assert bbox.y2 == 0.80
        assert bbox.label == "test_object"
        assert bbox.id is not None
    
    def test_reject_invalid_coordinates(self):
        """MUST reject coordinates outside 0-1 range"""
        # This test MUST fail until validation is implemented
        from src.models.bounding_box import BoundingBox
        
        with pytest.raises(ValueError, match="Coordinates must be between 0 and 1"):
            BoundingBox(x1=-0.1, y1=0.5, x2=0.8, y2=0.9, label="invalid")
    
    def test_reject_inverted_rectangle(self):
        """MUST reject rectangles where x2 <= x1 or y2 <= y1"""
        # This test MUST fail until validation is implemented
        from src.models.bounding_box import BoundingBox
        
        with pytest.raises(ValueError, match="Invalid rectangle"):
            BoundingBox(x1=0.8, y1=0.3, x2=0.2, y2=0.7, label="inverted")
    
    def test_reject_empty_label(self):
        """MUST reject empty or whitespace-only labels"""
        # This test MUST fail until validation is implemented
        from src.models.bounding_box import BoundingBox
        
        with pytest.raises(ValueError, match="Label cannot be empty"):
            BoundingBox(x1=0.2, y1=0.3, x2=0.8, y2=0.7, label="   ")

class TestAnnotationEditorContract:
    """Contract tests for annotation editing operations"""
    
    def test_move_bounding_box(self):
        """MUST allow moving existing bounding boxes"""
        # This test MUST fail until AnnotationEditor is implemented
        from src.lib.annotation import AnnotationEditor
        
        editor = AnnotationEditor()
        bbox_id = editor.create_bbox(0.2, 0.3, 0.4, 0.5, "original")
        
        editor.move_bbox(bbox_id, new_x1=0.3, new_y1=0.4)
        updated_bbox = editor.get_bbox(bbox_id)
        
        assert updated_bbox.x1 == 0.3
        assert updated_bbox.y1 == 0.4
        assert updated_bbox.x2 == 0.5  # relative position maintained
        assert updated_bbox.y2 == 0.6
    
    def test_resize_bounding_box(self):
        """MUST allow resizing existing bounding boxes"""
        # This test MUST fail until AnnotationEditor is implemented
        from src.lib.annotation import AnnotationEditor
        
        editor = AnnotationEditor()
        bbox_id = editor.create_bbox(0.2, 0.3, 0.6, 0.7, "resizable")
        
        editor.resize_bbox(bbox_id, new_x2=0.8, new_y2=0.9)
        updated_bbox = editor.get_bbox(bbox_id)
        
        assert updated_bbox.x2 == 0.8
        assert updated_bbox.y2 == 0.9
    
    def test_delete_bounding_box(self):
        """MUST allow deletion of existing bounding boxes"""
        # This test MUST fail until AnnotationEditor is implemented
        from src.lib.annotation import AnnotationEditor
        
        editor = AnnotationEditor()
        bbox_id = editor.create_bbox(0.2, 0.3, 0.6, 0.7, "deletable")
        
        assert editor.bbox_exists(bbox_id)
        editor.delete_bbox(bbox_id)
        assert not editor.bbox_exists(bbox_id)