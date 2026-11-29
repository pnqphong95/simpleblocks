"""Layer-by-layer OR-Tools CP-SAT brick tiler (ADR-003, FR-04)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Literal

from ortools.sat.python import cp_model

from .models import BrickSpec, PlacedBrick, SolveOptions
from .voxel_grid import Coord2D, Coord3D, brick_cells, brick_xy_footprint, oriented_dims

SpecKey = tuple[int, int, int, str]


@dataclass(frozen=True)
class _Candidate:
    spec_key: SpecKey
    x: int
    y: int
    z: int
    rot: Literal[0, 90]
    layer_footprint: frozenset[Coord2D]
    all_cells: tuple[Coord3D, ...]
    score: int


def _aggregate_inventory(inventory: list[BrickSpec]) -> dict[SpecKey, int]:
    counts: dict[SpecKey, int] = defaultdict(int)
    for b in inventory:
        if b.qty > 0:
            counts[(b.w, b.d, b.h, b.color)] += b.qty
    return dict(counts)


def _build_candidates_for_layer(
    z: int,
    layer_targets: dict[Coord2D, str],
    target_grid: dict[Coord3D, str],
    occupied_cells: dict[Coord3D, str],
    remaining_qty: dict[SpecKey, int],
    options: SolveOptions,
) -> list[_Candidate]:
    candidates: list[_Candidate] = []
    for spec_key, qty in remaining_qty.items():
        if qty <= 0:
            continue
        w, d, h, color = spec_key
        rotations: tuple[Literal[0, 90], ...] = (0,) if w == d else (0, 90)
        for rot in rotations:
            dx, dy = oriented_dims(w, d, rot)
            area = dx * dy
            for (x, y), target_color in layer_targets.items():
                if target_color != color:
                    continue
                cells = brick_cells(x, y, z, w, d, h, rot)
                if any(
                    target_grid.get(c) != color or c in occupied_cells
                    for c in cells
                ):
                    continue

                footprint = brick_xy_footprint(x, y, w, d, rot)
                seam_bridges = 0
                if z > 0:
                    below_ids = {
                        occupied_cells[(cx, cy, z - 1)]
                        for (cx, cy) in footprint
                        if (cx, cy, z - 1) in occupied_cells
                    }
                    support_count = sum(
                        1 for (cx, cy) in footprint if (cx, cy, z - 1) in occupied_cells
                    )
                    if support_count / area < options.min_support_ratio:
                        continue
                    seam_bridges = len(below_ids)

                # Prefer larger bricks (fewer pieces) and reward cross-seam bridging.
                interlock_bonus = (
                    50 * max(0, seam_bridges - 1)
                    if (options.strict_interlocking and z > 0)
                    else 0
                )
                score = (10 * area - 5) + interlock_bonus
                candidates.append(
                    _Candidate(
                        spec_key=spec_key,
                        x=x,
                        y=y,
                        z=z,
                        rot=rot,
                        layer_footprint=frozenset(footprint),
                        all_cells=tuple(cells),
                        score=score,
                    )
                )
    return candidates


def tile_voxels_by_layer(
    target_grid: dict[Coord3D, str],
    inventory: list[BrickSpec],
    options: SolveOptions,
) -> tuple[list[PlacedBrick] | None, int, str | None]:
    """Tile target_grid bottom-up using OR-Tools CP-SAT.

    Returns (placed_bricks, layer_count, repair_hint).
    """
    if not target_grid:
        return None, 0, "Empty voxel_boxes: at least one target voxel is required."

    remaining_qty = _aggregate_inventory(inventory)
    occupied_cells: dict[Coord3D, str] = {}
    placed_bricks: list[PlacedBrick] = []

    z_max = max(z for (_, _, z) in target_grid)
    layer_count = z_max + 1
    brick_counter = 0

    for z in range(layer_count):
        layer_targets: dict[Coord2D, str] = {
            (x, y): color
            for (x, y, cz), color in target_grid.items()
            if cz == z and (x, y, z) not in occupied_cells
        }
        if not layer_targets:
            continue

        candidates = _build_candidates_for_layer(
            z=z,
            layer_targets=layer_targets,
            target_grid=target_grid,
            occupied_cells=occupied_cells,
            remaining_qty=remaining_qty,
            options=options,
        )
        if not candidates:
            needed_colors = sorted(set(layer_targets.values()))
            return (
                None,
                layer_count,
                f"Layer z={z} has no valid brick placements for colors {needed_colors}.",
            )

        model = cp_model.CpModel()
        cand_vars = [model.NewBoolVar(f"c_{i}") for i in range(len(candidates))]

        cell_to_vars: dict[Coord2D, list[cp_model.IntVar]] = defaultdict(list)
        spec_to_vars: dict[SpecKey, list[cp_model.IntVar]] = defaultdict(list)
        for var, cand in zip(cand_vars, candidates):
            spec_to_vars[cand.spec_key].append(var)
            for cell in cand.layer_footprint:
                cell_to_vars[cell].append(var)

        for cell in layer_targets:
            vars_for_cell = cell_to_vars.get(cell, [])
            if not vars_for_cell:
                return (
                    None,
                    layer_count,
                    f"Layer z={z} cell {cell} (color={layer_targets[cell]}) cannot be covered by remaining inventory.",
                )
            model.Add(sum(vars_for_cell) == 1)

        for spec_key, vars_for_spec in spec_to_vars.items():
            model.Add(sum(vars_for_spec) <= remaining_qty[spec_key])

        model.Maximize(
            sum(var * cand.score for var, cand in zip(cand_vars, candidates))
        )

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = options.layer_timeout_ms / 1000.0
        status = solver.Solve(model)

        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            needed_colors = sorted(set(layer_targets.values()))
            return (
                None,
                layer_count,
                f"CP-SAT infeasible at layer z={z} for colors {needed_colors} (status={solver.StatusName(status)}).",
            )

        for var, cand in zip(cand_vars, candidates):
            if solver.Value(var) == 1:
                brick_counter += 1
                brick_id = f"b{brick_counter}"
                w, d, h, color = cand.spec_key
                placed_bricks.append(
                    PlacedBrick(
                        id=brick_id,
                        x=cand.x,
                        y=cand.y,
                        z=cand.z,
                        w=w,
                        d=d,
                        h=h,
                        rot=cand.rot,
                        color=color,
                    )
                )
                remaining_qty[cand.spec_key] -= 1
                for cell3d in cand.all_cells:
                    occupied_cells[cell3d] = brick_id

    return placed_bricks, layer_count, None
