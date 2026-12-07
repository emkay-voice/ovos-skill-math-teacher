"""Column subtraction: 52 − 27 set out in columns, borrowing a ten.

Knobs: ``digits_a``, ``digits_b`` (digits in each number) and ``borrowing``
(never, mixed or always). Strategy taught: set the numbers out, the bigger
on top; start with the ones; when the top digit is too small, borrow a ten
from the next column – cross its digit out and write one less above it, and
write a small 1 in front of the digit that borrowed.

No borrowing across a nought yet (502 − 7): that comes as its own level.
"""
from ovos_teacher_core.engine import BOTH, Engine, Param, Problem, Step

from .column_addition import PLACES, _digits


def _borrows(a, b):
    """The columns that borrow, or None if a borrow would cross a nought."""
    da, db = _digits(a), _digits(b)
    borrow, out = 0, []
    for i in range(len(da)):
        x, y = da[i] - borrow, (db[i] if i < len(db) else 0)
        if x < 0:
            return None
        borrow = 1 if x < y else 0
        if borrow:
            if i + 1 >= len(da) or da[i + 1] == 0:
                return None
            out.append(i)
    return out


def column_subtraction_steps(a, b):
    """The worked steps of a − b set out in columns, and how the working
    looks after each step: digits of the answer written, digits crossed out
    with a new one above (tops), the columns given a small 1 (tens_added)."""
    diff = a - b
    width = len(str(diff))
    da, db = _digits(a), _digits(b)
    steps, states, tops, added = [], [], {}, []
    borrow = 0
    for i in range(len(da)):
        x, y = da[i] - borrow, (db[i] if i < len(db) else 0)
        borrow = 0
        if x < y:
            nxt = PLACES[i + 1]
            tops[i + 1] = da[i + 1] - 1
            added.append(i)
            d = {"place": PLACES[i], "next_place": nxt, "x": x, "y": y, "x10": x + 10,
                 "col": x + 10 - y, "next_top": da[i + 1], "next_new": da[i + 1] - 1}
            steps.append(Step("sub_borrow", d))
            states.append({"done": i, "focus": i, "tops": dict(tops), "tens_added": list(added)})
            steps.append(Step("sub_column_borrowed", d, ask=x + 10 - y, ask_key="sub_column_borrowed"))
            states.append({"done": min(i + 1, width), "focus": i, "tops": dict(tops), "tens_added": list(added)})
            borrow = 1
        elif i < len(db) or i < width:
            d = {"place": PLACES[i], "x": x, "y": y, "col": x - y}
            key = "sub_column_after_borrow" if i in tops else "sub_column"
            steps.append(Step(key, {**d, "was": da[i]}, ask=x - y, ask_key="sub_column"))
            states.append({"done": min(i + 1, width), "focus": i, "tops": dict(tops), "tens_added": list(added)})
    steps.append(Step("sub_done", {"a": a, "b": b, "diff": diff}))
    states.append({"done": width, "focus": None, "tops": dict(tops), "tens_added": list(added)})
    return steps, states


def drawing(a, b, states):
    return {"kind": "columns", "sign": "−", "rows": [a, b], "result": a - b, "states": states}


class ColumnSubtraction(Engine):
    id = "column_subtraction"
    grade_from, grade_to = "g1", "g5"
    voice_fit = BOTH
    params = [
        Param("digits_a", "int", default=2, min=2, max=5),
        Param("digits_b", "int", default=2, min=1, max=5),
        Param("borrowing", "choice", default="mixed", choices=["never", "mixed", "always"]),
    ]

    def make(self, params, rng):
        borrowing = params["borrowing"]
        if borrowing == "mixed":
            borrowing = rng.choice(["never", "always", "always"])
        while True:
            a = rng.randint(10 ** (params["digits_a"] - 1), 10 ** params["digits_a"] - 1)
            b = rng.randint(10 ** (params["digits_b"] - 1), 10 ** params["digits_b"] - 1)
            if b >= a:
                continue
            cols = _borrows(a, b)
            if cols is None or (borrowing == "never") != (not cols):
                continue
            break
        diff = a - b
        steps, states = column_subtraction_steps(a, b)
        da, db = _digits(a), _digits(b)
        p = Problem(question="column_subtraction", data={"a": a, "b": b, "diff": diff}, answer=diff,
                    display=f"{a} − {b} = ?", steps=steps,
                    hints=[Step("hint_sub_start", {"x": da[0], "y": db[0]}), Step("hint_sub_borrow", {})],
                    drawing=drawing(a, b, states))
        # the classic slip: the smaller digit from the bigger in every column
        smaller_from_bigger = int("".join(str(abs(da[i] - (db[i] if i < len(db) else 0)))
                                          for i in reversed(range(len(da)))))
        p.add_mistake(smaller_from_bigger, "smaller_from_bigger")
        # borrowed, but did not take one from the next column
        p.add_mistake(diff + sum(10 ** (i + 1) for i in _borrows(a, b) or []), "forgot_to_pay_back")
        p.add_mistake(a + b, "added")
        return p
