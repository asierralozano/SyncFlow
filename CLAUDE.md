# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SyncFlow is a web application that acts as intelligent middleware between Flow Production Tracking (ShotGrid) and SyncSketch. It enables flexible version browsing and dynamic review session management with no database—all data is queried in real-time from Flow and SyncSketch APIs.

**Tech Stack:**
- Backend: FastAPI (Python 3.10+, async)
- Frontend: React + TypeScript (Vite)
- Integrations: Flow Production Tracking (shotgun-api3), SyncSketch (syncsketch-python)

## Development Commands

### Backend

Start the backend server:
```bash
# From project root
source venv/bin/activate  # On Windows: venv\Scripts\activate
uvicorn backend.api.main:app --reload --port 8000
```

The backend will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs

### Frontend

Start the frontend development server:
```bash
cd frontend
npm run dev
```

Frontend will be available at http://localhost:5173

Build for production:
```bash
cd frontend
npm run build
```

Lint:
```bash
cd frontend
npm run lint
```

### Environment Configuration

**IMPORTANT:** This project uses `SYNCSKETCH_USERNAME` (not email) for SyncSketch authentication. When setting up or modifying `.env`, use:
```bash
SYNCSKETCH_USERNAME=your_username
SYNCSKETCH_API_KEY=your_api_key
```

Configuration files:
- `.env` - Environment variables (not committed, copy from `.env.example`)
- `quick_actions.yaml` - Quick actions configuration (not committed, copy from `quick_actions.example.yaml`)

## Architecture

### No Database Design

SyncFlow operates entirely without a database. All data is queried in real-time from:
- Flow Production Tracking API for version metadata
- SyncSketch API for review management

This means every operation is fresh data, but also means:
- No caching layer (consider this when making repeated queries)
- All state is ephemeral
- Configuration comes from `.env` and `quick_actions.yaml` only

### Backend Structure

The backend follows a service-oriented architecture:

**Services (`backend/services/`):**
- `flow_service.py` - Handles all Flow Production Tracking API interactions (projects, versions, shots)
- `syncsketch_service.py` - Manages SyncSketch reviews (get items, add/delete/reorder versions)
- `quick_actions_service.py` - Loads `quick_actions.yaml` and resolves placeholders dynamically
- `version_parser.py` - Parses version naming conventions (e.g., `SH010_FX_v003`)

**Key Service Patterns:**
- All services use singleton pattern (accessed via `get_*_service()` functions)
- Services are initialized once at startup (config validation happens in `lifespan` handler)
- Async/await throughout for performance

### Quick Actions System

The Quick Actions system is the core extensibility feature. It allows users to define reusable queries in `quick_actions.yaml` without modifying code.

**How it works:**
1. YAML file defines actions with filters containing placeholders
2. User selects an item in the UI (e.g., a version in their review)
3. Backend resolves placeholders based on selected item metadata:
   - `{shot}` → Shot entity from the selected version
   - `{task}` → Task entity
   - `{sequence}` → Sequence from the shot
   - `{version_number}` → Version number (v001, v003, etc.)
   - `{adjacent_shots:N}` → Helper that queries Flow for ±N shots
4. Resolved filters are passed to Flow service for querying
5. Results returned to frontend

**Example flow:**
```
User selects: SH010_FX_v003
Quick action: "Other departments (same shot)"
Filters in YAML: {shot: "{shot}", task: not "{task}"}
Resolved to: {shot: SH010 entity, task: not FX}
Query Flow → Returns: [SH010_Lighting_v002, SH010_Comp_v001]
```

**Important implementation notes:**
- Placeholder resolution is in `quick_actions_service.py:resolve_placeholders()`
- The `adjacent_shots` helper queries Flow API to get sequential shots
- Filter conversion happens in `_convert_to_flow_filters()` to match Flow API format

### Version Name Parsing

