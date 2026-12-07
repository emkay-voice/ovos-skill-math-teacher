"""Times tables: 7 × 8, and the missing factor 7 × ? = 56.

Knobs: ``tables`` (which tables), ``max_factor`` (10 or 12) and ``missing``
(product, factor or mixed). Every table is taught from easier ones the child
already knows: ×2 doubles, ×4 double the double, ×5 half of ×10, ×9 one less
than ×10, ×3, ×6, ×7, ×8, ×11 and ×12 built from those.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


def strategy(table, n):
    """The step that gets table × n from easier facts."""
    p = table * n
    d = {"table": table, "n": n, "product": p}
    if table == 1:
        return Step("tt_one", d)
    if table == 10:
        return Step("tt_ten", d)
    if table == 2:
        return Step("tt_double", d)
    if table == 4:
        return Step("tt_double_double", {**d, "double": 2 * n}, ask=2 * n, ask_key="double_n")
    if table == 5:
        return Step("tt_half_ten", {**d, "ten": 10 * n}, ask=10 * n, ask_key="ten_times_n")
    if table == 9:
        return Step("tt_ten_minus", {**d, "ten": 10 * n}, ask=10 * n, ask_key="ten_times_n")
    if table == 3:
        return Step("tt_two_plus_one", {**d, "two": 2 * n}, ask=2 * n, ask_key="two_times_n")
    if table == 6:
        return Step("tt_five_plus_one", {**d, "five": 5 * n}, ask=5 * n, ask_key="five_times_n")
    if table == 7:
        return Step("tt_five_plus_two", {**d, "five": 5 * n, "two": 2 * n}, ask=5 * n, ask_key="five_times_n")
    if table == 8:
        return Step("tt_double_four", {**d, "four": 4 * n}, ask=4 * n, ask_key="four_times_n")
    return Step("tt_ten_plus", {**d, "ten": 10 * n, "rest": table - 10, "rest_product": (table - 10) * n},
                ask=10 * n, ask_key="ten_times_n")


class TimesTables(Engine):
    id = "times_tables"
    grade_from, grade_to = "g2", "g5"
    voice_fit = VOICE
    params = [
        Param("tables", "list", default=[2, 5, 10], choices=list(range(1, 13))),
        Param("max_factor", "choice", default=10, choices=[10, 12]),
        Param("missing", "choice", default="product", choices=["product", "factor", "mixed"]),
    ]

    def make(self, params, rng):
        table = rng.choice(params["tables"])
        n = rng.randint(2, params["max_factor"])
        prod = table * n
        missing = params["missing"]
        if missing == "mixed":
            missing = rng.choice(["product", "factor"])
        a, b = (table, n) if rng.random() < 0.5 else (n, table)
        data = {"a": a, "b": b, "table": table, "n": n, "product": prod}
        if missing == "factor":
            p = Problem(question="times_factor", data=data, answer=n, display=f"{table} × ? = {prod}",
                        steps=[Step("tt_factor_count", {**data, "count": [table * i for i in range(1, n + 1)]}),
                               Step("tt_factor_done", data)],
                        hints=[Step("hint_tt_factor", data)])
            p.add_mistake(prod - table, "subtracted")
            p.add_mistake(n + 1, "neighbour_fact", nearly=True)
            p.add_mistake(n - 1, "neighbour_fact", nearly=True)
            return p
        first = strategy(table, n)
        p = Problem(question="times", data=data, answer=prod, display=f"{a} × {b} = ?",
                    steps=[first, Step("tt_done", data)],
                    hints=[Step("hint_tt_turn", data), Step("step_" + first.key, first.data)])
        p.add_mistake(a + b, "added")
        for near in (prod + table, prod - table, prod + n, prod - n):
            p.add_mistake(near, "neighbour_fact", nearly=True)
        return p
