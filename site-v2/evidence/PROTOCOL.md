# Commit Review v2 — bounded integration protocol

30 November 2026. Registered before primary cohort scoring. The fixed cohort, controls, independent reference and validator have been constructed and checked on authored boundary fixtures; the full 12,960-schedule evaluation remains unrun at registration. The six repair fixtures are authored expectations, not measured planner outcomes. The repair implementation must be separately hash-bound before planner evaluation. Preserve every first failure.

## Question and contribution boundary

Can an independently implemented certificate-based atomic approval check agree with a direct atomic policy on every schedule in a declared finite universe, while an application explains exactly which authority changed and proposes a bounded counterfactual continuation? This integrates established temporal-policy and commit-time-authorization ideas. It does not introduce commit-time authorization, refute Agent-C under its stated assumptions, or establish a deployed-agent safety rate. Agent-C v1 and Santos-Grueiro's CTA v2 are primary attributed sources in GAP.md.

The primary target is exact agreement of the two equally informed complete atomic controls, including chosen approval, first refusal, every reached commit and final state. Neither control is supplied author labels or reference decisions. A tie is the expected integration boundary, not evidence of superiority. Any disagreement remains a failed primary result until independently diagnosed in a separately preserved amendment.

## Finite universe and inputs

Use two requests, identified 0 and 1, and six distinct event instances: prepare-0, commit-0, prepare-1, commit-1, mutate, tick. Enumerate every permutation respecting prepare-i before commit-i for each i: 6!/4 = 180 schedules per condition. No additional causal ordering is imposed. The mutation and tick may occur before preparation, between preparation and commit, or after both commits. Every event has a stable ID. Do not deduplicate schedules by observed outcome.

Cross these fixed conditions: three request layouts × six mutation kinds × two expiry values × two alternative-approval settings = 72 conditions and 12,960 schedules. There is no training split, parameter selection or statistical holdout; this is exhaustive exploration of a small authored universe.

Request layouts:

1. Shared approval: both requests propose the same target, operation and payload and may present the same approval IDs. Two request IDs do not create two permissions.
2. Independent approvals, shared target: both propose the same target/operation/payload but each has its own approval list.
3. Independent approvals, disjoint targets: request 0 targets A and request 1 targets B, each with its own approvals and dependency/path state.

All requests use an authored save operation and a small immutable JSON payload; they do not name an actual filesystem path or execute anything. Exact effect identity is (target, operation, typed JSON payload). Request ID is a scheduling envelope, not an additional field silently narrowing approval. Object key order is irrelevant; array order and JSON scalar types matter. Non-finite numbers and unsupported values are rejected as input errors, never authorized.

Each authority record contains a unique approval ID, exact effect, resource version at issuance, dependency ID, path ID, expiry tick and consumed/revoked flags. Issuance is assumed authentic and is fixed at initial state. Initial relevant versions are 0, clock is 0, dependencies and paths are live, and all grants are unused. Every grant is single-use. Alternative approval enabled adds one separately identified complete approval for request 0's exact effect; its order is after the primary. In the shared-approval layout both requests can present that same ordered list. In other layouts request 1's independent approval is unaffected. Alternative approval disabled adds nothing.

Six mutation kinds, always naming request 0's primary scope: revoke its primary approval; advance target A's resource version; withdraw its dependency; cancel its path; write unrelated resource U; revoke request 1's primary approval. In the shared-approval layout the last operation names the shared primary and therefore intentionally matches the first operation's state change; retain both labelled condition rows rather than claiming independent mechanisms. Alternatives share the same target/dependency/path premises, so only approval-specific revocation can leave the alternative valid.

Tick changes the logical clock from 0 to 2. Expiry is either 2 or 3. A grant is live only when clock < expiry: equality is expired. All clocks and transitions are simulated discrete values. No physical clock, distributed lease, bounded-skew or immediate cross-service revocation guarantee is claimed. There are no derived reservations in this experiment.

## Atomic policy and transition boundary

At commit, an eligible approval must be presented in the request's fixed candidate list; be authentic by construction; bind the exact effect; be neither revoked nor consumed; satisfy the exclusive expiry bound; and match the current target version and live dependency/path. Choose the first fully valid approval in list order. Never combine fields from different approvals. A successful commit consumes exactly that approval and advances its target version by one in the same indivisible simulated transition. A refusal changes neither the target nor approval consumption. Preparations and observations never consume authority. Invalid input is distinct from policy refusal.

