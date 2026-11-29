"""Core Compute orchestrator entry point (FR-01 + FR-04)."""

from __future__ import annotations

import time

from .budget import compute_stud_budget, validate_voxel_budget
from .cp_sat_tiler import tile_voxels_by_layer
from .models import SolveMetrics, SolveRequest, SolveResult
from .physics import verify_physics
from .voxel_grid import expand_voxel_boxes


def solve_voxel_to_bricks(request: SolveRequest) -> SolveResult:
    """Validate budget, tile voxel_boxes layer-by-layer with CP-SAT, and verify physics."""
    start_ns = time.perf_counter_ns()

    budget = compute_stud_budget(request.inventory)
    within_budget, voxel_count = validate_voxel_budget(request.voxel_boxes, budget)
    if not within_budget:
        elapsed_ms = int((time.perf_counter_ns() - start_ns) / 1_000_000)
        return SolveResult(
            status="FAILED",
            placed_bricks=[],
            physics_report=None,
            metrics=SolveMetrics(solve_ms=elapsed_ms, layers=0),
            repair_hint=(
                f"Target voxel count ({voxel_count}) exceeds max_voxel_budget "
                f"({budget.max_voxel_budget} = 65% of {budget.total_studs} studs)."
            ),
        )

    target_grid = expand_voxel_boxes(request.voxel_boxes)
    placed_bricks, layer_count, tile_hint = tile_voxels_by_layer(
        target_grid=target_grid,
        inventory=request.inventory,
        options=request.options,
    )

    if placed_bricks is None:
        elapsed_ms = int((time.perf_counter_ns() - start_ns) / 1_000_000)
        return SolveResult(
            status="UNSAT_RETRY",
            placed_bricks=[],
            physics_report=None,
            metrics=SolveMetrics(solve_ms=elapsed_ms, layers=layer_count),
            repair_hint=tile_hint,
        )

    report, physics_hint = verify_physics(
        placed_bricks=placed_bricks,
        inventory=request.inventory,
        min_required_support=request.options.min_support_ratio,
    )
    elapsed_ms = int((time.perf_counter_ns() - start_ns) / 1_000_000)

    if physics_hint is not None:
        return SolveResult(
            status="UNSAT_RETRY",
            placed_bricks=placed_bricks,
            physics_report=report,
            metrics=SolveMetrics(solve_ms=elapsed_ms, layers=layer_count),
            repair_hint=physics_hint,
        )

    return SolveResult(
        status="SOLVED",
        placed_bricks=placed_bricks,
        physics_report=report,
        metrics=SolveMetrics(solve_ms=elapsed_ms, layers=layer_count),
        repair_hint=None,
    )
