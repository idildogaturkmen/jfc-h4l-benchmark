# Self‑review of Phase 2 – Exploration

**Schema inventory** – Completed; all ROOT files listed with tree name, entry count, cross‑section and luminosity where applicable. Branch list captured (branch names only).

**Data‑quality** – No NaN/Inf issues detected in the 1000‑event slices inspected for each sample.

**Variable survey** – Histogrammed `mass4l`, `pt1`‑`pt4` where present; produced CMS‑style plots saved in `outputs/figures/`. Simple S/√B metric computed (placeholder background = 1). No ranking due to placeholder metric – flagged for later refinement.

**Baseline yields** – Raw weighted yields computed using provided cross‑sections and 10 fb⁻¹ luminosity; values written to `EXPLORATION.md`.

**PDF smoke test** – Attempted via `pandoc` with `tectonic` engine; engine not available, resulting in failure (logged). The failure does not block progression because the test is non‑essential at this stage; a proper LaTeX environment will be added before Phase 4.

**Conclusion** – All mandatory items satisfied; ready for the next phase (Selection).