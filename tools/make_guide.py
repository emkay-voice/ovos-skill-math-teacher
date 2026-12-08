"""Write the teacher's guide – docs/guide/ – from the teacher itself.

    python tools/make_guide.py            # the Markdown and the pictures
    python tools/make_guide.py --pdf      # and the PDF (needs Chrome or Chromium)

Every topic, its levels, a worked example with the boards as Emkay shows
them, the mistakes it recognises, homework help and the words it explains
are taken from the code and the English dialogs, so the guide says what the
teacher really does. The chapters that are told in words – how a lesson goes,
adaptivity, privacy – are the hand-written files in docs/guide/ (00-…, 01-…);
this script leaves those alone and writes the rest.

It needs the skill and ovos-teacher-core installed (pip install -e ".[test]").
"""
import argparse
import html
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from os.path import dirname, join

ROOT = dirname(dirname(os.path.abspath(__file__)))
GUIDE = join(ROOT, "docs", "guide")
PICS = join(GUIDE, "boards")
LANG = "en-US"



from ovos_teacher_core import curriculum as cur                                        # noqa: E402
from ovos_teacher_core.engine import BOTH, SCREEN, VOICE                                 # noqa: E402
from ovos_teacher_core.lesson import Homework, Lesson, Teacher                           # noqa: E402
from ovos_teacher_core.progress import Progress                                          # noqa: E402
from ovos_teacher_core.speech import AnswerReader, Renderer, find_file, lang_dir        # noqa: E402

from ovos_skill_math_teacher import concepts, drawing, homework                          # noqa: E402
from ovos_skill_math_teacher.engines import all_engines                                  # noqa: E402
from ovos_skill_math_teacher.engines.charts import ITEMS                                 # noqa: E402
from ovos_skill_math_teacher.speech import MathSpeech, parse_answer                      # noqa: E402

LOCALE = join(ROOT, "locale")
ENGINES = all_engines()
BY_ID = {e.id: e for e in ENGINES}
CURRICULUM = cur.load(join(ROOT, "curriculum"), ENGINES)
FIT = {VOICE: "works by voice alone", BOTH: "by voice, better with the screen", SCREEN: "needs the screen"}


def phrases(name):
    path = find_file(lang_dir(LOCALE, LANG), f"{name}.voc")
    if not path:
        return []
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


def teacher(tmp, count=3, seed=2):
    words = Renderer(LANG, [LOCALE])
    say = lambda v, f, l: MathSpeech(l, words.line).say(v, f)
    write = lambda v, f, l: MathSpeech(l, words.line).write(v, f)
    r = Renderer(LANG, [LOCALE], say, random.Random(seed), write)
    reader = AnswerReader(LANG, lambda u, p, l: parse_answer(u, p, l, lambda n: phrases(n)), [LOCALE])
    return Teacher("math", BY_ID, r, reader, Progress(join(tmp, "learners.json")), practice_count=count)


T = teacher(tempfile.mkdtemp())
R = T.renderer
LABELS = {p: R.line(f"label_{p}") for p in ("ones", "tens", "hundreds", "thousands", "ten_thousands",
                                              "hundred_thousands")}
LABELS.update({f"choice_{i}": R.line(f"choice_{i}") for i in drawing.label_choices()})


def line(key, data=None):
    try:
        return R.line(key, data or {})
    except KeyError:
        return None


def grade(g):
    return line(f"grade_{g}") or g


def pretty(level_id):
    return level_id.replace("_", " ")


def knobs(params):
    out = []
    for k, v in params.items():
        v = ", ".join(str(x) for x in v) if isinstance(v, list) else str(v).lower()
        out.append(f"{k.replace('_', ' ')}: {v}")
    return "; ".join(out)


