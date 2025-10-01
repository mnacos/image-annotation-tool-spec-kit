# Data Model: Image Annotation Tool

## Core Entities

### Image
**Purpose**: Represents a source photograph file for annotation

**Fields**:
- `path` (str): Absolute filesystem path to the image file
- `width` (int): Image width in pixels
- `height` (int): Image height in pixels  
- `format` (str): Image format (PNG, JPEG)
- `file_size` (int): File size in bytes
- `created_at` (datetime): When image was first loaded
- `last_modified` (datetime): File system last modified timestamp

**Validation Rules**:
- Path must exist and be readable
- Format must be PNG or JPEG only
- Width and height must be positive integers
- File size must be > 0

**State Transitions**:
- `LOADING` → `LOADED` → `DISPLAYED`
- `LOADING` → `ERROR` (if file corrupted or unsupported)

### BoundingBox  
**Purpose**: Represents a rectangular annotation region on an image

**Fields**:
- `id` (str): Unique identifier (UUID)
- `x1` (float): Normalized left coordinate (0-1)
- `y1` (float): Normalized top coordinate (0-1) 
- `x2` (float): Normalized right coordinate (0-1)
- `y2` (float): Normalized bottom coordinate (0-1)
- `label` (str): Text description/category
- `created_at` (datetime): When annotation was created
- `modified_at` (datetime): When last modified
- `image_id` (str): Reference to parent Image

**Validation Rules**:
- All coordinates must be between 0.0 and 1.0
- x2 must be > x1, y2 must be > y1 (valid rectangle)
- Label must be non-empty string, max 255 characters
- Width and height must be >= 0.01 (minimum 1% of image)

**Relationships**:
- Many BoundingBoxes belong to one Image
- One BoundingBox has one Label

**State Transitions**:
- `DRAWING` → `CREATED` → `LABELED` → `FINALIZED`
- `FINALIZED` → `EDITING` → `FINALIZED` (when modified)
- `FINALIZED` → `DELETED`

### Project
**Purpose**: Container for an annotation session with save/resume capability

**Fields**:
- `id` (str): Unique project identifier
- `name` (str): Human-readable project name
- `description` (str): Optional project description
- `image_path` (str): Path to the associated image file
- `bounding_boxes` (list): Collection of BoundingBox objects
- `created_at` (datetime): Project creation timestamp
- `last_saved` (datetime): Last save timestamp
- `version` (str): Project file format version

**Validation Rules**:
- Name must be non-empty, max 100 characters
- Image path must be valid and accessible
- All bounding boxes must reference the project's image
- Version must match current format specification

**Relationships**:
- One Project has one Image
- One Project has many BoundingBoxes

**State Transitions**:
- `NEW` → `ACTIVE` → `SAVED`
- `SAVED` → `ACTIVE` (when loaded and modified)
- `ACTIVE` → `EXPORTED` (when CSV generated)

### Export
**Purpose**: Represents a CSV export of annotation data

**Fields**:
- `project_id` (str): Reference to source project
- `file_path` (str): Path where CSV was saved
- `format_version` (str): CSV format specification version
- `exported_at` (datetime): Export timestamp
- `record_count` (int): Number of bounding boxes exported

**Validation Rules**:
- Must have at least one bounding box to export
- File path must be writable location
- Format must follow normalized coordinate specification

**CSV Schema**:
```
image_path,bbox_id,x1,y1,x2,y2,width,height,label,created_at
/path/to/image.jpg,uuid-1,0.1,0.2,0.3,0.4,0.2,0.2,car,2025-10-01T10:30:00
```

## Data Persistence

### Project File Format (JSON)
```json
{
  "version": "1.0",
  "project": {
    "id": "proj-uuid",
    "name": "Wildlife Survey 2025",
    "description": "Annotating animals in forest camera trap images",
    "created_at": "2025-10-01T10:30:00Z",
    "last_saved": "2025-10-01T15:45:00Z"
  },
  "image": {
    "path": "/home/user/images/forest-001.jpg", 
    "width": 4000,
    "height": 3000,
    "format": "JPEG",
    "file_size": 2048000
  },
  "annotations": [
    {
      "id": "bbox-uuid-1",
      "x1": 0.25,
      "y1": 0.30, 
      "x2": 0.45,
      "y2": 0.60,
      "label": "deer",
      "created_at": "2025-10-01T11:00:00Z",
      "modified_at": "2025-10-01T11:05:00Z"
    }
  ]
}
```

### File Naming Conventions
- Project files: `{project_name}_{timestamp}.json`
- Export files: `{project_name}_annotations_{timestamp}.csv`
- Backup files: `{original_name}.backup.{timestamp}`

## Integrity Constraints

### Cross-Entity Rules
1. All BoundingBox coordinates must be within Image boundaries
2. Project image_path must reference an accessible file
3. Export must contain all BoundingBoxes from referenced Project
4. No overlapping BoundingBox IDs within a Project

### Business Rules
1. Minimum bounding box size: 1% of image area
2. Maximum bounding boxes per image: 1000
3. Maximum label length: 255 characters
4. Project file size limit: 10MB

### Recovery Rules
1. Auto-save project every 5 minutes during active editing
2. Backup original project file before saving updates
3. Validate image accessibility on project load
4. Graceful handling of missing image files (mark as unavailable)