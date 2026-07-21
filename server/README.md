# PhotoTogether Server

FastAPI backend for the 接图 mini program.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| DATABASE_URL | sqlite:///./data/photo.db | Database connection |
| STORAGE_BACKEND | local | local or cos |
| UPLOAD_ROOT | ./data/storage | Local storage root |
| MAX_UPLOAD_SIZE_MB | 50 | Max upload size |
| PREVIEW_MAX_WIDTH | 800 | Preview thumbnail max width |
| PREVIEW_MAX_HEIGHT | 800 | Preview thumbnail max height |

## Testing

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

## Architecture

- `app/api/` — Route handlers (projects, uploads, versions)
- `app/domain/` — Business logic (storage abstraction, metadata extraction, render engine)
- `app/models/` — SQLAlchemy ORM models
- `app/schemas/` — Pydantic validation schemas
- `app/config.py` — Settings from env vars
- `app/database.py` — SQLite with SQLAlchemy
