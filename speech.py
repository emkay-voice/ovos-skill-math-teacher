"""How the maths teacher says numbers, counts and equations.

* whole numbers as words ("syvogfyrre", "forty-seven"), so every voice reads
  them right – or as digits, if the setting says so;
* decimals with the language's own decimal word ("nul komma fem");
* a list of numbers is a count: "8, 9, 10";
* any other list is an expression in tokens: ``[3, "x", "+", 4, "=", 19]``
  -> "3 x plus 4 er lig med 19";
* ``place`` is a column: "enerne", "the tens".

The words themselves are dialogs in ``locale/<lang>/`` (``word_plus``,
``place_tens`` …), so they translate like everything else.

On the board everything is written the way it is in an exercise book: 47,
−6, 0,5 (or 0.5), 3x + 4 = 19, 56 : 8 – the signs that differ by language
(the decimal point, division) are dialogs too: ``sign_decimal``,
``sign_divide``.
"""
import re
from typing import Callable, Optional

from ovos_number_parser import pronounce_number

ONES_DA = ["nul", "en", "to", "tre", "fire", "fem", "seks", "syv", "otte", "ni", "ti", "elleve", "tolv",
           "tretten", "fjorten", "femten", "seksten", "sytten", "atten", "nitten"]
TENS_DA = ["", "", "tyve", "tredive", "fyrre", "halvtreds", "tres", "halvfjerds", "firs", "halvfems"]


def danish(n: int, leading: bool = True) -> str:
    """A whole number the way a Danish teacher says it: 1145 "tusind et
    hundrede og femogfyrre", 5077 "fem tusind og syvoghalvfjerds", 101
    "hundrede og en". ovos-number-parser drops the "et" and the "og" there."""
    if n < 20:
        return ONES_DA[n]
    if n < 100:
        t, o = divmod(n, 10)
        return (ONES_DA[o] + "og" if o else "") + TENS_DA[t]
    if n < 1000:
        h, r = divmod(n, 100)
        head = "hundrede" if h == 1 and leading else ("et" if h == 1 else ONES_DA[h]) + " hundrede"
        return head + (" og " + danish(r) if r else "")
    for size, one, many in ((10 ** 6, "en million", "millioner"), (1000, "tusind", "tusind")):
        if n >= size:
            top, rest = divmod(n, size)
            if top == 1:
                head = one if leading or size > 1000 else "et " + one
            else:
                words = danish(top, leading)
                if words.endswith(" en") or words == "en":
                    words = words[:-2] + "et"
                head = f"{words} {many}"
            if not rest:
                return head
            return head + (" og " + danish(rest) if rest < 100 else " " + danish(rest, leading=False))
    return str(n)


CLOCK_FIELDS = ("start", "end", "hour", "last_hour")
TIME = re.compile(r"\d{1,2}:\d\d")
FRAC_VALUE = re.compile(r"\d+/\d+")

OPERATORS = {"+": "word_plus", "-": "word_minus", "=": "word_equals",
             "×": "word_times", "÷": "word_divided_by", "x": "word_x",
             "(": "word_open_bracket", ")": "word_close_bracket"}


