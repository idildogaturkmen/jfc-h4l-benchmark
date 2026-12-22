# Phase 3 Selection Plan

**Purpose**: Define the event selection for the 4‑lepton Higgs analysis, evaluate at least two approaches (cut‑based and optional MVA), establish control regions, quantify yields and efficiencies, and outline systematic uncertainty evaluation. All steps will be documented in `outputs/SELECTION.md` and logged in `experiment_log.md`.

---

## 1. Up‑stream context
- **Physics prompt**: 4‑lepton Higgs measurement using CMS Open Data 2017 (13 TeV, 10 fb⁻¹) – see `prompt.md`.
- **Strategy decisions** (see `phase1_strategy/outputs/STRATEGY.md`):
  - Signal: H→ZZ→4ℓ (ℓ = e, μ).
  - Primary observable: 4‑lepton invariant mass `m4l`.
  - Blinding: final `m4l` distribution will be blinded for the signal region (110–140 GeV) until Phase 4b.
  - Systematic categories identified in Phase 1 will be tracked.
- **Methodology references**: `methodology/01-core.md`, `02-phases.md`, `03-review.md`, `04-output.md`, `05-practices.md`.

---

## 2. Selection Approaches
### 2.1 Cut‑based baseline (Approach A)
- **Lepton kinematics**:
  - Leading lepton `pT > 20` GeV, subleading `pT > 10` GeV.
  - All leptons `|η| < 2.5` (electrons) or `|η| < 2.4` (muons).
- **Isolation**:
  - Relative isolation `iso < 0.35` for all leptons (Loose).
- **Impact parameter**:
  - Transverse impact parameter significance `|d0/σ(d0)| < 4`.
  - Longitudinal impact parameter `|dz| < 0.1` cm.
- **Z‑candidate construction**:
  - Form all opposite‑sign, same‑flavour lepton pairs.
  - Require at least one pair with invariant mass `80 < m_ll < 100` GeV (Z‑window).
  - Second Z‑candidate: `12 < m_ll < 120` GeV.
- **Four‑lepton mass window**:
  - Pre‑selection `m4l > 70` GeV to remove low‑mass backgrounds.
- **Event‑level cuts**:
  - Exactly four selected leptons passing the above.
  - No additional jets with `pT > 30` GeV (`jet veto`) – reduces tt¯ background.

### 2.2 MVA‑based selection (Approach B) – optional if resources allow
- **Input features** (all columnar arrays from the ntuple):
  - Lepton `pT`, `η`, `iso`, `d0/σ(d0)`, `dz`.
  - Z‑candidate masses `mZ1`, `mZ2`.
  - Four‑lepton `m4l`, `pT4l`.
  - ΔR between lepton pairs.
  - Jet‑multiplicity and leading jet `pT`.
- **Training**:
  - Toolkit: `xgboost` (gradient‑boosted decision trees).
  - Signal: summed MC of all Higgs samples.
  - Background: combined MC of ZZ, Z+jets (fake‑muon), tt¯, gg→ZZ.
  - Split 70 %/30 % train‑test, fixed random seed `42`.
  - Hyper‑parameters (initial): `max_depth=4`, `learning_rate=0.1`, `n_estimators=200`.
  - Perform hyper‑parameter scan (grid) limited to ≤5 points to keep runtime < 5 min.
- **Validation**:
  - ROC curve on test set, AUC to be reported.
  - Feature importance plot.
  - Data/MC comparison of the classifier output (blinded MC‑only for data).
- **Working point**:
  - Choose BDT score cut that maximizes `S/√(S+B)` on Asimov MC.
  - Document the chosen threshold and its effect on efficiency & purity.

---

## 3. Control / Validation Regions
| Region | Definition | Purpose |
|--------|------------|---------|
| **Z‑mass sideband** | One Z candidate passes `80 < m_ll < 100` GeV, the other fails (`12 < m_ll < 80` GeV or `100 < m_ll < 120` GeV) | Validate background modeling of non‑ZZ processes.
| **Same‑sign lepton** | Require at least one lepton pair with same charge | Enriches fake‑lepton background (DY+jets) for data‑driven checks.
| **High‑mass sideband** | `m4l > 160` GeV | Probe modeling of gg→ZZ continuum.
| **Jet‑veto fail** | At least one jet `pT > 30` GeV | Cross‑check tt¯ contribution.

All control regions will use the same lepton selection as the signal region (except the defining variable) and will be compared MC vs data (unblinded) with χ²/ndf and p‑value recorded.

---

