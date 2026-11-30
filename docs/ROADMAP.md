# Roadmap and acceptance criteria

[Project home](../README.md) · [Documentation](README.md) · [Host tests](HOST-TESTS.md)

**Current focus: P0 — prove real interoperability.** Installation verification is
implemented. Opt-in model-list adapters now have protocol/fixture tests; live account
access, host activation and delegated execution are tracked separately below.

| Milestone | Status | What must be demonstrated |
| --- | --- | --- |
| v0.1 alpha — portable foundation | Implemented offline | Skill package, validated decisions, explanations, tests |
| P0 — real interoperability | In progress | Host-account inventory, live conformance, licensed Arena import |
| P1 — useful comparisons | Planned | Specialized evidence and same-task routing evaluations |
| P2 — adaptive routing | Evidence-gated | Calibrated estimates and opt-in local feedback |

## v0.1 alpha: portable foundation

- [x] Installable skill folder and progressively loaded instructions.
- [x] Offline catalog import and validated request contract.
- [x] Constrained deterministic ranking and explanations.
- [x] Labeled synthetic example, unit/CLI tests, and CI definition.
- [x] Contribution and security guidance.

The router remains offline. Optional discovery is separate from ranking and execution.
No native model executor, live benchmark importer, or calibrated prediction exists yet.

## P0: establish real interoperability

### 1. Host conformance

[Codex CLI catalog replay](HOST-TESTS.md#codex-cli-catalog-and-recommendation-2026-11-30)
records pagination and catalog-only abstention on two CLI versions of the same host. The [native session trial](HOST-TESTS.md#native-codex-selection-2026-11-30) covers explicit selection, automatic activation, a locally eligible candidate, catalog-only abstention and two unrelated controls.


- [x] Add reproducible `npx skills` installation/package checks; see [installation evidence](INSTALLATION-TESTS.md).
- [ ] Test activation and recommendation on at least two distinct live hosts.
- [ ] Record host/version/date and pass/fail for every step in [HOST-TESTS.md](HOST-TESTS.md).
- [ ] Verify one real model-aware delegation path with user-authorized access. The [Ollama invocation trial](HOST-TESTS.md#exact-model-invocation-on-local-ollama) confirms dispatch of a standalone text request to the selected model. Native delegation remains open.
- [x] Verify recommendation fallback on a live host that cannot select models. The [operator-invoked OpenCode command](HOST-TESTS.md#operator-invoked-offline-routing-command) returned an eligible endpoint or abstention and reported no dispatch. The [read-only OpenCode trial](HOST-TESTS.md#read-only-delegation-fallback-on-opencode) communicated the inline CLI decision but missed the eligible endpoint from the inventory alone.

No paid probes without approval. Installation success and confirmed execution must
be recorded separately. Directory targets in installer tests are not running hosts.

### 2. Inventory adapters

- [x] Add opt-in listing adapters and an [explicit permission contract](../skills/intelligent-model-router/references/live-discovery.md).
- [x] Keep catalog-listed models ineligible for execution; add router-contract regression checks.
- [x] Add synthetic/loopback tests for offline snapshots, denied access, stale data, rate limits, and no models.
- [x] Validate the OpenCode experimental v2 contract on a real authorized host/version. See the [live 1.19.6 catalog trial](HOST-TESTS.md#opencode-1196-live-catalog-on-windows).
- [x] Record a real Ollama inventory without assuming local inference or tool support. See the [empty and populated 0.40.19 inventories](HOST-TESTS.md#ollama-04019-live-inventory-on-windows).
- [x] Record an operator-verified text call for one local endpoint, including
  the resident model digest and the [routing result before and after verification](HOST-TESTS.md#from-a-listed-tag-to-an-observed-text-response).
- [ ] Independently establish an exact benchmark-identity mapping for a verified endpoint.

The new helpers can make real HTTP listing requests when authorized. Tests use fixture
servers, not user accounts. A successful list is not proof of callability. Other hosts
retain host-tool/manual discovery; no provider is mandatory.

### 3. Arena importer

- [x] Pin the imported snapshot and document its CC BY 4.0 attribution.
- [x] Check the pinned digest and expected columns and require configuration-aware identity mapping.
- [x] Normalize a local snapshot without a website scraper.
- [x] Exercise confidence intervals and provenance with a synthetic Parquet fixture.

See the [adapter and source attribution](../skills/intelligent-model-router/references/arena.md)
and [regression tests](../tests/test_arena.py). Release-wide data rights review
and independently verified endpoint mappings remain open.

## P1: useful and trustworthy comparisons

### 4. Task-specialized evidence

- [ ] Add tool-use, coding, and language sources with rights review and source lineage.
- [ ] Add Artificial Analysis as optional authorized access.
- [ ] Preserve OpenRouter usage as popularity, not quality; keep core free of paid dependencies.

### 5. Partial coverage and identity

- [x] Evaluate a documented method for partial evidence coverage without silent imputation. The [bounded comparison experiment](PARTIAL-COVERAGE.md) exercises all 2,268 incomplete patterns across a fixed three-model, two-origin ranking grid. Runtime selection retains the complete-cohort rule.
- [x] Add a local [Arena identity registry with mapping provenance](../skills/intelligent-model-router/references/arena.md). Each endpoint mapping records its reviewer, review date, supporting source and configuration rationale. Actual deployment mappings still need independent verification.

### 6. Evaluate the router itself

- [ ] Compare fixed eligible-model, cheapest-eligible, and user-choice baselines on the **same held-out tasks**.
- [ ] Measure accepted-task rate, total cost per accepted task, P95 end-to-end latency, abstention, and policy violations.
- [ ] Report uncertainty, failed runs, routing overhead, and repeated-trial conditions.

The [cold-start baseline trial](COLD-START.md) records the real router and two fixed eligible models on three held-out text tasks. The [held-out follow-up](COLD-START.md#follow-up-with-observed-quality-and-latency-evidence) freezes a recommendation from prior measurements and compares it with both eligible models across repeated trials. The [acceptance report](COLD-START.md#acceptance-on-repeated-tasks) gives both attempt-level acceptance and the number of tasks accepted on every repetition. Cost and user-choice comparisons remain open.

## P2: adaptive routing, only with evidence

- [ ] Add calibrated success estimates only after held-out calibration checks.
- [ ] Consider Pareto selection, contextual features, budget-aware exploration, and source-correlation models.
- [x] Provide opt-in local feedback for completed attempts. The [feedback command](../skills/intelligent-model-router/SKILL.md#optional-local-tools) records operator verdicts in a chosen SQLite file. Routing itself writes no feedback.

## Release gate

> [!IMPORTANT]
> Passing unit tests alone is insufficient for a stable release. Compatibility,
> data rights, security, and reproducible installation need separate evidence.

- [ ] Reviewed data rights.
- [ ] Documented host support and live smoke tests.
- [ ] Security review.
- [ ] Reproducible release installation.
- [ ] Versioned changelog.

No promised savings or universal support. No fixed release date is asserted until
contributors and test access are established.

[Contribute to a milestone](../CONTRIBUTING.md) · [Report a host test](https://github.com/whale-devx/intelligent-model-router-skills/issues/new/choose)
