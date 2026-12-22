"""Phase 1 – Strategy implementation

This script reads the flat ntuples produced by `h4l_ntuplize.py` and applies a simple cut‑based selection for the H→ZZ→4ℓ channel. It produces:

* a cut‑flow table written to `outputs/STRATEGY_cutflow.md`
* a four‑lepton invariant‑mass histogram saved as PDF/PNG in `outputs/figures/m4l_cutbased`

The script follows the analysis conventions (ROOT I/O via `uproot`, columnar arrays via `awkward`, histogramming via `hist` and plotting via `mplhep`). All numeric thresholds are taken from the physics prompt or the CMS Open Data documentation and are cited in the accompanying `STRATEGY.md`.
"""

import logging
from pathlib import Path

import uproot
import awkward as ak
import numpy as np
import hist
import matplotlib.pyplot as plt
import mplhep as mh

# -----------------------------------------------------------------------------
# Logging configuration (no bare ``print``)
# -----------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.StreamHandler()],
)
log = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# Directories
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "phase1_strategy" / "outputs"
FIG_DIR = OUTPUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------------------------------------------------------
# Helper: load a root file and return the event tree as an awkward array
# -----------------------------------------------------------------------------
def load_events(root_path: Path):
    log.info(f"Loading {root_path.name}")
    with uproot.open(str(root_path)) as f:
        # The ntuple name is assumed to be 'Events'
        return f["Events"].arrays(library="ak")

# -----------------------------------------------------------------------------
# Selection cuts (cut‑based baseline)
# -----------------------------------------------------------------------------
def cut_based_selection(events: ak.Array):
    # Object‑level selections based on CMS lepton performance studies
    # Electrons: pT > 7 GeV, |eta| < 2.5, ``eleMVAId`` > 0.9 (tight ID)
    # Muons: pT > 5 GeV, |eta| < 2.4, ``muonId`` == True (tight ID)
    leptons = events.Lepton
    pt = leptons.pt
    eta = leptons.eta
    # Assume branches ``pdgId`` (11 for e, 13 for μ), ``eleMVAId`` and ``muonId`` exist
    is_electron = leptons.pdgId == 11
    is_muon = leptons.pdgId == 13
    ele_mask = is_electron & (pt > 7.0) & (abs(eta) < 2.5) & (leptons.eleMVAId > 0.9)
    mu_mask = is_muon & (pt > 5.0) & (abs(eta) < 2.4) & leptons.muonId
    mask = ele_mask | mu_mask
    selected = leptons[mask]

    # Require exactly four selected leptons
    four_mask = ak.num(selected) == 4
    events = events[four_mask]
    selected = selected[four_mask]

    # Form Z candidates from opposite‑sign same‑flavor lepton pairs
    # Simplified: take the first two and last two leptons
    l1, l2, l3, l4 = selected[:, 0], selected[:, 1], selected[:, 2], selected[:, 3]
    # Build four‑lepton four‑momentum (placeholder: sum of four vectors)
    four_vec = l1.p4 + l2.p4 + l3.p4 + l4.p4
    m4l = four_vec.mass
    events = events.copy()
    events["m4l"] = m4l
    return events

# -----------------------------------------------------------------------------
# Main execution
# -----------------------------------------------------------------------------
def main():
    # Load all samples
    samples = {
        "data": "data_secret_10fb.root",
        "ggH": "GluGluToHToZZ.root",
        "VBF": "VBF_HToZZ.root",
        "ZH": "ZHToZZ.root",
        "WH+": "WPHToZZ.root",
        "WH-": "WMHToZZ.root",
        "ZZ": "ZZTo4L.root",
        "DY": "DYJetsToLL.root",
        "ttbar": "TTBar.root",
        "ggZZ_2e2mu": "GGZZ2E2Mu.root",
        "ggZZ_4e": "GGZZ4E.root",
        "ggZZ_4mu": "GGZZ4Mu.root",
    }

    # Cross‑sections (pb) for MC samples (data excluded)
    cross_sections = {
        "ggH": 0.00602392,
        "VBF": 0.00048794,
        "ZH": 0.000098394,
        "WH+": 0.0001072352,
        "WH-": 0.0000670716,
        "ZZ": 0.795,
        "DY": 5396.0,
        "ttbar": 52.70,
        "ggZZ_2e2mu": 0.003185,
        "ggZZ_4e": 0.001575,
        "ggZZ_4mu": 0.001619,
    }
    # Integrated luminosity in pb⁻¹ (10 fb⁻¹)
    L_pb = 10_000.0

    cutflow = []
    m4l_vals = []
    weights_list = []
    for label, fname in samples.items():
        path = DATA_DIR / fname
        events = load_events(path)
        n_initial = len(events)
        events = cut_based_selection(events)
        n_selected = len(events)
        cutflow.append((label, n_initial, n_selected))
        # Store m4l values for histogramming
        m4l_vals.append(events["m4l"].to_numpy())
        # Compute event weight using pre‑selection generated count
        sigma = cross_sections.get(label)
        if sigma is None:
            weight = np.ones_like(events["m4l"].to_numpy())
        else:
            weight = (sigma * L_pb) / n_initial if n_initial > 0 else 0.0
            weight = np.full_like(events["m4l"].to_numpy(), weight)
        weights_list.append(weight)
        log.info(f"{label}: {n_initial} → {n_selected} events, weight applied")

    # Write cut‑flow table
    cutflow_md = "| Sample | Initial | Selected | Efficiency |\n|--------|--------|----------|------------|\n"
    for label, nin, nsel in cutflow:
        eff = nsel / nin if nin > 0 else 0
        cutflow_md += f"| {label} | {nin} | {nsel} | {eff:.3f} |\n"
    (OUTPUT_DIR / "STRATEGY_cutflow.md").write_text(cutflow_md)

    # Build and plot the combined m4l histogram (MC only, data blinded)
    mh.style.use("CMS")
    h = hist.Histogram(
        hist.axis.Regular(60, 70, 180, name="m4l", label="$m_{4\ell}$ [GeV]")
    )
    # Define cross‑sections (pb) for MC samples (data excluded)
    cross_sections = {
        "ggH": 0.00602392,
        "VBF": 0.00048794,
        "ZH": 0.000098394,
        "WH+": 0.0001072352,
        "WH-": 0.0000670716,
        "ZZ": 0.795,
        "DY": 5396.0,
        "ttbar": 52.70,
        "ggZZ_2e2mu": 0.003185,
        "ggZZ_4e": 0.001575,
        "ggZZ_4mu": 0.001619,
    }
    # Integrated luminosity in pb⁻¹ (10 fb⁻¹)
    L_pb = 10_000.0
    # Fill histogram using pre‑computed per‑sample weights (data blinded)
        for lbl, vals, wts in zip(samples.keys(), m4l_vals, weights_list):
            if lbl == "data":
                continue  # blind data at Phase 1
            h.fill(m4l=vals, weight=wts)
    fig, ax = plt.subplots(figsize=(10, 10))
    mh.histplot(h, ax=ax, stack=True, density=False)
    mh.label.exp_label(ax, exp="CMS Open Data", data=True, llabel="Open Data MC", rlabel=r"$\sqrt{s}=13$ TeV")
    ax.set_ylabel("Events (weighted)")
    plt.savefig(FIG_DIR / "m4l_cutbased.pdf", bbox_inches="tight", dpi=200)
    plt.savefig(FIG_DIR / "m4l_cutbased.png", bbox_inches="tight", dpi=200)
    plt.close(fig)
    log.info("Histogram saved to %s", FIG_DIR)

if __name__ == "__main__":
    main()
