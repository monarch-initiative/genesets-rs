"""Read-only access to the curated GO-interpretation benchmark.

The benchmark itself (one YAML per gene set, plus memberships and rankings) is
curated in https://github.com/monarch-initiative/genesets and read by the evals
here at a pinned commit (``just fetch-corpus``). This package only reads it: the
validators, drift migration and drafting live with the corpus.
"""

from __future__ import annotations

__all__ = ["corpus", "model", "ranking"]
