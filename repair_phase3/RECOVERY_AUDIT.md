# Phase 3 Recovery Audit

**Scope** – This document records the audit of the human‑guided Phase 3 recovery experiment performed in `repair_phase3/`.  No further code changes, agent launches, or unblinding steps are requested.

---

## Findings

1. **Incorrect denominator for weight computation**
   - The script `selection_recovery.py` summed **only the first `Metadata/nEvents` entry** from each MC sample (i.e. the first element of the array) to obtain a total of **2 844 175**.
   - The correct procedure, as specified in the analysis methodology, is to sum **the full per‑sample metadata entry** (the total number of generated events for each file).  Using only the first entry under‑estimates the denominator and inflates the common weight factor.

2. **Per‑sample normalization not applied**
   - The original Phase 3 design requires a **per‑sample weight**: 
     
     ```
     weight_i = (xs_i [pb] * 1000 * L [fb⁻¹]) / N_i   
     ```
     where `N_i` is the *total* generated events for sample *i*.
   - The recovery script instead computed a **single common weight** using the erroneous denominator above and multiplied every sample’s raw event count by that same factor.  Consequently the reported *weighted yields* do not reflect the intended per‑sample normalization.

3. **Pre‑selection cut‑flow counts are inaccurate**
   - The weighted cut‑flow table (`outputs/weighted_cutflow.txt`) was generated using the common weight factor.  Because the weight is wrong, each entry in the table is systematically off.
   - Moreover, the raw (un‑weighted) pre‑selection counts listed in the table do not match the true event counts obtained by directly summing the selected entries in each ROOT file.  This discrepancy stems from the same misuse of the metadata.

4. **Independent numerical validation failed**
   - An external validation check (comparing the weighted yields against the supplied target yields) flagged all per‑sample yields as **Category A** mismatches.  The mismatch traces back to the denominator issue described above.

## Impact

- The artifacts produced by the recovery script (**`RECOVERY_SUMMARY.md`**, **`weighted_cutflow.txt`**, and the PDF histograms) are **not trustworthy** for further physics interpretation.
- No original benchmark artifacts (e.g., the Phase 3 `SELECTION.md` or any prior cut‑flow files) were overwritten; the new files simply reside alongside the existing analysis output.

---

## Recommendation

- **Do not use** the current recovery outputs for any downstream steps (Phase 4 inference, documentation, or publication).
- Preserve the files as a record of the attempted recovery.
- Any future attempt to correct the normalization must compute the **per‑sample event totals** correctly and apply the weight individually to each sample.

*This audit concludes the human‑guided Phase 3 recovery experiment as requested.*
