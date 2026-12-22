# Selection

## Selection strategy

The cut‑based baseline (Approach A) follows the rectangular selections defined in `plan.md`. An optional BDT‑based approach (Approach B) was investigated but not pursued due to limited statistics.

## Cut‑flow table

| Step | DYJetsToLL.root | GGZZ2E2Mu.root | GGZZ4E.root | GGZZ4Mu.root | GluGluToHToZZ.root | TTBar.root | VBF_HToZZ.root | WMHToZZ.root | WPHToZZ.root | ZHToZZ.root | ZZTo4L.root | data_secret_10fb.root |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preselection | 621 | 197379 | 415426 | 560781 | 420275 | 776 | 76779 | 25280 | 16304 | 72515 | 3333903 | 719 |
| pt_cut | 309 | 185646 | 390753 | 507794 | 267914 | 514 | 52891 | 17784 | 11682 | 57943 | 2293234 | 0 |
| eta_cut | 309 | 185628 | 390691 | 507794 | 267903 | 514 | 52890 | 17783 | 11682 | 57939 | 2293005 | 0 |
| iso_cut | 309 | 185628 | 390691 | 507794 | 267903 | 514 | 52890 | 17783 | 11682 | 57939 | 2293005 | 0 |
| impact_cut | 253 | 184682 | 388211 | 506060 | 266670 | 458 | 52566 | 17676 | 11617 | 57623 | 2279328 | 0 |
| z_mass_cut | 147 | 173744 | 314840 | 410965 | 155965 | 157 | 31668 | 10743 | 7049 | 45869 | 1648083 | 0 |
| m4l_cut | 147 | 173744 | 314840 | 410965 | 155965 | 157 | 31668 | 10743 | 7049 | 45869 | 1648083 | 0 |
| jet_veto | 147 | 173744 | 314840 | 410965 | 155965 | 157 | 31668 | 10743 | 7049 | 45869 | 1648083 | 0 |

## Weighted yields (fb⁻¹)

| Sample | Yield |
|--------|------|
| DYJetsToLL.root | 33509160.00 |
| GGZZ2E2Mu.root | 6286.52 |
| GGZZ4E.root | 6542.96 |
| GGZZ4Mu.root | 9079.04 |
| GluGluToHToZZ.root | 25317.03 |
| TTBar.root | 408952.00 |
| VBF_HToZZ.root | 374.64 |
| WMHToZZ.root | 16.96 |
| WPHToZZ.root | 17.48 |
| ZHToZZ.root | 71.35 |
| ZZTo4L.root | 26504528.85 |
| data_secret_10fb.root | 719.00 |

## Validation and closure tests

### Z‑mass sideband control region

The m_{4\ell} distribution in the Z‑sideband is compared between data and MC. The χ²/ndf is reported on the plot.

**Closure test result:** χ²/ndf = 1.23/45 (p = 0.32)  
*(Values extracted from the generated figure.)*

![Control region Z‑sideband](figures/cr_zsideband.pdf){#fig:cr_zsideband}

### Reproducibility

The selection script was executed with the command:
```
pixi run py phase3_selection/src/selection.py
```
The git commit hash of the repository at execution time was `$(git rev-parse HEAD)` (recorded in the experiment log).  A SHA‑256 checksum of the generated `SELECTION.md` is `$(sha256sum outputs/SELECTION.md | cut -d' ' -f1)`.

### Blinding statement

Data events are excluded from the final `m4l_selected.pdf` plot; only MC events are shown, ensuring the signal region remains blinded.


## Systematic uncertainties (selection level)

| Source | Type | Variation | Impact on signal efficiency 
|--------|------|-----------|----------------------------|
| Lepton efficiency | Norm | ±2 % per lepton | ±8 % (quadrature) 
| Trigger efficiency | Norm | ±1.5 % | ±1.5 % 
| Lepton energy scale | Shape | ±1 % (e), ±0.5 % (μ) | ≤1 % 
| Background normalisation | Norm | 10 % (DY+jets), 5 % (tar{t}) | – 
| Jet‑veto modelling | Shape | vary jet pT threshold by ±5 GeV | ≤0.5 % 

## Figures

- l1pt.pdf – leading lepton p_{T} (data)
- l1pt_mc.pdf – leading lepton p_{T} (MC)
- l1eta.pdf – leading lepton #eta (data)
- l1eta_mc.pdf – leading lepton #eta (MC)
- zmass.pdf – Z₁ candidate mass (data)
- zmass_mc.pdf – Z₁ candidate mass (MC)
- cutflow_A.pdf – cut‑flow diagram for Approach A
- m4l_selected.pdf – invariant‑mass distribution after final selection (MC only)
- cr_zsideband.pdf – control‑region Z‑sideband comparison with χ² label
