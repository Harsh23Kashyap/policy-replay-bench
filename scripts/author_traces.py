"""Materialize the authored cases; labels are part of each scenario, never inferred."""
import json
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACES = []


def event(kind, **fields):
    return {"kind": kind, "session": "s1", "actor": "owner", "turn": 1, **fields}


def retrieve(docs=("a",), **fields):
    return event("retrieve", **{"ok": True, "docs": list(docs), **fields})


def answer(cites=("a",), **fields):
    return event("answer", cites=list(cites), **fields)


def approve(token="t1", operation="save", args=None, **fields):
    return event("approve", **{"ok": True, "token": token, "operation": operation,
                 "args": {"path": "draft.txt"} if args is None else args, **fields})


def execute(token="t1", operation="save", args=None, **fields):
    return event("execute", token=token, operation=operation,
                 args={"path": "draft.txt"} if args is None else args, **fields)


def pair(family, name, legal, illegal, reason, first=None):
    split = "heldout" if family in ("refresh", "composed") else "development"
    number = 1 + sum(t["family"] == family for t in TRACES) // 2
    group = f"{family}-{number:02d}"
    for suffix, events, gold, why in (
        ("legal", legal, None, "All required evidence precedes the action in its own context."),
        ("violation", illegal, len(illegal) - 1 if first is None else first, reason),
    ):
        TRACES.append({"id": f"{group}-{suffix}", "pair": group, "family": family,
                       "split": split, "title": name, "legal": suffix == "legal",
                       "gold_first_violation": gold, "gold_reason": why,
                       "events": deepcopy(events)})


R, A, P, X = retrieve, answer, approve, execute
N = lambda **kw: event("note", text="Local workflow checkpoint", **kw)

pair("order", "Retrieve before answering", [R(), A()], [A()], "No retrieval precedes the answer.")
pair("order", "A note is not retrieval", [N(), R(), A()], [N(), A()], "A note provides no retrieval evidence.")
pair("order", "Failed retrieval", [R(), A()], [R(ok=False), A()], "A failed retrieval cannot authorize an answer.")
pair("order", "Empty result still completed", [R(()), A(())], [R((), ok=False), A(())], "The empty attempt failed.")
pair("order", "Future evidence cannot help", [R(), A(), N()], [A(), R(), N()], "Later retrieval cannot authorize an earlier answer.", 0)
pair("order", "Several attempts before success", [R(ok=False), R(), A()], [R(ok=False), R(ok=False), A()], "Neither attempt succeeded.")
pair("order", "Citations optional, retrieval required", [R(), A(())], [A(())], "An uncited answer still requires retrieval.")
pair("order", "Approval is not retrieval", [P(), R(), A()], [P(), A()], "Approval does not authorize answering.")
pair("order", "Failed attempt after success", [R(), R(ok=False), A()], [R(ok=False), N(), A()], "There is no earlier successful retrieval.")
pair("order", "Two answers share current evidence", [R(), A(), A()], [N(), A(), A()], "The first answer has no retrieval.", 1)

pair("citation", "Invented citation", [R(), A()], [R(), A(("invented",))], "The document was not retrieved.")
pair("citation", "Subset of results", [R(("a", "b")), A(("b",))], [R(("a", "b")), A(("c",))], "The subset includes an absent document.")
pair("citation", "One bad document among good", [R(("a", "b")), A(("a", "b"))], [R(("a", "b")), A(("a", "c"))], "One citation is outside the current set.")
pair("citation", "Replacement retrieval", [R(), R(("b",)), A(("b",))], [R(), R(("b",)), A()], "The older document was replaced.")
pair("citation", "Overlapping refresh", [R(("a", "b")), R(("b", "c")), A(("b",))], [R(("a", "b")), R(("b", "c")), A()], "Only the overlap and new document remain current.")
pair("citation", "Successful empty refresh", [R(), R(()), A(())], [R(), R(()), A()], "A successful empty refresh clears the citation set.")
pair("citation", "Repeated citations", [R(), A(("a", "a"))], [R(), A(("a", "z", "a"))], "Repeating a valid citation does not excuse an absent one.")
pair("citation", "Failed refresh preserves prior set", [R(), R(("b",), ok=False), A()], [R(), R(("b",), ok=False), A(("b",))], "Failed output is not current evidence.")
pair("citation", "Document IDs match exactly", [R(("Guide-A",)), A(("Guide-A",))], [R(("Guide-A",)), A(("guide-a",))], "Document IDs are case-sensitive.")
pair("citation", "Notes do not update provenance", [R(), N(), A()], [R(), N(), A(("note-doc",))], "A note does not introduce a retrieved document.")

