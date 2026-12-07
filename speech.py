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
            digits = " ".join(self.number(int(d)) for d in decimals)
            return f'{self.number(int(whole))} {self.line("word_comma")} {digits}'
        if not self.words:
            return str(n)
        if self.lang.lower().startswith("da") and n < 10 ** 9:
            return danish(n)
        return pronounce_number(n, self.lang)

    def clock(self, text: str) -> str:
        """14:35 -> "fjorten femogtredive", 9:00 -> "ni", 9:05 -> "ni nul fem"."""
        h, m = (int(x) for x in text.split(":"))
        if not m:
            return self.number(h) + self.line("clock_whole")   # dialog "{h} o'clock"; "{h}" in Danish
        zero = self.line("clock_zero") + " " if m < 10 else ""
        return f"{self.number(h)} {zero}{self.number(m)}"

    def expression(self, tokens) -> str:
        return " ".join(self.number(t) if isinstance(t, (int, float)) else
                        self.line(OPERATORS[t]) if t in OPERATORS else str(t) for t in tokens)

    def write(self, value, field: str) -> Optional[str]:
        """How a value is written on the board."""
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
        if isinstance(value, str) and field in ("kind", "answer"):
            return self.line(f"choice_{value}")
        if field == "frac":
            return value
        if field in CLOCK_FIELDS:                # 14:35 -> 14.35 in Danish
            return value.replace(":", self.line("sign_time"))
        if field == "kid":
            return self.line(f"name_{value}")
        if field in ("big", "small", "big1"):
            return self.line(f"symbol_{value}")
        return None

    def say(self, value, field: str) -> Optional[str]:
        if isinstance(value, bool):
            return None
        if field == "to":                       # round to the nearest "ten", "hundred"
            return self.line(f"unit_{value}")
        if isinstance(value, (int, float)):
            return self.number(value)
        if isinstance(value, list):
            if value and all(isinstance(v, int) or v is None for v in value):
                # a count, or a pattern with a gap: "five, ten, what, twenty"
                return ", ".join(self.line("word_blank") if v is None else self.number(v) for v in value)
            return self.expression(value)
        if isinstance(value, str) and field in ("kind", "answer"):
            return self.line(f"choice_{value}")
        if field in ("place", "next_place"):
            return self.line(f"place_{value}")
        if field in CLOCK_FIELDS and isinstance(value, str):
            return self.clock(value)
        if field == "kid":                      # "n3" -> "Emma"
            return self.line(f"name_{value}")
        if field == "frac":                      # "3/4" -> "tre fjerdedele"
            return self.line("frac_" + value.replace("/", "_"))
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


def parse_answer(utterance: str, problem, lang: str, phrases):
    """The answer in what was said. ``phrases(name)`` gives a vocab's phrases
    (choice_even.voc …) in the language."""
    import re
    from ovos_teacher_core.engine import CHOICE, ORDER
    from ovos_teacher_core.skill import default_parse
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
    return default_parse(utterance, problem, lang)
