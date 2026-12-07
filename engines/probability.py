"""Probability: the chance of drawing a red ball, of rolling a six or an even
number – as a fraction.

Knobs: ``forms`` (bag, dice) and ``max`` (how many balls). Strategy taught:
the chance is how many ways it can happen over how many ways there are in
all – the good ones on top, all of them underneath.
"""
from math import gcd

from ovos_teacher_core.engine import BOTH, TEXT, Engine, Param, Problem, Step

COLOURS = ["red", "blue", "green", "yellow"]
DICE = {"six": [6], "even": [2, 4, 6], "odd": [1, 3, 5], "over_four": [5, 6], "under_three": [1, 2],
        "one_or_two": [1, 2], "three": [3]}


def _frac(n, d):
    g = gcd(n, d)
    return f"{n // g}/{d // g}" if n else "0"


class Probability(Engine):
    id = "probability"
    grade_from, grade_to = "g4", "g8"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["bag"], choices=["bag", "dice"]),
        Param("max", "int", default=10, min=4, max=24),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "dice":
            return self.dice(rng.choice(sorted(DICE)))
        a, b = rng.sample(COLOURS, 2)
        n = rng.randint(2, params["max"] - 2)
        m = rng.randint(2, params["max"] - n)
        return self.bag(a, n, b, m)

    def bag(self, colour, n, other, m):
        total = n + m
        ans = _frac(n, total)
        data = {"colour": colour, "colour1": colour, "other": other, "n": n, "m": m, "total": total, "frac": f"{n}/{total}", "answer": ans}
        steps = [Step("pb_good", data, ask=n, ask_key="pb_good"),
                 Step("pb_all", data, ask=total, ask_key="pb_all"),
                 Step("pb_chance", data)]
        if ans != f"{n}/{total}":
            steps.append(Step("pb_shorten", data))
        p = Problem(question="probability_bag", data=data, answer=ans, kind=TEXT,
                    accepted=[f"{n}/{total}"] if ans != f"{n}/{total}" else [], display=f"? / {total}",
                    steps=steps, hints=[Step("hint_pb", data)],
                    drawing={"kind": "bag", "colours": [colour] * n + [other] * m})
        p.add_mistake(f"{n}/{m}", "good_over_bad")
        return p

    def dice(self, event):
        good = DICE[event]
        ans = _frac(len(good), 6)
        data = {"event": event, "good": good, "n": len(good), "total": 6, "frac": f"{len(good)}/6", "answer": ans}
        steps = [Step("pb_dice_good", data, ask=len(good), ask_key="pb_dice_good"),
                 Step("pb_dice_all", data),
                 Step("pb_chance", data)]
        if ans != f"{len(good)}/6":
            steps.append(Step("pb_shorten", data))
        p = Problem(question="probability_dice", data=data, answer=ans, kind=TEXT,
                    accepted=[f"{len(good)}/6"] if ans != f"{len(good)}/6" else [], display="? / 6",
                    steps=steps, hints=[Step("hint_pb", data)],
                    drawing={"kind": "dice", "good": good})
        if len(good) < 6:
            p.add_mistake(f"{len(good)}/{6 - len(good)}", "good_over_bad")
        return p
