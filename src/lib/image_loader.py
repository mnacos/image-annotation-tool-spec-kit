"""
ImageLoader library for the annotation tool
Image loading and validation functionality
"""

from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple, List, NamedTuple
import logging

from PIL import Image as PILImage, ImageFile
from src.models.image import Image, ImageState

# Enable loading of truncated images
ImageFile.LOAD_TRUNCATED_IMAGES = True

logger = logging.getLogger(__name__)


class DisplaySize(NamedTuple):
    """Container for display dimensions"""
    width: int
    height: int


class ImageLoader:
    """
    Core image loading and validation library
    
    Handles:
    - Loading PNG and JPEG images
    - Format validation
    - Size calculation and scaling
    - Error handling for corrupted files
    """
    
    SUPPORTED_FORMATS = {"PNG", "JPEG", "JPG"}
    MAX_IMAGE_SIZE = 100_000_000  # 100MP max
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".ImageLoader")
    
    def load(self, image_path: str) -> Image:
        """
        Load image from filesystem path and return Image model
        
        Args:
            image_path: Absolute path to image file
            
        Returns:
            Image: Validated Image model object
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If format unsupported or file corrupted
        """
        path = Path(image_path)
        
        # Check file exists
        if not path.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        if not path.is_file():
            raise FileNotFoundError(f"Path is not a file: {image_path}")
        
        try:
            # Load with PIL
            with PILImage.open(path) as pil_image:
                # Verify format
                if pil_image.format not in self.SUPPORTED_FORMATS:
                    raise ValueError(f"Unsupported image format: {pil_image.format}")
                
                # Check for corruption by attempting to load image data
                try:
                    pil_image.verify()
                except Exception as e:
                    raise ValueError(f"Corrupted image file: {str(e)}")
                
                # Re-open for getting metadata (verify() closes the image)
                with PILImage.open(path) as pil_image_meta:
                    width, height = pil_image_meta.size
                    format_name = pil_image_meta.format
                    
                    # Convert JPG to JPEG for consistency
                    if format_name == "JPG":
                        format_name = "JPEG"
                    
                    # Check image size limits
                    megapixels = (width * height) / 1_000_000
                    if width * height > self.MAX_IMAGE_SIZE:
                        self.logger.warning(f"Large image loaded: {megapixels:.1f}MP")
                    
                    # Get file stats
                    file_stat = path.stat()
                    
                    # Create Image model
                    image = Image(
                        path=str(path.absolute()),
                        width=width,
                        height=height,
                        format=format_name,
                        file_size=file_stat.st_size,
                        last_modified=datetime.fromtimestamp(file_stat.st_mtime)
                    )
                    
                    image.set_state(ImageState.LOADED)
                    
                    self.logger.info(f"Loaded image: {path.name} ({width}x{height}, {format_name})")
                    return image
        
        except (IOError, OSError) as e:
            raise ValueError(f"Failed to load image: {str(e)}")
        except Exception as e:
            raise ValueError(f"Corrupted image file: {str(e)}")
    
    def calculate_display_size(self, image: Image, max_width: int, max_height: int) -> DisplaySize:
        """
        Calculate scaled size for display while preserving aspect ratio
        
        Args:
            image: Image model object
            max_width: Maximum display width
            max_height: Maximum display height
            
        Returns:
            DisplaySize: Calculated display dimensions
        """
        # Get original dimensions
        orig_width = image.width
        orig_height = image.height
        
        # If image fits within bounds, return original size
        if orig_width <= max_width and orig_height <= max_height:
            return DisplaySize(orig_width, orig_height)
        
        # Calculate scaling factors
        width_scale = max_width / orig_width
        height_scale = max_height / orig_height
        
        # Use the smaller scale factor to ensure image fits in both dimensions
        scale_factor = min(width_scale, height_scale)
        
        # Calculate new dimensions
        new_width = int(orig_width * scale_factor)
        new_height = int(orig_height * scale_factor)
        
        self.logger.debug(f"Scaled image from {orig_width}x{orig_height} to {new_width}x{new_height}")
        
        return DisplaySize(new_width, new_height)
    
    def get_optimal_display_size(self, image: Image, target_mp: float = 2.0) -> DisplaySize:
        """
        Calculate optimal display size for large images based on target megapixels
        
        Args:
            image: Image model object
            target_mp: Target megapixels for display (default 2MP)
            
        Returns:
            DisplaySize: Optimal display dimensions
        """
        current_mp = image.megapixels
        
        if current_mp <= target_mp:
            return DisplaySize(image.width, image.height)
        
        # Calculate scale factor to reach target MP
        scale_factor = (target_mp / current_mp) ** 0.5
        
        new_width = int(image.width * scale_factor)
        new_height = int(image.height * scale_factor)
        
        return DisplaySize(new_width, new_height)
    
    def validate_format(self, image_path: str) -> bool:
        """
        Quick validation of image format without full loading
        
        Args:
            image_path: Path to image file
            
        Returns:
            bool: True if format is supported
        """
        try:
            with PILImage.open(image_path) as img:
                return img.format in self.SUPPORTED_FORMATS
        except Exception:
            return False
    
    def get_image_info(self, image_path: str) -> dict:
        """
        Get basic image information without full loading
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict: Basic image information
        """
        try:
            with PILImage.open(image_path) as img:
                path = Path(image_path)
                file_stat = path.stat()
                
                return {
                    "width": img.width,
                    "height": img.height,
                    "format": img.format,
                    "mode": img.mode,
                    "megapixels": (img.width * img.height) / 1_000_000,
                    "file_size": file_stat.st_size,
                    "last_modified": datetime.fromtimestamp(file_stat.st_mtime)
                }
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def is_supported_format(file_path: str) -> bool:
        """
        Check if file extension indicates supported format
        
        Args:
            file_path: Path to check
            
        Returns:
            bool: True if extension is supported
        """
        ext = Path(file_path).suffix.lower()
        return ext in {'.png', '.jpg', '.jpeg'}
    
    def get_supported_formats(self) -> List[str]:
        """
        Get list of supported image formats
        
        Returns:
            List of supported format names
        """
        return ["PNG", "JPEG", "JPG", "BMP", "TIFF", "WEBP"]
    
    def __str__(self) -> str:
        return f"ImageLoader(formats={self.SUPPORTED_FORMATS})"