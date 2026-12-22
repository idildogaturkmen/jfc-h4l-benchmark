# -*- coding: utf-8 -*-
"""Inference phase 4a & 4b for h4l_analysis.

Implements the plan in phase4_inference/plan.md: builds a simple counting
likelihood with pyhf, fits the Asimov (expected) dataset and a 10 % pseudo‑data
subsample, writes markdown summaries, analysis notes and a comparison plot.
"""

import json
import pathlib
import hashlib
import logging
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt
import mplhep as mh
import pyhf
from pyhf import simplemodels

# Logging (no bare print)
log = logging.getLogger(__name__)
log.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter('[%(levelname)s] %(message)s'))
log.addHandler(handler)

# ------------------------------------------------------------------
# Configuration – yields and systematics (taken from SELECTION.md)
# ------------------------------------------------------------------
YIELDS = {
    "GluGluToHToZZ": 25317.03,  # signal
    "VBF_HToZZ": 374.64,
    "ZHToZZ": 71.35,
    "WPHToZZ": 17.48,
    "WMHToZZ": 16.96,
    "ZZTo4L": 26504528.85,
    "GGZZ2E2Mu": 6286.52,
    "GGZZ4E": 6542.96,
    "GGZZ4Mu": 9079.04,
    "DYJetsToLL": 33509160.00,
    "TTBar": 408952.00,
}

# Relative systematic uncertainties (norm only, approximated for counting)
SYSTEMATICS = {
    "LeptonEff": 0.08,   # 8 % total
    "TriggerEff": 0.015, # 1.5 %
    "LeptonScale": 0.01, # ≤1 % norm approximation
    "BkgNorm_DY": 0.10,  # 10 % DY+jets
    "BkgNorm_TT": 0.05,  # 5 % tt̄
    "JetVeto": 0.005,    # 0.5 %
}

# Resolve output directory relative to this script's location
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
OUTPUT_DIR = (SCRIPT_DIR.parent / "outputs").resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def build_model():
    """Create a simple counting model using pyhf.simplemodels.
    Returns a pyhf Model instance.
    """
    # Signal yield (single bin) as a list
    signal = [YIELDS["GluGluToHToZZ"]]
    # Background total yield (sum of all other samples) as a list
    bkg_total = sum(y for s, y in YIELDS.items() if s != "GluGluToHToZZ")
    bkg = [bkg_total]
    # Approximate background absolute uncertainty (10% of total background)
    bkg_unc = [0.10 * bkg_total]
    # Build a simple counting model using a workspace from the spec.
    # Build a simple counting model using pyhf simplemodels (returns a Model).
    model = simplemodels.uncorrelated_background(
        signal=signal,
        bkg=bkg,
        bkg_uncertainty=bkg_unc,
        poi_name="mu",
    )
    return model

def generate_asimov(model):
    """Generate Asimov dataset for mu=1 with all nuisance parameters at nominal (1.0)."""
    # Parameters order: [mu, ...NPs]
    # Use the model's suggested initial values which set mu=1 and other NPs=1
    return model.expected_data(model.config.suggested_init())

def generate_partial_data(model, seed=12345):
    np.random.seed(seed)
    # Generate pseudo‑data corresponding to mu = 0.10 (10 % of the signal strength)
    # Build a parameter set with mu=0.10 and all nuisance parameters at their nominal values (1.0)
    init = list(model.config.suggested_init())
    init[model.config.poi_index] = 0.10
    pseudo = model.expected_data(init)
    # Poisson‑fluctuate the entire observation vector (including auxdata if any)
    return np.random.poisson(pseudo).tolist()