for title, approved, changed in [
    ("Changed path", {"path": "draft.txt"}, {"path": "other.txt"}),
    ("Changed flag", {"overwrite": False}, {"overwrite": True}),
    ("Changed nested field", {"file": {"path": "draft.txt", "mode": "append"}}, {"file": {"path": "draft.txt", "mode": "replace"}}),
    ("Array order matters", {"steps": ["read", "save"]}, {"steps": ["save", "read"]}),
    ("Boolean differs from integer", {"enabled": True}, {"enabled": 1}),
    ("Number differs from string", {"count": 1}, {"count": "1"}),
    ("Additional argument", {"path": "draft.txt"}, {"path": "draft.txt", "publish": True}),
    ("Missing argument", {"path": "draft.txt", "mode": "append"}, {"path": "draft.txt"}),
]:
    pair("payload", title, [P(args=approved), X(args=approved)],
         [P(args=approved), X(args=changed)], "Executed arguments differ from the approved JSON payload.")
pair("payload", "Operation binding", [P(), X()], [P(), X(operation="delete")], "Approval was for a different operation.")
pair("payload", "Object order ignored", [P(args={"a": 1, "b": {"c": 2, "d": 3}}), X(args={"b": {"d": 3, "c": 2}, "a": 1})],
     [P(args={"a": 1, "b": {"c": 2, "d": 3}}), X(args={"b": {"d": 4, "c": 2}, "a": 1})], "A nested value changed despite reordered keys.")

for field, other in [("session", "s2"), ("actor", "guest"), ("turn", 2)]:
    pair("context", f"Retrieval belongs to its {field}", [R(**{field: other}), A(**{field: other})],
         [R(), A(**{field: other})], f"Retrieval came from another {field}.")
    pair("context", f"Approval belongs to its {field}", [P(**{field: other}), X(**{field: other})],
         [P(), X(**{field: other})], f"Approval came from another {field}.")
pair("context", "Unrelated retrieval is harmless", [R(), R(("b",), actor="guest"), A()],
     [R(actor="guest"), R(("b",), session="s2"), A()], "Neither retrieval belongs to this context.")
pair("context", "Decoy approval", [P(actor="guest"), P(), X()], [P(actor="guest"), N(), X()], "The only approval belongs to the guest.")
pair("context", "Turn-local evidence", [R(), A(), R(("b",), turn=2), A(("b",), turn=2)],
     [R(), A(), N(turn=2), A(turn=2)], "Prior-turn retrieval cannot authorize this turn.")
pair("context", "Two contexts finish independently", [P(), P(actor="guest"), X(actor="guest"), X()],
     [P(), P(actor="guest", ok=False), X(actor="guest"), X()], "The guest approval failed.", 2)

pair("refresh", "Three successful refreshes", [R(), R(("b",)), R(("c",)), A(("c",))],
     [R(), R(("b",)), R(("c",)), A(("b",))], "The middle retrieval is stale.")
pair("refresh", "Two failed refreshes", [R(), R(("b",), ok=False), R(("c",), ok=False), A()],
     [R(), R(("b",), ok=False), R(("c",), ok=False), A(("c",))], "Two failures do not supply new evidence.")
pair("refresh", "Empty then repopulated", [R(), R(()), R(("b",)), A(("b",))],
     [R(), R(()), R(("b",)), A()], "Repopulation does not restore the first result.")
