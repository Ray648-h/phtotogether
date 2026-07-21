import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import get_db
from app.domain.storage import get_storage, LocalStorage
from app.main import app
from app.models.base import Base


def _setup_test_db():
    db_path = Path(tempfile.gettempdir()) / "phototogether_test.db"
    engine = create_engine(
        f"sqlite:///{db_path}", connect_args={"check_same_thread": False}
    )

    @event.listens_for(engine, "connect")
    def _pragma(dbapi_connection, _record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal


def _setup_test_storage():
    root = Path(tempfile.gettempdir()) / "phototogether_test_storage"
    root.mkdir(parents=True, exist_ok=True)
    return LocalStorage(root)


@pytest.fixture
def client():
    SessionLocal = _setup_test_db()
    storage = _setup_test_storage()

    def _get_db_override():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def _get_storage_override():
        return storage

    app.dependency_overrides[get_db] = _get_db_override
    app.dependency_overrides[get_storage] = _get_storage_override

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture
def sample_image(tmp_path) -> Path:
    path = tmp_path / "test_photo.jpg"
    img = Image.new("RGB", (1920, 1080), color=(30, 60, 90))
    draw = ImageDraw.Draw(img)
    for i in range(200):
        x0, y0 = i * 19 % 1920, i * 17 % 1080
        draw.rectangle(
            [x0, y0, x0 + 50, y0 + 50],
            fill=(i * 7 % 256, i * 3 % 256, i * 11 % 256),
        )
    img.save(path, format="JPEG", quality=92)
    return path


def create_project_with_image(client: TestClient, image_path: Path) -> dict:
    """Helper: create project, upload image, confirm, return project detail."""
    r = client.post(
        "/api/v1/projects", json={"title": "Test Project", "mode": "free"}
    )
    assert r.status_code == 201
    project = r.json()

    pid = project["id"]
    r = client.post(
        f"/api/v1/projects/{pid}/uploads/presign",
        json={"filename": "test.jpg", "content_type": "image/jpeg"},
    )
    assert r.status_code == 200
    presign = r.json()

    with open(image_path, "rb") as f:
        r = client.post(
            f"/api/v1/uploads/direct/{presign['upload_token']}",
            files={"file": ("test.jpg", f, "image/jpeg")},
        )
    assert r.status_code == 200

    r = client.post(
        f"/api/v1/projects/{pid}/uploads/confirm",
        json={"object_key": presign["object_key"]},
    )
    assert r.status_code == 200

    r = client.get(f"/api/v1/projects/{pid}")
    assert r.status_code == 200
    return r.json()
