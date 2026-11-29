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