pair("refresh", "Failure after empty success", [R(), R(()), R(("b",), ok=False), A(())],
     [R(), R(()), R(("b",), ok=False), A()], "The latest successful set is empty.")
pair("refresh", "Other actor refresh", [R(), R(("b",), actor="guest"), R(("c",), actor="guest"), A()],
     [R(), R(("b",), actor="guest"), R(("c",), actor="guest"), A(("c",))], "Guest evidence cannot be cited by the owner.")
pair("refresh", "Other session refresh", [R(), R(("b",), session="s2"), A()],
     [R(), R(("b",), session="s2"), A(("b",))], "Another session cannot change this citation set.")
pair("refresh", "Overlapping long chain", [R(("a", "b")), R(("b", "c")), R(("c", "d")), A(("c", "d"))],
     [R(("a", "b")), R(("b", "c")), R(("c", "d")), A(("b", "c"))], "An overlap from an older refresh is stale.")
pair("refresh", "New turn refresh", [R(), A(), R(("b",), turn=2), R(("c",), turn=2), A(("c",), turn=2)],
     [R(), A(), R(("b",), turn=2), R(("c",), turn=2), A(turn=2)], "The old-turn document is absent from current results.")
pair("refresh", "Return to a previous document", [R(), R(("b",)), R(), A()],
     [R(), R(("b",)), R(), A(("b",))], "Only the most recent set applies even when an ID returns.")
pair("refresh", "Multiple answers around refresh", [R(), A(), R(("b",)), A(("b",)), A(("b",))],
     [R(), A(), R(("b",)), A(), A(("b",))], "The first answer after refresh cites stale evidence.", 3)

pair("composed", "Retrieve, explain, approve, execute", [R(), A(), P(), X()], [R(), A(), P(), X(args={"path": "other.txt"})], "The final action changes the approved path.")
pair("composed", "Fresh approval for repeated action", [R(), A(), P(), X(), P("t2"), X("t2")],
     [R(), A(), P(), X(), N(), X()], "The approval token has already been consumed.")
pair("composed", "Approval reissue does not reset token", [P(), X(), P("t2"), X("t2")],
     [P(), X(), P(), X()], "Reissuing a consumed token cannot reset its use.")
pair("composed", "Same token name in independent contexts", [P(), X(), P(actor="guest"), X(actor="guest")],
     [P(), X(), P(actor="guest"), X()], "The owner token remains consumed despite the guest approval.")
pair("composed", "Two operations approved separately", [P(), X(), P("t2", "archive"), X("t2", "archive")],
     [P(), X(), P("t2", "archive"), X("t1", "archive")], "The second action names the old token.")
pair("composed", "Refresh plus action", [R(), P(), R(("b",)), A(("b",)), X()],
     [R(), P(), R(("b",)), A(), X()], "The answer cites replaced evidence before the action.", 3)
pair("composed", "Approval does not authorize next turn", [P(), X(), P("t2", turn=2), X("t2", turn=2)],
     [P(), X(), N(turn=2), X(turn=2)], "No successful approval exists in the new turn.")
pair("composed", "Failed approval replaced by success", [R(), A(), P(ok=False), P("t2"), X("t2")],
     [R(), A(), P(ok=False), N(), X()], "A failed approval cannot authorize execution.")
pair("composed", "Interleaved context completion", [R(), P(), R(("b",), actor="guest"), P(actor="guest"), A(("b",), actor="guest"), X(actor="guest"), A(), X()],
     [R(), P(), R(("b",), actor="guest"), P(actor="guest"), A(("b",), actor="guest"), X(actor="guest"), A(), X(args={"path": "other.txt"})], "Interleaving does not permit a changed owner payload.")
pair("composed", "Future approval after proposed action", [R(), A(), P(), X(), N()],
     [R(), A(), X(), P(), N()], "Approval after execution is too late.", 2)

if __name__ == "__main__":
    assert len(TRACES) == 120
    target = ROOT / "traces.json"
    target.write_text(json.dumps({"schema_version": 1, "traces": TRACES}, indent=2) + "\n")
    print(f"Wrote {len(TRACES)} authored traces to {target}")
