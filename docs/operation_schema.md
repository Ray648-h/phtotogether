# 操作 JSON Schema

所有坐标使用 0-1 归一化值（相对于原图的宽/高比例），与设备分辨率解耦。

## 操作类型

### text — 文字

```json
{
    "type": "text",
    "text": "生日快乐！",
    "x": 0.35,
    "y": 0.62,
    "font_size_ratio": 0.048,
    "color": "#FFFFFF",
    "font_family": "sans-serif",
    "rotation": -5
}
```

| 字段 | 类型 | 范围 | 说明 |
|---|---|---|---|
| text | string | 1-500 字符 | 文字内容 |
| x | float | 0.0-1.0 | 左锚点，相对图宽 |
| y | float | 0.0-1.0 | 基线锚点，相对图高 |
| font_size_ratio | float | 0.0-0.5 | 字号相对图高，默认 0.04 |
| color | string | #RRGGBB | 文字颜色 |
| font_family | string | - | 默认 "sans-serif" |
| rotation | float | -180~180 | 旋转角度（度） |

### sticker — 贴纸

```json
{
    "type": "sticker",
    "asset_key": "stickers/emoji_001.png",
    "x": 0.3,
    "y": 0.4,
    "width_ratio": 0.15,
    "rotation": 10,
    "opacity": 1.0
}
```

### stroke — 涂鸦

```json
{
    "type": "stroke",
    "points_asset_key": "paths/stroke_001.json",
    "color": "#FF4D6D",
    "width_ratio": 0.006
}
```

points_asset_key 指向的 JSON 文件格式：
```json
{
    "points": [
        { "x": 0.1, "y": 0.2 },
        { "x": 0.15, "y": 0.25 }
    ]
}
```

### crop — 裁剪

```json
{
    "type": "crop",
    "crop_left_ratio": 0.0,
    "crop_top_ratio": 0.0,
    "crop_right_ratio": 0.8,
    "crop_bottom_ratio": 0.8
}
```

### rotate — 旋转

```json
{
    "type": "rotate",
    "angle": 90
}
```

## 批量提交

```json
{
    "operations": [
        { "type": "text", ... },
        { "type": "sticker", ... }
    ],
    "note": "添加了文字和贴纸"
}
```

每次提交 1-50 个操作。服务端从原图开始按顺序重放所有操作链。
