"""Shared 3D voxel and brick footprint geometry helpers (DRY)."""

from __future__ import annotations

from typing import Literal

from .models import VoxelBox

Coord3D = tuple[int, int, int]
Coord2D = tuple[int, int]


def oriented_dims(w: int, d: int, rot: Literal[0, 90]) -> tuple[int, int]:
    """Return (dx, dy) footprint dimensions after 0 or 90 degree Z-rotation."""
    return (w, d) if rot == 0 else (d, w)


def brick_xy_footprint(
    x: int,
    y: int,
    w: int,
    d: int,
    rot: Literal[0, 90],
) -> set[Coord2D]:
    """Return the set of (x, y) stud coordinates covered by a brick."""
    dx, dy = oriented_dims(w, d, rot)
    return {(x + ix, y + iy) for ix in range(dx) for iy in range(dy)}


def brick_cells(
    x: int,
    y: int,
    z: int,
    w: int,
    d: int,
    h: int,
    rot: Literal[0, 90],
) -> list[Coord3D]:
    """Return all 3D (x, y, z) unit cells occupied by a brick."""
    footprint = brick_xy_footprint(x, y, w, d, rot)
    return [(cx, cy, z + iz) for iz in range(h) for (cx, cy) in footprint]


def expand_voxel_boxes(voxel_boxes: list[VoxelBox]) -> dict[Coord3D, str]:
    """Expand bounding boxes into a deterministic (x, y, z) -> color map."""
    grid: dict[Coord3D, str] = {}
    for box in voxel_boxes:
        for iz in range(box.h):
            for iy in range(box.y, box.y + box.d):
                for ix in range(box.x, box.x + box.w):
                    grid[(ix, iy, box.z + iz)] = box.color
    return grid
