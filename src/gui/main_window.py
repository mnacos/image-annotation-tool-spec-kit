"""
Main window for the Image Annotation Tool GUI
Provides the primary interface for image loading, annotation, and project management
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QMenuBar, QStatusBar, QFileDialog, QMessageBox, QLabel,
    QScrollArea, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem,
    QInputDialog, QApplication, QToolBar, QPushButton, QTextEdit,
    QListWidget, QListWidgetItem, QGroupBox, QFormLayout, QLineEdit
)
from PySide6.QtCore import Qt, QSize, QTimer, Signal
from PySide6.QtGui import QPixmap, QAction, QIcon, QKeySequence, QPainter

from src.lib.project_manager import ProjectManager
from src.lib.image_loader import ImageLoader
from src.lib.exporter import Exporter
from src.models.project import Project
from src.models.image import Image


class AnnotationView(QGraphicsView):
    """
    Custom graphics view for displaying images and handling annotation creation
    """
    
    # Signals for annotation events
    annotation_created = Signal(float, float, float, float)  # x1, y1, x2, y2
    annotation_selected = Signal(str)  # annotation_id
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene()
        self.setScene(self.scene)
        
        # Image display
        self.image_item = None
        self.current_image_size = QSize()
        
        # Annotation state
        self.drawing_annotation = False
        self.start_point = None
        self.current_rect = None
        self.annotations = {}  # annotation_id -> QGraphicsRectItem
        
        # View settings
        self.setDragMode(QGraphicsView.RubberBandDrag)
        self.setRenderHint(QPainter.Antialiasing)
    
    def load_image(self, image_path: str) -> bool:
        """Load and display an image in the view"""
        try:
            pixmap = QPixmap(image_path)
            if pixmap.isNull():
                return False
            
            # Clear existing image
            if self.image_item:
                self.scene.removeItem(self.image_item)
            
            # Add new image
            self.image_item = QGraphicsPixmapItem(pixmap)
            self.scene.addItem(self.image_item)
            
            # Update scene rect and fit image to view
            self.scene.setSceneRect(self.image_item.boundingRect())
            self.fitInView(self.image_item, Qt.KeepAspectRatio)
            
            self.current_image_size = pixmap.size()
            return True
            
        except Exception:
            return False
    
    def get_displayed_image_size(self) -> QSize:
        """Get the size of the currently displayed image"""
        return self.current_image_size
    
    def clear_annotations(self):
        """Remove all annotation graphics from the view"""
        for rect_item in self.annotations.values():
            self.scene.removeItem(rect_item)
        self.annotations.clear()
    
    def add_annotation_graphic(self, annotation_id: str, x1: float, y1: float, 
                              x2: float, y2: float, label: str):
        """Add visual representation of an annotation"""
        if not self.image_item:
            return
        
        # Convert normalized coordinates to scene coordinates
        image_rect = self.image_item.boundingRect()
        scene_x1 = image_rect.left() + x1 * image_rect.width()
        scene_y1 = image_rect.top() + y1 * image_rect.height()
        scene_x2 = image_rect.left() + x2 * image_rect.width()
        scene_y2 = image_rect.top() + y2 * image_rect.height()
        
        # Create rectangle item
        from PySide6.QtWidgets import QGraphicsRectItem
        from PySide6.QtGui import QPen
        from PySide6.QtCore import Qt
        
        rect_item = QGraphicsRectItem(scene_x1, scene_y1, 
                                     scene_x2 - scene_x1, scene_y2 - scene_y1)
        pen = QPen(Qt.red, 2)
        rect_item.setPen(pen)
        rect_item.setData(0, annotation_id)  # Store annotation ID
        rect_item.setData(1, label)  # Store label
        
        self.scene.addItem(rect_item)
        self.annotations[annotation_id] = rect_item
    
    def mousePressEvent(self, event):
        """Handle mouse press for annotation creation"""
        if event.button() == Qt.LeftButton and self.image_item:
            scene_pos = self.mapToScene(event.pos())
            image_rect = self.image_item.boundingRect()
            
            # Check if click is within image bounds
            if image_rect.contains(scene_pos):
                self.drawing_annotation = True
                self.start_point = scene_pos
        
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for annotation drawing"""
        if self.drawing_annotation and self.start_point:
            current_pos = self.mapToScene(event.pos())
            
            # Remove previous temporary rectangle
            if self.current_rect:
                self.scene.removeItem(self.current_rect)
            
            # Draw new temporary rectangle
            from PySide6.QtWidgets import QGraphicsRectItem
            from PySide6.QtGui import QPen
            from PySide6.QtCore import Qt
            
            rect = QGraphicsRectItem(
                min(self.start_point.x(), current_pos.x()),
                min(self.start_point.y(), current_pos.y()),
                abs(current_pos.x() - self.start_point.x()),
                abs(current_pos.y() - self.start_point.y())
            )
            pen = QPen(Qt.blue, 2)
            pen.setStyle(Qt.DashLine)
            rect.setPen(pen)
            
            self.current_rect = rect
            self.scene.addItem(rect)
        
        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release to complete annotation"""
        if event.button() == Qt.LeftButton and self.drawing_annotation:
            end_pos = self.mapToScene(event.pos())
            
            # Remove temporary rectangle
            if self.current_rect:
                self.scene.removeItem(self.current_rect)
                self.current_rect = None
            
            # Calculate normalized coordinates
            if self.start_point and self.image_item:
                image_rect = self.image_item.boundingRect()
                
                # Convert to normalized coordinates (0.0-1.0)
                x1 = (min(self.start_point.x(), end_pos.x()) - image_rect.left()) / image_rect.width()
                y1 = (min(self.start_point.y(), end_pos.y()) - image_rect.top()) / image_rect.height()
                x2 = (max(self.start_point.x(), end_pos.x()) - image_rect.left()) / image_rect.width()
                y2 = (max(self.start_point.y(), end_pos.y()) - image_rect.top()) / image_rect.height()
                
                # Clamp to [0, 1] and validate
                x1, y1, x2, y2 = max(0, x1), max(0, y1), min(1, x2), min(1, y2)
                
                # Ensure minimum size
                if x2 - x1 > 0.01 and y2 - y1 > 0.01:
                    self.annotation_created.emit(x1, y1, x2, y2)
            
            self.drawing_annotation = False
            self.start_point = None
        
        super().mouseReleaseEvent(event)


class MainWindow(QMainWindow):
    """
    Main application window providing image annotation functionality
    """
    
    def __init__(self):
        super().__init__()
        
        # Core components
        self.project_manager = ProjectManager()
        self.image_loader = ImageLoader()
        self.exporter = Exporter()
        
        # Application state
        self.current_project: Optional[Project] = None
        self.current_image: Optional[Image] = None
        self.selected_annotation_id: Optional[str] = None
        self.current_annotation_label: str = ""
        self.last_warning_message: str = ""
        
        # Setup UI
        self.setup_ui()
        self.setup_menus()
        self.setup_connections()
        
        # Status
        self.update_window_title()
    
    def setup_ui(self):
        """Initialize the user interface layout"""
        self.setWindowTitle("Image Annotation Tool")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget with splitter
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout(central_widget)
        splitter = QSplitter(Qt.Horizontal)
        layout.addWidget(splitter)
        
        # Left panel for image view
        self.annotation_view = AnnotationView()
        splitter.addWidget(self.annotation_view)
        
        # Right panel for controls
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        # Set splitter proportions (70% image, 30% controls)
        splitter.setSizes([800, 300])
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def create_right_panel(self) -> QWidget:
        """Create the right control panel"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Project info group
        project_group = QGroupBox("Project Information")
        project_layout = QFormLayout(project_group)
        
        self.project_name_label = QLabel("No project loaded")
        self.image_path_label = QLabel("No image loaded")
        self.annotation_count_label = QLabel("0 annotations")
        
        project_layout.addRow("Project:", self.project_name_label)
        project_layout.addRow("Image:", self.image_path_label)
        project_layout.addRow("Annotations:", self.annotation_count_label)
        
        layout.addWidget(project_group)
        
        # Annotation controls
        annotation_group = QGroupBox("Create Annotation")
        annotation_layout = QVBoxLayout(annotation_group)
        
        annotation_layout.addWidget(QLabel("1. Draw bounding box on image"))
        annotation_layout.addWidget(QLabel("2. Enter label below:"))
        
        self.label_input = QLineEdit()
        self.label_input.setPlaceholderText("Enter classification label...")
        annotation_layout.addWidget(self.label_input)
        
        self.confirm_button = QPushButton("Confirm Annotation")
        self.confirm_button.setEnabled(False)
        annotation_layout.addWidget(self.confirm_button)
        
        layout.addWidget(annotation_group)
        
        # Annotation list
        list_group = QGroupBox("Existing Annotations")
        list_layout = QVBoxLayout(list_group)
        
        self.annotation_list = QListWidget()
        list_layout.addWidget(self.annotation_list)
        
        # List controls
        list_controls = QHBoxLayout()
        self.edit_button = QPushButton("Edit")
        self.delete_button = QPushButton("Delete")
        self.edit_button.setEnabled(False)
        self.delete_button.setEnabled(False)
        
        list_controls.addWidget(self.edit_button)
        list_controls.addWidget(self.delete_button)
        list_layout.addLayout(list_controls)
        
        layout.addWidget(list_group)
        
        layout.addStretch()  # Push everything to top
        
        return panel
    
    def setup_menus(self):
        """Setup application menus"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        # New project
        new_action = QAction("New Project...", self)
        new_action.setShortcut(QKeySequence.New)
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        # Open image
        open_image_action = QAction("Open Image...", self)
        open_image_action.setShortcut(QKeySequence.Open)
        open_image_action.triggered.connect(self.open_image_dialog)
        file_menu.addAction(open_image_action)
        
        # Load project
        load_project_action = QAction("Load Project...", self)
        load_project_action.triggered.connect(self.load_project_dialog)
        file_menu.addAction(load_project_action)
        
        file_menu.addSeparator()
        
        # Save project
        save_action = QAction("Save Project", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self.save_project_dialog)
        file_menu.addAction(save_action)
        
        # Save project as
        save_as_action = QAction("Save Project As...", self)
        save_as_action.setShortcut(QKeySequence.SaveAs)
        save_as_action.triggered.connect(self.save_project_as_dialog)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        # Export CSV
        export_action = QAction("Export to CSV...", self)
        export_action.triggered.connect(self.export_csv_dialog)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        # Exit
        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        fit_action = QAction("Fit Image to Window", self)
        fit_action.setShortcut("Ctrl+0")
        fit_action.triggered.connect(self.fit_image_to_window)
        view_menu.addAction(fit_action)
    
    def setup_connections(self):
        """Setup signal-slot connections"""
        # Annotation view signals
        self.annotation_view.annotation_created.connect(self.on_annotation_created)
        
        # Control signals
        self.confirm_button.clicked.connect(self.confirm_current_annotation)
        self.label_input.textChanged.connect(self.on_label_changed)
        self.label_input.returnPressed.connect(self.confirm_current_annotation)
        
        # List signals
        self.annotation_list.itemSelectionChanged.connect(self.on_annotation_selected)
        self.edit_button.clicked.connect(self.edit_selected_annotation)
        self.delete_button.clicked.connect(self.delete_selected_annotation)
    
    # Core functionality methods
    
    def load_image(self, image_path: str) -> bool:
        """Load an image file"""
        try:
            # Validate file exists
            if not Path(image_path).exists():
                self.show_error(f"Image file not found: {image_path}")
                return False
            
            # Load through ImageLoader
            self.current_image = self.image_loader.load(image_path)
            if not self.current_image:
                self.show_error(f"Unable to load image: {image_path}")
                return False
            
            # Display in view
            if not self.annotation_view.load_image(image_path):
                self.show_error(f"Unable to display image: {image_path}")
                return False
            
            # Create new project if none exists
            if not self.current_project:
                project_name = f"Project - {Path(image_path).stem}"
                self.current_project = self.project_manager.create_project(project_name, image_path)
            else:
                self.current_project['image']['path'] = image_path
            
            self.update_ui_state()
            self.status_bar.showMessage(f"Loaded image: {Path(image_path).name}")
            
            return True
            
        except Exception as e:
            self.show_error(f"Error loading image: {str(e)}")
            return False
    
    def load_project(self, project_path: str) -> bool:
        """Load a project file"""
        try:
            self.current_project = self.project_manager.load_project(project_path)
            
            # Load associated image
            if not self.load_image(self.current_project['image']['path']):
                # Image load failed, but project loaded
                self.current_project['image']['available'] = False
            
            # Display annotations
            self.refresh_annotations()
            self.update_ui_state()
            
            self.status_bar.showMessage(f"Loaded project: {Path(project_path).name}")
            return True
            
        except Exception as e:
            self.show_error(f"Error loading project: {str(e)}")
            return False
    
    def save_project(self, project_path: str) -> bool:
        """Save current project to file"""
        try:
            if not self.current_project:
                return False
            
            self.project_manager.save_project(self.current_project, project_path)
            self.status_bar.showMessage(f"Saved project: {Path(project_path).name}")
            return True
            
        except Exception as e:
            self.show_error(f"Error saving project: {str(e)}")
            return False
    
    def export_csv(self, csv_path: str) -> bool:
        """Export annotations to CSV file"""
        try:
            if not self.current_project or not self.current_project['annotations']:
                self.last_warning_message = "Please add at least one annotation before exporting"
                self.show_warning(self.last_warning_message)
                return False
            
            # Convert project to export format
            project_data = {
                'project_id': self.current_project['project']['name'],
                'image_path': self.current_project['image']['path'],
                'annotations': []
            }
            
            for bbox in self.current_project['annotations']:
                # bbox is already a dictionary from the project structure
                annotation = {
                    'x1': bbox.get('x1'),
                    'y1': bbox.get('y1'),
                    'x2': bbox.get('x2'),
                    'y2': bbox.get('y2'),
                    'label': bbox.get('label'),
                    'created_at': bbox.get('created_at')
                }
                project_data['annotations'].append(annotation)
            
            # Export using exporter
            result = self.exporter.export_to_csv(project_data, csv_path)
            
            if result.success:
                self.status_bar.showMessage(f"Exported {result.record_count} annotations to CSV")
                return True
            else:
                self.show_error(f"Export failed: {result.error_message}")
                return False
                
        except Exception as e:
            self.show_error(f"Error exporting CSV: {str(e)}")
            return False
    
    def attempt_export(self, csv_path: str) -> bool:
        """Wrapper for export_csv that can be called from tests"""
        return self.export_csv(csv_path)
    
    # Annotation methods
    
    def create_annotation(self, x1: float, y1: float, x2: float, y2: float, label: str) -> str:
        """Create a new annotation programmatically"""
        if not self.current_project:
            return ""
        
        # Handle both dictionary and object project types for safety
        if isinstance(self.current_project, dict):
            # Dictionary-based project (from ProjectManager)
            from datetime import datetime
            import uuid
            
            bbox_id = f"bbox_{uuid.uuid4().hex[:8]}"
            annotation = {
                'id': bbox_id,  # Use 'id' instead of 'bbox_id' for ProjectManager compatibility
                'bbox_id': bbox_id,  # Keep bbox_id for backward compatibility
                'x1': x1,
                'y1': y1,
                'x2': x2,
                'y2': y2,
                'label': label,
                'created_at': datetime.now().isoformat()
            }
            
            # Add to project annotations list
            self.current_project['annotations'].append(annotation)
        else:
            # Object-based project (fallback)
            try:
                bbox_id = self.current_project.add_annotation(x1, y1, x2, y2, label)
            except AttributeError:
                return ""
        
        self.refresh_annotations()
        self.update_ui_state()
        
        return bbox_id
    
    def get_annotation(self, annotation_id: str):
        """Get annotation by ID"""
        if not self.current_project:
            return None
        
        for bbox in self.current_project['annotations']:
            if bbox.get('id', bbox.get('bbox_id')) == annotation_id:
                return bbox
        return None
    
    def edit_annotation_label(self, annotation_id: str, new_label: str):
        """Edit annotation label"""
        annotation = self.get_annotation(annotation_id)
        if annotation:
            annotation.label = new_label
            self.refresh_annotations()
    
    # UI event handlers
    
    def on_annotation_created(self, x1: float, y1: float, x2: float, y2: float):
        """Handle annotation creation from view"""
        # Store pending annotation coordinates
        self.pending_annotation = (x1, y1, x2, y2)
        self.confirm_button.setEnabled(True)
        self.label_input.setFocus()
        self.status_bar.showMessage("Enter label and confirm annotation")
    
    def confirm_current_annotation(self):
        """Confirm and create current annotation"""
        if not hasattr(self, 'pending_annotation'):
            return
        
        label = self.label_input.text().strip()
        if not label:
            self.show_warning("Please enter a label for the annotation")
            return
        
        # Create annotation
        x1, y1, x2, y2 = self.pending_annotation
        self.create_annotation(x1, y1, x2, y2, label)
        
        # Clean up
        self.label_input.clear()
        self.confirm_button.setEnabled(False)
        del self.pending_annotation
        
        self.status_bar.showMessage("Annotation created")
    
    def on_label_changed(self, text: str):
        """Handle label input changes"""
        self.current_annotation_label = text
    
    def on_annotation_selected(self):
        """Handle annotation list selection"""
        current_item = self.annotation_list.currentItem()
        if current_item:
            self.selected_annotation_id = current_item.data(Qt.UserRole)
            self.edit_button.setEnabled(True)
            self.delete_button.setEnabled(True)
        else:
            self.selected_annotation_id = None
            self.edit_button.setEnabled(False)
            self.delete_button.setEnabled(False)
    
    def edit_selected_annotation(self):
        """Edit the selected annotation"""
        if not self.selected_annotation_id:
            return
        
        annotation = self.get_annotation(self.selected_annotation_id)
        if not annotation:
            return
        
        # Show input dialog for new label
        new_label, ok = QInputDialog.getText(
            self, "Edit Annotation", "Enter new label:", 
            text=annotation.label
        )
        
        if ok and new_label.strip():
            self.edit_annotation_label(self.selected_annotation_id, new_label.strip())
    
    def delete_selected_annotation(self):
        """Delete the selected annotation"""
        if not self.selected_annotation_id or not self.current_project:
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self, "Delete Annotation", 
            "Are you sure you want to delete this annotation?",
            QMessageBox.Yes | QMessageBox.No, 
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Remove from project
            self.current_project['annotations'] = [
                bbox for bbox in self.current_project['annotations'] 
                if bbox.get('id', bbox.get('bbox_id')) != self.selected_annotation_id
            ]
            
            self.refresh_annotations()
            self.update_ui_state()
    
    # Dialog methods
    
    def new_project(self):
        """Create a new project"""
        # TODO: Implement new project dialog
        self.open_image_dialog()
    
    def open_image_dialog(self):
        """Show open image dialog"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "", 
            "Image Files (*.png *.jpg *.jpeg *.bmp *.tiff);;All Files (*)"
        )
        
        if file_path:
            self.load_image(file_path)
    
    def load_project_dialog(self):
        """Show load project dialog"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Project", "", 
            "Project Files (*.json);;All Files (*)"
        )
        
        if file_path:
            self.load_project(file_path)
    
    def save_project_dialog(self):
        """Show save project dialog"""
        if not self.current_project:
            self.show_warning("No project to save")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Project", f"{self.current_project['project']['name']}.json",
            "Project Files (*.json);;All Files (*)"
        )
        
        if file_path:
            self.save_project(file_path)
    
    def save_project_as_dialog(self):
        """Show save project as dialog"""
        self.save_project_dialog()  # Same as save for now
    
    def export_csv_dialog(self):
        """Show export CSV dialog"""
        if not self.current_project or not self.current_project['annotations']:
            self.show_warning("Please add at least one annotation before exporting")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export to CSV", f"{self.current_project['project']['name']}_annotations.csv",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            self.export_csv(file_path)
    
    def fit_image_to_window(self):
        """Fit image to window"""
        if self.annotation_view.image_item:
            self.annotation_view.fitInView(
                self.annotation_view.image_item, Qt.KeepAspectRatio
            )
    
    # UI update methods
    
    def update_ui_state(self):
        """Update UI elements based on current state"""
        self.update_window_title()
        self.update_project_info()
        self.refresh_annotations()
    
    def update_window_title(self):
        """Update window title"""
        title = "Image Annotation Tool"
        if self.current_project:
            title += f" - {self.current_project['project']['name']}"
        self.setWindowTitle(title)
    
    def update_project_info(self):
        """Update project information panel"""
        if self.current_project:
            self.project_name_label.setText(self.current_project['project']['name'])
            self.image_path_label.setText(Path(self.current_project['image']['path']).name)
            self.annotation_count_label.setText(f"{len(self.current_project['annotations'])} annotations")
        else:
            self.project_name_label.setText("No project loaded")
            self.image_path_label.setText("No image loaded")
            self.annotation_count_label.setText("0 annotations")
    
    def refresh_annotations(self):
        """Refresh annotation display"""
        # Clear existing
        self.annotation_view.clear_annotations()
        self.annotation_list.clear()
        
        if not self.current_project:
            return
        
        # Add annotations
        for bbox in self.current_project['annotations']:
            # Add to graphics view
            self.annotation_view.add_annotation_graphic(
                bbox.get('id', bbox.get('bbox_id')), bbox.get('x1'), bbox.get('y1'), 
                bbox.get('x2'), bbox.get('y2'), bbox.get('label')
            )
            
            # Add to list widget
            list_item = QListWidgetItem(f"{bbox.get('label')} ({bbox.get('x1', 0):.2f}, {bbox.get('y1', 0):.2f})")
            list_item.setData(Qt.UserRole, bbox.get('id', bbox.get('bbox_id')))
            self.annotation_list.addItem(list_item)
    
    # Utility methods
    
    def show_error(self, message: str):
        """Show error message to user"""
        QMessageBox.critical(self, "Error", message)
    
    def show_warning(self, message: str):
        """Show warning message to user"""
        QMessageBox.warning(self, "Warning", message)
    
    def show_info(self, message: str):
        """Show information message to user"""
        QMessageBox.information(self, "Information", message)