"""Counting things: how many there are, one more and one less, and how many
more make ten on a ten frame.

Knobs: ``forms`` (count, one_more, one_less, make_ten) and ``max`` (the most
things). Strategy taught: touch each one once as you count; the last number
you say is how many there are.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

COLOURS = ["red", "blue", "green", "yellow"]


class Counting(Engine):
    id = "counting"
    grade_from, grade_to = "p3", "g1"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["count"], choices=["count", "one_more", "one_less", "make_ten"]),
        Param("max", "int", default=5, min=3, max=20),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        colour = rng.choice(COLOURS)
        if form == "make_ten":
            return self.make_ten(rng.randint(1, 9), colour)
        n = rng.randint(2 if form == "one_less" else 1, params["max"])
        if form == "one_more":
            return self.one_more(n, colour)
        if form == "one_less":
            return self.one_less(n, colour)
        return self.count(n, colour)

    def _drawing(self, n, colour, steps, frame=False, extra=0, gone=0):
        return {"kind": "count", "n": n, "colour": colour, "frame": frame, "extra": extra, "gone": gone,
                "states": [{"reveal": False}] * (steps - 1) + [{"reveal": True}]}

    def count(self, n, colour):
        data = {"n": n, "colour": colour, "answer": n}
        steps = [Step("cnt_touch", data), Step("cnt_last", data)]
        p = Problem(question="cnt_count", data=data, answer=n, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_cnt_touch", data)], drawing=self._drawing(n, colour, len(steps)))
        p.add_mistake(n + 1, "cnt_twice", nearly=True)
        if n > 1:
            p.add_mistake(n - 1, "cnt_missed", nearly=True)
        return p

    def one_more(self, n, colour):
        data = {"n": n, "colour": colour, "answer": n + 1}
        steps = [Step("cnt_one_more", data)]
        return Problem(question="cnt_one_more", data=data, answer=n + 1, kind=NUMBER, display=f"{n} + 1 = ?", steps=steps,
                       hints=[Step("hint_cnt_on", data)], drawing=self._drawing(n, colour, 1, extra=1))

    def one_less(self, n, colour):
        data = {"n": n, "colour": colour, "answer": n - 1}
        steps = [Step("cnt_one_less", data)]
        return Problem(question="cnt_one_less", data=data, answer=n - 1, kind=NUMBER, display=f"{n} − 1 = ?", steps=steps,
                       hints=[Step("hint_cnt_back", data)], drawing=self._drawing(n, colour, 1, gone=1))

    def make_ten(self, n, colour):
        ans = 10 - n
        data = {"n": n, "colour": colour, "answer": ans}
        steps = [Step("cnt_empty", data, ask=ans, ask_key="cnt_empty")]
        p = Problem(question="cnt_make_ten", data=data, answer=ans, kind=NUMBER, display=f"{n} + ? = 10", steps=steps,
                    hints=[Step("hint_cnt_frame", data)], drawing=self._drawing(n, colour, 1, frame=True))
        p.add_mistake(n, "cnt_counted_full")
        return p
