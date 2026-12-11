# Findings: cross-lingual consistency on the Guy's and St Thomas' AI policy

Mapper: asago-policy-mapper @ `ca4309a`. Catalogue: ai-atlas-nexus @ `c7a5304` (535 risk IDs the
mapper can output after its taxonomy filter; 414 index entries with variants collapsed).
Input: `guy-nhs` family: English (the mapper's own PDF conversion, cleaned of page-break
artefacts) and German, French and Spanish translations, line-aligned and independently
model-reviewed (not yet human-reviewed). Upstream ground truth: 122 risk IDs. Runs: 5 per
language per configuration. Full reports, one folder per configuration: [`examples/guy-nhs/report/`](../examples/README.md).

## 1. LLM-free mode (retrieval only), mapper defaults

`reports/guy-nhs-ir/`. Query generation, judge and grounding off, everything else default.

- **Reruns are identical** (Jaccard 1.00): retrieval is deterministic.
- **English vs the other languages: Jaccard 0.33** (chance-corrected 0.28). All six language
  pairs show a significant language effect (exact permutation test, p = 0.008, the minimum
  possible with 5 runs). 87 risks differ significantly between at least two languages (Fisher,
  Benjamini–Hochberg q ≤ 0.05).
- **Gold recall drops outside English:** EN 0.25, DE 0.19, ES 0.15, FR 0.12.
- Example: `control-override (safety/privacy filters)`, in the upstream gold, is found in every
  EN and DE run and in no ES or FR run.
- The non-English versions agree with each other (ES–FR 0.68, DE–ES 0.60) far more than with
  English (≈ 0.3). One explanation, not yet tested: English-only models fall back to the same
  generic matches for any text they read poorly.

## 2. Where it comes from: four English-bound parts of retrieval

At `ca4309a` the retrieval path has four components tied to English:

1. **Chunking** sizes chunks with the `all-MiniLM-L6-v2` tokenizer (English WordPiece). The
   translations are only 6–14 % longer in characters but 1.8–1.9× longer in tokens, so DE/FR/ES
   are cut into 31–33 chunks against 20 for EN (913–1040 vs 1416 characters per chunk). Each
   chunk gets 50 retrieval candidates, so non-English inputs get ~65 % more retrieval slots.
2. **The default bi-encoder** `all-mpnet-base-v2` is English-trained; median embedding distance
   of the final risks is 0.43 for EN and 0.51–0.59 for the other languages.
3. **The default cross-encoder** `ms-marco-MiniLM-L-12-v2` (English) re-ranks candidates
   before the top 10 per chunk are accepted.
4. **BM25** matches the chunk text lexically against the English catalogue. Share of final risks
   with a BM25 match: EN 72 %, DE 94 %, ES 31 %, FR 35 %. With `--no-cross-encoder` (as in the
   documented OpenAI setup) candidates must reach an RRF score of 0.015; a risk found by only one
   of the two rankings passes only at rank ≤ 6, by both at rank ≤ ~73.

## 3. Ablations (LLM-free, 5 runs per language each)

English vs other languages, Jaccard (chance-corrected in brackets):

| Retrieval setting | Jaccard | gold recall EN / DE / ES / FR | risks per run EN / DE / ES / FR |
|---|---|---|---|
| defaults (EN bi-encoder + EN cross-encoder) | 0.33 (0.28) | 0.25 / 0.19 / 0.15 / 0.12 | 61 / 82 / 49 / 40 |
| no cross-encoder | 0.47 (0.32) | 0.57 / 0.72 / 0.62 / 0.70 | 157 / 285 / 234 / 216 |
| multilingual bi-encoder | 0.44 (0.41) | 0.30 / 0.19 / 0.11 / 0.12 | 77 / 60 / 32 / 43 |
| multilingual bi-encoder, no cross-encoder | **0.64 (0.53)** | 0.66 / 0.72 / 0.57 / 0.67 | 194 / 250 / 161 / 212 |
| multilingual bi-encoder, chunk sizes equalised* | 0.43 (0.40) | 0.30 / 0.16 / 0.09 / 0.12 | 77 / 55 / 31 / 42 |

Multilingual bi-encoder: `sentence-transformers/paraphrase-multilingual-mpnet-base-v2`.
\* Diagnostic only: `--chunk-max-tokens` scaled per language by the token ratio (EN 512, DE 968,
FR 927, ES 942) so every language gets 20 chunks; the configurations then differ by language.

