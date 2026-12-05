---
name: verify-api
description: Run the Simple Blocks test suite, start the FastAPI server, and smoke-test workspace creation and blueprint generation.
---

# Verify Simple Blocks API

## 1. Run Tests

```bash
PYTHONPATH=simpleblocks-api/src:simpleblocks-engine/src .venv/bin/python -m pytest simpleblocks-engine/tests simpleblocks-api/tests
```

## 2. Start the API Server

```bash
PYTHONPATH=simpleblocks-api/src:simpleblocks-engine/src .venv/bin/python -m uvicorn simpleblocks_api.app:app --host 127.0.0.1 --port 8000
```

## 3. Smoke Test Endpoints

1. `GET http://127.0.0.1:8000/health` → expects `{"status": "ok"}`.
2. `POST http://127.0.0.1:8000/api/v1/workspaces` with `{"inventory": [...]}` → returns `workspace_id` and `budget`.
3. `POST http://127.0.0.1:8000/api/v1/blueprints/generate` with `workspace_id` and `voxel_boxes` → returns `SolveResult` (`status: "SOLVED"`).
