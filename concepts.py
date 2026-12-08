"""Words a learner may ask about – "hvad er en nævner?" – and the topic whose
example shows it. The explanations are the ``concept_<name>`` dialogs, the
words that ask for them ``concept_<name>.voc``."""
import re

CONCEPTS = {
    "numerator": "fraction_shapes", "denominator": "fraction_shapes", "fraction": "fraction_shapes",
    "common_denominator": "fraction_ops", "simplify": "fraction_ops",
    "decimal": "decimals", "percent": "percentages",
    "prime": "primes", "even_odd": "odd_even", "factor": "times_tables", "product": "times_tables",
    "sum": "addition_facts", "difference": "subtraction_facts", "quotient": "division_facts",
    "remainder": "short_division", "carry": "column_addition", "borrow": "column_subtraction",
    "place_value": "place_value", "rounding": "rounding", "estimate": "estimating",
    "negative": "negatives", "order_of_operations": "order_of_operations", "brackets": "order_of_operations",
    "equation": "linear_equations", "unknown": "linear_equations",
    "square_number": "powers_roots", "square_root": "powers_roots", "power": "powers_roots",
    "perimeter": "area_perimeter", "area": "area_perimeter",
    "angle": "angles", "right_angle": "angles", "acute": "angles", "obtuse": "angles",
    "mean": "averages", "median": "averages", "mode": "averages", "range": "averages",
    "bar_chart": "charts", "number_line": "number_line",
    "symmetry": "symmetry", "pie_chart": "pie_charts", "scale": "scale", "venn_diagram": "venn",
}


def find(utterance: str, phrases):
    """(concept, engine) for the word asked about – the longest phrase wins,
    so "fællesnævner" isn't taken for "nævner"."""
    low = f" {(utterance or '').lower()} "
    best, best_len = None, 0
    for name, engine in CONCEPTS.items():
        for phrase in phrases(f"concept_{name}") or []:
            p = phrase.lower().strip()
            if p and len(p) > best_len and re.search(rf"(?<!\w){re.escape(p)}(?!\w)", low):
                best, best_len = (name, engine), len(p)
    return best
