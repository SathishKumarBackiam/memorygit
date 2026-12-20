"""Three-way merge of typed agent statements, with explicit evidence and abstention."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Claim:
    value: str | None
    sources: frozenset[str]

    def __post_init__(self):
        if not self.sources or any(not s for s in self.sources):
            raise ValueError("Every claim or deletion needs evidence")

    def show(self):
        return {"value": self.value, "sources": sorted(self.sources)}


def branch(base, source, **changes):
    """Create an independent mapping. An explicit None is a recorded deletion."""
    return {**base, **{k: Claim(value, frozenset([source])) for k, value in changes.items()}}


def diff(base, side):
    if not base.keys() <= side.keys():
        raise ValueError("Use explicit deletions instead of dropping fields")
    return {k: side[k] for k in sorted(side) if side[k] != base.get(k)}


def check_route(state):
    """A toy invariant for a fictional two-destination service."""
    kind = state.get("classification")
    dest = state.get("destination")
    if not kind or not dest or kind.value not in {"internal", "restricted"}:
        return ["missing or unknown routing facts"]
    if dest.value not in {"private", "external"}:
        return ["unknown destination"]
    if kind.value == "restricted" and dest.value == "external":
        return ["restricted material cannot leave the private service"]
    return []


def merge(base, left, right, validate=check_route):
    """Keep unresolved candidates for review. Never release a partial merged state."""
    a, b = diff(base, left), diff(base, right)
    candidate = dict(base)
    conflicts = {}
    for key in sorted(a.keys() | b.keys()):
        if key in a and key in b and a[key].value != b[key].value:
            conflicts[key] = sorted([a[key].show(), b[key].show()],
                                    key=lambda r: (str(r["value"]), r["sources"]))
            continue
        chosen = a.get(key, b.get(key))
        support = frozenset().union(*(side[key].sources for side in (base, left, right)
                                     if key in side and side[key].value == chosen.value))
        candidate[key] = Claim(chosen.value, support)
    violations = [] if conflicts else validate(candidate)
    return {"state": None if conflicts or violations else candidate,
            "conflicts": conflicts, "violations": violations}
