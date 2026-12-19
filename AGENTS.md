# AGENTS.md — orientation for agents and contributors

Guidance for working in this repo. Read this first, then the skills and READMEs it
points to. (Applies to any coding agent; Claude Code also auto-loads the skills in
`.claude/skills/`.)

## What this repo is

Fast ontology-aware gene set enrichment in Rust, plus the layers around it:

- **`genesets-rs`** (Rust, `src/`, `Cargo.toml`) — a fast Fisher-exact / GSEA /
  MGSA enrichment engine and CLI. Build with `cargo build --release`; the binary
  is `genesets-rs`. Benches in `benches/`, examples in `examples/`.
- **`python/genesets-py`** — PyO3 bindings, published to PyPI as `genesets`
  (abi3 wheels, built by `.github/workflows/python-wheels.yml` on release).
- **`python/genesets-workflows`** — a Python (uv) workflow layer: source prep
  (GO, Reactome, MyGeneset, chem2go), reports, the local explorer, and
  `genesets_workflows.benchmark`, a read-only loader for the curated benchmark.
- **`evals/`, `scripts/`, `notebooks/`, `paper/`** — evaluations, their prep and
  scoring scripts, analysis notebooks, and the paper.
- **`docs/`** — the mdBook (`book.toml`), published to GitHub Pages.

The curated GO-interpretation benchmark is **not** here. It lives in
[monarch-initiative/genesets](https://github.com/monarch-initiative/genesets),
with its schema, validators, drift migration, drafting tools and curation
skills. This repo must not depend on it, except that evals read its `curation/`
directory at a pinned commit: `just fetch-corpus` checks it out into
`.corpus/curation/` (set `GENESETS_CURATION` to use another copy).

## The workflow you'll most likely continue

| Task | Skill | Deep doc |
|---|---|---|
| Evaluate an enrichment method / GOA evidence variant vs the gold | `.claude/skills/evaluate-enrichment/SKILL.md` | `evals/iba_vs_benchmark/README.md` |

Curating or reviewing gene-set interpretations is done in
monarch-initiative/genesets, with its `curate-geneset` and
`review-curation-pr` skills.

## Conventions (this repo)

- **uv, never `requirements.txt`.** Python commands go through
  `uv run --project python/genesets-workflows …`.
- **`just` over raw commands.** Key targets: `just test` (Rust, bindings,
  workflows), `just rust-test`, `just py-test`, `just workflows-test`,
  `just fetch-corpus`, `just docs`.
- **No try/except cheating.** If something throws unexpectedly, fix the cause;
  don't wrap it to swallow the error.
- **Doctests are tests** — keep them green (`just workflows-test`).
- **Never commit a built extension** (`python/genesets-py/python/genesets/*.so`).
- **Releases**: publishing a GitHub release builds the wheels and uploads them to
  PyPI (the tag is the version). Don't cut one as a side effect of other work.

## The eval guardrail

The eval measures the gold; it must never refit it. `category` (biology) is the
scored authority. `recovery_status`/`insight` are curator judgments adjudicated
on GOA facts in the curation repo, never auto-updated to match a tool's output —
that would make recall-vs-gold circular. See the Guardrail section in
`evals/iba_vs_benchmark/README.md`. **If you are proposing gold edits to raise a
recall number, stop.**

When you report eval numbers, quote the corpus ref (`git -C .corpus rev-parse
HEAD`) and the GO release next to them.

## Gotchas

- Two GO versions are in play: OAK's `sqlite:obo:go` build (validation, in the
  curation repo) and the release `prepare_go_eval.py` downloads (eval). Pin the
  eval with `--go-release YYYY-MM-DD` and check the scorer's `eval GO version`
  line. The dated-release archive moved the human GAF to
  `annotations/gaf/HUMAN-uniprot.gaf.gz` in mid-2026; `go_release_urls()`
  resolves either layout.
- Non-human benchmark sets carry their own `taxon` and are scored per species by
  `scripts/run_model_organism_eval.py`; never put them in a `goa_human` run.
- Most ranked signatures (`curation/rankings/*.rnk.gz`) are rebuilt from recipes
  in the curation repo rather than committed; build them there before running
  `evals/gsea_benchmark`.
- This repo's history was split out of monarch-initiative/genesets on
  2026-12-19 with `git filter-repo`; older PR numbers in commit messages refer to
  that repository.
