# Open Capability Index (OCI)

Independent, public-benchmark AI comparison and deliberately conservative composite methodology.

**Current status: 1.0-rc1 research preview — not an official complete ranking.** The default vertical chart is SpreadsheetBench 2 Verified (published task outcomes, 247 tasks). Each score links to its original source. The proposed 20-test OCI core has fixed weights totaling 100%, but only one candidate canonical protocol has been imported. Official composite ranks remain disabled until the protocol/coverage pilot is completed. Missing data is never imputed or counted as failure. Watchlist records are explicitly unverified and are not model-release claims.

## Website

- GitHub Pages: enable **Settings → Pages → Build and deployment → Source: GitHub Actions**, then run the Deploy OCI to GitHub Pages workflow.
- Local preview: run **python -m http.server 8000** from the repository root and visit http://localhost:8000.
- No API keys, external runtime dependencies, paid hosting or build tooling needed for the static site.

## Features

Vertical column charts, provider and access filtering, sourced result tables, model inspection, matched-protocol comparisons, custom category weights, benchmark directory, data downloads, cost exploration, local model filters, and versioned methodology. English and Hebrew RTL UI (source names and technical data stay in their original language), light/dark themes, responsive layout.

## Validation and updates

    node tests/engine.test.mjs
    node scripts/validate.mjs --export
    python scripts/import_results.py incoming.json
    python scripts/import_results.py incoming.json --apply
    node scripts/validate.mjs
    node scripts/validate.mjs --snapshot 2026-12-21

The scheduled GitHub Action generates a review queue from public Hugging Face model metadata. It does not assert new releases, automatically publish scores, or replace human protocol validation. Source results must be updated by reviewed PRs. Independent frontier-model evaluations may incur costs and are not performed by this free static site.

## Structure

- data/: versioned records, benchmark catalog, sources, model/provider registry, methodology and snapshots.
- src/: dependency-free deterministic scoring, validation, static interactive site.
- scripts/: historical seed, validation/exports, safe append-only importer, model-card discovery.
- docs/METHODOLOGY.md: formal method and limitations.
- CONTRIBUTING.md: provenance requirements and review process.

The source snapshots are hand-curated transcriptions of published numbers, not our own evaluations. Data source ownership/licensing remains with respective providers; no raw benchmark questions, answers, or restricted datasets are redistributed. Code is MIT-licensed.
