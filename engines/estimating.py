"""Estimating: roughly how much is 48 + 31? 50 + 30 = 80.

Knobs: ``ops`` (plus, minus, times), ``round_to`` (10, 100, 1000), ``max``
(the size of the numbers) and ``times_both`` (round both factors, not just
the big one). Strategy taught: round each number first so it is easy to
work with in your head, then work with the round numbers. A good way to
check whether an answer can be right.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


def round_to(n: int, to: int) -> int:
    return (n + to // 2) // to * to


class Estimating(Engine):
    id = "estimating"
    grade_from, grade_to = "g2", "g6"
    voice_fit = VOICE
    params = [
        Param("ops", "list", default=["+"], choices=["+", "-", "×"]),
        Param("round_to", "choice", default=10, choices=[10, 100, 1000]),
        Param("max", "int", default=99, min=20, max=99999),
        Param("times_both", "bool", default=False),
    ]

    def make(self, params, rng):
        op, to, top = rng.choice(params["ops"]), params["round_to"], params["max"]
        while True:
            if op == "×":
                a = rng.randint(11, min(top, 99))
                b = rng.randint(11, 99) if params["times_both"] else rng.randint(2, 9)
            else:
                a, b = rng.randint(to, top), rng.randint(to, top)
                if op == "-" and a < b:
                    a, b = b, a
            ra = round_to(a, 10 if op == "×" else to)
            rb = round_to(b, 10) if op == "×" and params["times_both"] else b if op == "×" else round_to(b, to)
            rounds_b = rb != b
            if a % (10 if op == "×" else to) == 0 or (op != "×" or params["times_both"]) and not rounds_b:
                continue                               # something has to be rounded
            if op == "-" and ra <= rb:
                continue
            break
        ans = {"+": ra + rb, "-": ra - rb, "×": ra * rb}[op]
        exact = {"+": a + b, "-": a - b, "×": a * b}[op]
        unit = 10 if op == "×" else to
        data = {"sum": [a, op, b], "sum_r": [ra, op, rb], "to": unit, "answer": ans}
        steps = [Step("es_round", {"n": a, "r": ra, "to": unit}, ask=ra, ask_key="es_round")]
        if rounds_b:
            steps.append(Step("es_round", {"n": b, "r": rb, "to": unit}, ask=rb, ask_key="es_round"))
        steps.append(Step("es_calc", data, ask=ans, ask_key="es_calc"))
        sign = {"+": "+", "-": "−", "×": "×"}[op]
        p = Problem(question="estimate", data=data, answer=ans, display=f"{a} {sign} {b} ≈ ?", steps=steps,
                    hints=[Step("hint_es", data)])
        if exact != ans:
            p.add_mistake(exact, "exact_not_estimate", nearly=True)
        return p
