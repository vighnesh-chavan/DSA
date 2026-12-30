"""Regression checks for how authored frames account for loop passes."""
import unittest
from textwrap import dedent
from unittest.mock import patch

from scene import SCENES, frames, scene, step


class LoopCoverageTests(unittest.TestCase):
    def audit(self, code, *steps):
        with patch.dict(SCENES):
            scene(1, 'brute', steps=steps, view=lambda s: [], plan=[], intro='', outro='')
            audit = []
            frames(1, 'brute', dedent(code), {}, None, audit=audit)
        return [(index, passes) for index, passes, _ in audit]

    def test_statement_after_loop_does_not_cover_last_pass(self):
        self.assertEqual(self.audit('''
            def solve():
                for i in range(3):
                    value = i
                return value
        ''', step('value = i', 'Visit', where=lambda s: s.i < 2), step('return value', 'Return')),
            [(3, [('for i in range(3):', {'i': 2})])])

    def test_helper_called_from_loop_body_covers_current_pass(self):
        self.assertEqual(self.audit('''
            def solve():
                def visit(i):
                    return i * 2
                for i in range(3):
                    last = visit(i)
                return last
        ''', step('return i * 2', 'Visit')), [])

    def test_inline_loop_counts_passes_and_ignores_false_condition(self):
        self.assertEqual(self.audit('''
            def solve():
                value = 0
                while value < 3: value += 1
                for i in range(1): value += i
                return value
        ''', step('return value', 'Return')), [(1, [
            ('while value < 3: value += 1', {'value': 0}),
            ('while value < 3: value += 1', {'value': 1}),
            ('while value < 3: value += 1', {'value': 2}),
            ('for i in range(1): value += i', {'i': 0}),
        ])])

    def test_later_recursive_call_does_not_cover_another_calls_pass(self):
        self.assertEqual(self.audit('''
            def solve():
                def visit(depth):
                    for i in range(1):
                        value = i
                    if depth:
                        visit(depth - 1)
                visit(1)
        ''', step('value = i', 'Visit', where=lambda s: s.depth == 0)),
            [(1, [('for i in range(1):', {'i': 0})])])


if __name__ == '__main__':
    unittest.main()
