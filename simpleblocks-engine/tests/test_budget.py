"""Tests for FR-01 Stud Budget calculation and validation."""

from simpleblocks_engine import (
    BrickSpec,
    VoxelBox,
    compute_stud_budget,
    validate_voxel_budget,
)


def test_compute_stud_budget_65_percent() -> None:
    inventory = [
        BrickSpec(w=2, d=6, h=1, color="navy", qty=50),   # 600
        BrickSpec(w=2, d=4, h=1, color="teal", qty=50),   # 400
    ]
    budget = compute_stud_budget(inventory)
    assert budget.total_studs == 1000
    assert budget.max_voxel_budget == 650


def test_compute_stud_budget_includes_height() -> None:
    inventory = [BrickSpec(w=2, d=2, h=2, color="red", qty=10)]  # 80
    budget = compute_stud_budget(inventory)
    assert budget.total_studs == 80
    assert budget.max_voxel_budget == 52


def test_validate_voxel_budget_within_and_over_limit() -> None:
    budget = compute_stud_budget([BrickSpec(w=2, d=5, h=1, color="navy", qty=10)])  # max=65
    ok_boxes = [VoxelBox(x=0, y=0, z=0, w=5, d=5, h=2, color="navy")]  # 50 <= 65
    over_boxes = [VoxelBox(x=0, y=0, z=0, w=10, d=7, h=1, color="navy")]  # 70 > 65

    assert validate_voxel_budget(ok_boxes, budget) == (True, 50)
    assert validate_voxel_budget(over_boxes, budget) == (False, 70)
