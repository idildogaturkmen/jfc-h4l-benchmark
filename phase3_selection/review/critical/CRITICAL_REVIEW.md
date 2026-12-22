# Critical Review – Phase 3 Selection

**Verdict:** ITERATE

## Category A findings (blockers)

1. **Closure‑test quantitative result missing** – the Z‑sideband control‑region figure is included, but the χ²/ndf (and p‑value) are not reported in the markdown. Without numeric values the closure test cannot be assessed against the alarm bands.
2. **Figures not embedded** – required figures (e.g., `l1pt.pdf`, `l1eta.pdf`, `zmass.pdf`, `cutflow_A.pdf`, `m4l_selected.pdf`) are listed but not inserted with proper markdown image syntax and captions. Review cannot verify figure quality or caption completeness.
3. **Reproducibility evidence absent** – there is no description of the command invoked (`pixi run py phase3_selection/src/selection.py`), no log output, nor checksum/hash of generated artifacts to demonstrate that the selection script reliably produces the presented outputs.
4. **Blinding verification missing** – while `data_secret_10fb.root` is mentioned in the weighted yields table, the artifact does not state explicitly that the signal region is blinded nor show any validation that no signal‑region data were used during optimization.
5. **Approach comparison incomplete** – the strategy mentions an optional BDT‑based approach that was not pursued, but the required evaluation of at least two approaches on a common figure of merit is not documented (no ROC curve, performance metric, or justification for down‑scoping).

## Recommendations

- Add a concise statement with the χ²/ndf value and corresponding p‑value for the Z‑sideband closure test.
- Embed each required figure using markdown image syntax with a short caption (e.g., `![Leading lepton p_T](figures/l1pt.pdf){#fig:l1pt}`) and reference them in the text.
- Include a reproducibility section describing the exact Pixi command executed, optionally a short log excerpt or a hash of the output files.
- Provide a blinding statement confirming that the signal region data were not used, and optionally show a blinded vs. unblinded comparison plot.
- Document the comparison of the cut‑based baseline with the BDT approach, including a ROC curve, chosen figure of merit, and justification for selecting the cut‑based method.

Once these items are addressed, a re‑review can be performed.


**Verdict:** ITERATE

## Category A findings (blockers)

1. **Missing primary artifact** `outputs/SELECTION.md`. The analysis requires a markdown document summarising the selection strategy, cut‑flow, yields, validation, systematic table and figures. This file is absent, so none of the required information can be inspected.
2. **Cut‑flow table not produced** – the script writes `outputs/cutflow.txt` but this file is not referenced in any artifact, and the markdown table is missing from the analysis note.
3. **Weighted yields not reported** – the script computes yields per sample, but without `SELECTION.md` there is no table of yields for downstream phases.
4. **Closure‑test results inaccessible** – the χ²/ndf and p‑value are calculated for the Z‑sideband control region and drawn on `cr_zsideband.pdf`, yet the figure is not listed in the artifact and the numerical result is not documented in the AN.
5. **Systematic‑uncertainty table incomplete or missing** – the script writes a brief table into `SELECTION.md`, but the current repository lacks the markdown, making verification impossible.
6. **Required figures not present** – the script generates several PDFs (`l1pt.pdf`, `l1pt_mc.pdf`, `l1eta.pdf`, `l1eta_mc.pdf`, `zmass.pdf`, `zmass_mc.pdf`, `cutflow_A.pdf`, `m4l_selected.pdf`, `cr_zsideband.pdf`) in `outputs/figures/`, yet the `figures/` directory is empty.
7. **Reproducibility check not performed** – the execution command `pixi run py phase3_selection/src/selection.py` has not been run, and no log or checksum is available to confirm that the script produces the expected outputs.
8. **Blinding verification missing** – the script uses a placeholder data file `data_secret_10fb.root` with zero cross‑section, but the review cannot confirm that the signal region is properly blinded because the data histograms are never written to the artifact.

## Recommendations

- Implement the generation of `outputs/SELECTION.md` that includes the cut‑flow table, weighted yields, closure‑test χ²/ndf/p‑value, systematic‑uncertainty table and a complete list of figures.
- Ensure all figures are saved in `outputs/figures/` and referenced in the markdown.
- Run the selection script via the prescribed Pixi command, verify that the outputs match expectations, and commit the resulting files.
- Document any remediation attempts for closure‑test failures (≥3) if the χ²/ndf exceeds acceptable ranges.
- Verify that the blinding of data in the signal region is enforced and noted in the artifact.

Once these items are resolved, a re‑review can be performed.
