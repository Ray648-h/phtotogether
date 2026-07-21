# 接图 PhotoTogether

多人接力 P 图，不损失画质。基于同一份高清原图，以"接力棒 + 版本链 + 服务端高清合成"完成多人图片共创。

## 架构

```
微信小程序 (TypeScript + Canvas 2D)
    └── 选图/预览/编辑交互（不重编码原图）
    └── 请求上传凭证 → 原文件直传 → 确认登记
    └── 提交操作 JSON → 服务端从原图重放 → 下载高清成品

FastAPI 后端 (Python)
    └── 签发上传 token / 接收文件 / 校验元数据
    └── 操作 JSON 校验 + Pydantic 判别联合类型
    └── Pillow 渲染引擎：只读原图 → 重放操作链 → 单次编码输出
    └── StorageBackend 抽象（当前本地文件，未来可换 COS）
```

## 快速开始

### 前置条件

- Python 3.11+
- 微信开发者工具（用来运行小程序部分）
- Node.js（安装 miniprogram-api-typings 等）

### 启动后端

```bash
cd server
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

API 文档：打开 http://localhost:8000/docs

### 启动小程序

1. 打开微信开发者工具
2. 导入项目，选择 `miniprogram/` 目录
3. 在 `project.config.json` 中填入你的 AppID
4. 确保 `app.ts` 中 `apiBaseUrl` 指向 `http://localhost:8000/api/v1`
5. 在开发者工具中"不校验合法域名"

### 运行测试

```bash
cd server
pip install -r requirements-dev.txt
pytest tests/ -v
```

## 核心不变式

1. **原图永不被修改** — 后端只用 `Image.open()` 读，绝不 `.save()` 到原路径
2. **小程序不重编码** — `wx.chooseImage` 取原文件，不走 Canvas
3. **SHA256 服务端计算** — 客户端不可篡改
4. **密钥只在 .env** — 无硬编码默认值
5. **坐标归一化 0-1** — 所有操作与图片分辨率解耦
6. **单次编码** — 渲染引擎只在最终输出时调用一次 `.save()`

## 目录结构

```
miniprogram/     — 微信小程序（页面、组件、API 层、类型定义）
server/          — FastAPI 后端
  app/
    api/         — 路由：projects、uploads、versions
    domain/      — 领域逻辑：storage、image_meta、render
    models/      — 数据模型（SQLAlchemy ORM）
    schemas/     — Pydantic 数据校验（含 operation 判别联合类型）
    config.py    — 配置（从 .env 读取）
    database.py  — SQLite + SQLAlchemy
    main.py      — FastAPI 应用入口
  tests/         — pytest 测试套件（含 10 棒画质回归测试）
  data/           — 运行时数据（SQLite、本地存储）
docs/            — 详细文档
```

## Sprint 0 验收

运行 `pytest tests/ -v`，29 个测试全部通过，其中 `test_10_step_chain_preserves_original` 验证了：

1. 上传原图，记录 SHA256
2. 连续提交 10 个版本（文字/旋转/裁剪混排）
3. 每棒完成后原图 SHA256 不变
4. 最终导出 PNG 为有效图片
5. `encoding_count == 1`（仅一次编码）