The `version_parser.py` module handles parsing of version names to extract:
- Shot code (e.g., "SH010" from "SH010_FX_v003")
- Task/department name (e.g., "FX")
- Version number (e.g., "v003")
- Sequence code (e.g., "SQ010" from "sq010_sh020_comp_v005")

Multiple patterns are supported via regex in `VersionNameParser.PATTERNS`. If modifying parsing logic, update all patterns consistently.

### Frontend State Management

The frontend uses Zustand for state management. Key state includes:
- Current SyncSketch review connection
- Selected Flow project
- Selected item (for quick actions context)
- Available quick actions list

## API Endpoints

### Configuration & Health
- `GET /api/config/status` - Check Flow and SyncSketch connections

### SyncSketch Operations
- `POST /api/syncsketch/connect` - Connect to review by URL
- `POST /api/syncsketch/add-version` - Add version to review
- `DELETE /api/syncsketch/remove-version/{item_id}` - Remove version
- `PUT /api/syncsketch/reorder` - Reorder versions

### Flow Operations
- `GET /api/flow/projects` - List available projects
- `POST /api/flow/search` - Search versions with filters

### Quick Actions
- `GET /api/quick-actions/list` - List available actions from YAML
- `POST /api/quick-actions/execute` - Execute action with selected item context

## Common Development Tasks

### Adding a New Quick Action

1. Edit `quick_actions.yaml` (or create it from `quick_actions.example.yaml`)
2. Add new action definition with filters
3. Use placeholders for dynamic values
4. Restart backend (YAML is loaded at startup)

No code changes needed unless adding new placeholder types.

### Adding a New Placeholder Type

1. Add resolver method in `quick_actions_service.py:_resolve_placeholder()`
2. Document in `quick_actions.example.yaml` header
3. Update this file's Quick Actions section

### Modifying Version Name Patterns

1. Edit `version_parser.py:PATTERNS` list
2. Add new regex pattern that captures named groups: `shot`, `task`, `version`, `seq`
3. Test with `parse_version_name()` function

### Adding New Flow Query Filters

Flow filters use ShotGrid API filter syntax. Common patterns:
- Simple equality: `{"entity": shot_entity}`
- Operators: `{"sg_status_list": {"operator": "is", "value": "apr"}}`
- Lists: `{"entity.Shot.code": {"operator": "in", "value": ["SH010", "SH020"]}}`

Add new filters in `flow_service.py:get_versions_by_filters()`.

## Configuration Files

### `.env` Structure
- Flow Production Tracking credentials (URL, script name, API key)
- SyncSketch credentials (username, API key)
- App configuration (frontend URL, backend port)

### `quick_actions.yaml` Structure
Each action has:
- `name` - Display name in UI
- `description` - Tooltip text
- `icon` - Icon identifier (optional)
- `filters` - List of filter definitions (field, operator, value)
- `sort` - Optional sort configuration
- `limit` - Optional result limit

Filters support Flow Production Tracking field names and operators.

## Error Handling

The backend validates configuration at startup:
- Missing credentials → raises `ValueError` with clear message
- Invalid YAML → raises `yaml.YAMLError`
- Missing quick actions file → falls back to example file with warning

All API endpoints use FastAPI exception handlers for consistent error responses:
- 422: Validation errors
- 500: Internal server errors with error details
- Quick actions: 404 for unknown actions, 400 for invalid parameters

## Important Notes

- **Authentication:** SyncSketch uses USERNAME not EMAIL (this changed from original design)
- **Singleton Pattern:** All services use singletons; avoid creating multiple instances
- **YAML Loading:** Quick actions are loaded once at startup; restart backend to reload
- **Async/Await:** All service methods are async; always use `await` when calling
- **Flow API Entities:** Flow uses entity dicts with `type` and `id` keys (e.g., `{"type": "Shot", "id": 1234}`)
- **SyncSketch URLs:** Reviews are accessed by parsing URLs like `https://syncsketch.com/sketch/{review_id}/`
