"""Negative numbers: it is 3 degrees and falls 5 – how cold is it now?
−4 + 7, 2 − 9.

Knobs: ``form`` (temperature or plain sums), ``max`` (how far from zero the
numbers go) and ``start_negative`` (sums may start below zero). Strategy
taught: walk the number line – first to zero, then the rest of the way.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class Negatives(Engine):
    id = "negatives"
    grade_from, grade_to = "g4", "g7"
    voice_fit = VOICE
    params = [
        Param("form", "choice", default="temperature", choices=["temperature", "sums", "mixed"]),
        Param("max", "int", default=10, min=5, max=100),
        Param("start_negative", "bool", default=False),
    ]

    def make(self, params, rng):
        top = params["max"]
        form = params["form"] if params["form"] != "mixed" else rng.choice(["temperature", "sums"])
        while True:
            a = rng.randint(-top if params["start_negative"] else 1, top)
            d = rng.choice([-1, 1]) * rng.randint(2, top)
            ans = a + d
            if abs(a) >= 2 and abs(ans) >= 2 and -top <= ans <= top and (a > 0) != (ans > 0):
                break                                   # always across zero, and never "one degrees"
        up = d > 0
        first, rest = abs(a), abs(d) - abs(a)
        data = {"a": a, "d": abs(d), "first": first, "rest": rest, "answer": ans,
                "sum": [a, "+" if up else "-", abs(d)]}
        steps = [Step("neg_to_zero_up" if up else "neg_to_zero_down", data, ask=first, ask_key="neg_to_zero"),
                 Step("neg_rest_up" if up else "neg_rest_down", data, ask=ans,
                      ask_key="neg_rest_up" if up else "neg_rest_down")]
        q = f"neg_temp_{'rise' if up else 'fall'}" if form == "temperature" else "neg_sum"
        sign = "+" if up else "−"
        p = Problem(question=q, data=data, answer=ans, display=f"{_w(a)} {sign} {abs(d)} = ?", steps=steps,
                    hints=[Step("hint_neg", data)])
        p.add_mistake(-ans, "sign_wrong", nearly=True)
        p.add_mistake(a - d, "wrong_direction")
        return p


def _w(n):
    return str(n).replace("-", "−")
