# Starter evaluation

The benchmark currently has eight tasks spanning calculation, source interpretation, aggregation judgment, proxy misuse, and cost-record design. `tasks.jsonl` contains model-facing prompts and source excerpts. `rubric.jsonl` contains answer keys and weighted grading criteria; do not include it in a model prompt.

## Run a model and score outputs

Save one JSON object per task in `outputs.jsonl`, with fields `task_id` and `output`, then run:

```bash
python3 eval/score_outputs.py eval/outputs.jsonl
```

The scorer reports criterion-weighted checks on numerical tolerances and required concepts. It is intentionally transparent and should be audited against human judgments before using it as a final grader. For model testing, record exact model ID/version, run date, sampling settings, and the untouched raw response in a separate output file.

## Free local side-by-side comparison

Install [Ollama](https://ollama.com/download) and Node.js, start the Ollama service, then download the three local model weights:

```bash
brew services start ollama
ollama pull qwen3:4b
ollama pull gemma3:4b
ollama pull llama3.2:3b
python3 eval/prepare_promptfoo.py
npx promptfoo@latest eval -c eval/promptfooconfig.yaml -j 1 --output eval/results.json
```

Ollama runs inference on your computer; this avoids per-token API fees. The weight downloads use several gigabytes of disk, and speed depends on available memory and GPU/CPU. The config uses temperature 0, a 768-token output limit, and unloads models after each request to fit smaller machines. Promptfoo exports raw responses, provider labels, scores, and evaluation metadata to `results.json`; keep that original export as run evidence. The benchmark rubric is deterministic but heuristic, so review scored outputs before reporting aggregate results. The first recorded run and its audit are in [model-run-report.md](model-run-report.md).

## Scope

This is a domain-reasoning evaluation using public reference data. It tests whether a model preserves distinctions between permit-stage valuations, cost indexes, broad regional price levels, project inventory fields, and actual project hard costs. It does not claim to estimate the current nationwide average cost of building apartments.

See `prior-work.md` for source provenance and [model-run-report.md](model-run-report.md) for model versions, settings, results, and limitations.
