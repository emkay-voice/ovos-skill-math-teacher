"""Bar charts: read how many, find the most and the least, how many more,
and how many in all.

Knobs: ``forms`` (read, most, least, difference, total), ``scale`` (what
one line on the chart counts: 1, 2, 5 or 10) and ``bars`` (how many bars).
Strategy taught: go from the top of the bar straight across to the numbers
at the side; check what one line counts before reading.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step, SCREEN

THEMES = {
    "fruit": ["apples", "bananas", "pears", "oranges", "plums"],
    "pets": ["dogs", "cats", "rabbits", "fish", "hamsters"],
    "sports": ["football", "swimming", "handball", "dancing", "riding"],
}
ITEMS = [item for items in THEMES.values() for item in items]


class Charts(Engine):
    id = "charts"
    grade_from, grade_to = "g2", "g6"
    voice_fit = SCREEN
    params = [
        Param("forms", "list", default=["read"], choices=["read", "most", "least", "difference", "total"]),
        Param("scale", "int", default=1, min=1, max=10),
        Param("bars", "int", default=4, min=3, max=5),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        scale, n = params["scale"], params["bars"]
        theme = rng.choice(sorted(THEMES))
        items = rng.sample(THEMES[theme], n)
        values = [v * scale for v in rng.sample(range(1, 11), n)]       # all different: one tallest, one lowest
        bars = dict(zip(items, values))
        data = {"theme": theme, "scale": scale}
        focus = []
        mistakes = []
        if form == "read":
            item = rng.choice(items)
            ans = bars[item]
            data.update(item=item, answer=ans, lines=ans // scale)
            key = "ch_read" if scale == 1 else "ch_read_scale"
            steps = [Step(key, data, ask=ans, ask_key=key)]
            focus = [item]
            if scale > 1:
                mistakes.append((ans // scale, "counted_the_lines"))
            kind, question = NUMBER, "chart_read"
        elif form in ("most", "least"):
            pick = max if form == "most" else min
            item = pick(items, key=bars.get)
            ans = item
            data.update(item=item, answer=item, value=bars[item])
            steps = [Step(f"ch_{form}", data)]
            other = (min if form == "most" else max)(items, key=bars.get)
            mistakes.append((other, "most_and_least"))
            kind, question = CHOICE, f"chart_{form}"
        elif form == "difference":
            x, y = rng.sample(items, 2)
            if bars[x] < bars[y]:
                x, y = y, x
            ans = bars[x] - bars[y]
            data.update(item=x, item2=y, a=bars[x], b=bars[y], answer=ans)
            steps = [Step("ch_read_two", data), Step("ch_difference", data, ask=ans, ask_key="ch_difference")]
            focus = [x, y]
            mistakes.append((bars[x] + bars[y], "added_not_took"))
            kind, question = NUMBER, "chart_difference"
        else:
            ans = sum(values)
            data.update(nums=values, answer=ans)
            steps = [Step("ch_read_all", data), Step("ch_total", data, ask=ans, ask_key="ch_total")]
            focus = list(items)
            kind, question = NUMBER, "chart_total"
        p = Problem(question=question, data=data, answer=ans, kind=kind,
                    choices=list(items) if kind == CHOICE else [],
                    display="?", steps=steps, hints=[Step(f"hint_ch_{form}", data)],
                    drawing={"kind": "bar_chart", "items": items, "values": values, "scale": scale,
                             "focus": focus, "answer_item": data.get("item") if kind == CHOICE else None,
                             "states": [{"reveal": False}] * (len(steps) - 1) + [{"reveal": True}]})
        for value, key in mistakes:
            if value != ans:
                p.add_mistake(value, key)
        return p
