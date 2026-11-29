"""Pydantic domain models and Core Compute contract schemas (FR-01 & FR-04)."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class BrickSpec(BaseModel):
    """A rectangular STUD_LOCK brick type in user inventory (ADR-002)."""

    w: int = Field(..., ge=1, description="Width in studs")
    d: int = Field(..., ge=1, description="Depth in studs")
    h: int = Field(1, ge=1, description="Height in layer units")
    color: str = Field(..., min_length=1, description="Color identifier")
    qty: int = Field(..., ge=0, description="Available quantity")


class StudBudget(BaseModel):
    """Calculated stud capacity and 65% AI/voxel target budget (FR-01)."""

    total_studs: int = Field(..., ge=0)
    max_voxel_budget: int = Field(..., ge=0)


class VoxelBox(BaseModel):
    """Axis-aligned 3D bounding box of target voxels."""

    x: int = Field(..., ge=0)
    y: int = Field(..., ge=0)
    z: int = Field(..., ge=0)
    w: int = Field(..., ge=1)
    d: int = Field(..., ge=1)
    h: int = Field(..., ge=1)
    color: str = Field(..., min_length=1)


class SolveOptions(BaseModel):
    """Deterministic solver configuration."""

    strict_interlocking: bool = True
    min_support_ratio: float = Field(0.5, ge=0.0, le=1.0)
    layer_timeout_ms: int = Field(2000, ge=50, le=30000)


class SolveRequest(BaseModel):
    """Core Compute input contract (PRD Section 4b)."""

    workspace_id: str = Field(..., min_length=1)
    inventory: list[BrickSpec]
    voxel_boxes: list[VoxelBox]
    options: SolveOptions = Field(default_factory=SolveOptions)


class PlacedBrick(BaseModel):
    """A single brick placed by the deterministic solver."""

    id: str
    x: int = Field(..., ge=0)
    y: int = Field(..., ge=0)
    z: int = Field(..., ge=0)
    w: int = Field(..., ge=1)
    d: int = Field(..., ge=1)
    h: int = Field(..., ge=1)
    rot: Literal[0, 90] = 0
    color: str


class PhysicsReport(BaseModel):
    """Structural and BOM verification summary (FR-04)."""

    overlaps: int = Field(..., ge=0)
    bom_compliant: bool
    connected_components: int = Field(..., ge=0)
    min_support_ratio: float = Field(..., ge=0.0, le=1.0)


class SolveMetrics(BaseModel):
    """Execution timing and layer count."""

    solve_ms: int = Field(..., ge=0)
    layers: int = Field(..., ge=0)


class SolveResult(BaseModel):
    """Core Compute output contract (PRD Section 4b)."""

    status: Literal["SOLVED", "UNSAT_RETRY", "FAILED"]
    placed_bricks: list[PlacedBrick] = Field(default_factory=list)
    physics_report: PhysicsReport | None = None
    metrics: SolveMetrics
    repair_hint: str | None = None