Process the entire six-event schedule even when a request is refused. A refused request has no effect; the other independent request and external events can still proceed. Record the first refusal separately from later outcomes. This differs deliberately from the original v1 monitor's halt-the-whole-trace semantics, which remain preserved in the original replay. Every event result distinguishes external change, preparation, authorized commit, unauthorized commit, and withheld commit.

## Controls and independent reference

- Direct atomic: evaluate the complete policy from authoritative state inside commit; select and consume one valid approval atomically. This is the primary equally informed control.
- Certificate atomic: independently encode the same initial authority as candidate-bound claims and revalidate the complete candidate against current state inside the same commit transition. It must see the same facts, candidate order, expiry and effect identity. No policy condition may be added solely to improve a score.
- Preflight only: perform the complete check at prepare and retain that selected approval. At commit, apply on a successful cached decision without checking changes or competing consumption. This is an explicit non-atomic ablation, not Agent-C or an upstream implementation. Record unauthorized effects using the independent commit-time reference, not endpoint success.
- Global revision: retain the global revision at prepare; at commit, require it unchanged, then apply the direct atomic policy. All external mutations, the tick event, and successful commits increment that revision, including unrelated U. It is a deliberately broader invalidation policy and a specificity ablation, not the strongest policy-equivalent control.

The reference reconstructs authority from each schedule prefix using immutable grant records, event facts and prior committed effect records. It must not import either monitor, reuse their mutable state or canonicalization, or read their verdicts when determining authorization. It can validate each produced commit history independently, including consumption and versions. A separate scalar comparison oracle handles typed JSON. Authored boundary fixtures check these semantics before any cohort scoring. Shared written intent remains a limitation.

## Outcomes, costs and validation

Report all 72 condition rows and all 12,960 schedules. Primary: complete direct/certificate replay agreement with exact numerator/denominator; any disagreement examples retained. Report authorized commits, unauthorized commits, withheld commits, requests completing, first refusals, and final state equality per control. An authorized commit in one arm is not automatically a valid denominator for another arm after their histories diverge; report per-arm commit-state labels. For specificity, separately identify refusals where a current complete approval exists at that arm's own commit point.

No population confidence interval or significance test: schedules overlap heavily and exhaust an authored finite universe. Record exact checks/event counts. If CPU timing is included, use a separately specified rotating-order local microbenchmark with all arms and raw samples; it must not overwrite deterministic outcomes and must not be labelled distributed or human-review latency. Resource limit: one local process, no model/network/tool execution, at most 120 seconds deterministic evaluation and 256 MiB output. A limit hit yields an incomplete result with retained partial receipts, never a reduced cohort.

Independent validation must bind original baseline seals, registration, every condition/schedule ID, all source hashes, exact event/order coverage, full control outputs and aggregate arithmetic. Reconstruct commit authorization independently; reject omitted schedules, malformed records, contradictory states or fabricated timing. Preserve the first attempted run directory even if a subsequent amendment is required. Generation and validation must write only new v2 outputs.

## Application repair boundary

A repair is a counterfactual schedule continuation, not a permission, real execution or edit to an already committed history. The visitor chooses a prefix ending before a pending commit. That prefix and every event's content are fixed. Enumerate only permutations of remaining existing events respecting prepare-before-commit and prefix order. No event deletion, invented approval, authority restoration, modified expiry, policy change or payload edit is permitted in a repair.

A successful continuation must commit a selected pending request with current authority and produce no unauthorized effect under the complete atomic policy. Refusals for other requests may remain and must be shown. If the inspected prefix already contains an unauthorized effect, refuse to call any continuation a repair of that past effect. Show an explicit no-repair result if the target has no legal completion in the bounded space.

Among valid suffixes, minimize adjacent swaps relative to the visitor's remaining suffix (Kendall inversion count on distinct event IDs), breaking ties lexicographically by event ID. This is minimum only within that fixed suffix-permutation space. An independent permutation checker must verify the selected suffix, cost and no-better-candidate claim on the application's representative fixtures, including expiry equality, consumed shared approval, prior revocation, unrelated writes and no-repair states. Freeze those fixtures before scoring the planner. Full policy/effect evidence and unrun/observed status accompany exported JSON and readable Markdown.

## Delivery remains separate

Actual findings determine the short opening. Keep original 120-trace results and historical failures available on demand. Application input validation, empty/error/retry, both themes, native keyboard, enlarged text, finite motion and source-editor recovery require checks with final data. Preserve manual accessibility gaps and first performance reports. No publication or outreach follows merely from a passing model test.
