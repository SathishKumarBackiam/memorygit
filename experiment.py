from itertools import product
from memorygit import branch, diff, merge, check_route
from runner import main

BASE = branch({}, "initial", classification="internal", destination="private", timeout="10")
ROUTES = {"keep": {}, "protect": {"classification": "restricted"},
          "export": {"destination": "external"}}
TIMES = {"keep": {}, "short": {"timeout": "5"}, "long": {"timeout": "20"},
         "remove": {"timeout": None}}


def make(side, edits):
    route, time = edits
    return branch(BASE, side, **ROUTES[route], **TIMES[time])


def oracle(a, b):
    # Expected outcome from the edit intentions, independent of field resolution.
    if a[1] != "keep" and b[1] != "keep" and a[1] != b[1]:
        return "direct"
    if {a[0], b[0]} == {"protect", "export"}:
        return "joint"
    return "accept"


def experiment():
    """Compare last writer wins, per-key conflict detection and joint validation."""
    cases = []
    edits = list(product(ROUTES, TIMES))
    for a, b in product(edits, repeat=2):
        l, r = make("agent-A", a), make("agent-B", b)
        if check_route(l) or check_route(r):
            raise RuntimeError("Each branch must pass alone")
        expected = oracle(a, b)
        simple = {**BASE, **diff(BASE, l), **diff(BASE, r)}
        key_only = merge(BASE, l, r, validate=lambda _: [])
        combined = merge(BASE, l, r)
        decisions = {"last_writer": True, "per_key": key_only["state"] is not None,
                     "joint": combined["state"] is not None}
        cases.append({"left": list(a), "right": list(b), "expected": expected,
                      "released": decisions, "naive_route_invalid": bool(check_route(simple)),
                      "direct": sorted(combined["conflicts"]), "violations": combined["violations"]})
    summary = {}
    for policy in cases[0]["released"]:
        summary[policy] = {
            "false_release": sum(x["released"][policy] and x["expected"] != "accept" for x in cases),
            "safe_release": sum(x["released"][policy] and x["expected"] == "accept" for x in cases),
            "false_hold": sum(not x["released"][policy] and x["expected"] == "accept" for x in cases)}
    return dict(summary=summary, cases=cases)


if __name__ == "__main__":
    main(experiment)
