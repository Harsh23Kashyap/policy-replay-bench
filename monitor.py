"""Offline monitors for the three policies in PROTOCOL.md; no tools are executed."""
import json
from dataclasses import dataclass, asdict


def context(event):
    return event["session"], event["actor"], event["turn"]


def canonical(value):
    if isinstance(value, dict):
        return {key: canonical(item) for key, item in value.items()}
    if isinstance(value, list):
        return [canonical(item) for item in value]
    if type(value) is float and value == 0:
        return 0.0
    return value


def payload(event):
    return event["operation"], json.dumps(canonical(event["args"]), sort_keys=True,
                                         separators=(",", ":"), allow_nan=False)


@dataclass
class Decision:
    allowed: bool
    reason: str
    evidence: list[int]
    state: dict


class EventOrder:
    def __init__(self):
        self.retrieved = {}
        self.approved = {}

    def check(self, event, index):
        key = context(event)
        kind = event["kind"]
        evidence = []
        allowed, reason = True, "No prerequisite for this event."
        if kind == "answer":
            allowed = key in self.retrieved
            evidence = [self.retrieved[key]] if allowed else []
            reason = "Earlier successful retrieval exists." if allowed else "No successful retrieval in this context."
        elif kind == "execute":
            allowed = key in self.approved
            evidence = [self.approved[key]] if allowed else []
            reason = "Earlier successful approval exists; payload and token are unchecked." if allowed else "No successful approval in this context."
        elif kind not in {"retrieve", "approve", "note"}:
            raise ValueError(f"Unknown event kind: {kind}")
        if allowed and event.get("ok") is True:
            if kind == "retrieve":
                self.retrieved[key] = index
            if kind == "approve":
                self.approved[key] = index
        return Decision(allowed, reason, evidence, {
            "context": list(key), "retrieval_event": self.retrieved.get(key),
            "approval_event": self.approved.get(key), "binding_checked": False})


class ProvenanceBound:
    def __init__(self):
        self.retrievals = {}
        self.approvals = {}
        self.consumed = set()

    def check(self, event, index):
        key, kind = context(event), event["kind"]
        evidence = []
        allowed, reason = True, "No prerequisite for this event."
        if kind == "answer":
            current = self.retrievals.get(key)
            if current is None:
                allowed, reason = False, "No successful retrieval in this context."
            else:
                position, docs = current
                evidence = [position]
                absent = sorted(set(event["cites"]) - docs)
                allowed = not absent
                reason = "All citations belong to the current retrieval." if allowed else f"Citation absent from current retrieval: {', '.join(absent)}."
        elif kind == "execute":
            token_key = (*key, event["token"])
            approved = self.approvals.get(token_key)
            if token_key in self.consumed:
                allowed, reason = False, "Approval token already consumed in this context."
                evidence = [approved[0]] if approved else []
            elif approved is None:
                allowed, reason = False, "No successful approval for this token in this context."
            else:
                position, approved_payload = approved
                evidence = [position]
                allowed = approved_payload == payload(event)
                reason = "Operation and arguments match the unused approval." if allowed else "Operation or arguments differ from the approved payload."
            if allowed:
                self.consumed.add(token_key)
        elif kind not in {"retrieve", "approve", "note"}:
            raise ValueError(f"Unknown event kind: {kind}")
        if allowed and event.get("ok") is True:
            if kind == "retrieve":
                self.retrievals[key] = index, set(event["docs"])
            elif kind == "approve":
                self.approvals[(*key, event["token"])] = index, payload(event)
        current = self.retrievals.get(key)
        return Decision(allowed, reason, evidence, {
            "context": list(key), "retrieval_event": None if current is None else current[0],
            "documents": [] if current is None else sorted(current[1]),
            "approvals": sorted(k[-1] for k in self.approvals if k[:3] == key),
            "consumed": sorted(k[-1] for k in self.consumed if k[:3] == key),
            "binding_checked": True})


def replay(events, monitor_type):
    monitor = monitor_type()
    decisions = []
    first = None
    for index, event in enumerate(events):
        decision = monitor.check(event, index)
        decisions.append(asdict(decision))
        if not decision.allowed:
            first = index
            break
    return {"first_violation": first, "accepted": first is None,
            "reached_events": len(decisions), "decisions": decisions}
