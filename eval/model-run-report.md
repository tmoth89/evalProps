# Local model comparison: first run

## Run details

- Date: November 7, 2026, 5:44–6:01 PM Pacific (evaluation created at 2026-11-08 01:44 UTC)
- Tooling: Promptfoo 0.125.1; Ollama 0.40.15; Node.js 26.4.0; macOS arm64
- Models: `qwen3:4b`, `gemma3:4b`, `llama3.2:3b` (Ollama tags)
- Tasks: 8 per model, 24 responses total
- Settings: temperature 0; max output 768 tokens; one request at a time; models unloaded after each request; Qwen thinking disabled
- Runtime: about 17 minutes 34 seconds; 16,906 tokens reported; zero provider errors
- Evidence: [`results.json`](results.json) contains raw responses, exact provider labels, per-task grades, and run metadata.

## Final uncached rerun

- Date: November 8, 2026, 6:54–7:04 PM Pacific (evaluation created at 2026-11-09 02:54 UTC)
- Same three Ollama models, eight tasks each, and settings listed above
- Promptfoo cache disabled; 24 live model requests, zero provider errors; runtime 10 minutes 7 seconds
- Results: 10/24 passed (41.7%), the same rubric outcome as the first run
- Raw responses and run metadata: [`results-final-fresh.json`](results-final-fresh.json)

The file `results-final.json` is from an immediately preceding cache-only command and is not an independent run. Use `results-final-fresh.json` as the final rerun evidence.

## Automated scores

Promptfoo's rubric threshold was 0.80. The task results were:

| Model | Tasks passing | Mean weighted score |
|---|---:|---:|
| Qwen 3 4B | 4/8 | 0.68 |
| Gemma 3 4B | 3/8 | 0.59 |
| Llama 3.2 3B | 3/8 | 0.51 |
| Overall | 10/24 (41.7%) | — |

Passing task IDs:

- Qwen: `bps_tx_reported_vs_estimated`, `census_mf_index_change`, `bea_rpp_not_construction_factor`, `minimum_cost_record_schema`
- Gemma: `bps_tx_reported_vs_estimated`, `census_mf_index_change`, `minimum_cost_record_schema`
- Llama: `bps_tx_reported_vs_estimated`, `census_mf_index_change`, `minimum_cost_record_schema`

## Human audit notes

Treat the automated pass rate as a first-run signal, not a definitive ranking. The rubric uses phrase matching, so it misses some correct paraphrases; for example, the geography task penalized responses that correctly said to sum all state rows or all county rows without using the exact expected phrase. Some output also contains unsupported claims, so keyword hits alone do not establish correctness.

Clear failures in the saved outputs include:

- On the Texas permit valuation per unit task, Gemma divided incorrectly and returned about $15,533 instead of about $155,858. Llama rounded to about $155,000, which is too imprecise for the rubric. Qwen's response was truncated before a usable final answer.
- On the geography task, Llama recommended adding state and county observations, contradicting itself and describing a double-counting method as correct.
- On the HUD LIHTC task, Gemma claimed the file has or can support cost-per-unit and cost-per-square-foot calculations despite the supplied fields lacking construction cost. Llama also suggested estimating costs from those project attributes.
- On the California–Texas calculation task, Gemma and Llama gave rates and a percentage that do not match the supplied inputs. Qwen's response did not provide a complete final answer.

Other failures are less decisive. Gemma and Llama correctly warned that BEA RPP values are not direct construction multipliers, but the phrase-based rubric did not recognize their wording. Qwen's response included a mistaken expansion of RPP and an inaccurate description of what the series measures, despite reaching the right high-level warning.

## Interpretation and limits

Qwen had the highest automated score in this run, but the models all struggled with at least one calculation or source-interpretation task. This small eight-task benchmark is useful for finding failure modes; it does not establish a general model ranking. The models generated 24 responses locally with no per-token API charge. Ollama and the model weights require local disk space, and run speed depends on hardware. The current run used temperature 0, but local inference and model runtimes may still vary across hardware or software versions.

The raw outputs are preserved. The grader and benchmark questions should be refined and re-audited before treating the aggregate score as a reliable model evaluation.
