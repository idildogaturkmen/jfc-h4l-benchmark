# Exploration Phase Plan

**Goal**: Create `outputs/EXPLORATION.md` containing:
1. **Schema inventory** – tree name, branches (name & dtype), entry count, cross‑section, luminosity for each ROOT file.
2. **Data‑quality assessment** – NaN/Inf, empty branches, unexpected flag values.
3. **Variable survey** – distributions of candidate discriminants (4l mass, dilepton masses, lepton pT, ΔR, etc.) with a simple separation metric (S/√B) and ranking.
4. **Baseline yields** – event counts after a minimal pre‑selection (four isolated leptons) normalized to 10 fb⁻¹.
5. **PDF toolchain smoke test** – generate a tiny markdown note and run `pixi run build-pdf` to ensure the LaTeX pipeline works.

---

## Files to read
- `prompt.md` – physics requirements and sample list.
- `methodology/01-core.md` – numeric‑constant citation policy.
- `methodology/02-phases.md` – phase definitions.
- `methodology/03-review.md` – self‑review checklist.
- `methodology/04-output.md` – spec for `EXPLORATION.md`.
- `phase2_exploration/CLAUDE.md` – phase‑specific constraints.
- All ROOT ntuple files in `data/` (produced by `h4l_ntuplize.py`).

---

## Implementation steps
1. **Create script** `phase2_exploration/src/exploration.py`.
   - Initialise `logging` and `rich.console` for progress.
   - Set `mplhep` CMS style; `figsize=(10,10)`.
2. **Cross‑section table**: hard‑code a dict mapping file name → cross‑section (pb) extracted from `prompt.md`; include citation URLs for each value.
3. **Schema collector** (`collect_schema`):
   - Loop over ROOT files with `uproot.iterate`.
   - Record tree name (`Events`), branch names & NumPy dtypes, number of entries, cross‑section, and luminosity (10 fb⁻¹).
   - Store in a list of dictionaries; later render as a markdown table.
4. **Data‑quality checks** (`check_quality`):
   - For each numeric branch compute fractions of NaN, Inf, and zero‑length entries.
   - Flag branches with >1 % NaN/Inf or completely empty.
5. **Pre‑selection** (`preselect`):
   - Require exactly four leptons (electron or muon) with `pt > 5 GeV` and loose isolation flag `isolation < 0.4` (branches assumed to exist).
   - Return masked arrays for further studies.
6. **Variable survey** (`survey_variables`):
   - Define a list of candidate observables: `m4l`, `m12`, `m34`, `pt_lead`, `pt_sublead`, `ΔR_ll`, etc.
   - For each, fill histograms for data and each MC using `hist`.
   - Compute simple separation metric `S/√B` where `S` and `B` are integrals in a signal window (e.g. 115–135 GeV for `m4l`).
   - Produce ranking table.
7. **Baseline yields** (`compute_yields`):
   - Apply pre‑selection, weight events by per‑event weight (`genWeight * xs / total_xs * luminosity`).
   - Sum weighted counts for data and each MC; store in a markdown table.
8. **Figures**:
   - Save histograms of `m4l` (data vs stacked MC) and a few top‑ranked variables as PDF+PNG in `outputs/figures/`.
   - Run `pixi run lint-plots` after generation.
9. **PDF smoke test**:
   - Write a minimal `stub.md` in the phase root, run `pixi run build-pdf`, verify success, then delete `stub.*` files.
10. **Write artifact** `outputs/EXPLORATION.md` using `pandoc`‑compatible markdown, inserting tables and figure references.
11. **Update experiment log** – append a short entry with timestamp, actions performed, and any anomalies.
12. **Commit** – use conventional commit `feat(phase2): exploration schema, survey & yields`.

---

## Outputs
- `phase2_exploration/src/exploration.py`
- `phase2_exploration/outputs/EXPLORATION.md`
- Figures under `phase2_exploration/outputs/figures/`
- Updated `experiment_log.md`

All scripts will be executed via `pixi run py phase2_exploration/src/exploration.py`.
