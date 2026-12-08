"""The maths teacher: from counting in pre-school to equations in grade 9.

Built on ovos-teacher-core, which does the teaching – the lesson (I show you,
we do one together, you practise), quick practice, the quiz, levels, reviews
and learners. This skill brings the maths: the engines, how numbers and
equations are said, and the curriculum.
"""
from os.path import dirname, join

from ovos_teacher_core.skill import TeacherSkill
from ovos_teacher_core.speech import Renderer
from ovos_utils.process_utils import RuntimeRequirements
from ovos_utils import classproperty

from .drawing import PLACES, draw
from . import concepts
from .engines import all_engines
from .drawing import label_choices
from . import homework
from .speech import MathSpeech, parse_answer


class MathTeacherSkill(TeacherSkill):
    teacher_id = "math"
    # Emkay's calculator and its practice skills: the teacher does their job –
    # it answers sums itself (and offers to show how) and practises the same
    REPLACES = ("ovos-skill-calculator.emkay-voice", "ovos-skill-math-practice.emkay-voice",
                "ovos-skill-geometry-practice.emkay-voice")
    # "teach me plus": in your head (on a line) or set out in columns
    topic_groups = {"plus": ["addition_facts", "column_addition"],
                    "minus": ["subtraction_facts", "column_subtraction"],
                    "fractions": ["fraction_shapes", "fractions_of_amounts", "fraction_ops"]}

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: no network needed at any time
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    def make_engines(self):
        return all_engines()

    def say_value(self, value, field, lang):
        speech = MathSpeech(lang, self._word_line(lang), self.settings.get("numbers_as_words", True))
        return speech.say(value, field)

    def draw_board(self, board):
        # sums set out in columns, filled in as they are worked out, with
        # the places' short names over the columns (E, T, H)
        line = self._word_line(self.lang)
        labels = {p: line(f"label_{p}") for p in PLACES}
        labels.update({f"choice_{i}": line(f"choice_{i}") for i in label_choices()})  # charts, calendars
        return draw(board, labels)

    def homework_problem(self, utterance):
        # "hjælp mig med 47 plus 38": the engine that teaches it, with those numbers
        return homework.find(utterance, self.lang, self.engines, lambda name: self.voc_list(name, lang=self.lang))

    def concept(self, utterance):
        # "hvad er en nævner": the word explained, and an example from its topic
        return concepts.find(utterance, lambda name: self.voc_list(name, lang=self.lang))

    def parse_answer(self, utterance, problem, lang):
        # numbers, a list of numbers (ordering), or a choice (odd or even)
        return parse_answer(utterance, problem, lang, lambda name: self.voc_list(name, lang=lang))

    def write_value(self, value, field, lang):
        return MathSpeech(lang, self._word_line(lang)).write(value, field)

    def _word_line(self, lang):
        """The words for numbers and equations ("plus", "enerne"), per language."""
        if not hasattr(self, "_words"):
            self._words = {}
        if lang not in self._words:
            self._words[lang] = Renderer(lang, [join(self.res_dir, "locale")])
        return self._words[lang].line
