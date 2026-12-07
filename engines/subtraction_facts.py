"""Taking away in your head: 5 − 2, 13 − 5, 64 − 23 – on a line, never set out.

Knobs: ``max_a`` (5, 10, 20, 100 – the biggest number taken from),
``bridge_ten`` – does it go down past a ten: never, mixed or always – and
``min_b``. Strategies taught are the mental ones: counting back (small
sums), the ones in the teens (17 − 4), down to ten and then the rest
(13 − 5 = 13 − 3 − 2), and within 100 the tens first and then the ones,
down to the whole ten first when the ones go past it (52 − 27: 52 − 20 = 32,
32 − 2 = 30, 30 − 5 = 25). Column subtraction is column_subtraction.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class SubtractionFacts(Engine):
    id = "subtraction_facts"
    grade_from, grade_to = "p4", "g2"
    voice_fit = VOICE
    params = [
        Param("max_a", "choice", default=10, choices=[5, 10, 20, 100]),
        Param("bridge_ten", "choice", default="never", choices=["never", "mixed", "always"]),
        Param("min_b", "int", default=1, min=0, max=10),
    ]

    def make(self, params, rng):
        top, lo = params["max_a"], params["min_b"]
        bridge = params["bridge_ten"]
        if bridge == "mixed":
            bridge = rng.choice(["never", "always"])
        while True:
            a = rng.randint(max(lo + 1, 2), top)
            b = rng.randint(lo, a - 1) if a - 1 >= lo else lo
            if b > a:
                continue
            crosses = top > 10 and (a % 10) < (b % 10)
            if bridge == "always" and not crosses or bridge == "never" and crosses:
                continue
            if top == 20 and (a < 11 or b > 9):
                continue                 # in the teens, taking away a one-digit number
            if top == 100 and (a < 20 or b < 10):
                continue
            break
        d = a - b
        data = {"a": a, "b": b, "diff": d}
        if top <= 10:
            first = Step("count_back", {"a": a, "b": b, "count": [a - i for i in range(1, b + 1)] or [a]})
            steps = [first]
        elif top == 20 and not crosses:
            ones = a % 10 - b
            first = Step("teen_back_ones", {"a_ones": a % 10, "b": b, "ones": ones}, ask=ones, ask_key="teen_back_ones")
            steps = [first, Step("teen_back_done", {"diff": d})]
        elif top == 20:
            first_part, rest = a - 10, b - (a - 10)
            first = Step("back_to_ten", {"a": a, "first": first_part}, ask=first_part, ask_key="back_to_ten")
            steps = [first,
                     Step("split_rest", {"b": b, "first": first_part, "rest": rest}, ask=rest, ask_key="split_rest"),
                     Step("ten_minus", {"rest": rest, "diff": d}, ask=d, ask_key="ten_minus")]
        else:
            tens_b, ones_b = b // 10 * 10, b % 10
            mid = a - tens_b
            first = Step("sub_tens", {"a": a, "tens_b": tens_b, "mid": mid}, ask=mid, ask_key="sub_tens")
            if mid % 10 >= ones_b or mid % 10 == 0:      # nothing to go down to the ten
                steps = [first, Step("sub_ones", {"mid": mid, "ones_b": ones_b, "diff": d}, ask=d, ask_key="sub_ones")]
            else:
                down = mid // 10 * 10
                part, rest = mid - down, ones_b - (mid - down)
                steps = [first,
                         Step("sub_down_to_ten", {"mid": mid, "part": part, "down": down}, ask=down, ask_key="sub_down_to_ten"),
                         Step("sub_rest", {"down": down, "rest": rest, "diff": d}, ask=d, ask_key="sub_rest")]
        p = Problem(question="subtraction", data=data, answer=d, display=f"{a} − {b} = ?", steps=steps,
                    hints=[Step("hint_" + first.key, first.data), Step("step_" + first.key, first.data)])
        p.add_mistake(d + 1, "counted_start", nearly=True)
        p.add_mistake(d - 1, "counted_start", nearly=True)
        p.add_mistake(a + b, "added")
        if top > 20 and crosses:
            p.add_mistake(d + 10, "forgot_to_pay_back")
        return p
