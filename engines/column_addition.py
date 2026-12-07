"""Column addition: 47 + 38 set out in columns.

Knobs: ``digits_a`` and ``digits_b`` (digits in each number) and ``carrying``
(never, mixed or always). Strategy taught: add column by column from the
ones, write the ones digit, carry the ten.
"""
from ovos_teacher_core.engine import BOTH, Engine, Param, Problem, Step

PLACES = ["ones", "tens", "hundreds", "thousands", "ten_thousands"]


def _digits(n):
    return [int(c) for c in reversed(str(n))]


def _carries(a, b):
    da, db = _digits(a), _digits(b)
    carry = False
    c = 0
    for i in range(max(len(da), len(db))):
        s = (da[i] if i < len(da) else 0) + (db[i] if i < len(db) else 0) + c
        c = s // 10
        carry = carry or c > 0
    return carry


def column_steps(a, b):
    """The worked steps of a + b set out in columns, ones first, and how the
    working looks after each step (for drawing it as it is written by hand).
    Returns (steps, states, sum without the carries, the columns' sums side by side)."""
    s = a + b
    da, db = _digits(a), _digits(b)
    # after each step: how many digits of the answer are written (from the
    # right), which columns have a carry written above them, and the column
    # being worked on
    steps, states, carry, no_carry, whole_columns = [], [], 0, 0, ""
    carries = []
    for i in range(max(len(da), len(db))):
        x, y = (da[i] if i < len(da) else 0), (db[i] if i < len(db) else 0)
        col = x + y + carry
        no_carry += ((x + y) % 10) * 10 ** i
        whole_columns = str(x + y) + whole_columns
        d = {"place": PLACES[i], "x": x, "y": y, "carry_in": carry, "col": col,
             "write": col % 10, "carry_out": col // 10}
        if carry:
            steps.append(Step("column_carry_in", d, ask=col, ask_key="column_with_carry"))
        else:
            steps.append(Step("column", d, ask=col, ask_key="column_sum"))
        if col >= 10:
            states.append({"done": i, "carries": list(carries), "focus": i})
            carries.append(i + 1)
            steps.append(Step("column_write_carry", d))
            states.append({"done": i + 1, "carries": list(carries), "focus": i})
        else:
            states.append({"done": i + 1, "carries": list(carries), "focus": i})
        carry = col // 10
    if carry:
        steps.append(Step("column_final_carry", {"carry": carry}))
        states.append({"done": len(str(s)), "carries": list(carries), "focus": len(str(s)) - 1})
    steps.append(Step("column_done", {"a": a, "b": b, "sum": s}))
    states.append({"done": len(str(s)), "carries": list(carries), "focus": None})
    return steps, states, no_carry, int(whole_columns)


def drawing(a, b, states):
    return {"kind": "columns", "sign": "+", "rows": [a, b], "result": a + b, "states": states}


class ColumnAddition(Engine):
    id = "column_addition"
    grade_from, grade_to = "g1", "g5"
    voice_fit = BOTH
    params = [
        Param("digits_a", "int", default=2, min=1, max=5),
        Param("digits_b", "int", default=2, min=1, max=5),
        Param("carrying", "choice", default="mixed", choices=["never", "mixed", "always"]),
    ]

    def make(self, params, rng):
        carrying = params["carrying"]
        if carrying == "mixed":
            carrying = rng.choice(["never", "always", "always"])
        while True:
            a = rng.randint(10 ** (params["digits_a"] - 1), 10 ** params["digits_a"] - 1)
            b = rng.randint(10 ** (params["digits_b"] - 1), 10 ** params["digits_b"] - 1)
            if (carrying == "never") == _carries(a, b):
                continue
            break
        s = a + b
        da, db = _digits(a), _digits(b)
        steps, states, no_carry, whole_columns = column_steps(a, b)
        p = Problem(question="column_addition", data={"a": a, "b": b, "sum": s}, answer=s,
                    display=f"{a} + {b} = ?", steps=steps,
                    hints=[Step("hint_column_start", {"x": da[0], "y": db[0]}), Step("hint_column_carry", {})],
                    drawing=drawing(a, b, states))
        p.add_mistake(no_carry, "forgot_carry")
        p.add_mistake(whole_columns, "wrote_whole_column")
        return p
