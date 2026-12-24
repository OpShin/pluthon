import unittest
from dataclasses import dataclass

from uplc import eval
from uplc.ast import BuiltinInteger, BuiltinList, BuiltinPair, BuiltinByteString

import pluthon as plt
from pluthon.optimize.patterns import conditionally_evaluated_params


def run(term: plt.AST):
    return eval(plt.compile(plt.Program((1, 1, 0), term))).result


@dataclass
class _CasePattern(plt.Pattern):
    b: plt.AST
    x: plt.AST

    def compose(self):
        return plt.Case(self.b, plt.Integer(0), self.x)


class CaseTest(unittest.TestCase):
    def test_case_list(self):
        cons = plt.Lambda(["h", "t"], plt.Var("h"))
        lst = plt.UPLCConstant(
            BuiltinList([BuiltinInteger(5), BuiltinInteger(7)], BuiltinInteger(0))
        )
        self.assertEqual(run(plt.Case(lst, cons, plt.Integer(-1))).value, 5)
        self.assertEqual(
            run(plt.Case(plt.EmptyIntegerList(), cons, plt.Integer(-1))).value, -1
        )
        # without the nil branch, empty lists fail
        self.assertIsInstance(run(plt.Case(plt.EmptyIntegerList(), cons)), Exception)

    def test_case_pair_and_bool(self):
        pair = plt.UPLCConstant(
            BuiltinPair(BuiltinInteger(3), BuiltinByteString(b"\x01"))
        )
        self.assertEqual(
            run(plt.Case(pair, plt.Lambda(["a", "b"], plt.Var("a")))).value, 3
        )
        self.assertEqual(
            run(plt.Case(plt.Bool(False), plt.Integer(1), plt.Integer(2))).value, 1
        )
        # only the selected branch is evaluated
        self.assertEqual(
            run(
                plt.Case(
                    plt.Bool(True), plt.Apply(plt.Error(), plt.Unit()), plt.Integer(2)
                )
            ).value,
            2,
        )

    def test_case_branches_are_conditionally_evaluated(self):
        # pattern parameters only used in a branch need to be delayed when patternized
        self.assertIn("x", conditionally_evaluated_params(_CasePattern))
        self.assertNotIn("b", conditionally_evaluated_params(_CasePattern))
        res = run(_CasePattern(plt.Bool(False), plt.Apply(plt.Error(), plt.Unit())))
        self.assertEqual(res.value, 0)
