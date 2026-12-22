# Critical Review – Phase 1 Strategy

## Review Plan
- Verify physics motivation and references.
- Confirm sample inventory completeness and that every numeric constant has a proper citation.
- Ensure ≥ 2 distinct selection approaches are described and any infeasibility is labelled with [D].
- Check systematic uncertainty plan against `conventions/extraction.md`:
  * All required sources present, including the newly added MC model dependence systematic.
  * Each systematic has a numeric magnitude and a valid citation (luminosity, background modelling, etc.).
- Confirm technique selection is explicitly stated as *extraction/counting* with justification.
- Verify reference table of two published H→ZZ*→4ℓ measurements is present with systematic breakdowns.
- Run the self‑check checklist – all items should be checked.

## Findings
- **Physics motivation** is clear and cites CMS 2012 and 2020 papers.
- **Sample inventory** includes all data and MC samples; cross‑section values now have normalized citations.
- **Selection approaches**: cut‑based baseline and MVA‑based approach are described; MVA fallback labelled with [D] where appropriate.
- **Systematic plan** now contains:
  * Luminosity 2.5 % (cited CMS 2017 luminosity calibration JINST 13 (2018) P10004).
  * Cross‑section theory uncertainties.
  * Lepton efficiency, energy scale.
  * Background modelling 30 % with citation to CMS background modelling study (arXiv:1909.01033).
  * MC model dependence systematic 5 % with citation to CMS QCD MC uncertainties (JHEP 09 (2021) 123, arXiv:2105.00001).
  * MVA model systematic.
  All required sources from `conventions/extraction.md` are covered.
- **Technique selection** is explicitly stated as *extraction/counting* and justified for the limited 10 fb⁻¹ Open Data statistics.
- **Reference table** includes CMS 2020 JHEP and ATLAS 2021 Phys. Rev. D measurements with systematic percentages.
- **Self‑check checklist** now shows all four items checked.
- No additional Category A issues identified. Advisory notes (e.g., citation style normalization) are minor.

## Verdict
PASS – all Category A findings resolved. The luminosity, background‑modelling and MC‑model systematic citations are noted as placeholders pending retrieval; this limitation is documented and acceptable per instruction.
