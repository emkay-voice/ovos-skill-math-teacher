"""Doubles and halves: double 7, half of 18, double 35, half of 70.

Knobs: ``max`` (the biggest number doubled or halved) and ``kind`` (double,
half or mixed). Strategy taught: double is the number plus itself; a bigger
number is doubled (or halved) as tens and ones on their own.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class DoublesHalves(Engine):
    id = "doubles_halves"
    grade_from, grade_to = "k", "g3"
    voice_fit = VOICE
    params = [
        Param("max", "choice", default=10, choices=[5, 10, 20, 50, 100]),
        Param("kind", "choice", default="double", choices=["double", "half", "mixed"]),
    ]

    def make(self, params, rng):
        kind = params["kind"]
        if kind == "mixed":
            kind = rng.choice(["double", "half"])
        top = params["max"]
        if kind == "double":
            n = rng.randint(1, top if top <= 20 else top // 2)
            ans = 2 * n
            question, display = "double", f"2 × {n} = ?"
        else:
            ans = rng.randint(1, top // 2)
            n = 2 * ans
            question, display = "half", f"{n} : 2 = ?"
        data = {"n": n, "answer": ans}
        tens, ones = n // 10 * 10, n % 10
        if n < 10 or ones == 0 or tens == 0:
            steps = [Step("double_plus_itself" if kind == "double" else "half_what_doubled", data)]
        elif kind == "double":
            steps = [Step("double_tens", {"tens": tens, "dt": 2 * tens}, ask=2 * tens, ask_key="double_tens"),
                     Step("double_ones", {"ones": ones, "do": 2 * ones}, ask=2 * ones, ask_key="double_ones"),
                     Step("double_join", {"dt": 2 * tens, "do": 2 * ones, "answer": ans})]
        elif tens % 20 == 0 and ones % 2 == 0:
            steps = [Step("half_tens", {"tens": tens, "ht": tens // 2}, ask=tens // 2, ask_key="half_tens"),
                     Step("half_ones", {"ones": ones, "ho": ones // 2}, ask=ones // 2, ask_key="half_ones"),
                     Step("half_join", {"ht": tens // 2, "ho": ones // 2, "answer": ans})]
        else:
            steps = [Step("half_what_doubled", data)]
        p = Problem(question=question, data=data, answer=ans, display=display, steps=steps,
                    hints=[Step(f"hint_{question}", data)])
        if kind == "double":
            p.add_mistake(n + 1, "added_one")
            p.add_mistake(n // 2 if n % 2 == 0 else None, "halved_instead")
        else:
            p.add_mistake(2 * n, "doubled_instead")
        return p