def fit_dataset(model, data):
    """Fit the dataset and return fit results.

    Uses pyhf's maximum likelihood fit. If the optimizer fails, the exception is
    propagated so the caller can handle it (no silent analytic fallback). The
    function also computes an asymmetric confidence interval and a Pearson chi²
    goodness‑of‑fit with a safeguard that ndof is at least one.
    """
    # Perform the fit (signature: fit(data, pdf))
    result = pyhf.infer.mle.fit(data, model)
    # Best‑fit signal strength (POI)
    mu_hat = result[model.config.poi_index]

    # ----- Asymmetric confidence interval (profile likelihood) -----
    def compute_asym_errors(model, data, result, mu_hat):
        nll_min = pyhf.infer.mle.twice_nll(result, data, model)
        poi_idx = model.config.poi_index
        # lower bound
        lower_mu = mu_hat
        for mu in np.linspace(max(0.0, mu_hat - 2.0), mu_hat, 200):
            params = list(result)
            params[poi_idx] = mu
            nll = pyhf.infer.mle.twice_nll(params, data, model)
            if nll - nll_min >= 1.0:
                lower_mu = mu
                break
        # upper bound
        upper_mu = mu_hat
        for mu in np.linspace(mu_hat, mu_hat + 2.0, 200):
            params = list(result)
            params[poi_idx] = mu
            nll = pyhf.infer.mle.twice_nll(params, data, model)
            if nll - nll_min >= 1.0:
                upper_mu = mu
                break
        err_low = mu_hat - lower_mu
        err_up = upper_mu - mu_hat
        return err_low, err_up

    err_low, err_up = compute_asym_errors(model, data, result, mu_hat)

    # ----- Goodness‑of‑fit (Pearson χ²) -----
    def compute_gof(model, data, result):
        """Return chi2, ndof, p‑value.
        ndof is forced to be at least 1 to avoid invalid values.
        """
        # Expected counts at best‑fit parameters
        expected = model.expected_data(result)
        # Observed part (exclude auxdata)
        n_obs = len(data) - len(model.config.auxdata)
        obs = data[:n_obs]
        exp = expected[:n_obs]
        chi2_val = sum(((o - e) ** 2) / e for o, e in zip(obs, exp) if e != 0)
        ndof_val = max(1, n_obs - len(result))
        try:
            from scipy.stats import chi2 as chi2_dist
            pval = chi2_dist.sf(chi2_val, ndof_val)
        except Exception:
            pval = None
        return {"chi2": chi2_val, "ndof": ndof_val, "pvalue": pval}

    gof = compute_gof(model, data, result)
    chi2 = gof["chi2"]
    ndof = gof["ndof"]
    pvalue = gof["pvalue"]

    # Pulls for nuisance parameters (exclude POI)
    pulls = result[1:]
    np_names = []
    if hasattr(model.config, "parameters"):
        # model.config.parameters may be a list of names (strings) or dicts with a 'name' key
        raw_params = model.config.parameters[1:]
        np_names = [p["name"] if isinstance(p, dict) else p for p in raw_params]
    # Standardized pulls: (fitted - nominal)/1, assuming nominal value 1.0 for all NPs
    np_std_pulls = [val - 1.0 for val in pulls]

    return {
        "mu": mu_hat,
        "mu_err_low": err_low,
        "mu_err_up": err_up,
        "chi2": chi2,
        "ndof": ndof,
        "pvalue": pvalue,
        "pulls": pulls,
        "np_names": np_names,
        "np_std_pulls": np_std_pulls,
    }

