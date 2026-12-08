"""The maths teacher's engines, one module per kind of problem.

A new kind of problem = a new module here with an ``Engine`` subclass, its
levels in ``curriculum/levels/<id>.yaml`` and its dialogs in ``locale/``.
"""
from .addition_facts import AdditionFacts
from .column_addition import ColumnAddition
from .comparing import Comparing, Ordering
from .counting import Counting
from .angles import Angles
from .area_perimeter import AreaPerimeter
from .calendar import Calendar
from .charts import Charts
from .averages import Averages
from .arrays import Arrays
from .clock_reading import ClockReading
from .clock_time import ClockTime
from .column_subtraction import ColumnSubtraction
from .decimals import Decimals
from .division_facts import DivisionFacts
from .doubles_halves import DoublesHalves
from .estimating import Estimating
from .fraction_ops import FractionOps
from .fraction_shapes import FractionShapes
from .fractions_of_amounts import FractionsOfAmounts
from .linear_equations import LinearEquations
from .long_multiplication import LongMultiplication
from .missing_numbers import MissingNumbers
from .money import Money
from .negatives import Negatives
from .number_bonds import NumberBonds
from .number_line import NumberLine
from .number_patterns import NumberPatterns
from .odd_even import OddEven
from .order_of_operations import OrderOfOperations
from .percent_conversions import PercentConversions
from .percentages import Percentages
from .pie_charts import PieCharts
from .powers_roots import PowersRoots
from .primes import Primes
from .place_value import PlaceValue
from .probability import Probability
from .ratios import Ratios
from .rates import Rates
from .rounding import Rounding
from .rounding_decimals import RoundingDecimals
from .scale import Scale
from .shapes import Shapes
from .short_division import ShortDivision
from .symmetry import Symmetry
from .subtraction_facts import SubtractionFacts
from .times_tables import TimesTables
from .units import Units
from .venn import Venn
from .volume import Volume
from .word_problems import WordProblems


def all_engines():
    return [Counting(), PlaceValue(), Comparing(), Ordering(), NumberPatterns(), NumberLine(), OddEven(), Rounding(), Estimating(),
            AdditionFacts(), SubtractionFacts(), NumberBonds(), DoublesHalves(), MissingNumbers(),
            ColumnAddition(), ColumnSubtraction(), Arrays(), TimesTables(), LongMultiplication(), DivisionFacts(), ShortDivision(),
            WordProblems(), Money(), ClockReading(), ClockTime(), Calendar(), FractionShapes(), FractionsOfAmounts(), FractionOps(), Decimals(), RoundingDecimals(), Units(), Scale(), Negatives(),
            OrderOfOperations(), Percentages(), PercentConversions(), Ratios(), Rates(), Probability(), Charts(), PieCharts(), Venn(), Averages(), Primes(), PowersRoots(), Shapes(), Symmetry(), Angles(), AreaPerimeter(), Volume(), LinearEquations()]