class MathSpeech:
    def __init__(self, lang: str, line: Callable[[str], str], words: bool = True):
        self.lang = lang
        self.line = line            # dialog key -> text, in this language
        self.words = words

    def number(self, n) -> str:
        if isinstance(n, float) and n.is_integer():
            n = int(n)
        if n < 0:
            return f'{self.line("word_minus")} {self.number(-n)}'
        if isinstance(n, float):
            whole, _, decimals = f"{n:.10g}".partition(".")
            if len(decimals) == 2 and decimals[0] != "0" and self.line("decimals_as_number").strip() == "1":
                digits = self.number(int(decimals))        # Danish "nul komma femogtyve"
            else:
                # Danish counts the digits after the comma with "et": "nul komma et"
                one = "et" if self.lang.lower().startswith("da") and self.words else None
                digits = " ".join(one if d == "1" and one else self.number(int(d)) for d in decimals)
            return f'{self.number(int(whole))} {self.line("word_comma")} {digits}'
        if not self.words:
            return str(n)
        if self.lang.lower().startswith("da") and n < 10 ** 9:
            return danish(n)
        return pronounce_number(n, self.lang)

    def clock(self, text: str) -> str:
        """14:35 -> "fjorten femogtredive", 9:00 -> "ni", 9:05 -> "ni nul fem"."""
        h, m = (int(x) for x in text.split(":"))
        if not m:   # dialog "{h} o'clock"; "{h}" in Danish
            if h == 1:          # "ein Uhr", "une heure": a language may say one o'clock its own way
                try:
                    return self.line("clock_whole_one", {"h": self.number(h)})
                except KeyError:
                    pass
            return self.line("clock_whole", {"h": self.number(h)})
        zero = self.line("clock_zero") + " " if m < 10 else ""
        return f"{self.number(h)} {zero}{self.number(m)}"

    def clock_words(self, text: str) -> str:
        """3:15 -> "kvart over tre", 3:30 -> "halv fire", 3:50 -> "ti minutter i
        fire" – the way the time is said (``clock_say_*`` dialogs)."""
        h, m = (int(x) for x in text.split(":"))
        nxt = h % 12 + 1
        def name(n):    # Danish "halv et"; Portuguese "duas", not "dois", as hours are feminine
            if n == 1:
                return self.line("clock_one")
            try:
                return self.line(f"clock_hour_{n}")
            except KeyError:
                return self.number(n)
        half = nxt if self.line("clock_half_counts_next").strip() == "1" else h
        if m == 0:
            key, data, said = "clock_say_whole", {"h": name(h)}, {"h": h}
        elif m == 30:      # "half past three" – but Danish says "halv fire": the next hour
            key, data, said = "clock_say_30", {"h": name(half)}, {"h": half}
        elif m in (15, 45):
            key, data = f"clock_say_{m}", {"h": name(h), "next": name(nxt)}
            said = {"h": h, "next": nxt}
        elif m < 30:
            key, data = "clock_say_past", {"m": name(m), "h": name(h), "next": name(nxt)}
            said = {"h": h, "next": nxt}
        else:
            key, data = "clock_say_to", {"to": name(60 - m), "h": name(h), "next": name(nxt)}
            said = {"h": h, "next": nxt}
        # "la una y cuarto", not "las una": a language may say one o'clock its own
        # way. Which hour the sentence says is whichever field it uses, so mark
        # the hours, look, and fill them in after.
        marks = {f: f"\x01{f}\x01" for f in said}
        text = self.line(key, {**data, **marks})
        if any(said[f] % 12 == 1 and marks[f] in text for f in said):
            try:
                return self.line(key + "_one", data)
            except KeyError:
                pass
        for f, mark in marks.items():
            text = text.replace(mark, data[f])
        return text

    def expression(self, tokens) -> str:
        return " ".join(self.number(t) if isinstance(t, (int, float)) else
                        self.line(OPERATORS[t]) if t in OPERATORS else str(t) for t in tokens)

    def write(self, value, field: str) -> Optional[str]:
        """How a value is written on the board."""
        if field in ("a_w", "b_w"):              # "3.50" with its trailing zero: 3,50 in Danish
            return str(value).replace(".", self.line("sign_decimal"))
        if isinstance(value, str) and FRAC_VALUE.fullmatch(value):
            return value
        if isinstance(value, str) and TIME.fullmatch(value):
            return value.replace(":", self.line("sign_time"))
        if isinstance(value, bool):
            return None
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        if isinstance(value, int):
            return str(value).replace("-", "−")
        if isinstance(value, float):
            return f"{value:.10g}".replace("-", "−").replace(".", self.line("sign_decimal"))
        if isinstance(value, list):
            if value and all(isinstance(v, int) or v is None for v in value):
                return ", ".join("__" if v is None else self.write(v, field) for v in value)
            from .engines.linear_equations import written
            return written(value, divide=self.line("sign_divide"))
        if field in ("place", "next_place"):
            return self.line(f"place_{value}")
        if isinstance(value, str) and field in ("kind", "answer", "item", "item2", "shape", "month", "day"):
            try:
                return self.line(f"choice_{value}")
            except KeyError:                     # already words, e.g. a date in a report
                return value
        if field == "a_shape":                  # "square" -> "et kvadrat"
            return self.line(f"a_shape_{value}")
        if field == "thing":
            return self.line(f"thing_{value}")
        if field == "sq_unit":                   # "cm" -> "cm²"
            return f"{value}²"
        if field == "frac":
            return value
        if field in CLOCK_FIELDS:                # 14:35 -> 14.35 in Danish
            return value.replace(":", self.line("sign_time"))
        if field == "kid":
            return self.line(f"name_{value}")
        if field in ("big", "small", "big1"):
            return self.line(f"symbol_{value}")
        return None

    def fraction(self, value: str) -> str:
        """ "3/4" -> "tre fjerdedele", "9/12" -> "ni tolvtedele", "5/16" -> "fem over seksten"."""
        n, d = (int(x) for x in value.split("/"))
        try:
            return self.line(f"frac_{n}_{d}")
        except KeyError:
            pass
        try:
            word = self.line(f"den_word_{d}" if n == 1 else f"den_words_{d}")
            return f"{self.line('frac_one') if n == 1 else self.number(n)} {word}"
        except KeyError:
            return f"{self.number(n)} {self.line('frac_over')} {self.number(d)}"

    def say(self, value, field: str) -> Optional[str]:
        if isinstance(value, bool):
            return None
        if isinstance(value, str) and FRAC_VALUE.fullmatch(value):    # "3/4" -> "tre fjerdedele"
            return self.fraction(value)
        if isinstance(value, str) and TIME.fullmatch(value) and field not in CLOCK_FIELDS:   # on the clock face: "kvart over tre"
            return self.clock_words(value)
        if field in ("h", "next_h") and value == 1:      # hours on the clock: Danish "klokken et"
            return self.line("clock_one")
        if field == "to":                       # round to the nearest "ten", "hundred"
            return self.line(f"unit_{value}")
        if isinstance(value, (int, float)):
            return self.number(value)
        if isinstance(value, list):
            if value and all(isinstance(v, int) or v is None for v in value):
                # a pattern with a gap: "five, ten, what, twenty"; a list: "45, 30, 53 and 8"
                if None in value or len(value) < 2 or field in ("count", "chain"):        # counting on: no "and"
                    return ", ".join(self.line("word_blank") if v is None else self.number(v) for v in value)
                said = [self.number(v) for v in value]
                return ", ".join(said[:-1]) + f' {self.line("word_and")} ' + said[-1]
            return self.expression(value)
        if isinstance(value, str) and field in ("kind", "answer", "item", "item2", "shape", "month", "day"):
            try:
                return self.line(f"choice_{value}")
            except KeyError:                     # already words, e.g. a date in a report
                return value
        if field in ("place", "next_place"):
            return self.line(f"place_{value}")
        if field in CLOCK_FIELDS and isinstance(value, str):
            return self.clock(value)
        if field == "time":                      # "3:15" -> "kvart over tre"
            return self.clock_words(value)
        if field == "unit":                     # "cm" -> "centimeter"
            return self.line(f"measure_{value}")
        if field == "sq_unit":                  # "cm" -> "kvadratcentimeter"
            return self.line(f"square_{value}")
        if field in ("colour", "other"):        # "red" -> "røde" (3 røde kugler)
            return self.line(f"colour_{value}")
        if field == "colour1":                  # "red" -> "rød" (en rød kugle)
            return self.line(f"colour1_{value}")
        if field == "event":                    # "even" -> "et lige tal"
            return self.line(f"event_{value}")
        if field == "a_shape":                  # "square" -> "et kvadrat"
            return self.line(f"a_shape_{value}")
        if field == "thing":                    # "t1" -> "æg" (in a recipe)
            return self.line(f"thing_{value}")
        if field == "nth":                      # "n5" -> "femte" (2 i femte)
            return self.line(f"nth_{value}")
        if field == "theme":                    # "fruit" -> "frugt" (yndlingsfrugt)
            return self.line(f"theme_{value}")
        if field == "kid":                      # "n3" -> "Emma"
            return self.line(f"name_{value}")
        if field == "frac":                      # "3/4" -> "tre fjerdedele"
            return self.fraction(value)
        if field in ("big", "small"):            # "cm" -> "centimeter"
            return self.line(f"measure_{value}")
        if field == "big1":                      # "m" -> "en meter"
            return self.line(f"measure_one_{value}")
        return None


