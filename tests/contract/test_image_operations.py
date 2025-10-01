"""
Contract Tests for Image Operations
Tests the core image loading and validation functionality
"""

import pytest
from pathlib import Path
from src.lib.image_loader import ImageLoader
from src.models.image import Image


class TestImageLoaderContract:
    """Contract tests for ImageLoader library"""
    
    def test_load_valid_png_image(self):
        """MUST load valid PNG image files and return Image object"""
        loader = ImageLoader()
        # This test MUST fail until ImageLoader is implemented
        image = loader.load("/test/data/sample.png")
        
        assert isinstance(image, Image)
        assert image.format == "PNG"
        assert image.width > 0
        assert image.height > 0
        assert image.path == "/test/data/sample.png"
    
    def test_load_valid_jpeg_image(self):
        """MUST load valid JPEG image files and return Image object"""
        loader = ImageLoader()
        # This test MUST fail until ImageLoader is implemented
        image = loader.load("/test/data/sample.jpg")
        
        assert isinstance(image, Image)
        assert image.format == "JPEG"
        assert image.width > 0
        assert image.height > 0
    
    def test_reject_unsupported_format(self):
        """MUST reject unsupported image formats with specific error"""
        loader = ImageLoader()
        # This test MUST fail until ImageLoader is implemented
        with pytest.raises(ValueError, match="Unsupported image format"):
            loader.load("/test/data/sample.tiff")
    
    def test_reject_nonexistent_file(self):
        """MUST reject non-existent files with FileNotFoundError"""
        loader = ImageLoader()
        # This test MUST fail until ImageLoader is implemented
        with pytest.raises(FileNotFoundError):
            loader.load("/nonexistent/path.jpg")
    
    def test_reject_corrupted_image(self):
        """MUST reject corrupted image files with specific error"""
        loader = ImageLoader()
        # This test MUST fail until ImageLoader is implemented
        with pytest.raises(ValueError, match="Corrupted image file"):
            loader.load("/test/data/corrupted.jpg")


class TestImageScalingContract:
    """Contract tests for image display scaling"""
    
    def test_scale_large_image_to_fit_window(self):
        """MUST scale images larger than window to fit while preserving aspect ratio"""
        loader = ImageLoader()
        # This test MUST fail until scaling is implemented
        image = loader.load("/test/data/large_image_5000x4000.jpg")
        scaled_dims = loader.calculate_display_size(image, max_width=800, max_height=600)
        
        assert scaled_dims.width <= 800
        assert scaled_dims.height <= 600
        # Aspect ratio preserved
        original_ratio = image.width / image.height
        scaled_ratio = scaled_dims.width / scaled_dims.height
        assert abs(original_ratio - scaled_ratio) < 0.01