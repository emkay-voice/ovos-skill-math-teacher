"""Division set out: 847 : 7, digit by digit from the left.

Knobs: ``digits`` (digits in the number divided) and ``leading`` (may the
first digit be smaller than the divisor, so two digits are taken). Strategy
taught: from the left, how many times the divisor goes into each digit;
what is left over is written small in front of the next digit and goes with
it. The answer is written digit by digit after the equals sign.
"""
from ovos_teacher_core.engine import BOTH, Engine, Param, Problem, Step


def division_steps(a: int, b: int):
    """The steps of a : b set out, and the working after each one: how many
    answer digits are written, the rests written small (by digit), the digit
    being worked on."""
    digits = [int(c) for c in str(a)]
    steps, states, rests, written = [], [], {}, 0
    rest, started, start = 0, False, None
    for i, d in enumerate(digits):
        cur = rest * 10 + d
        last = i == len(digits) - 1
        if not started and cur < b and not last:
            data = {"digit": d, "b": b, "next": digits[i + 1], "cur_next": cur * 10 + digits[i + 1]}
            steps.append(Step("sd_too_small", data))
            states.append({"written": written, "rests": dict(rests), "focus": i, "joined": [i, i + 1]})
            rest, start = cur, i
            continue
        started = True
        q, rest = divmod(cur, b)
        data = {"cur": cur, "b": b, "q": q, "used": q * b, "rest": rest}
        steps.append(Step("sd_digit" if rest else "sd_digit_even", data, ask=q, ask_key="sd_digit"))
        written += 1
        states.append({"written": written, "rests": dict(rests), "focus": i,
                       "joined": [start if start is not None else i, i]})
        start = None
        if rest and not last:
            rests[str(i + 1)] = rest
            steps.append(Step("sd_carry", {**data, "next_cur": rest * 10 + digits[i + 1]}))
            states.append({"written": written, "rests": dict(rests), "focus": i + 1})
    steps.append(Step("sd_done", {"a": a, "b": b, "answer": a // b}))
    states.append({"written": written, "rests": dict(rests), "focus": None})
    return steps, states


def forgot_rests(a, b):
    """The answer when the rests are forgotten: each digit divided on its own."""
    return int("".join(str(int(c) // b) for c in str(a)).lstrip("0") or "0")


class ShortDivision(Engine):
    id = "short_division"
    grade_from, grade_to = "g3", "g7"
    voice_fit = BOTH
    params = [
        Param("digits", "int", default=2, min=2, max=4),
        Param("leading", "choice", default="never", choices=["never", "mixed", "always"]),
        Param("rests", "bool", default=True),
        Param("divisor", "int", default=1, min=1, max=2),
    ]

    def make(self, params, rng):
        n = params["digits"]
        while True:
            b = rng.randint(2, 9) if params.get("divisor", 1) == 1 else rng.randint(11, 25)
            a = rng.randint(10 ** (n - 1) // b + 1, (10 ** n - 1) // b) * b
            first = int(str(a)[0])
            leading = first < b
            want = params["leading"]
            if want == "never" and leading or want == "always" and not leading:
                continue
            steps, states = division_steps(a, b)
            has_rests = any(s.key == "sd_carry" for s in steps)
            if not params["rests"] and has_rests:
                continue
            break
        ans = a // b
        data = {"a": a, "b": b, "answer": ans}
        hints = [Step("hint_sd", data)]
        if b > 9:                                     # the divisor's table helps: 15, 30, 45, 60 …
            hints.insert(0, Step("hint_sd_table", {**data, "table": [b * k for k in range(1, 6)]}))
        p = Problem(question="short_division", data=data, answer=ans, display=f"{a} : {b} = ?", steps=steps,
                    hints=hints,
                    drawing={"kind": "division", "a": a, "b": b, "answer": ans, "states": states})
        wrong = forgot_rests(a, b)
        if wrong != ans:
            p.add_mistake(wrong, "forgot_rest")
        p.add_mistake(a * b, "multiplied")
        return p
