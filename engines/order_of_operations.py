"""Order of operations: 3 + 4 × 2, 20 − 12 ÷ 4, (3 + 4) × 2, 2 × 6 + 3 × 5.

Knobs: ``forms`` (which kinds of expression) and ``max`` (the size of the
numbers). Strategy taught: brackets first, then times and divide, then plus
and minus from left to right – one part at a time, writing what is left.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step

FORMS = ["plus_times", "minus_times", "plus_divide", "two_products", "brackets"]


def calc(a, op, b):
    return {"+": a + b, "-": a - b, "×": a * b, "÷": a // b}[op]


def left_to_right(tokens):
    """What you get if you just go from left to right – the classic mistake."""
    if "(" in tokens:
        return None
    v = tokens[0]
    for i in range(1, len(tokens), 2):
        if tokens[i] == "÷" and v % tokens[i + 1]:
            return None
        v = calc(v, tokens[i], tokens[i + 1])
    return v


class OrderOfOperations(Engine):
    id = "order_of_operations"
    grade_from, grade_to = "g4", "g7"
    voice_fit = VOICE
    params = [
        Param("forms", "list", default=["plus_times"], choices=FORMS),
        Param("max", "int", default=10, min=5, max=20),
    ]

    def make(self, params, rng):
        top = params["max"]
        r = lambda lo=2: rng.randint(lo, top)
        form = rng.choice(params["forms"])
        while True:
            if form == "plus_times":
                t = [r(1), "+", r(), "×", r()] if rng.random() < 0.5 else [r(), "×", r(), "+", r(1)]
            elif form == "minus_times":
                b, c = r(), r()
                t = [b * c + r(1), "-", b, "×", c]
            elif form == "plus_divide":
                b, q = r(), r()
                t = [r(1), "+", b * q, "÷", b]
            elif form == "two_products":
                t = [r(), "×", r(), rng.choice(["+", "-"]), r(), "×", r()]
            else:
                t = ["(", r(1), rng.choice(["+", "-"]), r(1), ")", "×", r()]
            steps, now = self._steps(t)
            if now[0] > 0 and all(s.data["value"] > 0 for s in steps):
                break
        ans = now[0]
        data = {"expr": t, "answer": ans}
        p = Problem(question="order_of_operations", data=data, answer=ans,
                    display=" ".join(str(x) for x in t).replace("( ", "(").replace(" )", ")").replace("-", "−"),
                    steps=steps, hints=[Step("hint_oo", data)])
        p.add_mistake(left_to_right(t), "left_to_right")
        return p

    def _steps(self, tokens):
        steps, t = [], list(tokens)
        while len(t) > 1:
            if "(" in t:
                i = t.index("(")
                part = t[i + 1:i + 4]
                value = calc(*part)
                t = t[:i] + [value] + t[i + 5:]
                key = "oo_brackets" if len(t) > 1 else "oo_last"
            else:
                ops = [i for i in range(1, len(t), 2) if t[i] in ("×", "÷")]
                i = ops[0] if ops else 1
                part = t[i - 1:i + 2]
                value = calc(*part)
                t = t[:i - 1] + [value] + t[i + 2:]
                key = "oo_last" if len(t) == 1 else "oo_times_first" if ops else "oo_left_to_right"
            data = {"part": part, "value": value, "now": list(t)}
            steps.append(Step(key, data, ask=value, ask_key=key))
        return steps, t
