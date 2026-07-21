from tests.conftest import create_project_with_image


def test_confirm_nonexistent_object_key(client):
    r = client.post("/api/v1/projects", json={"title": "T"})
    pid = r.json()["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/uploads/confirm",
        json={"object_key": "originals/nonexistent.jpg"},
    )
    assert r.status_code == 400


def test_version_for_nonexistent_project(client):
    r = client.post(
        "/api/v1/projects/nonexistent/versions",
        json={
            "baseVersionId": None,
            "operations": [
                {"type": "text", "text": "Hi", "x": 0.5, "y": 0.5}
            ],
        },
    )
    assert r.status_code == 404


def test_export_for_nonexistent_project(client):
    r = client.post(
        "/api/v1/projects/nonexistent/exports",
        json={"format": "PNG"},
    )
    assert r.status_code == 404


def test_export_invalid_format(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/exports",
        json={"format": "GIF"},
    )
    assert r.status_code == 422


def test_export_without_versions(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/exports",
        json={"format": "PNG"},
    )
    assert r.status_code == 200
    export = r.json()
    assert export["encoding_count"] == 1


def test_oversized_operation_text(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [
                {"type": "text", "text": "X" * 501, "x": 0.5, "y": 0.5}
            ],
        },
    )
    assert r.status_code == 422


def test_crop_rejects_invalid_bounds(client, sample_image):
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    r = client.post(
        f"/api/v1/projects/{pid}/versions",
        json={
            "baseVersionId": None,
            "operations": [
                {
                    "type": "crop",
                    "crop_left_ratio": 0.8,
                    "crop_right_ratio": 0.2,
                }
            ],
        },
    )
    assert r.status_code == 422
