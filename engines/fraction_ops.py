"""Working with fractions: the same fraction with other parts (2/3 = ?/12),
shortening it (6/8 = 3/4), and plus and minus – the same bottom number, and
then one bottom number that goes into the other.

Knobs: ``forms`` (equivalent, simplify, add_same, sub_same, add_related) and
``dens`` (the bottom numbers). Strategy taught: the bottom number says how
many parts the whole is cut into, the top number how many we have. To get
other parts, multiply (or divide) top and bottom by the same number. To add,
the parts must be the same size: same bottom number, then add the tops.
"""
from math import gcd

from ovos_teacher_core.engine import BOTH, NUMBER, TEXT, Engine, Param, Problem, Step

DENS = [2, 3, 4, 5, 6, 8, 10]


def f(n, d):
    return f"{n}/{d}"


def simplest(n, d):
    g = gcd(n, d)
    return n // g, d // g


class FractionOps(Engine):
    id = "fraction_ops"
    grade_from, grade_to = "g4", "g6"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["equivalent"],
              choices=["equivalent", "simplify", "add_same", "sub_same", "add_related",
                       "compare", "times_whole", "times_fraction"]),
        Param("dens", "list", default=[2, 3, 4, 5], choices=DENS),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        dens = params["dens"]
        if form == "equivalent":
            while True:
                b = rng.choice(dens)
                k = rng.randint(2, 5)
                if b * k <= 10 or b * k in (12, 15, 16, 20, 25, 30):
                    break
            a = rng.randint(1, b - 1)
            c = b * k
            data = {"frac": f(a, b), "a": a, "b": b, "c": c, "k": k, "answer": a * k}
            steps = [Step("fo_factor", data, ask=k, ask_key="fo_factor"),
                     Step("fo_times", data, ask=a * k, ask_key="fo_times")]
            p = Problem(question="fraction_equivalent", data=data, answer=a * k, kind=NUMBER,
                        display=f"{a}/{b} = ?/{c}", steps=steps, hints=[Step("hint_fo_equivalent", data)])
            p.add_mistake(a + (c - b), "added_not_multiplied")
            p.add_mistake(a, "kept_the_top")
            return p
        if form == "simplify":
            while True:
                d = rng.choice([x for x in dens if x >= 4] or [4])
                n = rng.randint(2, d - 1)
                if gcd(n, d) > 1:
                    break
            sn, sd = simplest(n, d)
            g = gcd(n, d)
            ans = f(sn, sd)
            data = {"frac": f(n, d), "n": n, "d": d, "g": g, "sn": sn, "sd": sd, "answer": ans}
            steps = [Step("fo_common", data), Step("fo_divide", data)]
            p = Problem(question="fraction_simplify", data=data, answer=ans, kind=TEXT,
                        display=f"{n}/{d} = ?", steps=steps, hints=[Step("hint_fo_simplify", data)])
            if g != 2 and n % 2 == 0 and d % 2 == 0:
                p.add_mistake(f(n // 2, d // 2), "not_all_the_way", nearly=True)
            return p
        if form == "compare":
            while True:
                d1, d2 = rng.choice(dens), rng.choice(dens)
                n1, n2 = rng.randint(1, d1 - 1) if d1 > 1 else 1, rng.randint(1, d2 - 1) if d2 > 1 else 1
                if n1 * d2 != n2 * d1:
                    break
            return compare_values(n1, d1, n2, d2)
        if form == "times_whole":
            d = rng.choice([x for x in dens if x > 1] or [3])
            n = rng.randint(1, d - 1)
            w = d * rng.randint(1, 5)
            return times_values(n, d, w, 1)
        if form == "times_fraction":
            d1, d2 = rng.choice(dens), rng.choice(dens)
            return times_values(rng.randint(1, d1 - 1), d1, rng.randint(1, d2 - 1), d2)
        if form in ("add_same", "sub_same"):
            d = rng.choice([x for x in dens if x >= 3] or [3])
            if form == "add_same":
                a = rng.randint(1, d - 2)
                b = rng.randint(1, d - 1 - a)
                top = a + b
            else:
                a = rng.randint(2, d - 1)
                b = rng.randint(1, a - 1)
                top = a - b
            sn, sd = simplest(top, d)
            ans = f(sn, sd)
            sign = "+" if form == "add_same" else "−"
            data = {"frac1": f(a, d), "frac2": f(b, d), "a": a, "b": b, "d": d, "top": top,
                    "result": f(top, d), "answer": ans}
            name = "add" if form == "add_same" else "sub"
            steps = [Step(f"fo_{name}_tops", data, ask=top, ask_key=f"fo_{name}_tops"),
                     Step("fo_result", data)]
            if ans != f(top, d):
                steps.append(Step("fo_shorten", {**data, "frac": f(top, d)}))
            p = Problem(question=f"fraction_{name}", data=data, answer=ans, kind=TEXT,
                        accepted=[f(top, d)] if ans != f(top, d) else [],
                        display=f"{a}/{d} {sign} {b}/{d} = ?", steps=steps, hints=[Step("hint_fo_same", data)])
            if form == "add_same":
                p.add_mistake(f(top, 2 * d), "added_the_bottoms")
            return p
        # add_related: 1/2 + 1/4 – one bottom number goes into the other
        while True:
            d1 = rng.choice([x for x in dens if x <= 5] or [2])
            k = rng.choice([2, 3])
            d2 = d1 * k
            if d2 in DENS:
                break
        a = rng.randint(1, d1 - 1)
        # the second fraction as it would be written: not one that shortens (2/6)
        room = [x for x in range(1, d2 - a * k) if gcd(x, d2) == 1] or [1]
        b = rng.choice(room)
        if a * k + b >= d2:
            a, b = 1, 1
        a2 = a * k
        top = a2 + b
        sn, sd = simplest(top, d2)
        ans = f(sn, sd)
        data = {"frac1": f(a, d1), "frac2": f(b, d2), "frac1b": f(a2, d2), "a": a, "a2": a2, "b": b,
                "d1": d1, "d2": d2, "k": k, "top": top, "result": f(top, d2), "answer": ans}
        steps = [Step("fo_same_parts", data, ask=a2, ask_key="fo_same_parts"),
                 Step("fo_add_tops_related", data, ask=top, ask_key="fo_add_tops_related"),
                 Step("fo_result", {**data, "d": d2})]
        if ans != f(top, d2):
            steps.append(Step("fo_shorten", {**data, "frac": f(top, d2)}))
        p = Problem(question="fraction_add_related", data=data, answer=ans, kind=TEXT,
                    accepted=[f(top, d2)] if ans != f(top, d2) else [],
                    display=f"{a}/{d1} + {b}/{d2} = ?", steps=steps, hints=[Step("hint_fo_related", data)])
        if a + b < d1 + d2:
            p.add_mistake(f(a + b, d1 + d2), "added_the_bottoms")
        return p


def _lcm(a, b):
    return a * b // gcd(a, b)


def for_values(n1, d1, op, n2, d2):
    """Homework help: n1/d1 + n2/d2 or n1/d1 − n2/d2 with any bottom numbers.
    The same bottoms: add the tops. Else first the same size parts – the
    smallest bottom number both go into – then add or take the tops."""
    if not all(isinstance(x, int) for x in (n1, d1, n2, d2)) or d1 < 1 or d2 < 1 or op not in ("+", "-"):
        return None
    sign = "+" if op == "+" else "−"
    name = "add" if op == "+" else "sub"
    if d1 == d2:
        top = n1 + n2 if op == "+" else n1 - n2
        if top < 0:
            return None
        d = d1
        data = {"frac1": f(n1, d), "frac2": f(n2, d), "a": n1, "b": n2, "d": d, "top": top}
        steps = [Step(f"fo_{name}_tops", data, ask=top, ask_key=f"fo_{name}_tops")]
        question = f"fraction_{name}"
    else:
        d = _lcm(d1, d2)
        a, b = n1 * d // d1, n2 * d // d2
        top = a + b if op == "+" else a - b
        if top < 0:
            return None
        data = {"frac1": f(n1, d1), "frac2": f(n2, d2), "frac1b": f(a, d), "frac2b": f(b, d),
                "d1": d1, "d2": d2, "d": d, "a": a, "b": b, "top": top}
        steps = [Step("fo_common_bottom", data, ask=d, ask_key="fo_common_bottom"),
                 Step("fo_both_into", data),
                 Step(f"fo_{name}_tops", data, ask=top, ask_key=f"fo_{name}_tops")]
        question = f"fraction_{name}_any"
    result = f(top, d)
    if top == 0:
        ans = "0"
    elif top % d == 0:
        ans = str(top // d)
    else:
        sn, sd = simplest(top, d)
        ans = f(sn, sd)
    data.update(result=result, answer=ans)
    steps.append(Step("fo_result", data))
    if ans != result:
        steps.append(Step("fo_shorten", {**data, "frac": result}))
    p = Problem(question=question, data=data, answer=ans, kind=TEXT,
                accepted=[result] if ans != result else [],
                display=f"{n1}/{d1} {sign} {n2}/{d2} = ?", steps=steps,
                hints=[Step("hint_fo_same" if d1 == d2 else "hint_fo_any", data)])
    if op == "+" and d1 != d2:
        p.add_mistake(f(n1 + n2, d1 + d2), "added_the_bottoms")
    return p


def compare_values(n1, d1, n2, d2):
    """Which is bigger, n1/d1 or n2/d2? Same size parts first, then the tops."""
    if n1 * d2 == n2 * d1 or not (d1 and d2):
        return None
    d = _lcm(d1, d2)
    a, b = n1 * d // d1, n2 * d // d2
    big = f(n1, d1) if a > b else f(n2, d2)
    small = f(n2, d2) if a > b else f(n1, d1)
    data = {"frac1": f(n1, d1), "frac2": f(n2, d2), "d1": d1, "d2": d2, "d": d, "a": a, "b": b,
            "frac1b": f(a, d), "frac2b": f(b, d), "big": big, "answer": big}
    steps = []
    if d1 != d2:
        steps += [Step("fo_common_bottom", data, ask=d, ask_key="fo_common_bottom"), Step("fo_both_into", data)]
    steps.append(Step("fo_compare_tops", data))
    p = Problem(question="fraction_compare", data=data, answer=big, kind=TEXT, display=f"{n1}/{d1} ? {n2}/{d2}",
                steps=steps, hints=[Step("hint_fo_compare", data)])
    p.add_mistake(small, "bigger_bottom_smaller_parts")
    return p


def times_values(n1, d1, n2, d2):
    """n1/d1 × n2/d2 – a whole number is n/1: top times top, bottom times bottom."""
    if not (d1 and d2):
        return None
    top, bottom = n1 * n2, d1 * d2
    if top % bottom == 0:
        ans = str(top // bottom)
    else:
        sn, sd = simplest(top, bottom)
        ans = f(sn, sd)
    whole = d2 == 1
    data = {"frac1": f(n1, d1), "frac2": f(n2, d2), "n1": n1, "d1": d1, "n2": n2, "d2": d2,
            "top": top, "bottom": bottom, "result": f(top, bottom), "answer": ans}
    if whole:
        steps = [Step("fo_times_whole_top", data, ask=top, ask_key="fo_times_whole_top")]
        question, display = "fraction_times_whole", f"{n1}/{d1} × {n2} = ?"
    else:
        steps = [Step("fo_times_tops", data, ask=top, ask_key="fo_times_tops"),
                 Step("fo_times_bottoms", data, ask=bottom, ask_key="fo_times_bottoms")]
        question, display = "fraction_times", f"{n1}/{d1} × {n2}/{d2} = ?"
    if ans != f(top, bottom):
        steps.append(Step("fo_times_shorten", {**data, "frac": f(top, bottom)}))
    p = Problem(question=question, data=data, answer=ans, kind=TEXT,
                accepted=[f(top, bottom)] if ans != f(top, bottom) else [],
                display=display, steps=steps, hints=[Step("hint_fo_times", data)])
    if not whole:
        p.add_mistake(f(top, d1) if d1 == d2 else None, "kept_the_bottom")
    else:
        p.add_mistake(f(n1 * n2, d1 * n2) if n2 > 1 else None, "multiplied_the_bottom_too")
    return p
