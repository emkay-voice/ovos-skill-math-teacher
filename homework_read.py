"""Reading the problem a learner brings: "3x plus 5 er lig med 20",
"to tredjedele plus en sjettedel", "3,5 + 1,25", "(4 + 6) × 3", "2/3 af 12".

``read(text, lang, phrases)`` gives the problem as tokens – numbers (int or
float), fractions as ("frac", n, d), "x", the operators "+", "-", "×", "÷",
"=", "(", ")", "of" – or None. Words that aren't maths are left out, so
"hvordan regner man 3 plus 4 gange 2" reads as 3 + 4 × 2.

The words for the operators come from the teacher's vocab (op_plus.voc,
op_equals.voc, op_x.voc, den_3.voc …), so every language reads its own way.
"""
import re
from typing import Callable, List, Optional

from .speech import DECIMAL_SAID, _as_digits

OPS = {"plus": "+", "minus": "-", "times": "×", "divide": "÷", "equals": "=", "x": "x",
       "open": "(", "close": ")", "of": "of"}
DENS = list(range(2, 13)) + [15, 16, 20, 24, 25, 50, 100]


def _placeholder(name):
    # no digits in it: the number words are turned into digits after this
    name = re.sub(r"\d+", lambda m: "z" * int(m.group(0)), name)
    return f" qq{name}qq "


def _swap_phrases(text: str, names: List[str], phrases: Callable[[str], List[str]]) -> str:
    """Each phrase of each vocab replaced by a placeholder word – longest first,
    so "er lig med" goes before "lig med"."""
    found = []
    for name in names:
        for phrase in phrases(name) or []:
            if phrase.strip():
                found.append((phrase.lower().strip(), name))
    for phrase, name in sorted(found, key=lambda p: -len(p[0])):
        text = re.sub(rf"(?<![\w]){re.escape(phrase)}(?![\w])", _placeholder(name), text)
    return text


def read(text: str, lang: str, phrases: Callable[[str], List[str]]) -> Optional[list]:
    t = f" {(text or '').lower()} "
    t = t.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace("÷", " qqop_divideqq ")
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)                      # 3,5 -> 3.5
    t = re.sub(r"(\d)\s*x\b", r"\1 qqop_xqq ", t)              # 3x -> 3 x
    t = re.sub(r"(?<=\d):(?=\s*\d)", " qqop_divideqq ", t)     # Danish 84 : 4
    t = _swap_phrases(t, [f"den_{d}" for d in DENS], phrases)
    t = _swap_phrases(t, [f"op_{name}" for name in OPS], phrases)
    for sym, name in (("+", "plus"), ("*", "times"), ("=", "equals"), ("(", "open"), (")", "close")):
        t = t.replace(sym, _placeholder(f"op_{name}"))
    t = re.sub(r"(?<![\d.])-(?=\s*[\d(x])", _placeholder("op_minus"), t)
    t = t.replace("-", " ")
    t = _as_digits(t, lang)
    t = DECIMAL_SAID.sub(lambda m: m.group(1) + "." + m.group(2).replace(" ", ""), t)
    raw = re.findall(r"\d+(?:\.\d+)?|qq[a-z_]+qq|/", t)
    tokens = []
    for r in raw:
        if r == "/":
            tokens.append("/")
        elif r.startswith("qq"):
            name = r[2:-2]
            if name.startswith("op_"):
                tokens.append(OPS[name[3:]])
            elif name.startswith("den_"):
                tokens.append(("den", len(name[4:])))
        else:
            tokens.append(float(r) if "." in r else int(r))
    out = []
    for tok in tokens:                                      # 3 / 4 and "tre fjerdedele": fractions
        if isinstance(tok, tuple) and tok[0] == "den":
            if out and isinstance(out[-1], int):
                out[-1] = ("frac", out[-1], tok[1])
            else:
                out.append(("frac", 1, tok[1]))             # "en halv" without the "en"
            continue
        if len(out) >= 2 and out[-1] == "/" and isinstance(out[-2], int) and isinstance(tok, int):
            out.pop()
            out[-1] = ("frac", out[-1], tok)
            continue
        out.append(tok)
    out = [t for t in out if t != "/"]
    # the minus that makes a number negative: at the start, or after an operator or a bracket
    final = []
    for tok in out:
        if final and final[-1] == "-" and isinstance(tok, (int, float)) and \
                (len(final) == 1 or final[-2] in ("+", "-", "×", "÷", "=", "(")):
            final[-1] = -tok
            continue
        final.append(tok)
    # keep from the first maths to the last
    is_maths = lambda x: not isinstance(x, str) or x in ("x", "(", ")")
    idx = [i for i, x in enumerate(final) if is_maths(x)]
    if not idx:
        return None
    return final[idx[0]:idx[-1] + 1]


def linear(tokens) -> Optional[tuple]:
    """(a, b, c, d) for a·x + b = c·x + d, or None."""
    if tokens.count("=") != 1 or "x" not in tokens:
        return None
    i = tokens.index("=")

    def side(part):
        coef, const, sign = 0, 0, 1
        k = 0
        if not part:
            return None
        while k < len(part):
            tok = part[k]
            if tok in ("+", "-"):
                sign = 1 if tok == "+" else -1
                k += 1
                continue
            if isinstance(tok, int):
                if k + 1 < len(part) and part[k + 1] == "x":
                    coef += sign * tok
                    k += 2
                elif k + 2 < len(part) and part[k + 1] == "×" and part[k + 2] == "x":
                    coef += sign * tok
                    k += 3
                else:
                    const += sign * tok
                    k += 1
            elif tok == "x":
                coef += sign
                k += 1
            else:
                return None
            sign = 1
        return coef, const

    left, right = side(tokens[:i]), side(tokens[i + 1:])
    if left is None or right is None:
        return None
    return left[0], left[1], right[0], right[1]
