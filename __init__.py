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

from .drawing import draw
from .engines import all_engines
from .speech import MathSpeech


class MathTeacherSkill(TeacherSkill):
    teacher_id = "math"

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
        # sums set out in columns, filled in as they are worked out
        return draw(board)

    def write_value(self, value, field, lang):
        return MathSpeech(lang, self._word_line(lang)).write(value, field)

    def _word_line(self, lang):
        """The words for numbers and equations ("plus", "enerne"), per language."""
        if not hasattr(self, "_words"):
            self._words = {}
        if lang not in self._words:
            self._words[lang] = Renderer(lang, [join(self.res_dir, "locale")])
        return self._words[lang].line
