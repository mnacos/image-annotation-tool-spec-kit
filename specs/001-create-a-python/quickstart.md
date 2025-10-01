# Quickstart Guide: Image Annotation Tool

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd image-annotation-tool

# Install dependencies
pip install -r requirements.txt

# Run tests to verify installation
pytest tests/
```

## Basic Usage

### 1. Launch the Application

**GUI Mode (Default)**:
```bash
python src/main.py
```

**CLI Mode**:
```bash
python src/cli/commands.py --help
```

### 2. Load an Image

**GUI**: 
- File → Open Image
- Select a PNG or JPEG file

**CLI**:
```bash
python src/cli/commands.py load-image --path /path/to/image.jpg
```

### 3. Create Annotations

**GUI**:
1. Click and drag on the image to create a bounding box
2. Enter a label in the text field that appears
3. Press Enter to confirm the annotation

**CLI**:
```bash
python src/cli/commands.py add-annotation \
  --project /path/to/project.json \
  --x1 0.25 --y1 0.30 --x2 0.75 --y2 0.80 \
  --label "object_name"
```

### 4. Save Your Work

**GUI**:
- File → Save Project
- Choose location for .json project file

**CLI**:
```bash
python src/cli/commands.py save-project \
  --project /path/to/project.json \
  --output /path/to/save.json
```

### 5. Export Annotations

**GUI**:
- File → Export to CSV
- Choose location for .csv file

**CLI**:
```bash
python src/cli/commands.py export-csv \
  --project /path/to/project.json \
  --output /path/to/annotations.csv
```

## Example Workflow

### Complete Annotation Session

```bash
# 1. Create new project
python src/cli/commands.py new-project \
  --name "Wildlife Survey" \
  --image /data/forest_camera_001.jpg \
  --output wildlife_project.json

# 2. Add multiple annotations
python src/cli/commands.py add-annotation \
  --project wildlife_project.json \
  --x1 0.15 --y1 0.25 --x2 0.45 --y2 0.65 \
  --label "deer"

python src/cli/commands.py add-annotation \
  --project wildlife_project.json \
  --x1 0.60 --y1 0.40 --x2 0.85 --y2 0.75 \
  --label "bird"

# 3. Export to CSV
python src/cli/commands.py export-csv \
  --project wildlife_project.json \
  --output wildlife_annotations.csv

# 4. View results
cat wildlife_annotations.csv
```

**Expected CSV Output**:
```csv
image_path,bbox_id,x1,y1,x2,y2,width,height,label,created_at
/data/forest_camera_001.jpg,bbox-uuid-1,0.15,0.25,0.45,0.65,0.30,0.40,deer,2025-10-01T10:30:00
/data/forest_camera_001.jpg,bbox-uuid-2,0.60,0.40,0.85,0.75,0.25,0.35,bird,2025-10-01T10:32:00
```

## Integration Test Scenarios

### Scenario 1: End-to-End GUI Workflow
**Goal**: Verify complete user workflow from image loading to CSV export

```python
def test_complete_gui_workflow():
    """Integration test: Load image → Annotate → Save → Export → Verify"""
    app = ImageAnnotationApp()
    
    # Load image
    app.load_image("/test/data/sample.jpg")
    assert app.current_image is not None
    
    # Create annotation via GUI
    app.create_annotation(0.25, 0.30, 0.75, 0.80, "test_object")
    assert len(app.current_project.annotations) == 1
    
    # Save project
    project_path = "/tmp/test_project.json"
    app.save_project(project_path)
    assert os.path.exists(project_path)
    
    # Export CSV
    csv_path = "/tmp/test_export.csv"
    app.export_csv(csv_path)
    assert os.path.exists(csv_path)
    
    # Verify CSV content
    with open(csv_path, 'r') as f:
        content = f.read()
        assert "test_object" in content
        assert "0.25,0.30,0.75,0.80" in content
```

### Scenario 2: Project Save and Resume
**Goal**: Verify project persistence and reload capability

```python
def test_project_persistence():
    """Integration test: Save project → Close → Reload → Verify data integrity"""
    app = ImageAnnotationApp()
    
    # Create project with annotations
    app.load_image("/test/data/sample.jpg")
    app.create_annotation(0.1, 0.2, 0.3, 0.4, "object1")
    app.create_annotation(0.5, 0.6, 0.7, 0.8, "object2")
    
    original_count = len(app.current_project.annotations)
    
    # Save and close
    project_path = "/tmp/persistence_test.json"
    app.save_project(project_path)
    app.close_project()
    
    # Reload
    app.load_project(project_path)
    
    # Verify data integrity
    assert len(app.current_project.annotations) == original_count
    assert app.current_project.annotations[0].label == "object1"
    assert app.current_project.annotations[1].label == "object2"
```

### Scenario 3: Large Image Handling
**Goal**: Verify performance with large images (50MP)

```python
def test_large_image_performance():
    """Integration test: Load 50MP image → Verify responsive UI → Create annotations"""
    app = ImageAnnotationApp()
    
    # Load large image
    start_time = time.time()
    app.load_image("/test/data/large_image_50mp.jpg")
    load_time = time.time() - start_time
    
    # Verify acceptable load time (<5 seconds)
    assert load_time < 5.0
    assert app.current_image is not None
    
    # Verify UI responsiveness
    start_time = time.time()
    app.create_annotation(0.4, 0.4, 0.6, 0.6, "large_test")
    annotation_time = time.time() - start_time
    
    # UI should remain responsive (<100ms for annotation creation)
    assert annotation_time < 0.1
```

## Troubleshooting

### Common Issues

**Image won't load**:
- Verify file format is PNG or JPEG
- Check file permissions
- Ensure file is not corrupted

**Export fails**:
- Verify at least one annotation exists
- Check write permissions for output directory
- Ensure sufficient disk space

**Project won't load**:
- Verify JSON format is valid
- Check if referenced image file still exists
- Try loading with CLI for detailed error messages

### Getting Help

```bash
# View detailed help
python src/cli/commands.py --help

# Check application status
python src/cli/commands.py status

# Validate project file
python src/cli/commands.py validate-project --project /path/to/project.json
```