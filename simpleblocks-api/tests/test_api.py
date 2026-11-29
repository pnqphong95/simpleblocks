"""Integration tests for thin FastAPI entry point (simpleblocks-api)."""

from fastapi.testclient import TestClient

from simpleblocks_api import app

client = TestClient(app)


def test_health_endpoint() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_workspace_and_generate_blueprint_flow() -> None:
    ws_resp = client.post(
        "/api/v1/workspaces",
        json={
            "inventory": [
                {"w": 2, "d": 4, "h": 1, "color": "navy", "qty": 10},
                {"w": 2, "d": 2, "h": 1, "color": "navy", "qty": 10},
            ]
        },
    )
    assert ws_resp.status_code == 200
    ws_data = ws_resp.json()
    assert ws_data["budget"]["total_studs"] == 120
    assert ws_data["budget"]["max_voxel_budget"] == 78

    gen_resp = client.post(
        "/api/v1/blueprints/generate",
        json={
            "workspace_id": ws_data["workspace_id"],
            "voxel_boxes": [
                {"x": 0, "y": 0, "z": 0, "w": 4, "d": 2, "h": 2, "color": "navy"}
            ],
        },
    )
    assert gen_resp.status_code == 200
    result = gen_resp.json()
    assert result["status"] == "SOLVED"
    assert result["physics_report"]["connected_components"] == 1
    assert result["physics_report"]["overlaps"] == 0
    assert result["physics_report"]["bom_compliant"] is True


def test_missing_workspace_returns_404() -> None:
    resp = client.post(
        "/api/v1/blueprints/generate",
        json={
            "workspace_id": "ws_does_not_exist",
            "voxel_boxes": [
                {"x": 0, "y": 0, "z": 0, "w": 2, "d": 2, "h": 1, "color": "navy"}
            ],
        },
    )
    assert resp.status_code == 404
