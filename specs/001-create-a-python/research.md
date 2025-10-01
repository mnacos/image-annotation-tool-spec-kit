# Research: Image Annotation Tool

## GUI Framework Decision

### Decision: PySide6
Selected PySide6 (Qt6 Python bindings) as the primary GUI framework for the image annotation application.

### Rationale:
1. **Performance**: QGraphicsView framework is specifically designed for handling large images efficiently with built-in optimization features
2. **Image Handling**: Excellent support for large images (50MP+) with built-in tiling and viewport-based rendering
3. **Annotation Features**: 
   - QGraphicsPixmapItem for efficient image display
   - QGraphicsRectItem for bounding boxes
   - Built-in zoom, pan, and scroll functionality
4. **Cross-platform**: Native appearance and performance on Windows, macOS, Linux
5. **Testing**: Comprehensive QTest framework supports TDD approach
6. **Maintenance**: Active development, long-term support, large community

### Alternatives Considered:
- **tkinter + PIL**: Simpler but poor performance with large images, limited drawing capabilities
- **Kivy**: Good performance but less desktop-native experience, smaller community
- **wxPython**: Good native look but performance not optimized for graphics-intensive applications

## Image Processing Library Decision

### Decision: Pillow (PIL Fork)
Use Pillow for image loading, basic processing, and format support.

### Rationale:
1. **Format Support**: Excellent support for PNG, JPEG formats as required
2. **Integration**: Works seamlessly with PySide6 QPixmap
3. **Mature**: Stable, well-tested, extensive documentation
4. **Performance**: Optimized C extensions for image operations

### Alternatives Considered:
- **OpenCV**: Overkill for basic image loading, adds unnecessary complexity
- **scikit-image**: More focused on scientific image processing than GUI integration

## Data Storage Decision

### Decision: JSON for project files, CSV for export
- **Project files**: JSON format for saving annotation sessions
- **Export files**: CSV format as specified in requirements

### Rationale:
1. **JSON Projects**: Human-readable, easy to parse, supports nested data structures for complex annotations
2. **CSV Export**: Required format, compatible with ML training pipelines
3. **No Database**: Aligns with simplicity principle, offline operation requirement

### Alternatives Considered:
- **SQLite**: Adds complexity without significant benefits for single-user application
- **XML**: More verbose than JSON, no compelling advantages

## Testing Strategy Decision

### Decision: pytest + PySide6 QTest
Hybrid testing approach using pytest for business logic and QTest for GUI components.

### Rationale:
1. **pytest**: Industry standard for Python testing, excellent fixtures and parameterization
2. **QTest**: Qt-specific testing framework designed for GUI interaction testing
3. **Separation**: Clean separation between business logic tests (pytest) and GUI tests (QTest)

### Alternatives Considered:
- **unittest**: Less flexible than pytest, fewer features
- **GUI-only pytest**: Possible but QTest is specifically designed for Qt applications

## Architecture Decision

### Decision: Library-First with CLI Interface
Implement core functionality as standalone libraries with GUI as one interface.

### Rationale:
1. **Constitutional Compliance**: Follows Library-First Development principle
2. **Testability**: Libraries can be tested independently of GUI
3. **CLI Interface**: Enables batch processing, automation, constitutional requirement
4. **Separation of Concerns**: Business logic separate from presentation layer

### Structure:
```
src/
├── lib/
│   ├── image_loader.py      # Image loading and validation
│   ├── annotation.py        # Bounding box operations
│   ├── project_manager.py   # Save/load project files
│   └── exporter.py         # CSV export functionality
├── gui/
│   ├── main_window.py       # Primary GUI interface
│   ├── annotation_view.py   # Custom image annotation widget
│   └── dialogs.py          # File dialogs, settings
├── cli/
│   └── commands.py         # CLI interface for batch operations
└── models/
    ├── image.py            # Image data model
    ├── bounding_box.py     # Bounding box data model
    └── project.py          # Project data model
```

## Performance Considerations

### Large Image Handling:
1. **Lazy Loading**: Only load visible portions of very large images
2. **Scaling**: Pre-generate scaled versions for display
3. **Memory Management**: Release unused image data proactively

### UI Responsiveness:
1. **Threading**: Use QThread for I/O operations
2. **Progressive Loading**: Show progress indicators for slow operations
3. **Efficient Repainting**: Minimize unnecessary GUI updates