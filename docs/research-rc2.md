# OCI research release 1.0-rc2 (20 December 2026)

**Scope:** direct public source observations, not fresh OCI-run trials. This is a research ranking, not a complete, compute-matched intelligence index. No Artificial Analysis scores are used. The benchmark catalog includes candidates and historical/supplementary observations; not all catalog entries have measured public data. Model/configuration rows are not a deduplicated count of distinct model architectures.

## Fixed research score

Use the original absolute weights, with exactly four columns:
 
| Benchmark | Original points | Normalized research weight |
|---|---:|---:|
| GPQA Diamond, Epoch current protocol | 5 | 20% |
| SimpleQA Verified, Epoch current protocol | 5 | 20% |
| SpreadsheetBench 2 Verified, 247 Excel tasks | 6 | 24% |
| MathArena September 2026 arXiv competition, observed scores only | 9 | 36% |
| Sum | 25 | 100% |

For a model with all four eligible observations, research score = (5 GPQA + 5 SimpleQA + 6 Spreadsheet + 9 MathArena) / 25. No ranks on different subsets. No provider-specific weights. Model-native effort may differ; the spreadsheet uses an agent scaffold. MathArena marks some models as released after the competition; these have possible exposure/contamination, not proof that contamination occurred. This is a disclosed limitation of this public fixed-panel experiment. The full 20-column index keeps the original 100 points and remains unranked.

Two separate fixed profiles: recent releases = (6 Spreadsheet + 9 MathArena) / 15; science/factual = (5 GPQA + 5 SimpleQA) / 10. Neither is a substitute for the four-test score. These named panels are fixed in rc2; no per-model reweighting or selection of best scores. The score ranges are worst/best mathematical bounds under unknown scores, not confidence intervals. Partial observed scores are exploratory and not ranked.

## Sources and protocol audit

| Source | Import policy |
|---|---|
| [Epoch AI data](https://epoch.ai/benchmarks/use-this-data), [download](https://epoch.ai/data/benchmark_data.zip) | Direct `mean_score`, not best across scorers. Retain model version, real run date, log URL, standard error (percentage points, not CI). GPQA candidate after 2026-02-20; SimpleQA Verified candidate after 2026-08-27; earlier runs are distinct. Highest documented effort configuration first, then latest run date and stable identifier; not maximum score. Unknown effort excluded from canonical pool. Epoch's run configuration can differ by access route. Fallback Claude and explicit FP8 Modal variant kept separate; Kimi Together serving route is disclosed in source version. OTIS Mock AIME, MATH Level 5 and Epoch SWE-bench are supplemental. |
| [MathArena](https://matharena.ai/) | Freeze September arXiv table (`arxiv--september`) for current research panel; October and November tables are separate. Only cells with `data-predicted=no`; no expected-performance estimates. Reported CIs retained. Warning flags retained; DSH alternative harness not merged. |
| [SpreadsheetBench](https://spreadsheetbench.github.io/leaderboard/) | Original independent 247-task observed counts, common mini-swe-agent scaffold; exact build/budget still requires review. |
| [SWE-bench](https://www.swebench.com/) | Official leaderboard JSON from SWE-bench/swe-bench.github.io, retain system name, maintainer checked status and submission identifier; Verified/Lite/Multilingual/Multimodal are separate. Not model-only scores. |
| [BFCL](https://gorilla.cs.berkeley.edu/leaderboard.html) | Official `data_overall.csv`; FC vs prompt vs thinking retained, supplemental only. Includes historical models. |
| [LiveBench](https://github.com/LiveBench/livebench.github.io) | Dated v1 published 2026-06-25 table and categories, mean of exactly listed tasks per category. Distinct from LiveBench 2.0 (not imported as open). |
| [LiveCodeBench](https://livecodebench.github.io/leaderboard.html) | Public question-level leaderboard pass@1; fixed task intersection among models with at least 95% of the largest observed task count. Record task-ID-set SHA256 and count. Not mislabeled release_v6. |
| [LongBench V2](https://longbench2.github.io/) | Official historical table, direct and CoT kept separate. |
| [MMLU-Pro](https://github.com/TIGER-AI-Lab/MMLU-Pro) | Authors' historical README reported scores, not canonical. |
| [RULER](https://github.com/NVIDIA/RULER) | Published 32K and 128K per-length columns kept separately. No average involving missing lengths. |
| Pilot sources | Original Terminal-Bench, SpreadsheetBench, SWE-Pro, vendor scores and other visible evidence retained. Vendor results, unverified entries, imputed MathArena values and mixed/private or unaudited splits are never eligible. |

Epoch AI: *Capabilities & benchmarking*, accessed 20 December 2026, CC BY for Epoch's own results. Third-party benchmark material retains original licenses. Only factual aggregate scores and source identifiers are republished, not prompts, benchmark tasks, answers, private data or raw logs. Source-specific snapshot SHA256 hashes are stored in `data/sources.json`. Some source links change; hashes distinguish intended snapshots. Source-host publication does not establish that all tasks are public, nor does an archived result guarantee reproducibility. Only four candidate canonical test protocols are admitted into rc2's headline.

## Remaining gaps

No uniform coverage for all latest models: DeepSeek V4.1 Flash 1214 has a Spreadsheet and MathArena comparison but the current Epoch GPQA/SimpleQA observations are absent; GPT-6.3 Astra lacks Spreadsheet candidate. No model-specific missing-value penalty. Dedicated coding, tool use, multilingual, and long context are still undercovered in the four-test score. The supplementary results must not be interpreted as fully comparable. Not all requested companies have recent public benchmarks; watchlist items are not release claims. More exact model aliases, provider metadata, licenses, harness versions, compute-matched tracks and contamination checks need review.

The original core weights are frozen as in rc1. This candidate subset is the set of four original weighted tests with currently audited candidate evidence and a common observable protocol. Future additions must be versioned rather than silently changing rc2. This is not an assertion of comprehensive census-level coverage.

## Reproduction

Run `python scripts/research_import.py /path/to/frozen-source-directory` with pandas and lxml. The source directory must contain the saved files named in the script: Epoch archive extracted into `epoch/`, `math-sep.json`, `math-oct.json`, `math-nov.json` (public MathArena `/competition_tables/<competition-id>`), SWE leaderboard JSON, BFCL overall CSV, LiveBench v1 table and category JSON, LiveCodeBench public leaderboard JSON, LongBench HTML, MMLU-Pro README and RULER README. Obtain exact versions using provenance hashes; the scores and source snapshot hashes are already committed. Re-running against newer downloads is a new data revision, not reproduction of rc2.

Run `node tests/engine.test.mjs` and `node scripts/validate.mjs --export`. The site computes scores directly from the committed source records; it does not depend on an external runtime API. All data changes must pass validation before deployment.
