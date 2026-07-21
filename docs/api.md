# API 接口文档

Base URL: `http://localhost:8000/api/v1`

## Projects

### POST /projects — 创建项目

```json
// Request
{ "title": "生日祝福接力", "mode": "free" }

// Response 201
{
    "id": "abc123",
    "title": "生日祝福接力",
    "mode": "free",
    "status": "idle",
    "original_asset": null,
    "preview_url": null,
    "version_count": 0,
    "created_at": "2026-07-10T12:00:00Z"
}
```

### GET /projects — 项目列表

Query: `skip=0&limit=20`

### GET /projects/{id} — 项目详情（含版本列表）

## Uploads

### POST /projects/{id}/uploads/presign — 获取上传凭证

```json
// Request
{ "filename": "photo.jpg", "content_type": "image/jpeg" }

// Response 200
{
    "upload_url": "/api/v1/uploads/direct/abc123",
    "upload_token": "abc123",
    "object_key": "originals/project_xxx.jpg",
    "expires_in": 600
}
```

### POST /uploads/direct/{token} — 上传文件

`multipart/form-data`, field name: `file`

### POST /projects/{id}/uploads/confirm — 确认上传

```json
// Request
{ "object_key": "originals/project_xxx.jpg" }

// Response 200
{
    "id": "...",
    "mime": "image/jpeg",
    "width": 1920,
    "height": 1080,
    "size_bytes": 94875,
    "sha256": "7067fd18...",
    "preview_url": "/api/v1/storage/previews/project_xxx.jpg"
}
```

## Versions

### POST /projects/{id}/versions — 提交操作（交棒）

```json
// Request
{
    "operations": [
        { "type": "text", "text": "Hello!", "x": 0.5, "y": 0.5, "font_size_ratio": 0.05, "color": "#FF0000" }
    ],
    "note": "First stick"
}

// Response 201
{
    "id": "...",
    "seq": 1,
    "status": "ready",
    "preview_url": "/api/v1/storage/previews/xxx_v001.jpg",
    "created_at": "2026-07-10T12:00:00Z"
}
```

### GET /projects/{id}/versions — 版本时间线

### POST /projects/{id}/exports — 创建高清导出

```json
// Request
{ "format": "PNG" }

// Response 200
{
    "download_url": "/api/v1/storage/exports/xxx_010.png",
    "width": 1920,
    "height": 1080,
    "format": "PNG",
    "size_bytes": 1234567,
    "encoding_count": 1
}
```

## Static Files

### GET /storage/{key} — 直接获取存储的文件（开发用）

## 错误码

| HTTP Status | 含义 |
|---|---|
| 201 | 创建成功 |
| 200 | 请求成功 |
| 400 | 缺少原图 / 对象不存在 |
| 404 | 项目/凭证不存在 |
| 409 | 原图已上传 / 操作冲突 |
| 410 | Token 过期 |
| 413 | 文件超过大小限制 |
| 422 | 请求参数校验失败 |
