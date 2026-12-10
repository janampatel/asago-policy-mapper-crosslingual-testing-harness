# Architecture: current state and target

The harness started as a cross-lingual metamorphic test of the asago Policy Mapper. It is being
turned into a property-driven behavioural verification framework for partly AI-based pipelines.
Cross-lingual consistency is its first case study. This page says which parts exist and which
parts are planned. The semantics of the verdicts are in
[verification-spec.md](verification-spec.md).

## Pipeline

```text
Property specification            properties/spec.py              (Milestone 1: done)
        │
Transformation / relation         schema.py RelationKind, directed  (Milestone 2: done)
        │                         relations, ExpectedEffect;
        │                         transformations/ registry and
        │                         generators; benchmark mutate
Semantically related inputs       benchmark/ cases; clause-level    (Milestone 4: done)
        │                         equivalence reviews (review.py)
        │
Pipeline executions               runner.py → runs/<case>/<run>/
        │
Execution traces                  adapters/policy_mapper.py → RunTrace
        │
   ┌────┴─────────────────────────┐
Property oracle                Stage observations and properties (M5)
properties/oracle.py           localise.py (first observed loss stage)
properties/evidence.py         analysis.py stage attribution, retention
properties/risk_presence.py
   │                              │
Statistical verification       Counterfactual diagnosis: section swap (M5)
stats.py: bootstrap, Wilson,
Newcombe; permutation, Fisher, BH
   └────┬─────────────────────────┘
        │
Report                            analysis.py → report.json → report.md, detailed_results.md,
                                  results.xml, violations.jsonl, metrics.csv
Gates                             gate.py: regression gate (exists); property gate (Milestone 7)
```

## Modules

| Module | Role | Since |
|---|---|---|
| `schema.py` | Cases, context vector, gold labels, sibling relations (`RelationKind`: invariant, changes, superset, subset); M2: direction, `ExpectedEffect`, `TransformationRef`, loader checks | original, M2 extends |
| `adapters/policy_mapper.py` | The only module that knows the mapper's trace format | original |
| `runner.py`, `runs.py` | Run the mapper N times per case; find traces for replay | original |
| `metrics.py` | Jaccard, chance-corrected Jaccard, stable sets, pairings | original |
| `stats.py` | Permutation test, Fisher + BH (evidence); **bootstrap, Wilson and Newcombe intervals** | M1 adds intervals |
| `properties/spec.py` | `PropertySpec`, `Tolerance`, `StatisticalSpec`, `Verdict`, built-in properties, YAML loader | M1 |
| `properties/evidence.py` | J_rerun, J_cross, ΔJ, retention and violation rate over two groups of runs, with bootstrap intervals | M1 |
| `properties/risk_presence.py` | Risk presence probabilities and their differences | M1 |
| `properties/oracle.py` | PASS / FAIL / INCONCLUSIVE from evidence and tolerance (invariance) | M1 |
| `properties/aggregate.py` | Results across policies, policy as the unit | M6 |
| `sections.py` | Section units, section-level cases, attribution of risks to sections, section swap | M5 |
| `diagnosis.py` | Counterfactual section-swap plan and evaluation (`asago-mt diagnose`) | M5 |
| `properties/stages.py` | Stage-level invariance: chunking, retrieval, judge, grounding, final | M5 |
| `clauses.py` | Clauses of a policy text and their alignment between versions | M4 |
| `review.py` | Semantic-equivalence reviews: model, import from logs, construction, template, validity status | M4 |
| `severity.py` | Severity policies per domain: levels, weights, requirements, provenance; lookup by risk, variant suffix, group | M3 |
| `properties/severity_checks.py` | Critical recall, high-risk recall, severity-weighted recall and Jaccard; the critical-recall check | M3 |
| `properties/agreement.py` | Exact, taxonomic, semantic, group (theme) and downstream agreement, with seeded chance levels | M3 |
| `properties/relations.py` | Containment, expected effect, changes; `evaluate_relation` for every relation kind | M2 |
| `transformations/base.py` | Transformation registry: meaning preservation, relation, method, MR id | M2 |
| `transformations/generators.py` | Deterministic generators (reorder, formatting, clause delete/add); expected effect from ground truth | M2 |
| `benchmark.py` | Family builder (directed relations, derived gold), `mutate_policy`, reproducibility check | M2 extends |
| `analysis.py` | Every measure; `verify_properties()` adds `report.json → properties` | M1 adds properties |
| `localise.py` | First pipeline stage at which a risk was observed to disappear (not causal) | original |
| `gold_eval.py`, `catalogue_graph.py` | Ground-truth scoring, strict and loose | original |
| `report.py`, `summary_report.py`, `exports.py` | Markdown reports and machine-readable exports | M1 adds property sections |
| `gate.py` | Regression gate against a stored baseline (`gate`, `gate-regression`) | original |
| `property_gate.py` | Property gate: required verdicts, provisional policy, verdict ratchet (`gate-property`) | M7 |

## Compatibility rules

* `asago-mt run`, `replay`, `gate`, `render` and `benchmark verify` keep their behaviour.
  Additions: `replay --properties FILE` (M1), `benchmark mutate` (M2), and `benchmark verify`
  also checks that transformed versions regenerate from their provenance (M2).
* Severity checks run only for cases whose domain has a policy in `--severity-dir`; agreement
  levels are added as evidence. Neither changes any other check's verdict (M3). With
  `--severity-fallback uniform`, cases without a policy get equal-weight severity evidence and
  no critical-recall check; the default (`none`) leaves reports as before.
* Meaning-changing (*derived*) cases are split off when the analysis starts. They never reach
  the invariant analysis, so its numbers do not change when such cases are added.
* Every key that `report.json` had before Milestone 1 keeps its meaning and value. New
  information is added under `properties` and as two new fields on each metamorphic relation
  (`property_id`, `property_verdict`).
* `results.xml`, `metrics.csv` and `violations.jsonl` are unchanged. They still report the
  earlier metamorphic-relation status until the property gate exists.
* Older `report.json` files without `properties` still render.
* `tests/test_property_verification.py` reproduces the guy-nhs LLM-free example report's
  consistency, statistics, outputs and metamorphic relations exactly, from the per-run risk
  sets in `tests/fixtures/guy-nhs-ir-final-sets.json`.

## Target layout (not a requirement to reorganise now)

The development plan sketches packages for `transformations/`, `statistics/`, `diagnosis/`,
`benchmark/`, `metrics/` and `reports/`. Modules move there only when a milestone needs the
split. `properties/` is the first of them.
