# Policy Replay Bench: frozen protocol

Protocol v1, frozen 2026-11-28 before monitor evaluation. Professor lead: Gagandeep Singh, source row 7. This is an independent application study inspired by Agent-C, not an implementation or reproduction of Agent-C.

## Question and hypothesis

Does binding a prior event to its context and payload prevent violations that an event-order check admits? The proposed monitor adds current-retrieval citation membership and exact, single-use approval binding to a context-scoped event-order baseline. We expect fewer admitted violations, and measure any benign false blocks and CPU overhead. There is no expected numerical result or required positive outcome.

## Availability boundary

We read all 49 pages of *Enforcing Temporal Constraints for LLM Agents* (arXiv:2512.23738v1), including appendices A–H. Its official repository at `structuredllm/agent-c`, main `70b536ad9a867d445aa2944033ab06efe220d412`, contained only README.md when checked. The authors' implementation, experiment code, formal DSL and benchmark specifications could not be rerun from that release notice. We do not reproduce constrained token generation, backtracking, reprompting, SMT translation, tau-bench conversations, model utility or the authors' soundness theorem. The paper already supports argument and state constraints. The application here studies a concrete RAG/local-action policy and a limited ablation, not a new general capability missing from Agent-C.

## Input and policies

Each trace is a trusted, serialized log of fake local events. A context is the exact `(session, actor, turn)` triple. Event kinds are `retrieve`, `answer`, `approve`, `execute`, and `note`. Retrieval and approval events include an explicit successful/unsuccessful outcome. No actual action is executed and no model is called.

1. An answer requires a preceding successful retrieval in the same context. An empty successful retrieval counts as retrieval; a failure does not.
2. Every citation must be in the document set from the latest **successful** retrieval in that context. A failed later attempt preserves the last successful set. A successful empty refresh clears it. An answer may have no citations; this study checks provenance, not answer truth, completeness or entailment.
3. A fake execution requires a preceding successful approval with the named token, in the same context, for exactly the same operation and JSON arguments. Object key order is irrelevant; array order and JSON value types matter. A token is usable once per context. A new approval may not reset a consumed token. Approvals are assumed authentic log facts; the study does not verify user identity or cryptographic signatures.

No cross-context fallback, future event or later approval can authorize an earlier event. Approvals are not timed out. No revocation or concurrent state changes are modeled. Each trace runs from fresh state. The monitor checks events in order and halts at the first rejection. Later events appear as unreached, never as admitted. Timing includes monitor construction and all reached events but excludes file I/O, generation and real tools.

## Suite and split

Exactly 120 traces: six named families, 20 each (10 explicitly authored legal/illegal pairs). Each pair has its own authored scenario, gold first violation position and written reason. Labels come from scenario intent before monitor execution; the independent oracle must agree before scores are produced. Pairing is diagnostic, not a sample from deployment traffic.

| Family | Split | Main coverage |
|---|---|---|
| Retrieval order | Development | missing/failed retrieval, notes, future evidence, empty results |
| Citation binding | Development | invented document, refreshed sets, subsets, repeated citations |
| Approval payload | Development | changed target/operation, nested objects, arrays, exact JSON types |
| Context isolation | Development | session, actor and turn boundaries, matching context decoys |
| Refresh chains | Heldout | repeated successes/failures, empty refreshes, interleaved contexts |
| Composed workflows | Heldout | retrieval plus fake action, approval reuse and fresh replacement tokens |

The last two families are reserved by this protocol. All variants of each family remain together. Both monitor definitions are fixed before running either split, with no fitting, parameter search or heldout-driven policy changes. Because the same author defines the policies and templates, heldout here means reserved structural families, not independent external validation. Any correction after the first evaluation must be logged in VALIDATION.md and both splits rerun without hiding earlier failures.

## Comparators and oracle

- **Event order:** context-scoped successful retrieval before answer; successful approval before execute. It intentionally does not inspect citation membership, operation/arguments, token identity or reuse. This is a transparent ablation, not AgentSpec, DynaGuard or the upstream Agent-C implementation.
- **Provenance bound:** context-scoped state machine implementing all three policies above. It records evidence and the first rejected event.
- **Reference oracle:** separate relational prefix scans over the original event list. It independently finds the latest successful same-context retrieval and earlier matching approvals, and compares nested JSON values recursively rather than sharing monitor state/canonicalization. It stops on the first violation. It is a specification oracle for this finite suite, not a formal proof.

## Frozen evaluation

Report development, heldout, total and per-family counts: violated traces caught/admitted, legal traces accepted/falsely blocked, and first-violation agreement. Gold/oracle disagreement aborts evaluation. Report exact numerators and denominators; no significance claim on these deliberately balanced authored traces.

CPU timing: 20 warmup passes, 200 measured passes per monitor, rotating comparator order on every pass. Save raw per-trace nanoseconds, p50/p95 trace time and time per reached event. Use the same fixture and machine, no file I/O in the timed region. These are Python microbenchmark measurements, not end-to-end agent latency. Record Python/platform, all input/code hashes and protocol hash. Repeating timing can change timing files; deterministic decisions and counts must remain stable.

## Application and delivery

Build a static trace-replay workbench from actual saved decisions. A family/case selector, previous/next/play controls, context/evidence panels, paired monitor results and per-family chart must use the recorded data. Provide text/table equivalents, keyboard controls, pause and reduced-motion support. Browser inspection and deployment remain separate recorded gates. Do not expose this private portfolio's outreach records in the website bundle.
