# Cold-start routing against two fixed models

When two models can answer a task but the router has no comparable quality evidence, its quality policy abstains. What does that cost in completed tasks? On three held-out text requests, the router produced three abstentions. Both fixed models answered all three correctly.

The [task manifest](../tests/fixtures/cold-start-tasks.json) fixed the model IDs, prompts, exact expected answers and scoring rule before inference. Requests cover a stock delta, a lookup with similar identifiers and numeric-suffix sorting. Task classifications and the empty evidence set were identical across all requests. The router received no expected answers or evaluation outcomes. The offline replay supplies a two-model text-capable inventory backed by observed sessions. Both models cleared the eligibility filters.

| Strategy | Accepted / assigned | Abstentions | End-to-end P95 |
| --- | ---: | ---: | ---: |
| Router, quality policy with no evidence | 0/3 | 3/3 | No answer generated |
| Fixed gpt-6.2-sol | 3/3 | 0/3 | 6.030 s |
| Fixed gpt-6.2-astra | 3/3 | 0/3 | 6.616 s |

Each fixed-model run used a fresh ephemeral read-only session on Codex CLI 0.172.0, Windows. Each arm processed the same tasks in manifest order, with the two arms running concurrently. The model received only the request and a no-tools instruction. All six processes succeeded, all six exact answers matched, and no tool operation was observed. Times include starting a CLI process and collecting its answer. Nearest-rank P95 with three samples equals the slowest observed run. Standalone router CLI times on the initial replay were 0.121 to 0.123 seconds including process startup. Timings vary by machine and load.

Run the following from the repository root to recalculate the scores from the [recorded answers and usage](cold-start-observations.json) and run the actual router for each task. The replay makes no model requests.

```sh
python tools/evaluate_cold_start.py
```

These three intentionally small tasks ran once per model. They establish observed coverage in a cold start only. There was no fallback dispatch, no designated user-choice model, and no monetary charge returned per run. Token counts alone cannot establish the cheapest eligible model or cost per accepted task. A larger comparison needs repeated trials, varied task profiles, separate routing evidence and observed costs before drawing conclusions about accuracy, latency or savings.

## Follow-up with observed quality and latency evidence

The next trial used the original three tasks only as calibration data. Each model scored 3/3 there. The observed median CLI times were 5.280 seconds for Sol and 5.341 for Astra. The [new manifest](../tests/fixtures/evidence-backed-text.json) pins a latency policy with zero quality tolerance, one real comparison cohort and three distinct held-out prompts. Before inference, the router recommended Sol for all three tasks. The [frozen decisions](heldout-text-decisions.json) include eligibility rankings, reasons and measured CLI overhead. The policy uses the same text profile for each request and cannot distinguish their content.

Both eligible fixed models then received each held-out request twice, in forward task order and reverse order, in fresh read-only Codex CLI 0.172.0 sessions. Both arms ran concurrently on Windows with the same no-tools wrapper. The requested outputs were scored by exact match after stripping outer whitespace. Each answer is a single observation reused by any strategy that selected that model. There were twelve model calls in total.

| Strategy | Accepted / attempts | Median seconds | Nearest-rank P95 seconds |
| --- | ---: | ---: | ---: |
| Router replay | 6/6 | 5.283 | 5.719 |
| Fixed Sol | 6/6 | 5.169 | 5.604 |
| Fixed Astra | 6/6 | 5.062 | 6.157 |

All three strategies had zero abstentions, process failures and observed tool-policy violations. Fixed timings are measured CLI wall time. Router timings are reconstructed by adding the previously measured per-task router overhead to the selected response time; no live dispatcher was timed. The calibration latency ordering reversed on the held-out median. The six-run P95 is the maximum, and the two draws per task are repeated observations on only three distinct prompts. These measurements do not establish a latency advantage. Neither per-run prices nor an actual user preference was supplied.

Reproduce the table with `python tools/evaluate_heldout_text.py`. It runs the actual router with the frozen evidence, verifies the selection and scores the [recorded answers](heldout-text-observations.json) without invoking a model.

### Sensitivity to task selection

Run `python tools/evaluate_heldout_text.py --paired-latency` to compare the same task and repetition in each strategy. Negative differences mean the first strategy was faster. The final column drops both repetitions of each task in turn and shows the range of the three resulting medians.

| First minus second | First faster / tied / slower | Median paired difference | Leave-one-task-out medians, min to max |
| --- | --- | ---: | ---: |
| Router replay minus fixed Sol | 0 / 0 / 6 | +115 ms | +113.5 to +115.5 ms |
| Router replay minus fixed Astra | 4 / 0 / 2 | -156.5 ms | -221.5 to +4.5 ms |
| Fixed Sol minus fixed Astra | 4 / 0 / 2 | -270.5 ms | -337 to -107.5 ms |

Dropping the `amend` task reverses the sign for router replay versus Astra. Against Sol the entire difference comes from the measured CLI overhead because the router selected Sol for every request. The earlier table summarizes each strategy separately; this comparison takes differences within each matched run before computing the median. The omission range describes sensitivity within these three tasks. Estimating uncertainty for a broader workload would require a representative task sample.

### Observed inference cost per accepted task

Run `python tools/evaluate_heldout_text.py --costs` to report charge coverage alongside accepted and attempted counts for each strategy. The recorded trial has charges for 0/6 attempts per strategy. All 12 distinct model observations lack a billed amount. Both total inference spend and cost per accepted task are unknown. Router replay reuses the charges of the selected responses.

For an observed charge, store the billed USD amount as an integer number of millionths of a dollar in the observation's optional `billed_usd_micros` field. Store zero only for an observed zero charge. Omit the field or use null when the charge is unknown. When all attempts have charges, the report sums every attempt, including failures and rejected answers, then divides by the number accepted. Zero acceptances leave the per-accepted amount undefined. The metric covers model inference and excludes local CLI compute.

### Acceptance on repeated tasks

Run `python tools/evaluate_heldout_text.py --acceptance` for counts per task and per strategy. An attempt passes when the process succeeds, the answer matches the expected text after trimming outer whitespace, and there are no tool operations. A task passes the repeatability check only when both attempts pass. The evaluator first verifies that every model has both recorded trials for every task.

Router replay, fixed Sol and fixed Astra each accepted 6 of 6 attempts, spanning 3 of 3 tasks with both attempts accepted. The router replay uses the selected model's recorded answers. These results describe three short text tasks and cannot estimate acceptance across a broader workload.