def numbers_in(utterance: str, lang: str) -> list:
    """Every number said: "17, 35, 42", "sytten femogtredive toogfyrre".
    Commas or digits when the speech-to-text gives them; else one number a
    word, as Danish and English say most numbers up to a hundred."""
    import re
    from ovos_teacher_core.skill import default_parse
    text = (utterance or "").replace("−", "-")
    if "," in text:
        found = [default_parse(part, None, lang) for part in text.split(",")]
        return [n for n in found if n is not None]
    digits = re.findall(r"-?\d+(?:[.,]\d+)?", text)
    if digits:
        return [int(d) if d.lstrip("-").isdigit() else float(d.replace(",", ".")) for d in digits]
    found = [default_parse(word, None, lang) for word in text.split()]
    return [n for n in found if n is not None]


DECIMAL_WORDS = "komma|point|comma|punkt|coma|koma|virgola|virgule|vírgula|virgula"
DECIMAL_SAID = re.compile(rf"(\d+) (?:{DECIMAL_WORDS}) ((?:\d+ ?)+)")


def decimals_in(utterance: str, lang: str) -> str:
    """ "nul komma femogtyve" -> "0.25", "zero point two five" -> "0.25"."""
    text = _as_digits(utterance or "", lang)
    return DECIMAL_SAID.sub(lambda m: m.group(1) + "." + m.group(2).replace(" ", ""), text)


