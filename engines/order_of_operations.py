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

    def for_tokens(self, tokens):
        """The worked steps of an expression the learner said – homework help:
        [3, "+", 4, "×", "(", 6, "-", 2, ")"]. None if it can't be done in whole
        numbers (a division that doesn't go)."""
        try:
            steps, now = self._steps(list(tokens))
        except (ValueError, IndexError, ZeroDivisionError, TypeError):
            return None
        if len(now) != 1 or not steps:
            return None
        ans = now[0]
        data = {"expr": list(tokens), "answer": ans}
        p = Problem(question="order_of_operations", data=data, answer=ans,
                    display=" ".join(str(x) for x in tokens).replace("( ", "(").replace(" )", ")").replace("-", "−"),
                    steps=steps, hints=[Step("hint_oo", data)])
        p.add_mistake(left_to_right(list(tokens)), "left_to_right")
        return p

    @staticmethod
    def _one(t, lo, hi):
        """Work out one operation between lo and hi (no brackets in there):
        times and divide first, then from the left. Returns (part, value, i)."""
        ops = [i for i in range(lo + 1, hi, 2) if t[i] in ("×", "÷")]
        i = ops[0] if ops else lo + 1
        part = t[i - 1:i + 2]
        if part[1] == "÷" and (part[2] == 0 or part[0] % part[2]):
            raise ValueError("does not go")
        return part, calc(*part), i, bool(ops)

    def _steps(self, tokens):
        steps, t = [], list(tokens)
        while len(t) > 1:
            if "(" in t:
                # the innermost brackets: the last "(" and the ")" after it
                i = max(k for k, x in enumerate(t) if x == "(")
                j = t.index(")", i)
                if j - i == 2:                                 # (7): the brackets just go
                    t = t[:i] + [t[i + 1]] + t[j + 1:]
                    continue
                part, value, k, _ = self._one(t, i + 1, j)
                t = t[:k - 1] + [value] + t[k + 2:]
                if t[i + 2] == ")":                            # the brackets are done
                    t = t[:i] + [t[i + 1]] + t[i + 3:]
                key = "oo_brackets" if len(t) > 1 else "oo_last"
            else:
                part, value, i, first = self._one(t, 0, len(t))
                t = t[:i - 1] + [value] + t[i + 2:]
                key = "oo_last" if len(t) == 1 else "oo_times_first" if first else "oo_left_to_right"
            data = {"part": part, "value": value, "now": list(t)}
            steps.append(Step(key, data, ask=value, ask_key=key))
        return steps, t
