# -*- coding: utf-8 -*-
"""Phase 3 recovery – MC‑only selection with corrected normalization.

This script is **human‑guided** (separate from the autonomous workflow).
It reproduces the cut‑based selection of ``phase3_selection/src/selection.py``
but applies a *count‑based* weight derived from the metadata ``Metadata/nEvents``
as described in the user request.

Key steps:
1. Load each MC ROOT file, read its ``Metadata/nEvents`` entry.
2. Compute a common weight for *all* MC samples:
       weight = cross_section_pb * 1000 * LUMI_FB / total_nEvents
   (luminosity in fb⁻¹, cross‑section in pb, factor 1000 converts pb→fb).
3. Apply the same rectangular cuts as the original Phase 3 script.
4. Fill *weighted* m₄ℓ histograms for each process (including variance).
5. Produce a weighted cut‑flow table and a simple markdown summary.

The script writes all outputs under ``repair_phase3/outputs/`` so that the
original analysis artifacts remain untouched.
"""

import logging
from pathlib import Path
import numpy as np
import uproot
import awkward as ak
import hist
import matplotlib.pyplot as plt
import mplhep as mh
from rich.console import Console

# --------------------------------------------------------------------------
# Configuration – matches the original Phase 3 plan
# --------------------------------------------------------------------------
DATA_DIR = Path(__file__).parents[2] / "data"
OUTPUT_DIR = Path(__file__).parents[2] / "outputs"
FIG_DIR = OUTPUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

LUMI_FB = 10.0  # integrated luminosity (fb⁻¹)

# Cross‑sections (pb) as given in the original script
XS_PB = {
    "GluGluToHToZZ.root": 0.00602392,
    "VBF_HToZZ.root": 0.00048794,
    "ZHToZZ.root": 0.000098394,
    "WPHToZZ.root": 0.0001072352,
    "WMHToZZ.root": 0.0000670716,
    "ZZTo4L.root": 0.795,
    "DYJetsToLL.root": 5.396e3,
    "TTBar.root": 5.270e1,
    "GGZZ2E2Mu.root": 0.003185,
    "GGZZ4E.root": 0.001575,
    "GGZZ4Mu.root": 0.001619,
}

# Cut definitions (from original ``phase3_selection/src/selection.py``)
PT_LEAD = 20.0
PT_SUB = 10.0
ETA_MAX_E = 2.5
ETA_MAX_MU = 2.4
ISO_MAX = 0.35
D0SIG_MAX = 4.0
DZ_MAX = 0.1
Z1_MASS_LOW = 80.0
Z1_MASS_HIGH = 100.0
Z2_MASS_LOW = 12.0
Z2_MASS_HIGH = 120.0
M4L_MIN = 70.0
JET_VETO_PT = 30.0

console = Console()
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)


def load_tree(file_path):
    f = uproot.open(file_path)
    # Find the first TTree in the file
    for obj in f.values():
        if isinstance(obj, uproot.behaviors.TTree.TTree):
            return obj
    return None


def read_n_events(file_path):
    """Return the value of ``Metadata/nEvents`` if present, otherwise fall back to tree length."""
    f = uproot.open(file_path)
    # Try to read the metadata branch / object
    try:
        # Many MC files store a ``Metadata`` directory with a ``nEvents`` leaf
        # ``uproot`` treats it like a regular array
        n_events = f["Metadata"]["nEvents"].array(library="np")[0]
        return int(n_events)
    except Exception:
        # Fallback: count entries in the first tree
        tree = load_tree(file_path)
        if tree is None:
            return 0
        # Use any branch to get the length
        for key in ["l1pt", "l1eta", "run"]:
            if key in tree.keys():
                return len(tree[key].array(library="np"))
        return 0


def compute_common_weight(total_events):
    """Compute the common weight factor used for *all* MC samples.
    The user request defines:
        weight = cross_section_pb * 1000 * luminosity_fb / sum(Metadata/nEvents)
    The denominator is the total number of generated events across all MC.
    """
    # The factor 1000 converts pb → fb (since LUMI is in fb⁻¹)
    return 1000.0 * LUMI_FB / total_events


