"""The number line: which number is the arrow on? What is halfway between
40 and 60?

Knobs: ``form`` (arrow, halfway or both), ``steps`` (what one mark is worth:
1, 2, 5, 10, 100 …) and ``max`` (how far the line goes). Strategy taught: find
what one mark is worth first – the distance divided by the number of jumps –
then count the jumps. Halfway: the distance, half of it, and from the start.
"""
from ovos_teacher_core.engine import BOTH, Engine, Param, Problem, Step

JUMPS = 10                     # an arrow line always has ten equal jumps


class NumberLine(Engine):
    id = "number_line"
    grade_from, grade_to = "k", "g5"
    voice_fit = BOTH
    params = [
        Param("form", "choice", default="arrow", choices=["arrow", "halfway", "both"]),
        Param("steps", "list", default=[1], choices=[1, 2, 5, 10, 20, 25, 50, 100, 1000]),
        Param("max", "int", default=20, min=10, max=100000),
    ]

    def make(self, params, rng):
        form = params["form"] if params["form"] != "both" else rng.choice(["arrow", "halfway"])
        step = rng.choice(params["steps"])
        if form == "arrow":
            span = step * JUMPS
            start = rng.randint(0, max(0, (params["max"] - span) // span)) * span
            end = start + span
            k = rng.randint(1, JUMPS - 1)
            ans = start + k * step
            data = {"start": start, "end": end, "step": step, "k": k, "jumps": JUMPS, "answer": ans}
            steps = [Step("nl_step", data, ask=step, ask_key="nl_step"),
                     Step("nl_count", data, ask=ans, ask_key="nl_count")]
            p = Problem(question="number_line_arrow", data=data, answer=ans, display=f"{start} … ? … {end}",
                        steps=steps, hints=[Step("hint_nl_arrow", data)],
                        drawing={"kind": "numberline", "start": start, "end": end, "step": step,
                                 "arrow": ans, "states": [{"one": True}, {"jumps": k}]})
            if step != 1:
                p.add_mistake(start + k, "counted_ones")
            return p
        half_jumps = rng.randint(1, 5)
        gap = 2 * half_jumps * step
        a = rng.randint(0, max(0, (params["max"] - gap) // step)) * step
        b, half = a + gap, gap // 2
        ans = a + half
        data = {"a": a, "b": b, "gap": gap, "half": half, "answer": ans}
        steps = [Step("nl_gap", data, ask=gap, ask_key="nl_gap"),
                 Step("nl_half", data, ask=half, ask_key="nl_half"),
                 Step("nl_add", data, ask=ans, ask_key="nl_add")]
        p = Problem(question="number_line_halfway", data=data, answer=ans, display=f"{a} … ? … {b}",
                    steps=steps, hints=[Step("hint_nl_half", data)],
                    drawing={"kind": "numberline", "start": a, "end": b, "step": step, "arrow": ans,
                             "ends": True, "states": [{"gap": True}, {"half": True}, {"half": True}]})
        p.add_mistake(half, "gave_half_the_gap", nearly=True)
        p.add_mistake(gap, "gave_the_gap")
        return p
