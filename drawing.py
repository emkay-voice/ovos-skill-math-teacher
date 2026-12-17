"""Drawing the working the way it is written by hand.

A sum is first written on a line – 857 + 604 = ? – and then set out in
columns, as in an exercise book: the numbers under each other, lined up on
the right, a line under them, the answer written one digit at a time from
the ones, and the carry written small above the next column. The column
being worked on is lit up.

The engine's ``drawing`` says what to set out (``{"kind": "columns", "sign":
"+", "rows": [857, 604], "result": 1461, "states": [...]}``) and, for each
worked step, how far the working has come: how many digits of the answer are
written, which columns have a carry above them, and the column in focus.
The board from ovos-teacher-core says which step is being said.
"""
import math
import re
from html import escape
from textwrap import wrap

from ovos_teacher_core import board as plain

PLACES = ["ones", "tens", "hundreds", "thousands", "ten_thousands", "hundred_thousands"]

FONT = 'font-family="DejaVu Sans Mono, Menlo, Consolas, monospace"'
TEXT_FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
FOCUS = "#1f2b3a"


def set_out(board: dict) -> bool:
    """Is it time to set the problem out? Not while it is first read out."""
    d = board.get("drawing") or {}
    if d.get("kind") in ("places", "clock", "clock1", "numberline", "fraction_shape", "angle", "bar_chart", "rect", "bag", "dice", "shape", "box", "calendar", "symmetry", "pie", "array", "scale", "count", "venn"):
        return True       # a number with its places, a clock, a number line: shown from the start
    return d.get("kind") in ("columns", "division", "mul2") and (
        board.get("step", -1) >= 0 or board.get("ask_step") is not None or board.get("solving"))


def state(board: dict) -> dict:
    """How far the working has come, for the line being said now."""
    states = board["drawing"]["states"]
    empty = {"done": 0, "carries": [], "focus": None}
    ask = board.get("ask_step")
    if ask is not None:
        before = states[ask - 1] if ask > 0 else empty
        return {**before, "focus": states[ask]["focus"]}
    step = board.get("step", -1)
    if step >= len(states):
        return {**states[-1], "focus": None}
    return states[step] if step >= 0 else empty


def _labels(out, labels, x_of, ncols, y):
    """The places' names, small, over the columns: E T H (ones, tens, hundreds)."""
    for col in range(ncols):
        text = (labels or {}).get(PLACES[col]) if col < len(PLACES) else None
        if text:
            out.append(f'<text x="{x_of(col)}" y="{y}" {TEXT_FONT} font-size="24" fill="{plain.DIM}" '
                       f'text-anchor="middle">{escape(text)}</text>')


def _current(out, board, title, y, width):
    current = board.get("current")
    if current is None:
        current = (board.get("lines") or [""])[-1]
    if current and current != title:
        colour = plain.AMBER if board.get("asking") else plain.ACCENT
        for part in wrap(current, 44)[:2]:
            out.append(f'<text x="{width / 2}" y="{y}" {TEXT_FONT} font-size="32" fill="{colour}" '
                       f'text-anchor="middle">{escape(part)}</text>')
            y += 40


def places_svg(board: dict, labels: dict = None, width: int = 960, height: int = 600) -> str:
    """A number with its places named over it, the place asked about lit up.
    Building a number from its parts, the digits are written one by one."""
    d = board["drawing"]
    states = d["states"]
    step = board.get("step", -1)
    ask = board.get("ask_step")
    if ask is not None:
        st = {**(states[ask - 1] if ask > 0 else {"filled": []}), "focus": states[ask]["focus"]}
    elif step >= len(states):
        st = {**states[-1], "focus": None}
    elif step >= 0:
        st = states[step]
    else:
        st = {"focus": None, "filled": [] if d.get("build") else None}
    digits = str(d["number"])
    n = len(digits)
    filled = st.get("filled")
    if d.get("build") and step >= len(states) - 1:
        filled = None                                # built: the whole number
    cell, size = 96, 92
    right = width / 2 + n * cell / 2
    x_of = lambda col: right - cell * (col + 0.5)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    title = board.get("title") or ""
    out.append(f'<text x="{width / 2}" y="76" {TEXT_FONT} font-size="40" fill="{plain.DIM}" '
               f'text-anchor="middle">{escape(title)}</text>')
    top, y_num = 150, 300
    if st.get("focus") is not None:
        x = x_of(st["focus"])
        out.append(f'<rect x="{x - cell / 2 + 6}" y="{top}" width="{cell - 12}" height="{y_num - top + 40}" '
                   f'rx="18" fill="{FOCUS}" stroke="{plain.ACCENT}" stroke-width="3"/>')
    _labels(out, labels, x_of, n, top + 50)
    for col, ch in enumerate(reversed(digits)):
        shown = filled is None or col in filled
        colour = plain.ACCENT if col == st.get("focus") else plain.TEXT
        out.append(f'<text x="{x_of(col)}" y="{y_num}" {FONT} font-size="{size}" fill="{colour}" '
                   f'text-anchor="middle">{ch if shown else "_"}</text>')
    _current(out, board, title, y_num + 110, width)
    out.append("</svg>")
    return "".join(out)


def columns_svg(board: dict, labels: dict = None, width: int = 960, height: int = 600) -> str:
    d = board["drawing"]
    st = state(board)
    result = str(d["result"])
    rows = [str(r) for r in d["rows"]]
    ncols = max(len(result), *(len(r) for r in rows))
    cell, size = 76, 70
    right = width / 2 + (ncols + 1) * cell / 2          # the ones column's right edge
    x_of = lambda col: right - cell * (col + 0.5)        # the centre of column col (0 = ones)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    # first the problem on its line, small at the top
    title = board.get("title") or ""
    out.append(f'<text x="{width / 2}" y="76" {TEXT_FONT} font-size="40" fill="{plain.DIM}" '
               f'text-anchor="middle">{escape(title)}</text>')

    top = 120                                            # the carry row
    y_carry, y_rows = top + 34, [top + 40 + size * (i + 1) * 1.05 for i in range(len(rows))]
    y_line = y_rows[-1] + 22
    y_result = y_line + size * 1.1
    if st.get("focus") is not None:
        x = x_of(st["focus"])
        out.append(f'<rect x="{x - cell / 2 + 4}" y="{top}" width="{cell - 8}" height="{y_result - top + 18}" '
                   f'rx="16" fill="{FOCUS}" stroke="{plain.ACCENT}" stroke-width="3"/>')
    _labels(out, labels, x_of, ncols, top - 4)
    for col in st.get("carries", []):                    # the carry, small, above its column
        digit = (st.get("carry_digits") or {}).get(str(col), 1)   # times can carry more than 1
        out.append(f'<text x="{x_of(col)}" y="{y_carry}" {FONT} font-size="38" fill="{plain.AMBER}" '
                   f'text-anchor="middle">{digit}</text>')
    for r, y in zip(rows, y_rows):
        for col, ch in enumerate(reversed(r)):
            out.append(f'<text x="{x_of(col)}" y="{y}" {FONT} font-size="{size}" fill="{plain.TEXT}" '
                       f'text-anchor="middle">{ch}</text>')
    # borrowing (minus): the lending digit crossed out with one less above it,
    # and a small 1 in front of the digit that borrowed
    y_top = y_rows[0]
    for col, new_digit in (st.get("tops") or {}).items():
        col = int(col)
        x = x_of(col)
        out.append(f'<line x1="{x - cell * 0.28}" y1="{y_top - size * 0.15}" x2="{x + cell * 0.28}" '
                   f'y2="{y_top - size * 0.55}" stroke="{plain.AMBER}" stroke-width="5" stroke-linecap="round"/>')
        out.append(f'<text x="{x}" y="{y_carry}" {FONT} font-size="38" fill="{plain.AMBER}" '
                   f'text-anchor="middle">{new_digit}</text>')
    for col in st.get("tens_added") or []:
        out.append(f'<text x="{x_of(col) - cell * 0.42}" y="{y_top - size * 0.45}" {FONT} font-size="30" '
                   f'fill="{plain.AMBER}" text-anchor="middle">1</text>')
    out.append(f'<text x="{x_of(ncols)}" y="{y_rows[-1]}" {FONT} font-size="{size}" fill="{plain.TEXT}" '
               f'text-anchor="middle">{escape(d.get("sign", "+"))}</text>')
    out.append(f'<line x1="{x_of(ncols) - cell / 2}" y1="{y_line}" x2="{right}" y2="{y_line}" '
               f'stroke="{plain.TEXT}" stroke-width="5" stroke-linecap="round"/>')
    for col, ch in enumerate(reversed(result)):
        if col < st.get("done", 0):
            out.append(f'<text x="{x_of(col)}" y="{y_result}" {FONT} font-size="{size}" font-weight="bold" '
                       f'fill="{plain.ACCENT}" text-anchor="middle">{ch}</text>')

    # what is being said right now, written under it (not when it is the
    # problem itself, which is already on its line at the top)
    _current(out, board, title, y_result + 64, width)
    out.append("</svg>")
    return "".join(out)


# ---- fractions written as on paper: 3 over a line over 4 ----------------

FRACTION = re.compile(r"(?<![\d/.,])(\d+)/(\d+)(?![\d/])")


def _width(text: str, size: float) -> float:
    """About how wide text is in DejaVu Sans / Arial – only used to centre a
    line and to place a fraction; the text itself is anchored to the
    fractions, so a small error never makes them overlap."""
    w = 0.0
    for ch in text:
        w += 0.64 if ch.isdigit() else 0.32 if ch == " " else 0.7 if ch.isupper() else 0.58
    return w * size


def _fraction_size(size: float) -> float:
    return size * (0.72 if size > 50 else 0.86)     # small lines need bigger digits to read


def _fraction_width(num: str, den: str, size: float) -> float:
    return max(len(num), len(den)) * 0.62 * _fraction_size(size) + size * 0.36


