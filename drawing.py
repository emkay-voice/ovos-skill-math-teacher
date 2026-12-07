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

FONT = 'font-family="DejaVu Sans Mono, Menlo, Consolas, monospace"'
TEXT_FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
FOCUS = "#1f2b3a"


def set_out(board: dict) -> bool:
    """Is it time to set the problem out? Not while it is first read out."""
    d = board.get("drawing") or {}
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


def columns_svg(board: dict, width: int = 960, height: int = 600) -> str:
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
    for col in st.get("carries", []):                    # the carry, small, above its column
        out.append(f'<text x="{x_of(col)}" y="{y_carry}" {FONT} font-size="38" fill="{plain.AMBER}" '
                   f'text-anchor="middle">1</text>')
    for r, y in zip(rows, y_rows):
        for col, ch in enumerate(reversed(r)):
            out.append(f'<text x="{x_of(col)}" y="{y}" {FONT} font-size="{size}" fill="{plain.TEXT}" '
                       f'text-anchor="middle">{ch}</text>')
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
    current = board.get("current")
    if current is None:
        current = (board.get("lines") or [""])[-1]
    if current and current != title:
        y = y_result + 64
        colour = plain.AMBER if board.get("asking") else plain.ACCENT
        for part in wrap(current, 44)[:2]:
            out.append(f'<text x="{width / 2}" y="{y}" {TEXT_FONT} font-size="32" fill="{colour}" '
                       f'text-anchor="middle">{escape(part)}</text>')
            y += 40
    out.append("</svg>")
    return "".join(out)


def draw(board: dict) -> str:
    """The board as SVG: set out in columns when it is time, else plain."""
    return columns_svg(board) if set_out(board) else plain.svg(board)
