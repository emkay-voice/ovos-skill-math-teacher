"""Percentages: 50 % of 80, 10 % of 350, 30 % of 60, 15 % of 40, 7 % of 300.

Knobs: ``percents`` (which percentages) and ``max`` (how big the amount may
be). Strategy taught: percent means "out of a hundred". 50 % is half, 25 %
half of the half, 10 % is divided by ten – and from there 30 % is three
times 10 %, 5 % half of 10 %. Anything else goes through 1 %.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step

PERCENTS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 75, 80, 90]


class Percentages(Engine):
    id = "percentages"
    grade_from, grade_to = "g5", "g8"
    voice_fit = VOICE
    params = [
        Param("percents", "list", default=[50, 10], choices=PERCENTS),
        Param("max", "int", default=200, min=20, max=10000),
    ]

    def make(self, params, rng):
        p_ = rng.choice(params["percents"])
        if p_ in (50, 25, 75):
            step = 4 if p_ != 50 else 2
        elif p_ % 10 == 0:
            step = 10
        elif p_ % 5 == 0:
            step = 20
        else:
            step = 100
        amount = rng.randint(1, max(1, params["max"] // step)) * step
        ans = amount * p_ // 100
        half, ten, one = amount // 2, amount // 10, amount // 100
        data = {"p": p_, "amount": amount, "answer": ans, "half": half, "ten": ten, "one": one,
                "k": p_ // 10, "tens": ten * (p_ // 10)}
        if p_ == 50:
            steps = [Step("pc_half", data, ask=ans, ask_key="pc_half")]
        elif p_ in (25, 75):
            quarter = half // 2
            data.update(quarter=quarter)
            steps = [Step("pc_half", data, ask=half, ask_key="pc_half"),
                     Step("pc_quarter", data, ask=quarter, ask_key="pc_quarter")]
            if p_ == 75:
                steps.append(Step("pc_three_quarters", data, ask=ans, ask_key="pc_three_quarters"))
        elif p_ % 5 == 0:
            steps = [Step("pc_ten", data, ask=ten, ask_key="pc_ten")]
            if p_ // 10 > 1:
                steps.append(Step("pc_times_ten", data, ask=data["tens"], ask_key="pc_times_ten"))
            if p_ % 10 == 5:
                data.update(five=ten // 2)
                steps.append(Step("pc_five", data, ask=ten // 2, ask_key="pc_five"))
                if p_ > 5:
                    steps.append(Step("pc_join", data, ask=ans, ask_key="pc_join"))
        else:
            steps = [Step("pc_one", data, ask=one, ask_key="pc_one"),
                     Step("pc_times_one", data, ask=ans, ask_key="pc_times_one")]
        p = Problem(question="percent_of", data=data, answer=ans, display=f"{p_} % · {amount} = ?",
                    steps=steps, hints=[Step("hint_pc", data)])
        p.add_mistake(p_, "answered_the_percent")
        if p_ % 10 == 0 and p_ > 10:
            p.add_mistake(ten, "only_ten_percent", nearly=True)
        p.add_mistake(amount - ans, "the_rest", nearly=True)
        return p
