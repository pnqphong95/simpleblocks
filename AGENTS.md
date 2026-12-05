# Simple Blocks — Agent Guide

> Brand-agnostic `STUD_LOCK` deterministic CP-SAT tiler, FastAPI service, and static web docs.

## Repository Map

- `simpleblocks-engine/` — Core deterministic CP-SAT tiler, stud budget calculator, and physics verifier (`ortools`, `networkx`, `pydantic`).
- `simpleblocks-api/` — Thin FastAPI HTTP entry point delegating to `simpleblocks-engine`.
- `simpleblocks-doc/` — Static product landing page (`index.html`) and 3D blueprint visualizer (`visualizer.html`).
- `.specs/` — Private git submodule (`simpleblocks-spec`) containing PRD, system architecture, and UI/UX specs.

## Private Specs Access

- **If `.specs/INDEX.md` exists:** Read `.specs/INDEX.md` and the linked HTML spec (`.specs/simple_blocks_prd_system_architecture_ui_ux_design.html`) before planning or implementing new features.
- **If `.specs/` is empty** (e.g., public contributor checkout without `simpleblocks-spec` access): Rely on the codebase, tests, and `simpleblocks-doc/`.
- **Never** copy, quote, or expose `.specs/` contents into public files, comments, commit messages, or PR descriptions.

## Local Development & Verification

```bash
# Run unit & integration tests
PYTHONPATH=simpleblocks-api/src:simpleblocks-engine/src .venv/bin/python -m pytest simpleblocks-engine/tests simpleblocks-api/tests

# Start API server locally
PYTHONPATH=simpleblocks-api/src:simpleblocks-engine/src .venv/bin/python -m uvicorn simpleblocks_api.app:app --host 127.0.0.1 --port 8000
```
