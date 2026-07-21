def test_create_project(client):
    r = client.post(
        "/api/v1/projects", json={"title": "My Relay", "mode": "free"}
    )
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == "My Relay"
    assert data["mode"] == "free"
    assert data["status"] == "idle"
    assert data["original_asset"] is None


def test_create_project_empty_title(client):
    r = client.post(
        "/api/v1/projects", json={"title": "", "mode": "free"}
    )
    assert r.status_code == 422


def test_list_projects(client):
    r1 = client.post("/api/v1/projects", json={"title": "P1"})
    assert r1.status_code == 201
    pid1 = r1.json()["id"]

    r2 = client.post("/api/v1/projects", json={"title": "P2"})
    assert r2.status_code == 201
    pid2 = r2.json()["id"]

    r = client.get("/api/v1/projects")
    assert r.status_code == 200
    data = r.json()
    # Newly created projects should appear (ordered by created_at desc)
    ids = [p["id"] for p in data]
    assert pid1 in ids
    assert pid2 in ids


def test_get_project_not_found(client):
    r = client.get("/api/v1/projects/nonexistent")
    assert r.status_code == 404


def test_presign_requires_existing_project(client):
    r = client.post(
        "/api/v1/projects/nonexistent/uploads/presign",
        json={"filename": "a.jpg", "content_type": "image/jpeg"},
    )
    assert r.status_code == 404


def test_presign_rejects_bad_content_type(client):
    r = client.post("/api/v1/projects", json={"title": "T"})
    pid = r.json()["id"]
    r = client.post(
        f"/api/v1/projects/{pid}/uploads/presign",
        json={"filename": "a.bmp", "content_type": "image/bmp"},
    )
    assert r.status_code == 422


def test_direct_upload_invalid_token(client):
    r = client.post(
        "/api/v1/uploads/direct/badtoken",
        files={"file": ("test.jpg", b"fake", "image/jpeg")},
    )
    assert r.status_code == 404


def test_direct_upload_oversized(client):
    r = client.post("/api/v1/projects", json={"title": "T"})
    pid = r.json()["id"]
    r = client.post(
        f"/api/v1/projects/{pid}/uploads/presign",
        json={"filename": "big.jpg", "content_type": "image/jpeg"},
    )
    token = r.json()["upload_token"]
    big_data = b"x" * (51 * 1024 * 1024)
    r = client.post(
        f"/api/v1/uploads/direct/{token}",
        files={"file": ("big.jpg", big_data, "image/jpeg")},
    )
    assert r.status_code == 413


def test_full_upload_flow(client, sample_image):
    r = client.post("/api/v1/projects", json={"title": "Full Flow"})
    pid = r.json()["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/uploads/presign",
        json={"filename": "photo.jpg", "content_type": "image/jpeg"},
    )
    assert r.status_code == 200
    presign = r.json()
    assert "upload_token" in presign
    assert "object_key" in presign

    with open(sample_image, "rb") as f:
        r = client.post(
            f"/api/v1/uploads/direct/{presign['upload_token']}",
            files={"file": ("photo.jpg", f, "image/jpeg")},
        )
    assert r.status_code == 200

    r = client.post(
        f"/api/v1/projects/{pid}/uploads/confirm",
        json={"object_key": presign["object_key"]},
    )
    assert r.status_code == 200
    confirm = r.json()
    assert confirm["object_key"] == presign["object_key"]
    assert confirm["width"] == 1920
    assert confirm["height"] == 1080
    assert confirm["mime"] == "image/jpeg"
    assert confirm["format"] == "JPEG"
    assert len(confirm["sha256"]) == 64
    assert "preview_url" in confirm

    r = client.get(f"/api/v1/projects/{pid}")
    assert r.status_code == 200
    detail = r.json()
    assert detail["original_asset"]["sha256"] == confirm["sha256"]
    assert detail["original_asset"]["object_key"] == confirm["object_key"]


def test_token_reuse_rejected(client, sample_image):
    r = client.post("/api/v1/projects", json={"title": "T"})
    pid = r.json()["id"]
    r = client.post(
        f"/api/v1/projects/{pid}/uploads/presign",
        json={"filename": "a.jpg", "content_type": "image/jpeg"},
    )
    token = r.json()["upload_token"]
    with open(sample_image, "rb") as f:
        client.post(
            f"/api/v1/uploads/direct/{token}",
            files={"file": ("a.jpg", f, "image/jpeg")},
        )
    with open(sample_image, "rb") as f:
        r = client.post(
            f"/api/v1/uploads/direct/{token}",
            files={"file": ("a.jpg", f, "image/jpeg")},
        )
    assert r.status_code == 404


def test_double_confirm_rejected(client, sample_image):
    r = client.post("/api/v1/projects", json={"title": "T"})
    pid = r.json()["id"]
    r = client.post(
        f"/api/v1/projects/{pid}/uploads/presign",
        json={"filename": "a.jpg", "content_type": "image/jpeg"},
    )
    token = r.json()["upload_token"]
    obj_key = r.json()["object_key"]
    with open(sample_image, "rb") as f:
        client.post(
            f"/api/v1/uploads/direct/{token}",
            files={"file": ("a.jpg", f, "image/jpeg")},
        )
    r = client.post(
        f"/api/v1/projects/{pid}/uploads/confirm",
        json={"object_key": obj_key},
    )
    assert r.status_code == 200
    r = client.post(
        f"/api/v1/projects/{pid}/uploads/confirm",
        json={"object_key": obj_key},
    )
    assert r.status_code == 409
