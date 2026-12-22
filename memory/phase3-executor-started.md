---
name: phase3-executor-started
description: Record that Phase 3 executor sub‑agent has been launched to produce selection implementation and artifact.
metadata:
  type: reference
---
The orchestrator spawned the executor sub‑agent (ID a6a23a975a20081c1) to plan and implement the Selection phase, generate figures, and create `outputs/SELECTION.md`. The sub‑agent is running in the background; upon completion, a critical reviewer will be invoked again.

**Why:** This tracks progress for later reference and ensures the orchestrator can resume correctly after the sub‑agent finishes.

**How to apply:** When the executor finishes, read its output, commit the new files, and launch the Phase 3 critical reviewer.
