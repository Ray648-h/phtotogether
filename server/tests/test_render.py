from tests.conftest import create_project_with_image


def _latest_version_id(client, project_id: str):
    r = client.get(f"/api/v1/projects/{project_id}")
    assert r.status_code == 200
    versions = r.json()["versions"]
    if not versions:
        return None
    return versions[-1]["id"]


def test_text_operation(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [
                {
                    "type": "text",
                    "text": "Hello World",
                    "x": 0.5,
                    "y": 0.5,
                    "font_size_ratio": 0.05,
                    "color": "#FF0000",
                }
            ],
            "note": "add text",
        },
    )
    assert r.status_code == 201
    v = r.json()
    assert v["seq"] == 1
    assert v["note"] == "add text"
    assert v["status"] == "ready"
    assert v["preview_url"] is not None


def test_rotate_operation(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [{"type": "rotate", "angle": 90}],
        },
    )
    assert r.status_code == 201
    v = r.json()
    assert v["status"] == "ready"


def test_crop_operation(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [
                {
                    "type": "crop",
                    "crop_left_ratio": 0.0,
                    "crop_top_ratio": 0.0,
                    "crop_right_ratio": 0.5,
                    "crop_bottom_ratio": 0.5,
                }
            ],
        },
    )
    assert r.status_code == 201


def test_multiple_operations_in_one_version(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [
                {
                    "type": "text",
                    "text": "Step 1",
                    "x": 0.2,
                    "y": 0.3,
                    "font_size_ratio": 0.04,
                    "color": "#00FF00",
                },
                {
                    "type": "text",
                    "text": "Step 2",
                    "x": 0.5,
                    "y": 0.6,
                    "font_size_ratio": 0.04,
                    "color": "#0000FF",
                },
            ],
        },
    )
    assert r.status_code == 201


def test_invalid_operation_type(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={"baseVersionId": None, "operations": [{"type": "invalid_type"}]},
    )
    assert r.status_code == 422


def test_empty_operations_rejected(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={"baseVersionId": None, "operations": []},
    )
    assert r.status_code == 422


def test_version_requires_upload(client):
    r = client.post("/api/v1/projects", json={"title": "No Upload"})
    pid = r.json()["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [{"type": "text", "text": "Hi", "x": 0.5, "y": 0.5}],
        },
    )
    assert r.status_code == 400


def test_export_png(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [
                {
                    "type": "text",
                    "text": "Export Test",
                    "x": 0.5,
                    "y": 0.5,
                    "font_size_ratio": 0.05,
                    "color": "#FF0000",
                }
            ],
        },
    )

    r = client.post(
        f"/api/v1/projects/{pid}/exports",
        json={"format": "PNG"},
    )
    assert r.status_code == 200
    export = r.json()
    assert export["encoding_count"] == 1
    assert export["format"] == "PNG"
    assert export["operation_count"] == 1
    assert len(export["original_sha256"]) == 64
    assert export["width"] > 0
    assert export["height"] > 0
    assert export["size_bytes"] > 0
    assert "download_url" in export


def test_export_jpeg(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [{"type": "rotate", "angle": 10}],
        },
    )

    r = client.post(
        f"/api/v1/projects/{pid}/exports",
        json={"format": "JPEG"},
    )
    assert r.status_code == 200
    export = r.json()
    assert export["encoding_count"] == 1
    assert export["format"] == "JPEG"


def test_version_rejects_stale_base_version(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [{"type": "rotate", "angle": 5}],
        },
    )
    assert r.status_code == 201
    latest_version_id = r.json()["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [{"type": "rotate", "angle": 10}],
        },
    )
    assert r.status_code == 409
    assert r.json()["detail"]["expectedBaseVersionId"] == latest_version_id


def test_version_accepts_current_base_version(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [{"type": "rotate", "angle": 5}],
        },
    )
    assert r.status_code == 201

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": _latest_version_id(client, pid),
            "operations": [{"type": "rotate", "angle": 10}],
        },
    )
    assert r.status_code == 201
