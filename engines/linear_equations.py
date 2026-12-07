"""Linear equations: x + 7 = 12, 3x = 21, 3x + 4 = 19, 5x − 3 = 2x + 9.

Knobs: ``form`` (one_step_add, one_step_mult, two_step, both_sides),
``negatives`` (negative numbers and solutions), ``max_coef`` and
``max_solution``. Strategy taught: do the same on both sides – x terms to
one side, then undo adding, then undo multiplying – and check by putting x
back in.

Equations travel as tokens (``[3, "x", "+", 4, "=", 19]``), so every language
reads them its own way and the screen can show them.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


def side(coef, const):
    """Tokens for coef·x + const (either part may be 0)."""
    t = []
    if coef:
        t += ["-", "x"] if coef == -1 else ["x"] if coef == 1 else [coef, "x"]
    if const or not coef:
        t += (["+" if const >= 0 else "-", abs(const)] if t else [const])
    return t


def equation(a, b, c, d):
    """Tokens for a·x + b = c·x + d."""
    return side(a, b) + ["="] + side(c, d)


def written(tokens, divide="÷"):
    """3x − 4 = 5, for the screen."""
    parts, glue = [], False
    for i, t in enumerate(tokens):
        prev = tokens[i - 1] if i else None
        if t == "x" and isinstance(prev, int):
            parts[-1] += "x"
        elif t == "(":
            parts.append("(")
            glue = True
            continue
        elif t == ")":
            parts[-1] += ")"
        elif t == "-" and prev in (None, "=", "("):
            parts.append("−")           # a leading minus sticks to what follows
            glue = True
            continue
        elif glue:
            parts[-1] += str(t).replace("-", "−")
        else:
            parts.append({"-": "−", "÷": divide}.get(t, str(t)).replace("-", "−"))
        glue = False
    return " ".join(parts)


class LinearEquations(Engine):
    id = "linear_equations"
    grade_from, grade_to = "g6", "g9"
    voice_fit = VOICE
    params = [
        Param("form", "choice", default="two_step",
              choices=["one_step_add", "one_step_mult", "two_step", "both_sides"]),
        Param("negatives", "bool", default=False),
        Param("max_coef", "int", default=9, min=2, max=20),
        Param("max_solution", "int", default=10, min=2, max=50),
    ]

    def make(self, params, rng):
        neg = params["negatives"]

        def num(lo, hi):
            n = rng.randint(lo, hi)
            return -n if neg and rng.random() < 0.4 else n

        x = num(1, params["max_solution"])
        form = params["form"]
        if form == "one_step_add":
            a, c = 1, 0
            b = rng.choice([1, -1]) * rng.randint(1, 15)
            if x + b <= 0 and not neg:
                b = abs(b)
        elif form == "one_step_mult":
            a, b, c = rng.randint(2, params["max_coef"]), 0, 0
        elif form == "two_step":
            a, c = rng.randint(2, params["max_coef"]), 0
            b = num(1, 20) if neg else rng.choice([1, -1]) * rng.randint(1, 20)
            if not neg and a * x + b <= 0:
                b = abs(b)
        else:
            c = rng.randint(1, params["max_coef"] - 1)
            a = rng.randint(c + 1, params["max_coef"])
            b = num(1, 20)
        d = a * x + b - c * x
        return self.build(a, b, c, d)

    def for_values(self, a, b, c, d):
        """The problem a·x + b = c·x + d as the learner said it – homework
        help. None when x is not a whole number."""
        if a == c or (d - b) % (a - c):
            return None
        if a < c:                                       # x on the right: turn it round
            a, b, c, d = c, d, a, b
        return self.build(a, b, c, d)

    def build(self, a, b, c, d):
        x = (d - b) // (a - c)
        eq = equation(a, b, c, d)
        steps, cur_a, cur_d = [], a, d
        if c:
            cur_a = a - c
            steps.append(Step("eq_move_x", {"n": c, "eq_after": equation(cur_a, b, 0, d),
                                            "ask_expr": [a, "x", "-", c, "x"]}, ask=cur_a, ask_key="arith"))
        if b:
            cur_d = d - b
            steps.append(Step("eq_subtract" if b > 0 else "eq_add",
                              {"n": abs(b), "eq_after": equation(cur_a, 0, 0, cur_d),
                               "ask_expr": [d, "-", b] if b > 0 else [d, "+", -b]},
                              ask=cur_d, ask_key="arith"))
        if cur_a != 1:
            steps.append(Step("eq_divide", {"n": cur_a, "eq_after": ["x", "=", x],
                                            "ask_expr": [cur_d, "÷", cur_a]}, ask=x, ask_key="arith"))
        steps.append(Step("eq_check", {"x": x, "eq": eq, "left": a * x + b}))
        data = {"eq": eq, "x": x}
        p = Problem(question="equation", data=data, answer=x, display=written(eq), steps=steps,
                    hints=[Step("hint_eq_goal", data), Step("step_" + steps[0].key, steps[0].data)])
        if b and (d + b) % cur_a == 0:
            p.add_mistake((d + b) // cur_a, "wrong_inverse")
        if cur_a != 1:
            p.add_mistake(cur_d, "forgot_divide")
        p.add_mistake(-x, "sign_error", nearly=True)
        if c and (d - b) % (a + c) == 0:
            p.add_mistake((d - b) // (a + c), "moved_x_wrong")
        return p
