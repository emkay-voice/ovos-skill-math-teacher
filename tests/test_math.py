"""The maths teacher: engines, texts, curriculum – and lessons played through."""
import random
from os.path import dirname, join

import pytest

from ovos_teacher_core import curriculum
from ovos_teacher_core.lesson import Lesson, Teacher
from ovos_teacher_core.progress import Progress
from ovos_teacher_core.skill import default_parse
from ovos_teacher_core.speech import AnswerReader, Renderer
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale

from ovos_skill_math_teacher.engines import all_engines
from ovos_skill_math_teacher.speech import MathSpeech

ROOT = dirname(dirname(__file__))
LOCALE, CURRICULUM = join(ROOT, "locale"), join(ROOT, "curriculum")
LANGS = ["en-US", "da-DK"]


def engines():
    es = all_engines()
    curriculum.load(CURRICULUM, es)
    return es


@pytest.mark.parametrize("engine", engines(), ids=lambda e: e.id)
def test_engine(engine):
    assert check_engine(engine, seeds=300) == []


def test_texts():
    assert check_dialogs(engines(), LOCALE, LANGS) == []
    assert check_locale(LOCALE, LANGS) == []


def test_curriculum():
    assert check_curriculum(CURRICULUM, all_engines()) == []


def test_levels_keep_their_knobs():
    by = {e.id: e for e in engines()}
    for seed in range(300):
        p = by["addition_facts"].generate("making_ten", seed)
        assert p.data["a"] < 10 and p.data["b"] < 10 and p.answer > 10
        p = by["column_addition"].generate("2_and_2_no_carry", seed)
        assert p.data["a"] % 10 + p.data["b"] % 10 < 10 and p.answer < 100
        p = by["times_tables"].generate("tables_7_8", seed)
        assert p.data["table"] in (7, 8)
        p = by["linear_equations"].generate("both_sides", seed)
        assert p.answer > 0


def speech(lang):
    words = Renderer(lang, [LOCALE])
    return MathSpeech(lang, words.line)


def test_numbers_and_equations_are_said():
    da, en = speech("da-DK"), speech("en-US")
    assert da.say(47, "a") == "syvogfyrre"
    assert da.say(-6, "x") == "minus seks"
    assert da.say(0.5, "x") == "nul komma fem"
    assert en.say(0.75, "x") == "zero point seven five"
    assert da.say([3, "x", "+", 4, "=", 19], "eq") == "tre x plus fire er lig med nitten"
    assert en.say([8, 9, 10], "count") == "eight, nine, ten"
    assert da.say("tens", "place") == "tierne"
    assert MathSpeech("da-DK", Renderer("da-DK", [LOCALE]).line, words=False).say(47, "a") == "47"


@pytest.mark.parametrize("said, heard", [("syvogfyrre", 47), ("47", 47), ("minus seks", -6),
                                         ("x er fem", 5), ("det er 3 x", 3), ("nul komma fem", 0.5)])
def test_danish_answers(said, heard):
    assert default_parse(said, None, "da-DK") == heard


def teacher(tmp_path, lang="da-DK", count=4):
    words = Renderer(lang, [LOCALE])
    say = lambda v, f, l: MathSpeech(l, words.line).say(v, f)
    return Teacher("math", {e.id: e for e in engines()}, Renderer(lang, [LOCALE], say, random.Random(2)),
                   AnswerReader(lang, default_parse, [LOCALE]), Progress(str(tmp_path / "l.json")),
                   practice_count=count)


def play(lesson, answer):
    said, turn = [], lesson.start()
    for _ in range(300):
        said.append(turn.lines)
        if lesson.done:
            return said
        turn = lesson.respond(answer(lesson))
    raise AssertionError("never ended")


@pytest.mark.parametrize("engine", [e.id for e in all_engines()])
@pytest.mark.parametrize("lang", LANGS)
def test_a_whole_lesson_in_each_language(tmp_path, engine, lang):
    t = teacher(tmp_path, lang)
    learner = t.progress.add("sofie", "g3")
    lesson = Lesson(t, learner, engine)
    play(lesson, lambda l: str(l.last_problem.answer))
    assert lesson.total == 4 and lesson.right == 4


def test_together_lets_the_learner_say_the_answer(tmp_path):
    """The steps that give the answer away wait until the learner has given it."""
    from ovos_number_parser import pronounce_number
    t = teacher(tmp_path)
    learner = t.progress.add("sofie", "g2")
    lesson = Lesson(t, learner, "addition_facts", level="within_100_no_carry")
    problems = []
    make = lesson.problem
    lesson.problem = lambda e, lvl: problems.append(make(e, lvl)) or problems[-1]
    turns = []
    turn = lesson.start()
    while not lesson.done:
        turns.append(turn.lines)
        turn = lesson.respond(str(lesson.last_problem.answer))
    together = problems[1]
    sum_said = pronounce_number(together.answer, "da-DK")
    finals = ("Så hvad er svaret?", "Hvad får vi så?", "Og svaret er?")   # together_final
    final = next(lines for lines in turns if lines[-1] in finals)
    assert not any(sum_said in line for line in final), final


def test_sums_are_first_on_a_line_then_set_out_in_columns():
    from ovos_skill_math_teacher.drawing import columns_svg, draw, set_out, state
    e = next(e for e in engines() if e.id == "column_addition")
    p = e.generate("3_and_3_carry", 5)
    assert len(p.drawing["states"]) == len(p.steps)
    board = {"title": p.display, "lines": [], "drawing": p.drawing, "step": -1, "ask_step": None, "solving": False}
    assert not set_out(board)                                     # read out: on a line
    assert draw(board) == __import__("ovos_teacher_core.board", fromlist=["svg"]).svg(board)
    assert set_out({**board, "solving": True})                    # to work it out: in columns
    assert state({**board, "solving": True})["done"] == 0
    first = state({**board, "step": 0})
    assert first["focus"] == 0 and first["done"] in (0, 1)        # the ones first
    full = state({**board, "step": len(p.steps)})
    assert full["done"] == len(str(p.answer)) and full["focus"] is None
    asked = state({**board, "ask_step": 0})
    assert asked["done"] == 0 and asked["focus"] == 0
    picture = columns_svg({**board, "step": len(p.steps)})
    for digit in str(p.answer):
        assert f">{digit}</text>" in picture


def test_carries_go_above_the_next_column():
    e = next(e for e in engines() if e.id == "column_addition")
    for seed in range(200):
        p = e.generate("3_and_3_carry", seed)
        a, b = p.drawing["rows"]
        carried, carry = [], 0
        for i in range(len(str(p.answer))):
            col = (a // 10 ** i) % 10 + (b // 10 ** i) % 10 + carry
            carry = col // 10
            if carry:
                carried.append(i + 1)
        assert p.drawing["states"][-1]["carries"] == carried
