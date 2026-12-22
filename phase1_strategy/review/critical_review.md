# Critical Review – Phase 1 Strategy

**Reviewer:** critical_reviewer (independent)

## Summary
The Phase 1 strategy artifact has been examined against the JFC orchestration requirements. Several **Category A** findings were identified that must be resolved before the phase can be approved.

---

## 1. Physics requirements, cross‑sections and sample information
- The sample inventory in `STRATEGY.md` faithfully reproduces the list from the physics prompt, including all ROOT files present in `data/`.
- **Missing citations** for the quoted cross‑section values (e.g. `0.00602392 pb` for `GluGluToHToZZ.root`). The current text cites only “powheg2 + JHUGen + pythia8 MC production” which is a placeholder and not a verifiable source. Real citations to the CMS Open Data MC production documentation or the original generator papers are required.
- Integrated luminosity (10 fb⁻¹) is taken from the prompt; a proper reference to the CMS luminosity paper (e.g. CMS‑LUM‑17‑001) is needed.

## 2. MC normalization
- The `src/strategy.py` script constructs histograms **without applying MC event weights** derived from cross‑section, integrated luminosity and generator‑level event counts. According to the methodology (Section 7.1, `pixi` environment), the weight should be `w = σ·L / Σw_gen`. This omission leads to an un‑normalized MC contribution and invalid signal‑to‑background ratios.
- **Category A**: Incorrect MC normalization must be fixed.

## 3. Selection criteria and cut‑flow
- The cut‑based selection in `strategy.py` uses placeholder variable names (`Lepton.idLoose`, `Lepton.pt`, `Lepton.eta`) and simplistic fixed thresholds (`pt > 5 GeV`, `|eta| < 2.5`). No justification or citation for these values is provided (e.g. CMS lepton ID performance papers).
- The cut‑flow table is generated, but the efficiencies are not documented in the artifact beyond the table; the physics motivation for each cut is missing.
- **Category A**: Selection criteria lack proper documentation and citations.

## 4. Systematic uncertainty plan
- The systematic plan in `STRATEGY.md` lists the required sources and follows the extraction convention, but the **quantitative impact** for each source is not yet evaluated (no tables, no impact figures). This is acceptable for a strategy document, but the plan must later be fleshed out in subsequent phases.
- No immediate Category A issue here.

## 5. Blinding procedure
- The analysis code reads the **data** ntuple and produces a stacked `m4l` histogram that includes the signal region (≈ 125 GeV). According to the JFC blinding policy, the signal region must remain hidden until after the selection strategy is frozen and the human gate is reached (Phase 4b). Exposure of observed data at Phase 1 constitutes a **blinding violation**.
- **Category A**: The current workflow must be modified to either (a) avoid plotting data at this stage, or (b) apply a blind mask (e.g., hide 120–130 GeV region) and document that no signal‑region information was inspected.

## 6. Citations
- References 1–5 are real publications, but the cross‑section and luminosity citations are placeholders. Replace them with precise bibliographic entries (e.g., CMS MC dataset DOI, PDG for SM parameters, CMS luminosity paper).

## 7. Reproducibility artifacts & logs
- `experiment_log.md` correctly records the Phase 1 actions.
- All generated files are tracked in Git and the commit history is clean.

---

## Category A Findings (blocking)
1. **Missing verifiable citations** for MC cross‑sections and luminosity.
2. **MC normalization not applied** in the histogram creation.
3. **Selection criteria are placeholders** without physics justification or citations.
4. **Blinding violation** – data histogram includes the signal region.

These items must be addressed before the phase can be approved.

---

## Recommendations for Fixes
- Add proper citations for each MC sample (CMS Open Data documentation, generator papers, or HEPData entries).
- Implement MC event weighting in `src/strategy.py` using the formula `weight = sigma * L / N_gen` (retrieve `N_gen` from the input files or a provided meta‑file).
- Replace placeholder cuts with values justified in CMS lepton performance papers (e.g., `pt > 7 GeV` for electrons, `pt > 5 GeV` for muons, `miniIso < 0.4`). Cite the relevant CMS detector performance notes.\n- Remove the data histogram from the Phase 1 script or apply a blind mask to the signal region. Document that the signal region has not been inspected.

---

**Next step:** The orchestrator should spawn a `fixer` subagent to address the Category A items. Once the fixes are merged and the review is re‑run, the phase may be approved.