Reading:

- **The embedding model matters most.** A multilingual bi-encoder raises chance-corrected
  agreement from 0.28 to 0.41.
- **The English cross-encoder hurts once the embeddings are multilingual** (0.41 → 0.53 when it
  is removed). Without the chance correction, dropping the cross-encoder looks like a large gain
  even with English embeddings (0.33 → 0.47), but most of that comes from returning 2–3× more
  risks; corrected, it is 0.28 → 0.32.
- **Chunk count is not the main driver** once embeddings are multilingual: equalising chunk sizes
  changed agreement by −0.01.
- In the best setting, gold recall is close to even across languages (0.57–0.72), but outputs
  are large and precision is 0.35–0.44; the LLM grounding stage is what normally prunes them.
- Still, 186 risks differ significantly in the best setting: retrieval stays language-sensitive.

## 4. Full pipeline (local Llama 3.3 70B)

`reports/guy-nhs-llama33/`. One run per language (104–134 min each, 7.7 GPU-hours and 3.6 M
tokens in total), so there is no rerun baseline and no statistical verdict: the numbers are
descriptive. Same retrieval as the documented setup (`--no-cross-encoder`), English bi-encoder.

| Pair | Jaccard | chance-corrected |
|---|---|---|
| en vs de | 0.69 | 0.57 |
| en vs fr | 0.68 | 0.57 |
| en vs es | 0.59 | 0.45 |
| de vs fr | 0.65 | 0.52 |
| de vs es | 0.57 | 0.40 |
| es vs fr | 0.52 | 0.36 |
| **en vs others** | **0.65** | **0.53** |

- **Much more consistent than retrieval alone** (LLM-free defaults: 0.33 / 0.28), about as
  consistent as the best LLM-free ablation, but with an English bi-encoder.
- Output sizes are similar: 222 / 245 / 219 / 209 risks (EN / DE / ES / FR).
- Differing risks were lost in retrieval (64 %), grounding (20 %), variant grounding (15 %) and
  post-processing (1 %). Grounding and variant grounding, which only the full pipeline runs, now
  account for about a third of the losses; for ES, variant grounding alone is 21 %.
- Llama wrote its generated queries **in the input's language** for every language (the deck's
  Part 1 saw English queries for non-English input with its OpenAI model).
- Share of final risks with a BM25 match: EN 100 %, DE 87 %, ES 67 %, FR 67 %.

### 4.1 Full pipeline with a rerun baseline (gpt-oss-20b, mapper `main`)

[`examples/guy-nhs/report/full-pipeline_gpt-oss-20b_mapper-main`](../examples/guy-nhs/report/full-pipeline_gpt-oss-20b_mapper-main/report.md).
Mapper `main` @ `21bfcf2`, `openai/gpt-oss-20b` (revision `6cee5e8`) served locally by vLLM on
one L40S, mapper defaults except `--no-judge --no-expand-siblings --no-causal-synthesis` (in
query-gen mode the judge only sees fallback chunks). All 10 versions, 5 runs each: 50 runs, none
failed, 79 M tokens. English bi-encoder, as in section 4.

| Version | Rerun agreement | Agreement with `en` | ΔJ [95 % CI] |
|---|---|---|---|
| `en` | 0.73 | – | – |
| `de` | 0.69 | 0.67 | 0.045 [0.016, 0.075] |
| `es` | 0.72 | 0.69 | 0.043 [0.019, 0.067] |
| `fr` | 0.71 | 0.69 | 0.039 [0.013, 0.068] |
| `en/para_light` | 0.67 | 0.68 | 0.023 [−0.005, 0.051] |
| `en/para_heavy` | 0.67 | 0.65 | 0.050 [0.031, 0.070] |

- **The translations agree with English about as much as the English paraphrases do**, and only a
  little less than reruns of the same text (EN vs others 0.68, 0.63 chance-corrected). The
  language effect is small (ΔJ ≈ 0.04, within the 0.05 tolerance) but detectable: the
  permutation test rejects (p = 0.008, the smallest possible with 5 runs) for translations and
  paraphrases alike.
