"""Powers and roots: 7² = 49, 2⁵ = 32, √49 = 7, ∛27 = 3.

Knobs: ``forms`` (square, cube, power, sqrt, cbrt) and ``max`` (the
biggest base). Strategy taught: the small number up high says how many
times the number is multiplied by itself – not times that number. The
square root asks the other way: which number times itself gives this?
"""
from ovos_teacher_core.engine import VOICE, NUMBER, Engine, Param, Problem, Step

SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def sup(n):
    return str(n).translate(SUP)


class PowersRoots(Engine):
    id = "powers_roots"
    grade_from, grade_to = "g5", "g9"
    voice_fit = VOICE
    params = [
        Param("forms", "list", default=["square"], choices=["square", "cube", "power", "sqrt", "cbrt", "signed"]),
        Param("max", "int", default=10, min=5, max=20),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        top = params["max"]
        if form == "signed":
            n = rng.choice([2, 2, 3])
            return self.signed(rng.randint(2, 9 if n == 2 else 5), n, rng.random() < 0.6)
        if form in ("square", "sqrt"):
            a, n = rng.randint(2, top), 2
        elif form in ("cube", "cbrt"):
            a, n = rng.randint(2, min(top, 10)), 3
        else:
            a = rng.choice([2, 2, 3, 5, 10])
            n = rng.randint(2, {2: 10, 3: 5, 5: 4, 10: 6}[a])
        value = a ** n
        times = " × ".join([str(a)] * n)
        data = {"a": a, "n": n, "nth": f"n{n}", "up": sup(n), "times": times, "value": value}
        if form in ("sqrt", "cbrt"):
            ans = a
            data.update(answer=ans)
            key = f"rt_{form}"
            steps = [Step(key, data, ask=ans, ask_key=key)]
            p = Problem(question=f"root_{form}", data=data, answer=ans, kind=NUMBER,
                        display=("√" if form == "sqrt" else "∛") + f"{value} = ?", steps=steps,
                        hints=[Step(f"hint_rt_{form}", data)])
            if value % 2 == 0 and value // 2 != ans:
                p.add_mistake(value // 2, "halved_not_root")
            if form == "cbrt" and value % 3 == 0 and value // 3 != ans:
                p.add_mistake(value // 3, "divided_by_three")
            return p
        ans = value
        data.update(answer=ans)
        steps = []
        if n > 2:                             # step by step: 2, 4, 8, 16 – and the last one asked
            data["chain"] = [a ** k for k in range(1, n)]
            data["last"] = a ** (n - 1)
            steps.append(Step("pw_chain", data))
        key = "pw_square" if n == 2 else "pw_last"
        steps.append(Step(key, data, ask=ans, ask_key=key))
        question = {"square": "power_square", "cube": "power_cube"}.get(form, "power_n")
        p = Problem(question=question, data=data, answer=ans, kind=NUMBER, display=f"{a}{sup(n)} = ?",
                    steps=steps, hints=[Step("hint_pw", data)])
        if a * n != ans:
            p.add_mistake(a * n, "times_the_small_number")
        if a + n != ans and a + n != a * n:
            p.add_mistake(a + n, "added_the_small_number")
        return p

    def signed(self, a, n, bracket):
        """(−3)² = 9 but −3² = −9: with a bracket the minus is in the power too."""
        value = a ** n
        ans = (-a) ** n if bracket else -value
        data = {"a": a, "n": n, "nth": f"n{n}", "up": sup(n), "value": value, "answer": ans}
        if bracket:
            key = "sg_even" if n % 2 == 0 else "sg_odd"
            shown = f"(−{a}){sup(n)} = ?"
        else:
            key = "sg_no_bracket"
            shown = f"−{a}{sup(n)} = ?"
        steps = [Step("sg_value", data, ask=value, ask_key="sg_value"), Step(key, data)]
        p = Problem(question="power_signed_bracket" if bracket else "power_signed", data=data, answer=ans, kind=NUMBER,
                    display=shown, steps=steps, hints=[Step("hint_sg_bracket", data)])
        p.add_mistake(-ans, "sg_wrong_sign")
        return p
