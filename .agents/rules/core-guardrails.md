---
trigger: always_on
description: Core repository guardrails for public code and private .specs submodule hygiene.
---

# Core Guardrails

- **Protect Private Specs:** Never copy, summarize, or inline content from `.specs/` into public source files, docstrings, `simpleblocks-doc/`, commit messages, or PR descriptions.
- **Submodule Pointer Discipline:** Do not stage or commit `.specs` submodule SHA changes in feature/bugfix commits unless explicitly asked.
- **Local Scratch:** Put any temporary agent notes or scratch files under `.agents/.local/` (gitignored).
