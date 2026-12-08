"""Reading the clock: the clock face shows a time – what time is it?

Knobs: ``minutes`` (whole hours, half hours, quarters, five minutes, any
minute). Strategy taught: the little hand says the hour, the big hand the
minutes – each number on the face is five minutes – and then say it the way
we say the time: "kvart over tre", "halv fire", "ti minutter i fem".

The answer can be said any way people say the time ("kvart over tre",
"tre femten", "3.15"); it is heard by ``speech.clock_in``.
"""
from ovos_teacher_core.engine import BOTH, TEXT, Engine, Param, Problem, Step, SCREEN

STEPS = {"whole_hours": 60, "half_hours": 30, "quarters": 15, "fives": 5, "any": 1}


class ClockReading(Engine):
    id = "clock_reading"
    grade_from, grade_to = "g1", "g3"
    voice_fit = SCREEN
    params = [Param("minutes", "choice", default="whole_hours", choices=list(STEPS))]

    def make(self, params, rng):
        step = STEPS[params["minutes"]]
        while True:
            h = rng.randint(1, 12)
            m = rng.randint(0, 59 // step) * step
            if step == 60 or m not in (1, 59):         # never "1 minutter"
                break
        time = f"{h}:{m:02d}"
        mark = m // 5 if m % 5 == 0 else None
        data = {"time": time, "h": h, "next_h": h % 12 + 1, "m": m, "mark": mark or 12 if m == 0 else mark, "answer": time}
        steps = [Step("cr_hour_on" if m < 5 else "cr_hour_after" if m < 30 else "cr_hour_between", data)]
        if m:
            key = "cr_minutes_fives" if m % 5 == 0 else "cr_minutes_any"
            steps.append(Step(key, data, ask=m, ask_key="cr_minutes"))
        steps.append(Step("cr_say", data))
        p = Problem(question="clock_reading", data=data, answer=time, kind=TEXT, display="?", steps=steps,
                    hints=[Step("hint_cr", data)],
                    drawing={"kind": "clock1", "time": time,
                             "states": [{"hand": "hour"}] + ([{"hand": "minute", "fives": True}] if m else [])
                             + [{}]})
        # the classic mix-ups: the hands swapped, and "halv fire" read as 4.30
        if m and m % 5 == 0 and m // 5 != h % 12:
            p.add_mistake(f"{m // 5 or 12}:{(h % 12) * 5:02d}", "hands_swapped")
        if m == 30:
            p.add_mistake(f"{h % 12 + 1}:30", "half_the_wrong_hour", nearly=True)
        return p
