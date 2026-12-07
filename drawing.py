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
    if d.get("kind") == "places":
        return True       # a number with its places: shown from the start
    return d.get("kind") == "columns" and (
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
        out.append(f'<text x="{x_of(col)}" y="{y_carry}" {FONT} font-size="38" fill="{plain.AMBER}" '
                   f'text-anchor="middle">1</text>')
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


def draw(board: dict, labels: dict = None) -> str:
    """The board as SVG: set out when it is time, else plain. ``labels`` are
    the places' short names in the language ({"ones": "E", "tens": "T" …})."""
    if not set_out(board):
        return plain.svg(board)
    if board["drawing"]["kind"] == "places":
        return places_svg(board, labels)
    return columns_svg(board, labels)
