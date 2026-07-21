type OperationType = "text" | "sticker" | "stroke" | "crop" | "rotate";

interface TextOperation {
    type: "text";
    text: string;
    x: number;
    y: number;
    font_size_ratio: number;
    color: string;
    font_family?: string;
    rotation?: number;
}

interface StickerOperation {
    type: "sticker";
    asset_key: string;
    x: number;
    y: number;
    width_ratio: number;
    rotation?: number;
    opacity?: number;
}

interface StrokeOperation {
    type: "stroke";
    points_asset_key: string;
    color: string;
    width_ratio: number;
}

interface CropOperation {
    type: "crop";
    crop_top_ratio: number;
    crop_left_ratio: number;
    crop_bottom_ratio: number;
    crop_right_ratio: number;
}

interface RotateOperation {
    type: "rotate";
    angle: number;
}

type Operation =
    | TextOperation
    | StickerOperation
    | StrokeOperation
    | CropOperation
    | RotateOperation;

interface OperationBatch {
    baseVersionId?: string | null;
    operations: Operation[];
    note?: string;
}
