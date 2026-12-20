# memorygit

**Can two agents make valid edits that become unsafe when combined?**

One agent marks a document as restricted. Another switches its destination to an external service. They edit different fields, so a check for conflicting keys lets the document leave the private service.

Across **144 simulated pairs of edits**, checking keys alone released 20 invalid combinations. Validating the merged record as well brought that count to **zero**. Both approaches released all 70 valid combinations.

[Inspect case 56](results.json#L60) · [Compare merge policies](#results) · [Read the engineering note](https://github.com/SathishKumarBackiam/did-it-land/blob/main/AGENT-HANDOFFS.md)

## Reproduce the counterexample

Python 3.10+, standard library only. No models, credentials or network calls.

```bash
python experiment.py --case 56
python experiment.py --check
python -m unittest -v
```

| Memory field | Initial | Agent A | Agent B | Naive merge |
|---|---|---|---|---|
| Classification | internal | restricted | internal | restricted |
| Destination | private | private | external | external |
| Route allowed | yes | yes | yes | **no** |

## Try a merge

```python
from memorygit import branch, diff, merge

base = branch({}, "catalog-v1", classification="internal", destination="private")
a = branch(base, "owner-review", classification="restricted")
b = branch(base, "routing-plan", destination="external")
print(diff(base, a))
result = merge(base, a, b)
assert result["state"] is None
print(result["violations"])
```

A branch is a new mapping of immutable claims. A deletion is an explicit claim with value `None`. Compatible edits retain the sources supporting the chosen value. Different edits to the same field preserve both alternatives for review. A custom validator can examine the combined record. A conflict or failed check withholds the entire merged state.

## Results

Each branch has three routing choices (leave unchanged, restrict, export) and four timeout choices (leave unchanged, shorten, lengthen, delete). Crossing the 12 valid branches against each other yields 144 ordered pairs. The reference labels come from the edit intentions. They require review for conflicting timeout edits and incompatible routing choices. Direct conflicts take precedence when both occur.

| Merge policy | Valid merges released | Incorrect releases | Unnecessary holds |
|---|---:|---:|---:|
| Later edit wins | 70 | 74 | 0 |
| Reject conflicting keys | 70 | 20 | 0 |
| Reject conflicts and validate the combined state | 70 | 0 | 0 |

[Inspect every schedule](results.json). An incorrect release includes silently resolving an edit that requires review, even if the resulting route itself is valid. The tests also check symmetry, explicit deletion, provenance and input immutability.

## Limits

This is an in-memory reference implementation for structured facts. It neither infers contradictions from natural language nor authenticates sources. The single routing rule is supplied by the application. Unknown rules can still be violated. The parallel here is three-way reconciliation. There is no Git server, durable version store or automatic conflict resolver.

For a related software setting, see [Passes Alone, Fails Together](https://arxiv.org/abs/2609.25396). This experiment isolates conflicting state in a minimal example without modifying a real service.

Sathish Kumar Backiam · [xpath.io](https://xpath.io) · Built with AI assistance using synthetic data.
