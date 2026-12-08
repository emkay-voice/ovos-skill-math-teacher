"""Venn diagrams: two rings that overlap – what goes in each part, how many
in a ring, how many in both, and how many in neither.

Knobs: ``forms`` (ring, only, both, neither) and ``max`` (the most in one
part). Strategy taught: the middle belongs to both rings – count it once;
everyone outside the rings is in neither.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

PAIRS = [("football", "swimming"), ("dancing", "riding"), ("handball", "football"), ("swimming", "dancing")]


class Venn(Engine):
    id = "venn"
    grade_from, grade_to = "g2", "g6"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["ring"], choices=["ring", "only", "both", "neither"]),
        Param("max", "int", default=8, min=4, max=30),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        a, b = rng.choice(PAIRS)
        m = params["max"]
        a_only, both, b_only, neither = rng.randint(1, m), rng.randint(1, m), rng.randint(1, m), rng.randint(0, m // 2)
        return getattr(self, form)(a, b, a_only, both, b_only, neither)

    def _data(self, a, b, a_only, both, b_only, neither, **more):
        return {"item": a, "item2": b, "a_only": a_only, "both": both, "b_only": b_only, "neither": neither,
                "in_a": a_only + both, "in_b": b_only + both, "sum": a_only + b_only + 2 * both, "total": a_only + both + b_only + neither, **more}

    def _drawing(self, a, b, parts, ask, steps, answer=None, totals=None):
        return {"kind": "venn", "items": [a, b], "parts": parts, "ask": ask, "answer": answer, "totals": totals,
                "states": [{"reveal": False}] * (steps - 1) + [{"reveal": True}]}

    def ring(self, a, b, a_only, both, b_only, neither):
        ans = a_only + both
        data = self._data(a, b, a_only, both, b_only, neither, answer=ans)
        steps = [Step("venn_ring", data, ask=ans, ask_key="venn_ring")]
        p = Problem(question="venn_ring", data=data, answer=ans, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_venn_middle", data)],
                    drawing=self._drawing(a, b, [a_only, both, b_only, neither], "in_a", len(steps), ans))
        p.add_mistake(a_only, "venn_forgot_middle", nearly=True)
        return p

    def only(self, a, b, a_only, both, b_only, neither):
        data = self._data(a, b, a_only, both, b_only, neither, answer=a_only)
        steps = [Step("venn_only", data, ask=a_only, ask_key="venn_only")]
        p = Problem(question="venn_only", data=data, answer=a_only, kind=NUMBER, display=f"{a_only + both} − {both} = ?",
                    steps=steps, hints=[Step("hint_venn_only", data)],
                    drawing=self._drawing(a, b, [None, both, b_only, neither], "a_only", len(steps), a_only,
                                                 totals=[a_only + both, None]))
        p.add_mistake(a_only + both, "venn_counted_middle")
        return p

    def both(self, a, b, a_only, both, b_only, neither):
        in_rings = a_only + both + b_only
        data = self._data(a, b, a_only, both, b_only, neither, in_rings=in_rings, answer=both)
        steps = [Step("venn_add_rings", data), Step("venn_twice", data, ask=both, ask_key="venn_twice")]
        p = Problem(question="venn_both", data=data, answer=both, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_venn_twice", data)],
                    drawing=self._drawing(a, b, [None, None, None, neither], "both", len(steps), both,
                                                 totals=[a_only + both, b_only + both]))
        p.add_mistake(a_only + both + b_only + both, "venn_added_rings")
        return p

    def neither(self, a, b, a_only, both, b_only, neither):
        in_rings = a_only + both + b_only
        data = self._data(a, b, a_only, both, b_only, neither, in_rings=in_rings, answer=neither)
        steps = [Step("venn_in_rings", data, ask=in_rings, ask_key="venn_in_rings"),
                 Step("venn_outside", data, ask=neither, ask_key="venn_outside")]
        p = Problem(question="venn_neither", data=data, answer=neither, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_venn_outside", data)],
                    drawing=self._drawing(a, b, [a_only, both, b_only, None], "neither", len(steps), neither))
        p.add_mistake(in_rings, "venn_answered_rings")
        return p
