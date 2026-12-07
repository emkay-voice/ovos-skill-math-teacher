"""Units: 3 m = ? cm, 4000 g = ? kg, 2 m 35 cm = ? cm.

Knobs: ``pairs`` (which units: "m_cm", "cm_mm", "km_m", "kg_g", "l_ml",
"l_dl", "h_min"), ``way`` (big to small, small to big, mixed, or two units
together) and ``max`` (how many of the big unit). Strategy taught: know how
many small units make one big – then times to go to the small unit, divide to
go to the big one.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step

PAIRS = {"m_cm": ("m", "cm", 100), "cm_mm": ("cm", "mm", 10), "km_m": ("km", "m", 1000),
         "kg_g": ("kg", "g", 1000), "l_ml": ("l", "ml", 1000), "l_dl": ("l", "dl", 10),
         "h_min": ("h", "min", 60)}


class Units(Engine):
    id = "units"
    grade_from, grade_to = "g2", "g6"
    voice_fit = VOICE
    params = [
        Param("pairs", "list", default=["m_cm"], choices=list(PAIRS)),
        Param("way", "choice", default="to_small", choices=["to_small", "to_big", "both", "two_units"]),
        Param("max", "int", default=5, min=2, max=100),
    ]

    def make(self, params, rng):
        big, small, factor = PAIRS[rng.choice(params["pairs"])]
        way = params["way"] if params["way"] != "both" else rng.choice(["to_small", "to_big"])
        n = rng.randint(2, params["max"])
        data = {"big": big, "big1": big, "small": small, "factor": factor, "n": n, "m": n * factor}
        how = Step("un_how_many", data, ask=factor, ask_key="un_how_many")
        if way == "to_small":
            ans = n * factor
            steps = [how, Step("un_times", {**data, "answer": ans}, ask=ans, ask_key="un_times")]
            q, display = "units_to_small", f"{n} {big} = ? {small}"
            wrong = n * 10 if factor != 10 else n * 100
        elif way == "to_big":
            ans = n
            steps = [how, Step("un_divide", {**data, "answer": ans}, ask=ans, ask_key="un_divide")]
            q, display = "units_to_big", f"{n * factor} {small} = ? {big}"
            wrong = n * factor // 10 if factor != 10 else None
        else:
            rest = rng.randint(1, factor - 1)
            ans = n * factor + rest
            data.update(rest=rest)
            steps = [how, Step("un_times", {**data, "answer": n * factor}, ask=n * factor, ask_key="un_times"),
                     Step("un_add", {**data, "answer": ans}, ask=ans, ask_key="un_add")]
            q, display = "units_two", f"{n} {big} {rest} {small} = ? {small}"
            wrong = n * 10 + rest if factor != 10 else n * 100 + rest
            data["answer"] = ans
        data["answer"] = ans
        p = Problem(question=q, data=data, answer=ans, display=display, steps=steps,
                    hints=[Step("hint_un", data)])
        p.add_mistake(wrong, "wrong_factor")
        if way == "to_small":
            p.add_mistake(n, "same_number")
        if way == "to_big":
            p.add_mistake(n * factor * factor, "wrong_way")
        if way == "two_units":
            p.add_mistake(n * factor, "forgot_the_rest", nearly=True)
            p.add_mistake(n + rest, "added_as_is")
        return p
