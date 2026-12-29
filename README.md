# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-math-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Maths teacher

> **Alpha** – built and being tried out, not yet used day to day. It may
> still change a lot.

> **Not reviewed by professionals** – none of the texts have been read through
> by teachers or other professionals yet. Corrections are very welcome as an issue.

A patient maths teacher by voice, from counting in pre-school to equations in
grade 9. It shows you how, works one through with you, then lets you practise
on your own – moving up and down the levels as you learn, explaining your
mistakes and bringing old topics back now and then so they stick. Made for
[Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers.

[![Build](https://github.com/emkay-voice/ovos-skill-math-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-math-teacher/actions/workflows/publish.yml)

## Examples

- "Teach me maths"
- "Teach me plus" or "teach me minus" – in your head or set out in columns? It asks, or picks by grade
- "Teach me ones, tens and hundreds"
- "Explain column addition to me again" – shown and done together again, whatever level you are on; "… from the start" begins with the easiest
- "Teach me the times tables"
- "Teach me to tell the time", "lær mig klokken"
- "Teach me fractions" – as shapes, or a fraction of a number? The teacher asks (or picks by grade)
- "Teach me word problems", "teach me money", "teach me time", "teach me the order of operations"
- "Teach me percentages", "teach me fractions", "teach me units", "negative numbers", "missing numbers"
- "Is it odd or even?" – "Teach me odd and even", "teach me rounding", "number patterns", "which is bigger"
- "I want to practise equations"
- "Give me 10 plus sums"
- "How do I work out 47 plus 38?", "help me with the sum 56 divided by 8" – homework help: the teacher works your own sum out step by step, then offers one like it together
- "Show me all the maths examples" – every topic with one worked example; "show me examples of percentages" – that topic at every level (for testing, or for showing it off)
- "It's Sofie's turn"
- "How am I doing in maths?"
- During a lesson: "hint", "say it again", "I don't know", "stop"
- "School time!", "What shall we learn today?" – with the teacher pipeline, the day's plan across all the teachers

With more teachers on the device, put teacher-core's **teacher pipeline**
(`ovos-teacher-pipeline-high`, `-medium` and `-low`) before Padatious in
`intents.pipeline`: then "teach me fractions" always comes here and "teach me
to spell" to the reading teacher, in every language, with many more ways of
asking. Without it the teacher's own intents work as before. See
[teacher-core's docs/pipeline.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/pipeline.md).

## How a lesson goes

1. **I show you** – the teacher solves one out loud, step by step.
2. **We do one together** – it asks the small questions on the way
   ("let's fill up to ten first – how many more does 8 need?").
3. **You practise** – a handful on your own. A wrong answer gets a hint or an
   explanation of the mistake ("I think you forgot the carry"), a second wrong
   answer gets the whole working.

On a device with a screen, everything the teacher says is written on it while
it is said: the problem big at the top and the working under it, in numbers
and signs – "8 + 2 = 10", "3 = 2 + 1", "10 + 1 = 11". Hearing and reading go
well together.

Adding in your head and setting a sum out are two different things, and the
teacher keeps them apart: adding in your head is always on a line, with the
shortcuts you use in your head; column addition is always set out. Each
lesson says which it is.

Sums in columns are first written on a line and then set out
the way you write them by hand: the numbers under each other, the answer
written one digit at a time from the ones, the carry written small above the
next column, the places' names (O, T, H – in Danish E, T, H) over the
columns, and the column being worked on lit up.

Four right out of five moves you up a level, two wrong in a row moves you down.
Levels you have mastered come back after 1, 3, 7 and 21 days. Each learner has
their own place, kept on the device – say "it's Sofie's turn" to switch.

## What it teaches so far

On a device without a screen ("Write on the screen" off in the control panel) the parts that need the picture – bar charts, reading a clock face, fractions of a shape, naming a shape, counting dots, the biggest slice of a pie, finishing half a figure – are left out, and the teacher says so once.

| Topic | Levels | Grades |
|---|---|---|
| Counting | Dots to count up to 5, 10 and 20 – touch each one once – one more and one less, how many more make ten on a ten frame | pre-school – 1 |
| Which is bigger | two numbers, from within 10 to millions – more digits wins, else compare from the left | kindergarten – 4 |
| Numbers in order | three to five numbers, smallest or biggest first – say them in a row | 1 – 4 |
| Number patterns | counting on, twos, fives and tens, back and forth, threes and fours, big steps – find the step, fill the gap | kindergarten – 4 |
| Odd and even | within 20 to big numbers – only the last digit decides | 1 – 3 |
| The number line | which number is the arrow on – what one jump is worth, then count; halfway between two numbers | kindergarten – 5 |
| Estimating | roughly how much is 48 + 31, 74 × 7 – round first, then work with the round numbers | 2 – 6 |
| Rounding | to the nearest ten, hundred or thousand – between which two, then the five rule | 3 – 6 |
| Ones, tens and hundreds | what a digit is worth, which digit is where, building a number from its parts – 2 to 6 digits | 1 – 5 |
| Adding in your head | within 5, within 10, the teens, making ten, within 100 (tens first) – always on a line | pre-school – 2 |
| Number bonds | to 5, 10, 20, 100 | pre-school – 2 |
| Taking away in your head | within 5, 10, 20 (down through ten), 100 (tens first) – always on a line | pre-school – 2 |
| Doubles and halves | to 5, 10, 20, 100 | kindergarten – 3 |
| Missing numbers | ? + 5 = 12, 12 − ? = 7, ? × 4 = 20 – turn the sum around, then check | kindergarten – 4 |
| Word problems | stories with plus and minus, then groups and sharing – what happens in the story decides the sum | 1 – 5 |
| Money | change from 20, 50, 100 … 1000 – count up from the price like a shopkeeper | 1 – 5 |
| Telling the time | a clock face – whole and half hours, quarters, five minutes, any minute; the little hand, the big hand, then say it the way we say the time ("kvart over tre", "halv fire"). Any way of saying it is heard | 1 – 3 |
| How long | from one time to another in minutes – to the whole hour, whole hours, the rest | 2 – 5 |
| Column addition | 2 to 5 digits, carrying never / mixed / always – always set out, ones first | 1 – 5 |
| Column subtraction | 2 to 5 digits, borrowing never / mixed / always – the lending digit crossed out, one less above it, a small 1 in front of the digit that borrowed | 1 – 5 |
| Multiplication set out | 347 × 6 written as by hand – each digit times, from the ones, the carry written small above the next column; then 47 × 23 – a line for the ones, a line for the tens with its 0, and the two added | 3 – 6 |
| Division | from the times tables: 2, 5, 10 → 3, 4 → 6 to 9 → 11, 12 | 3 – 5 |
| Times tables | 2, 5, 10 → 3, 4 → 6, 9 → 7, 8 → all → the missing factor → 11, 12 | 2 – 5 |
| Fractions of shapes | a circle or a bar cut into equal parts, some coloured – how much is coloured? The fraction is built beside it as on paper: all the parts under the line, the coloured ones over it. "Tre fjerdedele", "3/4" or "three out of four" are all heard | 1 – 4 |
| Working with fractions | 2/3 = ?/12 (multiply top and bottom by the same), shortening 6/8 to 3/4, adding and subtracting with the same bottom number, then 1/2 + 1/4 – same size parts first; which is bigger; times a whole number and times a fraction | 4 – 6 |
| Angles | Acute, right, obtuse, straight and reflex; the missing angle in a right angle, on a straight line, round a point and in a triangle – drawn with arcs and degrees | 3 – 7 |
| Bar charts | How many chose bananas, which did most and fewest choose, how many more, how many in all – with one line counting 1, 2, 5 or 10 | 2 – 6 |
| Powers and roots | 7² = 49, 2⁵ step by step, √144, ∛27 – and homework help for "what is 7 squared" or "the square root of 144" | 5 – 9 |
| Perimeter and area | Counting squares, the way round a rectangle, length times width, the missing side, and a triangle as half its rectangle – drawn to scale with the sides and units on it | 3 – 7 |
| Fractions, decimals and percent | 3/4 = 0,75 = 75 %, every way round, and how many percent 15 is of 60 – make the bottom 100 | 5 – 8 |
| Ratios | Shortening 6 : 9, sharing 20 in the ratio 2 : 3, a recipe for 4 made for 10 | 5 – 8 |
| Speed and price per piece | What many cost and what one costs, how far a car gets in so many hours, how long a trip takes – find the one first | 4 – 7 |
| Probability | The chance of drawing a red ball from a bag, of rolling a six or an even number – as a fraction, good ones over all of them; the bag and the die drawn | 4 – 8 |
| Shapes | Names of flat shapes and solids, their sides, corners and faces – drawn as on paper, hidden edges dashed | 0 – 5 |
| Volume | Counting the cubes of a box, length × width × height in layers, the missing side, litres, and the surface of a box (six faces, two of each) – the box drawn in perspective | 4 – 8 |
| Rounding decimals | 3,47 to the nearest whole number, to one decimal, to two – look at the digit just after the last one kept | 5 – 8 |
| The calendar | The months in order, days of the week, how many days a month has (the knuckles), whole weeks, days between two dates – on a calendar page | 1 – 5 |
| Symmetry | Lines of symmetry in squares, rectangles, triangles and regular polygons, mirror images on squared paper, finishing half a figure | 2 – 6 |
| Pie charts | The biggest slice, slices as fractions and percents of everyone, the missing percent | 3 – 7 |
| Dots in rows | Rows of dots as the picture of times – how many in all, how many rows, the same array turned round | 1 – 3 |
| Scale | Maps in 1 : 100 to 1 : 100 000 – from the map to real life in metres and kilometres and back, models, drawings made bigger | 4 – 6 |
| Venn diagrams | Two rings that overlap – how many in a ring, in only one, in both, and in neither | 2 – 5 |
| Fractions of amounts | half, quarters, thirds … then three quarters, two fifths – share into parts, then take as many as the top number says | 1 – 6 |
| Division set out | 847 : 7 from the left, digit by digit – what is left over written small in front of the next digit; when the first digit is too small, two are taken; then a two-digit divisor (864 : 12) with its table as a hint | 3 – 6 |
| Decimal numbers | 3,5 + 1,75 – line the commas up, work as with whole numbers, put the comma back; times and divide by 10, 100, 1000 – the comma moves. Said the Danish way, "nul komma femogtyve" | 4 – 6 |
| Units | m and cm, cm and mm, km and m, kg and g, l, dl and ml, hours and minutes – how many small in one big, then times or divide; two units together | 2 – 6 |
| Below zero | temperatures that rise and fall, sums across zero – to zero first, then the rest | 4 – 6 |
| Order of operations | times before plus, divide too, two products, brackets | 4 – 7 |
| Averages | the mean (add up, share), the median (in order, the middle one), the mode and the range | 4 – 8 |
| Prime numbers | is 91 a prime? Try 2, 3, 5, 7 … only up to where the divisor times itself is too big. "Yes" and "no" are answers here | 5 – 8 |
| Percentages | 50 % and 10 %, quarters, tens and fives, then any percent through 1 % | 5 – 8 |
| Equations | one step, two steps, with negatives, x on both sides | 6 – 9 |

More are coming – see the issues. The levels are in
[curriculum/levels](https://github.com/emkay-voice/ovos-skill-math-teacher/blob/main/curriculum/levels), and [curriculum/map.yaml](https://github.com/emkay-voice/ovos-skill-math-teacher/blob/main/curriculum/map.yaml)
says which grade practises what. The map is our own reading of what children
learn in each grade, on ovos-teacher-core's shared grade ladder – not an
official curriculum.

## Safe and calm

Like every Emkay teacher, it is built on
[ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core), and so
it has teacher-core's **safety layer**, which can't be turned off. If someone
tells something serious – someone hurts them, they are afraid at home, they
are being bullied, they want to hurt themselves – in the middle of a lesson
too, the teacher answers calmly and kindly, never asks about it and never
promises to keep it a secret, points to a grown-up they feel safe with,
gives the country's children's helpline and the emergency
number, and stops. Nothing about it is kept – not even where parents can see
the progress. The texts are not yet reviewed by people who work with
children. A grown-up who tells something gets the same answer for now; an
answer and a helpline for grown-ups is coming ([ovos-teacher-core#41](https://github.com/emkay-voice/ovos-teacher-core/issues/41)).
See [teacher-core's docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md).

A grown-up in the home can turn on **calm mode** per learner in the control panel – short
sentences, the same words each time, the plan said first, more time to answer
– and **"I need a break"** works for everyone. See
[teacher-core's docs/calm.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/calm.md).

## Settings

In the control panel: the learners and where each of them is, how many
problems a lesson has, whether a level the learner knows starts with one done
together, whether the working is written on the screen, and whether numbers are said as words (most voices read them better
that way).

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-math-teacher.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `practice_count` | `6` | Questions or problems per lesson, 3–20 |
| `explain` | `"normal"` | `"normal"`: a level the learner already knows starts with one done together. `"short"`: straight to practice |
| `answer_seconds` | `60` | How long the teacher waits for an answer before asking again, 20–300 seconds |
| `answer_questions` | `true` | Answer questions about the subject when they're asked of the assistant, before Wikipedia and others, and offer to show more |
| `show_board` | `true` | Write on the screen while the teacher talks |
| `demo_pause` | `2` | "Show me all the examples": the pause between them, in seconds |
| `numbers_as_words` | `true` | Say numbers as words, which most voices read better |
| `replace_skills` | `true` | Take over from the calculator and the maths and geometry practice skills: they are switched off while the teacher is there |
| `learners_file` | not set | Another file for the learners and their progress than the one all the teachers share |

For example, if your voice reads digits well, and you want the calculator back:

```json
{
  "numbers_as_words": false,
  "replace_skills": false
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next lesson; restart OpenVoiceOS after changing `learners_file`.

## Languages

The teacher speaks all 14 Emkay languages: English, Danish, German, Swedish,
Norwegian, Dutch, French, Spanish, Catalan, Galician, Basque, Italian and
Portuguese (Portugal and Brazil).

English and Danish are written by hand. All the others are **machine
translated** and only loosely read through – corrections from native speakers
are very welcome, as issues or pull requests. Things I know could be better:

- Basque: the hour endings ("hirurak eta laurden") – the clock says "hiru eta laurden".
- Basque: unit fractions without their own line (1/7, 1/9 …) come out as "bat zazpiren".
- French: digital times are read "trois quinze", not "trois heures quinze".

Each language has its own way of saying and hearing a time ("halb vier",
"kvart over tre", "la una y cuarto", "tres quarts de cinc") in `speech.py`,
and one o'clock can have its own line (`clock_say_*_one`, `clock_whole_one`)
where the language says it differently – as can any hour (`clock_hour_2` is
"duas" in Portuguese).

## Thanks

The kinds of problems and the way difficulty is set (number range, digits,
carrying never / mixed / always, which tables …) are inspired by the free
worksheets at [math.fileme.info](https://math.fileme.info). No code or
content is taken from there; everything here is written for this project.

## Category
**Education**

## Tags
#education #math #maths #teacher #family

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-math-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

## A guide for teachers and parents

[docs/guide](https://github.com/emkay-voice/ovos-skill-math-teacher/blob/main/docs/guide/README.md) – every topic with its levels, a worked example and the boards as Emkay shows them, the curriculum map, homework help and more, also as a [PDF](https://github.com/emkay-voice/ovos-skill-math-teacher/blob/main/docs/guide/emkay-maths-teacher-guide.pdf). Made from the teacher itself by `tools/make_guide.py`.

## Homework help

**Questions asked of the assistant** – "hvad er 47 gange 23", "hvad er en nævner", "er 91 et primtal", "hvor mange procent er 15 af 60" – are answered by the teacher (OVOS common query, before Wikipedia and the calculator): a short answer, then "skal jeg vise dig, hvordan man regner det ud?".

Say the problem as it stands in the book – "hvordan regner man 47 gange 23",
"3x plus 5 er lig med 20", "to tredjedele plus en sjettedel", "(4 + 6) × 3",
"hvad er gennemsnittet af 4, 8 og 12", "hvor mange centimeter er 3 meter",
"hvor lang tid er der fra 14.35 til 15.10" – or read out a word problem
("Peter har 12 æbler og giver 5 til Ida …"). The teacher offers to work it out
together, so you find the answer yourself, or shows how. "Hjælp mig med mine
lektier" asks what the problem says, and "hvad er en nævner?" explains the word
with an example at your level.
