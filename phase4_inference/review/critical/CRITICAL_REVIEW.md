# Critical Review – Phase 4a (Expected) & 4b (10 % data)

## Findings

1. **Pseudo‑data generation** – The `generate_partial_data` function builds a parameter vector with `mu=0.10` and all nuisance parameters set to their nominal values (the model’s `suggested_init`). It then calls `model.expected_data(init)` and Poisson‑fluctuates the entire vector. Since the simple counting model has no auxiliary data, this matches the prescription.

2. **Auxiliary constraints** – The model has no auxiliary data (`model.config.auxdata` is empty). Therefore there are no auxiliary constraints to handle, which is consistent with the current implementation.

3. **Fit convergence** –
   - For the Asimov dataset the fit runs, but the computed chi‑square uses `ndof = n_obs - len(result)`. With a single‑bin counting model `n_obs = 1` and `len(result) = 1`, yielding `ndof = 0`. The markdown artifact shows `χ²/ndf = 0.00/-1`, which is nonsensical (negative ndof). 
   - For the 10 % pseudo‑data the fit falls back to the analytic estimator (see the warning "Fit failed … using fallback estimate.") and returns `mu_err = nan`, `chi2 = nan`, `ndof = nan`. This indicates that the likelihood fit did **not** converge as required.

4. **Nuisance‑parameter reporting** – The statistical model is built with `pyhf.simplemodels.uncorrelated_background`, which only includes the POI `mu`. No systematic nuisance parameters are present, yet the analysis note lists only `LeptonEff: 1.000` and omits the other systematics defined in `SYSTEMATICS`. The requirement that *all* systematic NPs be included and reported is not met.

5. **Goodness‑of‑fit calculation** – The chi‑square implementation assumes a non‑zero number of degrees of freedom. With `ndof ≤ 0` the resulting `χ²/ndf` and p‑value are undefined, violating the requirement for a valid GOF metric.

6. **Asimov closure** – The Asimov fit returns `μ = 1.000 ± 0.656`, which is consistent with the injected value, but because the GOF is ill‑defined the closure test cannot be considered fully validated.

7. **Confidence‑interval handling** – The code computes a *symmetric* error (`mu_err`) and reports it as `±`. The analysis note therefore lacks asymmetric errors and does not enforce the physical bound `μ ≥ 0` (the symmetric error could permit negative lower limits).

## Category A Issues (must be resolved before PASS)

- **Invalid degrees of freedom** in the GOF calculation (ndof ≤ 0) – leads to undefined chi²/ndf and p‑value.
- **Fit fallback used for 10 % pseudo‑data** – the likelihood fit did not converge; the fallback estimate provides no uncertainties.
- **Missing systematic nuisance parameters** – the model does not incorporate the systematics listed in `SYSTEMATICS`; consequently NP pulls are incomplete.
- **Incorrect reporting of uncertainties** – symmetric error is used where asymmetric errors are required, and the physical bound μ≥0 is not enforced.

## Verdict

**ITERATE** – The above Category A findings must be addressed (add systematic NPs, ensure a proper chi‑square/ndof calculation, guarantee fit convergence for the 10 % dataset, and report asymmetric uncertainties with μ constrained to be non‑negative) before the phase can be approved.
