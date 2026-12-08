"""Arrays: dots set out in rows, the picture behind multiplication – how many
in all, how many rows, and the same array turned round.

Knobs: ``forms`` (count, rows, turn) and ``max_side`` (the most in a row or
column). Strategy taught: count one row, then count the rows – rows times
the number in a row; turned round it is the same number of dots.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step


class Arrays(Engine):
    id = "arrays"
    grade_from, grade_to = "g1", "g3"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["count"], choices=["count", "rows", "turn"]),
        Param("max_side", "int", default=5, min=3, max=10),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        rows, cols = rng.randint(2, params["max_side"]), rng.randint(2, params["max_side"])
        if form == "rows":
            return self.rows(rows, cols)
        if form == "turn":
            while rows == cols:
                cols = rng.randint(2, params["max_side"] + 1)
            return self.turn(rows, cols)
        return self.count(rows, cols)

    def _drawing(self, rows, cols, steps, turned=False):
        return {"kind": "array", "rows": rows, "cols": cols, "turned": turned,
                "states": [{"reveal": False}] * (steps - 1) + [{"reveal": True}]}

    def count(self, rows, cols):
        ans = rows * cols
        data = {"rows": rows, "cols": cols, "answer": ans}
        steps = [Step("arr_one_row", data), Step("arr_times", data, ask=ans, ask_key="arr_times")]
        p = Problem(question="arr_count", data=data, answer=ans, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_arr_count", data)], drawing=self._drawing(rows, cols, len(steps)))
        p.add_mistake(rows + cols, "arr_added", nearly=False)
        return p

    def rows(self, rows, cols):
        total = rows * cols
        data = {"rows": rows, "cols": cols, "total": total, "answer": rows}
        steps = [Step("arr_share", data, ask=rows, ask_key="arr_share")]
        p = Problem(question="arr_rows", data=data, answer=rows, kind=NUMBER, display=f"{total} : {cols} = ?",
                    steps=steps, hints=[Step("hint_arr_rows", data)], drawing=self._drawing(rows, cols, 1))
        if total - cols != rows:
            p.add_mistake(total - cols, "arr_took_away")
        return p

    def turn(self, rows, cols):
        ans = rows * cols
        data = {"rows": rows, "cols": cols, "answer": ans}
        steps = [Step("arr_turned", data), Step("arr_same", data)]
        return Problem(question="arr_turn", data=data, answer=ans, kind=NUMBER, display=f"{rows} · {cols} = {cols} · {rows}",
                       steps=steps, hints=[Step("hint_arr_turn", data)],
                       drawing=self._drawing(rows, cols, len(steps), turned=True))
