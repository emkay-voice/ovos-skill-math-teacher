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

from .speech import _as_digits, numbers_in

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


def _has(text: str, name: str, phrases) -> bool:
    low = f" {(text or '').lower()} "
    return any(re.search(rf"(?<!\w){re.escape(p.lower())}(?!\w)", low) for p in phrases(name) or [] if p.strip())


def _cue(text: str, name: str, phrases) -> Optional[str]:
    """The word in what was said that tells what to do – the longest that fits."""
    low = f" {(text or '').lower()} "
    hits = []
    for p in phrases(name) or []:
        m = re.search(rf"(?<!\w){re.escape(p.lower())}(?!\w)", low) if p.strip() else None
        if m:
            hits.append((m.start(), -len(p), p))
    return min(hits)[2] if hits else None        # the first in the story, the longest there


def _done(engines, eid, problem, fits):
    if problem is None:
        return None
    problem.engine, problem.level = eid, _level(engines[eid], fits)
    return eid, problem


def find_by_words(text: str, lang: str, engines: dict, phrases):
    """Problems told in words: "gennemsnittet af 4, 8 og 12", "er 91 et primtal",
    "rund 347 af til nærmeste ti", "arealet af et rektangel på 8 gange 5"."""
    # "et rektangel", "a triangle": an article is not the number 1
    plain = re.sub(r"(?<!\w)(en|et|a|an|one)(?!\w)", " ", (text or "").lower())
    plain = re.sub(r"(\d),(\d)", r"\1.\2", plain)            # 0,35 -> 0.35
    nums = [n for n in numbers_in(_as_digits(plain, lang), lang) if isinstance(n, (int, float))]
    ints = [n for n in nums if isinstance(n, int)]
    for what in ("mean", "median", "mode", "range"):
        if _has(text, f"hw_{what}", phrases) and "averages" in engines and len(ints) >= 2:
            return _done(engines, "averages", engines["averages"].for_values(ints, what),
                         lambda p, w=what: w in p["measures"])
    if _has(text, "hw_prime", phrases) and "primes" in engines and ints:
        n = max(ints)
        return _done(engines, "primes", engines["primes"].for_values(n), lambda p: n <= p["max"])
    if "symmetry" in engines and _has(text, "hw_lines_of_symmetry", phrases):
        from .engines.symmetry import LINES
        low = f" {(text or '').lower()} "
        for shape in LINES:
            if any(re.search(rf"(?<!\w){re.escape(p.lower())}", low) for p in phrases(f"choice_{shape}") or []):
                return _done(engines, "symmetry", engines["symmetry"].lines(shape), lambda q: "lines" in q["forms"])
    if "calendar" in engines and _has(text, "hw_how_many_days", phrases):
        from .engines.calendar import MONTHS
        low = f" {(text or '').lower()} "
        for i, m in enumerate(MONTHS):
            if any(re.search(rf"(?<!\w){re.escape(p.lower())}(?!\w)", low) for p in phrases(f"choice_{m}") or []):
                return _done(engines, "calendar", engines["calendar"].days_in_month(i),
                             lambda q: "days_in_month" in q["forms"])
    floats = [n for n in nums if isinstance(n, float)]
    if _has(text, "hw_round", phrases) and floats and "rounding_decimals" in engines:
        x = floats[0]
        to = "whole" if _has(text, "hw_whole_number", phrases) else \
            "hundredth" if re.search(r"(?<!\w)(to|two|2) (decimaler|decimals|decimal places)", (text or "").lower()) else "tenth"
        return _done(engines, "rounding_decimals", engines["rounding_decimals"].for_values(x, to), lambda q: to in q["to"])
    if _has(text, "hw_round", phrases) and "rounding" in engines and len(ints) >= 2 and ints[-1] in (10, 100, 1000):
        n, to = ints[0], ints[-1]
        if n > to and n % to:
            p = build(engines["rounding"], {"digits": len(str(n)), "to": [to]}, [to, n])
            return _done(engines, "rounding", p, lambda q: to in q["to"] and q["digits"] >= len(str(n)))
    if _has(text, "hw_percent_of", phrases) and "percent_conversions" in engines:
        e = engines["percent_conversions"]
        from .homework_read import read
        fracs = [t for t in read(text, lang, phrases) or [] if isinstance(t, tuple)]
        if fracs and 100 % fracs[0][2] == 0 and fracs[0][1] < fracs[0][2]:
            _, n, d = fracs[0]
            return _done(engines, "percent_conversions", e.build("frac_to_pct", n, d),
                         lambda q: "frac_to_pct" in q["forms"] and d in q["dens"])
        floats = [x for x in nums if isinstance(x, float)]
        if floats and 0 < floats[0] < 1 and round(floats[0] * 100) == floats[0] * 100:
            pct = round(floats[0] * 100)
            g = __import__("math").gcd(pct, 100)
            return _done(engines, "percent_conversions", e.build("dec_to_pct", pct // g, 100 // g),
                         lambda q: "dec_to_pct" in q["forms"])
        if len(ints) >= 2:
            part, whole = ints[0], ints[1]
            return _done(engines, "percent_conversions", e.what_percent(part, whole),
                         lambda q: "what_percent" in q["forms"])
    if _has(text, "hw_ratio", phrases) and "ratios" in engines and len(ints) >= 2:
        e = engines["ratios"]
        if len(ints) >= 3 and _has(text, "hw_share", phrases):         # "del 20 i forholdet 2 til 3"
            total, a, b = ints[0], ints[1], ints[2]
            return _done(engines, "ratios", e.share(total, a, b), lambda q: "share" in q["forms"])
        return _done(engines, "ratios", e.simplify(ints[0], ints[1]), lambda q: "simplify" in q["forms"])
    if _has(text, "hw_volume", phrases) and "volume" in engines and len(ints) >= 3:
        e = engines["volume"]
        if _has(text, "hw_high", phrases):                   # "hvor høj er den": the height is asked
            vol, l, w = ints[0], ints[1], ints[2]
            return _done(engines, "volume", e.for_values("missing", vol, l, w), lambda q: "missing" in q["forms"])
        l, w, h = ints[:3]
        return _done(engines, "volume", e.for_values("volume", l, w, h), lambda q: "volume" in q["forms"])
    if _has(text, "hw_chance", phrases) and "probability" in engines:
        found = _chance(text, lang, ints, engines, phrases)
        if found:
            return found
    found = _units(text, lang, ints, engines, phrases)
    if found:
        return found
    if _has(text, "hw_change", phrases) and _has(text, "hw_money", phrases) and "money" in engines and len(ints) >= 2:
        paid, price = max(ints[:2]), min(ints[:2])
        if 0 < price < paid:
            p = build(engines["money"], {"notes": [paid], "round_prices": False}, [paid, price])
            return _done(engines, "money", p, lambda q: paid in q["notes"])
    if _has(text, "hw_how_long", phrases) and "clock_time" in engines:
        found = _how_long(text, lang, engines, phrases)
        if found:
            return found
    shape = "triangle" if _has(text, "hw_triangle", phrases) else "rect"
    unit = "m" if _has(text, "hw_metres", phrases) else "cm"
    if "area_perimeter" in engines and len(ints) >= 2:
        e = engines["area_perimeter"]
        if _has(text, "hw_side", phrases) and _has(text, "hw_area", phrases):
            area, side = max(ints[:2]), min(ints[:2])
            return _done(engines, "area_perimeter", e.for_values("missing_side", side, 0, unit, area=area),
                         lambda p: "missing_side" in p["forms"])
        if _has(text, "hw_area", phrases):
            form = "triangle" if shape == "triangle" else "area"
            return _done(engines, "area_perimeter", e.for_values(form, ints[0], ints[1], unit),
                         lambda p, f=form: f in p["forms"])
        if _has(text, "hw_perimeter", phrases):
            return _done(engines, "area_perimeter", e.for_values("perimeter", ints[0], ints[1], unit),
                         lambda p: "perimeter" in p["forms"])
    return None


def _chance(text, lang, ints, engines, phrases):
    """ "sandsynligheden for at slå en sekser", "3 røde og 5 blå kugler – chancen for en rød"."""
    from .engines.probability import COLOURS, DICE
    e = engines["probability"]
    low = f" {(text or '').lower()} "
    if _has(text, "hw_die", phrases):
        best = None
        for event in DICE:
            for phrase in phrases(f"event_{event}") or []:
                m = re.search(rf"(?<!\w){re.escape(phrase.lower())}(?!\w)", low)
                if m and (best is None or len(phrase) > best[1]):
                    best = (event, len(phrase))
        if best:
            return _done(engines, "probability", e.dice(best[0]), lambda q: "dice" in q["forms"])
    seen = []
    for c in COLOURS:
        for name in (f"colour_{c}", f"colour1_{c}"):
            for phrase in phrases(name) or []:
                for m in re.finditer(rf"(?<!\w){re.escape(phrase.lower())}(?!\w)", low):
                    seen.append((m.start(), c))
    seen = sorted(set(seen))
    colours = list(dict.fromkeys(c for _, c in seen))
    if len(colours) == 2 and len(ints) >= 2:
        first, second = colours
        target = seen[-1][1]
        counts = dict(zip(colours, ints[:2]))
        other = second if target == first else first
        return _done(engines, "probability", e.bag(target, counts[target], other, counts[other]),
                     lambda q, t=sum(ints[:2]): "bag" in q["forms"] and q["max"] >= t)
    return None


UNITS = ("km", "m", "cm", "mm", "kg", "g", "l", "dl", "ml", "h", "min")


def _units(text, lang, ints, engines, phrases):
    """ "hvor mange centimeter er 3 meter", "how many grams is 4 kilograms"."""
    if "units" not in engines or not ints:
        return None
    from .engines.units import PAIRS
    low = f" {(text or '').lower()} "
    seen = []                                       # (position, unit)
    for u in UNITS:
        for phrase in phrases(f"unit_{u}") or []:
            for m in re.finditer(rf"(?<!\w){re.escape(phrase.lower())}(?!\w)", low):
                seen.append((m.start(), u))
    seen = sorted(set(seen))
    units = list(dict.fromkeys(u for _, u in seen))
    if len(units) != 2:
        return None
    for pair, (big, small, factor) in PAIRS.items():
        if set(units) != {big, small}:
            continue
        # the number belongs to the unit said right after it: "3 meter"
        n = ints[0]
        after = None
        for pos, u in seen:
            said_before = _as_digits(low[:pos], lang)
            if re.search(rf"{n}\s*$", said_before.strip() + " ") or said_before.strip().endswith(str(n)):
                after = u
                break
        if after == big:
            p = build(engines["units"], {"pairs": [pair], "way": "to_small", "max": max(n, 2)}, [pair, n])
            return _done(engines, "units", p, lambda q: pair in q["pairs"] and q["way"] in ("to_small", "both"))
        if after == small and n % factor == 0:
            k = n // factor
            p = build(engines["units"], {"pairs": [pair], "way": "to_big", "max": max(k, 2)}, [pair, k])
            return _done(engines, "units", p, lambda q: pair in q["pairs"] and q["way"] in ("to_big", "both"))
    return None


def _how_long(text, lang, engines, phrases):
    """ "hvor lang tid er der fra 14.35 til 15.10", "from quarter past two to half past three"."""
    from .speech import clock_in
    low = (text or "").lower()
    parts = None
    for word in phrases("hw_until") or []:
        i = low.rfind(f" {word.lower()} ")
        if i > 0:
            parts = low[:i], low[i + len(word) + 2:]
            break
    if not parts:
        return None
    times = []
    for part in parts:
        digits = re.findall(r"(\d{1,2})[.:](\d{2})", part)
        if digits:
            h, m = (int(x) for x in digits[-1])
        else:
            c = clock_in(part.split(" fra ")[-1].split(" from ")[-1], lang)
            if not c:
                return None
            h, m = (int(x) for x in c.split(":"))
        times.append(h * 60 + m)
    start, end = times
    while end <= start:
        end += 12 * 60
    while start < 7 * 60:
        start, end = start + 12 * 60, end + 12 * 60
    if start > 20 * 60:
        return None
    dur = end - start
    p = build(engines["clock_time"], {"minutes": "any", "max_minutes": max(dur, 30)}, [start, dur])
    step = lambda q: {"whole_hours": 60, "half_hours": 30, "fives": 5, "any": 1}[q["minutes"]]
    return _done(engines, "clock_time", p,
                 lambda q: start % step(q) == 0 and dur % step(q) == 0 and q["max_minutes"] >= dur)


def find_story(text: str, lang: str, engines: dict, phrases):
    """A word problem read out: two numbers and the word that tells what to do.
    Tried last, when nothing else fitted."""
    plain = re.sub(r"(?<!\w)(en|et|a|an|one)(?!\w)", " ", (text or "").lower())
    ints = [n for n in numbers_in(_as_digits(plain, lang), lang) if isinstance(n, int)]
    if len(ints) == 2 and "word_problems" in engines:
        for op in ("div", "mult", "sub", "add"):          # the clearest word wins: "hver får" is sharing
            cue = _cue(text, f"wp_cue_{op}", phrases)
            if cue:
                from .engines.word_problems import for_story
                a, b = ints
                p = for_story(a, b, op, cue)
                top = max(a, b, p.answer) if p else 0
                return _done(engines, "word_problems", p, lambda q, o=op: o in q["ops"] and q["max"] >= top)
    return None


def find_read(text: str, lang: str, engines: dict, phrases):
    """Problems read as maths: equations, fractions, decimals, longer sums."""
    from .homework_read import linear, read
    tokens = read(text, lang, phrases)
    if not tokens:
        return None
    eq = linear(tokens)
    if eq and "linear_equations" in engines:
        a, b, c, d = eq
        e = engines["linear_equations"]
        p = e.for_values(a, b, c, d)
        neg = p is not None and p.answer < 0
        coef, const = (a, b) if a else (c, d)          # the side with x
        form = "both_sides" if a and c else "one_step_add" if abs(coef) == 1 else \
            "one_step_mult" if const == 0 else "two_step"
        return _done(engines, "linear_equations", p,
                     lambda q, f=form, n=neg: q["form"] == f and (q.get("negatives", False) or not n))
    fracs = [t for t in tokens if isinstance(t, tuple)]
    if len(tokens) == 3 and len(fracs) == 2 and tokens[1] in ("+", "-") and "fraction_ops" in engines:
        from .engines.fraction_ops import for_values
        (_, n1, d1), (_, n2, d2) = tokens[0], tokens[2]
        return _done(engines, "fraction_ops", for_values(n1, d1, tokens[1], n2, d2),
                     lambda q: ("add_related" if d1 != d2 else "add_same") in q["forms"])
    if len(fracs) == 2 and len(tokens) == 2 and _has(text, "hw_bigger", phrases) and "fraction_ops" in engines:
        from .engines.fraction_ops import compare_values
        (_, n1, d1), (_, n2, d2) = fracs
        return _done(engines, "fraction_ops", compare_values(n1, d1, n2, d2), lambda q: "compare" in q["forms"])
    if len(tokens) == 3 and tokens[1] == "×" and fracs and "fraction_ops" in engines:
        from .engines.fraction_ops import times_values
        a, b = tokens[0], tokens[2]
        if isinstance(a, int):
            a, b = b, a
        if isinstance(a, tuple):
            n2, d2 = (b[1], b[2]) if isinstance(b, tuple) else (b, 1) if isinstance(b, int) else (None, None)
            if n2 is not None:
                form = "times_whole" if d2 == 1 else "times_fraction"
                return _done(engines, "fraction_ops", times_values(a[1], a[2], n2, d2), lambda q: form in q["forms"])
    if len(tokens) == 3 and fracs and tokens[1] == "of" and isinstance(tokens[2], int) \
            and "fractions_of_amounts" in engines:
        _, n, d = tokens[0]
        amount = tokens[2]
        if d and amount % d == 0:
            values = [d] + ([] if n == 1 else [n]) + [amount // d]
            p = build(engines["fractions_of_amounts"], {"dens": [d], "unit_only": n == 1,
                                                        "max_part": max(amount // d, 2)}, values)
            return _done(engines, "fractions_of_amounts", p, lambda q: d in q["dens"])
    if fracs:
        return None
    nums = [t for t in tokens if isinstance(t, (int, float)) and not isinstance(t, bool)]
    if len(tokens) == 3 and any(isinstance(t, float) for t in nums) and "decimals" in engines \
            and tokens[1] in ("+", "-", "×", "÷"):
        op = {"÷": ":"}.get(tokens[1], tokens[1])
        a, b = tokens[0], tokens[2]
        return _done(engines, "decimals", engines["decimals"].for_values(a, op, b),
                     lambda q: (op in q["ops"]) or (op in ("×", ":") and ("×10" in q["ops"] or ":10" in q["ops"])))
    plain = all(isinstance(t, int) or t in ("+", "-", "×", "÷", "(", ")") for t in tokens)
    if plain and "order_of_operations" in engines and (len(nums) > 2 or "(" in tokens):
        return _done(engines, "order_of_operations", engines["order_of_operations"].for_tokens(tokens),
                     lambda q: ("brackets" in q["forms"]) == ("(" in tokens))
    return None


def find(text: str, lang: str, engines: dict, phrases) -> Optional[Tuple[str, object]]:
    """(engine id, problem) for the sum in what was said, or None."""
    for finder in (find_by_words, find_read):
        try:
            found = finder(text, lang, engines, phrases)
        except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError):
            found = None
        if found:
            return found
    power = parse_power(text, lang, phrases)
    if power:
        for eid, params, values, fits in _power_tries(*power):
            problem = build(engines[eid], params, values) if eid in engines else None
            if problem is not None:
                problem.engine, problem.level = eid, _level(engines[eid], fits)
                return eid, problem
    said = parse(text, lang, phrases)
    if not said:
        try:
            return find_story(text, lang, engines, phrases)
        except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError):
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
        if 11 <= b <= 25 and 100 <= a <= 9999:               # a two-digit divisor: 864 : 12
            first = int(str(a)[0])
            tries.append(("short_division", {"digits": _digits(a), "leading": "always", "rests": True, "divisor": 2},
                          [b, q], lambda p: p.get("divisor", 1) == 2 and p["digits"] == _digits(a)))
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
    try:
        return find_story(text, lang, engines, phrases)
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError):
        return None
