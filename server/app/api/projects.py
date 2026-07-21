from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.domain.storage import get_storage, LocalStorage
from app.models.project import Project
from app.schemas.project import (
    ProjectCreate,
    ProjectResponse,
    ProjectDetailResponse,
    VersionListItem,
)

router = APIRouter()


def _project_to_response(project: Project, storage: LocalStorage) -> ProjectResponse:
    preview_url = None
    original_asset = None

    if project.original_asset:
        asset = project.original_asset
        preview_key = f"previews/{project.id}.jpg"
        preview_url = storage.get_url(preview_key) if storage.exists(preview_key) else None
        original_asset = {
            "id": asset.id,
            "object_key": asset.object_key,
            "mime": asset.mime,
            "format": asset.mime.split("/")[-1].upper(),
            "width": asset.width,
            "height": asset.height,
            "size_bytes": asset.size_bytes,
            "sha256": asset.sha256,
            "preview_url": preview_url or "",
        }

    return ProjectResponse(
        id=project.id,
        title=project.title,
        mode=project.mode,
        status=project.status,
        original_asset=original_asset,
        preview_url=preview_url,
        version_count=project.current_version_seq,
        created_at=project.created_at,
    )


@router.post("/projects", response_model=ProjectResponse, status_code=201)
def create_project(
    body: ProjectCreate,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    project = Project(title=body.title, mode=body.mode)
    db.add(project)
    db.commit()
    db.refresh(project)
    return _project_to_response(project, storage)


@router.get("/projects", response_model=list[ProjectResponse])
def list_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    projects = (
        db.query(Project)
        .order_by(Project.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [_project_to_response(p, storage) for p in projects]


@router.get("/projects/{project_id}", response_model=ProjectDetailResponse)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    base = _project_to_response(project, storage)

    versions = []
    for v in project.versions:
        preview_url = None
        if v.preview_key and storage.exists(v.preview_key):
            preview_url = storage.get_url(v.preview_key)
        versions.append(
            VersionListItem(
                id=v.id,
                seq=v.seq,
                note=v.note,
                status=v.status,
                preview_url=preview_url,
                created_at=v.created_at,
            )
        )

    return ProjectDetailResponse(
        **base.model_dump(),
        versions=versions,
    )
