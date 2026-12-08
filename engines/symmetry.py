"""Symmetry: lines of symmetry in a shape, the mirror image of a point on
squared paper, and how many squares finish a figure.

Knobs: ``forms`` (lines, mirror, complete) and ``shapes`` (which shapes to
count lines in). Strategy taught: fold it in your head – the two halves must
cover each other; the mirror image is just as far from the line on the other
side.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

LINES = {"square": 4, "rectangle": 2, "triangle": 3, "pentagon": 5, "hexagon": 6, "octagon": 8}
WIDTH = 12          # squares across the paper; the mirror line is between two of them


class Symmetry(Engine):
    id = "symmetry"
    grade_from, grade_to = "g2", "g6"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["lines"], choices=["lines", "mirror", "complete"]),
        Param("shapes", "list", default=["square", "rectangle", "triangle"], choices=list(LINES)),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "lines":
            return self.lines(rng.choice(params["shapes"]))
        if form == "mirror":
            line = rng.randint(4, 8)
            return self.mirror(line, rng.randint(max(0, 2 * line - WIDTH), line - 1))
        line = 6
        cells = sorted({(rng.randint(line - 4, line - 1), rng.randint(0, 5)) for _ in range(rng.randint(4, 7))})
        done = [c for c in cells if rng.random() < 0.4]
        return self.complete(line, cells, done)

    def lines(self, shape):
        n = LINES[shape]
        data = {"shape": shape, "a_shape": shape, "answer": n}
        steps = [Step("sym_fold", data), Step(f"sym_lines_{shape}", data)]
        p = Problem(question="sym_lines", data=data, answer=n, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_sym_fold", data)],
                    drawing={"kind": "symmetry", "show": "shape", "shape": shape, "lines": n,
                             "states": [{"reveal": False}, {"reveal": True}]})
        if shape in ("square", "rectangle"):
            p.add_mistake(2 if shape == "square" else 4, "sym_corner_lines" if shape == "rectangle" else "sym_diagonals")
        return p

    def mirror(self, line, x):
        far = line - x
        ans = line + far
        data = {"line": line, "x": x, "far": far, "answer": ans}
        steps = [Step("sym_far", data, ask=far, ask_key="sym_far"), Step("sym_other_side", data)]
        p = Problem(question="sym_mirror", data=data, answer=ans, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_sym_far", data)],
                    drawing={"kind": "symmetry", "show": "mirror", "line": line, "x": x,
                             "states": [{"reveal": False}, {"reveal": True}]})
        p.add_mistake(line + x, "sym_added_line")
        p.add_mistake(ans + 1, "sym_counted_line", nearly=True)
        return p

    def complete(self, line, cells, done):
        left = len(cells)
        right = len(done)
        ans = left - right
        if ans == 0:                                      # always something left to colour
            done = done[1:]
            right, ans = len(done), left - len(done)
        data = {"left": left, "right": right, "answer": ans}
        steps = [Step("sym_count_left", data), Step("sym_missing", data, ask=ans, ask_key="sym_missing")]
        p = Problem(question="sym_complete", data=data, answer=ans, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_sym_complete", data)],
                    drawing={"kind": "symmetry", "show": "complete", "line": line, "cells": [list(c) for c in cells],
                             "done": [list(c) for c in done],
                             "states": [{"reveal": False}, {"reveal": True}]})
        if right:
            p.add_mistake(left, "sym_forgot_coloured")
        return p
