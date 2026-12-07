"""Time: how long from 14:35 to 15:10?

Knobs: ``minutes`` (start times on whole hours, half hours, fives or any
minute) and ``max_minutes`` (how long it may last). Strategy taught: go to
the next whole hour first, then whole hours, then the rest – and add up the
minutes.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


def clock(minutes_of_day: int) -> str:
    h, m = divmod(minutes_of_day % (24 * 60), 60)
    return f"{h}:{m:02d}"


class ClockTime(Engine):
    id = "clock_time"
    grade_from, grade_to = "g2", "g5"
    voice_fit = VOICE
    params = [
        Param("minutes", "choice", default="half_hours", choices=["whole_hours", "half_hours", "fives", "any"]),
        Param("max_minutes", "int", default=60, min=30, max=180),
    ]

    def make(self, params, rng):
        step = {"whole_hours": 60, "half_hours": 30, "fives": 5, "any": 1}[params["minutes"]]
        dur_step = step
        while True:
            start = rng.randint(7 * 60 // step, 20 * 60 // step) * step
            dur = rng.randint(1, params["max_minutes"] // dur_step) * dur_step
            if dur >= 5:
                break
        end = start + dur
        hour = -(-start // 60) * 60                      # the next whole hour (or start itself)
        data = {"start": clock(start), "end": clock(end), "answer": dur}
        sm, em = start % 60, end % 60 or 60
        if end <= hour or start == hour and dur < 60:
            steps = [Step("tm_within", data, ask=dur, ask_key="tm_within")]
            states = [{"clock": 0, "arc": [sm, sm + dur]}]
        else:
            first, hours = hour - start, (end - hour) // 60
            last = end - hour - hours * 60
            data.update(hour=clock(hour), first=first, hours=hours, hour_minutes=hours * 60,
                        last_hour=clock(hour + hours * 60), last=last)
            steps, states = [], []
            if first:
                steps.append(Step("tm_to_hour", data, ask=first, ask_key="tm_to_hour"))
                states.append({"clock": 0, "arc": [sm, 60]})
            if hours:
                steps.append(Step("tm_hours", data, ask=hours * 60, ask_key="tm_hours"))
                states.append({"clock": 1 if not last else None, "arc": [0, 60]})
            if last:
                steps.append(Step("tm_rest", data, ask=last, ask_key="tm_rest"))
                states.append({"clock": 1, "arc": [0, last]})
            if len(steps) > 1:
                parts = [v for v in (first, hours * 60, last) if v]
                tokens = []
                for v in parts:
                    tokens += [v, "+"]
                data["sum"] = tokens[:-1] + ["=", dur]
                data["parts"] = tokens[:-1]
                steps.append(Step("tm_join", data, ask=dur, ask_key="tm_join"))
                states.append({})
        p = Problem(question="time_between", data=data, answer=dur,
                    display=f"{clock(start)} → {clock(end)}", steps=steps,
                    drawing={"kind": "clock", "start": clock(start), "end": clock(end), "states": states},
                    hints=[Step("hint_tm", data)])
        p.add_mistake((end // 60 - start // 60) * 100 + end % 60 - start % 60, "counted_like_hundreds")
        return p
