"""Rounding decimals: 3,47 to the nearest whole number, to one decimal, to two.

Knobs: ``to`` (whole, tenth, hundredth) and ``places`` (decimals in the
number). Strategy taught: find the last digit you keep, and look at the one
just after it – 5 or more rounds up, less leaves it as it is.
"""
from decimal import ROUND_HALF_UP, Decimal

from ovos_teacher_core.engine import VOICE, NUMBER, Engine, Param, Problem, Step

KEEP = {"whole": 0, "tenth": 1, "hundredth": 2}


def _r(x, k):
    q = Decimal(1).scaleb(-k)
    v = Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)
    return int(v) if k == 0 else float(v)


class RoundingDecimals(Engine):
    id = "rounding_decimals"
    grade_from, grade_to = "g5", "g8"
    voice_fit = VOICE
    params = [
        Param("to", "list", default=["whole"], choices=list(KEEP)),
        Param("places", "int", default=2, min=1, max=3),
    ]

    def make(self, params, rng):
        to = rng.choice(params["to"])
        k = KEEP[to]
        places = max(params["places"], k + 1)
        whole = rng.randint(0, 99)
        digits = [rng.randint(0, 9) for _ in range(places)]
        digits[-1] = digits[-1] or rng.randint(1, 9)
        x = float(f"{whole}.{''.join(map(str, digits))}")
        return self.build(x, to)

    def for_values(self, x, to):
        """Homework help: "rund 3,47 af til en decimal"."""
        if to not in KEEP or not isinstance(x, (int, float)):
            return None
        return self.build(x, to)

    def build(self, x, to):
        k = KEEP[to]
        text = repr(float(x))
        after = text.split(".")[1] if "." in text else ""
        if len(after) <= k:
            return None
        nxt = int(after[k])
        ans = _r(x, k)
        down = _r(float(Decimal(str(x)).quantize(Decimal(1).scaleb(-k), rounding="ROUND_DOWN")), k)
        data = {"x": x, "next": nxt, "answer": ans, "down": down, "to": to}
        up = nxt >= 5
        steps = [Step(f"rd_keep_{to}", data), Step("rdd_up" if up else "rdd_down", data, ask=ans, ask_key="rdd_up" if up else "rdd_down")]
        p = Problem(question=f"round_decimal_{to}", data=data, answer=ans, kind=NUMBER, display=f"{x} ≈ ?",
                    steps=steps, hints=[Step("hint_rd", data)])
        other = down if up else _r(float(down) + 10 ** -k, k)
        if other != ans:
            p.add_mistake(other, "rounded_the_wrong_way")
        return p
