"""Word problems: Sofie has 12 marbles and gets 5 more. How many now?

Knobs: ``ops`` (plus, minus, times, sharing) and ``max``. Strategy taught:
what happens in the story – more, fewer, groups of, shared out? – decides the
sum. Say the sum, then work it out.

The stories are dialogs (``wp_add_1`` …), so every language tells its own;
the names in them are dialogs too (``name_1`` …).
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step

STORIES = 3          # wp_<op>_1 .. wp_<op>_3
NAMES = 6            # name_1 .. name_6


class WordProblems(Engine):
    id = "word_problems"
    grade_from, grade_to = "g1", "g5"
    voice_fit = VOICE
    params = [
        Param("ops", "list", default=["add", "sub"], choices=["add", "sub", "mult", "div"]),
        Param("max", "int", default=20, min=10, max=1000),
    ]

    def make(self, params, rng):
        op = rng.choice(params["ops"])
        top = params["max"]
        if op == "add":
            a = rng.randint(2, top - 2)
            b = rng.randint(1, top - a)
            ans, sign = a + b, "+"
        elif op == "sub":
            a = rng.randint(3, top)
            b = rng.randint(1, a - 1)
            ans, sign = a - b, "-"
        elif op == "mult":
            a, b = rng.randint(2, min(10, top // 2)), rng.randint(2, 10)
            ans, sign = a * b, "×"
        else:
            b, ans = rng.randint(2, 10), rng.randint(2, min(10, max(2, top // 10)))
            a, sign = b * ans, "÷"
        name = f"n{rng.randint(1, NAMES)}"
        story = f"wp_{op}_{rng.randint(1, STORIES)}"
        data = {"kid": name, "a": a, "b": b, "answer": ans, "sum": [a, sign, b]}
        steps = [Step(f"wp_which_{op}", data), Step("wp_calc", data, ask=ans, ask_key="wp_calc")]
        p = Problem(question=story, data=data, answer=ans, display=f"{a} ? {b}", steps=steps,
                    hints=[Step(f"hint_wp_{op}", data)])
        wrong = {"add": a - b, "sub": a + b, "mult": a + b, "div": a * b}[op]
        p.add_mistake(wrong if wrong > 0 else None, "wrong_operation")
        return p
