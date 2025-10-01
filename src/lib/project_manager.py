"""
ProjectManager library for the annotation tool
Project save/load and session management functionality
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class ProjectManager:
    """
    Core project management library
    
    Handles:
    - Creating new projects
    - Saving projects to JSON
    - Loading projects from JSON
    - Project validation and error handling
    - Backup management
    """
    
    VERSION = "1.0"
    BACKUP_SUFFIX = ".backup"
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".ProjectManager")
        self._current_project = None
    
    def create_project(self, name: str, image_path: str, description: str = "") -> Dict[str, Any]:
        """
        Create a new project with given parameters
        
        Args:
            name: Human-readable project name
            image_path: Path to the image file
            description: Optional project description
            
        Returns:
            Dict representing the new project
            
        Raises:
            ValueError: If project parameters are invalid
        """
        # Validate inputs
        if not name or name.isspace():
            raise ValueError("Project name cannot be empty")
        
        if len(name) > 100:
            raise ValueError("Project name cannot exceed 100 characters")
        
        if not image_path:
            raise ValueError("Image path cannot be empty")
        
        # Check if image file exists
        image_file = Path(image_path)
        image_available = image_file.exists() and image_file.is_file()
        
        # Create project data structure
        project_data = {
            "version": self.VERSION,
            "project": {
                "id": f"proj-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                "name": name,
                "description": description,
                "created_at": datetime.now().isoformat(),
                "last_saved": None,
                "state": "new"
            },
            "image": {
                "path": str(image_file.absolute()) if image_available else image_path,
                "available": image_available,
                "error_message": None if image_available else f"Image file not found: {image_path}"
            },
            "annotations": []
        }
        
        # Add image metadata if available
        if image_available:
            try:
                from PIL import Image
                with Image.open(image_file) as img:
                    project_data["image"].update({
                        "width": img.width,
                        "height": img.height,
                        "format": img.format,
                        "file_size": image_file.stat().st_size
                    })
            except Exception as e:
                self.logger.warning(f"Could not read image metadata: {e}")
        
        self._current_project = project_data
        
        self.logger.info(f"Created project: {name}")
        
        return project_data
    
    def save_project(self, project_data: Dict[str, Any], file_path: str) -> bool:
        """
        Save project data to JSON file
        
        Args:
            project_data: Project data dictionary
            file_path: Path to save the project file
            
        Returns:
            bool: True if saved successfully
            
        Raises:
            ValueError: If project data is invalid
            IOError: If file cannot be written
        """
        # Validate project data
        self._validate_project_data(project_data)
        
        save_path = Path(file_path)
        
        # Create backup if file already exists
        if save_path.exists():
            backup_path = save_path.with_suffix(save_path.suffix + self.BACKUP_SUFFIX)
            try:
                shutil.copy2(save_path, backup_path)
                self.logger.debug(f"Created backup: {backup_path}")
            except Exception as e:
                self.logger.warning(f"Could not create backup: {e}")
        
        # Update save timestamp
        project_data["project"]["last_saved"] = datetime.now().isoformat()
        project_data["project"]["state"] = "saved"
        
        try:
            # Write to temporary file first, then move to avoid corruption
            temp_path = save_path.with_suffix('.tmp')
            
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(project_data, f, indent=2, ensure_ascii=False)
            
            # Atomic move
            temp_path.replace(save_path)
            
            self.logger.info(f"Saved project: {save_path}")
            
            return True
            
        except (IOError, OSError) as e:
            self.logger.error(f"Failed to save project: {e}")
            raise IOError(f"Could not save project file: {e}")
    
    def load_project(self, file_path: str) -> Dict[str, Any]:
        """
        Load project data from JSON file
        
        Args:
            file_path: Path to the project file
            
        Returns:
            Dict containing project data
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        load_path = Path(file_path)
        
        if not load_path.exists():
            raise FileNotFoundError(f"Project file not found: {file_path}")
        
        try:
            with open(load_path, 'r', encoding='utf-8') as f:
                project_data = json.load(f)
            
            # Validate loaded data
            self._validate_project_data(project_data)
            
            # Check image availability
            image_path = project_data["image"]["path"]
            image_file = Path(image_path)
            
            if not image_file.exists():
                project_data["image"]["available"] = False
                project_data["image"]["error_message"] = f"Referenced image file not found: {image_path}"
                self.logger.warning(f"Image file missing for project: {image_path}")
            else:
                project_data["image"]["available"] = True
                project_data["image"]["error_message"] = None
            
            self._current_project = project_data
            
            project_name = project_data["project"]["name"]
            annotation_count = len(project_data.get("annotations", []))
            
            self.logger.info(f"Loaded project: {project_name} ({annotation_count} annotations)")
            
            return project_data
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid project file format: {e}")
        except (IOError, OSError) as e:
            raise ValueError(f"Could not read project file: {e}")
    
    def clear_current_project(self):
        """Clear the current project from memory"""
        self._current_project = None
        self.logger.debug("Cleared current project")
    
    def get_current_project(self) -> Optional[Dict[str, Any]]:
        """Get the current project data"""
        return self._current_project
    
    def validate_project_file(self, file_path: str) -> tuple[bool, str]:
        """
        Validate project file without fully loading it
        
        Args:
            file_path: Path to project file
            
        Returns:
            tuple: (is_valid, error_message)
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self._validate_project_data(data)
            return True, "Project file is valid"
            
        except FileNotFoundError:
            return False, "Project file not found"
        except json.JSONDecodeError as e:
            return False, f"Invalid JSON format: {e}"
        except ValueError as e:
            return False, f"Invalid project format: {e}"
        except Exception as e:
            return False, f"Unexpected error: {e}"
    
    def _validate_project_data(self, project_data: Dict[str, Any]):
        """
        Validate project data structure
        
        Args:
            project_data: Project data to validate
            
        Raises:
            ValueError: If data structure is invalid
        """
        # Check required top-level keys
        required_keys = ["version", "project", "image", "annotations"]
        missing_keys = [key for key in required_keys if key not in project_data]
        if missing_keys:
            raise ValueError(f"Missing required project fields: {missing_keys}")
        
        # Check project section
        project_section = project_data["project"]
        project_required = ["id", "name", "created_at"]
        missing_project = [key for key in project_required if key not in project_section]
        if missing_project:
            raise ValueError(f"Missing required project fields: {missing_project}")
        
        # Check image section
        image_section = project_data["image"]
        if "path" not in image_section:
            raise ValueError("Missing required image path")
        
        # Validate version
        if project_data["version"] not in ["1.0"]:
            raise ValueError(f"Unsupported project version: {project_data['version']}")
        
        # Validate annotations
        annotations = project_data["annotations"]
        if not isinstance(annotations, list):
            raise ValueError("Annotations must be a list")
        
        # Validate each annotation
        for i, annotation in enumerate(annotations):
            try:
                self._validate_annotation(annotation)
            except ValueError as e:
                raise ValueError(f"Invalid annotation {i}: {e}")
    
    def _validate_annotation(self, annotation: Dict[str, Any]):
        """
        Validate individual annotation data
        
        Args:
            annotation: Annotation data to validate
            
        Raises:
            ValueError: If annotation is invalid
        """
        required_fields = ["id", "x1", "y1", "x2", "y2", "label"]
        missing_fields = [field for field in required_fields if field not in annotation]
        if missing_fields:
            raise ValueError(f"Missing annotation fields: {missing_fields}")
        
        # Validate coordinates
        x1, y1, x2, y2 = annotation["x1"], annotation["y1"], annotation["x2"], annotation["y2"]
        
        if not (0.0 <= x1 <= 1.0 and 0.0 <= y1 <= 1.0 and 
                0.0 <= x2 <= 1.0 and 0.0 <= y2 <= 1.0):
            raise ValueError("Coordinates must be between 0 and 1")
        
        if x2 <= x1 or y2 <= y1:
            raise ValueError("Invalid rectangle coordinates")
        
        # Validate label
        label = annotation["label"]
        if not isinstance(label, str) or not label.strip():
            raise ValueError("Label must be non-empty string")
    
    def get_project_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get basic project information without full loading
        
        Args:
            file_path: Path to project file
            
        Returns:
            Dict with basic project info
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            project = data.get("project", {})
            image = data.get("image", {})
            annotations = data.get("annotations", [])
            
            return {
                "name": project.get("name", "Unknown"),
                "created_at": project.get("created_at"),
                "last_saved": project.get("last_saved"),
                "image_path": image.get("path"),
                "image_available": image.get("available", False),
                "annotation_count": len(annotations),
                "version": data.get("version", "unknown"),
                "file_size": Path(file_path).stat().st_size
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def __str__(self) -> str:
        current = "loaded" if self._current_project else "none"
        return f"ProjectManager(current={current})"