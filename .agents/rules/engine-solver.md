---
trigger: model_decision
description: Engineering rules when editing simpleblocks-engine (CP-SAT tiler, voxel grid, budget, and physics verification).
---

# simpleblocks-engine Rules

- Keep `simpleblocks-engine` completely independent of FastAPI / HTTP concerns.
- Preserve deterministic CP-SAT solving and `STUD_LOCK` physics invariants (`overlaps == 0`, `bom_compliant`, `connected_components`, `min_support_ratio`).
- Enforce `max_voxel_budget` (65% of total inventory studs) before running the solver.
- Verify any changes with:
  `PYTHONPATH=simpleblocks-engine/src .venv/bin/python -m pytest simpleblocks-engine/tests`
