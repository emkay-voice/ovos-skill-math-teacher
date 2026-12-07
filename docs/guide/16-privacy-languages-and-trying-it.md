# Privacy, languages, and how to try it

## Privacy

- The children's names, grades and progress are kept in **one file on the device**. Nothing is sent anywhere – not to us, not to a cloud.
- The PDF for parents is made on the device.
- Speech recognition depends on how the device is set up. On Emkay in the browser, the browser's own speech recognition may be used – Emkay tells the user which one is in use.

## Languages

The teacher speaks **English and Danish** today. Every text is an ordinary OpenVoiceOS dialog file, so it translates like any other skill; Emkay's other languages (14 in all) follow. The topics, levels and boards are the same in every language – only the words differ, and how numbers, times, decimals and divisions are written.

## Trying it

- **On Emkay**: add the skill `ovos-skill-math-teacher`, and say *"teach me maths"* – or *"show me all the maths examples"* to see every topic.
- **On any OpenVoiceOS device**: `pip install ovos-skill-math-teacher`.
- The source code is open (Apache-2.0): <https://github.com/emkay-voice/ovos-skill-math-teacher>. Comments, corrections and wishes from teachers are very welcome there, as issues.

## Making this guide again

    pip install -e ".[test]"
    python tools/make_guide.py --pdf

writes the topic pages, the curriculum map, the homework and word chapters, the boards and the PDF (`docs/guide/emkay-maths-teacher-guide.pdf`) from the teacher as it is. The PDF needs Chrome or Chromium and pandoc.
