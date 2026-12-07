"""Homework help: the learner says a sum – "hjælp mig med 47 plus 38",
"how do I work out 56 divided by 8" – and the teacher finds the engine that
teaches it and builds that very problem.

The engines make problems from a random generator. Here they get a
scripted one instead, which hands out exactly the numbers that were said;
if an engine's rules don't fit those numbers (8 + 5 is not "within 100"), it
runs out and the next engine is tried. So every engine keeps one way of
building a problem, and homework help needs nothing extra in them.
"""
import re
from typing import Callable, List, Optional, Tuple

from .speech import numbers_in

OPERATORS = ("percent", "plus", "minus", "times", "divide")   # vocab: op_<name>.voc
SYMBOLS = {"+": "plus", "-": "minus", "−": "minus", "×": "times", "*": "times", "x": "times",
           "÷": "divide", ":": "divide", "/": "divide", "%": "percent"}


class NoFit(Exception):
    """The numbers said don't fit this engine's rules."""


class Scripted:
    """A stand-in for random.Random that hands out the given values in order."""

    def __init__(self, values):
        self.values = list(values)

    def _next(self):
        if not self.values:
            raise NoFit()
        return self.values.pop(0)

    def randint(self, lo, hi):
        v = self._next()
        if not lo <= v <= hi:
            raise NoFit()
        return v

    def choice(self, seq):
        v = self._next()
        if v not in seq:
            raise NoFit()
        return v

    def random(self):
        return self._next()


def build(engine, params: dict, values: list):
    """The engine's problem for exactly these values, or None."""
    full = {p.name: p.default for p in engine.params}
    full.update(params)
    try:
        return engine.make(full, Scripted(values))
    except (NoFit, ValueError, ZeroDivisionError, IndexError):
        return None


def parse(text: str, lang: str, phrases: Callable[[str], List[str]]) -> Optional[Tuple[int, str, int]]:
    """(47, "plus", 38) from "hjælp mig med 47 plus 38", or None."""
    low = f" {(text or '').lower()} "
    found = None                                   # (position, length, operator)
    for op in OPERATORS:
        for phrase in phrases(f"op_{op}") or []:
            m = re.search(rf"(?<!\w){re.escape(phrase.lower())}(?!\w)", low)
            if m and (found is None or m.start() < found[0] or op == "percent"):
                found = (m.start(), m.end(), op)
                if op == "percent":
                    break
        if found and found[2] == "percent":
            break
    if found is None:
        m = re.search(r"\d\s*([+\-−×*x÷:/%])\s*\d?", low)
        if not m:
            return None
        found = (m.start(1), m.end(1), SYMBOLS[m.group(1)])
    left = numbers_in(low[:found[0]], lang)
    right = numbers_in(low[found[1]:], lang)
    if not left or not right:
        return None
    a, b = left[-1], right[0]
    if not isinstance(a, int) or not isinstance(b, int) or a < 0 or b < 0:
        return None
    return a, found[2], b


def _digits(n):
    return len(str(n))


def _level(engine, fits):
    """The engine's first level whose knobs fit the problem – what "one like
    it" is made from afterwards."""
    for level in engine.levels:
        try:
            if fits(level.params):
                return level.id
        except (KeyError, TypeError):
            continue
    return engine.levels[-1].id if engine.levels else None


def _percent_step(p):
    if p in (50, 25, 75):
        return 4 if p != 50 else 2
    return 10 if p % 10 == 0 else 20 if p % 5 == 0 else 100


def parse_power(text: str, lang: str, phrases) -> Optional[Tuple[str, int]]:
    """("square", 7) from "hvad er 7 i anden", ("sqrt", 49) from "kvadratroden af 49", or None."""
    low = f" {(text or '').lower()} "
    for form in ("cbrt", "sqrt", "cube", "square"):         # cube root before "root of"
        for phrase in phrases(f"op_{form}") or []:
            m = re.search(rf"(?<!\w){re.escape(phrase.lower())}(?!\w)", low)
            if not m:
                continue
            nums = numbers_in(low[m.end():] if form in ("sqrt", "cbrt") else low[:m.start()], lang)
            if nums and isinstance(nums[0 if form in ("sqrt", "cbrt") else -1], int):
                return form, nums[0 if form in ("sqrt", "cbrt") else -1]
    return None


def _power_tries(form, n):
    if form in ("square", "cube") and 2 <= n <= 20:
        return [("powers_roots", {"forms": [form], "max": 20}, [form, n], lambda p: form in p["forms"] and n <= p["max"])]
    k = 2 if form == "sqrt" else 3
    root = round(n ** (1 / k))
    if root ** k == n and 2 <= root <= 20:
        return [("powers_roots", {"forms": [form], "max": 20}, [form, root], lambda p: form in p["forms"] and root <= p["max"])]
    return []