def parse_answer(utterance: str, problem, lang: str, phrases):
    """The answer in what was said. ``phrases(name)`` gives a vocab's phrases
    (choice_even.voc …) in the language."""
    import re
    from ovos_teacher_core.engine import CHOICE, ORDER
    from ovos_teacher_core.skill import default_parse
    if problem is not None and problem.question == "clock_reading":
        return clock_in(utterance, lang)
    if problem is not None and (problem.question in ("fraction_shape", "fraction_simplify", "fraction_add",
                                                     "fraction_sub", "fraction_add_related")
                                or problem.question.startswith("fraction_") and "/" in str(problem.answer)
                                or problem.question == "pct_to_frac"
                                or problem.question.startswith("probability_")):
        return fraction_in(utterance, lang, phrases)
    if problem is not None and problem.question == "ratio_simplify":    # "to til tre", "2:3"
        nums = [n for n in numbers_in(_as_digits(utterance or "", lang), lang) if isinstance(n, int)]
        return f"{nums[0]}:{nums[1]}" if len(nums) >= 2 else None
    if problem is not None and problem.kind == ORDER:
        nums = numbers_in(utterance, lang)
        return nums or None
    if problem is not None and problem.kind == CHOICE:
        text = f" {(utterance or '').lower()} "
        best, best_len = None, 0
        for choice in problem.choices:
            for phrase in phrases(f"choice_{choice}") or []:
                if re.search(rf"\b{re.escape(phrase.lower())}\b", text) and len(phrase) > best_len:
                    best, best_len = choice, len(phrase)
        return best
    if re.search(rf"\b({DECIMAL_WORDS})\b", (utterance or "").lower()):
        return default_parse(decimals_in(utterance, lang), problem, lang)
    return default_parse(utterance, problem, lang)


# ---- the time, said the way people say it --------------------------------

