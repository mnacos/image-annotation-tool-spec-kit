# Tasks: Image Annotation Tool

**Input**: Design documents from `/specs/001-create-a-python/`
**Prerequisites**: plan.md (required), research.md, data-model.md, contracts/

## Execution Flow (main)
```
1. Load plan.md from feature directory
   → If not found: ERROR "No implementation plan found"
   → Extract: tech stack, libraries, structure
2. Load optional design documents:
   → data-model.md: Extract entities → model tasks
   → contracts/: Each file → contract test task
   → research.md: Extract decisions → setup tasks
3. Generate tasks by category:
   → Setup: project init, dependencies, linting
   → Tests: contract tests, integration tests
   → Core: models, services, CLI commands
   → Integration: DB, middleware, logging
   → Polish: unit tests, performance, docs
4. Apply task rules:
   → Different files = mark [P] for parallel
   → Same file = sequential (no [P])
   → Tests before implementation (TDD)
5. Number tasks sequentially (T001, T002...)
6. Generate dependency graph
7. Create parallel execution examples
8. Validate task completeness:
   → All contracts have tests?
   → All entities have models?
   → All endpoints implemented?
9. Return: SUCCESS (tasks ready for execution)
```

## Format: `[ID] [P?] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- Include exact file paths in descriptions

## Path Conventions
- **Single project**: `src/`, `tests/` at repository root
- Paths shown below follow plan.md structure for desktop application

## Phase 3.1: Setup
- [x] T001 Create project structure per implementation plan with src/, tests/, requirements.txt
- [x] T002 Initialize Python 3.11+ project with PySide6 and Pillow dependencies in requirements.txt
- [x] T003 [P] Configure linting (ruff) and formatting (black) tools in project root

## Phase 3.2: Tests First (TDD) ⚠️ MUST COMPLETE BEFORE 3.3
**CRITICAL: These tests MUST be written and MUST FAIL before ANY implementation**
- [x] T004 [P] Contract test ImageLoader operations in tests/contract/test_image_operations.py
- [x] T005 [P] Contract test BoundingBox operations in tests/contract/test_annotation_operations.py  
- [x] T006 [P] Contract test Project operations in tests/contract/test_project_operations.py
- [x] T007 [P] Integration test complete GUI workflow in tests/integration/test_gui_workflow.py
- [x] T008 [P] Integration test project persistence in tests/integration/test_project_persistence.py
- [x] T009 [P] Integration test large image handling in tests/integration/test_large_image_performance.py
- [x] T010 [P] Integration test CLI workflow in tests/integration/test_cli_workflow.py

## Phase 3.3: Core Implementation (ONLY after tests are failing)
- [x] T011 [P] Image data model in src/models/image.py
- [x] T012 [P] BoundingBox data model in src/models/bounding_box.py
- [x] T013 [P] Project data model in src/models/project.py
- [x] T014 [P] ExportResult data model in src/models/export_result.py
- [x] T015 [P] ImageLoader library in src/lib/image_loader.py
- [x] T016 [P] Annotation operations library in src/lib/annotation.py
- [ ] T017 [P] ProjectManager library in src/lib/project_manager.py
- [ ] T018 [P] CSV Exporter library in src/lib/exporter.py
- [ ] T019 CLI commands interface in src/cli/commands.py
- [ ] T020 Main application entry point in src/main.py

## Phase 3.4: Integration
- [ ] T021 [P] Custom annotation view widget in src/gui/annotation_view.py
- [ ] T022 [P] File dialogs and settings in src/gui/dialogs.py
- [ ] T023 Main window GUI integration in src/gui/main_window.py
- [ ] T024 Wire CLI commands to library functions
- [ ] T025 Connect GUI components with library integration
- [ ] T026 Implement application-level error handling and logging

## Phase 3.5: Polish
- [ ] T027 [P] Unit tests for Image model in tests/unit/test_models.py
- [ ] T028 [P] Unit tests for ImageLoader in tests/unit/test_image_loader.py
- [ ] T029 [P] Unit tests for Annotation library in tests/unit/test_annotation.py
- [ ] T030 [P] Unit tests for ProjectManager in tests/unit/test_project_manager.py  
- [ ] T031 [P] Unit tests for Exporter in tests/unit/test_exporter.py
- [ ] T032 [P] Performance test large image loading (<5s for 50MP images) in tests/integration/test_image_performance.py
- [ ] T033 [P] Performance test UI responsiveness (<100ms annotation creation) in tests/integration/test_ui_performance.py
- [ ] T034 [P] Update README.md with installation and usage instructions
- [ ] T035 Remove code duplication and refactor for maintainability
- [ ] T036 Execute quickstart.md manual testing scenarios

## Dependencies
- Setup (T001-T003) before all other phases
- Tests (T004-T010) before implementation (T011-T026)
- Data models (T011-T014) before libraries that use them (T015-T018)
- Libraries (T015-T018) before GUI/CLI integration (T019-T026)
- Core implementation (T011-T026) before polish (T027-T036)

## Parallel Example
```
# Phase 3.2 - Launch contract tests together:
Task: "Contract test ImageLoader operations in tests/contract/test_image_operations.py"
Task: "Contract test BoundingBox operations in tests/contract/test_annotation_operations.py"
Task: "Contract test Project operations in tests/contract/test_project_operations.py"
Task: "Integration test complete GUI workflow in tests/integration/test_gui_workflow.py"

# Phase 3.3 - Launch model creation together:
Task: "Image data model in src/models/image.py"  
Task: "BoundingBox data model in src/models/bounding_box.py"
Task: "Project data model in src/models/project.py"
Task: "ExportResult data model in src/models/export_result.py"

# Phase 3.5 - Launch unit tests together:
Task: "Unit tests for Image model in tests/unit/test_models.py"
Task: "Unit tests for ImageLoader in tests/unit/test_image_loader.py"
Task: "Unit tests for Annotation library in tests/unit/test_annotation.py"
```

## Notes
- [P] tasks = different files, no dependencies
- Verify tests fail before implementing
- Commit after each task
- Follow TDD: Red-Green-Refactor cycle
- GUI tasks use PySide6 QGraphicsView framework per research decisions

## Task Generation Rules
*Applied during main() execution*

1. **From Contracts**:
   - image_operations.py → T004 contract test task [P]
   - annotation_operations.py → T005 contract test task [P]
   - project_operations.py → T006 contract test task [P]
   
2. **From Data Model**:
   - Image entity → T011 model creation task [P]
   - BoundingBox entity → T012 model creation task [P]
   - Project entity → T013 model creation task [P]
   - ExportResult entity → T014 model creation task [P]
   
3. **From User Stories (quickstart.md)**:
   - Complete GUI workflow → T007 integration test [P]
   - Project persistence → T008 integration test [P]
   - Large image handling → T009 integration test [P]
   - CLI workflow → T010 integration test [P]

4. **Ordering**:
   - Setup → Tests → Models → Libraries → GUI/CLI → Polish
   - Dependencies prevent some parallel execution (models before libraries)

## Validation Checklist
*GATE: Checked by main() before returning*

- [x] All contracts have corresponding tests (T004-T006)
- [x] All entities have model tasks (T011-T014)
- [x] All tests come before implementation (T004-T010 before T011+)
- [x] Parallel tasks truly independent (different files, no shared dependencies)
- [x] Each task specifies exact file path
- [x] No task modifies same file as another [P] task