"""Rounding: 347 to the nearest ten is 350.

Knobs: ``digits`` (how long the number is) and ``to`` (round to the nearest
10, 100, 1000 – one or several). Strategy taught: find the two whole tens
(hundreds …) the number lies between, look at the digit just to the right
of the place rounded to – 5 or more rounds up, less rounds down.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step

PLACES = ["ones", "tens", "hundreds", "thousands", "ten_thousands", "hundred_thousands"]


class Rounding(Engine):
    id = "rounding"
    grade_from, grade_to = "g3", "g6"
    voice_fit = VOICE
    params = [
        Param("digits", "int", default=2, min=2, max=6),
        Param("to", "list", default=[10], choices=[10, 100, 1000]),
    ]

    def make(self, params, rng):
        while True:
            to = rng.choice(params["to"])
            n = rng.randint(10 ** (params["digits"] - 1), 10 ** params["digits"] - 1)
            if to < n and n % to:
                break
        k = len(str(to)) - 1                       # the place rounded to
        low, high = n // to * to, n // to * to + to
        digit = (n // 10 ** (k - 1)) % 10          # the digit just to its right
        up = digit >= 5
        ans = high if up else low
        data = {"n": n, "to": to, "low": low, "high": high, "digit": digit,
                "place": PLACES[k], "next_place": PLACES[k - 1], "answer": ans}
        steps = [Step("rd_between", data, ask=None),
                 Step("rd_look", data, ask=digit, ask_key="rd_look"),
                 Step("rd_up" if up else "rd_down", data)]
        p = Problem(question="rounding", data=data, answer=ans, display=f"{n} ≈ ?", steps=steps,
                    hints=[Step("hint_rd_between", data), Step("hint_rd_rule", data)])
        p.add_mistake(low if up else high, "rounded_wrong_way", nearly=True)
        if to > 10:
            p.add_mistake(round(n, -1) if n % 10 else None, "rounded_to_ten")
        return p