def math_text(out: list, text: str, x: float, y: float, size: float, colour: str,
              anchor: str = "start", bold: bool = False) -> None:
    """A line of text with every fraction in it written stacked."""
    weight = ' font-weight="bold"' if bold else ""
    parts = FRACTION.split(text)
    if len(parts) == 1:
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" {TEXT_FONT} font-size="{size:.0f}"{weight} fill="{colour}" '
                   f'text-anchor="{anchor}">{escape(text)}</text>')
        return
    segs = []                                  # ("t", text) and ("f", num, den)
    for i in range(0, len(parts), 3):
        if parts[i]:
            segs.append(("t", parts[i]))
        if i + 2 < len(parts):
            segs.append(("f", parts[i + 1], parts[i + 2]))
    widths = [_width(s[1], size) if s[0] == "t" else _fraction_width(s[1], s[2], size) for s in segs]
    total = sum(widths)
    cursor = x - total / 2 if anchor == "middle" else x - total if anchor == "end" else x
    fs = _fraction_size(size)
    bar = y - size * 0.32                      # the fraction line sits where a minus would
    for i, (seg, w) in enumerate(zip(segs, widths)):
        if seg[0] == "f":
            cx = cursor + w / 2
            half = (w - size * 0.2) / 2
            out.append(f'<text x="{cx:.0f}" y="{bar - fs * 0.16:.0f}" {FONT} font-size="{fs:.0f}"{weight} '
                       f'fill="{colour}" text-anchor="middle">{seg[1]}</text>')
            out.append(f'<line x1="{cx - half:.0f}" y1="{bar:.0f}" x2="{cx + half:.0f}" y2="{bar:.0f}" '
                       f'stroke="{colour}" stroke-width="{max(2, size / 14):.0f}" stroke-linecap="round"/>')
            out.append(f'<text x="{cx:.0f}" y="{bar + fs * 0.86:.0f}" {FONT} font-size="{fs:.0f}"{weight} '
                       f'fill="{colour}" text-anchor="middle">{seg[2]}</text>')
        else:
            # text before the first fraction ends where it begins; the rest start after one
            first = i == 0
            tx, ta = (cursor + w, "end") if first else (cursor, "start")
            out.append(f'<text x="{tx:.0f}" y="{y:.0f}" {TEXT_FONT} font-size="{size:.0f}"{weight} '
                       f'fill="{colour}" text-anchor="{ta}" xml:space="preserve">{escape(seg[1])}</text>')
        cursor += w


def plain_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """The plain board from ovos-teacher-core, with fractions written stacked."""
    texts = [board.get("title") or "", *(board.get("lines") or [])]
    if not any(FRACTION.search(t) for t in texts):
        return plain.svg(board, width, height)
    pad, title_size, size = 40, 72, 34
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    y = pad + title_size + 10
    title = board.get("title")
    if title:
        # as big as fits the room it has, never past it
        tsize = max(28, min(title_size, int((width - 2 * pad - 20) / (0.62 * len(title)))))
        if FRACTION.search(title):
            y += int(tsize * 0.25)
        math_text(out, title, width / 2, y, tsize, plain.TEXT, "middle", bold=True)
        y += 30 + (int(tsize * 0.35) if FRACTION.search(title) else 0)
        out.append(f'<line x1="{pad + 20}" y1="{y}" x2="{width - pad - 20}" y2="{y}" stroke="{plain.LINE}" stroke-width="3"/>')
    y += 20
    lines = board.get("lines") or []
    chars = int((width - 2 * pad - 40) / (size * 0.56))
    rows = []
    for i, line in enumerate(lines):
        for part in wrap(line, chars) or [""]:
            rows.append((part, i == len(lines) - 1))
    step = lambda t: int(size * (2.1 if FRACTION.search(t) else 1.45))
    while rows and y + sum(step(t) for t, _ in rows) > height - pad:
        rows.pop(0)
    for text, newest in rows:
        y += step(text)
        colour = (plain.AMBER if board.get("asking") else plain.ACCENT) if newest else plain.DIM
        math_text(out, text, pad + 20, y - (int(size * 0.3) if FRACTION.search(text) else 0), size, colour,
                  bold=newest)
    out.append("</svg>")
    return "".join(out)


TIMES = re.compile(r"(\d{1,2}[.:]\d\d)\s*→\s*(\d{1,2}[.:]\d\d)")


# ---- a clock face: numbers, quarters, five minutes and minutes -----------

def _hand(cx, cy, angle, length, width, colour):
    a = math.radians(angle - 90)
    return (f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + length * math.cos(a):.1f}" '
            f'y2="{cy + length * math.sin(a):.1f}" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>')


def clock_face(out: list, cx: float, cy: float, r: float, time: str, arc=None,
               hand: str = None, fives: bool = False) -> None:
    """A classic clock showing ``time`` ("14:35"). ``arc`` = (from, to) in
    minutes lights up the part of the face the minute hand sweeps; ``hand``
    ("hour" or "minute") lights that hand up; ``fives`` writes the minutes
    (5, 10 … 55) small outside the face."""
    h, m = (int(v) for v in time.split(":"))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f7f4ec" stroke="{plain.LINE}" stroke-width="6"/>')
    if arc:
        a0, a1 = arc
        if a1 - a0 >= 60:
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.9:.1f}" fill="{plain.ACCENT}" fill-opacity="0.3"/>')
        elif a1 > a0:
            p = lambda mins: (cx + r * 0.9 * math.cos(math.radians(mins * 6 - 90)),
                              cy + r * 0.9 * math.sin(math.radians(mins * 6 - 90)))
            (x0, y0), (x1, y1) = p(a0), p(a1)
            big = 1 if a1 - a0 > 30 else 0
            out.append(f'<path d="M {cx} {cy} L {x0:.1f} {y0:.1f} A {r * 0.9:.1f} {r * 0.9:.1f} 0 {big} 1 '
                       f'{x1:.1f} {y1:.1f} Z" fill="{plain.ACCENT}" fill-opacity="0.35"/>')
    for i in range(60):                        # minutes, five minutes, quarters
        a = math.radians(i * 6 - 90)
        quarter, five = i % 15 == 0, i % 5 == 0
        inner = r * (0.8 if quarter else 0.86 if five else 0.92)
        width = 6 if quarter else 4 if five else 2
        out.append(f'<line x1="{cx + inner * math.cos(a):.1f}" y1="{cy + inner * math.sin(a):.1f}" '
                   f'x2="{cx + r * 0.97 * math.cos(a):.1f}" y2="{cy + r * 0.97 * math.sin(a):.1f}" '
                   f'stroke="#1b2430" stroke-width="{width}" stroke-linecap="round"/>')
    for n in range(1, 13):
        a = math.radians(n * 30 - 90)
        size = r * (0.2 if n % 3 == 0 else 0.16)
        weight = ' font-weight="bold"' if n % 3 == 0 else ""
        out.append(f'<text x="{cx + r * 0.66 * math.cos(a):.1f}" y="{cy + r * 0.66 * math.sin(a) + size * 0.36:.1f}" '
                   f'{TEXT_FONT} font-size="{size:.0f}"{weight} fill="#1b2430" text-anchor="middle">{n}</text>')
    if fives:
        for i in range(12):
            a = math.radians(i * 30 - 90)
            size = r * 0.11
            out.append(f'<text x="{cx + r * 1.13 * math.cos(a):.1f}" y="{cy + r * 1.13 * math.sin(a) + size * 0.36:.1f}" '
                       f'{FONT} font-size="{size:.0f}" fill="{plain.ACCENT}" text-anchor="middle">{i * 5:02d}</text>')
    out.append(_hand(cx, cy, (h % 12 + m / 60) * 30, r * 0.48, 12 if hand == "hour" else 10,
                     plain.AMBER if hand == "hour" else "#1b2430"))
    out.append(_hand(cx, cy, m * 6, r * 0.78, 8 if hand == "minute" else 6,
                     plain.ACCENT if hand == "minute" else "#1b2430"))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.05:.1f}" fill="{plain.AMBER}"/>')


def clock_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """The two times as clock faces, with what is being said under them. The
    minutes being counted light up."""
    d = board["drawing"]
    states = d.get("states") or []
    ask, step = board.get("ask_step"), board.get("step", -1)
    idx = ask if ask is not None else step
    st = states[idx] if 0 <= idx < len(states) else {}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    title = board.get("title") or ""
    shown = [d["start"], d["end"]]
    for line in [title, *(board.get("lines") or [])]:   # the times as this language writes them: 14.35
        m = TIMES.search(line)
        if m:
            shown = [m.group(1), m.group(2)]
            break
    r, cy = 170, 220
    for i, (time, cx) in enumerate(((d["start"], width * 0.28), (d["end"], width * 0.72))):
        arc = st.get("arc") if st.get("clock") == i else None
        clock_face(out, cx, cy, r, time, arc)
        out.append(f'<text x="{cx}" y="{cy + r + 56}" {FONT} font-size="48" font-weight="bold" fill="{plain.TEXT}" '
                   f'text-anchor="middle">{escape(shown[i])}</text>')
    out.append(f'<text x="{width / 2}" y="{cy + 16}" {TEXT_FONT} font-size="56" fill="{plain.ACCENT}" '
               f'text-anchor="middle">→</text>')
    _current(out, board, title, cy + r + 112, width)
    out.append("</svg>")
    return "".join(out)


