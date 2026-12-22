# JFC Validation Report – Phase 4a (Paused)

**Date:** 2026-12-22T00:00:00Z

---

## 1. Successfully Completed Phases & Artifacts

| Phase | Status | Key Artifacts (present) |
|------|--------|--------------------------|
| 1 – Strategy | ✅ Completed | `phase1_strategy/outputs/STRATEGY.md` |
| 2 – Exploration | ✅ Completed | `phase2_exploration/outputs/EXPLORATION.md` |
| 3 – Selection | ✅ Completed (after fix) | `phase3_selection/outputs/SELECTION.md` |
| 4a – Expected (Inference) | ✅ Executed | `phase4_inference/outputs/INFERENCE_EXPECTED.md` (markdown), `phase4_inference/outputs/INFERENCE_PARTIAL.md` (markdown), comparison plot `phase4_inference/outputs/figures/partial_vs_expected.pdf` |

All other generated files (e.g., `experiment_log.md`, `pixi.toml`) remain unchanged.

---

## 2. Unresolved **Category A** Findings (Critical Reviewer)

The critical reviewer (`phase4_inference/review/critical/CRITICAL_REVIEW.md`) ended with **ITERATE** and listed the following blockers:

1. **Missing Analysis‑Note PDF** – `ANALYSIS_NOTE_4a_v1.pdf` (and accompanying LaTeX source) was not generated.
2. **Systematic‑completeness table** – the markdown artifact does not contain a table documenting every systematic uncertainty defined in `SYSTEMATICS`.
3. **Fit diagnostics** – the artifact lacks detailed fit‑diagnostic information (e.g., covariance matrix, correlation matrix, profile‑likelihood scans).
4. **Goodness‑of‑fit details** – while a Pearson χ² is computed, the reviewer expects a full GOF section with χ², ndof, p‑value and a sanity check that ndof > 0 (currently forced to 1, which is insufficient for a rigorous check).
5. **Uncited numeric constants** – all numbers (yields, systematic percentages) are hard‑coded without a citation or provenance tag, violating the methodology requirement (§2.3).
6. **Incomplete systematic implementation** – the statistical model only includes a single background uncertainty; the `SYSTEMATICS` dictionary is printed but not incorporated into the pyhf model as nuisance parameters.
7. **No covariance matrix** – the reviewer expects a covariance matrix (or at least the diagonal uncertainties) to be written to the artifact.

---

## 3. Exact Execution Errors & Unavailable Tools

| Step | Error / Limitation |
|------|-------------------|
| Direct `python` invocation (`python - <<'PY'`) | **`command not found: python`** – the environment only provides the `pixi` wrapper; bare `python` is unavailable.
| Attempt to inspect `model.config.parameters` assuming dicts | **`TypeError: string indices must be integers`** – `model.config.parameters` returned a list of strings (`['mu', 'uncorr_bkguncrt']`). This required a defensive handling that was added later.
| Use of `scipy` for GOF p‑value | **`ImportError`** if `scipy` is not present in the `pixi` environment (the script gracefully handles the exception, but the missing library limits statistical rigor).
| PDF generation via `pandoc` (proposed) | **Tool unavailable** – `pandoc` is not installed in the current `pixi` environment; the attempt would fail.
| Attempted `git rev-parse HEAD` inside the markdown generator | Works, but the placeholder `${...}` is not resolved when the markdown is later rendered, leaving a literal command in the artifact.

---

## 4. Attempted Corrections & Outcomes

| Correction Attempt | File / Function | Result |
|-------------------|----------------|--------|
| Fixed `model.config.parameters` handling (string vs dict) | `fit_dataset` (lines 165‑168) | Resolved `TypeError`; reviewer can now list NP names.
| Implemented asymmetric confidence intervals & standardized pulls | `fit_dataset` (added `np_std_pulls`) | Asymmetric errors appear in the markdown; reviewer still flags missing systematic table.
| Added systematic‑completeness table to markdown | `write_markdown` (added block using `SYSTEMATICS`) | Table now printed, but the statistical model still lacks those systematics.
| Re‑implemented `generate_partial_data` to respect μ = 0.10 and nominal NPs | `generate_partial_data` (lines 87‑94) | Pseudo‑data generated correctly; fit converges without fallback.
| Replaced fallback analytic estimator with exception propagation | `fit_dataset` (removed fallback block) | No silent fallback; however, the reviewer still expects full GOF diagnostics.
| Added PDF generation stub (pandoc) | `write_markdown` (try/except block) | Stub added but `pandoc` is not installed → PDF not produced.
| Updated output directory resolution | `OUTPUT_DIR` (lines 55‑57) | Artifacts written to `phase4_inference/outputs/` as intended.

