"""Angles: what kind of angle is it, and how big is the missing one?

Knobs: ``forms`` (name, right, straight, point, triangle), ``kinds`` (the
kinds of angle to name: acute, right, obtuse, straight, reflex) and ``step``
(the angles are whole tens, fives or any degree). Strategy taught: a right
angle is 90 degrees, a straight line 180, all the way round 360, and the
three angles in a triangle make 180. The missing angle is what is left.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

KINDS = ["acute", "right", "obtuse", "straight", "reflex"]
WHOLE = {"right": 90, "straight": 180, "point": 360, "triangle": 180}


def kind_of(a):
    if a < 90:
        return "acute"
    if a == 90:
        return "right"
    if a < 180:
        return "obtuse"
    if a == 180:
        return "straight"
    return "reflex"


class Angles(Engine):
    id = "angles"
    grade_from, grade_to = "g3", "g7"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["name"], choices=["name", "right", "straight", "point", "triangle"]),
        Param("kinds", "list", default=["acute", "right", "obtuse"], choices=KINDS),
        Param("step", "int", default=10, min=1, max=10),
    ]

    def _angle(self, rng, lo, hi, step):
        lo = -(-lo // step) * step
        return rng.randrange(lo, hi + 1, step)

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        step = params["step"]
        if form == "name":
            kind = rng.choice(params["kinds"])
            a = {"acute": lambda: self._angle(rng, 10, 80, step),
                 "right": lambda: 90,
                 "obtuse": lambda: self._angle(rng, 100, 170, step),
                 "straight": lambda: 180,
                 "reflex": lambda: self._angle(rng, 190, 350, step)}[kind]()
            data = {"a": a, "kind": kind, "answer": kind}
            steps = [Step(f"an_is_{kind}", data)]
            p = Problem(question="angle_name", data=data, answer=kind, kind=CHOICE, choices=list(params["kinds"]),
                        display=f"{a}°", steps=steps, hints=[Step("hint_an_name", data)],
                        drawing={"kind": "angle", "shape": "one", "angles": [a], "unknown": None,
                                 "states": [{"reveal": True}]})
            if kind == "acute":
                p.add_mistake("obtuse", "acute_is_small")
            elif kind == "obtuse":
                p.add_mistake("acute", "obtuse_is_big")
                p.add_mistake("reflex", "obtuse_under_180")
            elif kind == "reflex":
                p.add_mistake("obtuse", "reflex_over_180")
            return p

        whole = WHOLE[form]
        if form == "right":
            known = [self._angle(rng, 10, 80, step)]
        elif form == "straight":
            known = [self._angle(rng, 10, 170, step)]
        elif form == "point":
            a = self._angle(rng, 40, 200, step)
            b = self._angle(rng, 40, 320 - a, step)
            known = [a, b]
        else:
            a = self._angle(rng, 30, 110, step)        # no angle under 30: a thin triangle can't be read
            b = self._angle(rng, 30, 150 - a, step)
            known = [a, b]
        used = sum(known)
        ans = whole - used
        data = {"whole": whole, "answer": ans, "used": used, "a": known[0]}
        if len(known) == 2:
            data["b"] = known[1]
        steps = []
        if len(known) == 2:
            steps.append(Step("an_add_known", data, ask=used, ask_key="an_add_known"))
        steps.append(Step(f"an_left_{form}", data, ask=ans, ask_key=f"an_left_{form}"))
        p = Problem(question=f"angle_{form}", data=data, answer=ans, kind=NUMBER,
                    display=f"{whole}° − {used}° = ?", steps=steps, hints=[Step(f"hint_an_{form}", data)],
                    drawing={"kind": "angle", "shape": form, "angles": known + [ans], "unknown": len(known),
                             "states": [{"reveal": False}] * (len(steps) - 1) + [{"reveal": True}]})
        for other, key in ((90, "right_is_90"), (180, "straight_is_180"), (360, "round_is_360")):
            if other != whole and other - used > 0:
                p.add_mistake(other - used, key)
        return p