- **The LLM stages undo the chunking difference.** Chunking still fails for DE/ES/FR (33/33/31
  chunks vs 20), but retrieval and grounding pass or are inconclusive (stage-level table).
- Most differing risks drop out at grounding (60 %), then retrieval (27 %) and variant grounding
  (14 %); grounding also accounts for most losses between reruns of the same English text.
- The properties still fail on **critical recall** (0.80–0.86, the property asks for 1.0); the
  English paraphrases fail the same way, and an English rerun keeps 85 % of the risks.
- gpt-oss wrote its generated queries **in English** for every language (Llama in section 4 wrote
  them in the input's language).
- Grounding often hit truncated output (mapper `output_truncated` incidents, recovered by
  shortening the prompt): 3.4 per run for EN, 12.8 DE, 12.2 ES, 6.4 FR. One run
  (`en/add_5_7`, run 5) fell back to per-chunk retrieval for one chunk after query generation
  was truncated.

## 5. Against the upstream ground truth

Scored per run exactly like upstream `asago-policy-mapper eval` (exact risk IDs; pass = recall
≥ 0.80 and precision ≥ 0.60), averaged over runs. The ground truth (122 risks) was made for the
English PDF and is shared by every language version.

| Setting | recall EN / DE / ES / FR | precision EN / DE / ES / FR | passing runs | GT risks: in every language / lost in translation / missed everywhere |
|---|---|---|---|---|
| LLM-free, defaults | 0.25 / 0.19 / 0.15 / 0.12 | 0.49 / 0.28 / 0.37 / 0.35 | 0 of 20 | 10 / 20 / 83 |
| LLM-free, multilingual bi-encoder, no cross-encoder | 0.66 / 0.72 / 0.57 / 0.67 | 0.42 / 0.35 / 0.44 / 0.39 | 0 of 20 | 61 / 20 / 22 |
| Full pipeline, Llama 3.3 (1 run per language) | 0.80 / 0.84 / 0.74 / 0.71 | 0.44 / 0.42 / 0.41 / 0.41 | 0 of 4 | 70 / 27 / 13 |
| Full pipeline, gpt-oss-20b, `main` (5 runs per language) | 0.69 / 0.68 / 0.67 / 0.69 | 0.66 / 0.64 / 0.63 / 0.65 | 0 of 20 | 65 / 18 / 24 |

- With gpt-oss-20b on `main` (section 4.1) precision clears the bar in every language and recall
  is what fails; the bullets below are about the other settings.
- **Precision is what fails the upstream bar everywhere**, in English too. With the full pipeline
  and in the no-cross-encoder settings the mapper returns about 1.6–2.3 times as many risks as the
  ground truth lists; with LLM-free defaults it returns fewer (40–82 per run) but half or more of
  them are not in the ground truth.
- In LLM-free mode the ground-truth risks lost in translation are mostly privacy and data risks
  (unauthorized disclosure of health, financial, biometric data and PII; personal information in
  prompts; membership inference). English finds the *disclosure* variants while German and Spanish
  find the sibling *collection* variants from the same evidence.
- With the full pipeline, 27 ground-truth risks are found in English but lost in at least one
  other language, most often in ES and FR: misinformation, social engineering, network intrusion,
  academic dishonesty and unrepresentative data are lost in both; ES loses three
  membership-inference/model-inversion variants at variant grounding.
- The report lists, for every lost ground-truth risk, the stage where it was lost, the ground
  truth's evidence quote and the matching line in each language (`reports/*/detailed_results.md`, section
  "Correctness against the ground truth").

## 6. Suggestions for the mapper (to discuss with asago)

- Use a multilingual default bi-encoder (or document that non-English input needs one).
- Make the cross-encoder multilingual or skip it for non-English input.
- Size chunks in characters or with the bi-encoder's own tokenizer, not an English WordPiece one.
- Consider translating the catalogue (or the chunk) for BM25, or down-weighting BM25 for
  non-English input; and record the language and the catalogue size in the trace.

## 7. Caveats

- Translations are machine-made with an independent model review; a human bilingual review is
  still needed before these numbers are reported externally.
- One policy only; the upstream PDF lacks its appendices (pages 10–13).
- LLM-free mode measures retrieval only; the documented setup uses OpenAI embeddings
  (`text-embedding-3-large`, multilingual) and an LLM grounding stage, which may close much of the
  gap. That is the next thing to measure.
