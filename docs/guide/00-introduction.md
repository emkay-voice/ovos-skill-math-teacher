# Emkay's maths teacher {.title}

*A guide for teachers, pedagogues and parents – what it does, how it teaches, and what it does not do.*

Emkay is a voice assistant with a face – built on OpenVoiceOS, the open-source voice platform – that runs in a web browser on a tablet, a phone or a computer, and on small home devices. Its maths teacher is a skill: something you say "teach me fractions" to.

This guide is written for the people who know how children learn maths, so it tries to be concrete. Almost everything in it – the topics, their levels, the worked examples, the boards, the mistakes the teacher recognises, the homework it can help with – is **generated from the teacher itself** by a script in the repository (`tools/make_guide.py`). When the teacher changes, the guide is made again. What you read is what it does.

## What it is

- **A patient tutor for one child at a time** (or a small quiz for two or more), from pre-school to grade 9.
- **42 topics** – from place value, number bonds and the clock, through written methods, fractions, decimals and percent, to angles, area, powers and equations – each with levels from easy to hard.
- **Spoken, and written as on paper.** Everything the teacher says is also written on the screen, the way it is written in a book or on a blackboard: sums set out in columns with the carry above, fractions stacked, a real clock face, a number line, angles with their arcs, shapes drawn to scale.
- **Three phases in every lesson**: *I show you – we do one together – you try.* When doing one together, the steps become small questions, so the child does the thinking.
- **Adaptive**: it starts each child at their grade, moves up when four of the last five are right without help, down after two wrong in a row, and brings mastered levels back after 1, 3, 7 and 21 days.
- **Homework help**: the child can say the problem they are sitting with – "3x plus 5 equals 20", "two thirds plus one sixth", a word problem from the book – and work it out together with the teacher.
- **Words explained**: "what is a denominator?"
- **On the device**: the child's progress is kept on the device. Nothing is sent anywhere.

## What it is not

- It is **not a replacement for a teacher**. It is a patient helper for practice and homework, at home or in a quiet corner of the classroom.
- It does **not mark written work** or read the child's handwriting. Answers are spoken.
- Its **curriculum map is our own reading** of what children of each age usually learn, on one ladder for all countries – not a national curriculum.
- It is **new** (alpha). Every topic is checked by automated tests – hundreds of generated problems per topic, in English and Danish – but it has not yet been tried in a classroom study. We would be glad of teachers who want to try it and tell us what is wrong.

## How this guide is built

1. *How a lesson goes*, and a real lesson transcript.
2. *The board* – what the child sees.
3. *Every child at their own level* – placement, moving up and down, mastery and review, mistake patterns.
4. *Patience* – time to think, listening without the wake word.
5. *The topics* – one page each: levels, a worked example with its boards, the mistakes it recognises, its hints.
6. *The curriculum map*, grade by grade.
7. *Homework help*, with what it understands and two transcripts.
8. *Words explained*.
9. *Progress, and what parents see*.
10. *Privacy, languages, and how to try it*.

The teacher was inspired by the ideas – not the code – of [math.fileme.info](https://math.fileme.info), a free maths worksheet generator: problem types with levels "in plain words", worked steps, and the "watch an example, solve one together, then practise" rhythm.
