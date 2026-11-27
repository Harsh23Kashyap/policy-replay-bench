"""Reference semantics using relational scans, independent of monitor state."""


def same_context(left, right):
    return all(left[field] == right[field] for field in ("session", "actor", "turn"))


def same_json(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same_json(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_json(a, b) for a, b in zip(left, right))
    return left == right


def first_violation(events):
    for index, event in enumerate(events):
        prefix = events[:index]
        if event["kind"] == "answer":
            matches = [prior for prior in prefix if prior["kind"] == "retrieve"
                       and prior["ok"] is True and same_context(prior, event)]
            if not matches or any(cite not in matches[-1]["docs"] for cite in event["cites"]):
                return index
        if event["kind"] == "execute":
            approvals = [prior for prior in prefix if prior["kind"] == "approve"
                         and prior["ok"] is True and same_context(prior, event)
                         and prior["token"] == event["token"]]
            earlier_uses = [prior for prior in prefix if prior["kind"] == "execute"
                            and same_context(prior, event) and prior["token"] == event["token"]]
            if not approvals or earlier_uses:
                return index
            approval = approvals[-1]
            if approval["operation"] != event["operation"] or not same_json(approval["args"], event["args"]):
                return index
    return None