def clock1_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """One big clock face to read, with what is being said beside it. The
    hand being talked about lights up; for the minutes, 5, 10 … 55 are
    written round the face."""
    d = board["drawing"]
    states = d.get("states") or []
    ask, step = board.get("ask_step"), board.get("step", -1)
    idx = ask if ask is not None else step
    st = states[idx] if 0 <= idx < len(states) else {}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    clock_face(out, 300, 300, 205, d["time"], hand=st.get("hand"), fives=bool(st.get("fives")))
    title = board.get("title") or ""
    out.append(f'<text x="{(560 + width - 40) / 2}" y="120" {TEXT_FONT} font-size="38" font-weight="bold" '
               f'fill="{plain.TEXT}" text-anchor="middle">{escape(title)}</text>')
    lines = board.get("lines") or []
    current = board.get("current")
    shown = [l for l in lines if l != title][-4:]
    y = 220
    for line in shown:
        newest = line == (current or (lines[-1] if lines else None))
        colour = (plain.AMBER if board.get("asking") else plain.ACCENT) if newest else plain.DIM
        for part in wrap(line, 18):
            out.append(f'<text x="580" y="{y}" {TEXT_FONT} font-size="32"{' font-weight="bold"' if newest else ''} '
                       f'fill="{colour}">{escape(part)}</text>')
            y += 42
        y += 12
    out.append("</svg>")
    return "".join(out)


def fraction_shape_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """A circle or a bar cut into equal parts, some coloured, and the fraction
    beside it written as on paper – the parts under the line as soon as they
    are counted, the coloured ones over it."""
    d = board["drawing"]
    n, k = d["n"], d["k"]
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask - 1 if ask is not None else at              # while asking, not yet what is asked
    show = states[idx].get("show") if 0 <= idx < len(states) else ("both" if idx >= len(states) else None)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    fill = lambda i: plain.AMBER if i < k else "#f7f4ec"
    if d.get("shape") == "circle":
        cx, cy, r = 300, 290, 200
        for i in range(n):
            a0, a1 = math.radians(i * 360 / n - 90), math.radians((i + 1) * 360 / n - 90)
            big = 1 if 360 / n > 180 else 0
            out.append(f'<path d="M {cx} {cy} L {cx + r * math.cos(a0):.1f} {cy + r * math.sin(a0):.1f} '
                       f'A {r} {r} 0 {big} 1 {cx + r * math.cos(a1):.1f} {cy + r * math.sin(a1):.1f} Z" '
                       f'fill="{fill(i)}" stroke="#1b2430" stroke-width="5" stroke-linejoin="round"/>')
    else:
        x0, y0, w, h = 60, 200, 480, 180
        for i in range(n):
            out.append(f'<rect x="{x0 + i * w / n:.1f}" y="{y0}" width="{w / n:.1f}" height="{h}" '
                       f'fill="{fill(i)}" stroke="#1b2430" stroke-width="5"/>')
    # the fraction, built as it is worked out
    fx, bar_y, fs = 740, 250, 110
    num = str(k) if show == "both" else "?"
    den = str(n) if show in ("den", "both") else "?"
    out.append(f'<text x="{fx}" y="{bar_y - 22}" {FONT} font-size="{fs}" font-weight="bold" '
               f'fill="{plain.AMBER if num != "?" else plain.DIM}" text-anchor="middle">{num}</text>')
    out.append(f'<line x1="{fx - 90}" y1="{bar_y}" x2="{fx + 90}" y2="{bar_y}" stroke="{plain.TEXT}" '
               f'stroke-width="8" stroke-linecap="round"/>')
    out.append(f'<text x="{fx}" y="{bar_y + fs * 0.92:.0f}" {FONT} font-size="{fs}" font-weight="bold" '
               f'fill="{plain.TEXT if den != "?" else plain.DIM}" text-anchor="middle">{den}</text>')
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    colour = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 470
    for part in wrap(current or "", 24)[:3]:
        out.append(f'<text x="{fx}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{colour}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 40
    out.append("</svg>")
    return "".join(out)


def _wedge(out, cx, cy, t0, t1, r, fill):
    """A filled arc at the corner from t0 to t1 degrees (counted the maths way, anticlockwise)."""
    big = 1 if (t1 - t0) > 180 else 0
    x0, y0 = cx + r * math.cos(math.radians(t0)), cy - r * math.sin(math.radians(t0))
    x1, y1 = cx + r * math.cos(math.radians(t1)), cy - r * math.sin(math.radians(t1))
    out.append(f'<path d="M {cx:.1f} {cy:.1f} L {x0:.1f} {y0:.1f} A {r} {r} 0 {big} 0 {x1:.1f} {y1:.1f} Z" '
               f'fill="{fill}" fill-opacity="0.35" stroke="{fill}" stroke-width="4"/>')


def _corner(out, cx, cy, t0, size=34):
    """The little square that marks a right angle."""
    c, s = math.cos(math.radians(t0)), -math.sin(math.radians(t0))
    c2, s2 = math.cos(math.radians(t0 + 90)), -math.sin(math.radians(t0 + 90))
    p1 = (cx + size * c, cy + size * s)
    p2 = (cx + size * (c + c2), cy + size * (s + s2))
    p3 = (cx + size * c2, cy + size * s2)
    out.append(f'<path d="M {p1[0]:.1f} {p1[1]:.1f} L {p2[0]:.1f} {p2[1]:.1f} L {p3[0]:.1f} {p3[1]:.1f}" '
               f'fill="none" stroke="{plain.TEXT}" stroke-width="4"/>')


def _ray(out, cx, cy, t, length):
    out.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + length * math.cos(math.radians(t)):.1f}" '
               f'y2="{cy - length * math.sin(math.radians(t)):.1f}" stroke="{plain.TEXT}" stroke-width="7" '
               f'stroke-linecap="round"/>')


def _label(out, cx, cy, t, r, text, colour):
    x, y = cx + r * math.cos(math.radians(t)), cy - r * math.sin(math.radians(t))
    out.append(f'<text x="{x:.1f}" y="{y + 14:.1f}" {FONT} font-size="40" font-weight="bold" fill="{colour}" '
               f'text-anchor="middle">{escape(text)}</text>')


