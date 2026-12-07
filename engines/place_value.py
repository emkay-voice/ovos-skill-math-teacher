"""Place value: ones, tens, hundreds – what each digit in a number is worth.

Three kinds of problem:

* value – "What is the 4 in 345 worth?" -> 40
* digit – "Which digit is in the tens' place in 345?" -> 4
* build – "Which number is 300 + 40 + 5?" -> 345

Knobs: ``digits`` (how long the numbers are), ``kinds`` (which of the three)
and ``zeros`` (allow a 0 inside the number: 305). The working names each
place from the right – ones, tens, hundreds – and the board shows the
number with its places written over it.
"""
from ovos_teacher_core.engine import BOTH, Engine, Param, Problem, Step

PLACES = ["ones", "tens", "hundreds", "thousands", "ten_thousands", "hundred_thousands"]


class PlaceValue(Engine):
    id = "place_value"
    grade_from, grade_to = "g1", "g5"
    voice_fit = BOTH
    params = [
        Param("digits", "int", default=2, min=2, max=6),
        Param("kinds", "list", default=["value", "digit"], choices=["value", "digit", "build"]),
        Param("zeros", "bool", default=False),
    ]

    def make(self, params, rng):
        n_digits = params["digits"]
        while True:
            number = rng.randint(10 ** (n_digits - 1), 10 ** n_digits - 1)
            digits = [int(c) for c in reversed(str(number))]
            if not params["zeros"] and 0 in digits:
                continue
            if len(set(digits)) < len(digits) and n_digits <= 4:
                continue      # every digit once, so "the 4" names one place
            break
        kind = rng.choice(params["kinds"])
        # the place asked about: never a 0, and not always the ones
        places = [i for i, d in enumerate(digits) if d] or [0]
        i = rng.choice([p for p in places if p] or places)
        digit, value = digits[i], digits[i] * 10 ** i
        data = {"number": number, "digit": digit, "place": PLACES[i], "value": value}
        # the places, named from the right
        steps = [Step("pv_name_places", {"number": number, "places": len(digits)})]
        states = [{"focus": None, "shown": len(digits), "labels": True}]

        if kind == "build":
            parts = [d * 10 ** k for k, d in reversed(list(enumerate(digits))) if d]
            expr = []
            for k, part in enumerate(parts):
                expr += (["+"] if k else []) + [part]
            data.update(parts=expr)
            steps, states = [], []
            for k, d in reversed(list(enumerate(digits))):
                if not d:
                    continue
                steps.append(Step("pv_part", {"part": d * 10 ** k, "digit": d, "place": PLACES[k]},
                                  ask=d, ask_key="pv_which_digit"))
                states.append({"focus": k, "shown": len(digits), "filled": [j for j in range(k, len(digits))],
                               "labels": True})
            if 0 in digits:
                steps.append(Step("pv_zero", {"number": number}))
                states.append({"focus": None, "shown": len(digits), "labels": True})
            steps.append(Step("pv_build_done", {"number": number}))
            states.append({"focus": None, "shown": len(digits), "labels": True})
            p = Problem(question="pv_build", data=data, answer=number,
                        display=" + ".join(str(x) for x in expr if x != "+") + " = ?",
                        steps=steps, hints=[Step("hint_pv_build", data)],
                        drawing={"kind": "places", "number": number, "states": states, "build": True})
            p.add_mistake(sum(int(str(x)[0]) for x in expr if x != "+"), "added_digits")
            return p

        steps.append(Step("pv_place", data))
        states.append({"focus": i, "shown": len(digits), "labels": True})
        if kind == "value":
            steps.append(Step("pv_value", data))
            states.append({"focus": i, "shown": len(digits), "labels": True})
            p = Problem(question="pv_value", data=data, answer=value, display=f"{number}",
                        steps=steps, hints=[Step("hint_pv_value", data)],
                        drawing={"kind": "places", "number": number, "states": states})
            p.add_mistake(digit, "digit_not_value")
            if i:
                p.add_mistake(digit * 10 ** (i - 1), "wrong_place", nearly=True)
            p.add_mistake(digit * 10 ** (i + 1), "wrong_place", nearly=True)
            return p
        p = Problem(question="pv_digit", data=data, answer=digit, display=f"{number}",
                    steps=steps, hints=[Step("hint_pv_digit", data)],
                    drawing={"kind": "places", "number": number, "states": states})
        p.add_mistake(value, "value_not_digit")
        for j, d in enumerate(digits):
            if j != i and d != digit:
                p.add_mistake(d, "counted_from_left" if j == len(digits) - 1 - i else "wrong_place")
        return p
