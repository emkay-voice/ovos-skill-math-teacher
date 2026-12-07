"""The skill on a fake bus: a learner, a lesson, the panel."""
import pytest
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_math_teacher import MathTeacherSkill


@pytest.fixture
def skill(tmp_path, monkeypatch):
    MathTeacherSkill.__del__ = lambda self: None
    s = MathTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-math-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers = [], []
    s.speak = lambda text, *a, **k: s.said.append(text)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None   # what reaches the lesson (converse)
    s.gui = None
    yield s
    s.shutdown()


def lang(monkeypatch, value):
    monkeypatch.setattr(MathTeacherSkill, "lang", property(lambda self: value))


def test_a_danish_lesson_in_times_tables(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    skill.answers = ["jeg hedder Sofie", "jeg går i 3. klasse"] + ["ved ikke"] * 12
    skill.handle_lesson(Message("x", {"utterance": "lær mig tabeller", "topic": "tabeller"}))
    text = " ".join(t for t in skill.said if t)
    assert "Sofie" in text and "gange" in text
    learner = skill.progress.learner()
    assert learner["grade"] == "g3"
    assert skill.progress.tried(learner, "math", "times_tables") > 0


def test_topics_are_found_in_what_is_said(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert skill.topic_in("lær mig plus i opstilling") == "column_addition"
    assert skill.topic_in("jeg vil øve hovedregning") == "addition_facts"
    assert skill.topic_in("jeg vil øve plusstykker") is None          # plus: in your head or set out?
    assert skill.topic_in("lær mig om enere og tiere") == "place_value"
    assert skill.topic_in("lad os øve ligninger") == "linear_equations"
    lang(monkeypatch, "en-US")
    assert skill.topic_in("teach me the times tables") == "times_tables"
    assert skill.topic_in("number bonds please") == "number_bonds"


def test_without_a_topic_the_grade_decides(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    learner = skill.progress.add("emil", "g7")
    eid, level, mode = skill.choose(learner)
    assert eid == "linear_equations" and mode == "lesson"


def test_numbers_can_be_digits(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert skill.say_value(47, "a", "da-DK") == "syvogfyrre"
    skill.settings["numbers_as_words"] = False
    assert skill.say_value(47, "a", "da-DK") == "47"


def test_plus_is_in_your_head_or_set_out(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    older = skill.progress.add("emil", "g4")
    assert skill.engine_for("lær mig plus", older) == "column_addition"   # set out, in his grade
    young = skill.progress.add("ida", "g1")
    skill.answers = ["i hovedet"]
    assert skill.engine_for("lær mig plusstykker", young) == "addition_facts"
    assert skill.said[-1] == "Vil du regne i hovedet, eller vil du stille op?"


def test_explain_again_from_the_start(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    skill.progress.add("emil", "g5")
    runs = []
    monkeypatch.setattr(skill, "run", lambda session: runs.append(session))
    skill.handle_explain(Message("x", {"utterance": "forklar mig plus i opstilling igen", "topic": "plus i opstilling"}))
    assert runs[0].mode == "explain" and runs[0].engine.id == "column_addition"
    assert runs[0].level == "5_and_4_mixed"
    skill.handle_explain(Message("x", {"utterance": "forklar mig plus i opstilling fra start", "topic": "plus i opstilling"}))
    assert runs[1].level == "2_and_1_no_carry"
