import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.domain.render import RenderEngine
from app.domain.storage import get_storage, LocalStorage
from app.models.project import Project, Version
from app.schemas.version import (
    CreateVersionRequest,
    VersionResponse,
    ExportRequest,
    ExportResponse,
)

router = APIRouter()


def _list_project_versions(db: Session, project_id: str) -> list[Version]:
    return (
        db.query(Version)
        .filter(Version.project_id == project_id)
        .order_by(Version.seq)
        .all()
    )


def _collect_operations(versions: list[Version]) -> list[dict]:
    operations: list[dict] = []
    for version in versions:
        operations.extend(json.loads(version.operations_json))
    return operations


@router.post(
    "/projects/{project_id}/versions",
    response_model=VersionResponse,
    status_code=201,
)
def create_version(
    project_id: str,
    body: CreateVersionRequest,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.original_asset is None:
        raise HTTPException(status_code=400, detail="No original image uploaded")

    prior_versions = _list_project_versions(db, project_id)
    current_version = prior_versions[-1] if prior_versions else None
    expected_base_version_id = current_version.id if current_version else None
    if body.base_version_id != expected_base_version_id:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Base version is stale",
                "expectedBaseVersionId": expected_base_version_id,
            },
        )

    new_seq = project.current_version_seq + 1
    ops_dicts = [op.model_dump() for op in body.operations]

    # Load original image from storage and replay all operations so far
    original_data = storage.load(project.original_asset.object_key)

    # Build the full operation chain from all prior versions + new ops
    all_ops = _collect_operations(prior_versions)
    all_ops.extend(ops_dicts)

    engine = RenderEngine(storage)
    preview_bytes, result = engine.render(
        original_data, all_ops, output_format="JPEG"
    )

    preview_key = f"previews/{project_id}_v{new_seq:03d}.jpg"
    storage.save(preview_key, preview_bytes)

    version = Version(
        project_id=project_id,
        seq=new_seq,
        note=body.note,
        operations_json=json.dumps(ops_dicts, ensure_ascii=False),
        parent_seq=project.current_version_seq if project.current_version_seq > 0 else None,
        preview_key=preview_key,
        status="ready",
    )
    db.add(version)
    project.current_version_seq = new_seq
    db.commit()
    db.refresh(version)

    return VersionResponse(
        id=version.id,
        seq=version.seq,
        note=version.note,
        status=version.status,
        preview_url=storage.get_url(preview_key),
        created_at=version.created_at,
    )


@router.get(
    "/projects/{project_id}/versions",
    response_model=list[VersionResponse],
)
def list_versions(
    project_id: str,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    versions = _list_project_versions(db, project_id)

    result = []
    for v in versions:
        preview_url = None
        if v.preview_key and storage.exists(v.preview_key):
            preview_url = storage.get_url(v.preview_key)
        result.append(
            VersionResponse(
                id=v.id,
                seq=v.seq,
                note=v.note,
                status=v.status,
                preview_url=preview_url,
                created_at=v.created_at,
            )
        )
    return result


@router.post(
    "/projects/{project_id}/exports",
    response_model=ExportResponse,
)
def create_export(
    project_id: str,
    body: ExportRequest,
    db: Session = Depends(get_db),
    storage: LocalStorage = Depends(get_storage),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.original_asset is None:
        raise HTTPException(status_code=400, detail="No original image")

    versions = _list_project_versions(db, project_id)
    all_ops = _collect_operations(versions)

    original_data = storage.load(project.original_asset.object_key)
    engine = RenderEngine(storage)
    output_bytes, result = engine.render(
        original_data,
        all_ops,
        output_format=body.format.upper(),
        jpeg_quality=body.jpeg_quality,
    )

    export_key = f"exports/{project_id}_{project.current_version_seq:03d}.{body.format.lower()}"
    storage.save(export_key, output_bytes)

    return ExportResponse(
        download_url=storage.get_url(export_key),
        width=result.width,
        height=result.height,
        format=result.output_format,
        size_bytes=result.output_size_bytes,
        encoding_count=result.encoding_count,
        operation_count=result.operation_count,
        original_sha256=project.original_asset.sha256,
        original_mime=project.original_asset.mime,
        warnings=result.warnings,
    )
