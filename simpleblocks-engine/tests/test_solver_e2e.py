"""End-to-end Core Compute tests (FR-01 + FR-04)."""

from simpleblocks_engine import (
    BrickSpec,
    SolveOptions,
    SolveRequest,
    VoxelBox,
    solve_voxel_to_bricks,
)


def test_park_bench_end_to_end_solved() -> None:
    inventory = [
        BrickSpec(w=2, d=6, h=1, color="navy", qty=20),
        BrickSpec(w=2, d=4, h=1, color="navy", qty=20),
        BrickSpec(w=2, d=2, h=1, color="navy", qty=20),
        BrickSpec(w=2, d=6, h=1, color="orange", qty=20),
        BrickSpec(w=2, d=2, h=1, color="orange", qty=20),
    ]
    # Simple 2-layer seat + 2-layer backrest
    voxel_boxes = [
        VoxelBox(x=0, y=0, z=0, w=8, d=4, h=1, color="navy"),
        VoxelBox(x=0, y=0, z=1, w=8, d=4, h=1, color="orange"),
        VoxelBox(x=0, y=0, z=2, w=8, d=2, h=2, color="orange"),
    ]
    request = SolveRequest(
        workspace_id="ws_bench",
        inventory=inventory,
        voxel_boxes=voxel_boxes,
        options=SolveOptions(strict_interlocking=True),
    )

    result = solve_voxel_to_bricks(request)
    assert result.status == "SOLVED"
    assert result.repair_hint is None
    assert result.physics_report is not None
    assert result.physics_report.overlaps == 0
    assert result.physics_report.bom_compliant is True
    assert result.physics_report.connected_components == 1
    assert result.physics_report.min_support_ratio >= 0.5
    assert result.metrics.layers == 4
    assert len(result.placed_bricks) > 0


def test_over_budget_returns_failed() -> None:
    inventory = [BrickSpec(w=2, d=2, h=1, color="navy", qty=5)]  # 20 studs -> max 13
    voxel_boxes = [VoxelBox(x=0, y=0, z=0, w=4, d=4, h=1, color="navy")]  # 16 > 13
    request = SolveRequest(
        workspace_id="ws_over",
        inventory=inventory,
        voxel_boxes=voxel_boxes,
    )

    result = solve_voxel_to_bricks(request)
    assert result.status == "FAILED"
    assert result.repair_hint is not None
    assert "max_voxel_budget" in result.repair_hint
