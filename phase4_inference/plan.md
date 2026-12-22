# Phase 4 Inference Plan

**Goal**: Build a binned likelihood model for the 4‑lepton Higgs measurement, perform fits on Asimov (expected) data and on a 10 % pseudo‑data subsample, and produce the required artifacts (markdown summaries, analysis notes, comparison plot).

## 1. Upstream inputs
- Physics prompt: `prompt.md`.
- Selection yields and systematic table: `outputs/SELECTION.md`.
- Phase‑1 strategy, conventions, and methodology sections (read for reference).

## 2. Statistical model
- **Channel**: single counting channel `count` representing the integrated yield after the final selection (the 4‑lepton invariant‑mass window used in the analysis).  A full shape model could be added later; the counting model satisfies the lean‑scope requirement for 4a.
- **Samples**:
  - Signal: `GluGluToHToZZ` (ggH) – treated as the parameter of interest μ.
  - Backgrounds: `VBF_HToZZ`, `ZHToZZ`, `WPHToZZ`, `WMHToZZ`, `ZZTo4L`, `GGZZ2E2Mu`, `GGZZ4E`, `GGZZ4Mu`, `DYJetsToLL`, `TTBar`.
- **Yields**: extracted from the *Weighted yields* table in `SELECTION.md` (converted to expected event counts using the integrated luminosity 10 fb⁻¹).
- **Systematics** (normalisation only, taken from the systematic‑uncertainty table in `SELECTION.md`):
  - Lepton efficiency (8 % total) → log‑normal `lnN` nuisance.
  - Trigger efficiency (1.5 %) → `lnN`.
  - Lepton energy scale (shape, ≤1 %) → approximated as a normalisation `lnN` of 1 % for the purpose of the counting model.
  - Background normalisation (10 % DY+jets, 5 % tt̄) → `lnN`.
  - Jet‑veto modelling (≤0.5 %) → `lnN` of 0.5 %.
- **Nuisance parameter encoding**: each systematic is introduced as a multiplicative factor `θ` with a Gaussian constraint (mean 0, σ = relative uncertainty). Implemented via pyhf's `normfactor` with `interpcode="lognorm"`.

## 3. Pseudo‑data generation
- **Asimov dataset**: model.expected_data(μ=1) – the exact expectation for the SM signal strength.
- **10 % subsample**: use the same expected yields, scale by 0.10, then draw a Poisson fluctuation with a fixed seed (`np.random.seed(12345)`). This mimics the blinded 10 % data used for the first unblinding step.

## 4. Fit strategy
1. Build the pyhf JSON workspace from the description above.
2. Fit the Asimov dataset (μ free, all NPs free) using `pyhf.infer.mle.fit`.
3. Record the best‑fit μ, its symmetric 68 % CI (`pyhf.infer.mle.err`), the χ²/ndf and p‑value (`pyhf.infer.utils.goodness_of_fit`).
4. Extract NP pulls: `(θ̂ – 0) / σ`.
5. Perform a closure test: verify that the fit recovers μ≈1 within uncertainties.
6. Repeat steps 2‑4 on the 10 % pseudo‑data.
7. Produce a diagnostic plot showing expected μ (point and band) vs the μ obtained from the 10 % sample, plus a pull histogram of the NPs.

## 5. Artifact generation
- **`outputs/INFERENCE_EXPECTED.md`** – model description, Asimov fit results, systematic impact table, closure test outcome.
- **`outputs/ANALYSIS_NOTE_4a_v1.md`** – full analysis note (methodology, model, systematics, fits, diagnostics, blinding statement for 4b).  PDF compiled via the standard `build-pdf` pixi task.
- **`outputs/INFERENCE_PARTIAL.md`** – summary of the 10 % fit, comparison to expectation.
- **`outputs/ANALYSIS_NOTE_4b_v1.md`** – analysis note for the partial‑data result, with the same structure as 4a but using the partial fit numbers and explicitly stating that the signal region remains blinded.
- **`outputs/figures/partial_vs_expected.pdf`** – overlay plot (expected μ band vs 10 % μ point) plus NP‑pull histogram.

## 6. Reproducibility
- Record random seeds (`np.random.seed(12345)` for the partial sample, `np.random.seed(42)` for any internal Monte‑Carlo steps).
- Log library versions (`pyhf.__version__`, `numpy.__version__`, `matplotlib.__version__`).
- All commands and environment details are captured automatically by the Pixi task `pixi run py phase4_inference/src/inference.py`.

## 7. Validation checklist (lean scope)
- [ ] Fit converges on the Asimov dataset and recovers μ=1 within 1σ.
- [ ] NP pulls are ≤ 3σ in magnitude; no pull > 5σ (Category A alarm).
- [ ] χ²/ndf < 3 and p‑value > 0.01.
- [ ] 10 % fit yields a μ consistent with expectation within statistical uncertainties (no > 3σ deviation unless justified).
- [ ] All systematic sources from `SELECTION.md` are present in the model.
- [ ] The generated markdown artifacts contain SHA‑256 checksums (computed after file creation) and are listed in `experiment_log.md`.

## 8. Execution command
```
pixi run py phase4_inference/src/inference.py
```
All artifacts will be written under `phase4_inference/outputs/`.

---
*Prepared by the executor (plan mode) for Phase 4a → 4b.*