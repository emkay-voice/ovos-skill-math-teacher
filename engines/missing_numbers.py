"""Missing numbers: ? + 5 = 12, 12 − ? = 7, ? × 4 = 20.

Knobs: ``ops`` (which of plus, minus, times), ``max`` (the biggest number in
the sum) and ``where`` (the gap first, second or either). Strategy taught:
turn the sum around – a missing part of a plus is found with minus, a
missing factor with division – and check by putting the number back in.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class MissingNumbers(Engine):
    id = "missing_numbers"
    grade_from, grade_to = "k", "g4"
    voice_fit = VOICE
    params = [
        Param("ops", "list", default=["+"], choices=["+", "-", "×"]),
        Param("max", "int", default=10, min=5, max=1000),
        Param("where", "choice", default="second", choices=["first", "second", "either"]),
    ]

    def make(self, params, rng):
        op = rng.choice(params["ops"])
        where = params["where"] if params["where"] != "either" else rng.choice(["first", "second"])
        top = params["max"]
        if op == "+":
            c = rng.randint(3, top)
            a = rng.randint(1, c - 1)
            b = c - a
        elif op == "-":
            a = rng.randint(3, top)
            b = rng.randint(1, a - 1)
            c = a - b
        else:
            f = max(2, min(12, int(top ** 0.5)))
            a, b = rng.randint(2, f), rng.randint(2, 10)
            c = a * b
        ans = a if where == "first" else b
        name = {"+": "add", "-": "sub", "×": "mult"}[op]
        form = f"{name}_{where}"
        known = b if where == "first" else a          # the other number in the sum
        data = {"a": a, "b": b, "c": c, "known": known, "answer": ans}
        steps = [Step(f"mn_turn_{form}", data, ask=ans, ask_key=f"mn_turn_{form}"),
                 Step(f"mn_check_{name}", data)]
        p = Problem(question=f"missing_{form}", data=data, answer=ans,
                    display=_display(op, a, b, c, where), steps=steps,
                    hints=[Step(f"hint_mn_{name}", data)])
        p.add_mistake(c, "gave_the_total")
        if op == "+":
            p.add_mistake(c + known, "added_instead")
        elif op == "-" and where == "second":
            p.add_mistake(a + c, "added_instead")
        elif op == "-":
            p.add_mistake(c - b if c > b else None, "subtracted_instead")
        else:
            p.add_mistake(c * known, "multiplied_instead")
        return p


def _display(op, a, b, c, where):
    x, y = ("?", b) if where == "first" else (a, "?")
    sign = {"+": "+", "-": "−", "×": "×"}[op]
    return f"{x} {sign} {y} = {c}"
