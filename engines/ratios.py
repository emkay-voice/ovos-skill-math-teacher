"""Ratios: 6 : 9 shortened, 20 shared in the ratio 2 : 3, and a recipe for 4
made for 10.

Knobs: ``forms`` (simplify, share, scale) and ``max`` (the size of the
numbers). Strategy taught: a ratio is how many parts each gets. Shorten it
like a fraction – divide both by the same number. To share, add the parts,
find what one part is worth, then take as many parts as each gets. To scale,
find what is needed for one first.
"""
from math import gcd

from ovos_teacher_core.engine import VOICE, NUMBER, TEXT, Engine, Param, Problem, Step


class Ratios(Engine):
    id = "ratios"
    grade_from, grade_to = "g5", "g8"
    voice_fit = VOICE
    params = [
        Param("forms", "list", default=["simplify"], choices=["simplify", "share", "scale"]),
        Param("max", "int", default=10, min=5, max=50),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        top = params["max"]
        if form == "simplify":
            while True:
                a, b = rng.randint(1, 9), rng.randint(1, 9)
                if a != b and gcd(a, b) == 1:
                    break
            k = rng.randint(2, max(2, top // max(a, b)))
            return self.simplify(a * k, b * k)
        if form == "share":
            while True:
                a, b = rng.randint(1, 5), rng.randint(1, 5)
                if a != b and gcd(a, b) == 1:
                    break
            one = rng.randint(2, max(2, top))
            return self.share((a + b) * one, a, b)
        per = rng.randint(2, 5)
        n = rng.choice([2, 4, 5])
        m = n * rng.randint(2, 3) if rng.random() < 0.5 else rng.choice([x for x in (3, 6, 8, 10, 12) if x != n])
        return self.scale(per * n, n, m, rng.randint(1, 3))

    def simplify(self, a, b):
        g = gcd(a, b)
        if g == 1:
            return None
        ans = f"{a // g}:{b // g}"
        data = {"a": a, "b": b, "g": g, "sa": a // g, "sb": b // g, "answer": ans}
        steps = [Step("ra_common", data, ask=g, ask_key="ra_common"), Step("ra_divide", data)]
        p = Problem(question="ratio_simplify", data=data, answer=ans, kind=TEXT, display=f"{a} : {b} = ?",
                    steps=steps, hints=[Step("hint_ra_simplify", data)])
        if g % 2 == 0 and g != 2:
            p.add_mistake(f"{a // 2}:{b // 2}", "not_all_the_way", nearly=True)
        return p

    def share(self, total, a, b):
        """Share ``total`` in the ratio a : b – how much does the first get?"""
        parts = a + b
        if total % parts:
            return None
        one = total // parts
        ans = a * one
        data = {"total": total, "a": a, "b": b, "parts": parts, "one": one, "answer": ans, "other": b * one}
        steps = [Step("ra_parts", data, ask=parts, ask_key="ra_parts"),
                 Step("ra_one_part", data, ask=one, ask_key="ra_one_part"),
                 Step("ra_first_gets", data, ask=ans, ask_key="ra_first_gets")]
        p = Problem(question="ratio_share", data=data, answer=ans, kind=NUMBER, display=f"{total} → {a} : {b}",
                    steps=steps, hints=[Step("hint_ra_share", data)])
        if total // a != ans and total % a == 0:
            p.add_mistake(total // a, "divided_by_one_part")
        if one != ans:
            p.add_mistake(one, "ratio_one_part")
        return p

    def scale(self, amount, n, m, thing=1):
        """A recipe: ``amount`` for n people – how much for m?"""
        if amount % n:
            return None
        per = amount // n
        ans = per * m
        data = {"amount": amount, "n": n, "m": m, "per": per, "answer": ans, "thing": f"t{thing}"}
        steps = [Step("ra_per_one", data, ask=per, ask_key="ra_per_one"),
                 Step("ra_for_m", data, ask=ans, ask_key="ra_for_m")]
        p = Problem(question="ratio_scale", data=data, answer=ans, kind=NUMBER, display=f"{n} → {amount}, {m} → ?",
                    steps=steps, hints=[Step("hint_ra_scale", data)])
        if amount + (m - n) != ans:
            p.add_mistake(amount + (m - n), "recipe_added")
        return p
