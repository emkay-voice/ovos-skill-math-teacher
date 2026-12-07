"""Number patterns: 5, 10, __, 20 – counting on, back and in steps.

Knobs: ``steps`` (the step sizes used), ``max_start``, ``down`` (counting
back too) and ``length``. Strategy taught: find the step between two numbers
next to each other, then take that step from the number before the gap.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class NumberPatterns(Engine):
    id = "number_patterns"
    grade_from, grade_to = "k", "g4"
    voice_fit = VOICE
    params = [
        Param("steps", "list", default=[1, 2], choices=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 25, 50, 100]),
        Param("max_start", "int", default=20, min=1, max=1000),
        Param("down", "bool", default=False),
        Param("length", "int", default=4, min=4, max=6),
    ]

    def make(self, params, rng):
        step = rng.choice(params["steps"])
        down = params["down"] and rng.random() < 0.5
        length = params["length"]
        if down:
            start = rng.randint(step * (length - 1), params["max_start"] + step * (length - 1))
            seq = [start - step * i for i in range(length)]
        else:
            start = rng.randint(0, params["max_start"])
            seq = [start + step * i for i in range(length)]
        gap = rng.randint(2, length - 1)               # never the first two: the step must show
        ans = seq[gap]
        shown = [None if i == gap else v for i, v in enumerate(seq)]
        data = {"seq": shown, "step": step, "a": seq[0], "b": seq[1], "prev": seq[gap - 1], "answer": ans}
        steps = [Step("np_step_down" if down else "np_step_up", data, ask=step, ask_key="np_step"),
                 Step("np_fill_down" if down else "np_fill_up", data, ask=ans, ask_key="np_fill_down" if down else "np_fill_up")]
        p = Problem(question="pattern", data=data, answer=ans,
                    display=", ".join("__" if v is None else str(v) for v in shown), steps=steps,
                    hints=[Step("hint_np_step", data)])
        p.add_mistake(seq[gap - 1] + (1 if not down else -1), "counted_in_ones")
        p.add_mistake(seq[gap - 1] - step if not down else seq[gap - 1] + step, "wrong_direction")
        return p
