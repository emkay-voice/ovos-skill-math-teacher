"""Decimal numbers: 3,5 + 1,75 – and 4,7 × 10, 36 : 100.

Knobs: ``ops`` (plus, minus, times or divide by 10, 100, 1000),
``decimals`` (how many digits after the comma) and ``max`` (the size of the
numbers). Strategy taught: line the commas up – give both numbers the same
number of digits after the comma – work as with whole numbers, then put the
comma back. Times 10 moves every digit one place to the left (the comma
one to the right); divide by 10 the other way.
"""
from ovos_teacher_core.engine import BOTH, Engine, Param, Problem, Step


def _r(x):
    return round(x, 4)


class Decimals(Engine):
    id = "decimals"
    grade_from, grade_to = "g4", "g6"
    voice_fit = BOTH
    params = [
        Param("ops", "list", default=["+"], choices=["+", "-", "×10", ":10"]),
        Param("decimals", "list", default=[1], choices=[1, 2, 3]),
        Param("max", "int", default=10, min=2, max=1000),
        Param("factors", "list", default=[10], choices=[10, 100, 1000]),
    ]

    def make(self, params, rng):
        op = rng.choice(params["ops"])
        if op in ("×10", ":10"):
            f = rng.choice(params["factors"])
            dec = rng.choice(params["decimals"])
            while True:
                a = _r(rng.randint(1, params["max"] * 10 ** dec) / 10 ** dec)
                if a != int(a) or op == ":10":
                    break
            moves = len(str(f)) - 1
            ans = _r(a * f) if op == "×10" else _r(a / f)
            data = {"a": a, "f": f, "moves": moves, "answer": ans}
            key = "dc_times" if op == "×10" else "dc_divide"
            steps = [Step(key, data, ask=ans, ask_key=key)]
            q = "decimals_times" if op == "×10" else "decimals_divide"
            sign = "×" if op == "×10" else ":"
            p = Problem(question=q, data=data, answer=ans, display=f"{a:g} {sign} {f} = ?", steps=steps,
                        hints=[Step("hint_dc_move", data)])
            p.add_mistake(_r(a / f) if op == "×10" else _r(a * f), "comma_wrong_way")
            return p
        da, db = rng.choice(params["decimals"]), rng.choice(params["decimals"])
        while True:
            a = _r(rng.randint(1, params["max"] * 10 ** da) / 10 ** da)
            b = _r(rng.randint(1, params["max"] * 10 ** db) / 10 ** db)
            if op == "-" and a < b:
                a, b = b, a
            if op == "-" and a == b:
                continue
            if a != int(a) or b != int(b):
                break
        return self.build(a, op, b)

    def for_values(self, a, op, b):
        """Homework help: 3,5 + 1,75, 4,2 − 1,35, 4,7 × 10, 36 : 100."""
        if op in ("×", ":") and b in (10, 100, 1000):
            return self.build_move(a, "×10" if op == "×" else ":10", b)
        if op in ("×", ":") and a in (10, 100, 1000):
            return self.build_move(b, "×10", a) if op == "×" else None
        if op not in ("+", "-") or (op == "-" and a < b):
            return None
        return self.build(_r(a), op, _r(b))

    def build_move(self, a, op, f):
        moves = len(str(f)) - 1
        ans = _r(a * f) if op == "×10" else _r(a / f)
        data = {"a": a, "f": f, "moves": moves, "answer": ans}
        key = "dc_times" if op == "×10" else "dc_divide"
        q = "decimals_times" if op == "×10" else "decimals_divide"
        sign = "×" if op == "×10" else ":"
        p = Problem(question=q, data=data, answer=ans, display=f"{a:g} {sign} {f} = ?",
                    steps=[Step(key, data, ask=ans, ask_key=key)], hints=[Step("hint_dc_move", data)])
        p.add_mistake(_r(a / f) if op == "×10" else _r(a * f), "comma_wrong_way")
        return p

    def build(self, a, op, b):
        places = max(_places(a), _places(b))
        ai, bi = round(a * 10 ** places), round(b * 10 ** places)
        si = ai + bi if op == "+" else ai - bi
        ans = _r(si / 10 ** places)
        data = {"a": a, "b": b, "places": places, "ai": ai, "bi": bi, "si": si, "answer": ans,
                "a_w": f"{a:.{places}f}", "b_w": f"{b:.{places}f}"}
        name = "add" if op == "+" else "sub"
        steps = [Step("dc_line_up", data),
                 Step(f"dc_whole_{name}", data, ask=si, ask_key=f"dc_whole_{name}"),
                 Step("dc_comma_back", data, ask=ans, ask_key="dc_comma_back")]
        sign = "+" if op == "+" else "−"
        p = Problem(question=f"decimals_{name}", data=data, answer=ans, display=f"{a:g} {sign} {b:g} = ?",
                    steps=steps, hints=[Step("hint_dc_line_up", data)])
        # the classic: adding without lining the commas up (3,5 + 1,75 as 35 + 175)
        ra, rb = _strip(a), _strip(b)
        if _places(a) != _places(b):
            wrong = ra + rb if op == "+" else ra - rb
            if wrong > 0:
                p.add_mistake(_r(wrong / 10 ** places), "commas_not_lined_up")
        return p


def _places(x):
    s = f"{x:.10g}"
    return len(s.split(".")[1]) if "." in s else 0


def _strip(x):
    """3,5 -> 35, 1,75 -> 175: the digits without the comma."""
    return int(f"{x:.10g}".replace(".", ""))