def find(text: str, lang: str, engines: dict, phrases) -> Optional[Tuple[str, object]]:
    """(engine id, problem) for the sum in what was said, or None."""
    power = parse_power(text, lang, phrases)
    if power:
        for eid, params, values, fits in _power_tries(*power):
            problem = build(engines[eid], params, values) if eid in engines else None
            if problem is not None:
                problem.engine, problem.level = eid, _level(engines[eid], fits)
                return eid, problem
    said = parse(text, lang, phrases)
    if not said:
        return None
    a, op, b = said
    tries = []                                     # (engine id, params, values, level fits)
    if op == "plus":
        s = a + b
        for top in (10, 20, 100):
            if s <= top and max(a, b) <= top:
                crosses = top > 10 and (a % 10) + (b % 10) >= 10
                tries.append(("addition_facts", {"max_sum": top, "min_addend": 0,
                                                 "bridge_ten": "always" if crosses else "never"},
                              [a, b], lambda p, t=top, c=crosses: p["max_sum"] == t
                              and p.get("bridge_ten", "mixed") in ("mixed", "always" if c else "never")))
        big, small = max(a, b), min(a, b)
        carries = any((big // 10 ** i) % 10 + (small // 10 ** i) % 10 >= 10 for i in range(6))
        tries.append(("column_addition", {"digits_a": _digits(big), "digits_b": _digits(small),
                                          "carrying": "always" if carries else "never"}, [big, small],
                      lambda p: p["digits_a"] >= _digits(big)))
    elif op == "minus" and a > b:
        for top in (10, 20, 100):
            if a <= top:
                crosses = top > 10 and (a % 10) < (b % 10)
                tries.append(("subtraction_facts", {"max_a": top, "min_b": 0,
                                                    "bridge_ten": "always" if crosses else "never"},
                              [a, b], lambda p, t=top, c=crosses: p["max_a"] == t
                              and p.get("bridge_ten", "mixed") in ("mixed", "always" if c else "never")))
        borrows = any((a // 10 ** i) % 10 < (b // 10 ** i) % 10 for i in range(6))
        tries.append(("column_subtraction", {"digits_a": _digits(a), "digits_b": _digits(b),
                                             "borrowing": "always" if borrows else "never"}, [a, b],
                      lambda p: p["digits_a"] >= _digits(a)))
    elif op == "times":
        if 1 <= a <= 12 and 2 <= b <= 12:
            tries.append(("times_tables", {"tables": [a], "max_factor": 12, "missing": "product"},
                          [a, b, 0.0], lambda p: a in p["tables"]))
        if 1 <= b <= 12 and 2 <= a <= 12:
            tries.append(("times_tables", {"tables": [b], "max_factor": 12, "missing": "product"},
                          [b, a, 0.9], lambda p: b in p["tables"]))
        big, small = max(a, b), min(a, b)
        if 11 <= small <= 99 and small % 10 and 10 <= big <= 999:     # set out: 47 × 23
            tries.append(("long_multiplication", {"digits": _digits(big), "carrying": "never", "multiplier": 2},
                          [big, small], lambda p: p.get("multiplier") == 2 and p["digits"] == _digits(big)))
        if 2 <= small <= 9 and 10 <= big <= 9999:          # set out: 347 × 6
            from .engines.long_multiplication import _carries
            tries.append(("long_multiplication", {"digits": _digits(big),
                                                  "carrying": "always" if _carries(big, small) else "never"},
                          [big, small], lambda p: p["digits"] == _digits(big)))
    elif op == "divide" and b and a % b == 0:
        q = a // b
        tries.append(("division_facts", {"tables": [b], "max_factor": 12}, [b, q],
                      lambda p: b in p["tables"]))
        if 2 <= b <= 9 and 10 <= a <= 9999:                  # set out: 847 : 7
            first = int(str(a)[0])
            tries.append(("short_division", {"digits": _digits(a), "leading": "always" if first < b else "never",
                                             "rests": True},
                          [b, q], lambda p: p["digits"] == _digits(a)))
    elif op == "percent":
        step = _percent_step(a)
        if b % step == 0:
            tries.append(("percentages", {"percents": [a], "max": b}, [a, b // step],
                          lambda p: a in p["percents"]))
    for eid, params, values, fits in tries:
        engine = engines.get(eid)
        if engine is None:
            continue
        problem = build(engine, params, values)
        if problem is not None:
            problem.engine, problem.level = eid, _level(engine, fits)
            return eid, problem
    return None
