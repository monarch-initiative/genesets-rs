import gzip

import pytest

from genesets_workflows.benchmark.ranking import read_ranking, sha256_file


def test_read_ranking_and_checksum(tmp_path):
    path = tmp_path / "r.rnk.gz"
    with gzip.open(path, "wt") as handle:
        handle.write("gene\tscore\nA\t3.0\nB\t-1.5\n")
    assert read_ranking(path) == {"A": 3.0, "B": -1.5}
    assert len(sha256_file(path)) == 64


@pytest.mark.parametrize(
    "body, message",
    [
        ("gene\tvalue\nA\t1\n", "header"),
        ("gene\tscore\nA\t1\nA\t2\n", "twice"),
        ("gene\tscore\nA\tinf\n", "non-finite"),
    ],
)
def test_read_ranking_rejects_malformed_files(tmp_path, body, message):
    path = tmp_path / "bad.rnk.gz"
    with gzip.open(path, "wt") as handle:
        handle.write(body)
    with pytest.raises(ValueError, match=message):
        read_ranking(path)
