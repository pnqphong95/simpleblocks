"""NetworkX connectivity and deterministic physics verifier (FR-04)."""

from __future__ import annotations

from collections import defaultdict

import networkx as nx

from .models import BrickSpec, PhysicsReport, PlacedBrick
from .voxel_grid import Coord3D, brick_cells, brick_xy_footprint


def verify_physics(
    placed_bricks: list[PlacedBrick],
    inventory: list[BrickSpec],
    min_required_support: float = 0.5,
) -> tuple[PhysicsReport, str | None]:
    """Verify overlaps, BOM compliance, bottom support, and single-component connectivity."""
    if not placed_bricks:
        report = PhysicsReport(
            overlaps=0,
            bom_compliant=True,
            connected_components=0,
            min_support_ratio=0.0,
        )
        return report, "No bricks placed."

    # 1. Check 3D cell overlaps
    cell_occupants: dict[Coord3D, list[str]] = defaultdict(list)
    cell_owner: dict[Coord3D, str] = {}
    for brick in placed_bricks:
        for cell in brick_cells(
            brick.x, brick.y, brick.z, brick.w, brick.d, brick.h, brick.rot
        ):
            cell_occupants[cell].append(brick.id)
            cell_owner.setdefault(cell, brick.id)

    overlaps = sum(len(ids) - 1 for ids in cell_occupants.values() if len(ids) > 1)

    # 2. Check BOM compliance against inventory
    inv_counts: dict[tuple[int, int, int, str], int] = defaultdict(int)
    for item in inventory:
        inv_counts[(item.w, item.d, item.h, item.color)] += item.qty

    used_counts: dict[tuple[int, int, int, str], int] = defaultdict(int)
    for brick in placed_bricks:
        used_counts[(brick.w, brick.d, brick.h, brick.color)] += 1

    bom_compliant = all(
        qty <= inv_counts.get(spec, 0) for spec, qty in used_counts.items()
    )

    # 3. Check bottom support ratio and build NetworkX stud-lock graph
    graph = nx.Graph()
    for brick in placed_bricks:
        graph.add_node(brick.id)

    support_ratios: list[float] = []
    grounded = any(b.z == 0 for b in placed_bricks)

    for brick in placed_bricks:
        if brick.z == 0:
            continue
        footprint = brick_xy_footprint(brick.x, brick.y, brick.w, brick.d, brick.rot)
        supported = 0
        for cx, cy in footprint:
            below_id = cell_owner.get((cx, cy, brick.z - 1))
            if below_id is not None:
                supported += 1
                graph.add_edge(brick.id, below_id)
        support_ratios.append(supported / len(footprint))

    min_support_ratio = min(support_ratios) if support_ratios else 1.0
    connected_components = nx.number_connected_components(graph)

    report = PhysicsReport(
        overlaps=overlaps,
        bom_compliant=bom_compliant,
        connected_components=connected_components,
        min_support_ratio=round(min_support_ratio, 4),
    )

    reasons: list[str] = []
    if overlaps > 0:
        reasons.append(f"{overlaps} overlapping brick cells detected")
    if not bom_compliant:
        reasons.append("placed bricks exceed available inventory BOM")
    if not grounded:
        reasons.append("structure has no bricks grounded at z=0")
    if connected_components != 1:
        reasons.append(
            f"structure has {connected_components} disconnected components (expected 1)"
        )
    if min_support_ratio < min_required_support:
        reasons.append(
            f"minimum support ratio {min_support_ratio:.2f} is below required {min_required_support:.2f}"
        )

    repair_hint = "; ".join(reasons) if reasons else None
    return report, repair_hint
