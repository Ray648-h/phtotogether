from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.api import projects, uploads, versions
from app.domain.storage import get_storage, LocalStorage

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(projects.router, tags=["projects"])
api_router.include_router(uploads.router, tags=["uploads"])
api_router.include_router(versions.router, tags=["versions"])


@api_router.get("/storage/{key:path}")
def serve_storage_file(key: str, storage: LocalStorage = Depends(get_storage)):
    """Serve files from storage for development. In production, use COS signed URLs."""
    path = storage._resolve(key)
    if not path.exists():
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path)
