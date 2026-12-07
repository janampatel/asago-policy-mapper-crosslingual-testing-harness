# Vendored data

`risk_to_category.sssom.tsv` is copied unchanged from
[asago-policy-mapper](https://github.com/asago-ai/asago-policy-mapper)
`src/asago_policy_mapper/data/risk_to_category.sssom.tsv` at commit `ca4309a` (identical on `main`
as of 2026-11-25). It maps specific risks to category-level risks (NIST AI RMF, OWASP Top 10 for LLM,
OWASP ASI, AILuminate) and is what upstream's `asago-policy-mapper eval` uses for its category-level
scores. Licence: CC BY 4.0 (declared in the file's header).

sha256: `58b785f28970360563f62eaebee364541bb25053b1df88b19ce34309e0423acb` (checked in the tests).

`catalogue_graph.json` is a snapshot of the risk catalogue's structure for the loose evaluation mode,
made with `asago-mt catalogue-snapshot` from the environment of asago-policy-mapper `main` @ `a2c94da`
(ai-atlas-nexus 1.2.5, runner catalogue ID `0b9880752d7c`). It holds, per risk: name, taxonomy,
group (`isPartOf`), the SKOS mappings, and whether the mapper can output it (taxonomies the mapper
excludes are marked); per risk group its name; and for each risk the 25 most similar risks with
cosine ≥ 0.6 between `name: description` embeddings from `sentence-transformers/all-MiniLM-L6-v2`
(chosen to differ from the mapper's own retrieval model, so closeness is not judged by the model
under test). Source data: [AI Atlas Nexus](https://github.com/IBM/ai-atlas-nexus), Apache-2.0.
