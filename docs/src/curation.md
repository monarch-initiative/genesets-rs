# Curated Benchmark

The curated GO-interpretation benchmark is maintained in its own repository,
[monarch-initiative/genesets](https://github.com/monarch-initiative/genesets).
Each curated YAML file there records what a non-GO gene set should mean in GO
terms: curator categories, confidence, specificity, recovery status, insight,
enrichment stats and literature evidence. That repository also holds the LinkML
schema, the validators, ontology-drift migration and the drafting tools; see its
`curation/README.md` for the curation workflow and schema.

This repository only reads the benchmark. The evals that score a method against
it (`scripts/score_method_vs_benchmark.py`, `evals/iba_vs_benchmark/`,
`evals/gsea_benchmark/`, `evals/model_organism_benchmark/`,
`evals/aigr_changeset/`) read `curation/` at a pinned commit:

```bash
just fetch-corpus          # sparse checkout of curation/ at the pinned ref, into .corpus/
just fetch-corpus <ref>    # another tag or commit
```

`genesets_workflows.benchmark` loads the YAML for the scorers. To score
against a local checkout of the curation repo instead, point
`GENESETS_CURATION` at its `curation/` directory.

Most ranked signatures (`curation/rankings/*.rnk.gz`) are rebuilt from their
recipes rather than committed. To run the ranked-signature eval, build them in
a checkout of the curation repo (`just curate-build-rankings`) and point
`GENESETS_CURATION` at it.
