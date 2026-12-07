"""Multiplication set out: 347 × 6 written the way it is done by hand.

Knobs: ``digits`` (digits in the big number) and ``carrying`` (never,
mixed, always). Strategy taught: from the ones, each digit times the small
number, plus what was carried; write the ones digit and carry the tens –
written small above the next column. The last column is written whole.
"""
from ovos_teacher_core.engine import BOTH, Engine, Param, Problem, Step

from .column_addition import PLACES, _digits


def multiply_steps(a: int, b: int):
    """The worked steps of a × b (b one digit), and how the working looks
    after each one: digits of the answer written, carries above."""
    da, result = _digits(a), a * b
    steps, states, carries, digits_ = [], [], [], {}
    carry = 0
    for i, x in enumerate(da):
        last = i == len(da) - 1
        col = x * b + carry
        d = {"place": PLACES[i], "next_place": PLACES[min(i + 1, len(PLACES) - 1)], "x": x, "b": b,
             "product": x * b, "carry_in": carry, "col": col, "write": col % 10, "carry_out": col // 10}
        if carry:
            steps.append(Step("mul_column_carry_in", d, ask=col, ask_key="mul_with_carry"))
        else:
            steps.append(Step("mul_column", d, ask=col, ask_key="mul_column"))
        if last:
            states.append({"done": len(str(result)), "carries": list(carries), "carry_digits": dict(digits_), "focus": i})
            if col >= 10:
                steps.append(Step("mul_last", d))
                states.append(dict(states[-1]))
        elif col >= 10:
            states.append({"done": i, "carries": list(carries), "carry_digits": dict(digits_), "focus": i})
            carries.append(i + 1)
            digits_[str(i + 1)] = col // 10
            steps.append(Step("mul_write_carry", d))
            states.append({"done": i + 1, "carries": list(carries), "carry_digits": dict(digits_), "focus": i})
        else:
            states.append({"done": i + 1, "carries": list(carries), "carry_digits": dict(digits_), "focus": i})
        carry = col // 10
    steps.append(Step("mul_done", {"a": a, "b": b, "product_all": result}))
    states.append({"done": len(str(result)), "carries": list(carries), "carry_digits": dict(digits_), "focus": None})
    return steps, states


def _carries(a, b):
    """Is anything carried? (The last column is written whole, not carried.)"""
    carry = 0
    for x in _digits(a)[:-1]:
        carry = (x * b + carry) // 10
        if carry:
            return True
    return False


def without_carries(a, b):
    """The answer when the carries are forgotten: each column's ones digit."""
    da = _digits(a)
    out = 0
    for i, x in enumerate(da):
        p = x * b
        out += (p if i == len(da) - 1 else p % 10) * 10 ** i
    return out


class LongMultiplication(Engine):
    id = "long_multiplication"
    grade_from, grade_to = "g3", "g5"
    voice_fit = BOTH
    params = [
        Param("digits", "int", default=2, min=2, max=4),
        Param("carrying", "choice", default="mixed", choices=["never", "mixed", "always"]),
    ]

    def make(self, params, rng):
        carrying = params["carrying"]
        if carrying == "mixed":
            carrying = rng.choice(["never", "always", "always"])
        while True:
            a = rng.randint(10 ** (params["digits"] - 1), 10 ** params["digits"] - 1)
            b = rng.randint(2, 9)
            if (carrying == "never") == _carries(a, b):
                continue
            break
        steps, states = multiply_steps(a, b)
        data = {"a": a, "b": b, "product_all": a * b}
        p = Problem(question="long_multiplication", data=data, answer=a * b, display=f"{a} × {b} = ?",
                    steps=steps, hints=[Step("hint_mul", data)],
                    drawing={"kind": "columns", "sign": "×", "rows": [a, b], "result": a * b, "states": states})
        wrong = without_carries(a, b)
        if wrong != a * b:
            p.add_mistake(wrong, "forgot_carry_mul")
        p.add_mistake(a + b, "added")
        return p
