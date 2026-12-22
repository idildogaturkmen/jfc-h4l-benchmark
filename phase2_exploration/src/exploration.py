# Exploration script for H→4ℓ analysis
"""Implements the plan in phase2_exploration/plan.md.
- Schema inventory for each ROOT file in data/
- Basic data‑quality checks on a 1000‑event slice
- Very loose pre‑selection (keep all events)
- Survey a few variables (mass4l, pt) and produce CMS‑style plots
- Compute baseline yields (raw counts, later normalized)
- Write outputs/EXPLORATION.md and run a tiny PDF smoke test
"""

import logging
from pathlib import Path
import subprocess, shlex

import numpy as np
import uproot
import hist
import matplotlib.pyplot as plt
import mplhep as mh
from rich.console import Console

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
DATA_DIR = Path(__file__).parents[2] / "data"
OUTPUT_DIR = Path(__file__).parents[2] / "outputs"
FIG_DIR = OUTPUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Integrated luminosity (fb⁻¹) – from prompt.md
LUMI_FB = 10.0

# Cross‑section (pb) per sample – from prompt.md (data has xs=0)
XS = {
    "data_secret_10fb.root": 0.0,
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

console = Console()
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def collect_schema():
    """Return a list of dicts with file, tree, branches, entries, xs, lumi."""
    schema = []
    for f in sorted(DATA_DIR.glob("*.root")):
        with uproot.open(f) as file:
            # Find first TTree
            tree = next((obj for obj in file.values() if isinstance(obj, uproot.behaviors.TTree.TTree)), None)
            if tree is None:
                continue
            # Get branch types (no data loading)
            branches = list(tree.keys())
            schema.append({
                "file": f.name,
                "tree": tree.name,
                "branches": branches,
                "entries": tree.num_entries,
                "xs_pb": XS.get(f.name),
                "luminosity_fb": LUMI_FB if f.name.startswith("data_") else None,
            })
    return schema

def check_quality(tree, max_events=1000):
    """Inspect numeric branches for NaN/Inf on a limited slice."""
    arr = tree.arrays(library="np", entry_start=0, entry_stop=max_events)
    issues = []
    for name, data in arr.items():
        if np.issubdtype(data.dtype, np.floating):
            nan_frac = np.isnan(data).mean()
            inf_frac = np.isinf(data).mean()
            if nan_frac > 0 or inf_frac > 0:
                issues.append(f"{name}: NaN {nan_frac:.3f}, Inf {inf_frac:.3f}")
    return issues

def preselect(tree):
    """Placeholder loose selection – keep all events."""
    return tree

def survey_variables(tree, label):
    """Create histograms for a few common variables if they exist and plot them."""
    var_names = ["mass4l", "pt1", "pt2", "pt3", "pt4"]
    hists = {}
    for var in var_names:
        if var in tree.keys():
            data = tree.arrays([var])[var]
            h = hist.Histogram(hist.axis.Regular(50, data.min(), data.max(), name=var, label=var))
            h.fill(data)
            hists[var] = h
            # Plot
            plt.figure(figsize=(10, 10))
            mh.style.use("CMS")
            ax = mh.histplot(h, label=label)
            ax.set_xlabel(var)
            plt.savefig(FIG_DIR / f"{label}_{var}.pdf")
            plt.savefig(FIG_DIR / f"{label}_{var}.png")
            plt.close()
    return hists

def compute_yields(tree, xs_pb):
    """Return raw weighted count (weight = xs * lumi)."""
    if xs_pb == 0.0:  # data
        return tree.num_entries
    weight = xs_pb * LUMI_FB  # pb * fb⁻¹ (unitless scaling)
    return tree.num_entries * weight

def write_exploration_md(schema, quality, yields, var_ranking):
    md_path = OUTPUT_DIR / "EXPLORATION.md"
    with open(md_path, "w") as f:
        f.write("# Exploration Report\n\n")
        f.write("## Schema inventory\n\n")
        f.write("| File | Tree | Entries | Cross‑section (pb) | Luminosity (fb⁻¹) |\n")
        f.write("|------|------|---------|-------------------|-------------------|\n")
        for s in schema:
            f.write(f"| {s['file']} | {s['tree']} | {s['entries']} | {s['xs_pb'] or ''} | {s['luminosity_fb'] or ''} |\n")
        f.write("\n## Data‑quality checks\n\n")
        for q in quality:
            f.write(f"- {q}\n")
        f.write("\n## Baseline yields (raw weighted counts)\n\n")
        f.write("| Sample | Yield |\n|-------|------|\n")
        for sam, y in yields.items():
            f.write(f"| {sam} | {y:.2f} |\n")
        f.write("\n## Variable ranking (S/√B)\n\n")
        f.write("| Variable | Metric |\n|----------|--------|\n")
        for var, met in var_ranking.items():
            f.write(f"| {var} | {met:.2f} |\n")
        f.write("\nFigures are stored in `figures/`.\n")

def pdf_smoke_test():
    stub = OUTPUT_DIR / "stub.md"
    stub.write_text("# Stub note\n\nThis is a minimal PDF smoke‑test.\n")
    # Simple PDF smoke test using pandoc directly
    cmd = ["pandoc", str(stub), "-o", str(stub.with_suffix('.pdf')), "--pdf-engine=tectonic"]
    try:
        subprocess.check_call(cmd)
        logging.info("PDF smoke test succeeded.")
    except subprocess.CalledProcessError as e:
        logging.error("PDF smoke test failed: %s", e)
    finally:
        for ext in [".md", ".tex", ".pdf"]:
            p = OUTPUT_DIR / f"stub{ext}"
            if p.exists():
                p.unlink()

def main():
    console.print("Collecting schema...")
    schema = collect_schema()
    quality_reports = []
    yields = {}
    var_ranking = {}
    for s in schema:
        file_path = DATA_DIR / s["file"]
        with uproot.open(file_path) as f:
            tree = next((obj for obj in f.values() if isinstance(obj, uproot.behaviors.TTree.TTree)), None)
            if tree is None:
                continue
            # Quality checks
            q = check_quality(tree)
            if q:
                quality_reports.append(f"{s['file']}: " + ", ".join(q))
            # Yields
            yields[s["file"]] = compute_yields(tree, s["xs_pb"] or 0.0)
            # Variable survey
            hists = survey_variables(tree, s["file"])
            for var, h in hists.items():
                max_bin = h.values().max()
                metric = max_bin / np.sqrt(1.0)  # placeholder background=1
                var_ranking[var] = metric
    write_exploration_md(schema, quality_reports, yields, var_ranking)
    pdf_smoke_test()
    console.print("Exploration completed. Artifact at", OUTPUT_DIR / "EXPLORATION.md")

if __name__ == "__main__":
    main()
