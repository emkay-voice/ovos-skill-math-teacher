"""Fractions of amounts: half of 12, a quarter of 20, three fifths of 35.

Knobs: ``dens`` (which denominators), ``unit_only`` (only 1/n, or also 3/4
…) and ``max_part`` (how big one part may be). Strategy taught: share the
amount into the parts first (divide by the bottom number), then take as many
parts as the top number says.
"""
from math import gcd

from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class FractionsOfAmounts(Engine):
    id = "fractions_of_amounts"
    grade_from, grade_to = "g1", "g6"
    voice_fit = VOICE
    params = [
        Param("dens", "list", default=[2], choices=[2, 3, 4, 5, 6, 8, 10]),
        Param("unit_only", "bool", default=True),
        Param("max_part", "int", default=10, min=2, max=100),
    ]

    def make(self, params, rng):
        den = rng.choice(params["dens"])
        num = 1 if params["unit_only"] else rng.choice([n for n in range(1, den) if gcd(n, den) == 1])  # 3/4, never 2/4
        part = rng.randint(2, params["max_part"])
        amount = part * den
        ans = part * num
        frac = f"{num}/{den}"
        data = {"frac": frac, "num": num, "den": den, "amount": amount, "part": part, "answer": ans}
        steps = [Step("fr_share", data, ask=part, ask_key="fr_share")]
        if num > 1:
            steps.append(Step("fr_take", data, ask=ans, ask_key="fr_take"))
        p = Problem(question="fraction_of", data=data, answer=ans, display=f"{frac} · {amount} = ?",
                    steps=steps, hints=[Step("hint_fr", data)])
        if num > 1:
            p.add_mistake(part, "forgot_the_top", nearly=True)
            p.add_mistake(amount // num if amount % num == 0 else None, "divided_by_top")
        p.add_mistake(amount * den, "multiplied_instead")
        return p
