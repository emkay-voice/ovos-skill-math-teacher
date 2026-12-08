"""Fractions of shapes: how much of the shape is coloured?

Knobs: ``dens`` (into how many equal parts), ``unit_only`` (one part
coloured, or several) and ``shapes`` (circle, bar). Strategy taught: count
the equal parts – that is the bottom number – then the coloured parts – the
top number. A fraction is written as on paper: the coloured parts over the
line, all the parts under it.
"""
from math import gcd

from ovos_teacher_core.engine import BOTH, TEXT, Engine, Param, Problem, Step, SCREEN


class FractionShapes(Engine):
    id = "fraction_shapes"
    grade_from, grade_to = "g1", "g4"
    voice_fit = SCREEN
    params = [
        Param("dens", "list", default=[2, 4], choices=[2, 3, 4, 5, 6, 8, 10]),
        Param("unit_only", "bool", default=True),
        Param("shapes", "list", default=["circle", "bar"], choices=["circle", "bar"]),
    ]

    def make(self, params, rng):
        n = rng.choice(params["dens"])
        k = 1 if params["unit_only"] else rng.randint(1, n - 1)
        shape = rng.choice(params["shapes"])
        frac = f"{k}/{n}"
        g = gcd(k, n)
        simple = f"{k // g}/{n // g}"
        data = {"frac": frac, "n": n, "k": k, "white": n - k, "answer": frac}
        steps = [Step("fs_parts", data, ask=n, ask_key="fs_parts"),
                 Step("fs_coloured", data, ask=k, ask_key="fs_coloured"),
                 Step("fs_say", data)]
        if simple != frac:
            steps.append(Step("fs_same_as", {**data, "simple": simple}))
        p = Problem(question="fraction_shape", data=data, answer=frac, kind=TEXT, display="?",
                    accepted=[simple] if simple != frac else [], steps=steps, hints=[Step("hint_fs", data)],
                    drawing={"kind": "fraction_shape", "shape": shape, "n": n, "k": k,
                             "states": [{"show": "den"}, {"show": "both"}, {"show": "both"}, {"show": "both"}]})
        if n - k != k:
            p.add_mistake(f"{n - k}/{n}", "counted_the_white")
            p.add_mistake(f"{k}/{n - k}", "part_to_part")
        p.add_mistake(f"{n}/{k}", "upside_down")
        return p
