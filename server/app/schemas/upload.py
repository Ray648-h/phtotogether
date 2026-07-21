from pydantic import BaseModel, Field


class PresignRequest(BaseModel):
    filename: str = Field(..., min_length=1)
    content_type: str = Field(..., pattern=r"^image/(jpeg|png|webp)$")


class PresignResponse(BaseModel):
    upload_url: str
    upload_token: str
    object_key: str
    expires_in: int


class ConfirmRequest(BaseModel):
    object_key: str


class ConfirmResponse(BaseModel):
    id: str
    object_key: str
    mime: str
    format: str
    width: int
    height: int
    size_bytes: int
    sha256: str
    preview_url: str
