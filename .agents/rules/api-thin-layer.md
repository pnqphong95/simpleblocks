---
trigger: model_decision
description: Engineering rules when editing simpleblocks-api (thin FastAPI HTTP layer).
---

# simpleblocks-api Rules

- `simpleblocks-api` must remain a **thin HTTP entry point** delegating all solving, budget calculation, and physics verification to `simpleblocks-engine`.
- Do not add solver, tiling, or physics logic directly inside `simpleblocks_api`.
- Verify any changes with:
  `PYTHONPATH=simpleblocks-api/src:simpleblocks-engine/src .venv/bin/python -m pytest simpleblocks-api/tests`
