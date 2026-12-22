# Fixer Plan – Phase 1 Critical Review

**Goal:** Resolve all Category A findings from the independent critical review.

1. **Citations** – Replace placeholder citations in `outputs/STRATEGY.md` with real references to CMS Open Data documentation for MC samples and CMS luminosity paper. Add corresponding entries to the References section.
2. **MC Normalization** – Update `src/strategy.py` to compute event weights using `weight = sigma * L / N_gen` (L = 10 fb⁻¹ = 10000 pb⁻¹). Apply these weights when filling the histogram. Data events receive unit weight and are omitted from the MC‑only stacked plot.
3. **Selection Criteria** – Replace placeholder lepton cuts with documented CMS lepton ID thresholds (electrons: pt > 7 GeV, |eta| < 2.5, `eleMVAId` > 0.9; muons: pt > 5 GeV, |eta| < 2.4, `muonId` == True). Add citations to CMS performance notes.
4. **Blinding** – Ensure the script does not produce a data histogram in the signal region. The stacked MC plot will be generated without data; a separate blinded plot can be added later if needed.
5. **Experiment Log** – Append entries describing each fix.

All changes will be committed individually with clear messages.
