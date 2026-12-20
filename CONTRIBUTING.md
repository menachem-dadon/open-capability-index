# Contributing

1. Search the registry; do not merge distinct releases, quantizations, effort levels, base/instruct models.
2. Add metadata to data/models.json and source information to data/sources.json. Unknown values remain absent; use watchlist status if not verified.
3. Submit an evidence record with source URL, observation date, benchmark version/split, actual metric, harness/effort, attempts, budget, precision and explicit unknowns. Do not cite AA-derived scores or impute missing values.
4. Run the importer dry-run, apply, then run tests and validation.
5. Open a PR linking original evidence. Maintainers verify protocol and eligibility; eligible=true is insufficient if protocol/version/metric/source do not match.
6. Preserve old results and snapshots. Report disputes via issues. Weight changes require independent methodology review.
