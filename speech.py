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
"""
from typing import Callable, Optional

from ovos_number_parser import pronounce_number

OPERATORS = {"+": "word_plus", "-": "word_minus", "=": "word_equals",
             "×": "word_times", "÷": "word_divided_by", "x": "word_x"}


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
        return pronounce_number(n, self.lang)

    def expression(self, tokens) -> str:
        return " ".join(self.number(t) if isinstance(t, (int, float)) else
                        self.line(OPERATORS[t]) if t in OPERATORS else str(t) for t in tokens)

    def say(self, value, field: str) -> Optional[str]:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return self.number(value)
        if isinstance(value, list):
            if value and all(isinstance(v, int) for v in value):
                return ", ".join(self.number(v) for v in value)
            return self.expression(value)
        if field == "place":
            return self.line(f"place_{value}")
        return None
