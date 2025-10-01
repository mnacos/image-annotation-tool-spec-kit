"""
Main entry point for the Image Annotation Tool
Provides both GUI and CLI interfaces
"""

import sys
import os
from pathlib import Path
from typing import Optional, List

# Add src to Python path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


def launch_gui(image_path: Optional[str] = None, project_path: Optional[str] = None) -> int:
    """
    Launch the GUI application
    
    Args:
        image_path: Optional image file to load on startup
        project_path: Optional project file to load on startup
        
    Returns:
        Exit code (0 for success)
    """
    try:
        from PySide6.QtWidgets import QApplication
        from src.gui.main_window import MainWindow
        
        # Create QApplication
        app = QApplication(sys.argv)
        app.setApplicationName("Image Annotation Tool")
        app.setApplicationVersion("1.0")
        app.setOrganizationName("GBS-DDRAD-Merge")
        
        # Create main window
        main_window = MainWindow()
        
        # Load files if provided
        if project_path and Path(project_path).exists():
            try:
                main_window.load_project(project_path)
            except Exception as e:
                print(f"Warning: Could not load project {project_path}: {e}", file=sys.stderr)
        elif image_path and Path(image_path).exists():
            try:
                main_window.load_image(image_path)
            except Exception as e:
                print(f"Warning: Could not load image {image_path}: {e}", file=sys.stderr)
        
        # Show window and run
        main_window.show()
        return app.exec()
        
    except ImportError as e:
        print(f"GUI dependencies not available: {e}", file=sys.stderr)
        print("Please install PySide6: pip install PySide6", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"GUI startup failed: {e}", file=sys.stderr)
        return 1


def launch_cli(args: List[str]) -> int:
    """
    Launch the CLI interface
    
    Args:
        args: Command line arguments (excluding program name)
        
    Returns:
        Exit code (0 for success)
    """
    try:
        from src.cli.commands import main as cli_main
        
        # Set up sys.argv for CLI parser
        original_argv = sys.argv
        try:
            sys.argv = ['commands.py'] + args
            cli_main()
            return 0
        finally:
            sys.argv = original_argv
            
    except SystemExit as e:
        return e.code if e.code is not None else 1
    except Exception as e:
        print(f"CLI execution failed: {e}", file=sys.stderr)
        return 1


def print_help():
    """Print main application help"""
    print("""
Image Annotation Tool v1.0

USAGE:
    # Launch GUI
    python src/main.py
    python src/main.py --gui
    python src/main.py --gui --image /path/to/image.jpg
    python src/main.py --gui --project /path/to/project.json
    
    # Use CLI
    python src/main.py --cli [CLI_COMMANDS]
    python src/main.py --cli --help
    
    # CLI Examples
    python src/main.py --cli new-project --name "My Project" --image photo.jpg --output project.json
    python src/main.py --cli add-annotation --project project.json --x1 0.1 --y1 0.2 --x2 0.3 --y2 0.4 --label "object"
    python src/main.py --cli export-csv --project project.json --output annotations.csv

OPTIONS:
    --gui               Launch graphical user interface (default)
    --cli               Use command-line interface
    --image PATH        Load image file on startup (GUI only)
    --project PATH      Load project file on startup (GUI only)
    --help, -h          Show this help message

SUPPORTED FORMATS:
    Images: PNG, JPEG, JPG, BMP, TIFF
    Projects: JSON
    Export: CSV

For detailed CLI help:
    python src/main.py --cli --help
    """)


def detect_interface_mode(args: List[str]) -> tuple[str, List[str]]:
    """
    Detect whether to use GUI or CLI interface
    
    Args:
        args: Command line arguments
        
    Returns:
        Tuple of (mode, remaining_args) where mode is 'gui' or 'cli'
    """
    if not args:
        return 'gui', []
    
    # Check for explicit mode flags
    if '--cli' in args:
        cli_index = args.index('--cli')
        remaining_args = args[:cli_index] + args[cli_index + 1:]
        return 'cli', remaining_args
    
    if '--gui' in args:
        gui_index = args.index('--gui')
        remaining_args = args[:gui_index] + args[gui_index + 1:]
        return 'gui', remaining_args
    
    # Check for help flags
    if '--help' in args or '-h' in args:
        return 'help', args
    
    # Auto-detect based on arguments
    gui_args = {'--image', '--project'}
    cli_commands = {
        'new-project', 'add-annotation', 'save-project', 
        'export-csv', 'load-image', 'status', 'validate-project'
    }
    
    # If any CLI command is present, use CLI
    if any(arg in cli_commands for arg in args):
        return 'cli', args
    
    # If GUI-specific args are present, use GUI
    if any(arg in gui_args for arg in args):
        return 'gui', args
    
    # Default to CLI if arguments provided but no clear indication
    if args:
        return 'cli', args
    
    # Default to GUI if no arguments
    return 'gui', []


def parse_gui_args(args: List[str]) -> tuple[Optional[str], Optional[str]]:
    """
    Parse GUI-specific arguments
    
    Args:
        args: Command line arguments
        
    Returns:
        Tuple of (image_path, project_path)
    """
    image_path = None
    project_path = None
    
    try:
        if '--image' in args:
            image_index = args.index('--image')
            if image_index + 1 < len(args):
                image_path = args[image_index + 1]
        
        if '--project' in args:
            project_index = args.index('--project')
            if project_index + 1 < len(args):
                project_path = args[project_index + 1]
    except (ValueError, IndexError):
        pass  # Ignore parsing errors, let GUI handle invalid paths
    
    return image_path, project_path


def main() -> int:
    """
    Main application entry point
    
    Determines interface mode (GUI/CLI) and launches appropriate interface
    
    Returns:
        Exit code (0 for success)
    """
    args = sys.argv[1:]  # Remove program name
    
    # Detect interface mode
    mode, remaining_args = detect_interface_mode(args)
    
    if mode == 'help':
        print_help()
        return 0
    
    elif mode == 'gui':
        # Parse GUI arguments
        image_path, project_path = parse_gui_args(remaining_args)
        return launch_gui(image_path, project_path)
    
    elif mode == 'cli':
        return launch_cli(remaining_args)
    
    else:
        print(f"Unknown interface mode: {mode}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)