def angle_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """Angles drawn as on paper: the arms, an arc in each angle with its
    degrees, the little square in a right angle, and a ? in the missing one
    until it is worked out."""
    d = board["drawing"]
    angles, unknown, shape = d["angles"], d.get("unknown"), d.get("shape", "one")
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask - 1 if ask is not None else at
    reveal = states[idx].get("reveal") if 0 <= idx < len(states) else idx >= len(states)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    colours = [plain.ACCENT, "#7fb3d5", plain.AMBER]

    def text(i):
        if i == unknown and not reveal:
            return "?"
        return f"{angles[i]}°"

    def colour(i):
        return plain.AMBER if i == unknown else plain.TEXT

    if shape == "triangle":
        a, b, c = angles
        side = math.sin(math.radians(b)) / math.sin(math.radians(a + b))
        pts = [(0.0, 0.0), (1.0, 0.0), (side * math.cos(math.radians(a)), side * math.sin(math.radians(a)))]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        scale = min(520 / (max(xs) - min(xs)), 420 / (max(ys) - min(ys)))
        ox = 340 - scale * (max(xs) + min(xs)) / 2
        (ax, ay), (bx, by), (cx_, cy_) = [(ox + scale * x, 510 - scale * y) for x, y in pts]
        corners = ((ax, ay, 0, a, 0), (bx, by, 180 - b, 180, 1), (cx_, cy_, 180 + a, 360 - b, 2))
        for (x, y, t0, t1, i) in corners:
            _wedge(out, x, y, t0, t1, 52, plain.AMBER if i == unknown else colours[i])
        out.append(f'<path d="M {ax:.1f} {ay:.1f} L {bx:.1f} {by:.1f} L {cx_:.1f} {cy_:.1f} Z" fill="none" '
                   f'stroke="{plain.TEXT}" stroke-width="7" stroke-linejoin="round"/>')
        for (x, y, t0, t1, i) in corners:
            near = min(105, 0.42 * math.hypot(bx - ax, by - ay))
            _label(out, x, y, (t0 + t1) / 2, near if t1 - t0 > 30 else 150, text(i), colour(i))
    else:
        if shape == "straight":
            cx, cy, start, length = 330, 420, 0, 260
        elif shape == "point":
            cx, cy, start, length = 330, 300, 0, 230
        elif shape == "right":
            cx, cy, start, length = 150, 470, 0, 380
        else:
            cx, cy, start, length = (330, 300, 0, 240) if angles[0] > 180 else (300, 450, 0, 280)
        t = start
        bounds = [t]
        for a in angles:
            t += a
            bounds.append(t)
        for i, a in enumerate(angles):
            r = 70 if shape != "point" else 60 + 18 * i
            if a == 90:
                _corner(out, cx, cy, bounds[i], 44)
            else:
                _wedge(out, cx, cy, bounds[i], bounds[i + 1], r, plain.AMBER if i == unknown else colours[i % 3])
        if shape == "right":
            _corner(out, cx, cy, 0, 30)
        if shape == "straight":
            _ray(out, cx, cy, 180, length)
        for b in bounds[:-1] if shape in ("point", "straight") else bounds:
            _ray(out, cx, cy, b, length)
        out.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="{plain.TEXT}"/>')
        for i, a in enumerate(angles):
            _label(out, cx, cy, (bounds[i] + bounds[i + 1]) / 2, 135 if a > 30 else 175, text(i), colour(i))
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 260
    for part in wrap(current or "", 17)[:5]:
        out.append(f'<text x="{760}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 44
    out.append("</svg>")
    return "".join(out)


def bar_chart_svg(board: dict, labels: dict = None, width: int = 960, height: int = 600) -> str:
    """A bar chart as in a school book: the numbers up the side with a line
    for each step, the bars with their names under them. The bars asked
    about are lit up; when it is worked out, a dashed line goes from the top
    of the bar across to the numbers."""
    labels = labels or {}
    d = board["drawing"]
    items, values, scale = d["items"], d["values"], d["scale"]
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask - 1 if ask is not None else at
    reveal = states[idx].get("reveal") if 0 <= idx < len(states) else idx >= len(states)
    focus = set(d.get("focus") or [])
    if reveal and d.get("answer_item"):
        focus = {d["answer_item"]}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    x0, y0, w, h = 95, 480, 565, 410                 # the axes' corner, the plot's size
    top = 10 * scale
    y_of = lambda v: y0 - h * v / top
    for k in range(11):
        v, y = k * scale, y_of(k * scale)
        out.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0 + w}" y2="{y:.1f}" stroke="{plain.LINE}" stroke-width="2"/>')
        out.append(f'<text x="{x0 - 14}" y="{y + 9:.1f}" {FONT} font-size="26" fill="{plain.TEXT}" '
                   f'text-anchor="end">{v}</text>')
    slot = w / len(items)
    bw = slot * 0.6
    names = [labels.get(f"choice_{item}") or item for item in items]
    fit = slot * 1.45 / max(len(n) for n in names)
    fs = max(18, min(24, int(fit)))
    stagger = fit < 18                                # long names: every other one a line lower
    for i, (item, v) in enumerate(zip(items, values)):
        x = x0 + slot * i + (slot - bw) / 2
        lit = item in focus
        fill = plain.AMBER if lit else plain.ACCENT
        out.append(f'<rect x="{x:.1f}" y="{y_of(v):.1f}" width="{bw:.1f}" height="{y0 - y_of(v):.1f}" '
                   f'fill="{fill}" fill-opacity="{1 if lit or not focus else 0.55}" rx="4"/>')
        name = names[i]
        ny = y0 + 36 + (28 if stagger and i % 2 else 0)
        out.append(f'<text x="{x + bw / 2:.1f}" y="{ny}" {TEXT_FONT} font-size="{fs}" font-weight="bold" '
                   f'fill="{plain.TEXT}" text-anchor="middle">{escape(name)}</text>')
        if reveal and lit:
            out.append(f'<line x1="{x0}" y1="{y_of(v):.1f}" x2="{x:.1f}" y2="{y_of(v):.1f}" stroke="{plain.AMBER}" '
                       f'stroke-width="4" stroke-dasharray="10 8"/>')
    out.append(f'<path d="M {x0} {y0 - h - 20} L {x0} {y0} L {x0 + w + 10} {y0}" fill="none" '
               f'stroke="{plain.TEXT}" stroke-width="5"/>')
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 240
    for part in wrap(current or "", 13)[:6]:
        out.append(f'<text x="{810}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 42
    out.append("</svg>")
    return "".join(out)


def mul2_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """47 × 23 set out: the two lines – times the ones, then times the tens
    with its 0 – and their sum under the second line. The multiplier digit
    in use is lit up."""
    d = board["drawing"]
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask if ask is not None else at
    st = states[idx] if 0 <= idx < len(states) else (states[-1] if idx >= len(states) and states else {})
    show = st.get("show", 0)
    if ask is not None:
        show -= 1                                        # not yet the line being asked for
    focus = st.get("focus") if idx >= 0 else None
    a, b, p1, p2, res = (str(d[k]) for k in ("a", "b", "p1", "p2", "result"))
    cell, size = 62, 56
    ncols = max(len(res), len(p2), len(a), len(b)) + 1
    right = width / 2 + ncols * cell / 2
    x_of = lambda col: right - cell * (col + 0.5)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    title = board.get("title") or ""
    out.append(f'<text x="{width / 2}" y="70" {TEXT_FONT} font-size="36" fill="{plain.DIM}" '
               f'text-anchor="middle">{escape(title)}</text>')

    def row(text, y, colour=plain.TEXT, bold=False, lit=None, dim_last=False):
        for col, ch in enumerate(reversed(text)):
            c = plain.AMBER if lit is not None and col == lit else colour
            if dim_last and col == 0:
                c = plain.DIM
            weight = 'font-weight="bold" ' if bold else ""
            out.append(f'<text x="{x_of(col)}" y="{y}" {FONT} font-size="{size}" '
                       f'{weight}fill="{c}" text-anchor="middle">{ch}</text>')

    def sign(ch, y):
        out.append(f'<text x="{x_of(ncols - 1)}" y="{y}" {FONT} font-size="{size}" fill="{plain.TEXT}" '
                   f'text-anchor="middle">{ch}</text>')

    def rule(y):
        out.append(f'<line x1="{x_of(ncols - 1) - cell / 2}" y1="{y}" x2="{right}" y2="{y}" '
                   f'stroke="{plain.TEXT}" stroke-width="4" stroke-linecap="round"/>')

    row(a, 150)
    row(b, 212, lit={"ones": 0, "tens": 1}.get(focus))
    sign("×", 212)
    rule(232)
    if show >= 1:
        row(p1, 292, colour=plain.ACCENT)
    if show >= 2:
        row(p2, 354, colour=plain.ACCENT, dim_last=True)
        sign("+", 354)
    rule(374)
    if show >= 3:
        row(res, 436, bold=True, colour=plain.ACCENT)
    _current(out, board, title, 500, width)
    out.append("</svg>")
    return "".join(out)


def rect_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """A rectangle (or a triangle in its rectangle) drawn to scale, the sides
    written on it with their unit; squares to count when it is on a grid."""
    d = board["drawing"]
    w, h, unit = d["w"], d["h"], d["unit"]
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask - 1 if ask is not None else at
    reveal = states[idx].get("reveal") if 0 <= idx < len(states) else idx >= len(states)
    s = min(420 / w, 340 / h, 72)                     # room for the sides' lengths all round
    x0, yb = 130 + (420 - w * s) / 2, 460
    x1, yt = x0 + w * s, yb - h * s
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    label = lambda x, y, text, anchor="middle", colour=plain.TEXT: out.append(
        f'<text x="{x:.1f}" y="{y:.1f}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{colour}" '
        f'text-anchor="{anchor}">{escape(text)}</text>')
    if d.get("shape") == "triangle":
        ax = x0 + d.get("apex", 0) * s
        out.append(f'<rect x="{x0:.1f}" y="{yt:.1f}" width="{w * s:.1f}" height="{h * s:.1f}" fill="none" '
                   f'stroke="{plain.DIM}" stroke-width="3" stroke-dasharray="10 8"/>')
        out.append(f'<path d="M {x0:.1f} {yb} L {x1:.1f} {yb} L {ax:.1f} {yt:.1f} Z" fill="{plain.ACCENT}" '
                   f'fill-opacity="0.35" stroke="{plain.TEXT}" stroke-width="6" stroke-linejoin="round"/>')
        out.append(f'<line x1="{ax:.1f}" y1="{yt:.1f}" x2="{ax:.1f}" y2="{yb}" stroke="{plain.AMBER}" '
                   f'stroke-width="4" stroke-dasharray="8 7"/>')
        label((x0 + x1) / 2, yb + 40, f"{w} {unit}")
        hx = ax + 12 if ax < x1 - 60 else ax - 12
        label(hx, (yt + yb) / 2 + 10, f"{h} {unit}", "start" if ax < x1 - 60 else "end", plain.AMBER)
    else:
        out.append(f'<rect x="{x0:.1f}" y="{yt:.1f}" width="{w * s:.1f}" height="{h * s:.1f}" '
                   f'fill="{plain.ACCENT}" fill-opacity="0.22"/>')
        if d.get("grid"):
            for i in range(1, w):
                out.append(f'<line x1="{x0 + i * s:.1f}" y1="{yt:.1f}" x2="{x0 + i * s:.1f}" y2="{yb}" '
                           f'stroke="{plain.DIM}" stroke-width="2"/>')
            for j in range(1, h):
                out.append(f'<line x1="{x0:.1f}" y1="{yb - j * s:.1f}" x2="{x1:.1f}" y2="{yb - j * s:.1f}" '
                           f'stroke="{plain.DIM}" stroke-width="2"/>')
        out.append(f'<rect x="{x0:.1f}" y="{yt:.1f}" width="{w * s:.1f}" height="{h * s:.1f}" fill="none" '
                   f'stroke="{plain.TEXT}" stroke-width="6"/>')
        if d.get("labels") in ("two", "four"):
            label((x0 + x1) / 2, yb + 40, f"{w} {unit}")
            side = "?" if d.get("unknown") == "h" and not reveal else f"{h} {unit}"
            label(x1 + 14, (yt + yb) / 2 + 10, side, "start",
                  plain.AMBER if d.get("unknown") == "h" else plain.TEXT)
        if d.get("labels") == "four":
            label((x0 + x1) / 2, yt - 14, f"{w} {unit}")
            label(x0 - 14, (yt + yb) / 2 + 10, f"{h} {unit}", "end")
    inside = None
    if d.get("area") is not None:
        inside = f"{d['area']} {unit}²"
    elif reveal and d.get("labels") != "four":
        inside = f"{d['answer']} {unit}²" if d.get("labels") != "none" else str(d["answer"])
    if inside:
        cx = (x0 + x1) / 2
        cy = (yt + yb) / 2 + (h * s / 6 if d.get("shape") == "triangle" else 0)
        out.append(f'<text x="{cx:.1f}" y="{cy + 14:.1f}" {TEXT_FONT} font-size="40" font-weight="bold" '
                   f'fill="{plain.AMBER}" text-anchor="middle" stroke="{plain.CARD}" stroke-width="6" '
                   f'paint-order="stroke">{escape(inside)}</text>')
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 240
    for part in wrap(current or "", 15)[:6]:
        out.append(f'<text x="{810}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 42
    out.append("</svg>")
    return "".join(out)


PAINT = {"red": "#ef5350", "blue": "#42a5f5", "green": "#66bb6a", "yellow": "#ffd54f"}
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}


def chance_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """The balls in the bag, or the six faces of a die with the good ones lit up."""
    d = board["drawing"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    if d["kind"] == "bag":
        balls = d["colours"]
        cols = 6 if len(balls) > 12 else 5 if len(balls) > 8 else 4
        r = 30 if len(balls) <= 20 else 22
        out.append(f'<path d="M 70 150 Q 60 520 330 520 Q 600 520 590 150 Z" fill="#3a2c1f" stroke="#8d6e63" stroke-width="6"/>')
        for i, c in enumerate(balls):
            row, col = divmod(i, cols)
            x = 330 - (cols - 1) * (2 * r + 10) / 2 + col * (2 * r + 10)
            y = 470 - row * (2 * r + 8)
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{PAINT.get(c, plain.ACCENT)}" stroke="#1b2430" stroke-width="3"/>')
    else:
        good = set(d.get("good") or [])
        for k in range(1, 7):
            row, col = divmod(k - 1, 3)
            x, y, s = 90 + col * 170, 130 + row * 190, 140
            lit = k in good
            out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="22" fill="{"#fff8e1" if lit else "#f7f4ec"}" '
                       f'stroke="{plain.AMBER if lit else "#1b2430"}" stroke-width="{8 if lit else 4}"/>')
            for px, py in PIPS[k]:
                out.append(f'<circle cx="{x + s / 2 + px * 36}" cy="{y + s / 2 + py * 36}" r="12" fill="#1b2430"/>')
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 240
    for part in wrap(current or "", 15)[:6]:
        out.append(f'<text x="{810}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 42
    out.append("</svg>")
    return "".join(out)


def shape_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """A flat shape, or a solid drawn as on paper – hidden edges dashed."""
    d = board["drawing"]
    shape = d["shape"]
    cx, cy, r = 320, 320, 190
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    fill, line = plain.ACCENT, plain.TEXT
    style = f'fill="{fill}" fill-opacity="0.3" stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    dashed = f'fill="none" stroke="{plain.DIM}" stroke-width="4" stroke-dasharray="10 8"'
    corners = []

    def poly(points, extra=style):
        out.append(f'<path d="M ' + " L ".join(f"{x:.1f} {y:.1f}" for x, y in points) + f' Z" {extra}/>')

    regular = {"triangle": 3, "pentagon": 5, "hexagon": 6, "octagon": 8}
    if shape in regular:
        n = regular[shape]
        corners = [(cx + r * math.cos(math.radians(-90 + 360 * i / n)), cy + 20 + r * math.sin(math.radians(-90 + 360 * i / n)))
                   for i in range(n)]
        if shape == "octagon":
            corners = [(cx + r * math.cos(math.radians(-90 + 22.5 + 45 * i)), cy + r * math.sin(math.radians(-90 + 22.5 + 45 * i)))
                       for i in range(8)]
        poly(corners)
    elif shape in ("square", "rectangle"):
        w, h = (340, 340) if shape == "square" else (440, 260)
        corners = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        poly(corners)
    elif shape == "circle":
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" {style}/>')
    elif shape in ("cube", "cuboid"):
        w, h, dx, dy = (240, 240, 100, -80) if shape == "cube" else (320, 180, 110, -80)
        x0, y0 = cx - (w + dx) / 2, cy + (h - dy) / 2
        f = [(x0, y0), (x0 + w, y0), (x0 + w, y0 - h), (x0, y0 - h)]
        b = [(x + dx, y + dy) for x, y in f]
        out.append(f'<path d="M {b[0][0]} {b[0][1]} L {b[1][0]} {b[1][1]} M {b[0][0]} {b[0][1]} L {b[3][0]} {b[3][1]} '
                   f'M {b[0][0]} {b[0][1]} L {f[0][0]} {f[0][1]}" {dashed}/>')
        poly([f[1], b[1], b[2], f[2]])
        poly([f[3], f[2], b[2], b[3]])
        poly(f)
    elif shape == "pyramid":
        base = [(cx - 200, cy + 150), (cx + 120, cy + 150), (cx + 220, cy + 60), (cx - 100, cy + 60)]
        top = (cx + 10, cy - 210)
        out.append(f'<path d="M {base[0][0]} {base[0][1]} L {base[3][0]} {base[3][1]} L {base[2][0]} {base[2][1]} '
                   f'M {base[3][0]} {base[3][1]} L {top[0]} {top[1]}" {dashed}/>')
        poly([base[0], base[1], top])
        poly([base[1], base[2], top])
    elif shape == "prism":
        a, b, c = (cx - 230, cy + 150), (cx + 30, cy + 150), (cx - 100, cy - 70)
        dx, dy = 200, -70
        a2, b2, c2 = [(x + dx, y + dy) for x, y in (a, b, c)]
        out.append(f'<path d="M {a[0]} {a[1]} L {a2[0]} {a2[1]} L {b2[0]} {b2[1]} M {a2[0]} {a2[1]} L {c2[0]} {c2[1]}" {dashed}/>')
        poly([b, b2, c2, c])
        poly([a, b, c])
    elif shape in ("cylinder", "cone"):
        rx, ry = 160, 50
        top, bottom = cy - 190, cy + 170
        if shape == "cylinder":
            out.append(f'<path d="M {cx - rx} {top} L {cx - rx} {bottom} A {rx} {ry} 0 0 0 {cx + rx} {bottom} '
                       f'L {cx + rx} {top} Z" {style}/>')
            out.append(f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry}" {style}/>')
            out.append(f'<path d="M {cx - rx} {bottom} A {rx} {ry} 0 0 1 {cx + rx} {bottom}" {dashed}/>')
        else:
            out.append(f'<path d="M {cx} {top} L {cx - rx} {bottom} A {rx} {ry} 0 0 0 {cx + rx} {bottom} Z" {style}/>')
            out.append(f'<path d="M {cx - rx} {bottom} A {rx} {ry} 0 0 1 {cx + rx} {bottom}" {dashed}/>')
    else:  # sphere
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" {style}/>')
        out.append(f'<path d="M {cx - r} {cy} A {r} 60 0 0 0 {cx + r} {cy}" fill="none" stroke="{line}" stroke-width="4"/>')
        out.append(f'<path d="M {cx - r} {cy} A {r} 60 0 0 1 {cx + r} {cy}" {dashed}/>')
    if d.get("dots"):
        for x, y in corners:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{plain.AMBER}"/>')
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 240
    for part in wrap(current or "", 15)[:6]:
        out.append(f'<text x="{790}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 42
    out.append("</svg>")
    return "".join(out)


def box_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """A box drawn in perspective with its length, width and height – and the
    small cubes on its faces when they are to be counted."""
    d = board["drawing"]
    l, w, h = d["l"], d["w"], d["h"]
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask - 1 if ask is not None else at
    reveal = states[idx].get("reveal") if 0 <= idx < len(states) else idx >= len(states)
    k = 0.5                                              # how much of the depth shows
    s = min(380 / (l + w * k * 0.9), 330 / (h + w * k * 0.6), 60)
    dx, dy = w * k * 0.9 * s, -w * k * 0.6 * s
    x0, y0 = 90 + (380 - (l * s + dx)) / 2, 470
    F = [(x0, y0), (x0 + l * s, y0), (x0 + l * s, y0 - h * s), (x0, y0 - h * s)]
    T = [F[3], F[2], (F[2][0] + dx, F[2][1] + dy), (F[3][0] + dx, F[3][1] + dy)]
    R = [F[1], (F[1][0] + dx, F[1][1] + dy), (F[2][0] + dx, F[2][1] + dy), F[2]]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    for face, op in ((T, 0.45), (R, 0.3), (F, 0.22)):
        out.append(f'<path d="M ' + " L ".join(f"{x:.1f} {y:.1f}" for x, y in face) + f' Z" fill="{plain.ACCENT}" '
                   f'fill-opacity="{op}" stroke="{plain.TEXT}" stroke-width="5" stroke-linejoin="round"/>')
    if d.get("cubes"):
        g = f'stroke="{plain.DIM}" stroke-width="2"'
        for i in range(1, l):                                  # front and top: across the length
            x = x0 + i * s
            out.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0 - h * s:.1f}" {g}/>')
            out.append(f'<line x1="{x:.1f}" y1="{y0 - h * s:.1f}" x2="{x + dx:.1f}" y2="{y0 - h * s + dy:.1f}" {g}/>')
        for j in range(1, h):                                  # front and right: the layers
            y = y0 - j * s
            out.append(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x0 + l * s:.1f}" y2="{y:.1f}" {g}/>')
            out.append(f'<line x1="{x0 + l * s:.1f}" y1="{y:.1f}" x2="{x0 + l * s + dx:.1f}" y2="{y + dy:.1f}" {g}/>')
        for m in range(1, w):                                  # top and right: the depth
            fx, fy = dx * m / w, dy * m / w
            out.append(f'<line x1="{x0 + fx:.1f}" y1="{y0 - h * s + fy:.1f}" x2="{x0 + l * s + fx:.1f}" y2="{y0 - h * s + fy:.1f}" {g}/>')
            out.append(f'<line x1="{x0 + l * s + fx:.1f}" y1="{y0 + fy:.1f}" x2="{x0 + l * s + fx:.1f}" y2="{y0 - h * s + fy:.1f}" {g}/>')
    else:
        lab = lambda x, y, t, a="middle", c=plain.TEXT: out.append(
            f'<text x="{x:.1f}" y="{y:.1f}" {TEXT_FONT} font-size="28" font-weight="bold" fill="{c}" '
            f'text-anchor="{a}">{escape(t)}</text>')
        lab(x0 + l * s / 2, y0 + 38, f"{l} cm")
        hh = "?" if d.get("unknown") == "h" and not reveal else f"{h} cm"
        lab(x0 - 12, y0 - h * s / 2 + 10, hh, "end", plain.AMBER if d.get("unknown") == "h" else plain.TEXT)
        lab(x0 + l * s + dx / 2 + 14, y0 + dy / 2 + 10, f"{w} cm", "start")
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 240
    for part in wrap(current or "", 15)[:6]:
        out.append(f'<text x="{790}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 42
    out.append("</svg>")
    return "".join(out)


CAL_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
CAL_WEEK = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
CAL_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
              "november", "december"]


def calendar_svg(board: dict, labels: dict = None, width: int = 960, height: int = 600) -> str:
    """A calendar page – a month as a grid of weeks, the twelve months, or the
    seven days of a week – with the days asked about lit up."""
    labels = labels or {}
    name = lambda key: labels.get(f"choice_{key}") or key
    d = board["drawing"]
    mark = set(d.get("mark") or [])
    states = d.get("states")
    if states is not None:                            # the answer lit up only once it is worked out
        ask, at = board.get("ask_step"), board.get("step", -1)
        idx = ask - 1 if ask is not None else at
        reveal = states[idx].get("reveal") if 0 <= idx < len(states) else idx >= len(states)
        if not reveal:
            mark = set()
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    cell = lambda x, y, w, h, text, lit, size=26: out.extend([
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{plain.AMBER if lit else plain.BACKGROUND}" '
        f'fill-opacity="{0.9 if lit else 1}" stroke="{plain.LINE}" stroke-width="2"/>',
        f'<text x="{x + w / 2}" y="{y + h / 2 + size / 3}" {TEXT_FONT} font-size="{size}" font-weight="bold" '
        f'fill="{plain.BACKGROUND if lit else plain.TEXT}" text-anchor="middle">{escape(str(text))}</text>'])
    show = d.get("show")
    if show == "months":
        for i, m in enumerate(CAL_MONTHS):
            r, c = divmod(i, 3)
            cell(40 + c * 200, 60 + r * 118, 188, 104, name(m)[:10], i in mark, 28)
            if i == d.get("from"):
                out.append(f'<circle cx="{40 + c * 200 + 14}" cy="{60 + r * 118 + 14}" r="8" fill="{plain.ACCENT}"/>')
    elif show == "week":
        for i, wd in enumerate(CAL_WEEK):
            y = 50 + i * 70
            cell(60, y, 520, 60, name(wd), i in mark, 30)
            if i == d.get("day"):
                out.append(f'<circle cx="40" cy="{y + 30}" r="10" fill="{plain.ACCENT}"/>')
    else:
        m = d["month"]
        out.append(f'<text x="320" y="70" {TEXT_FONT} font-size="36" font-weight="bold" fill="{plain.TEXT}" '
                   f'text-anchor="middle">{escape(name(CAL_MONTHS[m]))}</text>')
        for i, wd in enumerate(CAL_WEEK):
            out.append(f'<text x="{60 + i * 76 + 33}" y="112" {TEXT_FONT} font-size="20" fill="{plain.DIM}" '
                       f'text-anchor="middle">{escape(name(wd)[:2])}</text>')
        start = d.get("start", 0)
        for day in range(1, CAL_DAYS[m] + 1):
            pos = start + day - 1
            r, c = divmod(pos, 7)
            lit = day in mark or (len(mark) == 2 and min(mark) < day < max(mark))
            out.append(f'<rect x="{60 + c * 76}" y="{126 + r * 74}" width="66" height="64" rx="8" '
                       f'fill="{plain.AMBER if day in mark else plain.ACCENT if lit else plain.BACKGROUND}" '
                       f'fill-opacity="{0.9 if day in mark else 0.35 if lit else 1}" stroke="{plain.LINE}" stroke-width="2"/>')
            out.append(f'<text x="{60 + c * 76 + 33}" y="{126 + r * 74 + 42}" {TEXT_FONT} font-size="26" font-weight="bold" '
                       f'fill="{plain.TEXT}" text-anchor="middle">{day}</text>')
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 240
    for part in wrap(current or "", 14)[:6]:
        out.append(f'<text x="{800}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 42
    out.append("</svg>")
    return "".join(out)


def division_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """847 : 7 = 121 written as by hand: the answer digit by digit after the
    equals sign, what is left over small in front of the next digit, the
    digits being divided lit up."""
    d = board["drawing"]
    a, b, ans = str(d["a"]), str(d["b"]), str(d["answer"])
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask if ask is not None else at
    if 0 <= idx < len(states):
        st = dict(states[idx])
        if ask is not None and st.get("written"):      # while asking: not yet the digit asked for
            st["written"] -= 1
    elif idx >= len(states) and states:
        st = states[-1]
    else:
        st = {"written": 0, "rests": {}, "focus": None}
    cell, size, y = 70, 74, 280
    glyphs = len(a) + 2 + len(b) + len(ans)              # a, " : b =", the answer – b a cell per digit
    x0 = width / 2 - glyphs * cell / 2
    xa = lambda i: x0 + cell * (i + 0.5)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    title = board.get("title") or ""
    out.append(f'<text x="{width / 2}" y="76" {TEXT_FONT} font-size="40" fill="{plain.DIM}" '
               f'text-anchor="middle">{escape(title)}</text>')
    if st.get("focus") is not None:
        lo, hi = st.get("joined") or [st["focus"], st["focus"]]
        out.append(f'<rect x="{xa(lo) - cell / 2 + 4}" y="{y - size - 30}" width="{cell * (hi - lo + 1) - 8}" '
                   f'height="{size + 54}" rx="16" fill="{FOCUS}" stroke="{plain.ACCENT}" stroke-width="3"/>')
    for i, ch in enumerate(a):
        out.append(f'<text x="{xa(i)}" y="{y}" {FONT} font-size="{size}" fill="{plain.TEXT}" '
                   f'text-anchor="middle">{ch}</text>')
    for col, rest in (st.get("rests") or {}).items():   # left over, small in front of the next digit
        x = xa(int(col)) - cell * 0.42
        out.append(f'<text x="{x:.0f}" y="{y - size * 0.45:.0f}" {FONT} font-size="34" fill="{plain.AMBER}" '
                   f'text-anchor="middle">{rest}</text>')
    signs = [":"] + list(b) + ["="]
    for k, ch in enumerate(signs):
        out.append(f'<text x="{xa(len(a) + k)}" y="{y}" {FONT} font-size="{size}" fill="{plain.TEXT}" '
                   f'text-anchor="middle">{escape(ch)}</text>')
    for k, ch in enumerate(ans):
        if k < st.get("written", 0):
            out.append(f'<text x="{xa(len(a) + 2 + len(b) + k)}" y="{y}" {FONT} font-size="{size}" font-weight="bold" '
                       f'fill="{plain.ACCENT}" text-anchor="middle">{ch}</text>')
    _current(out, board, title, y + 130, width)
    out.append("</svg>")
    return "".join(out)


# ---- the number line ---------------------------------------------------

def numberline_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """A number line with its marks, the start and end written, and an arrow
    (or a "?") on the number asked for. While it is worked out, one jump is
    lit up, then the jumps to the arrow; at the end the number is written."""
    d = board["drawing"]
    start, end, step, arrow = d["start"], d["end"], d["step"], d["arrow"]
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask if ask is not None else at
    st = states[idx] if 0 <= idx < len(states) else {}
    shown = idx >= len(states) and idx >= 0           # the answer is out
    x0, x1, y = 110, width - 110, 280
    pos = lambda v: x0 + (v - start) * (x1 - x0) / (end - start)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
           f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
           f'stroke="{plain.LINE}" stroke-width="3"/>']
    title = board.get("title") or ""
    out.append(f'<text x="{width / 2}" y="84" {FONT} font-size="48" font-weight="bold" fill="{plain.TEXT}" '
               f'text-anchor="middle">{escape(title)}</text>')
    if st.get("gap"):                                   # the whole distance
        out.append(f'<rect x="{x0}" y="{y - 14}" width="{x1 - x0}" height="28" rx="14" fill="{plain.ACCENT}" fill-opacity="0.25"/>')
    if st.get("half") or (shown and d.get("ends")):     # half of it, from the start
        out.append(f'<rect x="{x0}" y="{y - 14}" width="{pos(arrow) - x0:.0f}" height="28" rx="14" '
                   f'fill="{plain.ACCENT}" fill-opacity="0.35"/>')
    jumps = st.get("jumps") or ((arrow - start) // step if shown and not d.get("ends") else 0)
    if st.get("one"):
        jumps = 1
    for j in range(jumps):                              # little hops along the line
        a, b = pos(start + j * step), pos(start + (j + 1) * step)
        out.append(f'<path d="M {a:.1f} {y - 8} Q {(a + b) / 2:.1f} {y - 60} {b:.1f} {y - 8}" fill="none" '
                   f'stroke="{plain.ACCENT}" stroke-width="4"/>')
    out.append(f'<line x1="{x0 - 30}" y1="{y}" x2="{x1 + 30}" y2="{y}" stroke="{plain.TEXT}" stroke-width="5" '
               f'stroke-linecap="round"/>')
    count = round((end - start) / step)
    for i in range(count + 1):
        v = start + i * step
        big = i in (0, count) or count >= 10 and i % 5 == 0
        h = 26 if big else 16
        out.append(f'<line x1="{pos(v):.1f}" y1="{y - h}" x2="{pos(v):.1f}" y2="{y + h}" stroke="{plain.TEXT}" '
                   f'stroke-width="{5 if big else 3}" stroke-linecap="round"/>')
    for v in (start, end):
        out.append(f'<text x="{pos(v):.1f}" y="{y + 72}" {FONT} font-size="40" font-weight="bold" '
                   f'fill="{plain.TEXT}" text-anchor="middle">{v}</text>')
    ax = pos(arrow)
    colour = plain.ACCENT if shown else plain.AMBER
    out.append(f'<path d="M {ax:.1f} {y - 22} L {ax - 18:.1f} {y - 58} L {ax + 18:.1f} {y - 58} Z" fill="{colour}"/>')
    out.append(f'<line x1="{ax:.1f}" y1="{y - 58}" x2="{ax:.1f}" y2="{y - 96}" stroke="{colour}" stroke-width="8"/>')
    out.append(f'<text x="{ax:.1f}" y="{y - 108}" {FONT} font-size="44" font-weight="bold" fill="{colour}" '
               f'text-anchor="middle">{arrow if shown else "?"}</text>')
    _current(out, board, title, y + 170, width)
    out.append("</svg>")
    return "".join(out)


def draw(board: dict, labels: dict = None) -> str:
    """The board as SVG: set out when it is time, else plain (with fractions
    stacked). ``labels`` are the places' short names in the language
    ({"ones": "E", "tens": "T" …})."""
    if not set_out(board):
        return plain_svg(board)
    kind = board["drawing"]["kind"]
    if kind == "places":
        return places_svg(board, labels)
    if kind == "clock":
        return clock_svg(board)
    if kind == "numberline":
        return numberline_svg(board)
    if kind == "clock1":
        return clock1_svg(board)
    if kind == "fraction_shape":
        return fraction_shape_svg(board)
    if kind == "division":
        return division_svg(board)
    if kind == "angle":
        return angle_svg(board)
    if kind == "calendar":
        return calendar_svg(board, labels)
    if kind == "box":
        return box_svg(board)
    if kind == "symmetry":
        return symmetry_svg(board)
    if kind == "pie":
        return pie_svg(board, labels)
    if kind == "array":
        return array_svg(board)
    if kind == "count":
        return count_svg(board)
    if kind == "venn":
        return venn_svg(board, labels)
    if kind == "scale":
        return scale_svg(board)
    if kind == "shape":
        return shape_svg(board)
    if kind in ("bag", "dice"):
        return chance_svg(board)
    if kind == "rect":
        return rect_svg(board)
    if kind == "mul2":
        return mul2_svg(board)
    if kind == "bar_chart":
        return bar_chart_svg(board, labels)
    return columns_svg(board, labels)


SLICES = ["#42a5f5", "#66bb6a", "#ffd54f", "#ef5350", "#ab47bc"]


def _reveal(board: dict) -> bool:
    d = board["drawing"]
    states = d.get("states") or []
    ask, at = board.get("ask_step"), board.get("step", -1)
    idx = ask - 1 if ask is not None else at
    return states[idx].get("reveal") if 0 <= idx < len(states) else idx >= len(states)


def _card(width, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
            f'<rect width="{width}" height="{height}" fill="{plain.BACKGROUND}"/>',
            f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{plain.CARD}" '
            f'stroke="{plain.LINE}" stroke-width="3"/>']


def _said(board, out, x=810, chars=13):
    current = board.get("current") or ((board.get("lines") or [""])[-1])
    tone = plain.AMBER if board.get("asking") else plain.ACCENT
    y = 240
    for part in wrap(current or "", chars)[:6]:
        out.append(f'<text x="{x}" y="{y}" {TEXT_FONT} font-size="30" font-weight="bold" fill="{tone}" '
                   f'text-anchor="middle">{escape(part)}</text>')
        y += 42


def symmetry_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """A shape with its lines of symmetry dashed in once it is worked out, or
    squared paper with a mirror line: a dot and its mirror image, or half a
    figure and the squares that finish it."""
    d = board["drawing"]
    reveal = _reveal(board)
    mirror = f'stroke="{plain.AMBER}" stroke-width="5" stroke-dasharray="14 10"'
    if d["show"] == "shape":
        svg = shape_svg({**board, "drawing": {"kind": "shape", "shape": d["shape"]}}, width, height)
        if not reveal:
            return svg
        shape = d["shape"]
        cx, cy = 320, 340 if shape in ("triangle", "pentagon", "hexagon") else 320
        if shape == "rectangle":
            ends = [((cx - 250, cy), (cx + 250, cy)), ((cx, cy - 160), (cx, cy + 160))]
        else:
            n, reach = d["lines"], 250
            start = 0 if shape == "square" else -90
            ends = []
            for k in range(n):
                a = math.radians(start + 180 * k / n)
                ends.append(((cx - reach * math.cos(a), cy - reach * math.sin(a)),
                             (cx + reach * math.cos(a), cy + reach * math.sin(a))))
        lines = "".join(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" {mirror}/>' for a, b in ends)
        return svg.replace("</svg>", lines + "</svg>")
    out = _card(width, height)
    cell, x0, y0, rows, cols = 46, 60, 130, 6, 12
    for c in range(cols + 1):
        out.append(f'<line x1="{x0 + c * cell}" y1="{y0}" x2="{x0 + c * cell}" y2="{y0 + rows * cell}" '
                   f'stroke="{plain.LINE}" stroke-width="2"/>')
    for r in range(rows + 1):
        out.append(f'<line x1="{x0}" y1="{y0 + r * cell}" x2="{x0 + cols * cell}" y2="{y0 + r * cell}" '
                   f'stroke="{plain.LINE}" stroke-width="2"/>')
    line = d["line"]
    lx = x0 + line * cell
    if d["show"] == "mirror":
        for c in range(cols + 1):
            out.append(f'<text x="{x0 + c * cell}" y="{y0 + rows * cell + 40}" {FONT} font-size="24" '
                       f'fill="{plain.TEXT}" text-anchor="middle">{c}</text>')
        y = y0 + 3 * cell
        x, far = d["x"], line - d["x"]
        arrow = f'stroke="{plain.ACCENT}" stroke-width="4" stroke-dasharray="6 6"'
        out.append(f'<line x1="{x0 + x * cell}" y1="{y - 30}" x2="{lx}" y2="{y - 30}" {arrow}/>')
        out.append(f'<circle cx="{x0 + x * cell}" cy="{y}" r="14" fill="{plain.ACCENT}"/>')
        if reveal:
            ix = x0 + (line + far) * cell
            out.append(f'<line x1="{lx}" y1="{y - 30}" x2="{ix}" y2="{y - 30}" {arrow}/>')
            out.append(f'<circle cx="{ix}" cy="{y}" r="14" fill="{plain.AMBER}"/>')
    else:
        done = {tuple(c) for c in d.get("done") or []}
        for c, r in d["cells"]:
            out.append(f'<rect x="{x0 + c * cell}" y="{y0 + r * cell}" width="{cell}" height="{cell}" '
                       f'fill="{plain.ACCENT}"/>')
            mc = 2 * line - 1 - c
            if (c, r) in done:
                out.append(f'<rect x="{x0 + mc * cell}" y="{y0 + r * cell}" width="{cell}" height="{cell}" '
                           f'fill="{plain.ACCENT}"/>')
            elif reveal:
                out.append(f'<rect x="{x0 + mc * cell + 4}" y="{y0 + r * cell + 4}" width="{cell - 8}" height="{cell - 8}" '
                           f'fill="{plain.AMBER}" fill-opacity="0.8"/>')
    out.append(f'<line x1="{lx}" y1="{y0 - 30}" x2="{lx}" y2="{y0 + rows * cell + 14}" {mirror}/>')
    _said(board, out)
    out.append("</svg>")
    return "".join(out)


def pie_svg(board: dict, labels: dict = None, width: int = 960, height: int = 600) -> str:
    """A pie chart: the slices with their fraction or percent written in them,
    the names beside it; the slice asked about is lit up, and when it is
    worked out its answer is written by its name."""
    labels = labels or {}
    d = board["drawing"]
    reveal = _reveal(board)
    out = _card(width, height)
    cx, cy, r = 245, 300, 205
    focus = set(d.get("focus") or [])
    a0 = -math.pi / 2
    for i, (item, share) in enumerate(zip(d["items"], d["shares"])):
        a1 = a0 + 2 * math.pi * share
        big = 1 if share > 0.5 else 0
        x0_, y0_ = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1_, y1_ = cx + r * math.cos(a1), cy + r * math.sin(a1)
        lit = item in focus and (reveal or d.get("answer_label") is not None)
        edge = f'stroke="{plain.AMBER}" stroke-width="8"' if lit else 'stroke="#1b2430" stroke-width="3"'
        if share >= 0.999:
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SLICES[i % 5]}" {edge}/>')
        else:
            out.append(f'<path d="M {cx} {cy} L {x0_:.1f} {y0_:.1f} A {r} {r} 0 {big} 1 {x1_:.1f} {y1_:.1f} Z" '
                       f'fill="{SLICES[i % 5]}" stroke-linejoin="round" {edge}/>')
        text = d["labels"][i]
        if text == "?" and reveal and d.get("answer_label"):
            text = d["answer_label"]
        if text:
            mid = (a0 + a1) / 2
            tx, ty = cx + r * 0.62 * math.cos(mid), cy + r * 0.62 * math.sin(mid)
            out.append(f'<text x="{tx:.1f}" y="{ty + 11:.1f}" {FONT} font-size="{30 if share >= 0.15 else 24}" '
                       f'font-weight="bold" fill="#1b2430" text-anchor="middle">{escape(text)}</text>')
        a0 = a1
    y = 150
    for i, item in enumerate(d["items"]):
        name = labels.get(f"choice_{item}") or item
        lit = item in focus and reveal
        out.append(f'<rect x="490" y="{y - 26}" width="32" height="32" rx="6" fill="{SLICES[i % 5]}" stroke="#1b2430" stroke-width="2"/>')
        out.append(f'<text x="534" y="{y}" {TEXT_FONT} font-size="26" font-weight="bold" '
                   f'fill="{plain.AMBER if lit else plain.TEXT}">{escape(name)}</text>')
        if lit and d.get("answer_label") and d["labels"][i] != "?":
            y += 40
            out.append(f'<text x="534" y="{y}" {FONT} font-size="34" font-weight="bold" '
                       f'fill="{plain.AMBER}">= {escape(d["answer_label"])}</text>')
        y += 56
    _said(board, out, x=830, chars=9)
    out.append("</svg>")
    return "".join(out)


def array_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """Dots in rows: the first row lit up while it is counted, and when it is
    worked out the rows numbered down the side. Turned round, the same array
    stands beside it the other way."""
    d = board["drawing"]
    reveal = _reveal(board)
    out = _card(width, height)
    rows, cols = d["rows"], d["cols"]

    def dots(x0, y0, rows, cols, gap, lit_row=None, numbers=False):
        for r in range(rows):
            for c in range(cols):
                lit = lit_row == r
                out.append(f'<circle cx="{x0 + c * gap:.0f}" cy="{y0 + r * gap:.0f}" r="{gap * 0.32:.0f}" '
                           f'fill="{plain.AMBER if lit else plain.ACCENT}"/>')
            if numbers:
                out.append(f'<text x="{x0 - gap * 0.8:.0f}" y="{y0 + r * gap + 9:.0f}" {FONT} font-size="26" '
                           f'fill="{plain.AMBER}" text-anchor="middle">{r + 1}</text>')
    if d.get("turned"):
        gap = min(300 / max(cols, rows, 1), 46)
        dots(80, 110, rows, cols, gap)
        dots(80 + gap * cols + 70, 110, cols, rows, gap)
        if reveal:
            out.append(f'<text x="330" y="540" {FONT} font-size="34" font-weight="bold" fill="{plain.AMBER}" '
                       f'text-anchor="middle">{rows} · {cols} = {cols} · {rows} = {rows * cols}</text>')
    else:
        gap = min(560 / max(cols, 1), 400 / max(rows, 1), 80)
        dots(120, 290 - (rows - 1) * gap / 2, rows, cols, gap, lit_row=None if reveal else 0, numbers=reveal)
        if reveal:
            out.append(f'<text x="340" y="545" {FONT} font-size="34" font-weight="bold" fill="{plain.AMBER}" '
                       f'text-anchor="middle">{rows} · {cols} = {rows * cols}</text>')
    _said(board, out)
    out.append("</svg>")
    return "".join(out)


def scale_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """The scale in the middle, the length on the paper above it (a ruler)
    and in real life below it (a road) – the one asked for as "?" until it is
    worked out."""
    d = board["drawing"]
    reveal = _reveal(board)
    out = _card(width, height)
    paper = d["paper"] if reveal or d["unknown"] != "paper" else "?"
    real = d["real"] if reveal or d["unknown"] != "real" else "?"
    short, long_ = 240, 560
    pw, rw = (long_, short) if d.get("big") else (short, long_)
    x0 = 70
    mid = x0 + long_ / 2
    out.append(f'<rect x="{x0}" y="120" width="{pw}" height="44" fill="#fff8e1" stroke="#1b2430" stroke-width="3"/>')
    for k in range(0, pw + 1, 20):
        h = 18 if k % 100 == 0 else 10
        out.append(f'<line x1="{x0 + k}" y1="120" x2="{x0 + k}" y2="{120 + h}" stroke="#1b2430" stroke-width="2"/>')
    out.append(f'<text x="{x0 + pw / 2:.0f}" y="102" {FONT} font-size="32" font-weight="bold" '
               f'fill="{plain.AMBER if paper == "?" or (reveal and d["unknown"] == "paper") else plain.TEXT}" '
               f'text-anchor="middle">{escape(paper)}</text>')
    out.append(f'<text x="{mid:.0f}" y="290" {FONT} font-size="48" font-weight="bold" fill="{plain.ACCENT}" '
               f'text-anchor="middle">{escape(d["scale"])}</text>')
    out.append(f'<line x1="{mid:.0f}" y1="180" x2="{mid:.0f}" y2="240" stroke="{plain.DIM}" stroke-width="4" '
               f'stroke-dasharray="8 6"/>')
    out.append(f'<line x1="{mid:.0f}" y1="310" x2="{mid:.0f}" y2="370" stroke="{plain.DIM}" stroke-width="4" '
               f'stroke-dasharray="8 6"/>')
    out.append(f'<rect x="{x0}" y="390" width="{rw}" height="44" rx="6" fill="#4a5563"/>')
    out.append(f'<line x1="{x0 + 10}" y1="412" x2="{x0 + rw - 10}" y2="412" stroke="#fff8e1" stroke-width="4" '
               f'stroke-dasharray="22 16"/>')
    out.append(f'<text x="{x0 + rw / 2:.0f}" y="485" {FONT} font-size="32" font-weight="bold" '
               f'fill="{plain.AMBER if real == "?" or (reveal and d["unknown"] == "real") else plain.TEXT}" '
               f'text-anchor="middle">{escape(real)}</text>')
    _said(board, out, x=820, chars=11)
    out.append("</svg>")
    return "".join(out)


def count_svg(board: dict, width: int = 960, height: int = 600) -> str:
    """Things to count – counters in tidy rows of five, or a ten frame with its
    empty boxes; one more comes in dashed, one less is crossed out. When it is
    worked out, each one gets its number."""
    d = board["drawing"]
    reveal = _reveal(board)
    out = _card(width, height)
    colour = PAINT.get(d["colour"], plain.ACCENT)
    n = d["n"]
    if d.get("frame"):
        cell, x0, y0 = 110, 60, 170
        for k in range(10):
            r, c = divmod(k, 5)
            x, y = x0 + c * cell, y0 + r * cell
            out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="#fff8e1" stroke="#1b2430" stroke-width="4"/>')
            if k < n:
                out.append(f'<circle cx="{x + cell / 2}" cy="{y + cell / 2}" r="38" fill="{colour}" stroke="#1b2430" stroke-width="3"/>')
            elif reveal:
                out.append(f'<circle cx="{x + cell / 2}" cy="{y + cell / 2}" r="38" fill="none" stroke="{plain.AMBER}" '
                           f'stroke-width="6" stroke-dasharray="10 7"/>')
    else:
        total = n + d.get("extra", 0)
        per_row = 5 if total <= 10 else 10
        gap = 110 if per_row == 5 else 60
        rows = (total + per_row - 1) // per_row
        x0, y0 = 90, 300 - (rows - 1) * gap / 2
        for k in range(total):
            r, c = divmod(k, per_row)
            x, y = x0 + c * gap, y0 + r * gap
            rad = gap * 0.38
            if k >= n:                                   # the one more
                out.append(f'<circle cx="{x}" cy="{y}" r="{rad:.0f}" fill="{colour}" fill-opacity="{1 if reveal else 0.25}" '
                           f'stroke="{plain.AMBER}" stroke-width="5" stroke-dasharray="9 6"/>')
            else:
                out.append(f'<circle cx="{x}" cy="{y}" r="{rad:.0f}" fill="{colour}" stroke="#1b2430" stroke-width="3"/>')
            if n - d.get("gone", 0) <= k < n:
                out.append(f'<path d="M {x - rad} {y - rad} L {x + rad} {y + rad} M {x + rad} {y - rad} L {x - rad} {y + rad}" '
                           f'stroke="{plain.TEXT}" stroke-width="7" stroke-linecap="round"/>')
            if reveal and not d.get("gone") and not d.get("extra"):
                out.append(f'<text x="{x}" y="{y + 11}" {FONT} font-size="{30 if gap > 80 else 22}" font-weight="bold" '
                           f'fill="#1b2430" text-anchor="middle">{k + 1}</text>')
    _said(board, out)
    out.append("</svg>")
    return "".join(out)


def venn_svg(board: dict, labels: dict = None, width: int = 960, height: int = 600) -> str:
    """Two rings that overlap, with the number in each part, the names under
    them and the ones in neither outside. The part asked about is "?" until it
    is worked out."""
    labels = labels or {}
    d = board["drawing"]
    reveal = _reveal(board)
    out = _card(width, height)
    a, b = d["items"]
    a_only, both, b_only, neither = d["parts"]
    ca, cb, cy, r = 250, 420, 280, 170
    out.append(f'<rect x="40" y="60" width="630" height="460" rx="18" fill="none" stroke="{plain.DIM}" stroke-width="3"/>')
    out.append(f'<circle cx="{ca}" cy="{cy}" r="{r}" fill="{SLICES[0]}" fill-opacity="0.3" stroke="{SLICES[0]}" stroke-width="6"/>')
    out.append(f'<circle cx="{cb}" cy="{cy}" r="{r}" fill="{SLICES[1]}" fill-opacity="0.3" stroke="{SLICES[1]}" stroke-width="6"/>')
    ask = d.get("ask")
    answer = d.get("answer")
    totals = d.get("totals") or [None, None]

    def put(x, y, value, part):
        lit = ask == part
        text = value if value is not None else ("?" if lit else "")
        if lit and reveal and answer is not None:
            text = answer
        if text == "" or text is None:
            return
        out.append(f'<text x="{x}" y="{y + 16}" {FONT} font-size="48" font-weight="bold" '
                   f'fill="{plain.AMBER if lit else plain.TEXT}" text-anchor="middle">{escape(str(text))}</text>')
    put(ca - 80, cy, a_only, "a_only")
    put((ca + cb) / 2, cy, both, "both")
    put(cb + 80, cy, b_only, "b_only")
    put(620, 500, neither, "neither")
    if ask == "in_a":
        out.append(f'<circle cx="{ca}" cy="{cy}" r="{r + 8}" fill="none" stroke="{plain.AMBER}" stroke-width="5" stroke-dasharray="12 8"/>')
        if reveal and answer is not None:
            out.append(f'<text x="{ca - 120}" y="{cy - r + 30}" {FONT} font-size="34" font-weight="bold" '
                       f'fill="{plain.AMBER}" text-anchor="middle">= {answer}</text>')
    for x, item, total in ((ca - 40, a, totals[0]), (cb + 40, b, totals[1])):
        name = labels.get(f"choice_{item}") or item
        if total is not None:
            name = f"{name}: {total}"
        out.append(f'<text x="{x}" y="505" {TEXT_FONT} font-size="26" font-weight="bold" fill="{plain.TEXT}" '
                   f'text-anchor="middle">{escape(name)}</text>')
    _said(board, out, x=815, chars=11)
    out.append("</svg>")
    return "".join(out)


def label_choices():
    """The choice_* names the board writes in the child's language (under the bars
    of a chart, on a calendar page): the skill gives their words as labels."""
    from .engines.charts import ITEMS
    return list(ITEMS) + CAL_WEEK + CAL_MONTHS
