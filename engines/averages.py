"""Averages: the mean, the median, the mode and the range of a few numbers.

Knobs: ``measures`` (mean, median, mode, range), ``count`` (how many
numbers) and ``max``. Strategy taught: the mean – add them all up and
share by how many there are; the median – put them in order and take the
middle one; the mode – the one that comes most often; the range – the
biggest minus the smallest.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


class Averages(Engine):
    id = "averages"
    grade_from, grade_to = "g4", "g8"
    voice_fit = VOICE
    params = [
        Param("measures", "list", default=["mean"], choices=["mean", "median", "mode", "range"]),
        Param("count", "list", default=[3, 4, 5], choices=[3, 4, 5, 6, 7]),
        Param("max", "int", default=20, min=10, max=1000),
    ]

    def make(self, params, rng):
        what = rng.choice(params["measures"])
        n = rng.choice(params["count"])
        top = params["max"]
        if what == "median" and n % 2 == 0:
            n += 1                                     # an odd count: one number in the middle
        while True:
            nums = [rng.randint(1, top) for _ in range(n)]
            if what == "mean" and sum(nums) % n:
                continue                               # a whole-number mean
            if what == "mode":
                twice = rng.choice(nums)
                nums[rng.randrange(n)] = twice
                counts = {x: nums.count(x) for x in nums}
                best = max(counts.values())
                if best < 2 or list(counts.values()).count(best) > 1:
                    continue                           # one clear mode
            if len(set(nums)) < 2:
                continue
            break
        return self.build(nums, what)

    def for_values(self, nums, what):
        """The mean, median, mode or range of the numbers the learner said."""
        nums = [x for x in nums if isinstance(x, int)]
        if len(nums) < 2 or what not in ("mean", "median", "mode", "range"):
            return None
        if what == "mode":
            counts = {x: nums.count(x) for x in nums}
            best = max(counts.values())
            if best < 2 or list(counts.values()).count(best) > 1:
                return None
        return self.build(nums, what)

    def build(self, nums, what):
        n = len(nums)
        s = sorted(nums)
        data = {"nums": nums, "sorted": s, "count": n}
        if what == "mean":
            total = sum(nums)
            ans = total // n if total % n == 0 else round(total / n, 2)
            data.update(total=total, answer=ans)
            steps = [Step("av_sum", data, ask=total, ask_key="av_sum"),
                     Step("av_share", data, ask=ans, ask_key="av_share")]
            mistakes = [(total, "forgot_to_share"), (s[n // 2], "took_the_middle")]
        elif what == "median" and n % 2 == 0:
            lo, hi = s[n // 2 - 1], s[n // 2]
            ans = (lo + hi) // 2 if (lo + hi) % 2 == 0 else (lo + hi) / 2
            data.update(answer=ans, lo=lo, hi=hi)
            steps = [Step("av_sort", data), Step("av_middle_two", data, ask=ans, ask_key="av_middle_two")]
            mistakes = []
        elif what == "median":
            ans = s[n // 2]
            data.update(answer=ans, place=n // 2 + 1)
            steps = [Step("av_sort", data), Step("av_middle", data, ask=ans, ask_key="av_middle")]
            mistakes = [(nums[n // 2], "did_not_sort")]
        elif what == "mode":
            ans = max(set(nums), key=nums.count)
            data.update(answer=ans, times=nums.count(ans))
            steps = [Step("av_sort", data), Step("av_most", data, ask=ans, ask_key="av_most")]
            mistakes = []
        else:
            ans = s[-1] - s[0]
            data.update(answer=ans, big=s[-1], small=s[0])
            steps = [Step("av_ends", data), Step("av_range", data, ask=ans, ask_key="av_range")]
            mistakes = [(s[-1], "gave_the_biggest")]
        p = Problem(question=f"av_{what}", data=data, answer=ans, display=", ".join(map(str, nums)),
                    steps=steps, hints=[Step(f"hint_av_{what}", data)])
        for value, key in mistakes:
            if value != ans:
                p.add_mistake(value, key)
        return p
