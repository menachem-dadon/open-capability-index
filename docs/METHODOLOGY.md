# OCI methodology — full index and original pilot (2026-12-20)

**Current research release:** [1.0-rc2 research audit](research-rc2.md) supersedes rc1 coverage statements below. It calculates a four-test fixed-panel score using 25 of the original 100 points; the full 20-test methodology and weights remain unchanged. The documents retain the pilot context for auditability.

## Scope and limitations

OCI is an auditable capability composite, not a scientific measure of intelligence. A coding agent is not identical to its model. Source-reported systems with heterogeneous scaffolds are not equivalent model measurements. Maximum capability, standard effort, equal-budget and agent-system profiles are distinct; initial canonical coverage is only a candidate maximum-effort SpreadsheetBench protocol. Native "max" differs by provider.

The twenty proposed weights are 20% coding, 20% agents, 18% reasoning, 15% knowledge, 12% work/instructions, 5% factuality, 5% long context and 5% multilingual. See machine-readable benchmarks.json for exact weights. This prerelease is not a final protocol freeze.

## Inclusion rules

A scored task set and grading criteria must be accessible for independent inspection and reproducibility, with permission to use. Public results alone do not establish openness. Record exact model revision/precision, dataset version/split, metric, harness/build, prompt, attempts/seeds, tool access, inference budget and effort; verify against canonical protocol and source. Keep vendor claims evidence-only. Never import AA-derived values, including references in model cards. Never choose the maximum of repeated runs; multiple eligible runs require predeclared aggregation and one canonical record. Raw percentages are not interchangeable with Elo or subjective preferences. Avoid double-counting correlated benchmark variants.

Full HLE-Diamond mixed-modality results are not the text-only core split; MathArena expected performance uses imputation and is never used in OCI; ARC's official leaderboard uses semi-private splits, so public scores must be obtained separately. SWE-bench Pro V2 full board has mixed harnesses/budgets; no canonical score admitted. Terminal-Bench 4.1 board mixes agents and revisions; display separately, never silently recombine.

The one pilot-admitted candidate is SpreadsheetBench 2 Verified's exact 247-task mini-swe-agent Excel max-effort task-outcome panel. Precise harness build and budget details still require audit. No production rank exists while status is pilot.

## Formula

Weights w_i in percentage points sum to 100. Scores s_i in [0,100]. For the eligible observed subset O:
- S = sum(i in O) w_i*s_i/100
- C = sum(i in O) w_i
- Observed mean = 100*S/C, undefined if C=0
- Possible full score bounds = [S, S+100-C]

This is a missing-data feasibility interval, not a confidence interval. Genuine measured zeros are retained. An official score requires full coverage and final methodology. A provisional label requires at least 75% total coverage and 50% of every contributing category; still not an official rank. Do not rank models with different coverage by observed means. Matched comparisons use only the common observed intersection, with original total weight explicitly shown. Custom weights are normalized within categories and never become official scores.

Reported per-test intervals are preserved as source values; no unsupported uncertainty estimates. Use bootstrap or repeated-task analysis only with raw task data and defined design.

## Governance

Before final v1: audit reproducibility and coverage across model families/sizes; test saturation, contamination risk, covariance and sensitivity to predeclared alternative weights; publish eligibility criteria before assessing which vendor wins. Freeze exact versions, harnesses and weights. Updates require explicit version changes. Keep snapshots; correct transcription errors via PRs and new snapshots, not silent rewrites. Do not tune weights to favor providers.

## Not yet done

No independent runs, exhaustive result coverage, final protocol audit, fully automated cross-site score collector, or verified equal-budget rank exist yet. Some records are watchlist placeholders, not verified model releases. Official rank intentionally empty. The explorer offers sourced comparisons without unsupported claims.
