"""Pie charts: which slice is biggest, how many a slice is when the circle
is a fraction or a percent of everyone, and the percent that's missing.

Knobs: ``forms`` (biggest, fraction, percent, missing). Strategy taught: the
whole circle is everyone – all of it, 100 %; a slice is a part of that whole.
"""
from fractions import Fraction

from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

from .charts import THEMES

FRACTION_SPLITS = [("1/2", "1/4", "1/4"), ("1/2", "1/3", "1/6"), ("1/3", "1/3", "1/3"), ("1/4", "1/4", "1/2"),
                   ("1/2", "1/4", "1/8", "1/8"), ("3/4", "1/4"), ("2/3", "1/6", "1/6"), ("1/4", "1/4", "1/4", "1/4")]
PERCENT_SPLITS = [(50, 25, 25), (40, 30, 20, 10), (60, 25, 15), (45, 35, 20), (30, 25, 25, 20), (50, 20, 20, 10),
                  (70, 20, 10), (35, 30, 20, 15)]
TOTALS = [20, 40, 60, 80, 100, 200, 300, 400]


class PieCharts(Engine):
    id = "pie_charts"
    grade_from, grade_to = "g3", "g7"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["biggest"], choices=["biggest", "fraction", "percent", "missing"]),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        theme = rng.choice(sorted(THEMES))
        if form in ("biggest", "percent", "missing"):
            split = list(rng.choice(PERCENT_SPLITS))
            if form == "biggest":
                split = list(rng.choice([s for s in PERCENT_SPLITS if s[0] != s[1]]))
            rng.shuffle(split)
            items = rng.sample(THEMES[theme], len(split))
            if form == "biggest":
                return self.biggest(theme, items, split)
            if form == "missing":
                return self.missing(theme, items, split, rng.randrange(len(split)))
            total = rng.choice([t for t in TOTALS if all(t * p % 100 == 0 for p in split)])
            return self.percent(theme, items, split, total, rng.randrange(len(split)))
        split = list(rng.choice(FRACTION_SPLITS))
        rng.shuffle(split)
        items = rng.sample(THEMES[theme], len(split))
        dens = [Fraction(f).denominator for f in split]
        total = rng.choice([t for t in range(12, 121, 4) if all(t % d == 0 for d in dens)])
        return self.fraction(theme, items, split, total, rng.randrange(len(split)))

    def _drawing(self, items, shares, labels, focus, answer_label=None):
        return {"kind": "pie", "items": items, "shares": shares, "labels": labels, "focus": focus,
                "answer_label": answer_label, "states": [{"reveal": False}, {"reveal": True}]}

    def biggest(self, theme, items, split):
        i = max(range(len(split)), key=split.__getitem__)
        small = min(range(len(split)), key=split.__getitem__)
        data = {"theme": theme, "item": items[i], "answer": items[i]}
        steps = [Step("pie_look", data), Step("pie_biggest", data)]
        p = Problem(question="pie_biggest", data=data, answer=items[i], kind=CHOICE, choices=list(items), display="?",
                    steps=steps, hints=[Step("hint_pie_biggest", data)],
                    drawing=self._drawing(items, [s / 100 for s in split], [""] * len(split), [items[i]]))
        p.add_mistake(items[small], "pie_smallest")
        return p

    def fraction(self, theme, items, split, total, i):
        f = Fraction(split[i])
        part = total // f.denominator
        ans = part * f.numerator
        data = {"theme": theme, "item": items[i], "frac": split[i], "total": total, "part": part, "answer": ans}
        steps = [Step("pie_whole", data), Step("pie_share", data, ask=part, ask_key="pie_share")]
        if f.numerator > 1:
            steps.append(Step("pie_take", data, ask=ans, ask_key="pie_take"))
        p = Problem(question="pie_fraction", data=data, answer=ans, kind=NUMBER, display=f"{split[i]} · {total} = ?",
                    steps=steps, hints=[Step("hint_pie_fraction", data)],
                    drawing=self._drawing(items, [float(Fraction(s)) for s in split], list(split), [items[i]],
                                          str(ans)))
        p.drawing["states"] = [{"reveal": False}] * (len(steps) - 1) + [{"reveal": True}]
        if f.numerator > 1:
            p.add_mistake(part, "pie_one_part", nearly=True)
        return p

    def percent(self, theme, items, split, total, i):
        pc = split[i]
        ans = total * pc // 100
        data = {"theme": theme, "item": items[i], "pc": pc, "total": total, "answer": ans}
        steps = [Step("pie_hundred", data), Step("pie_percent_of", data, ask=ans, ask_key="pie_percent_of")]
        p = Problem(question="pie_percent", data=data, answer=ans, kind=NUMBER, display=f"{pc} % · {total} = ?",
                    steps=steps, hints=[Step("hint_pie_percent", data)],
                    drawing=self._drawing(items, [s / 100 for s in split], [f"{s} %" for s in split], [items[i]],
                                          str(ans)))
        if total != 100:
            p.add_mistake(pc, "pie_percent_is_not_count")
        return p

    def missing(self, theme, items, split, i):
        ans = split[i]
        others = [s for k, s in enumerate(split) if k != i]
        data = {"theme": theme, "item": items[i], "nums": others, "sum": sum(others), "answer": ans}
        steps = [Step("pie_add_others", data, ask=sum(others), ask_key="pie_add_others"),
                 Step("pie_rest", data, ask=ans, ask_key="pie_rest")]
        labels = [f"{s} %" if k != i else "?" for k, s in enumerate(split)]
        p = Problem(question="pie_missing", data=data, answer=ans, kind=NUMBER, display="100 % − … = ?",
                    steps=steps, hints=[Step("hint_pie_missing", data)],
                    drawing=self._drawing(items, [s / 100 for s in split], labels, [items[i]], f"{ans} %"))
        p.add_mistake(sum(others), "pie_added_others")
        return p
