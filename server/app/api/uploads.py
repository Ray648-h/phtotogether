import time
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.domain.image_meta import extract_metadata_from_bytes, generate_preview_bytes
from app.domain.storage import get_storage, LocalStorage
from app.models.project import OriginalAsset, Project
from app.schemas.upload import (
    PresignRequest,
    PresignResponse,
    ConfirmRequest,
    ConfirmResponse,
)

router = APIRouter()

_token_store: dict[str, dict] = {}


def _extension_from_mime(content_type: str) -> str:
    return {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
    }.get(content_type, ".bin")


@router.post("/projects/{project_id}/uploads/presign", response_model=PresignResponse)
def request_presigned_upload(
    project_id: str,
    body: PresignRequest,
    db: Session = Depends(get_db),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if project.original_asset is not None:
        raise HTTPException(status_code=409, detail="Original image already uploaded")

    ext = _extension_from_mime(body.content_type)
    object_key = f"originals/{project_id}_{uuid.uuid4().hex[:12]}{ext}"
    token = uuid.uuid4().hex

    _token_store[token] = {
        "object_key": object_key,
        "project_id": project_id,
        "expires_at": time.time() + settings.upload_token_ttl_seconds,
    }

    return PresignResponse(
        upload_url=f"/api/v1/uploads/direct/{token}",
        upload_token=token,
        object_key=object_key,
        expires_in=settings.upload_token_ttl_seconds,
    )


@router.post("/uploads/direct/{token}")
async def direct_upload(
    token: str,
    file: UploadFile = File(...),
    storage: LocalStorage = Depends(get_storage),
):
    entry = _token_store.get(token)
    if entry is None:
        raise HTTPException(status_code=404, detail="Invalid or expired upload token")
    if time.time() > entry["expires_at"]:
        del _token_store[token]
        raise HTTPException(status_code=410, detail="Upload token expired")

    contents = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(status_code=413, detail="File too large")

    object_key = entry["object_key"]
    storage.save(object_key, contents)
    del _token_store[token]

    return {"object_key": object_key}


@router.post(
    "/projects/{project_id}/uploads/confirm", response_model=ConfirmResponse
)
def confirm_upload(
    project_id: str,
    body: ConfirmRequest,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.original_asset is not None:
        raise HTTPException(status_code=409, detail="Original image already confirmed")

    if not storage.exists(body.object_key):
        raise HTTPException(status_code=400, detail="Object not found in storage")

    original_data = storage.load(body.object_key)
    meta = extract_metadata_from_bytes(original_data)

    preview_key = f"previews/{project_id}.jpg"
    preview_data = generate_preview_bytes(
        original_data,
        max_width=settings.preview_max_width,
        max_height=settings.preview_max_height,
    )
    storage.save(preview_key, preview_data)

    asset = OriginalAsset(
        project_id=project_id,
        object_key=body.object_key,
        mime=meta["mime"],
        width=meta["width"],
        height=meta["height"],
        size_bytes=meta["size_bytes"],
        sha256=meta["sha256"],
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)

    preview_url = storage.get_url(preview_key)

    return ConfirmResponse(
        id=asset.id,
        object_key=asset.object_key,
        mime=asset.mime,
        format=meta["format"],
        width=asset.width,
        height=asset.height,
        size_bytes=asset.size_bytes,
        sha256=asset.sha256,
        preview_url=preview_url,
    )
