"""Tests for FR-04 NetworkX physics and connectivity verification."""

from simpleblocks_engine import BrickSpec, PlacedBrick, verify_physics


def test_valid_interlocked_structure_passes() -> None:
    inventory = [
        BrickSpec(w=2, d=2, h=1, color="navy", qty=2),
        BrickSpec(w=2, d=4, h=1, color="navy", qty=1),
    ]
    bricks = [
        PlacedBrick(id="b1", x=0, y=0, z=0, w=2, d=2, h=1, rot=0, color="navy"),
        PlacedBrick(id="b2", x=2, y=0, z=0, w=2, d=2, h=1, rot=0, color="navy"),
        PlacedBrick(id="b3", x=0, y=0, z=1, w=2, d=4, h=1, rot=90, color="navy"),
    ]
    report, hint = verify_physics(bricks, inventory, min_required_support=0.5)
    assert hint is None
    assert report.overlaps == 0
    assert report.bom_compliant is True
    assert report.connected_components == 1
    assert report.min_support_ratio == 1.0


def test_disconnected_components_detected() -> None:
    inventory = [BrickSpec(w=2, d=2, h=1, color="navy", qty=2)]
    bricks = [
        PlacedBrick(id="b1", x=0, y=0, z=0, w=2, d=2, h=1, rot=0, color="navy"),
        PlacedBrick(id="b2", x=5, y=0, z=0, w=2, d=2, h=1, rot=0, color="navy"),
    ]
    report, hint = verify_physics(bricks, inventory)
    assert hint is not None
    assert "2 disconnected components" in hint
    assert report.connected_components == 2


def test_insufficient_support_detected() -> None:
    inventory = [
        BrickSpec(w=2, d=2, h=1, color="navy", qty=1),
        BrickSpec(w=2, d=4, h=1, color="navy", qty=1),
    ]
    # 2x4 brick at z=1 only supported by 2x1=2 studs out of 8 (25% < 50%)
    bricks = [
        PlacedBrick(id="b1", x=0, y=0, z=0, w=2, d=2, h=1, rot=0, color="navy"),
        PlacedBrick(id="b2", x=1, y=0, z=1, w=2, d=4, h=1, rot=90, color="navy"),
    ]
    report, hint = verify_physics(bricks, inventory, min_required_support=0.5)
    assert hint is not None
    assert "below required 0.50" in hint
    assert report.min_support_ratio == 0.25


def test_overlap_detected() -> None:
    inventory = [BrickSpec(w=2, d=2, h=1, color="navy", qty=2)]
    bricks = [
        PlacedBrick(id="b1", x=0, y=0, z=0, w=2, d=2, h=1, rot=0, color="navy"),
        PlacedBrick(id="b2", x=1, y=0, z=0, w=2, d=2, h=1, rot=0, color="navy"),
    ]
    report, hint = verify_physics(bricks, inventory)
    assert hint is not None
    assert report.overlaps == 2
