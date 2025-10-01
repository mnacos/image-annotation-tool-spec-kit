
# Implementation Plan: Image Annotation Tool

**Branch**: `001-create-a-python` | **Date**: 2025-10-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-create-a-python/spec.md`

## Execution Flow (/plan command scope)
```
1. Load feature spec from Input path
   → If not found: ERROR "No feature spec at {path}"
2. Fill Technical Context (scan for NEEDS CLARIFICATION)
   → Detect Project Type from file system structure or context (web=frontend+backend, mobile=app+api)
   → Set Structure Decision based on project type
3. Fill the Constitution Check section based on the content of the constitution document.
4. Evaluate Constitution Check section below
   → If violations exist: Document in Complexity Tracking
   → If no justification possible: ERROR "Simplify approach first"
   → Update Progress Tracking: Initial Constitution Check
5. Execute Phase 0 → research.md
   → If NEEDS CLARIFICATION remain: ERROR "Resolve unknowns"
6. Execute Phase 1 → contracts, data-model.md, quickstart.md, agent-specific template file (e.g., `CLAUDE.md` for Claude Code, `.github/copilot-instructions.md` for GitHub Copilot, `GEMINI.md` for Gemini CLI, `QWEN.md` for Qwen Code or `AGENTS.md` for opencode).
7. Re-evaluate Constitution Check section
   → If new violations: Refactor design, return to Phase 1
   → Update Progress Tracking: Post-Design Constitution Check
