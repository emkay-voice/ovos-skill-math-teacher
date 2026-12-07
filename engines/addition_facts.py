"""Adding in your head: 3 + 2, 8 + 5, 34 + 25 – on a line, never set out.

Knobs: ``max_sum`` (5, 10, 20, 100), ``bridge_ten`` – does the sum cross a
ten: never, mixed or always – and ``min_addend`` (0 allows "+ 0").
Strategies taught are the mental ones: counting on (small sums), making ten
(8 + 5 = 8 + 2 + 3), the ones in the teens (13 + 4), and within 100 the tens
first and then the ones (34 + 25 = 50 + 9) – the easiest to keep in your
head. Setting a sum out in columns, ones first, is column_addition.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class AdditionFacts(Engine):
    id = "addition_facts"
    grade_from, grade_to = "p4", "g2"
    voice_fit = VOICE
    params = [
        Param("max_sum", "choice", default=10, choices=[5, 10, 20, 100]),
        Param("bridge_ten", "choice", default="never", choices=["never", "mixed", "always"]),
        Param("min_addend", "int", default=1, min=0, max=10),
    ]

    def make(self, params, rng):
        top, lo = params["max_sum"], params["min_addend"]
        bridge = params["bridge_ten"]
        if bridge == "mixed":
            bridge = rng.choice(["never", "always"])
        while True:
            a = rng.randint(lo, top - lo)
            b = rng.randint(lo, top - a)
            crosses = top > 10 and (a % 10) + (b % 10) >= 10
            if bridge == "always" and not crosses or bridge == "never" and crosses:
                continue
            if top == 20 and crosses and (a > 9 or b > 9 or a + b == 10):
                continue  # making ten: two one-digit numbers past ten
            if top == 20 and not crosses and not (max(a, b) >= 10 > min(a, b)):
                continue  # in the teens: 13 + 4
            if top == 100 and a + b < 20:
                continue
            break
        s = a + b
        big, small = max(a, b), min(a, b)
        data = {"a": a, "b": b, "sum": s}
        if top <= 10:
            first = Step("count_on", {"big": big, "small": small, "count": [big + i for i in range(1, small + 1)]})
            steps = [first]
        elif crosses and top == 20:
            fill, rest = 10 - big, small - (10 - big)
            first = Step("make_ten_fill", {"big": big, "fill": fill}, ask=fill, ask_key="fill_to_ten")
            steps = [first,
                     Step("make_ten_split", {"small": small, "fill": fill, "rest": rest}, ask=rest, ask_key="what_is_left"),
                     Step("make_ten_done", {"rest": rest, "sum": s}, ask=s, ask_key="ten_plus")]
        elif top == 20:
            ones = big % 10 + small
            first = Step("teen_ones", {"big": big, "big_ones": big % 10, "small": small, "ones": ones},
                         ask=ones, ask_key="add_ones")
            steps = [first, Step("teen_done", {"ones": ones, "sum": s})]
        else:
            ta, tb, oa, ob = a // 10 * 10, b // 10 * 10, a % 10, b % 10
            first = Step("tens_add", {"tens_a": ta, "tens_b": tb, "tens": ta + tb}, ask=ta + tb, ask_key="add_tens")
            steps = [first,
                     Step("ones_add", {"ones_a": oa, "ones_b": ob, "ones": oa + ob}, ask=oa + ob, ask_key="add_ones_ab"),
                     Step("tens_ones_done", {"tens": ta + tb, "ones": oa + ob, "sum": s})]
        p = Problem(question="addition", data=data, answer=s, display=f"{a} + {b} = ?", steps=steps,
                    hints=[Step("hint_" + first.key, first.data), Step("step_" + first.key, first.data)])
        p.add_mistake(s - 1, "counted_start", nearly=True)
        p.add_mistake(s + 1, "counted_start", nearly=True)
        p.add_mistake(abs(a - b), "subtracted")
        if top > 20 and crosses:
            p.add_mistake(s - 10, "forgot_carry")
        return p
