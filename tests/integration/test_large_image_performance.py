"""Integration test for large image handling performance"""
import pytest
import time
from src.lib.image_loader import ImageLoader
from src.gui.main_window import MainWindow

class TestLargeImagePerformance:
    def test_large_image_loading_performance(self):
        """Test 50MP image loads in <5 seconds"""
        # MUST fail until implemented
        loader = ImageLoader()
        start_time = time.time()
        image = loader.load("/test/data/large_50mp.jpg")
        load_time = time.time() - start_time
        assert load_time < 5.0
        assert image.width * image.height > 50_000_000