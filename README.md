# Simple Blocks

> **Play Beyond the Box** — Turn any mixed bin of studded bricks into real, sturdy creations you can actually build together.

## Repository Structure

| Directory | Description |
| :--- | :--- |
| `simpleblocks-engine/` | Brand-agnostic `STUD_LOCK` deterministic CP-SAT tiler and physics verifier (`ortools`, `networkx`, `pydantic`). |
| `simpleblocks-api/` | Thin FastAPI HTTP entry point delegating to `simpleblocks-engine`. |
| `simpleblocks-doc/` | Static product & documentation site (deployed to GitHub Pages). |

## Requirements

- Python `>= 3.11`

## Local Development

Install packages in editable mode inside your virtual environment:

```bash
pip install -e ./simpleblocks-engine[dev]
pip install -e ./simpleblocks-api[dev]
```

Run tests:

```bash
pytest simpleblocks-engine/tests
pytest simpleblocks-api/tests
```

## Documentation Site

The static site in `simpleblocks-doc/` is configured to deploy to GitHub Pages via `.github/workflows/pages.yml` on pushes to `master`.
