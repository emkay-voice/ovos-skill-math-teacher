"""Fractions, decimals and percent: the same amount written three ways.
1/4 = 0,25 = 25 %, and how many percent 15 is of 60.

Knobs: ``forms`` (frac_to_pct, pct_to_frac, dec_to_pct, pct_to_dec,
frac_to_dec, what_percent) and ``dens`` (the bottom numbers). Strategy
taught: percent means per hundred – make the bottom number 100 and the top
is the percent; as a decimal it is hundredths, two places after the comma.
"""
from math import gcd

from ovos_teacher_core.engine import VOICE, NUMBER, TEXT, Engine, Param, Problem, Step

DENS = [2, 4, 5, 10, 20, 25, 50]
FORMS = ["frac_to_pct", "pct_to_frac", "dec_to_pct", "pct_to_dec", "frac_to_dec", "what_percent"]


class PercentConversions(Engine):
    id = "percent_conversions"
    grade_from, grade_to = "g5", "g8"
    voice_fit = VOICE
    params = [
        Param("forms", "list", default=["frac_to_pct"], choices=FORMS),
        Param("dens", "list", default=[2, 4, 10], choices=DENS),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        d = rng.choice(params["dens"])
        n = rng.randint(1, d - 1)
        if form == "what_percent":
            m = rng.randint(1, 10 if d <= 10 else 4)
            return self.what_percent(n * m, d * m)
        return self.build(form, n, d)

    def build(self, form, n, d):
        k = 100 // d
        pct = n * k
        dec = round(pct / 100, 2)
        g = gcd(pct, 100)
        frac, simple = f"{n}/{d}", f"{pct // g}/{100 // g}"
        data = {"n": n, "d": d, "k": k, "pct": pct, "dec": dec, "frac": frac, "simple": simple,
                "pct100": f"{pct}/100"}
        mistakes = []
        if form == "frac_to_pct":
            ans, kind, q = pct, NUMBER, "frac_to_pct"
            steps = [Step("pc_to_hundred", data, ask=k, ask_key="pc_to_hundred"),
                     Step("pc_top_too", data, ask=pct, ask_key="pc_top_too")]
            mistakes = [(n, "the_top_is_not_percent"), (round(100 / d) if d else None, "one_part_only")]
        elif form == "frac_to_dec":
            ans, kind, q = dec, NUMBER, "frac_to_dec"
            steps = [Step("pc_to_hundred", data, ask=k, ask_key="pc_to_hundred"),
                     Step("pc_hundredths", data, ask=dec, ask_key="pc_hundredths")]
            mistakes = [(round(n / 10, 2), "top_after_comma")]
        elif form == "pct_to_frac":
            ans, kind, q = simple, TEXT, "pct_to_frac"
            steps = [Step("pc_per_hundred", data)]
            if simple != f"{pct}/100":
                steps.append(Step("pc_shorten", {**data, "g": g}, ask=simple, ask_key="pc_shorten"))
        elif form == "pct_to_dec":
            ans, kind, q = dec, NUMBER, "pct_to_dec"
            steps = [Step("pc_divide_hundred", data, ask=dec, ask_key="pc_divide_hundred")]
            mistakes = [(pct / 10, "one_place_only")]
        else:  # dec_to_pct
            ans, kind, q = pct, NUMBER, "dec_to_pct"
            steps = [Step("pc_times_hundred", data, ask=pct, ask_key="pc_times_hundred")]
            mistakes = [(dec * 10, "one_place_only")]
        data["answer"] = ans
        p = Problem(question=q, data=data, answer=ans, kind=kind,
                    accepted=[data["pct100"], frac] if kind == TEXT else [],
                    display="?", steps=steps, hints=[Step("hint_pc", data)])
        for value, key in mistakes:
            if value is not None and value != ans:
                p.add_mistake(value, key)
        return p

    def what_percent(self, part, whole):
        """How many percent is part of whole? Also homework help: "hvor mange
        procent er 15 af 60". None unless it comes out whole."""
        if not whole or part < 0 or (part * 100) % whole:
            return None
        ans = part * 100 // whole
        g = gcd(part, whole)
        data = {"part": part, "whole": whole, "frac": f"{part}/{whole}", "simple": f"{part // g}/{whole // g}",
                "answer": ans}
        steps = [Step("pc_as_fraction", data)]
        if 100 % (whole // g) == 0 and whole != 100:
            k = 100 // (whole // g)
            data.update(k=k, sn=part // g, sd=whole // g)
            steps += [Step("pc_simplest", data),
                      Step("pc_part_to_hundred", data, ask=ans, ask_key="pc_part_to_hundred")]
        else:
            steps.append(Step("pc_divide_times_hundred", data, ask=ans, ask_key="pc_divide_times_hundred"))
        p = Problem(question="what_percent", data=data, answer=ans, kind=NUMBER, display=f"{part} / {whole} = ? %",
                    steps=steps, hints=[Step("hint_pc_what", data)])
        if part != ans:
            p.add_mistake(part, "said_the_part")
        return p
