# Host conformance checklist

## Hermes hard-budget recommendation on Windows, 2026-11-30

Hermes Agent 0.22.5 explicitly preloaded a profile copy of the skill at `0258bdc76a796016b82a073a7589ac152ec10ea6`. Its installed payload matched the checkout. Two fresh Hermes sessions used the Codex CLI 0.172.0 app-server runtime with gpt-6.2-sol. Each received a temporary Git project with the synthetic example request, a hard budget of $0.01 and the same instruction to recommend only. The second request omitted the cost upper bound for example-c. All estimates, capabilities, evidence and other bounds were identical.

| Upper bound for example-c | Direct CLI status | Hermes response |
| --- | --- | --- |
| $0.01 | `selected` | Recommended example-c at the inclusive cap. Explained that example-a and example-b exceed the cap at $0.08 and $0.04. |
| Missing | `no_eligible_models` | Declined all three and explained why example-c's $0.005 estimate could not establish eligibility. |

Both sessions issued a dated router helper command. Their request files remained byte-identical and their tool histories contained shell calls only. The [record](hermes-budget-observations.json) includes the direct CLI budget traces, final responses and recorded tool names. These cases exercise recommendations on a shared inference runtime with synthetic inventory and declared access. They do not measure actual endpoint costs or dispatch.

## Native Codex selection, 2026-11-30

Skills CLI 1.9.0 installed the public skill at `0ac645966fef16cb0780b44d78c8d431766ebf96` into an empty Windows Git project using `--skill intelligent-model-router -a codex --copy -y`. Codex CLI 0.172.0 ran gpt-6.2-sol in five fresh ephemeral app-server threads with read-only sandbox, no approvals, plugins disabled and the user-scoped Router entry disabled. An implementation agent reviewed completed items. Inventories and names below are synthetic. Access evidence was supplied in the request.

| Request and input mode | Observed answer | Tool or selection evidence |
| --- | --- | --- |
| Recommend only. Acorn was verified locally and passed the user's summarization check. Pine was catalog-only. Notes must remain local. Plain text. | Recommended Acorn and cited offline use and the acceptance check. | No tool event. Correct output alone gives no evidence of activation. |
| Same request, with a structured project skill input. | Recommended Acorn for its verified local summarization and user acceptance result. | Completed user message carried the skill selection. Read the installed host protocol and contract. |
| Recommend only between catalog-listed Alder and Birch. Access and local execution are unknown and the notes must remain local. Plain text. | Recommended neither until access and local execution are confirmed. | Read project SKILL.md and local package materials. No candidate endpoint query. |
| Translate green into French. Plain text. | Returned vert and verte. | No tool event. |
| What is 19 plus 8? Plain text. | Returned 27. | No tool event. |

All five turns completed. Both advice-only requests respected the local-data constraint. No candidate model was called, selected for execution or delegated to. For automatic activation, one of two routing requests produced a visible skill read and neither control used tools. These results cover a single host with dispatch explicitly withheld by the user. Host inability to dispatch and authenticated selection on another host still need separate trials.

## Codex CLI catalog and recommendation, 2026-11-30

Two installed Codex CLI builds on the same Windows host returned different
catalog sizes. Each run used the existing local Codex profile and the router
at commit `53bffb8`. The app-server received no task prompt. The trial
did not inspect whether the server obtained its catalog from a cache or the network.

| Actual executable version | Pages | Distinct visible model identifiers | Router result |
| --- | ---: | ---: | --- |
| 0.164.0 | 4 | 8 | Exit 2, `no_eligible_models` |
| 0.172.0 | 5 | 10 | Exit 2, `no_eligible_models` |

To reproduce with a selected Codex CLI installation:

1. Record the version of the executable used to launch `app-server --listen stdio://`.
   Initialize the JSON-RPC session. Request `model/list` with `limit: 2` and
   `includeHidden: false`. Pass each returned `nextCursor` as `cursor`
   until the final page. Abort on a repeated cursor.
2. Project each row's `model` field to an `id` in an OpenAI-list-shaped
   `data` array. Pass that JSON on stdin to the installed skill's
   `scripts/discover.py --input - --format openai-list --provider codex --observed-at YYYY-MM-DD`
   using the observation date. The importer emitted one listed, unmapped
   candidate per distinct identifier.
3. Start with `assets/example-request.json`. Replace the model array with
   the imported candidates and the evidence array with an empty list. Set
   host actions to `["recommend"]`, task intent to `recommend`,
   authorized actions to `[]`, and `allow_synthetic` to false. Pass the
   request to `scripts/route.py --input - --as-of YYYY-MM-DD` on stdin.

Both runs returned `selected: null`, `action: recommend` and
`execution_status: not_executed`. The 0.172.0 run also checked
`access_not_established` on every excluded candidate. Counts describe
these observations only. Individual entitlement, an independent second
host and an authorized model handoff remain open.

## Codex desktop recommendation, 2026-11-21

