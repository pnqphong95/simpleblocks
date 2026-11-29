"""Thin FastAPI entry point delegating to simpleblocks-engine (ADR-005).

Contains zero core solver or physics logic.
"""

from __future__ import annotations

import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from simpleblocks_engine import (
    BrickSpec,
    SolveOptions,
    SolveRequest,
    SolveResult,
    StudBudget,
    VoxelBox,
    compute_stud_budget,
    solve_voxel_to_bricks,
)

app = FastAPI(title="Simple Blocks API", version="0.1.0")

# In-memory P0 workspace store (replaced by PostgreSQL in production).
_WORKSPACES: dict[str, list[BrickSpec]] = {}


class CreateWorkspaceRequest(BaseModel):
    inventory: list[BrickSpec]


class CreateWorkspaceResponse(BaseModel):
    workspace_id: str
    budget: StudBudget


class GenerateBlueprintRequest(BaseModel):
    workspace_id: str = Field(..., min_length=1)
    voxel_boxes: list[VoxelBox]
    inventory: list[BrickSpec] | None = None
    options: SolveOptions = Field(default_factory=SolveOptions)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check."""
    return {"status": "ok"}


@app.post("/api/v1/workspaces", response_model=CreateWorkspaceResponse)
def create_workspace(payload: CreateWorkspaceRequest) -> CreateWorkspaceResponse:
    """Create a brick inventory workspace and return its Stud Budget (FR-01)."""
    workspace_id = f"ws_{uuid.uuid4().hex[:8]}"
    _WORKSPACES[workspace_id] = payload.inventory
    budget = compute_stud_budget(payload.inventory)
    return CreateWorkspaceResponse(workspace_id=workspace_id, budget=budget)


@app.post("/api/v1/blueprints/generate", response_model=SolveResult)
def generate_blueprint(payload: GenerateBlueprintRequest) -> SolveResult:
    """Delegate deterministic tiling and physics check to simpleblocks-engine (FR-04)."""
    inventory = payload.inventory
    if inventory is None:
        inventory = _WORKSPACES.get(payload.workspace_id)
        if inventory is None:
            raise HTTPException(
                status_code=404,
                detail=f"Workspace '{payload.workspace_id}' not found and no inline inventory provided.",
            )

    request = SolveRequest(
        workspace_id=payload.workspace_id,
        inventory=inventory,
        voxel_boxes=payload.voxel_boxes,
        options=payload.options,
    )
    return solve_voxel_to_bricks(request)
