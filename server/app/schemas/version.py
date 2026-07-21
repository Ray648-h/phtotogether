from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.operation import Operation


class CreateVersionRequest(BaseModel):
    base_version_id: str | None = Field(
        default=None,
        alias="baseVersionId",
    )
    operations: list[Operation] = Field(..., min_length=1, max_length=50)
    note: str = Field(default="", max_length=500)

    model_config = {"populate_by_name": True}


class VersionResponse(BaseModel):
    id: str
    seq: int
    note: str = ""
    status: str
    preview_url: str | None = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ExportRequest(BaseModel):
    format: str = Field(default="PNG", pattern=r"^(PNG|JPEG|WEBP)$")
    jpeg_quality: int = Field(default=92, alias="jpegQuality", ge=1, le=100)

    model_config = {"populate_by_name": True}


class ExportResponse(BaseModel):
    download_url: str
    width: int
    height: int
    format: str
    size_bytes: int
    encoding_count: int
    operation_count: int
    original_sha256: str
    original_mime: str
    warnings: list[str]