8. Plan Phase 2 → Describe task generation approach (DO NOT create tasks.md)
9. STOP - Ready for /tasks command
```

**IMPORTANT**: The /plan command STOPS at step 7. Phases 2-4 are executed by other commands:
- Phase 2: /tasks command creates tasks.md
- Phase 3-4: Implementation execution (manual or via tools)

## Summary
Python desktop application for image annotation with bounding boxes. Users load PNG/JPEG images, draw rectangular bounding boxes around objects, label them with text, and export normalized coordinates to CSV. Includes project save/load functionality for resuming annotation work.

## Technical Context
**Language/Version**: Python 3.11+  
**Primary Dependencies**: PySide6, Pillow  
**Storage**: File-based (JSON/XML for project files, CSV for export)  
**Testing**: pytest  
**Target Platform**: Desktop (Windows, macOS, Linux)
**Project Type**: single - desktop application  
**Performance Goals**: Interactive responsiveness (<100ms UI updates, handle images up to 50MP)  
**Constraints**: Offline-capable, no external dependencies for core functionality  
**Scale/Scope**: Single-user desktop application, ~1000-5000 LOC

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Library-First Development**: ✅ PASS
- Core annotation logic will be separated into standalone libraries (image handling, bounding box operations, export functionality)
- Each library will be independently testable and have single purpose

**II. CLI Interface Standard**: ✅ PASS  
- Main application will expose CLI interface for batch operations
- Support both JSON output and human-readable formats
- Text-based protocols for interoperability

**III. Test-First Development**: ✅ PASS
- TDD approach: write tests first, then implement
- All functionality covered by failing tests before implementation

**IV. Integration Testing Priority**: ✅ PASS
- Focus on file I/O contracts, GUI integration, export validation
- Test image loading, project persistence, CSV generation

**V. Observability & Simplicity**: ✅ PASS
- Simple file-based storage, no complex dependencies
- Structured logging for debugging
- Start with basic GUI, add complexity only when needed

## Project Structure

### Documentation (this feature)
```
specs/[###-feature]/
├── plan.md              # This file (/plan command output)
├── research.md          # Phase 0 output (/plan command)
├── data-model.md        # Phase 1 output (/plan command)
├── quickstart.md        # Phase 1 output (/plan command)
├── contracts/           # Phase 1 output (/plan command)
└── tasks.md             # Phase 2 output (/tasks command - NOT created by /plan)
```

### Source Code (repository root)
```
src/
├── models/
│   ├── __init__.py
│   ├── image.py              # Image data model
│   ├── bounding_box.py       # BoundingBox data model
│   └── project.py            # Project data model
├── lib/
│   ├── __init__.py
│   ├── image_loader.py       # Image loading and validation library
│   ├── annotation.py         # Bounding box operations library
│   ├── project_manager.py    # Project save/load library
│   └── exporter.py          # CSV export library
├── gui/
│   ├── __init__.py
│   ├── main_window.py        # Primary application window
│   ├── annotation_view.py    # Custom image annotation widget
│   └── dialogs.py           # File dialogs and settings
├── cli/
│   ├── __init__.py
│   └── commands.py          # CLI interface for batch operations
└── main.py                  # Application entry point

tests/
├── contract/
│   ├── __init__.py
│   ├── test_image_operations.py
│   ├── test_annotation_operations.py
│   └── test_project_operations.py
├── integration/
│   ├── __init__.py
│   ├── test_gui_workflow.py
│   ├── test_cli_workflow.py
│   └── test_file_operations.py
└── unit/
    ├── __init__.py
    ├── test_models.py
    ├── test_image_loader.py
    ├── test_annotation.py
    ├── test_project_manager.py
    └── test_exporter.py

requirements.txt             # Python dependencies
README.md                   # Project documentation
```

**Structure Decision**: Selected single desktop application structure with library-first architecture. Core functionality separated into independent libraries (lib/) with GUI and CLI as separate interfaces. Models contain pure data structures, while libraries contain business logic. This supports the constitutional requirement for library-first development and independent testing.

## Phase 0: Outline & Research
1. **Extract unknowns from Technical Context** above:
   - For each NEEDS CLARIFICATION → research task
   - For each dependency → best practices task
   - For each integration → patterns task

2. **Generate and dispatch research agents**:
   ```
   For each unknown in Technical Context:
     Task: "Research {unknown} for {feature context}"
   For each technology choice:
     Task: "Find best practices for {tech} in {domain}"
   ```

3. **Consolidate findings** in `research.md` using format:
   - Decision: [what was chosen]
   - Rationale: [why chosen]
   - Alternatives considered: [what else evaluated]

**Output**: research.md with all NEEDS CLARIFICATION resolved

## Phase 1: Design & Contracts
*Prerequisites: research.md complete*

1. **Extract entities from feature spec** → `data-model.md`:
   - Entity name, fields, relationships
   - Validation rules from requirements
   - State transitions if applicable

2. **Generate API contracts** from functional requirements:
   - For each user action → endpoint
   - Use standard REST/GraphQL patterns
   - Output OpenAPI/GraphQL schema to `/contracts/`

3. **Generate contract tests** from contracts:
   - One test file per endpoint
   - Assert request/response schemas
   - Tests must fail (no implementation yet)

4. **Extract test scenarios** from user stories:
   - Each story → integration test scenario
   - Quickstart test = story validation steps

5. **Update agent file incrementally** (O(1) operation):
   - Run `.specify/scripts/bash/update-agent-context.sh opencode`
     **IMPORTANT**: Execute it exactly as specified above. Do not add or remove any arguments.
   - If exists: Add only NEW tech from current plan
   - Preserve manual additions between markers
   - Update recent changes (keep last 3)
   - Keep under 150 lines for token efficiency
   - Output to repository root

**Output**: data-model.md, /contracts/*, failing tests, quickstart.md, agent-specific file

## Phase 2: Task Planning Approach
*This section describes what the /tasks command will do - DO NOT execute during /plan*

**Task Generation Strategy**:
- Load `.specify/templates/tasks-template.md` as base
- Generate tasks from Phase 1 design docs (contracts, data model, quickstart)
- Each contract → contract test task [P]
- Each entity → model creation task [P] 
- Each user story → integration test task
- Implementation tasks to make tests pass

**Ordering Strategy**:
- TDD order: Tests before implementation 
- Dependency order: Models before services before UI
- Mark [P] for parallel execution (independent files)

**Estimated Output**: 25-30 numbered, ordered tasks in tasks.md

**IMPORTANT**: This phase is executed by the /tasks command, NOT by /plan

## Phase 3+: Future Implementation
*These phases are beyond the scope of the /plan command*

**Phase 3**: Task execution (/tasks command creates tasks.md)  
**Phase 4**: Implementation (execute tasks.md following constitutional principles)  
**Phase 5**: Validation (run tests, execute quickstart.md, performance validation)

## Complexity Tracking
*Fill ONLY if Constitution Check has violations that must be justified*

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |


## Progress Tracking
*This checklist is updated during execution flow*

**Phase Status**:
- [x] Phase 0: Research complete (/plan command)
- [x] Phase 1: Design complete (/plan command)
- [x] Phase 2: Task planning complete (/plan command - describe approach only)
- [ ] Phase 3: Tasks generated (/tasks command)
- [ ] Phase 4: Implementation complete
- [ ] Phase 5: Validation passed

**Gate Status**:
- [x] Initial Constitution Check: PASS
- [x] Post-Design Constitution Check: PASS
- [x] All NEEDS CLARIFICATION resolved
- [ ] Complexity deviations documented

---
*Based on Constitution v2.1.1 - See `/memory/constitution.md`*
