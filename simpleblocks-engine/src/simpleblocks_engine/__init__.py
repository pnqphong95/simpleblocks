"""Public exports for simpleblocks-engine (P0 Core Compute)."""

from .budget import compute_stud_budget, validate_voxel_budget
from .models import (
    BrickSpec,
    PhysicsReport,
    PlacedBrick,
    SolveMetrics,
    SolveOptions,
    SolveRequest,
    SolveResult,
    StudBudget,
    VoxelBox,
)
from .physics import verify_physics
from .solver import solve_voxel_to_bricks

__all__ = [
    "BrickSpec",
    "PhysicsReport",
    "PlacedBrick",
    "SolveMetrics",
    "SolveOptions",
    "SolveRequest",
    "SolveResult",
    "StudBudget",
    "VoxelBox",
    "compute_stud_budget",
    "solve_voxel_to_bricks",
    "validate_voxel_budget",
    "verify_physics",
]
