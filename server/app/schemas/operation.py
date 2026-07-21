from typing import Literal, Union, Annotated

from pydantic import BaseModel, Field, model_validator


class TextOperation(BaseModel):
    type: Literal["text"] = "text"
    text: str = Field(..., min_length=1, max_length=500)
    x: float = Field(..., ge=0.0, le=1.0)
    y: float = Field(..., ge=0.0, le=1.0)
    font_size_ratio: float = Field(default=0.04, gt=0.0, le=0.5)
    color: str = Field(default="#000000", pattern=r"^#[0-9a-fA-F]{6}$")
    font_family: str = Field(default="sans-serif", max_length=100)
    rotation: float = Field(default=0.0, ge=-180.0, le=180.0)


class StickerOperation(BaseModel):
    type: Literal["sticker"] = "sticker"
    asset_key: str = Field(...)
    x: float = Field(..., ge=0.0, le=1.0)
    y: float = Field(..., ge=0.0, le=1.0)
    width_ratio: float = Field(default=0.1, gt=0.0, le=1.0)
    rotation: float = Field(default=0.0)
    opacity: float = Field(default=1.0, ge=0.0, le=1.0)


class StrokeOperation(BaseModel):
    type: Literal["stroke"] = "stroke"
    points_asset_key: str = Field(...)
    color: str = Field(default="#FF0000", pattern=r"^#[0-9a-fA-F]{6}$")
    width_ratio: float = Field(default=0.005, gt=0.0, le=0.1)


class CropOperation(BaseModel):
    type: Literal["crop"] = "crop"
    crop_left_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    crop_top_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    crop_right_ratio: float = Field(default=1.0, ge=0.0, le=1.0)
    crop_bottom_ratio: float = Field(default=1.0, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_bounds(self):
        if self.crop_right_ratio <= self.crop_left_ratio:
            raise ValueError("crop_right_ratio must be greater than crop_left_ratio")
        if self.crop_bottom_ratio <= self.crop_top_ratio:
            raise ValueError("crop_bottom_ratio must be greater than crop_top_ratio")
        return self


class RotateOperation(BaseModel):
    type: Literal["rotate"] = "rotate"
    angle: float = Field(..., ge=-360.0, le=360.0)


Operation = Annotated[
    Union[
        TextOperation,
        StickerOperation,
        StrokeOperation,
        CropOperation,
        RotateOperation,
    ],
    Field(discriminator="type"),
]
