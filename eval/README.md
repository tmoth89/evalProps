# Model evaluation

The benchmark contains eight tasks covering calculations, source interpretation, geographic aggregation, misuse of proxy measures, and cost-record design. `tasks.jsonl` contains model-facing prompts and evidence excerpts. `rubric.jsonl` contains answer keys and weighted grading criteria; keep it out of model prompts.

## Run the Promptfoo benchmark

The configured providers use Ollama locally. Install Ollama, Node.js/npm, and the Promptfoo version you want to use. Start the Ollama service, then download the configured model tags:

```bash
ollama pull qwen3:4b
ollama pull gemma3:4b
ollama pull llama3.2:3b
```

Prepare Promptfoo's test cases from `tasks.jsonl` and run the benchmark from the repository root:

```bash
python3 eval/prepare_promptfoo.py
npx promptfoo@0.125.1 eval -c eval/promptfooconfig.yaml -j 1 --output eval/results.json
```

The configuration uses temperature 0 and a 768-token output limit. It runs one request at a time and unloads each model after its request. The run writes raw responses, provider labels, scores, and metadata to the output file. Use a new output filename for each run if you want to preserve prior evidence. The recorded runs and their audit notes are in [model-run-report.md](model-run-report.md).

## Score saved outputs

For outputs from another runner, save one JSON object per task in a JSONL file with `task_id` and `output` fields, then run:

```bash
python3 eval/score_outputs.py eval/outputs.jsonl
```

The scorer checks numerical tolerances and required concepts against the rubric, prints criterion-weighted scores by task, and reports an overall score. Its text matching is heuristic: it can miss correct paraphrases and reward keyword matches that do not establish sound reasoning. Review responses manually before treating the scores as a model ranking.

## Files

- `tasks.jsonl` — prompts and model-safe evidence
- `rubric.jsonl` — weighted answer criteria; do not include in model prompts
- `promptfooconfig.yaml` — local Ollama providers and Promptfoo assertions
- `prepare_promptfoo.py` — converts benchmark tasks into Promptfoo test cases
- `promptfoo_assert.py` — Promptfoo scoring assertion
- `score_outputs.py` — standalone JSONL scorer
- `results.json` and `results-final-fresh.json` — saved raw run evidence
- `model-run-report.md` — run settings, aggregate results, and human audit

`results-final.json` was produced by a cache-only command and is not an independent model run.
