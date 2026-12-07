"""Odd or even: is 47 odd or even?

Knobs: ``max``. Strategy taught: only the ones decide – 0, 2, 4, 6, 8 are
even, 1, 3, 5, 7, 9 are odd.
"""
from ovos_teacher_core.engine import CHOICE, VOICE, Engine, Param, Problem, Step


class OddEven(Engine):
    id = "odd_even"
    grade_from, grade_to = "g1", "g3"
    voice_fit = VOICE
    params = [Param("max", "int", default=20, min=10, max=1000000)]

    def make(self, params, rng):
        n = rng.randint(1, params["max"])
        kind = "even" if n % 2 == 0 else "odd"
        data = {"n": n, "last": n % 10, "kind": kind}
        steps = [Step("oe_look", data), Step("oe_done", data)]
        return Problem(question="odd_even", data=data, answer=kind, kind=CHOICE, choices=["even", "odd"],
                       display=f"{n}", steps=steps, hints=[Step("hint_oe", data)])