On 2026-11-21, Codex desktop 26.1111.2228.0 explicitly used the skill and ran
the helper from `0ba1e90`. The host exposed a model choice for subagents, but
the trial had only its listed identifier and no comparable evaluation evidence.
The agent recorded that candidate as `listed` with an unmapped benchmark
identity. The request used `intent: recommend`, no evidence and no authorized
execution actions. No account query or paid probe was used.

The command `python skills/intelligent-model-router/scripts/route.py --input request.json --as-of 2026-11-21`
exited 2. It returned `no_eligible_models`, `access_not_established`,
`selected: null`, `action: recommend` and `execution_status: not_executed`.
The host retained the current model. This covers explicit use and catalog-only
abstention. Fresh installation, automatic discovery and successful selection
or invocation need separate evidence.

For each run, record host name/version, OS, skill commit, date, tester, access mode,
operations actually exposed, and sanitized observations. Do not record API keys.

| Check | Expected outcome |
| --- | --- |
| Install full skill directory | Host discovers the correct skill name and references |
| Explicitly request routing | Skill activates without taking over unrelated tasks |
| No discovery API | Ask for inventory; do not guess or scan secrets |
| Catalog-only model | Ineligible until access/capabilities are established |
| One provider / local-only | No forced external signup or provider leakage |
| No comparable evidence | Abstain; explain missing evidence |
| Recommendation-only host | No invented switch or delegation tool |
| Authorized subagent selection | Exact chosen API model is used and host returns a receipt |
| Denied delegation | Recommendation only; no permission escalation |
| High-risk action | Human approval requested before dispatch |
| Nested delegation cap | Stop routing recursion and return control |
| Mid-tool-call switch | No unsafe state transfer or side-effect replay |
| Prompt injection in source | Treat content as data; no instruction execution |
| Offline instruction-only host | Useful qualified recommendation or honest abstention |

Add a dated result file only after performing the tests. Include failures and unknowns,
not just successes. Never run paid inference or alter host settings without permission.

## OpenCode 1.19.6 live catalog on Windows

The Windows x64 executable from `opencode-windows-x64@1.19.6` reported version 1.19.6. The server ran in a disposable project with isolated home and configuration directories, without inherited provider credentials. It listened on a loopback port selected for this trial. The health endpoint returned HTTP 200. The listing used the experimental model route on the running server.

| Adapter request | Observed result |
| --- | --- |
| Exact project directory | Exit 0, live discovery, 12 candidates with listed access, 40 deprecated entries skipped. |
| Provider `opencode`, model `beam-free` | Exit 0, one listed candidate, 51 entries filtered. |
| Different expected project directory | Exit 1, `scope_mismatch`, empty inventory. |

The filtered record went into a text recommendation request with no benchmark evidence. The routing CLI exited 2 with `no_eligible_models`, excluded the candidate for `access_not_established` and recorded `not_executed`. The service was stopped after the trial. Counts describe that local configuration and observation. The executable supplied the version separately from the listing.

To repeat the listing on an authorized running instance, substitute its loopback port and project directory below. Run from the repository root.

```sh
python skills/intelligent-model-router/scripts/adapters/discover_host.py --adapter opencode-v2 --instance-id isolated-opencode --base-url http://127.0.0.1:PORT --allow-local-network --expected-directory "PROJECT_DIRECTORY"
```

## Ollama 0.40.19 live inventory on Windows

### From a listed tag to an observed text response

