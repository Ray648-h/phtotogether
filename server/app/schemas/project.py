from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    mode: str = Field(default="free", pattern=r"^(free|ordered)$")


class OriginalAssetResponse(BaseModel):
    id: str
    object_key: str
    mime: str
    format: str
    width: int
    height: int
    size_bytes: int
    sha256: str
    preview_url: str

    model_config = {"from_attributes": True}


class VersionListItem(BaseModel):
    id: str
    seq: int
    note: str = ""
    status: str
    preview_url: str | None = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ProjectResponse(BaseModel):
    id: str
    title: str
    mode: str
    status: str
    original_asset: Optional[OriginalAssetResponse] = None
    preview_url: str | None = None
    version_count: int = 0
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ProjectDetailResponse(ProjectResponse):
    versions: list[VersionListItem] = []
