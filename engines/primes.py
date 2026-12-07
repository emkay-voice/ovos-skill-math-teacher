"""Prime numbers: is 91 a prime?

Knobs: ``max`` (how big the numbers are). Strategy taught: a prime can only
be divided by 1 and itself. Try dividing by the primes 2, 3, 5, 7 … – only
up to where the divisor times itself is bigger than the number. If one goes
up, it is not a prime.
"""
from ovos_teacher_core.engine import VOICE, CHOICE, Engine, Param, Problem, Step

SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]


def smallest_factor(n):
    for p in SMALL_PRIMES:
        if p * p > n:
            return None
        if n % p == 0:
            return p
    return None


class Primes(Engine):
    id = "primes"
    grade_from, grade_to = "g5", "g8"
    voice_fit = VOICE
    params = [Param("max", "int", default=20, min=10, max=900)]

    def make(self, params, rng):
        while True:
            n = rng.randint(2, params["max"])
            d = smallest_factor(n)
            prime = d is None
            # half primes, half not; and the tricky odd ones (9, 21, 91) count as "not"
            if rng.random() < 0.5 and not prime:
                continue
            break
        return self.build(n)

    def for_values(self, n):
        """Is the number the learner said a prime?"""
        if not isinstance(n, int) or not 2 <= n < 961:
            return None
        return self.build(n)

    def build(self, n):
        d = smallest_factor(n)
        prime = d is None
        tried = [p for p in SMALL_PRIMES if p * p <= n]
        limit = next(p for p in SMALL_PRIMES if p * p > n)
        data = {"n": n, "tried": tried or [n], "limit": limit}
        if prime:
            key = "pr_small_prime" if not tried else "pr_none_go"
            steps = [Step(key, data)]
            ans, question = "yes", "prime_yes"
        else:
            q = n // d
            data.update(d=d, q=q)
            steps = [Step("pr_found", data, ask=q, ask_key="pr_found")]
            ans, question = "no", "prime_no"
        data["answer"] = ans
        p = Problem(question=question, data=data, answer=ans, kind=CHOICE, choices=["yes", "no"],
                    display=f"{n}?", steps=steps, hints=[Step("hint_pr", data)])
        if not prime and n % 2:
            p.add_mistake("yes", "odd_is_not_always_prime")
        elif not prime:
            p.add_mistake("yes", "even_is_not_prime")
        else:
            p.add_mistake("no", "prime_said_no")
        return p
