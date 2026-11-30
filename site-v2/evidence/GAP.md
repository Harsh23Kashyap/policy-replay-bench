# Policy Replay Bench upgrade gap

Dated 30 November 2026. Status: research and application design; no new evaluation run. Baseline dfbadc281154ad16dda9ad13aed455f18370a773 is sealed separately. This document does not change any original result or experimental seal.

The baseline makes a useful, limited point: a context-scoped event-order monitor admits 37 of 60 deliberately authored violations, while a monitor also checking current citations and exact single-use approvals catches all 60. Both accept all 60 legal fixtures. The reserved families are structural holdouts from the same author and specification, not external evidence. The event-order comparator deliberately lacks relevant information. It cannot support a superiority claim over an equally informed conventional policy implementation.

The existing application accurately replays saved decisions and preserves the first rejected event. A visitor can select a legal/violating pair and inspect recorded state. They cannot construct a schedule, evaluate a modified proposal, inspect a bounded repair, or export a useful case record. The upgrade must add that task, and shorten the default page so its research question, actual finding and entry action appear before supporting detail.

## Source and novelty boundary

Agent-C already supports temporal predicates, arguments, tool outputs and runtime state projection. Its formal model assumes globally consistent tool state without modification by an external process. A concurrent external-writer experiment changes that assumption; it is not a counterexample to the paper's stated guarantee. The official repository still displayed only a release notice when checked on 30 November.

The follow-up literature makes a stronger boundary necessary. Santos-Grueiro's *Temporary Authority, Permanent Effects: Commit-Time Authorization for LLM Agents*, arXiv:2607.10487v2, already develops exact-effect commit-time authorization, whole-candidate coherence, expiry/revocation, alternatives, atomic sinks, reservations, benign concurrency and comparisons with direct atomic authorization. Its scoped claims also address unnecessary refusals caused by broad counters. We must attribute those ideas and cannot present their reimplementation as a new mechanism. Its author-reported results have not been reproduced here. The linked artifact was not readable through the web extraction tool; no artifact license has been established.

Sources: https://arxiv.org/abs/2512.23738v1 ; https://github.com/structuredllm/agent-c ; https://arxiv.org/abs/2607.10487v2 . Reading receipts and remaining source checks are in the private upgrade intake. The IETF execution-finality draft is work in progress, not an adopted standard. Conventional optimistic validation at commit is also established database practice, as documented by Google Spanner: https://docs.cloud.google.com/spanner/docs/concurrency-control .

## Chosen direction, pending protocol freeze

Build an independent approval-schedule laboratory with an explicitly bounded, deterministic state space. It extends the baseline's serialized fake logs with separate preparation and atomic commit, authoritative revocation, expiry, relevant state changes, unrelated changes and exact single use. All actions remain local simulation; there is no real shell, email, deployment or external write. Authored schedules and generated bounded interleavings must be labelled as such.

The strongest control is direct evaluation of the complete same policy inside the same atomic transition. A certificate or monitor wrapper must receive no extra authority or oracle features. Earlier event order and an optimistic preflight-only path can explain failures, but do not determine the primary claim. A wrapper that ties the direct control demonstrates an integration, not a safety improvement. A strict global revision check may be included as a specificity ablation, with its broader policy difference stated.

A defensible primary target is agreement with independently implemented commit-time semantics over the entire frozen finite schedule set, including legal commits and first refusals. The protocol must fix grammar, enumeration bounds, operational limits, state identity, expiry equality, token scope, label generation, comparator information and failure handling before execution. No population confidence interval will be attached to an exhaustive authored state space. Costs must distinguish exact operation counts and local CPU measurements from real distributed latency or agent utility.

For application utility, allow a visitor to choose or edit a bounded event sequence, compare the exact decision and evidence under each control, inspect a repair restricted to a published set of permitted edits, and export policy, input, result and repair evidence. A repair is a counterfactual schedule proposal, not permission to execute; it must not restore revoked authority, alter the policy, invent an approval or claim to be globally minimal beyond the declared edit space. Verify the planner against an independent bounded search before calling it minimal. Include an honest no-repair case.

Alternatives considered: a cosmetic replay refresh would leave the missing task unresolved; an expiry/revocation-only suite would repeat ordinary policy engineering and the close prior work. The selected integration offers a student a concrete investigation without claiming new formal expressiveness or a deployed safety rate.

## Preservation and delivery

All 42 tracked baseline files are bound in original-seals.json before upgrade edits. Preserve original scientific files and all first results. Any necessary delivery-file changes must be separately identified, with their baseline version recoverable at the sealed Git commit; never silently revise an old scientific receipt. Do not run evaluate.py or scripts/author_traces.py over the baseline outputs.

Before implementation: finish current template/CSS reading, capture the baseline natively, read the current design skills, review relevant close-artifact availability, and freeze the new protocol and its independent validator. The central Agent-C text and all seven figures, baseline monitor/oracle/runner/validator, tests and trace-authoring code have been read; source coverage must distinguish that from a full audit of every linked reference.

Completion still requires checked scientific evidence, a working application and export, concise presentation, native state coverage, accessibility reports with manual gaps retained, reviewed public scope, exact-head CI/Pages artifact-to-hosted equality and first official performance measurements. No outreach is sent.
