# Partial evidence coverage experiment

The router requires a complete comparable cohort for every origin it counts. A fixed pair-score interval provides one way to measure how much information that rule discards. This offline experiment uses three eligible identities and two equally weighted, preregistered origins. Each origin supplies a strict ordering with the same task, metric direction and configuration. The experiment strips rows from those orders and compares what can still be established with the original result.

For each observed pair within an origin, award one point to the higher-ranked model. If either row is missing, add zero to each model's lower bound and one to each upper bound. This keeps the number of possible comparisons per model fixed at four, including a completely unobserved origin. A strict winner exists only if its lower bound exceeds every rival's upper bound. Overlapping bounds return no winner. No missing value is filled in.

## Results

Run `python tools/evaluate_partial_coverage.py` from the repository root. The script enumerates all 36 pairs of strict orders and all 63 incomplete observation masks for each. It checks every full score against its interval and every strict interval winner against the full winner.

| Observation | Count |
| --- | ---: |
| Complete order pairs with a unique winner | 24 / 36 |
| Incomplete cases whose underlying complete order had a unique winner | 1,512 / 2,268 |
| Incomplete cases with a strict interval winner | 36 / 2,268 |
| Incomplete cases left undecided | 2,232 / 2,268 |
| Interval selections disagreeing with the complete winner | 0 / 36 |

For example, suppose both origins rank A above B above C and the second origin lacks C's row. A has a score interval of [3, 4], B of [1, 2], and C of [0, 2]. A must lead for these fixed origins. The actual CLI replay selects A with all six rows and returns insufficient_evidence when that one row is removed. Its coverage reports three eligible identities, one complete origin and two required origins.

## Decision

Keep the complete-origin requirement in the shipped router. The 36 recoveries describe guarantees within this finite example. They provide no evidence of model quality on user tasks. Production data can have unknown origins, ties, overlapping confidence intervals, configuration mismatches and nonrandom missingness. A bound on a fixed ranking does not establish that the user's minimum number of complete independent sources has been met. Any future opt-in use needs a defined origin roster and tests on separately licensed held-out observations.
