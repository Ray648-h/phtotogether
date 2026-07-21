import hashlib
from io import BytesIO

from PIL import Image
from tests.conftest import create_project_with_image


def test_10_step_chain_preserves_original(client, sample_image):
    """Sprint 0 acceptance test: 10-operation relay chain.

    Validates three claims:
    1. Original image SHA256 never changes
    2. Only one encoding (the final export)
    3. Output is a valid, non-blank image
    """
    # 1. Create project with uploaded original
    project = create_project_with_image(client, sample_image)
    pid = project["id"]
    original_sha256 = project["original_asset"]["sha256"]
    original_size = (project["original_asset"]["width"], project["original_asset"]["height"])
    assert len(original_sha256) == 64

    # 2. Build 10 operations — one per "stick" (version)
    operations_sequence = [
        {"type": "text", "text": "Step 1", "x": 0.1, "y": 0.1, "font_size_ratio": 0.03, "color": "#FF0000"},
        {"type": "text", "text": "Step 2", "x": 0.3, "y": 0.2, "font_size_ratio": 0.04, "color": "#00FF00"},
        {"type": "text", "text": "Step 3", "x": 0.5, "y": 0.3, "font_size_ratio": 0.035, "color": "#0000FF"},
        {"type": "rotate", "angle": 5},
        {"type": "crop", "crop_bottom_ratio": 0.95, "crop_right_ratio": 0.95},
        {"type": "text", "text": "Step 6", "x": 0.2, "y": 0.5, "font_size_ratio": 0.05, "color": "#FF00FF"},
        {"type": "text", "text": "Step 7", "x": 0.4, "y": 0.6, "font_size_ratio": 0.03, "color": "#FFFF00"},
        {"type": "rotate", "angle": -3},
        {"type": "text", "text": "Step 9", "x": 0.15, "y": 0.8, "font_size_ratio": 0.06, "color": "#00FFFF"},
        {"type": "text", "text": "Final!", "x": 0.5, "y": 0.9, "font_size_ratio": 0.08, "color": "#FFFFFF"},
    ]

    # 3. Submit each as a version
    base_version_id = None
    for i, op in enumerate(operations_sequence):
        r = client.post(
            f"/api/v1/projects/{pid}/versions",
            json={
                "baseVersionId": base_version_id,
                "operations": [op],
                "note": f"Step {i+1}",
            },
        )
        assert r.status_code == 201, f"Version {i+1} failed: {r.text}"
        v = r.json()
        assert v["status"] == "ready", f"Version {i+1} not ready: {v['status']}"
        base_version_id = v["id"]

        # CRITICAL CHECK: original SHA256 unchanged after each version
        r = client.get(f"/api/v1/projects/{pid}")
        current_sha = r.json()["original_asset"]["sha256"]
        assert current_sha == original_sha256, (
            f"Original hash changed after step {i+1}! "
            f"Expected {original_sha256[:16]}..., got {current_sha[:16]}..."
        )

    # 4. Verify version count
    r = client.get(f"/api/v1/projects/{pid}/versions")
    versions = r.json()
    assert len(versions) == 10

    # 5. Export as PNG (lossless, single encoding)
    r = client.post(
        f"/api/v1/projects/{pid}/exports",
        json={"format": "PNG"},
    )
    assert r.status_code == 200
    export = r.json()
    assert export["encoding_count"] == 1, f"Expected 1 encoding, got {export['encoding_count']}"
    assert export["operation_count"] == 10
    assert export["original_sha256"] == original_sha256

    # 6. Verify output is valid and non-blank
    r = client.get(export["download_url"])
    assert r.status_code == 200
    output_img = Image.open(BytesIO(r.content))
    assert output_img.format == "PNG"
    assert output_img.width > 0
    assert output_img.height > 0
    # Verify not blank (all pixels are not the same)
    extrema = output_img.convert("RGB").getextrema()
    all_same = all(e[0] == e[1] for e in extrema)
    assert not all_same, "Output image is blank (all pixels same color)"

    # 7. FINAL CHECK: original is STILL intact after export
    r = client.get(f"/api/v1/projects/{pid}")
    final_sha = r.json()["original_asset"]["sha256"]
    assert final_sha == original_sha256, (
        f"Original hash changed after export! "
        f"Expected {original_sha256[:16]}..., got {final_sha[:16]}..."
    )


def test_original_file_never_modified_on_disk(client, sample_image):
    """Verify the original file bytes are identical before/after rendering."""
    original_bytes = sample_image.read_bytes()
    original_hash = hashlib.sha256(original_bytes).hexdigest()

    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    # Submit 3 versions with operations
    base_version_id = None
    for i in range(3):
        r = client.post(
            f"/api/v1/projects/{pid}/versions",
            json={
                "baseVersionId": base_version_id,
                "operations": [
                    {
                        "type": "text",
                        "text": f"Layer {i+1}",
                        "x": 0.3,
                        "y": 0.4,
                        "font_size_ratio": 0.04,
                        "color": "#FF0000",
                    }
                ],
            },
        )
        assert r.status_code == 201
        base_version_id = r.json()["id"]

    # Export
    client.post(f"/api/v1/projects/{pid}/exports", json={"format": "PNG"})

    # Verify original file bytes on disk are unchanged
    current_bytes = sample_image.read_bytes()
    current_hash = hashlib.sha256(current_bytes).hexdigest()
    assert current_hash == original_hash, "Original file was modified on disk!"


def test_all_operations_in_chain(client, sample_image):
    """Test a chain using every operation type."""
    project = create_project_with_image(client, sample_image)
    pid = project["id"]

    ops_list = [
        {"type": "text", "text": "Hello", "x": 0.1, "y": 0.1, "font_size_ratio": 0.03, "color": "#FF0000"},
        {"type": "rotate", "angle": 10},
        {"type": "text", "text": "World", "x": 0.3, "y": 0.3, "font_size_ratio": 0.04, "color": "#00FF00"},
        {"type": "crop", "crop_bottom_ratio": 0.9, "crop_right_ratio": 0.9},
        {"type": "rotate", "angle": -5},
    ]

    base_version_id = None
    for i, op in enumerate(ops_list):
        r = client.post(
            f"/api/v1/projects/{pid}/versions",
            json={
                "baseVersionId": base_version_id,
                "operations": [op],
                "note": f"Op {i+1}",
            },
        )
        assert r.status_code == 201
        base_version_id = r.json()["id"]

    r = client.post(f"/api/v1/projects/{pid}/exports", json={"format": "PNG"})
    assert r.status_code == 200
    export = r.json()
    assert export["encoding_count"] == 1
    assert export["width"] > 0

    # Verify the output can be opened
    r = client.get(export["download_url"])
    output = Image.open(BytesIO(r.content))
    assert output.format == "PNG"
