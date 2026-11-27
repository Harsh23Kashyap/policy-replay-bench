import csv
import hashlib
import json
import platform
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter_ns

from monitor import EventOrder, ProvenanceBound, replay
from oracle import first_violation

ROOT = Path(__file__).resolve().parent
MONITORS = {"event_order": EventOrder, "provenance_bound": ProvenanceBound}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def counts(rows):
    legal = [r for r in rows if r["legal"]]
    illegal = [r for r in rows if not r["legal"]]
    return {"traces": len(rows), "violations": len(illegal), "legal": len(legal),
            "caught": sum(not r["accepted"] for r in illegal),
            "admitted_violations": sum(r["accepted"] for r in illegal),
            "false_blocks": sum(not r["accepted"] for r in legal),
            "legal_accepted": sum(r["accepted"] for r in legal),
            "gold_first_agreement": sum(r["first_violation"] == r["gold_first_violation"] for r in rows)}


def percentile(values, fraction):
    values = sorted(values)
    return values[max(0, int(len(values) * fraction + 0.999999) - 1)]


def main():
    for line in (ROOT / "protocol-freeze.sha256").read_text().splitlines():
        digest, relative = line.split(maxsplit=1)
        if sha(ROOT / relative) != digest:
            raise RuntimeError(f"Frozen input changed: {relative}")
    traces = json.loads((ROOT / "traces.json").read_text())["traces"]
    assert len(traces) == 120
    assert set(Counter(t["family"] for t in traces).values()) == {20}
    oracle_agreement = 0
    for trace in traces:
        found = first_violation(trace["events"])
        if found != trace["gold_first_violation"]:
            raise RuntimeError(f"Gold/oracle disagreement: {trace['id']}: {found} != {trace['gold_first_violation']}")
        oracle_agreement += 1
    rows = []
    for name, cls in MONITORS.items():
        for trace in traces:
            result = replay(trace["events"], cls)
            rows.append({**{k: trace[k] for k in ("id", "pair", "family", "split", "legal", "gold_first_violation")},
                         "monitor": name, **result})
    timing = []
    pairs = list(MONITORS.items())
    for repetition in range(-20, 200):
        for name, cls in pairs[::1 if repetition % 2 else -1]:
            for trace in traces:
                start = perf_counter_ns()
                result = replay(trace["events"], cls)
                elapsed = perf_counter_ns() - start
                if repetition >= 0:
                    timing.append({"repetition": repetition, "monitor": name, "trace_id": trace["id"],
                                   "nanoseconds": elapsed, "reached_events": result["reached_events"]})
    summary = {"protocol_version": "1+amendment-01", "created_at": datetime.now(timezone.utc).isoformat(),
               "suite": {"traces": 120, "pairs": 60, "families": 6, "development": 80, "heldout": 40},
               "oracle_agreement": oracle_agreement, "environment": {"python": sys.version, "platform": platform.platform(), "machine": platform.machine()},
               "hashes": {str(p.relative_to(ROOT)): sha(p) for p in [ROOT / n for n in ["PROTOCOL.md", "PROTOCOL_AMENDMENT_01.md", "traces.json", "monitor.py", "oracle.py", "evaluate.py", "scripts/author_traces.py"]]},
               "monitors": {}}
    for name in MONITORS:
        selected = [r for r in rows if r["monitor"] == name]
        samples = [t for t in timing if t["monitor"] == name]
        times = [t["nanoseconds"] for t in samples]
        summary["monitors"][name] = {"total": counts(selected),
            "splits": {split: counts([r for r in selected if r["split"] == split]) for split in ("development", "heldout")},
            "families": {family: counts([r for r in selected if r["family"] == family]) for family in sorted({r["family"] for r in selected})},
            "timing": {"warmup_passes": 20, "measured_passes": 200, "samples": len(times),
                       "p50_trace_ns": statistics.median(times), "p95_trace_ns": percentile(times, .95),
                       "mean_ns_per_reached_event": sum(times) / sum(t["reached_events"] for t in samples)}}
    (ROOT / "results/decisions.json").write_text(json.dumps(rows, indent=2) + "\n")
    (ROOT / "results/summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    with (ROOT / "results/timing.csv").open("w") as output:
        writer = csv.DictWriter(output, fieldnames=list(timing[0]))
        writer.writeheader()
        writer.writerows(timing)
    print(json.dumps({name: data["total"] for name, data in summary["monitors"].items()}, indent=2))


if __name__ == "__main__":
    main()
