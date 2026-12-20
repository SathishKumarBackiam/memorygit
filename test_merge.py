import unittest
from itertools import product
from experiment import BASE, make, ROUTES, TIMES, oracle
from memorygit import Claim, branch, diff, merge


class MergeTests(unittest.TestCase):
    def test_symmetry_and_outcome(self):
        edits = list(product(ROUTES, TIMES))
        for a, b in product(edits, repeat=2):
            left, right = make("a", a), make("b", b)
            result = merge(BASE, left, right)
            self.assertEqual(result, merge(BASE, right, left))
            self.assertEqual(result["state"] is not None, oracle(a, b) == "accept")

    def test_merge_evidence(self):
        a, b = (branch(BASE, s, timeout="5") for s in ("doc", "trace"))
        self.assertEqual(merge(BASE, a, b)["state"]["timeout"].sources, {"doc", "trace"})

    def test_invisible_conflict(self):
        a, b = branch(BASE, "a", classification="restricted"), branch(BASE, "b", destination="external")
        self.assertFalse(diff(BASE, a).keys() & diff(BASE, b).keys())
        self.assertTrue(merge(BASE, a, b)["violations"])

    def test_preserve_delete(self):
        a = branch(BASE, "a", timeout=None)
        self.assertIsNone(merge(BASE, a, BASE)["state"]["timeout"].value)

    def test_delete_edit(self):
        a, b = branch(BASE, "a", timeout=None), branch(BASE, "b", timeout="20")
        self.assertEqual(len(merge(BASE, a, b)["conflicts"]["timeout"]), 2)

    def test_missing_provenance(self):
        with self.assertRaises(ValueError):
            Claim("external", frozenset())

    def test_fail_closed(self):
        self.assertIsNone(merge(BASE, branch(BASE, "a", destination="new"), BASE)["state"])
        with self.assertRaises(ValueError):
            diff(BASE, {})

    def test_no_mutation(self):
        snapshot = dict(BASE)
        merge(BASE, make("a", ("export","long")), make("b", ("protect","short")))
        self.assertEqual(BASE, snapshot)
