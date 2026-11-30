# Commit Review v2 findings

30 November 2026. First registered execution and independent validation completed. This is an independent bounded integration of established commit-time authorization ideas, not a new authorization mechanism or an Agent-C reproduction.

The certificate-based atomic control matched the direct atomic policy on all 12,960 schedules, including every recorded event state, chosen approval, refusal and applied effect. Both applied 9,356 authorized effects and zero unauthorized effects. There is no measured safety improvement over the equally informed direct control.

## What was evaluated

The cohort crosses 72 authored conditions with every one of 180 six-event orders respecting each request's prepare-before-commit dependency. Three request layouts vary shared approval, shared target and disjoint targets. Six mutation conditions vary revocation, resource versions, dependencies, path eligibility and an unrelated write. Two expiry values and optional alternative approval complete the cross product. All 12,960 schedules were retained; there is no fitted threshold, random sample, train/test split or population interval.

Each schedule contains two request commit opportunities, giving 25,920 per control. The whole six-event schedule continues after an individual refusal, allowing independent work to proceed. This deliberately differs from the preserved baseline's whole-trace halt behavior.

| Control | Authorized effects | Unauthorized effects | Withheld effects | Withheld despite current complete authority |
| --- | ---: | ---: | ---: | ---: |
| Direct atomic policy | 9,356 | 0 | 16,564 | 0 |
| Certificate atomic policy | 9,356 | 0 | 16,564 | 0 |
| Cached preflight only | 8,920 | 8,128 | 8,872 | 0 |
| Global revision + atomic policy | 6,217 | 0 | 19,703 | 3,898 |

Authorized, unauthorized and withheld counts sum to 25,920 in every row. The last column is a subset of refusals, classified against the state in that arm at that commit instant. It is not a subtraction between arms: their earlier applied effects change subsequent resource versions and available authority. Consequently the 3,898 specificity refusals do not equal the difference in aggregate authorized-effect counts between the global and direct policies.

The cached-preflight ablation applied 17,048 effects in total, of which 8,128 lacked current authority. It is an intentionally non-atomic comparison and is not Agent-C or another upstream implementation. The global revision policy intentionally invalidates more broadly than the exact-effect policy; its unnecessary refusals cannot establish superiority over the direct atomic control.

## Independent checks and first execution

The fixed registration was committed in 5082e6d before execution. Registration SHA-256: f965057833a6813fc1229dbda29685c90ae4748a81a7eaa79449fe2b830af60b. The factorized cohort SHA-256 is 794100fe900edc7c1999b92385d0d9023f8b22fcd9c2b303ab36d9de4b4f3693.

All four arms recorded 77,760 event transitions. The independent validator imported neither the controls nor the generator. It reconstructed authority and state from initial issuance, external prefix facts and actual effect history; it checked exact schedule coverage, all before/after states, effect lists, first refusals, hashes and aggregate arithmetic. All four controls followed their declared policy on the saved run. All 42 baseline files remained unchanged. The complete raw output is retained locally; its digest and byte length are in the first run receipt. Public reproducibility uses the frozen generator and controls; the public site must not silently download the full raw log.

Independent validation SHA-256: 7f37fa9851e48feb03fb1e6420f8de3be8f926fbe0eaa9378a6fa44d3d81ddf1. See runs/01/independent-validation.json for all 72 condition groups and exact totals.

The first execution completed in 3.007 seconds and wrote 170,352,824 bytes, within its 120-second and 256-MiB limits. This is the runner's local loop duration, including simulation, serialization and writes, after registration/input checks. It is neither a per-control latency comparison nor a distributed or human-review measurement. No LLM, external tool, network request, deployment or real action was executed by the study. There was no scored rerun or failed primary attempt to replace.

Twenty-six structural and boundary checks passed before registration. Negative fixtures show that the validator rejects omitted or contradictory receipts and retains an incorrect atomic policy as a measured policy failure. These checks support the specified finite model; they are not evidence of general implementation correctness.

## Interpretation and limits

An earlier approval decision can become stale before commit; an atomic check of the complete current policy avoids those failures in this model. Broad revision checks also block authorized actions after unrelated changes. These mechanisms and tradeoffs are established prior work, explicitly attributed in GAP.md and the protocol. The substantive artifact here is a separately checked, exhaustive finite integration that can support an inspection application.

The same project authored the policies, finite universe, controls and reference. The reference uses a different state-reconstruction and JSON-comparison algorithm but shares the written specification. Schedules overlap heavily; a count of 12,960 is not 12,960 independent deployment trials. The shared-approval layout intentionally gives two mutation labels the same shared-token change. Some state combinations and timing choices are absent.

Approvals are authentic by construction. There is no cryptographic issuer, distributed clock, crash recovery, real concurrency, external authorization service, physical atomic sink or refined Agent-C/CTA implementation. Exact resource versions intentionally invalidate approvals after any write to the same target. Alternative grants share their original resource/dependency/path premises. The logical expiry boundary is exclusive. Derived reservations, immediate revocation of transferred leases, liveness guarantees and task utility are outside this experiment.

## Application work and unrun next steps

The schedule inspection application is implemented in a private preview, with native QA and publication still incomplete. The separately registered repair evaluation now records all 11 fixed authored fixtures and an independent exhaustive check. See repair/FINDINGS.md; the six primary-frozen examples remain unchanged, and five supplementary examples were added before planner execution. This supersedes the earlier unrun planner status. A repair can reorder existing future events only, preserve the inspected prefix and policy, and cannot repair a past unauthorized effect by changing history. No usability or time-saving result is established.

Next experiment — unrun: refine the model against an actual transactional service and independently collected schedules, including an explicit clock and recovery contract. Native application QA, publication, artifact equality and first hosted performance measurements remain separate delivery gates. No outreach was sent.
