"""
CLI commands interface for the annotation tool
Provides command-line interface for batch operations
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass

from src.lib.project_manager import ProjectManager
from src.lib.exporter import Exporter
from src.lib.image_loader import ImageLoader
from src.models.project import Project


@dataclass
class CommandResult:
    """Result of a CLI command execution"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None


class CLICommands:
    """
    CLI interface for annotation tool operations
    
    Provides command-line access to core functionality:
    - Project creation and management
    - Annotation operations
    - CSV export
    - Batch processing
    """
    
    def __init__(self):
        self.project_manager = ProjectManager()
        self.exporter = Exporter()
        self.image_loader = ImageLoader()
    
    def create_project(self, name: str, image_path: str, output_path: str) -> CommandResult:
        """
        Create a new annotation project
        
        Args:
            name: Project name
            image_path: Path to source image
            output_path: Where to save project file
            
        Returns:
            CommandResult with success status and message
        """
        try:
            # Validate image exists and is loadable
            if not Path(image_path).exists():
                return CommandResult(False, f"Image file not found: {image_path}")
            
            # Try to load image to validate format
            image_data = self.image_loader.load(image_path)
            if not image_data:
                return CommandResult(False, f"Unable to load image: {image_path}")
            
            # Create project
            project = self.project_manager.create_project(name, image_path)
            
            # Save to specified path
            self.project_manager.save_project(project, output_path)
            
            return CommandResult(
                True, 
                f"Created project '{name}' saved to {output_path}",
                {"project_path": output_path, "image_path": image_path}
            )
            
        except Exception as e:
            return CommandResult(False, f"Failed to create project: {str(e)}")
    
    def add_annotation(self, project_path: str, x1: float, y1: float, 
                      x2: float, y2: float, label: str) -> CommandResult:
        """
        Add annotation to existing project
        
        Args:
            project_path: Path to project file
            x1, y1, x2, y2: Normalized bounding box coordinates (0.0-1.0)
            label: Classification label
            
        Returns:
            CommandResult with success status and message
        """
        try:
            # Validate coordinates
            if not all(0.0 <= coord <= 1.0 for coord in [x1, y1, x2, y2]):
                return CommandResult(False, "Coordinates must be normalized (0.0-1.0)")
            
            if x2 <= x1 or y2 <= y1:
                return CommandResult(False, "Invalid bounding box: x2 > x1 and y2 > y1 required")
            
            # Load project
            if not Path(project_path).exists():
                return CommandResult(False, f"Project file not found: {project_path}")
            
            project = self.project_manager.load_project(project_path)
            
            # Add annotation
            bbox_id = project.add_annotation(x1, y1, x2, y2, label)
            
            # Save updated project
            self.project_manager.save_project(project, project_path)
            
            return CommandResult(
                True,
                f"Added annotation '{label}' to project",
                {
                    "bbox_id": bbox_id,
                    "coordinates": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                    "label": label
                }
            )
            
        except Exception as e:
            return CommandResult(False, f"Failed to add annotation: {str(e)}")
    
    def save_project(self, project_path: str, output_path: str) -> CommandResult:
        """
        Save project to a different location
        
        Args:
            project_path: Current project file path
            output_path: New save location
            
        Returns:
            CommandResult with success status and message
        """
        try:
            if not Path(project_path).exists():
                return CommandResult(False, f"Project file not found: {project_path}")
            
            # Load and re-save project
            project = self.project_manager.load_project(project_path)
            self.project_manager.save_project(project, output_path)
            
            return CommandResult(
                True,
                f"Project saved to {output_path}",
                {"output_path": output_path}
            )
            
        except Exception as e:
            return CommandResult(False, f"Failed to save project: {str(e)}")
    
    def export_csv(self, project_path: str, output_path: str) -> CommandResult:
        """
        Export project annotations to CSV
        
        Args:
            project_path: Path to project file
            output_path: Where to save CSV file
            
        Returns:
            CommandResult with success status and message
        """
        try:
            if not Path(project_path).exists():
                return CommandResult(False, f"Project file not found: {project_path}")
            
            # Load project
            project = self.project_manager.load_project(project_path)
            
            # Convert project to export format
            project_data = {
                'project_id': project.name,
                'image_path': project.image_path,
                'annotations': []
            }
            
            for bbox in project.annotations:
                annotation = {
                    'x1': bbox.x1,
                    'y1': bbox.y1,
                    'x2': bbox.x2,
                    'y2': bbox.y2,
                    'label': bbox.label,
                    'created_at': bbox.created_at.isoformat() if bbox.created_at else None
                }
                project_data['annotations'].append(annotation)
            
            # Export to CSV
            export_result = self.exporter.export_to_csv(project_data, output_path)
            
            if export_result.success:
                return CommandResult(
                    True,
                    f"Exported {export_result.record_count} annotations to {output_path}",
                    {
                        "output_path": output_path,
                        "record_count": export_result.record_count,
                        "file_size": export_result.file_size_bytes
                    }
                )
            else:
                return CommandResult(False, f"Export failed: {export_result.error_message}")
                
        except Exception as e:
            return CommandResult(False, f"Failed to export CSV: {str(e)}")
    
    def load_image(self, image_path: str) -> CommandResult:
        """
        Load and validate an image file
        
        Args:
            image_path: Path to image file
            
        Returns:
            CommandResult with image information
        """
        try:
            if not Path(image_path).exists():
                return CommandResult(False, f"Image file not found: {image_path}")
            
            image_data = self.image_loader.load(image_path)
            
            if image_data:
                return CommandResult(
                    True,
                    f"Successfully loaded image: {image_path}",
                    {
                        "image_path": image_path,
                        "width": image_data.width,
                        "height": image_data.height,
                        "format": image_data.format,
                        "size_bytes": image_data.file_size
                    }
                )
            else:
                return CommandResult(False, f"Unable to load image: {image_path}")
                
        except Exception as e:
            return CommandResult(False, f"Failed to load image: {str(e)}")
    
    def status(self, project_path: Optional[str] = None) -> CommandResult:
        """
        Show status information
        
        Args:
            project_path: Optional path to project file for detailed status
            
        Returns:
            CommandResult with status information
        """
        try:
            status_info = {
                "version": "1.0",
                "supported_formats": self.image_loader.get_supported_formats(),
                "export_formats": self.exporter.get_supported_formats()
            }
            
            if project_path:
                if not Path(project_path).exists():
                    return CommandResult(False, f"Project file not found: {project_path}")
                
                project = self.project_manager.load_project(project_path)
                status_info.update({
                    "project_name": project.name,
                    "image_path": project.image_path,
                    "annotation_count": len(project.annotations),
                    "image_available": project.image_available,
                    "last_modified": project.last_modified.isoformat() if project.last_modified else None
                })
            
            return CommandResult(True, "Status retrieved successfully", status_info)
            
        except Exception as e:
            return CommandResult(False, f"Failed to get status: {str(e)}")
    
    def validate_project(self, project_path: str) -> CommandResult:
        """
        Validate project file integrity
        
        Args:
            project_path: Path to project file to validate
            
        Returns:
            CommandResult with validation results
        """
        try:
            if not Path(project_path).exists():
                return CommandResult(False, f"Project file not found: {project_path}")
            
            # Try to load project
            project = self.project_manager.load_project(project_path)
            
            # Validate annotations
            validation_errors = []
            for i, bbox in enumerate(project.annotations):
                try:
                    bbox._validate()
                except ValueError as e:
                    validation_errors.append(f"Annotation {i}: {str(e)}")
            
            # Check image availability
            if not Path(project.image_path).exists():
                validation_errors.append(f"Referenced image not found: {project.image_path}")
            
            if validation_errors:
                return CommandResult(
                    False,
                    f"Project validation failed with {len(validation_errors)} errors",
                    {"errors": validation_errors}
                )
            else:
                return CommandResult(
                    True,
                    "Project validation passed",
                    {
                        "annotation_count": len(project.annotations),
                        "image_available": project.image_available
                    }
                )
                
        except Exception as e:
            return CommandResult(False, f"Validation failed: {str(e)}")


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser for CLI interface"""
    parser = argparse.ArgumentParser(
        description="Image Annotation Tool - CLI Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # new-project command
    new_parser = subparsers.add_parser('new-project', help='Create a new annotation project')
    new_parser.add_argument('--name', required=True, help='Project name')
    new_parser.add_argument('--image', required=True, help='Path to source image')
    new_parser.add_argument('--output', required=True, help='Path for project file')
    
    # add-annotation command
    add_parser = subparsers.add_parser('add-annotation', help='Add annotation to project')
    add_parser.add_argument('--project', required=True, help='Path to project file')
    add_parser.add_argument('--x1', type=float, required=True, help='Top-left x coordinate (0.0-1.0)')
    add_parser.add_argument('--y1', type=float, required=True, help='Top-left y coordinate (0.0-1.0)')
    add_parser.add_argument('--x2', type=float, required=True, help='Bottom-right x coordinate (0.0-1.0)')
    add_parser.add_argument('--y2', type=float, required=True, help='Bottom-right y coordinate (0.0-1.0)')
    add_parser.add_argument('--label', required=True, help='Classification label')
    
    # save-project command
    save_parser = subparsers.add_parser('save-project', help='Save project to new location')
    save_parser.add_argument('--project', required=True, help='Path to current project file')
    save_parser.add_argument('--output', required=True, help='Path for saved project file')
    
    # export-csv command
    export_parser = subparsers.add_parser('export-csv', help='Export annotations to CSV')
    export_parser.add_argument('--project', required=True, help='Path to project file')
    export_parser.add_argument('--output', required=True, help='Path for CSV output file')
    
    # load-image command
    load_parser = subparsers.add_parser('load-image', help='Load and validate image file')
    load_parser.add_argument('--path', required=True, help='Path to image file')
    
    # status command
    status_parser = subparsers.add_parser('status', help='Show status information')
    status_parser.add_argument('--project', help='Optional path to project file for detailed status')
    
    # validate-project command
    validate_parser = subparsers.add_parser('validate-project', help='Validate project file')
    validate_parser.add_argument('--project', required=True, help='Path to project file')
    
    return parser


def main():
    """Main CLI entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = CLICommands()
    result = None
    
    # Execute command
    try:
        if args.command == 'new-project':
            result = cli.create_project(args.name, args.image, args.output)
            
        elif args.command == 'add-annotation':
            result = cli.add_annotation(args.project, args.x1, args.y1, args.x2, args.y2, args.label)
            
        elif args.command == 'save-project':
            result = cli.save_project(args.project, args.output)
            
        elif args.command == 'export-csv':
            result = cli.export_csv(args.project, args.output)
            
        elif args.command == 'load-image':
            result = cli.load_image(args.path)
            
        elif args.command == 'status':
            result = cli.status(getattr(args, 'project', None))
            
        elif args.command == 'validate-project':
            result = cli.validate_project(args.project)
        
        # Output result
        if result:
            if result.success:
                print(f"✓ {result.message}")
                if result.data:
                    print(f"Details: {json.dumps(result.data, indent=2)}")
            else:
                print(f"✗ {result.message}", file=sys.stderr)
                if result.data:
                    print(f"Details: {json.dumps(result.data, indent=2)}", file=sys.stderr)
                sys.exit(1)
        else:
            print("✗ Command failed to execute", file=sys.stderr)
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n✗ Operation cancelled by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"✗ Unexpected error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()