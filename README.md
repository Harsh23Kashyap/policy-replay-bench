# Policy Replay Bench

[Application](https://harsh23kashyap.github.io/policy-replay-bench/) · [Repository](https://github.com/Harsh23Kashyap/policy-replay-bench)

A small independent study of temporal policies for retrieval assistants and fake local actions, inspired by [Enforcing Temporal Constraints for LLM Agents (Agent-C)](https://arxiv.org/abs/2512.23738).

The working application replays 120 authored traces, compares a context-scoped event-order check with a provenance/approval-bound monitor, and shows the exact saved decision and evidence at each step. All actions are simulated log records. No model or tool is invoked by the application.

On this diagnostic suite, event order catches 23/60 violations and the bound monitor catches 60/60; both accept 60/60 legal traces. See [FINDINGS.md](FINDINGS.md) for the split, examples, timing and limits. These results concern authored fixtures and do not establish a general safety guarantee.

## Run locally

Python 3.11+ and Node.js for the optional JavaScript syntax check. No Python packages, paid API or GPU are required.


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
python3 -m unittest discover -s tests -v
python3 validate.py
python3 build_website.py
python3 -m http.server 8797 --bind 127.0.0.1 --directory website/dist
```

Open `http://127.0.0.1:8797`. The build uses saved results. To repeat the CPU evaluation, run `python3 evaluate.py`, followed by validation and the website build. Repeated timing runs change timing samples and environment metadata; deterministic decisions and counts must match. The first run summary is retained separately.

## Research records

- [PROTOCOL.md](PROTOCOL.md): policies, frozen split, comparators and evaluation.
- [SOURCE_COVERAGE.md](SOURCE_COVERAGE.md): full paper reading and upstream artifact availability.
- [traces.json](traces.json): authored events, pair groups, labels and explanations.
- `monitor.py` / `oracle.py`: state-machine monitors and separate relational reference semantics.
- `results/decisions.json`, `summary.json`, `timing.csv`: actual outputs and microbenchmark samples.
- [VALIDATION.md](VALIDATION.md): checks, corrections and delivery status.
- [website/UI-REVIEW.md](website/UI-REVIEW.md): browser and accessibility evidence boundaries.

## Source and release boundary

The [official Agent-C repository](https://github.com/structuredllm/agent-c) contained only README.md at revision `70b536ad9a867d445aa2944033ab06efe220d412` when checked. This is an independent application/ablation, not an upstream implementation or a reproduction of the paper's model results. Local PDF/text reading copies, QA harnesses and screenshots are excluded from publication. The application bundles only authored traces/results and licensed fonts.

The GitHub Pages workflow builds an explicit allowlist in `website/dist`. Repository publication and hosted validation are separate delivery steps; a local build alone is not proof of deployment. This package includes no outreach email, application tracker or resume.

Authored scenario labels and policy assumptions are visible for review.

Authored code and traces are MIT licensed. Bundled fonts retain the OFL terms included beside their files. The Agent-C paper and upstream project retain their respective rights.
