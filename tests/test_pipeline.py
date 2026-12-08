"""The maths teacher in teacher-core's teacher pipeline: it tells what it
teaches, and "teach me …" in every language comes to it."""
import pytest
from ovos_utils.fakebus import FakeBus

from ovos_teacher_core.pipeline import TeacherPipeline
from ovos_skill_math_teacher import MathTeacherSkill

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES",
         "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


@pytest.fixture(scope="module")
def pipeline(tmp_path_factory):
    MathTeacherSkill.__del__ = lambda self: None
    bus = FakeBus()
    s = MathTeacherSkill(bus=bus, skill_id="ovos-skill-math-teacher.test")
    s.settings["learners_file"] = str(tmp_path_factory.mktemp("p") / "learners.json")
    s.initialize()
    p = TeacherPipeline(bus=bus)                 # pings, the teacher answers
    yield s, p
    s.shutdown()


def test_every_language_has_a_subject_and_topics(pipeline):
    skill, _ = pipeline
    a = skill.announcement()
    for lang in LANGS:
        assert a["langs"][lang]["subject"], lang
        assert len(a["langs"][lang]["topics"]) >= len(skill.engines), lang


@pytest.mark.parametrize("lang", LANGS)
def test_teach_me_maths_comes_here(pipeline, lang):
    skill, p = pipeline
    a = skill.announcement()["langs"][lang]
    table = p.phrases(lang).table
    subject = a["subject"][0]
    topic = a["topics"]["times_tables"][0]
    for example in table["examples"]:
        if "{topic}" not in example:
            continue
        for what in (subject, topic):
            said = example.replace("{topic}", what)
            m = p.match_high([said], lang)
            assert m and m.match_type == "ovos.teacher.math.request", f"{lang}: {said}"
