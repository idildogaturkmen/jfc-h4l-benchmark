---
name: phase3-recovery-audit
description: Record that RECOVERY_AUDIT.md was created documenting failures of Phase 3 recovery
metadata:
  type: project
---

**Why:** The user requested an audit of the Phase 3 recovery experiment after discovering incorrect normalization and cut‑flow calculations. The audit was written to `repair_phase3/RECOVERY_AUDIT.md`.

**How to apply:** This memory serves as a reminder that the Phase 3 recovery artifacts (`RECOVERY_SUMMARY.md`, `weighted_cutflow.txt`, histograms) are not trustworthy and should not be used for downstream analysis. Any future work must first address the per‑sample normalization issue before proceeding.

[[phase3-recovery-audit]]
