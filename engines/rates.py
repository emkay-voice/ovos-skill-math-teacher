"""Rates: speed (how far, how long) and price per piece (what one costs,
what many cost).

Knobs: ``forms`` (distance, time, per_one, for_many). Strategy taught: a
rate is how much for one – one hour, one piece. Find the one first, then
multiply or divide.
"""
from ovos_teacher_core.engine import VOICE, NUMBER, Engine, Param, Problem, Step


class Rates(Engine):
    id = "rates"
    grade_from, grade_to = "g4", "g8"
    voice_fit = VOICE
    params = [
        Param("forms", "list", default=["for_many"], choices=["distance", "time", "per_one", "for_many"]),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form in ("distance", "time"):
            speed, hours = rng.choice([4, 5, 10, 12, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100]), rng.randint(2, 6)
            return self.distance(speed, hours) if form == "distance" else self.time(speed * hours, speed)
        one, n = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 12, 15, 20, 25]), rng.randint(3, 9)
        return self.per_one(one * n, n) if form == "per_one" else self.for_many(one, n)

    def distance(self, speed, hours):
        ans = speed * hours
        data = {"speed": speed, "hours": hours, "answer": ans}
        steps = [Step("rt_each_hour", data), Step("rt_distance", data, ask=ans, ask_key="rt_distance")]
        p = Problem(question="rate_distance", data=data, answer=ans, kind=NUMBER, display=f"{speed} km/h · {hours} h = ?",
                    steps=steps, hints=[Step("hint_rt_hour", data)])
        if speed + hours != ans:
            p.add_mistake(speed + hours, "rt_added")
        return p

    def time(self, km, speed):
        ans = km // speed
        data = {"km": km, "speed": speed, "answer": ans}
        steps = [Step("rt_each_hour", data), Step("rt_time", data, ask=ans, ask_key="rt_time")]
        p = Problem(question="rate_time", data=data, answer=ans, kind=NUMBER, display=f"{km} km : {speed} km/h = ?",
                    steps=steps, hints=[Step("hint_rt_how_many", data)])
        if km * speed != ans:
            p.add_mistake(km * speed, "rt_multiplied")
        return p

    def per_one(self, total, n):
        ans = total // n
        data = {"total": total, "n": n, "answer": ans}
        steps = [Step("rt_share", data, ask=ans, ask_key="rt_share")]
        p = Problem(question="rate_per_one", data=data, answer=ans, kind=NUMBER, display=f"{total} : {n} = ?",
                    steps=steps, hints=[Step("hint_rt_one", data)])
        if total - n != ans:
            p.add_mistake(total - n, "rt_took_away")
        return p

    def for_many(self, one, n):
        ans = one * n
        data = {"one": one, "n": n, "answer": ans}
        steps = [Step("rt_many", data, ask=ans, ask_key="rt_many")]
        p = Problem(question="rate_for_many", data=data, answer=ans, kind=NUMBER, display=f"{n} · {one} = ?",
                    steps=steps, hints=[Step("hint_rt_one", data)])
        if one + n != ans:
            p.add_mistake(one + n, "rt_added")
        return p
