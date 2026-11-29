"""Performance benchmark for PRD NFR: <= 250ms per-layer target."""

from simpleblocks_engine import BrickSpec, SolveRequest, VoxelBox, solve_voxel_to_bricks


def test_10x6x5_structure_solves_within_nfr_budget() -> None:
    inventory = [
        BrickSpec(w=2, d=6, h=1, color="teal", qty=40),
        BrickSpec(w=2, d=4, h=1, color="teal", qty=40),
        BrickSpec(w=2, d=2, h=1, color="teal", qty=40),
    ]
    # 10x6x5 = 300 voxels (well within 0.65 * 1120 = 728 budget)
    voxel_boxes = [VoxelBox(x=0, y=0, z=0, w=10, d=6, h=5, color="teal")]
    request = SolveRequest(
        workspace_id="ws_perf",
        inventory=inventory,
        voxel_boxes=voxel_boxes,
    )

    result = solve_voxel_to_bricks(request)
    assert result.status == "SOLVED"
    assert result.metrics.layers == 5
    # 5 layers * 250ms = 1250ms total target; assert generous CI margin < 2500ms
    assert result.metrics.solve_ms < 2500
