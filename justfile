set shell := ["bash", "-euo", "pipefail", "-c"]

iba_bundle := "notebooks/generated/go_iba_impact_expression5000_diverse"
go5y_bundle := "notebooks/generated/go_impact_5y_expression5000_diverse"
contributes_bundle := "notebooks/generated/go_contributes_to_impact_expression4313_nongo"
default_bundles := iba_bundle + " " + go5y_bundle + " " + contributes_bundle
browser_port := "8765"

# List available recipes.
default:
    @just --list

# Stop a local explorer server on the default port.
browser-stop:
    @pids="$(lsof -tiTCP:{{browser_port}} -sTCP:LISTEN || true)"; \
      if [[ -n "$pids" ]]; then \
        echo "Stopping explorer server on port {{browser_port}}: $pids"; \
        kill $pids; \
      else \
        echo "No explorer server running on port {{browser_port}}"; \
      fi

# Open the web explorer for the default report bundles.
browser: browser-stop
    uv run --project python/genesets-workflows --extra explorer \
      genesets-workflows explore {{default_bundles}} --open --port {{browser_port}}

# Open the web explorer for the current GOA all-vs-IBA comparison.
browser-iba: browser-stop
    uv run --project python/genesets-workflows --extra explorer \
      genesets-workflows explore {{iba_bundle}} --open --port {{browser_port}}

# Open the web explorer for the 2021-vs-2026 GO/GOA comparison.
browser-go5y: browser-stop
    uv run --project python/genesets-workflows --extra explorer \
      genesets-workflows explore {{go5y_bundle}} --open --port {{browser_port}}

# Open the web explorer for the current GOA all-vs-no-contributes_to comparison.
browser-contributes: browser-stop
    uv run --project python/genesets-workflows --extra explorer \
      genesets-workflows explore {{contributes_bundle}} --open --port {{browser_port}}

# Open the web explorer for a specific report bundle.
browser-bundle bundle: browser-stop
    uv run --project python/genesets-workflows --extra explorer \
      genesets-workflows explore {{bundle}} --open --port {{browser_port}}

# --- Tests --------------------------------------------------------------------

wf := "uv run --project python/genesets-workflows"

# Run every test suite: Rust, Python bindings, workflows.
test: rust-test py-test workflows-test

# Rust unit, integration and doc tests.
rust-test:
    cargo test

# Build the `genesets` Python bindings (maturin, via the build backend) and run their tests.
py-test:
    cd python/genesets-py && uv run --isolated --no-project --with pytest --with . pytest tests -v

# genesets-workflows unit tests and doctests.
workflows-test:
    {{wf}} --with pytest pytest python/genesets-workflows/tests -v
    {{wf}} --with pytest python -m pytest --doctest-modules python/genesets-workflows/src/genesets_workflows/benchmark -v

# --- Curated benchmark (read at a pinned commit) -------------------------------

# The curated corpus lives in monarch-initiative/genesets; evals read its
# curation/ directory at this commit. Move it to a release tag when one exists.
corpus_repo := "https://github.com/monarch-initiative/genesets.git"
corpus_ref := "f7cf0719498b2e7db133711dbb46e08599785d0f"

# Sparse-checkout curation/ of the curated corpus at a pinned ref into .corpus/.
fetch-corpus ref=corpus_ref:
    rm -rf .corpus
    git clone --quiet --filter=blob:none --no-checkout --sparse {{corpus_repo}} .corpus
    git -C .corpus sparse-checkout set curation
    git -C .corpus checkout --quiet {{ref}}
    @echo "corpus at $(git -C .corpus rev-parse HEAD) in .corpus/curation ($(ls .corpus/curation/genesets/*.yaml | wc -l | tr -d ' ') sets)"

# --- Docs ----------------------------------------------------------------------

# Build the mdBook into book/.
docs:
    mdbook build

# --- Metabolite (chemical-to-GO) enrichment ----------------------------------

chem2go_dir := "evals/chem2go/generated/current"
human_gaf := "http://current.geneontology.org/annotations/goa_human.gaf.gz"

# Build chemical-to-GO tables (GO-plus definitions, Rhea, and the human enzyme bridge).
chem2go-prep gaf_url=human_gaf:
    uv run --project python/genesets-workflows genesets-workflows prepare-chem2go \
      --out-dir {{chem2go_dir}} --gaf-url {{gaf_url}}

# Normalize a metabolite list (HMDB, KEGG, ChEBI, ...) to canonical ChEBI ids.
chem2go-normalize input out:
    uv run --project python/genesets-workflows genesets-workflows normalize-chemicals \
      {{input}} --prep-dir {{chem2go_dir}} --out {{out}} --report {{out}}.report.tsv

# Run the chem2go smoke queries (TCA cycle, urea cycle) against every bridge.
chem2go-smoke:
    bash evals/chem2go/run_smoke.sh {{chem2go_dir}}

# Unit tests and doctests for the chemical layer.
chem2go-test:
    uv run --project python/genesets-workflows --with pytest pytest \
      python/genesets-workflows/tests/test_chem2go.py -v
    uv run --project python/genesets-workflows --with pytest python -m pytest --doctest-modules \
      python/genesets-workflows/src/genesets_workflows/chemid.py \
      python/genesets-workflows/src/genesets_workflows/sources/chem2go.py -v
