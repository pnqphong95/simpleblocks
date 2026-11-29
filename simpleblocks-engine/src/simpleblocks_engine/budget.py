"""Stud budget calculation and validation (FR-01)."""

from __future__ import annotations

from .models import BrickSpec, StudBudget, VoxelBox
from .voxel_grid import expand_voxel_boxes

BUDGET_UTILIZATION_CAP = 0.65


def compute_stud_budget(inventory: list[BrickSpec]) -> StudBudget:
    """Compute total stud-unit volume and the 65% max voxel budget."""
    total_studs = sum(b.w * b.d * b.h * b.qty for b in inventory)
    max_voxel_budget = int(BUDGET_UTILIZATION_CAP * total_studs)
    return StudBudget(total_studs=total_studs, max_voxel_budget=max_voxel_budget)


def validate_voxel_budget(
    voxel_boxes: list[VoxelBox],
    budget: StudBudget,
) -> tuple[bool, int]:
    """Return (is_within_budget, target_voxel_count) for the given voxel boxes."""
    voxel_count = len(expand_voxel_boxes(voxel_boxes))
    return voxel_count <= budget.max_voxel_budget, voxel_count
