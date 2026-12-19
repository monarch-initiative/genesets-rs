# Project Map

This repository holds three related surfaces:

| Surface | Main paths | Audience | Responsibility |
| --- | --- | --- | --- |
| Rust compute engine | `src/`, `Cargo.toml` | CLI users, workflow runners, library contributors | Load normalized gene set tables, build bitset indexes, compute enrichment and comparison results, write TSV or Parquet. |
| Python workflows | `python/genesets-workflows/` | Report authors, evaluators, data-prep users | Fetch public sources, prepare normalized inputs, run configured batches, summarize Parquet outputs, and launch local tools. |
| Eval explorer | `python/genesets-workflows/src/genesets_workflows/explorer/` | People triaging report outputs | Browse existing workflow report bundles in a local web UI. |

The Rust crate should stay focused on the compute model. GO, GOA, Reactome,
MyGeneSet, evidence-code policies, report layouts and web views are deliberately outside the Rust core because they change faster and
are easier to audit as files and workflow artifacts.

## Repository Layout

```text
src/
  Rust library and CLI implementation.
python/genesets-workflows/
  Python package for source prep, reports, the benchmark reader, and the local explorer.
evals/
  Small and parameterized eval definitions.
docs/src/
  mdBook documentation.
notebooks/
  Analysis notebooks that consume generated workflow artifacts.
```

## Release Boundaries

- `genesets-rs`: the Rust crate and CLI (`cargo install`).
- `genesets`: the Python bindings (`python/genesets-py`), published to PyPI.
- `genesets-workflows`: editable Python package for workflows and reports.
- docs: this mdBook, on GitHub Pages.

The curated GO-interpretation benchmark is a separate repository,
[monarch-initiative/genesets](https://github.com/monarch-initiative/genesets),
with its own validators and data releases. The evals here read it at a pinned
commit; see [Curated Benchmark](curation.md).
