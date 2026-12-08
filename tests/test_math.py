"""The maths teacher: engines, texts, curriculum – and lessons played through."""
import os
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
from ovos_skill_math_teacher.speech import MathSpeech, parse_answer

ROOT = dirname(dirname(__file__))
LOCALE, CURRICULUM = join(ROOT, "locale"), join(ROOT, "curriculum")
LANGS = ["en-US", "da-DK", "de-DE", "ca-ES", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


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


def phrases(lang, name):
    path = os.path.join(LOCALE, lang, name + ".voc")
    return [l.strip() for l in open(path) if l.strip()] if os.path.exists(path) else []


def said_answer(lang):
    """The right answer, said as a child would."""
    def say(lesson):
        a = lesson.last_problem.answer
        if isinstance(a, list):
            return ", ".join(str(n) for n in a)
        if lesson.last_problem.question == "ratio_simplify":       # "2 til 3"
            return a.replace(":", " til " if lang[:2] in ("da", "nb") else " to ")
        if isinstance(a, str) and ":" in a:          # a time, said in words: "kvart over tre"
            return speech(lang).clock_words(a)
        if isinstance(a, str) and "/" in a:          # a fraction, said in words: "tre fjerdedele"
            said = phrases(lang, "frac_" + a.replace("/", "_"))
            return said[0] if said else speech(lang).fraction(a)
        if isinstance(a, str):
            return phrases(lang, f"choice_{a}")[0]
        return str(a)
    return say


def teacher(tmp_path, lang="da-DK", count=4):
    words = Renderer(lang, [LOCALE])
    say = lambda v, f, l: MathSpeech(l, words.line).say(v, f)
    write = lambda v, f, l: MathSpeech(l, words.line).write(v, f)
    return Teacher("math", {e.id: e for e in engines()}, Renderer(lang, [LOCALE], say, random.Random(2), write),
                   AnswerReader(lang, lambda u, p, l: parse_answer(u, p, l, lambda n: phrases(l, n)), [LOCALE]), Progress(str(tmp_path / "l.json")),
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
    play(lesson, said_answer(lang))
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


def test_patterns_choices_and_lists_are_said():
    da, en = speech("da-DK"), speech("en-US")
    assert da.say([5, 10, None, 20], "seq") == "fem, ti, hvad, tyve"
    assert da.write([5, 10, None, 20], "seq") == "5, 10, __, 20"
    assert en.say("even", "kind") == "even" and da.say("odd", "answer") == "ulige"
    assert da.say(100, "to") == "hundrede"


@pytest.mark.parametrize("said, heard", [("17, 35, 42", [17, 35, 42]), ("sytten femogtredive toogfyrre", [17, 35, 42]),
                                         ("467 638 668", [467, 638, 668])])
def test_orders_are_heard(said, heard):
    from ovos_teacher_core.engine import ORDER, Problem
    p = Problem(question="ord", data={}, answer=heard, kind=ORDER)
    assert parse_answer(said, p, "da-DK", lambda n: phrases("da-DK", n)) == heard


@pytest.mark.parametrize("lang, said, heard", [("da-DK", "det er ulige", "odd"), ("da-DK", "lige", "even"),
                                               ("en-US", "it's odd", "odd"), ("en-US", "even", "even")])
def test_choices_are_heard(lang, said, heard):
    from ovos_teacher_core.engine import CHOICE, Problem
    p = Problem(question="oe", data={}, answer="odd", kind=CHOICE, choices=["even", "odd"])
    assert parse_answer(said, p, lang, lambda n: phrases(lang, n)) == heard


def test_a_pattern_is_written_with_a_gap(tmp_path):
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g2"), "number_patterns").start()
    board = turn.boards[-1]
    assert "__" in board["title"]
    assert not any("None" in line for line in [board["title"], *board["lines"]])


def test_fractions_are_written_stacked_and_titles_in_the_language(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g5"), "fractions_of_amounts").start()
    board = turn.boards[-1]
    assert " af " in board["title"]                     # written the Danish way, not "3/4 · 20"
    svg = draw(board, {})
    assert "<line" in svg and "/" not in svg.split("</text>")[0].split(">")[-1]


def test_time_is_shown_on_clock_faces(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g4"), "clock_time").start()
    board = turn.boards[-1]
    assert "." in board["title"] and ":" not in board["title"]   # 14.35 in Danish
    svg = draw(board, {})
    assert svg.count("<circle") >= 4 and ">12</text>" in svg


def _phrases(lang):
    return lambda name: phrases(lang, name)


@pytest.mark.parametrize("lang, said, eid, answer", [
    ("da-DK", "hjælp mig med regnestykket 47 plus 38", "addition_facts", 85),
    ("da-DK", "hvordan regner man 8 plus 5", "addition_facts", 13),
    ("da-DK", "hvordan regner man 356 plus 278", "column_addition", 634),
    ("da-DK", "hvordan regner man otteogfyrre minus nitten", "subtraction_facts", 29),
    ("da-DK", "hvordan regner man 432 minus 211", "column_subtraction", 221),
    ("da-DK", "hvordan regner man syv gange otte", "times_tables", 56),
    ("da-DK", "hvordan regner man 56 divideret med 8", "division_facts", 7),
    ("da-DK", "hvordan regner man 15 procent af 80", "percentages", 12),
    ("en-US", "how do i work out 9 times 7", "times_tables", 63),
    ("da-DK", "hvordan regner man 347 gange 6", "long_multiplication", 2082),
    ("da-DK", "hvordan regner man 847 divideret med 7", "short_division", 121),
    ("da-DK", "hvordan regner man 47 gange 23", "long_multiplication", 1081),
    ("da-DK", "hvordan regner man 864 divideret med 12", "short_division", 72),
    ("da-DK", "hvordan løser man 3x plus 5 er lig med 20", "linear_equations", 5),
    ("da-DK", "tre x plus fem lig med tyve", "linear_equations", 5),
    ("da-DK", "2x + 3 = x + 9", "linear_equations", 6),
    ("en-US", "how do I solve 5x - 3 = 2x + 9", "linear_equations", 4),
    ("da-DK", "hvad er to tredjedele plus en sjettedel", "fraction_ops", "5/6"),
    ("da-DK", "hvad er 3/4 minus 1/3", "fraction_ops", "5/12"),
    ("en-US", "what is a half plus a quarter", "fraction_ops", "3/4"),
    ("da-DK", "hvad er 3,5 plus 1,25", "decimals", 4.75),
    ("da-DK", "hvad er tre komma fem plus en komma to fem", "decimals", 4.75),
    ("da-DK", "hvad er 4,7 gange 10", "decimals", 47),
    ("da-DK", "hvordan regner man 3 plus 4 gange 2", "order_of_operations", 11),
    ("da-DK", "parentes 4 plus 6 slut parentes gange 3", "order_of_operations", 30),
    ("da-DK", "hvad er 2/3 af 12", "fractions_of_amounts", 8),
    ("da-DK", "hvad er gennemsnittet af 4, 8 og 12", "averages", 8),
    ("da-DK", "hvad er medianen af 3, 9, 4 og 7", "averages", 5.5),
    ("en-US", "what is the average of 3, 5 and 10", "averages", 6),
    ("da-DK", "er 91 et primtal", "primes", "no"),
    ("en-US", "is 97 a prime number", "primes", "yes"),
    ("da-DK", "rund 347 af til nærmeste ti", "rounding", 350),
    ("da-DK", "afrund 3,47 til nærmeste hele tal", "rounding_decimals", 3),
    ("da-DK", "hvor mange dage er der i april", "calendar", 30),
    ("da-DK", "hvor mange symmetriakser har et kvadrat", "symmetry", 4),
    ("en-US", "how many lines of symmetry does a hexagon have", "symmetry", 6),
    ("en-US", "how many days are there in february", "calendar", 28),
    ("da-DK", "afrund 3,47 til en decimal", "rounding_decimals", 3.5),
    ("en-US", "round 2.346 to two decimal places", "rounding_decimals", 2.35),
    ("da-DK", "hvad er arealet af et rektangel på 8 gange 5 centimeter", "area_perimeter", 40),
    ("da-DK", "hvad er omkredsen af et rektangel der er 8 og 5 meter", "area_perimeter", 26),
    ("da-DK", "arealet af en trekant med grundlinje 6 og højde 4", "area_perimeter", 12),
    ("da-DK", "et rektangel har arealet 24 og den ene side er 6 hvor lang er den anden side", "area_perimeter", 4),
    ("da-DK", "hvor mange centimeter er 3 meter", "units", 300),
    ("da-DK", "hvor mange procent er 15 af 60", "percent_conversions", 25),
    ("da-DK", "forkort forholdet 6 til 9", "ratios", "2:3"),
    ("da-DK", "hvad er sandsynligheden for at slå en sekser", "probability", "1/6"),
    ("da-DK", "hvad er rumfanget af en kasse der er 5 cm lang 4 cm bred og 3 cm høj", "volume", 60),
    ("da-DK", "en kasse rummer 60 kubikcentimeter og er 5 cm lang og 4 cm bred hvor høj er den", "volume", 3),
    ("da-DK", "en pose har 3 røde og 5 blå kugler hvad er sandsynligheden for at trække en rød", "probability", "3/8"),
    ("en-US", "what is the probability of rolling an even number", "probability", "1/2"),
    ("da-DK", "del 20 i forholdet 2 til 3", "ratios", 8),
    ("en-US", "share 35 in the ratio 3 to 4", "ratios", 15),
    ("da-DK", "hvad er størst, 2/3 eller 3/4", "fraction_ops", "3/4"),
    ("da-DK", "hvad er størst to tredjedele eller fem ottendedele", "fraction_ops", "2/3"),
    ("da-DK", "hvad er 2/3 gange 6", "fraction_ops", "4"),
    ("da-DK", "hvad er tre fjerdedele gange to tredjedele", "fraction_ops", "1/2"),
    ("da-DK", "hvor mange procent er tre fjerdedele", "percent_conversions", 75),
    ("da-DK", "hvor mange procent er 0,35", "percent_conversions", 35),
    ("en-US", "what percent is 9 of 36", "percent_conversions", 25),
    ("da-DK", "hvor mange kilo er 4000 gram", "units", 4),
    ("en-US", "how many grams is 4 kilograms", "units", 4000),
    ("da-DK", "jeg betaler med 100 kroner for en bog der koster 37 kroner hvor mange penge får jeg tilbage", "money", 63),
    ("da-DK", "hvor lang tid er der fra 14.35 til 15.10", "clock_time", 35),
    ("da-DK", "Peter har 12 æbler og giver 5 til Ida hvor mange har han tilbage", "word_problems", 7),
    ("da-DK", "der er 4 poser med 6 bolsjer i hver hvor mange bolsjer er der i alt", "word_problems", 24),
    ("da-DK", "24 kager deles ligeligt mellem 6 børn hvor mange får hver", "word_problems", 4),
    ("en-US", "Tom has 15 apples and eats 4 how many are left", "word_problems", 11),
    ("da-DK", "hvor lang tid er der fra kvart over to til halv fire", "clock_time", 75),
    ("da-DK", "hvad er 7 i anden", "powers_roots", 49),
    ("da-DK", "hvordan finder man kvadratroden af 144", "powers_roots", 12),
    ("en-US", "how do i work out 4 cubed", "powers_roots", 64),
    ("en-US", "what is the cube root of 27", "powers_roots", 3),
])
def test_homework_finds_the_engine_and_the_very_problem(lang, said, eid, answer):
    from ovos_skill_math_teacher import homework
    found = homework.find(said, lang, {e.id: e for e in engines()}, _phrases(lang))
    assert found and found[0] == eid and found[1].answer == answer and found[1].level


def test_homework_it_cannot_do_yet():
    from ovos_skill_math_teacher import homework
    E = {e.id: e for e in engines()}
    assert homework.find("hvordan regner man 2345 gange 678", "da-DK", E, _phrases("da-DK")) is None
    assert homework.find("hvordan regner man det", "da-DK", E, _phrases("da-DK")) is None


def test_the_number_line_is_drawn_with_its_arrow(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g1"), "number_line").start()
    first, last = draw(turn.boards[2], {}), draw(turn.boards[-1], {})
    assert ">?</text>" in first and "<path" in first



@pytest.mark.parametrize("lang, time, words", [
    ("da-DK", "3:00", "tre"), ("da-DK", "3:15", "kvart over tre"), ("da-DK", "3:30", "halv fire"),
    ("da-DK", "3:45", "kvart i fire"), ("da-DK", "3:50", "ti minutter i fire"), ("da-DK", "12:30", "halv et"),
    ("en-US", "3:30", "half past three"), ("en-US", "3:45", "quarter to four"), ("en-US", "7:00", "seven o'clock"),
])
def test_the_time_is_said_and_heard_the_way_people_say_it(lang, time, words):
    from ovos_skill_math_teacher.speech import clock_in
    assert speech(lang).clock_words(time) == words
    assert clock_in(words, lang) == time


@pytest.mark.parametrize("lang", LANGS)
def test_every_language_hears_the_time_it_says(lang):
    from ovos_skill_math_teacher.speech import clock_in
    for time in (f"{h}:{m:02d}" for h in range(1, 13) for m in range(60)):
        assert clock_in(speech(lang).clock_words(time), lang) == time


@pytest.mark.parametrize("lang, time, words", [
    ("es-ES", "1:15", "la una y cuarto"), ("es-ES", "3:15", "las tres y cuarto"),
    ("fr-FR", "1:30", "une heure et demie"), ("it-IT", "12:45", "l'una meno un quarto"),
    ("de-DE", "1:00", "ein Uhr"), ("pt-BR", "12:50", "dez para a uma"),
])
def test_one_o_clock_is_said_its_own_way(lang, time, words):
    assert speech(lang).clock_words(time) == words


def test_reading_the_clock_draws_one_big_face(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g2"), "clock_reading").start()
    svg = draw(turn.boards[-1], {})
    assert ">12</text>" in svg and svg.count("<line") > 60



@pytest.mark.parametrize("lang, said, frac", [
    ("da-DK", "tre fjerdedele", "3/4"), ("da-DK", "det er en fjerdedel", "1/4"), ("da-DK", "halvdelen", "1/2"),
    ("da-DK", "to tredjedele", "2/3"), ("da-DK", "3/4", "3/4"), ("da-DK", "tre ud af fire", "3/4"),
    ("en-US", "three quarters", "3/4"), ("en-US", "a half", "1/2"), ("en-US", "two fifths", "2/5"),
])
def test_fractions_are_heard(lang, said, frac):
    from ovos_skill_math_teacher.speech import fraction_in
    assert fraction_in(said, lang, lambda n: phrases(lang, n)) == frac


def test_a_fraction_shape_is_drawn_and_its_fraction_built(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g2"), "fraction_shapes").start()
    svgs = [draw(b, {}) for b in turn.boards]
    assert any(">?</text>" in s for s in svgs) and "<path" in svgs[-1] or "<rect" in svgs[-1]


def test_angles_are_drawn_with_a_question_mark_until_worked_out(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g5"), "angles").start()
    svgs = [draw(b, {}) for b in turn.boards]
    assert any(">?</text>" in s for s in svgs)
    assert any("°</text>" in s for s in svgs)


@pytest.mark.parametrize("lang,said,kind", [
    ("da-DK", "det er en stump vinkel", "obtuse"), ("da-DK", "ret", "right"),
    ("en-US", "an acute angle", "acute"), ("en-US", "it's reflex", "reflex")])
def test_kinds_of_angles_are_heard(lang, said, kind):
    from ovos_teacher_core.engine import CHOICE, Problem
    p = Problem(question="angle_name", data={}, answer=kind, kind=CHOICE,
                choices=["acute", "right", "obtuse", "straight", "reflex"])
    assert parse_answer(said, p, lang, lambda n: phrases(lang, n)) == kind


def test_a_bar_chart_is_drawn_with_the_names_in_the_language(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    from ovos_skill_math_teacher.engines.charts import ITEMS
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g4"), "charts").start()
    labels = {f"choice_{i}": phrases("da-DK", f"choice_{i}")[0] for i in ITEMS}
    svgs = [draw(b, labels) for b in turn.boards if (b.get("drawing") or {}).get("kind") == "bar_chart"]
    assert svgs and any(name in svgs[0] for name in ("æbler", "hunde", "fodbold", "katte", "bananer", "svømning",
                                                     "pærer", "kaniner", "håndbold", "appelsiner", "fisk", "dans",
                                                     "blommer", "hamstere", "ridning"))


def test_area_is_drawn_to_scale_and_said_with_its_unit(tmp_path):
    from ovos_skill_math_teacher.drawing import draw
    t = teacher(tmp_path, "da-DK", count=1)
    turn = Lesson(t, t.progress.add("sofie", "g4"), "area_perimeter").start()
    assert any("centimeter" in l or " meter" in l for l in turn.lines)
    svgs = [draw(b, {}) for b in turn.boards if (b.get("drawing") or {}).get("kind") == "rect"]
    assert svgs and any(" cm</text>" in s or " m</text>" in s for s in svgs)


@pytest.mark.parametrize("lang, said, concept", [
    ("da-DK", "hvad er en nævner", "denominator"), ("da-DK", "hvad betyder fællesnævner", "common_denominator"),
    ("da-DK", "hvad er et primtal", "prime"), ("da-DK", "hvad er mente", "carry"),
    ("da-DK", "forklar mig hvad en ret vinkel er", "right_angle"), ("en-US", "what is the median", "median"),
    ("en-US", "what does denominator mean", "denominator")])
def test_words_are_explained(lang, said, concept):
    from ovos_skill_math_teacher import concepts
    found = concepts.find(said, _phrases(lang))
    assert found and found[0] == concept and found[1] in {e.id for e in engines()}


def test_every_word_has_its_explanation():
    from ovos_skill_math_teacher.concepts import CONCEPTS
    for lang in ("da-DK", "en-US"):
        for name in CONCEPTS:
            assert phrases(lang, f"concept_{name}"), f"{lang}: concept_{name}"


@pytest.mark.parametrize("lang, said, shape", [("da-DK", "det er en sekskant", "hexagon"), ("da-DK", "kvadrat", "square"),
                                               ("en-US", "a cylinder", "cylinder"), ("da-DK", "en kegle", "cone")])
def test_shapes_are_heard(lang, said, shape):
    from ovos_teacher_core.engine import CHOICE, Problem
    from ovos_skill_math_teacher.engines.shapes import FLAT, SOLID
    p = Problem(question="shape_name", data={}, answer=shape, kind=CHOICE, choices=list(FLAT) + list(SOLID))
    assert parse_answer(said, p, lang, lambda n: phrases(lang, n)) == shape


def test_symmetry_and_pie_charts():
    from ovos_skill_math_teacher.engines.pie_charts import PieCharts
    from ovos_skill_math_teacher.engines.symmetry import Symmetry
    assert Symmetry().lines("square").answer == 4
    assert Symmetry().lines("rectangle").answer == 2
    assert Symmetry().mirror(6, 3).answer == 9
    assert Symmetry().complete(6, [(2, 1), (3, 1), (4, 2)], [(2, 1)]).answer == 2
    pie = PieCharts()
    assert pie.fraction("fruit", ["apples", "pears"], ["3/4", "1/4"], 40, 0).answer == 30
    assert pie.percent("pets", ["dogs", "cats", "fish"], [50, 25, 25], 200, 1).answer == 50
    assert pie.missing("pets", ["dogs", "cats", "fish"], [40, 35, 25], 2).answer == 25
    assert pie.biggest("fruit", ["apples", "pears", "plums"], [20, 50, 30]).answer == "pears"


def test_arrays_and_scale():
    from ovos_skill_math_teacher.engines.arrays import Arrays
    from ovos_skill_math_teacher.engines.scale import Scale
    assert Arrays().count(3, 4).answer == 12 and Arrays().rows(3, 4).answer == 3 and Arrays().turn(2, 5).answer == 10
    assert Scale().map(1000, 7).answer == 70 and Scale().map(100000, 3).answer == 3
    assert Scale().back(10000, 4).answer == 4 and Scale().model(20, 5).answer == 100 and Scale().enlarge(5, 3).answer == 15


def test_counting_and_venn():
    from ovos_skill_math_teacher.engines.counting import Counting
    from ovos_skill_math_teacher.engines.venn import Venn
    c = Counting()
    assert c.count(7, "red").answer == 7 and c.one_more(4, "blue").answer == 5 and c.one_less(4, "blue").answer == 3
    assert c.make_ten(6, "green").answer == 4
    v = Venn()
    assert v.ring("football", "swimming", 5, 3, 4, 2).answer == 8
    assert v.only("football", "swimming", 5, 3, 4, 2).answer == 5
    assert v.both("football", "swimming", 5, 3, 4, 2).answer == 3
    assert v.neither("football", "swimming", 5, 3, 4, 2).answer == 2


def test_powers_with_a_minus():
    from ovos_skill_math_teacher.engines.powers_roots import PowersRoots
    e = PowersRoots()
    assert e.signed(3, 2, True).answer == 9 and e.signed(3, 2, False).answer == -9
    assert e.signed(2, 3, True).answer == -8 and e.signed(2, 3, False).answer == -8


def test_rates_and_surface_area():
    from ovos_skill_math_teacher.engines.rates import Rates
    from ovos_skill_math_teacher.engines.volume import Volume
    r = Rates()
    assert r.distance(60, 3).answer == 180 and r.time(150, 50).answer == 3
    assert r.per_one(36, 4).answer == 9 and r.for_many(7, 5).answer == 35
    assert Volume().build("surface", 2, 3, 4).answer == 52


def test_without_a_screen_the_picture_topics_are_left_out():
    from ovos_skill_math_teacher.engines import all_engines
    from ovos_teacher_core import curriculum as cur
    from os.path import dirname, join
    import ovos_skill_math_teacher as pkg
    engines = all_engines()
    cur.load(join(dirname(pkg.__file__), "curriculum"), engines)
    by_id = {e.id: e for e in engines}
    assert not by_id["charts"].usable_levels(False) and not by_id["clock_reading"].usable_levels(False)
    assert by_id["pie_charts"].usable_levels(False) and by_id["symmetry"].usable_levels(False)
    assert len(by_id["times_tables"].usable_levels(False)) == len(by_id["times_tables"].levels)
