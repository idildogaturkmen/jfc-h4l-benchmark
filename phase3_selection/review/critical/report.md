# Phase 3 Selection Review Report

**Decision:** ITERATE

## Category A Findings (block advancement)

1. **Missing primary artifact** – `outputs/SELECTION.md` does not exist. The executor must produce this document containing selection description, cut‑flow tables, yields, systematic table, and figure references.
2. **No cut‑flow or yields** – Without `SELECTION.md` there is no presented cut‑flow, no monotonicity check, and no yield tables for the evaluated approaches.
3. **Selection approaches not demonstrated** – The plan specifies two approaches (cut‑based and optional MVA). No evidence of implementation, performance comparison, or justification is available.
4. **Blinding not verified** – No plots or data/MC comparisons are present to confirm that the signal‑region `m4l` distribution remains blinded.
5. **Closure tests absent** – No control‑region data/MC χ² or p‑value calculations are provided; closure alarm bands cannot be evaluated.
6. **Systematic evaluation missing** – The required systematic table and variation studies are not documented.
7. **Figures not generated** – The figure list in the plan is unpopulated; lint‑plots cannot be run.

## Recommendations

- Implement the selection scripts (`selection.py`, optional `plot_selection.py`) as described in the plan.
- Generate all required figures and run `pixi run lint-plots` to ensure style compliance.
- Assemble `outputs/SELECTION.md` with the mandated sections, tables, and figure references.
- Perform closure tests for each control region, record χ²/ndf and p‑values, and document any remediation attempts (minimum three if failures occur).
- Populate the systematic uncertainty table with the variations outlined in the plan.
- Update `experiment_log.md` with incremental commit messages reflecting each milestone.

Once the above items are completed, a re‑review can be performed.