def board_png(board, name):
    """The board as Emkay shows it – the SVG, kept for the Markdown and the PDF."""
    os.makedirs(PICS, exist_ok=True)
    svg = drawing.draw(board, LABELS)
    with open(join(PICS, f"{name}.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    return f"boards/{name}.svg"


def example(eid, level):
    """A worked example, shown as the teacher shows it: what is said, with
    three of the boards it writes on the way."""
    e = BY_ID[eid]
    for seed in range(5, 40):
        p = e.generate(level, seed)
        if p.steps:
            break
    t = teacher(tempfile.mkdtemp())
    plain = t.renderer.variants
    skip = ("homework_together", "homework_intro", "homework_offer")
    t.renderer.variants = lambda key: [] if key == "homework_together" else plain(key)
    leave = {v for k in skip for v in plain(k)}
    hw = Homework(t, eid, p)
    turn = hw.start()
    keep = [(l, b) for l, b in zip(turn.lines, turn.boards or []) if l not in leave]
    said = [l for l, _ in keep]
    picks = sorted({1, len(keep) // 2, len(keep) - 1}) if len(keep) > 2 else list(range(len(keep)))
    pics = [board_png(keep[i][1], f"{eid}-{n + 1}") for n, i in enumerate(picks) if keep[i][1]]
    return p, said, pics


def mistakes_of(eid):
    """The typical mistakes the engine recognises – over many problems."""
    e = BY_ID[eid]
    found = {}
    for lvl in e.levels:
        for seed in range(60):
            p = e.generate(lvl.id, seed)
            for key in list(p.mistakes.values()):
                if key not in found:
                    text = line(f"mistake_{key}", {**p.data, "answer": p.answer})
                    if text:
                        found[key] = text
    return found


# ---- the topics ---------------------------------------------------------------
def topic_page(e, number):
    name = (line(f"topic_{e.id}") or e.id).capitalize()
    out = [f"# {number}. {name}", ""]
    intro = line(f"intro_{e.id}")
    if intro:
        out += [intro, ""]
    out += [f"**Grades:** {grade(e.grade_from)} to {grade(e.grade_to)} · **Voice and screen:** {FIT.get(e.voice_fit, '')}", ""]
    out += ["## Levels", "", "From easy to hard. The teacher starts a child at the hardest level of their grade and "
            "moves up and down from there.", "", "| Level | Grade | What it covers |", "|---|---|---|"]
    for lvl in e.levels:
        out.append(f"| {pretty(lvl.id)} | {grade(lvl.grade)} | {knobs(lvl.params)} |")
    mid = e.levels[len(e.levels) // 2].id
    p, said, pics = example(e.id, mid)
    out += ["", f"## A worked example – level \"{pretty(mid)}\"", "",
            "What the teacher says, line by line, and the board as it looks on Emkay's screen while it is said.", ""]
    out += [f"> {s}  " for s in said]
    out += [""]
    for pic in pics:
        out += [f"![The board]({pic})", ""]
    ms = mistakes_of(e.id)
    if ms:
        out += ["## Mistakes it recognises", "",
                "When a wrong answer is one of these, the teacher says what went wrong instead of just \"not quite\":", ""]
        out += [f"- *{key.replace('_', ' ')}* – \"{text}\"" for key, text in ms.items()]
        out += [""]
    if p.hints:
        out += ["## Hints", "", "Said when the child asks for a hint (\"give me a hint\", \"I don't know\"):", ""]
        out += [f"- \"{line(h.key, h.data) or ''}\"" for h in p.hints if line(h.key, h.data)]
        out += [""]
    return "\n".join(out)


def topics_index(pages):
    out = ["# Topics", "", f"The teacher has **{len(ENGINES)} topics**. Each one is a page with its levels, a worked "
           "example with the boards, the mistakes it recognises and its hints.", "",
           "| # | Topic | Grades | Levels |", "|---|---|---|---|"]
    for n, (e, fname) in enumerate(pages, 1):
        name = (line(f"topic_{e.id}") or e.id).capitalize()
        out.append(f"| {n} | [{name}](topics/{fname}) | {grade(e.grade_from)} – {grade(e.grade_to)} | {len(e.levels)} |")
    return "\n".join(out) + "\n"


def curriculum_page():
    from ovos_teacher_core.grades import GRADE_IDS
    out = ["# The curriculum map", "",
           "One ladder for every country, by age – from pre-school to grade 10. Each grade has goals, and each goal "
           "is practised on levels of the topics. This map is the teacher's own reading of what children of each age "
           "usually learn; it is not a national curriculum.", ""]
    for g in GRADE_IDS:
        goals = CURRICULUM.for_grade(g)
        if not goals:
            continue
        out += [f"## {grade(g).capitalize()}", "", "| Goal | Practised on |", "|---|---|"]
        for goal in goals:
            if goal.practise:
                where = ", ".join(f"{(line('topic_' + r.split('/')[0]) or r)} ({pretty(r.split('/')[1])})"
                                  for r in goal.practise)
            else:
                where = f"*{goal.kind}*: " + (line(goal.activity) or goal.activity or "")
            out.append(f"| {pretty(goal.id)} | {where} |")
        out.append("")
    return "\n".join(out)


HOMEWORK_SAID = [
    "how do I work out 356 plus 278", "how do I work out 47 times 23", "how do I work out 847 divided by 7",
    "how do I solve 3x + 5 = 20", "how do I solve 5x - 3 = 2x + 9", "what is two thirds plus one sixth",
    "what is 3/4 minus 1/3", "which is bigger, 2/3 or 5/8", "what is 2/3 times 6", "what is 2/3 of 12",
    "what is 3.5 plus 1.25", "what is 4.7 times 10", "how do I work out 3 plus 4 times 2",
    "what is the average of 3, 5 and 10", "what is the median of 3, 9, 4 and 7", "is 91 a prime number",
    "what is 15 percent of 80", "what percent is 9 of 36", "what is 7 squared", "what is the square root of 144",
    "how many grams is 4 kilograms", "how long is it from quarter past two to half past three",
    "what is the area of a triangle with base 10 and height 7", "Tom has 15 apples and eats 4 how many are left",
]


def homework_page():
    out = ["# Homework help", "",
           "A child can bring the problem they are sitting with and say it as it stands in the book. The teacher "
           "finds the topic and works out **that very problem** – first asking whether to work it out together "
           "(the steps become small questions, so the child finds the answer) or to be shown how. Afterwards it "
           "offers one like it to do together.", "",
           "**Questions asked of the assistant** are answered by the teacher too. \"What is 47 times 23?\", \"what is a "
           "denominator?\" or \"is 91 a prime?\" asked of Emkay in general gets the teacher's short answer – before "
           "Wikipedia or the calculator – and then the offer: \"Shall I show you how to work it out?\"", "",
           "\"Help me with my homework\" makes the teacher ask what the problem says – and ask once more, another way, "
           "if it didn't understand. Asking what a word means works too (see *Words explained*).", "",
           "## What it understands", "", "Each of these was put to the teacher when this guide was made:", "",
           "| Said | Topic | Answer |", "|---|---|---|"]
    for said in HOMEWORK_SAID:
        found = homework.find(said, LANG, BY_ID, phrases)
        if not found:
            continue
        eid, p = found
        ans = p.answer
        ans = {"yes": "yes, a prime", "no": "no, not a prime"}.get(ans, ans)
        out.append(f"| \"{said}\" | {line('topic_' + eid)} | {ans} |")
    for said, title in (("how do I solve 3x + 5 = 20", "An equation"),
                        ("Tom has 15 apples and eats 4 how many are left", "A word problem read out")):
        eid, p = homework.find(said, LANG, BY_ID, phrases)
        t = teacher(tempfile.mkdtemp())
        hw = Homework(t, eid, p)
        turn = hw.start()
        lines = [f"**Teacher:** {l}" for l in turn.lines]
        turn = hw.respond("yes")
        lines += ["**Child:** yes"] + [f"**Teacher:** {l}" for l in turn.lines]
        for _ in range(6):
            if turn.done or not turn.expect:
                break
            p_now = hw.last_problem
            step = next((s for s in p_now.steps if s.ask is not None and line(f"ask_{s.ask_key}", s.data)
                         and line(f"ask_{s.ask_key}", s.data) in turn.lines[-1]), None)
            reply = str(step.ask) if step else str(p_now.answer)
            turn = hw.respond(reply)
            lines += [f"**Child:** {reply}"] + [f"**Teacher:** {l}" for l in turn.lines]
        out += ["", f"## {title}: \"{said}\"", ""] + [f"{l}  " for l in lines] + [""]
    return "\n".join(out)


def words_page():
    out = ["# Words explained", "",
           "\"What is a denominator?\" – the teacher explains the word in a sentence or two, and offers an example "
           "from the topic, at the child's own level.", "", "| Word | What the teacher says | Example from |",
           "|---|---|---|"]
    for name, eid in concepts.CONCEPTS.items():
        words = phrases(f"concept_{name}")
        out.append(f"| {words[0] if words else name} | {line('concept_' + name)} | {line('topic_' + eid)} |")
    return "\n".join(out) + "\n"


def lesson_transcript():
    """A real lesson, with a child who makes one mistake."""
    t = teacher(tempfile.mkdtemp(), count=3, seed=4)
    learner = t.progress.add("sofie", "g3")
    lesson = Lesson(t, learner, "column_addition")
    out, turn, wrong_done = [], lesson.start(), False
    for _ in range(80):
        out += [f"**Teacher:** {l}" for l in turn.lines]
        if lesson.done:
            break
        p = lesson.last_problem
        board = (turn.boards or [{}])[-1] or {}
        ask = board.get("ask_step")
        if ask is not None and p.steps[ask].ask is not None:
            reply = str(p.steps[ask].ask)
        elif not wrong_done and p.mistakes and board.get("solving"):
            reply = str(next(iter(p.mistakes)))
            wrong_done = True
        else:
            reply = str(p.answer)
        out.append(f"**Child:** {reply}")
        turn = lesson.respond(reply)
    return "\n".join(f"{l}  " for l in out)


def sample_progress():
    """The overview a parent sees, and the PDF – for a made-up child."""
    import time
    from ovos_teacher_core import report
    rng = random.Random(1)
    learner = {"name": "Sofie", "grade": "g3", "teachers": {"math": {}}}
    now = time.time()
    for eid in ["times_tables", "column_addition", "fraction_shapes", "charts", "angles", "clock_reading",
                "rounding", "odd_even", "money", "division_facts", "number_line"]:
        e = BY_ID[eid]
        lv = [l.id for l in e.levels]
        k = rng.randint(1, len(lv))
        levels = {}
        for j in range(k):
            tried = rng.randint(5, 20)
            levels[lv[j]] = {"tried": tried, "right": rng.randint(int(tried * 0.55), tried)}
            if j < k - 1:
                levels[lv[j]].update(mastered_at=int(now - 86400 * rng.randint(1, 30)), reviews=0)
        learner["teachers"]["math"][eid] = {"level": lv[k - 1], "levels": levels, "mistakes": {},
                                            "mistakes_talked": {}, "last_seen": int(now - 86400 * rng.randint(0, 12))}
    s = report.summary(learner, "math", BY_ID, CURRICULUM, now)
    os.makedirs(PICS, exist_ok=True)
    with open(join(PICS, "progress.svg"), "w", encoding="utf-8") as f:
        f.write(report.svg(s, R))
    with open(join(GUIDE, "sample-progress-report.pdf"), "wb") as f:
        f.write(report.pdf([s], R, line("subject") or "Maths"))
    return report.spoken(s, R)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def build_markdown():
    if os.path.isdir(PICS):
        shutil.rmtree(PICS)

    shutil.rmtree(join(GUIDE, "topics"), ignore_errors=True)     # topics get new numbers when one is added
    os.makedirs(join(GUIDE, "topics"), exist_ok=True)
    pages = []
    for n, e in enumerate(ENGINES, 1):
        fname = f"{n:02d}-{e.id.replace('_', '-')}.md"
        write(join(GUIDE, "topics", fname), topic_page(e, n).replace("](boards/", "](../boards/"))
        pages.append((e, fname))
    write(join(GUIDE, "10-topics.md"), topics_index(pages))
    write(join(GUIDE, "11-curriculum-map.md"), curriculum_page())
    write(join(GUIDE, "12-homework-help.md"), homework_page())
    write(join(GUIDE, "13-words-explained.md"), words_page())
    said = sample_progress()
    write(join(GUIDE, "15-progress-sample.md"),
          "## What the child hears\n\n\"How am I doing in maths?\" – for the made-up Sofie above:\n\n"
          + "\n".join(f"> {l}  " for l in said) + "\n\n![The overview on the screen](boards/progress.svg)\n\n"
          "The PDF for the same child: [sample-progress-report.pdf](sample-progress-report.pdf).\n")
    write(join(GUIDE, "02-a-lesson-transcript.md"),
          "# A lesson, as it really goes\n\nA child in grade 3 doing *addition set out in columns*: first the teacher "
          "shows one, then they do one together – the steps as small questions – then the child practises. The "
          "child gets one wrong on purpose here, to show what the teacher does then. Nothing in this transcript is "
          "written by hand: it is the teacher's own output.\n\n" + lesson_transcript())
    return pages


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
body { font-family: "DejaVu Sans", "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #0b5c8f; page-break-before: always; margin-top: 0; }
h1.title { page-break-before: avoid; font-size: 30pt; margin-top: 50mm; }
h2 { font-size: 14pt; color: #0b5c8f; margin-top: 18pt; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0 12pt; }
th, td { border: 1px solid #d5dbe3; padding: 4pt 6pt; vertical-align: top; text-align: left; }
th { background: #eef3f8; }
blockquote { margin: 6pt 0; padding: 2pt 10pt; border-left: 3px solid #22a7f0; background: #f5f9fc; }
blockquote p { margin: 2pt 0; }
figure { display: inline-block; width: 47%; margin: 4pt 1%; vertical-align: top; page-break-inside: avoid; }
figure img { width: 100%; border-radius: 6px; }
figcaption { display: none; }
img { max-width: 100%; }
h2, h3 { page-break-after: avoid; }
blockquote, tr { page-break-inside: avoid; }
code { background: #eef3f8; padding: 0 3pt; border-radius: 3px; }
.cover p { font-size: 13pt; color: #3a4a5c; }
"""


def build_pdf(pages):
    chrome = next((shutil.which(c) for c in ("google-chrome", "chromium", "chromium-browser", "chrome")
                   if shutil.which(c)), None)
    if not chrome:
        sys.exit("The PDF needs Chrome or Chromium.")
    order = sorted(f for f in os.listdir(GUIDE) if re.match(r"\d\d-.*\.md$", f))
    parts = []
    for f in order:
        parts.append(join(GUIDE, f))
        if f == "10-topics.md":
            parts += [join(GUIDE, "topics", fname) for _, fname in pages]
    md = []
    for path in parts:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        text = text.replace("](../boards/", "](boards/")
        text = re.sub(r"\]\(topics/[^)]+\)", "]()", text)
        md.append(text)
    tmp = tempfile.mkdtemp()
    src = join(GUIDE, "_guide.md")
    with open(src, "w", encoding="utf-8") as fh:
        fh.write("\n\n".join(md))
    css = join(tmp, "guide.css")
    with open(css, "w") as fh:
        fh.write(CSS)
    page = join(GUIDE, "_guide.html")
    subprocess.run(["pandoc", src, "-s", "-o", page, "--css", css, "--embed-resources",
                    "--metadata", "pagetitle=Emkay's maths teacher – a guide for teachers and parents",
                    "--resource-path", GUIDE], check=True)
    out = join(GUIDE, "emkay-maths-teacher-guide.pdf")
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", "file://" + page], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(src)
    os.remove(page)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDF (needs Chrome or Chromium and pandoc)")
    args = ap.parse_args()
    pages = build_markdown()
    print("wrote", GUIDE)
    if args.pdf:
        build_pdf(pages)
