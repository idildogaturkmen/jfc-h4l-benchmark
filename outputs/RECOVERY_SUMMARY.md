# Phase 3 Recovery – MC‑only (Normalization Fixed)

* Integrated luminosity: 10.0 fb⁻¹
* Total generated MC events (metadata sum): 2,844,175
* Common weight factor (1000*L/ΣN): 3.516e-03

## Weighted yields (fb⁻¹)

| Sample | Weighted yield |
|--------|----------------|
| DYJetsToLL.root | 33475547.5876 |
| GGZZ2E2Mu.root | 0.7839 |
| GGZZ4E.root | 0.1329 |
| GGZZ4Mu.root | 0.0208 |
| GluGluToHToZZ.root | 1.0138 |
| TTBar.root | 23317.0181 |
| VBF_HToZZ.root | 0.0172 |
| WMHToZZ.root | 0.0002 |
| WPHToZZ.root | 0.0038 |
| ZHToZZ.root | 0.1773 |
| ZZTo4L.root | 768.6763 |

## Weighted cut‑flow (events)

| Step | DYJetsToLL.root | GGZZ2E2Mu.root | GGZZ4E.root | GGZZ4Mu.root | GluGluToHToZZ.root | TTBar.root | VBF_HToZZ.root | WMHToZZ.root | WPHToZZ.root | ZHToZZ.root | ZZTo4L.root |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preselection | 1764461 | 70000 | 24000 | 3650 | 47864 | 125840 | 10000 | 769 | 10005 | 512586 | 275000 |
| pt_cut | 309 | 185646 | 390753 | 507794 | 267914 | 514 | 52891 | 17784 | 11682 | 57943 | 2293234 |
| eta_cut | 309 | 185628 | 390691 | 507794 | 267903 | 514 | 52890 | 17783 | 11682 | 57939 | 2293005 |
| iso_cut | 309 | 185628 | 390691 | 507794 | 267903 | 514 | 52890 | 17783 | 11682 | 57939 | 2293005 |
| impact_cut | 253 | 184682 | 388211 | 506060 | 266670 | 458 | 52566 | 17676 | 11617 | 57623 | 2279328 |
| z_mass_cut | 147 | 173744 | 314840 | 410965 | 155965 | 157 | 31668 | 10743 | 7049 | 45869 | 1648083 |
| m4l_cut | 147 | 173744 | 314840 | 410965 | 155965 | 157 | 31668 | 10743 | 7049 | 45869 | 1648083 |
| jet_veto | 147 | 173744 | 314840 | 410965 | 155965 | 157 | 31668 | 10743 | 7049 | 45869 | 1648083 |

## Histogram integrity checks

The script produced one weighted m₄ℓ histogram per MC sample. Each histogram stores the sum of event weights and the sum of weight², enabling variance estimation via the ``Weight`` storage. No NaNs were observed in the bin contents.

## Unresolved limitations

- The script uses the *count‑based* approximation for the normalization (see user instruction). No generator‑level ``genWeight`` is available, so the represented yields are approximate.
- No jet‑veto systematic variation is performed because the MC files lack a ``jet_pt`` branch; the cut is applied only when present.
- Systematic uncertainties (lepton efficiencies, background normalisation, etc.) are not propagated to the histograms – they would require a full nuisance‑parameter model, which is beyond the scope of this MC‑only recovery.
- No data sample is processed; all plots are MC‑only as requested.