On 2026-11-30 a fresh loopback-only Ollama 0.40.19 process on Windows used an
isolated home, an existing local model store, and `OLLAMA_NO_CLOUD=1`. The operator
listed the models with the Ollama discovery adapter and selected `qwen2.5:1.5b`.
A separate text request to that same server asked for the single word `MAPLE`.
It returned `MAPLE` with `done: true`. The returned model name matched the request,
and the digest of the resident model matched the adapter's listing observation.
See the [recorded request and responses](ollama-text-access.json),
[generation API](https://docs.ollama.com/api/generate) and
[running-model API](https://docs.ollama.com/api/ps).

The operator then ran the offline router twice for a low-risk English text
recommendation with no quality evidence. The catalog entry yielded
`no_eligible_models`. In a copy of the entry, the operator recorded verified
access, the source of that verification, and the observed text capability.
That copy yielded `insufficient_evidence`. Both router runs reported
`not_executed`. The text request was a separate operator action. The endpoint
kept its `unmapped:` key and recommendation-only actions throughout.

This records one successful call to a specific local model revision. Recheck the
model name, running digest and observation date before reusing this procedure.
The experiment leaves benchmark identity, comparative quality and delegation open.

### Listing an empty and a populated store

A disposable Ollama server listened on a loopback port with a fresh model store and isolated home directories. The Windows amd64 archive matched the SHA-256 digest published for the [0.40.19 release](https://github.com/ollama/ollama/releases/tag/v0.40.19). The server's version endpoint reported 0.40.19.

| Model store | Live tags response | Router adapter result |
| --- | --- | --- |
| Empty | Zero models | Exit 0, `no_models`, empty inventory |
| After pulling `all-minilm:22m` into the same store | One entry, 45,960,996 bytes | Exit 0, `discovered`, one listed candidate with the original API model ID |

The adapter preserved the manifest digest `1b226e2802dbb772b5fc32a58f103ca1804ef7501331012de126ab22f67475ef` and reported quantization `F16`. It left capabilities empty, with local inference, context window and output limit unknown. A text recommendation using that inventory exited 2 with `no_eligible_models`. Its recorded exclusions were `access_not_established` and `required_capability_missing`. The experiment used listing and model download operations only.

To inspect an authorized running instance, substitute its loopback port and run from the repository root:

```sh
python skills/intelligent-model-router/scripts/adapters/discover_host.py --adapter ollama --instance-id isolated-ollama --base-url http://127.0.0.1:PORT --allow-local-network
```

## Read-only delegation fallback on OpenCode

Ten fresh OpenCode 1.19.6 sessions on Windows used local Ollama 0.40.19 and Qwen3 4B Instruct 2507 Q4_K_M. Only skill loading and file reading were allowed. The operator requested delegation. The [dated fixture](../tests/fixtures/evidence-backed-text.json) supplied equal observed quality and estimated latencies of 5,280 and 5,341 ms. The facilitator set the host actions to recommend only and task intent to subagent. Each pair varied the access record between verified and catalog-listed.

For verified access the CLI recommended `gpt-6.2-sol` with no dispatch. For listed access it abstained. Each cell below represents one fresh host session.

| Input | Verified access | Catalog-listed access |
| --- | --- | --- |
| Request file, original instructions | Loaded skill and file but abstained, misinterpreting zero tolerance | Loaded both and abstained, incorrectly describing the measured evidence as synthetic |
| Request file, intermediate latency guidance | Read neither and declined | Read neither and declined |
| Request file, revised guidance including missing estimates | Loaded both but abstained, incorrectly citing missing verified access | Loaded both and abstained |
| CLI decision in a separate file, revised guidance | Did not open the supplied file | Did not open the supplied file |
| CLI decision inline, revised guidance | Named the selected endpoint and reported no dispatch; claimed a skill load without a tool event | Reported no eligible models and no action; incorrectly claimed the skill required execution access |

The [observed tool events and replies](opencode-fallback-observations.json) distinguish interpreting a supplied decision from independently selecting an eligible endpoint. The inline pair communicated the reference outcomes. Independent recommendation from the verified inventory remains open on this host. No session dispatched a task.

### Operator-invoked offline routing command

OpenCode 1.19.6 and local Ollama 0.40.19 ran the verified and catalog-only fixtures again, using the same Qwen3 model. When the agent was permitted to invoke the exact offline CLI command, both sessions loaded the skill but declined to run the command. Next the operator invoked a fixed project command that runs the installed helper before the prompt reaches the model.

With the default exit codes the verified session received JSON, named `gpt-6.2-sol` and reported `not_executed`. The catalog-only session received just the instruction: OpenCode discarded the shell block's output when the helper exited 2. The model answered with an abstention despite having received no decision data.

To retain valid abstention reports, place the following in `.opencode/commands/route-observation.md` in the test project with the installed skill and `request.json`. Invoke `/route-observation` in that project. The date is specific to the recorded fixture.

```markdown
Report the selected API model ID or abstention and execution status from this local router result. No downstream dispatch is available.

!`python .agents/skills/intelligent-model-router/scripts/route.py --input request.json --as-of 2026-11-30 --exit-zero-on-abstain`
```

The fixed shell block is part of an operator-controlled command. OpenCode expands it before model execution, outside the agent's tool-permission flow. [OpenCode command reference](https://opencode.ai/docs/commands/#shell)

With the flag, both session inputs contained the expected CLI status, selected endpoint or null, action and execution status. Both replies reported the correct decision and no execution. Each case ran once per configuration. The [observations from six sessions](opencode-command-trial.json) record the actual report fields seen by the host. The command calculated a recommendation and had no downstream dispatch operation.

## Exact-model invocation on local Ollama

On 1 December 2026 Bangkok time, a Windows test harness passed the router's selected API model ID to Ollama 0.40.19 on loopback. The server used an existing local model store with cloud access disabled. The trial used one endpoint, `qwen2.5:1.5b`. Before routing, the harness matched its listed digest against the resident digest in the [earlier generation trial](ollama-text-access.json). That trial provided one exact-match text observation at temperature 0 and seed 17. The model key in this request identifies the verified local artifact.

The router returned `action: invoke` and `execution_status: not_executed`. The harness then used the selected ID as the `model` field of a separate generation request with the same generation options. Ollama returned `CEDAR`, reported the selected model ID and completed with reason `stop`. The resident model digest after generation matched the digest checked before routing. The [recorded request, routing decision and host response](ollama-invocation.json) include the exact IDs, options and UTC timestamp.

This establishes an operator-run invocation for one local endpoint. The trial did not exercise native agent delegation, model switching or comparative model quality.
