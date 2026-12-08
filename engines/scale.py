"""Scale (målestok): from a map or a drawing to real life and back, and
drawings made bigger than the thing itself.

Knobs: ``forms`` (map, back, model, enlarge) and ``scales`` (which map
scales). Strategy taught: 1 : 1000 means 1 cm on the paper is 1000 cm in
real life – change that to metres first, then multiply.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

# scale -> (how far 1 cm on the paper is in real life, in that unit)
MAP = {100: (1, "m"), 1000: (10, "m"), 10000: (100, "m"), 100000: (1, "km"), 50000: (500, "m"), 25000: (250, "m")}


class Scale(Engine):
    id = "scale"
    grade_from, grade_to = "g4", "g8"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["map"], choices=["map", "back", "model", "enlarge"]),
        Param("scales", "list", default=[100, 1000], choices=sorted(MAP)),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "model":
            return self.model(rng.choice([10, 20, 50]), rng.randint(2, 9))
        if form == "enlarge":
            return self.enlarge(rng.choice([2, 5, 10]), rng.randint(2, 9))
        s = rng.choice(params["scales"])
        cm = rng.randint(2, 12)
        if form == "back":
            return self.back(s, cm)
        return self.map(s, cm)

    def _drawing(self, scale, paper, real, unknown, steps, big=False):
        return {"kind": "scale", "scale": scale, "paper": paper, "real": real, "unknown": unknown, "big": big,
                "states": [{"reveal": False}] * (steps - 1) + [{"reveal": True}]}

    def map(self, s, cm):
        per, unit = MAP[s]
        ans = cm * per
        data = {"s": s, "cm": cm, "per": per, "unit": unit, "answer": ans}
        steps = [Step("sc_one_cm", data), Step("sc_times", data, ask=ans, ask_key="sc_times")]
        p = Problem(question="sc_map", data=data, answer=ans, kind=NUMBER, display=f"1 : {s}", steps=steps,
                    hints=[Step("hint_sc_one_cm", data)],
                    drawing=self._drawing(f"1 : {s}", f"{cm} cm", f"{ans} {unit}", "real", len(steps)))
        if cm * s != ans:
            p.add_mistake(cm * s, "sc_forgot_units")
        return p

    def back(self, s, cm):
        per, unit = MAP[s]
        real = cm * per
        data = {"s": s, "real": real, "per": per, "unit": unit, "answer": cm}
        steps = [Step("sc_one_cm", data), Step("sc_divide", data, ask=cm, ask_key="sc_divide")]
        p = Problem(question="sc_back", data=data, answer=cm, kind=NUMBER, display=f"1 : {s}", steps=steps,
                    hints=[Step("hint_sc_back", data)],
                    drawing=self._drawing(f"1 : {s}", f"{cm} cm", f"{real} {unit}", "paper", len(steps)))
        if real * per != cm:
            p.add_mistake(real * per, "sc_multiplied")
        return p

    def model(self, s, cm):
        ans = cm * s
        data = {"s": s, "cm": cm, "answer": ans}
        steps = [Step("sc_model", data, ask=ans, ask_key="sc_model")]
        p = Problem(question="sc_model", data=data, answer=ans, kind=NUMBER, display=f"1 : {s}", steps=steps,
                    hints=[Step("hint_sc_model", data)],
                    drawing=self._drawing(f"1 : {s}", f"{cm} cm", f"{ans} cm", "real", len(steps)))
        if cm + s != ans:
            p.add_mistake(cm + s, "sc_added")
        return p

    def enlarge(self, s, mm):
        ans = mm * s
        data = {"s": s, "mm": mm, "answer": ans}
        steps = [Step("sc_enlarge", data, ask=ans, ask_key="sc_enlarge")]
        p = Problem(question="sc_enlarge", data=data, answer=ans, kind=NUMBER, display=f"{s} : 1", steps=steps,
                    hints=[Step("hint_sc_enlarge", data)],
                    drawing=self._drawing(f"{s} : 1", f"{ans} mm", f"{mm} mm", "paper", len(steps), big=True))
        if mm % s == 0:
            p.add_mistake(mm // s, "sc_divided")
        return p
