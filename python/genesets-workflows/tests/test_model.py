"""The read-only benchmark model: YAML round trips, and (when the corpus is
fetched) that every curated set in the pinned corpus loads."""

from pathlib import Path

import pytest
import yaml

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


RECORDS = Path(__file__).parent / "data" / "curation"
ZHEN = RECORDS / "LIT_ZHEN_2026_PODOCYTE_ADR_DEPLETED.yaml"
UBE2I = RECORDS / "LIT_ATLAS_3778_WI38_UBE2I_KNOCKDOWN_DN.yaml"


def test_real_record_study_records():
    assert model.load_interpretation(ZHEN).study_records == ["PMID:42865039"]
    assert model.load_interpretation(UBE2I).study_records == []


@pytest.mark.parametrize(("path", "status"), [(ZHEN, "corrected"), (UBE2I, "not_stated")])
def test_real_record_correction_status(path, status):
    (analysis,) = model.load_interpretation(path).published_analyses
    assert analysis.correction_status == status


@pytest.mark.parametrize(("path", "note"), [
    (ZHEN, None),
    (UBE2I, "The Figure 6 analysis does not specify the reference gene universe used by DAVID."),
])
def test_real_record_flaws(path, note):
    (analysis,) = model.load_interpretation(path).published_analyses
    assert analysis.flaws == [model.AnalysisFlaw("background_not_reported", note)]


@pytest.mark.parametrize("path", [ZHEN, UBE2I], ids=lambda p: p.stem)
def test_real_record_roundtrip(path, tmp_path):
    """Dumping a real record keeps every field it had."""
    out = tmp_path / "rt.yaml"
    model.dump_interpretation(model.load_interpretation(path), out)
    assert yaml.safe_load(out.read_text()) == yaml.safe_load(path.read_text())


CORPUS = curation_dir(ROOT) / "genesets"


@pytest.mark.skipif(not CORPUS.is_dir(), reason="corpus not fetched (just fetch-corpus)")
def test_pinned_corpus_loads():
    paths = sorted(CORPUS.glob("*.yaml"))
    assert paths
    for path in paths:
        assert model.load_interpretation(path).associations, path