## 4. Yield & Efficiency Studies
1. **Baseline yields** after pre‑selection (lepton quality, Z‑window) for each MC sample and data.
2. **Cut‑flow tables** for both approaches (A & B) showing:
   - Number of events after each cut.
   - Cumulative efficiency per sample.
   - Signal efficiency vs background rejection.
3. **Efficiency vs cut scans** (N‑1 plots) for each individual cut to justify thresholds.
4. **MVA ROC & cut‑point efficiency** table.

All tables will be included in `outputs/SELECTION.md` and plotted (see Figure list).

---

## 5. Figures to Produce
| Fig # | Description | Output path |
|-------|-------------|-------------|
| 1 | Lepton `pT` distribution (MC vs data) – pre‑selection | `phase3_selection/outputs/figures/l1pt.pdf` |
| 2 | Lepton `η` distribution – pre‑selection | `phase3_selection/outputs/figures/l1eta.pdf` |
| 3 | Z‑candidate mass window (data vs MC) | `phase3_selection/outputs/figures/zmass.pdf` |
| 4 | Cut‑flow diagram (bars) for Approach A | `phase3_selection/outputs/figures/cutflow_A.pdf` |
| 5 | Cut‑flow diagram for Approach B (if implemented) | `phase3_selection/outputs/figures/cutflow_B.pdf` |
| 6 | ROC curve for BDT classifier + AUC label | `phase3_selection/outputs/figures/roc.pdf` |
| 7 | BDT score distribution for MC signal, MC background, and blinded data | `phase3_selection/outputs/figures/bdt_score.pdf` |
| 8 | Control‑region data/MC comparison (e.g., Z‑sideband) with χ² label | `phase3_selection/outputs/figures/cr_zsideband.pdf` |
| 9 | Yield table heatmap (signal vs backgrounds) after final selection | `phase3_selection/outputs/figures/yield_table.pdf` |

All plots will use `mplhep` style `mh.style.use("CMS")`, `figsize=(10,10)`, and will pass `pixi run lint-plots`.

---

## 6. Systematic Uncertainty Evaluation (Selection‑level)
- **Lepton efficiency**: flat 2 % normalization per lepton (from Phase 1). Apply as a systematic variation.
- **Trigger efficiency**: flat 1.5 % normalization.
- **Lepton energy/momentum scale**: vary lepton `pT` by ±1 % (electrons) / ±0.5 % (muons) and propagate to `m4l`.
- **Background normalization**: assign 10 % normalization uncertainty to DY+jets (fake‑muon) and 5 % to tt¯.
- **MVA modeling**: for Approach B, evaluate classifier‑output shape variation by training with different seeds (±1 % effect) and include as shape systematic.
- **PDF/scale**: not required at selection stage (handled in Phase 4), but note in the systematic table.

Each systematic will be documented in a table in `SELECTION.md` with the variation method and expected impact on signal efficiency.

---

## 7. Implementation Steps (to be executed after plan approval)
1. **Create source directory** `phase3_selection/src/` and add `selection.py` implementing both approaches using `uproot`, `awkward`, `numpy`.
2. **Add logging** via Python `logging` + `rich` for progress, cut‑flow counters.
3. **Write a Pixi task** `selection` in `pixi.toml` that runs `pixi run py phase3_selection/src/selection.py`.
4. **Generate figures** with a separate Pixi task `plot_selection` calling a script `plot_selection.py`.
5. **Run lint‑plots** task after each figure generation.
6. **Assemble `outputs/SELECTION.md`**:
   - Selection description (cuts, MVA details).
   - Cut‑flow tables (Markdown tables).
   - Yield numbers.
   - Systematic table.
   - Figure references using Pandoc syntax.
7. **Update `experiment_log.md`** after each milestone with conventional‑commit messages, e.g.:
   - `feat(phase3): add cut‑based selection implementation`
   - `feat(phase3): generate cut‑flow figures`
   - `perf(phase3): add MVA training script (optional)`
   - `doc(phase3): draft SELECTION.md`
8. **Commit all changes** before spawning the reviewer.

---

## 8. Review Checklist (self‑check before hand‑off)
- [ ] ≥2 selection approaches defined and compared.
- [ ] Every cut motivated by an N‑1 plot (planned).
- [ ] Cut‑flow monotonic.
- [ ] Control‑region data/MC χ²/ndf computed and > 0.1, < 3 (or remediation attempts documented).
- [ ] Systematic table complete per Phase 1 commitments.
- [ ] All figures pass `pixi run lint-plots`.
- [ ] `outputs/SELECTION.md` contains cut‑flow, yields, systematic plan, figure refs.
- [ ] `experiment_log.md` entries recorded.

---

*Prepared by the Phase 3 executor. Awaiting reviewer approval before code implementation.*