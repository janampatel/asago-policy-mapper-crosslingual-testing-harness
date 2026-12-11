# Example output

Real outputs of the harness, one folder per policy:

```
examples/
  guy-nhs/
    guy-nhs.pdf          the original policy, as published in upstream policy_examples
    report/
      <configuration>/   one folder per evaluation configuration, exactly as `asago-mt replay` writes it
```

## guy-nhs: Guy's and St Thomas' NHS Foundation Trust AI policy

[`guy-nhs.pdf`](guy-nhs/guy-nhs.pdf) is the original: *Artificial Intelligence (AI) IT Security
and Information Governance Policy*, version 1, effective June 2024. The upstream PDF has 9 of its
13 pages, and the upstream ground truth (122 risks) was made from the same 9 pages.

The harness tests it in up to six versions: the English original (the mapper's own conversion of
the PDF), German, French and Spanish translations, and two English paraphrases (light and heavy).
The translations and paraphrases were made and reviewed by models, not yet by people; every report
says so in its "Read with care" section.

| Configuration | Mapper | Mode | Versions | Runs per version | Chance-corrected agreement, EN vs other languages | Translation invariance violated (MR1) |
|---|---|---|---|---|---|---|
| [`llm-free_mapper-main`](guy-nhs/report/llm-free_mapper-main/report.md) | `main` @ `a2c94da` | LLM-free | 6 (incl. paraphrases) | 2 | 0.29 | 64–69%, failed |
| [`llm-free_ca4309a_defaults`](guy-nhs/report/llm-free_ca4309a_defaults/report.md) | `ca4309a` | LLM-free | 4 | 5 | 0.28 | 64–70%, failed |
| [`llm-free_ca4309a_no-cross-encoder`](guy-nhs/report/llm-free_ca4309a_no-cross-encoder/report.md) | `ca4309a` | LLM-free, no cross-encoder | 4 | 5 | 0.32 | 52–55%, failed |
| [`llm-free_ca4309a_multilingual-bi-encoder`](guy-nhs/report/llm-free_ca4309a_multilingual-bi-encoder/report.md) | `ca4309a` | LLM-free, multilingual bi-encoder | 4 | 5 | 0.41 | 46–65%, failed |
| [`llm-free_ca4309a_multilingual-bi-encoder_no-cross-encoder`](guy-nhs/report/llm-free_ca4309a_multilingual-bi-encoder_no-cross-encoder/report.md) | `ca4309a` | LLM-free, multilingual bi-encoder, no cross-encoder | 4 | 5 | 0.53 | 36–37%, failed |
| [`llm-free_ca4309a_multilingual-bi-encoder_equal-chunks`](guy-nhs/report/llm-free_ca4309a_multilingual-bi-encoder_equal-chunks/report.md) | `ca4309a` | LLM-free, multilingual bi-encoder, equal chunk sizes | 4 | 5 | 0.40 | 45–67%, failed |
| [`full-pipeline_llama-3.3-70b_ca4309a`](guy-nhs/report/full-pipeline_llama-3.3-70b_ca4309a/report.md) | `ca4309a` | full pipeline, Llama 3.3 70B | 4 | 1 | 0.53 | 31–41%, skipped (1 run) |
| [`full-pipeline_gpt-oss-20b_mapper-main`](guy-nhs/report/full-pipeline_gpt-oss-20b_mapper-main/report.md) | `main` @ `21bfcf2` | full pipeline, gpt-oss-20b (local vLLM) | 10 (all transformations) | 5 | 0.63 | 0–1%, failed (beyond rerun noise, p = 0.008) |

Further folders, made with the property-verification framework (every report above was also
regenerated with it, so each now has the property, stage, severity and semantic-validity sections):

