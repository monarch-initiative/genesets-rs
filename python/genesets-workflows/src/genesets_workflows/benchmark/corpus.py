"""Locate the curated corpus the evals read.

The corpus is ``curation/`` of monarch-initiative/genesets, checked out at the
commit pinned in the justfile (``just fetch-corpus`` writes it to ``.corpus/``).
Set ``GENESETS_CURATION`` to point the evals at another copy, such as a local
checkout of the curation repo.
"""

from __future__ import annotations

import os
from pathlib import Path

ENV_VAR = "GENESETS_CURATION"


def curation_dir(repo_root: Path) -> Path:
    """The ``curation/`` directory: ``$GENESETS_CURATION``, else ``<repo_root>/.corpus/curation``.

    >>> import os
    >>> os.environ.pop(ENV_VAR, None) and None
    >>> curation_dir(Path("/repo")).as_posix()
    '/repo/.corpus/curation'
    >>> os.environ[ENV_VAR] = "/elsewhere/curation"
    >>> curation_dir(Path("/repo")).as_posix()
    '/elsewhere/curation'
    >>> del os.environ[ENV_VAR]
    """
    override = os.environ.get(ENV_VAR)
    return Path(override) if override else repo_root / ".corpus" / "curation"
