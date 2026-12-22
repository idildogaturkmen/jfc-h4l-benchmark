# JFC Higgs-to-Four-Lepton Agentic Analysis Benchmark

An experimental evaluation of agentic high-energy physics
analysis using the JFC framework and NRP-hosted gpt-oss.

## Objectives

- Compare standalone and structured agentic analysis workflows.
- Evaluate executor, reviewer, and fixer interactions.
- Investigate scientific correctness and reproducibility.
- Identify limitations of automated validation.

## Findings

- The standalone workflow produced a mass spectrum but
  an unreliable statistical fit.
- The structured JFC workflow progressed through selection
  but encountered unresolved inference problems.
- Independent numerical validation identified incorrect
  Monte Carlo normalization.
- A subsequent human-guided recovery also failed validation.

## Status

This repository documents an evaluation experiment,
not a validated Higgs measurement.

The workflow was stopped before authorization of full-data
unblinding. Numerical results and plots from failed
implementations must not be used as physics measurements.

## Key reports

- JFC_VALIDATION_REPORT.md
- repair_phase3/RECOVERY_AUDIT.md
- experiment_log.md
- ORIGINAL_COMMIT_LOG.txt

## References

- https://github.com/jfc-mit/jfc
- https://github.com/violatingcp/jfc/tree/jfc_lite
- https://github.com/violatingcp/h4l_agent_test
- https://training.nrp-nautilus.io/clariphy/
- https://nrp.ai/
- https://arxiv.org/abs/1706.09936

## Reproducibility

This is a sanitized snapshot of the original experiment.
Datasets, local credentials, external framework links,
and temporary agent worktrees are excluded.
The original Git history is archived separately.
