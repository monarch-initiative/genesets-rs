"""Read the ranked-signature files a ranked interpretation points at.

A ranked interpretation's ``ranking`` block names a gzip-compressed two-column
TSV (``gene``, ``score``). The checks that tie a file to its interpretation live
with the corpus, in monarch-initiative/genesets.
"""

from __future__ import annotations

import gzip
import hashlib
import math
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_ranking(path: Path) -> dict[str, float]:
    """Read a gzipped `gene<TAB>score` TSV with that header into a dict.

    Raises ValueError on a wrong header, a malformed or non-finite score, or a
    gene listed twice.
    """
    scores: dict[str, float] = {}
    with gzip.open(path, "rt") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        if header != ["gene", "score"]:
            raise ValueError(f"{path}: header must be 'gene<TAB>score', got {header}")
        for line_number, line in enumerate(handle, start=2):
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 2 or not fields[0]:
                raise ValueError(f"{path}:{line_number}: expected two columns")
            gene, raw = fields
            score = float(raw)
            if not math.isfinite(score):
                raise ValueError(f"{path}:{line_number}: non-finite score for {gene}")
            if gene in scores:
                raise ValueError(f"{path}:{line_number}: {gene} listed twice")
            scores[gene] = score
    return scores
