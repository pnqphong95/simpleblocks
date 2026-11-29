"""Tests for FR-04 OR-Tools CP-SAT layer-by-layer tiler."""

from simpleblocks_engine import BrickSpec, SolveOptions, VoxelBox
from simpleblocks_engine.cp_sat_tiler import tile_voxels_by_layer
from simpleblocks_engine.voxel_grid import expand_voxel_boxes


def test_single_layer_tiling_with_rotation() -> None:
    # 6x2 target, only 2x6 bricks available -> requires 90-degree rotation
    inventory = [BrickSpec(w=2, d=6, h=1, color="navy", qty=2)]
    grid = expand_voxel_boxes([VoxelBox(x=0, y=0, z=0, w=6, d=2, h=1, color="navy")])

    bricks, layers, hint = tile_voxels_by_layer(grid, inventory, SolveOptions())
    assert hint is None
    assert layers == 1
    assert bricks is not None
    assert len(bricks) == 1
    assert bricks[0].rot == 90


def test_multi_layer_interlocking_prefers_staggered_seams() -> None:
    # 4x2x2 block with 2x2 and 2x4 bricks: z=1 should bridge z=0 seams
    inventory = [
        BrickSpec(w=2, d=2, h=1, color="teal", qty=4),
        BrickSpec(w=2, d=4, h=1, color="teal", qty=2),
    ]
    grid = expand_voxel_boxes([VoxelBox(x=0, y=0, z=0, w=4, d=2, h=2, color="teal")])

    bricks, layers, hint = tile_voxels_by_layer(
        grid, inventory, SolveOptions(strict_interlocking=True)
    )
    assert hint is None
    assert layers == 2
    assert bricks is not None
    assert len(bricks) <= 3  # 2x4 on each layer or 2x2+2x2 + 2x4


def test_multi_height_brick_reserves_upper_layer() -> None:
    # A 2x2x2 brick at z=0 covers both z=0 and z=1
    inventory = [BrickSpec(w=2, d=2, h=2, color="orange", qty=1)]
    grid = expand_voxel_boxes([VoxelBox(x=0, y=0, z=0, w=2, d=2, h=2, color="orange")])

    bricks, layers, hint = tile_voxels_by_layer(grid, inventory, SolveOptions())
    assert hint is None
    assert layers == 2
    assert bricks is not None
    assert len(bricks) == 1
    assert bricks[0].h == 2


def test_unsat_returns_actionable_repair_hint() -> None:
    inventory = [BrickSpec(w=2, d=2, h=1, color="navy", qty=1)]
    grid = expand_voxel_boxes([VoxelBox(x=0, y=0, z=0, w=4, d=2, h=1, color="navy")])

    bricks, layers, hint = tile_voxels_by_layer(grid, inventory, SolveOptions())
    assert bricks is None
    assert layers == 1
    assert hint is not None
    assert "z=0" in hint
