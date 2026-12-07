"""Comparing and ordering numbers: which is bigger, 34 or 29? 42, 17, 35 in order.

Comparing knobs: ``max`` and ``ask`` (biggest, smallest or mixed). Ordering
knobs: ``max``, ``count`` (how many numbers) and ``order`` (smallest first,
biggest first or mixed). Strategy taught: more digits is bigger; with as
many digits, compare from the left, place by place.
"""
from ovos_teacher_core.engine import ORDER, VOICE, Engine, Param, Problem, Step

PLACES = ["ones", "tens", "hundreds", "thousands", "ten_thousands", "hundred_thousands"]


def _close(rng, top, like=None):
    """A number up to top – often with as many digits as ``like``, so the
    comparison is about the places, not just the length."""
    if like is not None and rng.random() < 0.7 and like >= 10:
        lo = 10 ** (len(str(like)) - 1)
        return rng.randint(lo, min(top, 10 * lo - 1))
    return rng.randint(0 if top <= 10 else 1, top)


def _why(a, b):
    """The step that tells a and b apart: the length, or the first place
    from the left where they differ."""
    big, small = max(a, b), min(a, b)
    if len(str(big)) != len(str(small)):
        return Step("cmp_more_digits", {"big": big, "small": small})
    sb, ss = str(big), str(small)
    for i, (x, y) in enumerate(zip(sb, ss)):
        if x != y:
            place = PLACES[len(sb) - 1 - i]
            return Step("cmp_place", {"big": big, "small": small, "place": place, "x": int(x), "y": int(y)})
    return Step("cmp_place", {"big": big, "small": small, "place": "ones", "x": big % 10, "y": small % 10})


class Comparing(Engine):
    id = "comparing"
    grade_from, grade_to = "k", "g4"
    voice_fit = VOICE
    params = [
        Param("max", "int", default=10, min=5, max=1000000),
        Param("ask", "choice", default="biggest", choices=["biggest", "smallest", "mixed"]),
    ]

    def make(self, params, rng):
        while True:
            a = _close(rng, params["max"])
            b = _close(rng, params["max"], like=a)
            if a != b:
                break
        ask = params["ask"]
        if ask == "mixed":
            ask = rng.choice(["biggest", "smallest"])
        ans = max(a, b) if ask == "biggest" else min(a, b)
        data = {"a": a, "b": b, "answer": ans}
        why = _why(a, b)
        steps = [why, Step(f"cmp_done_{ask}", data)]
        p = Problem(question=f"cmp_{ask}", data=data, answer=ans, display=f"{a}  ○  {b}", steps=steps,
                    hints=[Step("hint_cmp", data)])
        p.add_mistake(min(a, b) if ask == "biggest" else max(a, b), "other_one")
        return p


class Ordering(Engine):
    id = "ordering"
    grade_from, grade_to = "g1", "g4"
    voice_fit = VOICE
    params = [
        Param("max", "int", default=20, min=10, max=1000000),
        Param("count", "int", default=3, min=3, max=6),
        Param("order", "choice", default="smallest_first", choices=["smallest_first", "biggest_first", "mixed"]),
    ]

    def make(self, params, rng):
        nums = []
        while len(nums) < params["count"]:
            n = _close(rng, params["max"], like=nums[0] if nums else None)
            if n not in nums:
                nums.append(n)
        order = params["order"]
        if order == "mixed":
            order = rng.choice(["smallest_first", "biggest_first"])
        ans = sorted(nums, reverse=order == "biggest_first")
        if ans == nums:
            nums = nums[1:] + nums[:1]                 # never already in order
        data = {"nums": nums, "sorted": ans}
        p = Problem(question=f"ord_{order}", data=data, answer=ans, kind=ORDER,
                    display=", ".join(str(n) for n in nums), steps=[Step(f"ord_done_{order}", data)],
                    hints=[Step(f"hint_ord_{order}", {"first": ans[0]})])
        return p