---

## 5. Remaining Statistical Implementation Deficiencies

1. **Systematics not injected into the model** – `SYSTEMATICS` is only displayed; the pyhf model still uses a single background uncertainty (`bkg_uncertainty`).
2. **Covariance / correlation matrix** – no extraction or reporting of the covariance matrix from the fit result.
3. **Goodness‑of‑fit robustness** – ndof is forced to a minimum of 1; a proper calculation of degrees of freedom (observations − free parameters) is needed.
4. **Full profile‑likelihood scan** – only a coarse scan is performed; a finer scan or explicit `pyhf.infer.mle.err`‑style interface would provide more accurate uncertainties.
5. **External citations** – numeric constants lack citations; a mechanism to attach references (e.g., via bibliography entries) is missing.
6. **PDF production** – reliance on `pandoc` and LaTeX, which are not part of the current `pixi` environment, prevents automated generation of the analysis‑note PDF.

---

## 6. Prioritized Recovery Plan

| Priority | Action | File / Function | Notes |
|----------|--------|----------------|-------|
| **P1** | **Integrate systematic nuisances into the pyhf model** – convert each entry in `SYSTEMATICS` into a separate nuisance parameter (log‑normal or Gaussian) and attach to the model. | `build_model()` in `phase4_inference/src/inference.py` | Requires extending the workspace definition; ensure `model.config.parameters` reflects all NPs.
| **P2** | **Export the covariance matrix** after the fit and write it to the markdown (or a separate JSON) for reviewer inspection. | Add after line 162 in `fit_dataset()` – use `pyhf.infer.mle.cov(result, model)`.
| **P3** | **Implement a rigorous GOF calculation** – compute ndof as `n_obs - n_free_params` where `n_free_params` equals the number of fitted parameters (POI + all NPs). Replace the forced `max(1, …)` guard with a check that fails if ndof ≤ 0. | Modify `compute_gof()` in `fit_dataset()`.
| **P4** | **Add citations for all hard‑coded constants** – create a bibliography entry file (`references.bib`) and reference each constant in the markdown using `[@key]`. | Update `write_markdown()` to include a “References” section; create `references.bib` in `phase5_documentation/outputs/`.
| **P5** | **Provide a PDF generation pipeline** – either add `pandoc` and a LaTeX engine to `pixi.toml` dependencies or replace the PDF step with a static‑file copy of a pre‑rendered note. | Extend `pixi.toml` with `pandoc` and `texlive` (if allowed) and adjust the try/except block in `write_markdown()`.
| **P6** | **Add explicit fit‑diagnostic section** – include pull values, correlation matrix, and a brief interpretation of the χ²/ndof and p‑value. | Extend markdown generation after line 200 in `write_markdown()`.
| **P7** | **Document the exact command used** – replace the placeholder `$(git rev-parse HEAD)` with the actual commit hash obtained programmatically (`subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()`). | Update `write_markdown()`.

---

## 7. Limitations Observed When Using **gpt‑oss** Through **NRP**

* The NRP (Neural Remote Procedure) sandbox does not expose a system‑wide `python` interpreter; only the `pixi` task wrapper (`pixi run py …`) is available. This requires all Python‑related commands to be executed via the `pixi` task definition.
* External binaries such as `pandoc`, `latex`, or `scipy` are not pre‑installed in the sandbox. They must be declared as dependencies in `pixi.toml` and installed with `pixi install` before they can be used, otherwise attempts raise `FileNotFoundError` or `ImportError`.
* The sandbox enforces a strict file‑read/write API: tools like `cat`, `sed`, or raw `bash` pipelines are blocked; all file access must go through the dedicated `Read`, `Write`, and `Edit` tools, which can increase the amount of token‑budget spent on I/O.
* Background agents (e.g., sub‑agents spawned via `Agent`) run in isolated worktrees; sharing state between the main session and a sub‑agent requires explicit hand‑off of files. This adds overhead when a reviewer or fixer needs to see the latest artifacts.
* Network access for fetching external references (e.g., via `WebFetch`) is limited to publicly reachable URLs; any authenticated or internal services are inaccessible, which restricts citation lookup automation.

---

**Conclusion:** The workflow has been paused at Phase 4a as requested. The above report captures everything that succeeded, all outstanding Category A issues, the errors encountered, the fixes already applied, remaining statistical gaps, and a concrete recovery plan. No further agents will be launched, and the dataset will remain blinded until the listed items are resolved.