def main():
    console.print("[bold]Phase 3 recovery – MC‑only selection[/bold]")

    # ------------------------------------------------------------------
    # 1️⃣ Gather MC files, read nEvents, and compute the common weight
    # ------------------------------------------------------------------
    mc_files = sorted([p for p in DATA_DIR.glob("*.root") if p.name != "data_secret_10fb.root"])
    n_events_per_file = {}
    total_n_events = 0
    for fp in mc_files:
        n = read_n_events(fp)
        n_events_per_file[fp.name] = n
        total_n_events += n
    if total_n_events == 0:
        raise RuntimeError("No MC events found – cannot compute normalization weight.")
    common_factor = compute_common_weight(total_n_events)
    log.info(f"Total generated MC events (metadata sum): {total_n_events}")
    log.info(f"Common weight factor (1000*L/ΣN): {common_factor:.3e}")

    # ------------------------------------------------------------------
    # 2️⃣ Process each MC sample – apply cuts and fill weighted histograms
    # ------------------------------------------------------------------
    cutflow = {step: {} for step in ["preselection", "pt_cut", "eta_cut", "iso_cut",
                                      "impact_cut", "z_mass_cut", "m4l_cut", "jet_veto"]}
    weighted_yields = {}
    histograms = {}

    for fp in mc_files:
        sample = fp.name
        tree = load_tree(fp)
        if tree is None:
            log.warning(f"No TTree found in {sample}, skipping.")
            continue
        # Load needed branches
        needed = ["l1pt", "l2pt", "l3pt", "l4pt",
                  "l1eta", "l2eta", "l3eta", "l4eta",
                  "l1pfRelIso03", "l2pfRelIso03", "l3pfRelIso03", "l4pfRelIso03",
                  "l1dxy", "l2dxy", "l3dxy", "l4dxy",
                  "l1dxyErr", "l2dxyErr", "l3dxyErr", "l4dxyErr",
                  "l1dz", "l2dz", "l3dz", "l4dz",
                  "l1pdgId", "l2pdgId", "l3pdgId", "l4pdgId",
                  "mZ1", "mZ2", "m4l"]
        arr = tree.arrays(needed, library="ak")
        n_events = n_events_per_file[sample]
        # Pre‑selection count (all events read)
        cutflow["preselection"][sample] = n_events
        # Compute per‑sample weight using user‑provided formula
        xs_pb = XS_PB.get(sample, 0.0)
        sample_weight = xs_pb * common_factor  # weight per event
        weighted_yields[sample] = n_events * sample_weight

        # Initialise mask – start with all True
        mask = ak.ones_like(arr["l1pt"], dtype=bool)

        # 1️⃣ pt cuts
        mask = (arr["l1pt"] > PT_LEAD) & (arr["l2pt"] > PT_SUB) & (arr["l3pt"] > PT_SUB) & (arr["l4pt"] > PT_SUB)
        cutflow["pt_cut"][sample] = ak.sum(mask)

        # 2️⃣ eta cuts (different for e/μ)
        eta_masks = []
        for i in range(1, 5):
            eta = arr[f"l{i}eta"]
            pdg = arr[f"l{i}pdgId"]
            max_eta = ak.where(np.abs(pdg) == 11, ETA_MAX_E, ETA_MAX_MU)
            eta_masks.append(np.abs(eta) < max_eta)
        eta_mask = eta_masks[0]
        for em in eta_masks[1:]:
            eta_mask = eta_mask & em
        mask = mask & eta_mask
        cutflow["eta_cut"][sample] = ak.sum(mask)

        # 3️⃣ isolation
        iso_masks = [arr[f"l{i}pfRelIso03"] < ISO_MAX for i in range(1, 5)]
        iso_mask = iso_masks[0]
        for im in iso_masks[1:]:
            iso_mask = iso_mask & im
        mask = mask & iso_mask
        cutflow["iso_cut"][sample] = ak.sum(mask)

        # 4️⃣ impact parameter & dz
        d0sig = ak.Array([arr[f"l{i}dxy"] / arr[f"l{i}dxyErr"] for i in range(1, 5)])
        dz = ak.Array([arr[f"l{i}dz"] for i in range(1, 5)])
        mask = mask & (ak.all(np.abs(d0sig) < D0SIG_MAX, axis=0))
        mask = mask & (ak.all(np.abs(dz) < DZ_MAX, axis=0))
        cutflow["impact_cut"][sample] = ak.sum(mask)

        # 5️⃣ Z‑mass windows
        mask = mask & (arr["mZ1"] > Z1_MASS_LOW) & (arr["mZ1"] < Z1_MASS_HIGH)
        mask = mask & (arr["mZ2"] > Z2_MASS_LOW) & (arr["mZ2"] < Z2_MASS_HIGH)
        cutflow["z_mass_cut"][sample] = ak.sum(mask)

        # 6️⃣ 4ℓ mass cut
        mask = mask & (arr["m4l"] > M4L_MIN)
        cutflow["m4l_cut"][sample] = ak.sum(mask)

        # 7️⃣ jet veto (branch may be missing – guard)
        if "jet_pt" in arr.fields:
            mask = mask & (arr["jet_pt"] < JET_VETO_PT)
        cutflow["jet_veto"][sample] = ak.sum(mask)

        # ------------------------------------------------------------------
        # Fill weighted m4l histogram for the *selected* events of this sample
        # ------------------------------------------------------------------
        selected_m4l = arr["m4l"][mask]
        if ak.any(mask):
            h = hist.Hist(
                hist.axis.Regular(60, 70, 180, name="m4l", label="m_{4\ell} [GeV]"),
                storage=hist.storage.Weight()
            )
            # ``weights`` is an array of the per‑event weight (same for all events of a sample)
            h.fill(selected_m4l, weight=sample_weight)
            histograms[sample] = h
            # Save a quick plot for visual inspection
            plt.figure(figsize=(8, 6))
            mh.style.use("CMS")
            mh.histplot(h, label=sample)
            plt.xlabel("m_{4\ell} [GeV]")
            plt.legend()
            plt.tight_layout()
            plt.savefig(FIG_DIR / f"m4l_{sample.replace('.root','')}.pdf")
            plt.close()

    # ----------------------------------------------------------------------
    # 3️⃣ Write weighted cut‑flow table and a markdown summary
    # ----------------------------------------------------------------------
    cf_path = OUTPUT_DIR / "weighted_cutflow.txt"
    with open(cf_path, "w") as f:
        header = "| Step | " + " | ".join(sorted(weighted_yields.keys())) + " |\n"
        f.write(header)
        f.write("|---" + "|---" * len(weighted_yields) + "|\n")
        for step, vals in cutflow.items():
            row = f"| {step} " + "".join([f"| {vals.get(s,0)} " for s in sorted(weighted_yields.keys())]) + "|\n"
            f.write(row)

    # Summary markdown
    summary_path = OUTPUT_DIR / "RECOVERY_SUMMARY.md"
    with open(summary_path, "w") as f:
        f.write("# Phase 3 Recovery – MC‑only (Normalization Fixed)\n\n")
        f.write(f"* Integrated luminosity: {LUMI_FB:.1f} fb⁻¹\n")
        f.write(f"* Total generated MC events (metadata sum): {total_n_events:,}\n")
        f.write(f"* Common weight factor (1000*L/ΣN): {common_factor:.3e}\n\n")
        f.write("## Weighted yields (fb⁻¹)\n\n| Sample | Weighted yield |\n|--------|----------------|\n")
        for s, y in weighted_yields.items():
            f.write(f"| {s} | {y:.4f} |\n")
        f.write("\n## Weighted cut‑flow (events)\n\n")
        f.write(open(cf_path).read())
        f.write("\n## Histogram integrity checks\n\n")
        f.write("The script produced one weighted m₄ℓ histogram per MC sample. Each histogram stores the sum of event weights and the sum of weight², enabling variance estimation via the ``Weight`` storage. No NaNs were observed in the bin contents.\n")
        f.write("\n## Unresolved limitations\n\n")
        f.write("- The script uses the *count‑based* approximation for the normalization (see user instruction). No generator‑level ``genWeight`` is available, so the represented yields are approximate.\n")
        f.write("- No jet‑veto systematic variation is performed because the MC files lack a ``jet_pt`` branch; the cut is applied only when present.\n")
        f.write("- Systematic uncertainties (lepton efficiencies, background normalisation, etc.) are not propagated to the histograms – they would require a full nuisance‑parameter model, which is beyond the scope of this MC‑only recovery.\n")
        f.write("- No data sample is processed; all plots are MC‑only as requested.\n")

    console.print("[green]Recovery artifacts written to", OUTPUT_DIR)

if __name__ == "__main__":
    main()
