# SyncFlow

A web application that acts as an intelligent middleware between Flow Production Tracking (ShotGrid) and SyncSketch, enabling flexible version browsing and dynamic review session management.

## Overview

SyncFlow extends the native SyncSketch + Flow integration by providing:
- **Dynamic Version Browser**: Search and filter Flow versions with flexible criteria
- **Quick Actions**: Extensible system of pre-configured queries based on selected items
- **Real-time Review Management**: Add, remove, and reorder versions in active SyncSketch sessions
- **No Database Required**: All data queried in real-time from Flow and SyncSketch APIs

## Features

- Browse Flow versions by shot, sequence, department, status, and date
- Quick actions for common workflows (other departments, adjacent shots, etc.)
- Extensible YAML-based quick actions configuration
- Real-time synchronization with SyncSketch reviews
- Single-user deployment with .env configuration

## Tech Stack

- **Backend**: FastAPI (Python 3.10+, async)
- **Frontend**: React + TypeScript (Vite)
- **Integrations**:
  - Flow Production Tracking via shotgun-api3
  - SyncSketch via syncsketch-python

## Setup

### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- Flow Production Tracking (ShotGrid) API credentials
- SyncSketch API credentials

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SyncFlow
   ```

2. **Backend Setup**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

4. **Configuration**
   ```bash
   # Copy example configuration files
   cp .env.example .env
   cp quick_actions.example.yaml quick_actions.yaml

   # Edit .env with your credentials
   # Edit quick_actions.yaml to customize your quick actions
   ```

5. **Configure Credentials**

   Edit `.env` and fill in your credentials:
   - `FLOW_URL`: Your Flow Production Tracking instance URL
   - `FLOW_SCRIPT_NAME`: Script name for API access
   - `FLOW_API_KEY`: Your Flow API key
   - `SYNCSKETCH_USERNAME`: Your SyncSketch username
   - `SYNCSKETCH_API_KEY`: Your SyncSketch API key

## Running the Application

### Development Mode

1. **Start the backend**
   ```bash
   # From project root
   source venv/bin/activate
   uvicorn backend.api.main:app --reload --port 8000
   ```

2. **Start the frontend** (in a new terminal)
   ```bash
   cd frontend
   npm run dev
   ```

3. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Quick Actions

Quick Actions are customizable pre-configured queries that execute based on the selected item in your review. They are defined in `quick_actions.yaml`.

### Creating Custom Quick Actions

Edit `quick_actions.yaml` to add your own quick actions:

```yaml
quick_actions:
  - name: "Your Action Name"
    description: "What this action does"
    icon: "icon-name"
    filters:
      - field: "entity"
        operator: "is"
        value: "{shot}"
    sort:
      - field: "created_at"
        direction: "desc"
    limit: 10
```

### Available Placeholders

- `{shot}` - Shot entity from selected item
- `{task}` - Task entity from selected item
- `{sequence}` - Sequence from selected shot
- `{version_number}` - Version number (v001, v003, etc.)
- `{adjacent_shots:N}` - Helper function for ±N adjacent shots

## Project Structure

```
SyncFlow/
├── backend/
│   ├── api/
│   │   ├── routers/          # API route handlers
│   │   └── main.py           # FastAPI application
│   ├── services/             # Business logic
│   ├── models/               # Pydantic schemas
│   └── config.py             # Configuration management
├── frontend/
│   └── src/
│       ├── components/       # React components
│       ├── services/         # API clients
│       ├── hooks/            # Custom React hooks
│       └── types/            # TypeScript definitions
├── .env                      # Environment variables (not committed)
├── quick_actions.yaml        # Quick actions config (not committed)
└── requirements.txt          # Python dependencies
```

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation powered by Swagger UI.

### Key Endpoints

- `GET /api/config/status` - Check connection status
- `POST /api/syncsketch/connect` - Connect to a SyncSketch review
- `GET /api/flow/projects` - List available Flow projects
- `POST /api/flow/search` - Search Flow versions with filters
- `GET /api/quick-actions/list` - List available quick actions
- `POST /api/quick-actions/execute` - Execute a quick action
- `POST /api/syncsketch/add-version` - Add version to review
- `DELETE /api/syncsketch/remove-version/{item_id}` - Remove version from review
- `PUT /api/syncsketch/reorder` - Reorder versions in review

## Troubleshooting

### Backend fails to start
- Check that all credentials in `.env` are correct
- Verify Flow and SyncSketch URLs are accessible
- Check Python version is 3.10 or higher

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check CORS configuration in `backend/api/main.py`
- Verify `FRONTEND_URL` in `.env` matches your frontend URL

### Quick actions not working
- Validate `quick_actions.yaml` syntax
- Check backend logs for parsing errors
- Ensure placeholders match available fields

## Contributing

This is a single-user tool designed for personal studio use. Modify the code and quick actions to fit your specific pipeline needs.

## License

[Add your license here]

## Support

For issues and questions, please refer to the project documentation at PLAN.md.
