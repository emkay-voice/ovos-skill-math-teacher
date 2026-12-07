"""Perimeter and area: around the edge and the space inside.

Knobs: ``forms`` (grid, perimeter, area, missing_side, triangle), ``max``
(the longest side) and ``units`` (cm, m). Strategy taught: the perimeter is
all the way round – add every side. The area is how many squares fit
inside – rows times how many in a row, length times width. A triangle is
half of the rectangle around it.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step


class AreaPerimeter(Engine):
    id = "area_perimeter"
    grade_from, grade_to = "g3", "g7"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["grid"], choices=["grid", "perimeter", "area", "missing_side", "triangle"]),
        Param("max", "int", default=8, min=4, max=20),
        Param("units", "list", default=["cm"], choices=["cm", "m"]),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        top = params["max"]
        unit = rng.choice(params["units"])
        w = rng.randint(2, top)
        h = rng.randint(2, top)
        if w == h and form != "grid":
            h = h - 1 if h > 2 else h + 1
        w, h = max(w, h), min(w, h)                  # lying down: the long side at the bottom
        return self.build(form, w, h, unit, rng.randint(0, w))

    def for_values(self, form, w, h, unit="cm", area=None):
        """Homework help: the perimeter or area of a w × h rectangle, the area of a
        triangle (base w, height h), or the missing side when the area is known."""
        if form == "missing_side":
            if not area or not w or area % w:
                return None
            w, h = w, area // w
        if not (isinstance(w, int) and isinstance(h, int)) or w < 1 or h < 1:
            return None
        if form == "triangle" and (w * h) % 2:
            return None
        if form != "missing_side" and form != "triangle":
            w, h = max(w, h), min(w, h)
        return self.build(form, w, h, unit, 0)

    def build(self, form, w, h, unit, apex):
        data = {"w": w, "h": h, "unit": unit, "sq_unit": unit}
        drawing = {"kind": "rect", "w": w, "h": h, "unit": unit, "shape": "rect", "grid": False,
                   "labels": "two", "unknown": None}
        mistakes = []
        if form == "grid":
            ans = w * h
            data.update(answer=ans)
            steps = [Step("ap_grid_rows", data, ask=ans, ask_key="ap_grid_rows")]
            drawing.update(grid=True, labels="none")
            mistakes.append((2 * (w + h), "counted_the_edge"))
            question = "area_grid"
        elif form == "perimeter":
            ans = 2 * (w + h)
            data.update(answer=ans, half=w + h)
            steps = [Step("ap_perimeter_half", data, ask=w + h, ask_key="ap_perimeter_half"),
                     Step("ap_perimeter_double", data, ask=ans, ask_key="ap_perimeter_double")]
            drawing.update(labels="four")
            mistakes += [(w * h, "area_not_perimeter"), (w + h, "only_two_sides")]
            question = "perimeter"
        elif form == "area":
            ans = w * h
            data.update(answer=ans)
            steps = [Step("ap_area", data, ask=ans, ask_key="ap_area")]
            mistakes.append((2 * (w + h), "perimeter_not_area"))
            question = "area"
        elif form == "missing_side":
            area = w * h
            ans = h
            data.update(area=area, answer=ans)
            steps = [Step("ap_missing_side", data, ask=ans, ask_key="ap_missing_side")]
            drawing.update(unknown="h", area=area)
            mistakes.append((area - w, "took_away_not_divided"))
            question = "area_missing_side"
        else:
            if (w * h) % 2:
                w += 1                                # a whole-number answer
            ans = w * h // 2
            data.update(w=w, rect=w * h, answer=ans)
            steps = [Step("ap_tri_rect", data, ask=w * h, ask_key="ap_tri_rect"),
                     Step("ap_tri_half", data, ask=ans, ask_key="ap_tri_half")]
            drawing.update(w=w, shape="triangle", apex=min(apex, w))
            mistakes.append((w * h, "forgot_the_half"))
            question = "area_triangle"
        drawing["states"] = [{"reveal": False}] * (len(steps) - 1) + [{"reveal": True}]
        drawing["answer"] = ans
        p = Problem(question=question, data=data, answer=ans, kind=NUMBER, display="?", steps=steps,
                    hints=[Step(f"hint_ap_{form}", data)], drawing=drawing)
        for value, key in mistakes:
            if value != ans:
                p.add_mistake(value, key)
        return p