| Folder | What it shows |
|---|---|
| [`guy-nhs/report/llm-free_mapper-main_transformations`](guy-nhs/report/llm-free_mapper-main_transformations/report.md) | `runs/guy-nhs-ir-m2`: languages, paraphrases, section reordering, formatting, clause deletion and addition, all on one catalogue; critical failures with their counterfactual results |
| [`guy-nhs/report/llm-free_mapper-main_sections`](guy-nhs/report/llm-free_mapper-main_sections/report.md) | `runs/guy-nhs-sections`: every section of six versions run on its own (section × version verdicts). `report.json` (12 MB) is not committed; rebuild it with the command below |
| [`guy-nhs/counterfactual`](guy-nhs/counterfactual/counterfactual.md) | section-swap counterfactuals for the critical losses: which section's wording causes which loss |

Start with `llm-free_mapper-main`: it is upstream's current code and the only configuration with
the paraphrases (paraphrase invariance, MR2, is violated for 40% of stable risks by the heavy
paraphrase and 11% by the light one). The `ca4309a` configurations are the ablations that locate the
cause in retrieval; the Llama run is the full pipeline, descriptive only with one run per language.

## What each configuration folder holds

| File | Open it to |
|---|---|
| `report.md` | **Start here.** The overview: headline numbers, metamorphic relations, key findings and caveats, the full experiment setup, the main results, glossary. Converts to PDF with `pandoc report.md -o report.pdf`. |
| `detailed_results.md` | Every table and every risk in full: statistics, loss stages, retention, each lost ground-truth risk with its evidence sentence in every language, explained losses. |
| `results.xml` | The metamorphic relations as JUnit test results, for CI systems. |
| `violations.jsonl` | One line per violation: which risk, lost or gained, in which version, at which pipeline stage. |
| `metrics.csv` | Every number in long form (`scope, intent, a, b, metric, value`), for spreadsheets or papers. |
| `report.json` | Everything, for scripts and the regression gate (1.4–7.5 MB). |

The loose scores of the `ca4309a` configurations use the catalogue snapshot of upstream `main`, a
slightly different catalogue from the one those runs used, so they are approximate; each of those
reports warns about it.

## Regenerating

The runs are not in git. With them in `runs/`, each folder is rebuilt by `asago-mt replay`, e.g.:

```bash
uv run asago-mt replay --runs runs/guy-nhs-ir-main \
  --cases benchmark/cases/cross-lingual/asago-policy-examples/guy-nhs \
  --out examples/guy-nhs/report/llm-free_mapper-main --eval-mode loose \
  --title "Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper main"
```

| Configuration | Runs folder |
|---|---|
| `llm-free_mapper-main` | `runs/guy-nhs-ir-main` |
| `llm-free_ca4309a_defaults` | `runs/guy-nhs-ir` |
| `llm-free_ca4309a_no-cross-encoder` | `runs/guy-nhs-ir-noce` |
| `llm-free_ca4309a_multilingual-bi-encoder` | `runs/guy-nhs-ir-mlemb` |
| `llm-free_ca4309a_multilingual-bi-encoder_no-cross-encoder` | `runs/guy-nhs-ir-mlemb-noce` |
| `llm-free_ca4309a_multilingual-bi-encoder_equal-chunks` | `runs/guy-nhs-ir-mlemb-eqchunk` |
| `full-pipeline_llama-3.3-70b_ca4309a` | `runs/guy-nhs-llama33` |
| `llm-free_mapper-main_transformations` | `runs/guy-nhs-ir-m2`, with `--counterfactual examples/guy-nhs/counterfactual/counterfactual.json` |
| `llm-free_mapper-main_sections` | `runs/guy-nhs-sections`, with `--cases benchmark/cases/clause-level/asago-policy-examples/guy-nhs` (strict scoring) |
| `guy-nhs/counterfactual` | `asago-mt diagnose report --plan benchmark/counterfactual/guy-nhs/plan.yaml --runs runs/guy-nhs-counterfactual --follow-runs runs/guy-nhs-ir-m2` |
