"""Number bonds: 10 = 7 + ?, ? = 6 + 4.

Knobs: ``whole`` (5, 10, 20, 100 – the number split), ``fixed_whole`` (always
that number, or any up to it), ``missing`` (part, whole or mixed) and
``tens_only`` (bonds to 100 in whole tens: 30 + 70). Strategies taught:
count up from the part you have, count back from the whole when the missing
part is big, and up to the next ten then whole tens (64 -> 70 -> 100).
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class NumberBonds(Engine):
    id = "number_bonds"
    grade_from, grade_to = "p4", "g2"
    voice_fit = VOICE
    params = [
        Param("whole", "choice", default=10, choices=[5, 10, 20, 100]),
        Param("fixed_whole", "bool", default=True),
        Param("missing", "choice", default="part", choices=["part", "whole", "mixed"]),
        Param("tens_only", "bool", default=False),
    ]

    def make(self, params, rng):
        whole = params["whole"] if params["fixed_whole"] else rng.randint(3, params["whole"])
        unit = 10 if params["tens_only"] else 1
        part = rng.randint(1, whole // unit - 1) * unit
        other = whole - part
        missing = params["missing"]
        if missing == "mixed":
            missing = rng.choice(["part", "whole"])
        data = {"whole": whole, "part": part, "other": other}
        if missing == "whole":
            p = Problem(question="bond_whole", data=data, answer=whole, display=f"? = {part} + {other}",
                        steps=[Step("bond_whole", data)], hints=[Step("hint_bond_whole", data)])
            p.add_mistake(abs(part - other), "subtracted")
            p.add_mistake(whole - 1, "counted_start", nearly=True)
            return p
        if other // unit <= 5:
            steps = [Step("bond_count_up", {**data, "count": [part + i * unit for i in range(1, other // unit + 1)]}),
                     Step("bond_done", data)]
        elif whole <= 10 or params["tens_only"]:
            steps = [Step("bond_count_down", {**data, "count": [whole - i * unit for i in range(1, part // unit + 1)]}),
                     Step("bond_done", data)]
        else:
            next_ten = (part // 10 + 1) * 10
            to_ten, tens = next_ten - part, whole - next_ten
            data.update(next_ten=next_ten, to_ten=to_ten, tens=tens)
            if tens == 0:
                steps = [Step("bond_to_next_ten", data, ask=to_ten, ask_key="to_next_ten"), Step("bond_done", data)]
            elif to_ten == 10:
                steps = [Step("bond_tens", data, ask=other, ask_key="tens_to_whole")]
            else:
                steps = [Step("bond_to_next_ten", data, ask=to_ten, ask_key="to_next_ten"),
                         Step("bond_ten_to_whole", data, ask=tens, ask_key="ten_to_whole"),
                         Step("bond_join", data, ask=other, ask_key="join_parts")]
        p = Problem(question="bond_part", data=data, answer=other, display=f"{whole} = {part} + ?", steps=steps,
                    hints=[Step("hint_bond_part", data), Step("step_" + steps[0].key, steps[0].data)])
        p.add_mistake(whole + part, "added")
        p.add_mistake(other + unit, "counted_start", nearly=True)
        p.add_mistake(other - unit, "counted_start", nearly=True)
        if whole == 100 and not params["tens_only"] and part % 10:
            # 100 - 64 -> 46: the ones made up to ten, but one ten too many
            p.add_mistake((10 - part // 10) * 10 + (10 - part % 10), "extra_ten")
        return p