CLOCK_RULES = {
    # (pattern on the words with numbers as digits, (hour, minute) from the groups)
    "da": [
        (r"kvart over (\d+)", lambda g: (g[0], 15)),
        (r"kvart i (\d+)", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:minutter? )?i halv (\d+)", lambda g: (g[1] - 1, 30 - g[0])),
        (r"(\d+) (?:minutter? )?over halv (\d+)", lambda g: (g[1] - 1, 30 + g[0])),
        (r"halv (\d+)", lambda g: (g[0] - 1, 30)),
        (r"(\d+) (?:minutter? )?over (\d+)", lambda g: (g[1], g[0])),
        (r"(\d+) (?:minutter? )?i (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
    ],
    "de": [
        (r"viertel nach (\d+)", lambda g: (g[0], 15)),
        (r"viertel vor (\d+)", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:minuten? )?vor halb (\d+)", lambda g: (g[1] - 1, 30 - g[0])),
        (r"(\d+) (?:minuten? )?nach halb (\d+)", lambda g: (g[1] - 1, 30 + g[0])),
        (r"halb (\d+)", lambda g: (g[0] - 1, 30)),
        (r"(\d+) (?:minuten? )?nach (\d+)", lambda g: (g[1], g[0])),
        (r"(\d+) (?:minuten? )?vor (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"(\d+) uhr (\d+)", lambda g: (g[0], g[1])),
        (r"(\d+) uhr", lambda g: (g[0], 0)),
    ],
    "en": [
        (r"quarter past (\d+)", lambda g: (g[0], 15)),
        (r"quarter to (\d+)", lambda g: (g[0] - 1, 45)),
        (r"half past (\d+)", lambda g: (g[0], 30)),
        (r"(\d+) (?:minutes? )?past (\d+)", lambda g: (g[1], g[0])),
        (r"(\d+) (?:minutes? )?to (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"(\d+) o ?clock", lambda g: (g[0], 0)),
        (r"(\d+) oh (\d)", lambda g: (g[0], g[1])),
    ],
    "ca": [
        (r"(\d+) quarts? i (\d+) (?:minuts? )?de (\d+)", lambda g: (g[2] - 1, g[0] * 15 + g[1])),
        (r"(\d+) quarts? menys (\d+) (?:minuts? )?de (\d+)", lambda g: (g[2] - 1, g[0] * 15 - g[1])),
        (r"un quart i (\d+) (?:minuts? )?de (\d+)", lambda g: (g[1] - 1, 15 + g[0])),
        (r"un quart menys (\d+) (?:minuts? )?de (\d+)", lambda g: (g[1] - 1, 15 - g[0])),
        (r"(\d+) quarts? i (\d+) (?:minuts? )?duna", lambda g: (12, g[0] * 15 + g[1])),
        (r"(\d+) quarts? menys (\d+) (?:minuts? )?duna", lambda g: (12, g[0] * 15 - g[1])),
        (r"(\d+) quarts? i (\d+) (?:minuts? )?donze", lambda g: (10, g[0] * 15 + g[1])),
        (r"(\d+) quarts? menys (\d+) (?:minuts? )?donze", lambda g: (10, g[0] * 15 - g[1])),
        (r"(\d+) quarts? de (\d+)", lambda g: (g[1] - 1, g[0] * 15)),
        (r"un quart de (\d+)", lambda g: (g[0] - 1, 15)),
        (r"(\d+) quarts? duna", lambda g: (12, g[0] * 15)),
        (r"(\d+) quarts? donze", lambda g: (10, g[0] * 15)),
        (r"un quart duna", lambda g: (12, 15)),
        (r"un quart donze", lambda g: (10, 15)),
        (r"(\d+) i quart", lambda g: (g[0], 15)),
        (r"(\d+) i mitja", lambda g: (g[0], 30)),
        (r"(\d+) menys quart", lambda g: (g[0] - 1, 45)),
        (r"(\d+) menys (\d+)", lambda g: (g[0] - 1, 60 - g[1])),
        (r"(\d+) i (\d+)", lambda g: (g[0], g[1])),
        (r"(\d+) en punt", lambda g: (g[0], 0)),
        (r"una en punt", lambda g: (1, 0)),
    ],
    "es": [
        (r"(\d+) y cuarto", lambda g: (g[0], 15)),
        (r"(\d+) menos cuarto", lambda g: (g[0] - 1, 45)),
        (r"(\d+) y media", lambda g: (g[0], 30)),
        (r"(\d+) menos (\d+)(?: minutos?)?", lambda g: (g[0] - 1, 60 - g[1])),
        (r"(\d+) y (\d+)(?: minutos?)?", lambda g: (g[0], g[1])),
        (r"(\d+) en punto", lambda g: (g[0], 0)),
    ],
    "eu": [
        (r"(?:ordu )?(\d+)\w* eta laurden", lambda g: (g[0], 15)),
        (r"(?:ordu )?(\d+)\w* laurden gutxi", lambda g: (g[0] - 1, 45)),
        (r"(?:ordu )?(\d+)\w* eta erdi\w*", lambda g: (g[0], 30)),
        (r"(?:ordu )?(\d+)\w* (\d+) (?:minutu )?gutxi", lambda g: (g[0] - 1, 60 - g[1])),
        (r"(?:ordu )?(\d+)\w* eta (\d+)", lambda g: (g[0], g[1])),
        (r"(?:ordu )?(\d+)\w* puntuan", lambda g: (g[0], 0)),
        (r"(?:ordu )?(\d+)\w* (?:dira|da)\b", lambda g: (g[0], 0)),
        (r"^(?:ordu )?(\d+)\w*$", lambda g: (g[0], 0)),
    ],
    "fr": [
        (r"midi et quart", lambda g: (12, 15)),
        (r"midi et demie?", lambda g: (12, 30)),
        (r"midi moins (?:le )?quart", lambda g: (11, 45)),
        (r"minuit et quart", lambda g: (12, 15)),
        (r"minuit et demie?", lambda g: (12, 30)),
        (r"minuit moins (?:le )?quart", lambda g: (11, 45)),
        (r"(\d+) heures? et quart", lambda g: (g[0], 15)),
        (r"(\d+) heures? et demie?", lambda g: (g[0], 30)),
        (r"(\d+) heures? moins (?:le )?quart", lambda g: (g[0] - 1, 45)),
        (r"(\d+) heures? moins (\d+)", lambda g: (g[0] - 1, 60 - g[1])),
        (r"(\d+) heures? 0 (\d)", lambda g: (g[0], g[1])),
        (r"(\d+) heures? (\d+)", lambda g: (g[0], g[1])),
        (r"(\d+) et quart", lambda g: (g[0], 15)),
        (r"(\d+) et demie?", lambda g: (g[0], 30)),
        (r"(\d+) moins (?:le )?quart", lambda g: (g[0] - 1, 45)),
        (r"(\d+) heures?", lambda g: (g[0], 0)),
        (r"midi", lambda g: (12, 0)),
        (r"minuit", lambda g: (12, 0)),
    ],
    "gl": [
        (r"(?:(?:as|a) )?(\d+) e cuarto", lambda g: (g[0], 15)),
        (r"(?:(?:as|a) )?(\d+) menos cuarto", lambda g: (g[0] - 1, 45)),
        (r"(?:(?:as|a) )?(\d+) e media", lambda g: (g[0], 30)),
        (r"(?:(?:as|a) )?(\d+) menos (\d+)(?: minutos?)?", lambda g: (g[0] - 1, 60 - g[1])),
        (r"(?:(?:as|a) )?(\d+) e (\d+)(?: minutos?)?", lambda g: (g[0], g[1])),
        (r"(?:(?:as|a) )?(\d+) (?:horas? )?en punto", lambda g: (g[0], 0)),
        (r"(?:as|a) (\d+)", lambda g: (g[0], 0)),
    ],
    "it": [
        (r"(\d+) e tre quarti", lambda g: (g[0], 45)),
        (r"(\d+) meno (?:un|1) quarto", lambda g: (g[0] - 1, 45)),
        (r"(\d+) e (?:un|1) quarto", lambda g: (g[0], 15)),
        (r"(\d+) e (?:mezza|mezzo)", lambda g: (g[0], 30)),
        (r"(\d+) meno (\d+)(?: minuti?)?", lambda g: (g[0] - 1, 60 - g[1])),
        (r"(\d+) e (\d+)(?: minuti?)?", lambda g: (g[0], g[1])),
        (r"(\d+) in punto", lambda g: (g[0], 0)),
        (r"(?:le ore|ore) (\d+)", lambda g: (g[0], 0)),
    ],
    "nb": [
        (r"kvart over (\d+)", lambda g: (g[0], 15)),
        (r"kvart på (\d+)", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:minutt(?:er)? )?på halv (\d+)", lambda g: (g[1] - 1, 30 - g[0])),
        (r"(\d+) (?:minutt(?:er)? )?over halv (\d+)", lambda g: (g[1] - 1, 30 + g[0])),
        (r"halv (\d+)", lambda g: (g[0] - 1, 30)),
        (r"(\d+) (?:minutt(?:er)? )?over (\d+)", lambda g: (g[1], g[0])),
        (r"(\d+) (?:minutt(?:er)? )?på (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"(?:klokka|klokken|kl\.?) (?:er )?(\d+)[ .:](\d+)", lambda g: (g[0], g[1])),
        (r"(?:klokka|klokken|kl\.?) (?:er )?(\d+)", lambda g: (g[0], 0)),
    ],
    "nl": [
        (r"kwart over (\d+)", lambda g: (g[0], 15)),
        (r"kwart voor (\d+)", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:minuten? )?voor half (\d+)", lambda g: (g[1] - 1, 30 - g[0])),
        (r"(\d+) (?:minuten? )?over half (\d+)", lambda g: (g[1] - 1, 30 + g[0])),
        (r"half (\d+)", lambda g: (g[0] - 1, 30)),
        (r"(\d+) (?:minuten? )?over (\d+)", lambda g: (g[1], g[0])),
        (r"(\d+) (?:minuten? )?voor (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"(\d+) uur (\d+)", lambda g: (g[0], g[1])),
        (r"(\d+) uur", lambda g: (g[0], 0)),
    ],
    "pt-br": [
        (r"(\d+) e quinze", lambda g: (g[0], 15)),
        (r"(\d+) e meia", lambda g: (g[0], 30)),
        (r"(?:um )?quarto para as (\d+)", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:minutos? )?para as (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"(\d+) (?:minutos? )?para a (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"(\d+) (?:horas? )?e (\d+)(?: minutos?)?", lambda g: (g[0], g[1])),
        (r"(\d+) em ponto", lambda g: (g[0], 0)),
        (r"(\d+) horas?", lambda g: (g[0], 0)),
        (r"meio dia e meia", lambda g: (12, 30)),
        (r"meio dia", lambda g: (12, 0)),
    ],
    "pt-pt": [
        (r"meio[- ]dia e meia", lambda g: (12, 30)),
        (r"meio[- ]dia", lambda g: (12, 0)),
        (r"meia[- ]noite", lambda g: (12, 0)),
        (r"(?:um|1) quarto para (?:as |a )?(\d+)", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:horas? )?menos (?:um|1) quarto", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:horas? )?e (?:um|1) quarto", lambda g: (g[0], 15)),
        (r"(\d+) (?:horas? )?e meia", lambda g: (g[0], 30)),
        (r"(\d+) (?:minutos? )?para (?:as |a )?(\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"(\d+) (?:horas? )?menos (\d+)", lambda g: (g[0] - 1, 60 - g[1])),
        (r"(\d+) (?:horas? )?e (\d+)", lambda g: (g[0], g[1])),
        (r"(\d+) (?:horas? )?em ponto", lambda g: (g[0], 0)),
        (r"(\d+) horas?", lambda g: (g[0], 0)),
    ],
    "sv": [
        (r"kvart över (\d+)", lambda g: (g[0], 15)),
        (r"kvart i (\d+)", lambda g: (g[0] - 1, 45)),
        (r"(\d+) (?:minut(?:er)? )?i halv (\d+)", lambda g: (g[1] - 1, 30 - g[0])),
        (r"(\d+) (?:minut(?:er)? )?över halv (\d+)", lambda g: (g[1] - 1, 30 + g[0])),
        (r"halv (\d+)", lambda g: (g[0] - 1, 30)),
        (r"(\d+) (?:minut(?:er)? )?över (\d+)", lambda g: (g[1], g[0])),
        (r"(\d+) (?:minut(?:er)? )?i (\d+)", lambda g: (g[1] - 1, 60 - g[0])),
        (r"klockan (?:är )?(\d+) (\d+)", lambda g: (g[0], g[1])),
        (r"klockan (?:är )?(\d+)", lambda g: (g[0], 0)),
        (r"(\d+) prick", lambda g: (g[0], 0)),
    ],
}


def _as_digits(text: str, lang: str) -> str:
    """Every number word as digits: "kvart over tre" -> "kvart over 3"."""
    from ovos_teacher_core.skill import default_parse
    def as_digit(word):
        n = None if word.isdigit() or word in ".:/" else default_parse(word, None, lang)
        return str(int(n)) if isinstance(n, (int, float)) and float(n).is_integer() and n >= 0 else None
    words = []
    for word in re.findall(r"[\w'-]+|[.:/]", text.lower().replace("'", "")):
        whole = as_digit(word.strip("-")) if "-" in word else None   # French "dix-sept" is 17, not 10 7
        if whole is not None:
            words.append(whole)
            continue
        words += [as_digit(w) or w for w in word.split("-") if w]
    merged = []        # English "twenty four", Catalan "vint-i-cinc", Portuguese "vinte e cinco" -> 24, 25
    for w in words:
        tens = lambda t: t.isdigit() and int(t) in range(20, 100, 10)
        if lang.lower().startswith("fr") and w.isdigit() and 6 < int(w) < 10 and merged and merged[-1] == "10":  # "dix sept"
            merged[-1] = str(10 + int(w))
        elif w.isdigit() and 0 < int(w) < 10 and merged and tens(merged[-1]):
            merged[-1] = str(int(merged[-1]) + int(w))
        elif (w.isdigit() and 0 < int(w) < 10 and len(merged) > 1 and merged[-1] in ("i", "e", "y", "et")
                and tens(merged[-2])):
            merged[-2:] = [str(int(merged[-2]) + int(w))]
        else:
            merged.append(w)
    return " ".join(merged).replace(" . ", ".").replace(" : ", ":")


def clock_in(utterance: str, lang: str) -> Optional[str]:
    """The time said, as "h:mm" on a 12-hour clock: "kvart over tre",
    "halv fire" (3.30), "ti minutter i fem", "tre femten", "3.15",
    "quarter to five", "seven o'clock". None if no time was said."""
    said = utterance or ""
    if lang.lower().startswith("it"):     # "l'una" is "la una", not "luna"
        said = re.sub(r"\bl'", "la ", said, flags=re.I)
    text = _as_digits(said, lang)
    m = re.search(r"(\d{1,2})[.:](\d{2})", text)
    found = (int(m.group(1)), int(m.group(2))) if m else None
    if not found:
        rules = CLOCK_RULES.get(lang.lower()) or CLOCK_RULES.get(lang.split("-")[0].lower(), [])
        for pattern, make in rules:      # pt-PT and pt-BR say the time each their way
            m = re.search(rf"\b{pattern}\b", text)
            if m:
                found = make([int(x) for x in m.groups()])
                break
    if not found:
        nums = [int(x) for x in re.findall(r"\d+", text)]
        if len(nums) >= 2 and 0 < nums[-2] <= 24 and nums[-1] < 60:
            found = (nums[-2], nums[-1])            # "tre femten"
        elif len(nums) == 1 and 0 < nums[0] <= 24:
            found = (nums[0], 0)                     # "klokken er tre"
    if not found:
        return None
    h, mins = found
    if not 0 <= mins < 60:
        return None
    h = h % 12 or 12
    return f"{h}:{mins:02d}"


FRACTION_TEXT = re.compile(r"(\d+)\s*(?:/|ud af|out of|over)\s*(\d+)")


def fraction_in(utterance: str, lang: str, phrases) -> Optional[str]:
    """The fraction said, as "3/4": "tre fjerdedele", "en halv", "3/4",
    "three quarters", "tre ud af fire". ``phrases("frac_3_4")`` gives the
    ways of saying 3/4 in the language."""
    low = f" {(utterance or '').lower()} "
    best, best_len = None, 0
    for d in (2, 3, 4, 5, 6, 8, 10, 12):
        for n in range(1, d):
            for phrase in phrases(f"frac_{n}_{d}") or []:
                ph = phrase.lower().strip()
                if ph and re.search(rf"(?<!\w){re.escape(ph)}(?!\w)", low) and len(ph) > best_len:
                    best, best_len = f"{n}/{d}", len(ph)
    if best:
        return best
    m = FRACTION_TEXT.search(_as_digits(utterance or "", lang))
    if m:
        return f"{int(m.group(1))}/{int(m.group(2))}"
    over = phrases("frac_over") or []
    words = "|".join(re.escape(w.lower()) for w in over + ["over", "ud af", "out of"])
    m = re.search(rf"(\d+)\s+(?:{words})\s+(\d+)", _as_digits(utterance or "", lang))
    if m:                                          # "fem over nitten"
        return f"{int(m.group(1))}/{int(m.group(2))}"
    from .homework_read import read                # "ni tolvtedele", "seven twentieths"
    for tok in read(utterance or "", lang, phrases) or []:
        if isinstance(tok, tuple) and tok[0] == "frac":
            return f"{tok[1]}/{tok[2]}"
    whole = [t for t in read(utterance or "", lang, phrases) or [] if isinstance(t, int)]
    return str(whole[0]) if len(whole) == 1 else None     # "1": a whole one
