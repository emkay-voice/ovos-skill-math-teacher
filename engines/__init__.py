"""The maths teacher's engines, one module per kind of problem.

A new kind of problem = a new module here with an ``Engine`` subclass, its
levels in ``curriculum/levels/<id>.yaml`` and its dialogs in ``locale/``.
"""
from .addition_facts import AdditionFacts
from .column_addition import ColumnAddition
from .column_subtraction import ColumnSubtraction
from .division_facts import DivisionFacts
from .doubles_halves import DoublesHalves
from .linear_equations import LinearEquations
from .number_bonds import NumberBonds
from .place_value import PlaceValue
from .subtraction_facts import SubtractionFacts
from .times_tables import TimesTables


def all_engines():
    return [PlaceValue(), AdditionFacts(), SubtractionFacts(), NumberBonds(), DoublesHalves(),
            ColumnAddition(), ColumnSubtraction(), TimesTables(), DivisionFacts(), LinearEquations()]
