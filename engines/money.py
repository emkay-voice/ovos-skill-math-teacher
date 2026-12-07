"""Money: change back. A comic costs 37 kroner and you pay with 100 – how
much do you get back?

Knobs: ``notes`` (what you pay with) and ``round_prices`` (prices in whole
tens only). Strategy taught: count up from the price, the way a shopkeeper
does – to the next whole ten, then the next whole hundred, then to what was
paid – and add the jumps.
"""
from ovos_teacher_core.engine import VOICE, Engine, Param, Problem, Step


def jumps(price, paid):
    """37 -> 100: [(37, 40), (40, 100)]."""
    out, at = [], price
    for size in (10, 100, 1000):
        nxt = -(-at // size) * size
        if at < nxt <= paid and nxt != at:
            out.append((at, nxt))
            at = nxt
    if at < paid:
        out.append((at, paid))
    return out


class Money(Engine):
    id = "money"
    grade_from, grade_to = "g1", "g5"
    voice_fit = VOICE
    params = [
        Param("notes", "list", default=[20], choices=[10, 20, 50, 100, 200, 500, 1000]),
        Param("round_prices", "bool", default=False),
    ]

    def make(self, params, rng):
        paid = rng.choice(params["notes"])
        while True:
            price = rng.randint(1, paid - 1)
            if params["round_prices"]:
                price = price // 10 * 10
            if 0 < price < paid:
                break
        ans = paid - price
        path = jumps(price, paid)
        data = {"price": price, "paid": paid, "answer": ans}
        steps = [Step("mo_jump", {**data, "up_from": a, "up_to": b, "jump": b - a}, ask=b - a, ask_key="mo_jump")
                 for a, b in path]
        if len(path) > 1:
            sum_ = []
            for a, b in path:
                sum_ += [b - a, "+"]
            data["sum"] = sum_[:-1] + ["=", ans]
            data["jumps"] = sum_[:-1]
            steps.append(Step("mo_join", data, ask=ans, ask_key="mo_join"))
        p = Problem(question="money_change", data=data, answer=ans, display=f"{paid} − {price} = ?",
                    steps=steps, hints=[Step("hint_mo", {**data, "first": path[0][1]})])
        if len(path) > 1:
            p.add_mistake(ans - (path[0][1] - path[0][0]), "forgot_first_jump", nearly=True)
            p.add_mistake(ans + 10 if price % 10 else None, "counted_a_ten_too_many", nearly=True)
        p.add_mistake(price, "said_the_price")
        return p
