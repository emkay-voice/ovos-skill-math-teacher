"""The calendar: days in a month, the day a number of days from now, days
between two dates, weeks and days, the month after.

Knobs: ``forms`` (month_after, days_in_month, weekday_after, weeks, days_between).
Strategy taught: count on along the calendar; seven days is a week; the
knuckles tell which months have 31 days.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


class Calendar(Engine):
    id = "calendar"
    grade_from, grade_to = "g1", "g5"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["month_after"],
              choices=["month_after", "days_in_month", "weekday_after", "weeks", "days_between"]),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "month_after":
            m = rng.randrange(12)
            return self.month_after(m, rng.choice([1, 1, 2, 3]))
        if form == "days_in_month":
            return self.days_in_month(rng.randrange(12))
        if form == "weekday_after":
            return self.weekday_after(rng.randrange(7), rng.choice([1, 2, 3, 4, 5, 7, 8, 10, 14]))
        if form == "weeks":
            return self.weeks(rng.randint(1, 8) * 7 + rng.choice([0, 0, rng.randint(1, 6)]))
        m = rng.randrange(12)
        a = rng.randint(1, DAYS[m] - 5)
        return self.days_between(m, a, rng.randint(a + 2, DAYS[m]), rng.randrange(7))

    def month_after(self, m, n):
        ans = MONTHS[(m + n) % 12]
        data = {"month": MONTHS[m], "n": n, "answer": ans}
        steps = [Step("cal_next_month" if n == 1 else "cal_count_months", data)]
        p = Problem(question="cal_month_after" if n == 1 else "cal_months_after", data=data, answer=ans, kind=CHOICE,
                    choices=list(MONTHS), display="?", steps=steps, hints=[Step("hint_cal_months", data)],
                    drawing={"kind": "calendar", "show": "months", "month": m, "mark": [(m + n) % 12],
                             "from": m, "states": [{"reveal": True}]})
        p.add_mistake(MONTHS[(m - n) % 12], "cal_counted_back")
        return p

    def days_in_month(self, m):
        ans = DAYS[m]
        data = {"month": MONTHS[m], "answer": ans}
        steps = [Step("cal_knuckles", data), Step("cal_days_are", data)]
        return Problem(question="cal_days_in_month", data=data, answer=ans, kind=NUMBER, display="?", steps=steps,
                       hints=[Step("hint_cal_knuckles", data)],
                       drawing={"kind": "calendar", "show": "month", "month": m, "start": 0, "mark": []})

    def weekday_after(self, d, n):
        ans = WEEKDAYS[(d + n) % 7]
        data = {"day": WEEKDAYS[d], "n": n, "answer": ans, "weeks": n // 7, "rest": n % 7}
        steps = [Step("cal_week_round" if n >= 7 else "cal_count_days", data), Step("cal_day_is", data)]
        p = Problem(question="cal_weekday_after", data=data, answer=ans, kind=CHOICE, choices=list(WEEKDAYS), display="?",
                    steps=steps, hints=[Step("hint_cal_week", data)],
                    drawing={"kind": "calendar", "show": "week", "day": d, "mark": [(d + n) % 7],
                             "from": d, "states": [{"reveal": False}, {"reveal": True}]})
        p.add_mistake(WEEKDAYS[(d + n - 1) % 7], "cal_counted_today")
        return p

    def weeks(self, days):
        w, r = divmod(days, 7)
        data = {"days": days, "w": w, "r": r, "answer": w}
        steps = [Step("cal_seven", data, ask=w, ask_key="cal_seven")]
        if r:
            steps.append(Step("cal_rest", data))
        return Problem(question="cal_weeks", data=data, answer=w, kind=NUMBER, display=f"{days} : 7 = ?", steps=steps,
                       hints=[Step("hint_cal_seven", data)])

    def days_between(self, m, a, b, start):
        ans = b - a
        data = {"month": MONTHS[m], "a": a, "b": b, "answer": ans}
        steps = [Step("cal_between", data, ask=ans, ask_key="cal_between")]
        p = Problem(question="cal_days_between", data=data, answer=ans, kind=NUMBER, display=f"{b} − {a} = ?",
                    steps=steps, hints=[Step("hint_cal_between", data)],
                    drawing={"kind": "calendar", "show": "month", "month": m, "start": start, "mark": [a, b]})
        p.add_mistake(ans + 1, "cal_both_days")
        return p