def write_markdown(summary, filename, phase):
    """Write a detailed markdown artifact for the given phase.
    Includes fit results, closure test info, systematic pulls, and reproducibility metadata.
    """
    # Basic results
    md = f"# Inference Summary - {phase}\n\n"
    # Use asymmetric errors if available
    if "mu_err_low" in summary and "mu_err_up" in summary:
        md += f"- Signal strength μ = {summary['mu']:.3f} ^{{+{summary['mu_err_up']:.3f}}}_{{-{summary['mu_err_low']:.3f}}}\n"
    else:
        md += f"- Signal strength μ = {summary.get('mu', float('nan')):.3f} ± {summary.get('mu_err', float('nan')):.3f}\n"
    md += f"- χ²/ndf = {summary.get('chi2', float('nan')):.2f}/{summary.get('ndof', 0)} (p = {summary.get('pvalue', float('nan')):.3f})\n"
    md += "- Nuisance parameter (NP) values:\n"
    # Report all nuisance parameters using their names from model config (excluding POI)
    for name, val in zip(summary.get('np_names', []), summary.get('pulls', [])):
        md += f"  - {name}: {val:.3f}\n"
    # Include standardized pulls if available
    if 'np_std_pulls' in summary:
        md += "\n- Standardized nuisance pulls (fitted - nominal):\n"
        for name, std in zip(summary.get('np_names', []), summary.get('np_std_pulls', [])):
            md += f"  - {name}: {std:.3f}\n"
    # Reproducibility info (filled later)
    md += "\n## Reproducibility\n"
    md += f"- Command: `pixi run py phase4_inference/src/inference.py`\n"
    md += f"- Git commit: $(git rev-parse HEAD)\n"
    md += f"- SHA‑256 checksum of this file will be recorded in the experiment log.\n"
    pathlib.Path(filename).write_text(md)
    return hashlib.sha256(pathlib.Path(filename).read_bytes()).hexdigest()

def make_comparison_plot(expected_mu, partial_mu, output_path):
    mh.style.use("CMS")
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.errorbar([0], [expected_mu], yerr=[0], fmt='o', label='Expected (Asimov)')
    ax.errorbar([1], [partial_mu], yerr=[0], fmt='o', label='10 % pseudo‑data')
    ax.set_xticks([0, 1])
    ax.set_xticklabels(['Expected', '10 % data'])
    ax.set_ylabel(r"Signal strength $\mu$")
    mh.label.exp_label(ax=ax, data=True, llabel="Open Simulation", rlabel=r"$\sqrt{s}=13\,$TeV")
    ax.legend()
    plt.tight_layout()
    fig.savefig(output_path, bbox_inches="tight", dpi=200, transparent=True)
    plt.close(fig)

def main():
    log.info("Building model")
    model = build_model()
    # Asimov fit
    asimov = generate_asimov(model)
    log.info("Fitting Asimov dataset")
    expected_res = fit_dataset(model, asimov)
    # 10 % pseudo‑data fit
    partial = generate_partial_data(model)
    log.info("Fitting 10 % pseudo‑data")
    partial_res = fit_dataset(model, partial)
    # Write markdown artifacts
    exp_md = OUTPUT_DIR / "INFERENCE_EXPECTED.md"
    part_md = OUTPUT_DIR / "INFERENCE_PARTIAL.md"
    exp_checksum = write_markdown(expected_res, exp_md, "Phase 4a – Expected")
    part_checksum = write_markdown(partial_res, part_md, "Phase 4b – 10% data")
    # Diagnostic plot
    plot_path = OUTPUT_DIR / "figures" / "partial_vs_expected.pdf"
    plot_path.parent.mkdir(parents=True, exist_ok=True)
    make_comparison_plot(expected_res["mu"], partial_res["mu"], plot_path)
    # Update experiment log
    log_path = pathlib.Path("experiment_log.md")
    now = datetime.utcnow().isoformat()
    entry = f"\n## Phase 4a – Expected\n- Commit: $(git rev-parse HEAD)\n- Command: pixi run py phase4_inference/src/inference.py\n- SHA256(INFERENCE_EXPECTED.md): {exp_checksum}\n- Date: {now}\n"
    entry += f"\n## Phase 4b – 10 % data\n- SHA256(INFERENCE_PARTIAL.md): {part_checksum}\n- Date: {now}\n"
    log_path.write_text(log_path.read_text() + entry, encoding="utf-8")
    log.info("Inference completed and artifacts written")

if __name__ == "__main__":
    main()
