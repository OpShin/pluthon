import unittest

from uplc import eval
from uplc.ast import BuiltinList, BuiltinInteger

import pluthon as plt


def run(term: plt.AST):
    return eval(plt.compile(plt.Program((1, 1, 0), term)))


class IndexAccessTest(unittest.TestCase):
    """List index access (uses the dropList builtin)"""

    def check(self, make_term, lengths=(0, 1, 5, 40), traced=False, dynamic=True):
        for n in lengths:
            lst = plt.UPLCConstant(
                BuiltinList([BuiltinInteger(k) for k in range(n)], BuiltinInteger(0))
            )
            indices = range(-3, n + 3) if dynamic else range(0, n + 3)
            for i in indices:
                res = run(make_term(lst, i))
                if 0 <= i < n:
                    self.assertEqual(res.result.value, i, (n, i))
                else:
                    self.assertIsInstance(res.result, Exception, (n, i))
                    if traced:
                        self.assertIn("IndexError", res.logs, (n, i))

    def test_constant_index_access(self):
        self.check(
            lambda xs, i: plt.ConstantIndexAccessList(xs, i), traced=True, dynamic=False
        )

    def test_constant_index_access_fast(self):
        self.check(lambda xs, i: plt.ConstantIndexAccessListFast(xs, i), dynamic=False)

    def test_index_access(self):
        # the index is passed through a lambda so it is not a constant at compile time
        self.check(
            lambda xs, i: plt.Apply(
                plt.PLambda(["k"], plt.IndexAccessList(xs, plt.PVar("k"))),
                plt.Integer(i),
            ),
            traced=True,
        )

    def test_index_access_constant(self):
        # constant indices are rewritten to constant index access by the optimizer
        self.check(lambda xs, i: plt.IndexAccessList(xs, plt.Integer(i)), traced=True)

    def test_index_access_fast(self):
        self.check(
            lambda xs, i: plt.Apply(
                plt.PLambda(["k"], plt.IndexAccessListFast()(xs, plt.PVar("k"))),
                plt.Integer(i),
            )
        )

    def test_builtin_drop_list(self):
        lst = plt.UPLCConstant(
            BuiltinList([BuiltinInteger(k) for k in range(5)], BuiltinInteger(0))
        )
        for n, expected in ((-1, 5), (0, 5), (2, 3), (5, 0), (9, 0)):
            res = run(plt.BuiltinDropList(plt.Integer(n), lst))
            self.assertEqual(len(res.result.values), expected, n)
