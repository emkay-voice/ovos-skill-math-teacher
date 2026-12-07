"""Division facts: 56 : 8 – from the times tables.

Knobs: ``tables`` (which tables the divisor comes from) and ``max_factor``.
Strategy taught: division is the times table backwards – "how many eights
make 56?" – and the check: 7 × 8 = 56.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class DivisionFacts(Engine):
    id = "division_facts"
    grade_from, grade_to = "g3", "g5"
    voice_fit = VOICE
    params = [
        Param("tables", "list", default=[2, 5, 10], choices=list(range(2, 13))),
        Param("max_factor", "choice", default=10, choices=[10, 12]),
    ]

    def make(self, params, rng):
        b = rng.choice(params["tables"])
        q = rng.randint(2, params["max_factor"])
        a = b * q
        data = {"a": a, "b": b, "q": q}
        steps = [Step("div_think_table", data, ask=q, ask_key="div_think_table"),
                 Step("div_check", data)]
        p = Problem(question="division", data=data, answer=q, display=f"{a} : {b} = ?", steps=steps,
                    hints=[Step("hint_div_table", data), Step("hint_div_count", {**data, "count": [b * i for i in range(1, q + 1)]})])
        p.add_mistake(q + 1, "neighbour_fact", nearly=True)
        p.add_mistake(q - 1, "neighbour_fact", nearly=True)
        p.add_mistake(a - b, "subtracted")
        return p
