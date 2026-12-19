"""The read-only benchmark model: YAML round trips, and (when the corpus is
fetched) that every curated set in the pinned corpus loads."""

from pathlib import Path

import pytest

from genesets_workflows.benchmark import model
from genesets_workflows.benchmark.corpus import curation_dir

ROOT = Path(__file__).resolve().parents[3]

EXAMPLE = """\
gene_set_id: LIT:EXAMPLE_UP
gene_set_name: EXAMPLE_UP
taxon: {id: NCBITaxon:9606, label: Homo sapiens}
associations:
- term: {id: GO:0071456, label: cellular response to hypoxia}
  seed_source: curator_added
  category: core_process
  recovery_status: annotation_supported
  insight: confirmatory
  evidence:
  - reference: PMID:15994302
    supports: SUPPORT
published_analyses:
- reference: PMID:28968740
  tool: ErmineJ 3.0
  analysis_role: reanalysis
  membership_size: 202
  reported_terms:
  - reported_label: cellular response to hypoxia
    term: {id: GO:0071456, label: cellular response to hypoxia}
    p_adjust_corrected: 0.001
  - reported_label: a retired term
    reported_id: GO:0061418
"""


@pytest.fixture
def example(tmp_path: Path) -> Path:
    path = tmp_path / "LIT_EXAMPLE_UP.yaml"
    path.write_text(EXAMPLE)
    return path


def test_load(example):
    interp = model.load_interpretation(example)
    assert interp.gene_set_id == "LIT:EXAMPLE_UP"
    assert interp.taxon.id == "NCBITaxon:9606"
    (assoc,) = interp.associations
    assert (assoc.term.id, assoc.category, assoc.insight) == ("GO:0071456", "core_process", "confirmatory")
    (analysis,) = interp.published_analyses
    hypoxia, retired = analysis.reported_terms
    assert hypoxia.term.id == "GO:0071456"
    assert retired.term is None


def test_roundtrip_drops_none(example, tmp_path):
    interp = model.load_interpretation(example)
    out = tmp_path / "rt.yaml"
    model.dump_interpretation(interp, out)
    assert "null" not in out.read_text()
    assert model.load_interpretation(out) == interp


CORPUS = curation_dir(ROOT) / "genesets"


@pytest.mark.skipif(not CORPUS.is_dir(), reason="corpus not fetched (just fetch-corpus)")
def test_pinned_corpus_loads():
    paths = sorted(CORPUS.glob("*.yaml"))
    assert paths
    for path in paths:
        assert model.load_interpretation(path).associations, path
