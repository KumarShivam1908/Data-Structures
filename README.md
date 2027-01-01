# DSA Review

A [Claude Code](https://claude.com/claude-code) skill that reviews your own C++ solution to a DSA problem and turns it into a study PDF.

Paste a question and the code you wrote. The skill compiles your code, tests it against a brute force, times it at the maximum constraint, and writes up what it finds.

**Example:** [Majority Element-I](Reviews/Majority%20Element-I.pdf)

## What's in each PDF

- Your TC and SC next to the optimal
- What each constraint tells you: which complexity passes, overflow risk, empty input
- What to improve in your code, line by line, with before and after
- Brute force in words, the way you'd say it in an interview
- Better and optimal approaches in C++, with TC and SC worked out and a dry run
- A comparison table with steps at max n, measured times and pass/TLE
- Edge cases, each with what your code returned and a snippet that handles it
- A one-minute revision list

## Setup

You need Claude Code, `g++`, Python 3, and Microsoft Edge or Google Chrome (used to print the PDF).

```
pip install pygments pypdf
```

Then clone this repo and open the folder in Claude Code. To use the skill in every folder, copy `.claude/skills/dsa-review` into `~/.claude/skills/`.

## Use

Paste the question, with its constraints, and your solution. The skill starts on its own, or you can type `/dsa-review`. PDFs are saved in `Reviews/`.

If you paste only the question, it asks for your attempt first, so the answer isn't spoiled.

## Files

| Path | What it is |
|---|---|
| `.claude/skills/dsa-review/SKILL.md` | The instructions Claude follows |
| `.claude/skills/dsa-review/assets/template.html` | The layout of the PDF |
| `.claude/skills/dsa-review/scripts/render_pdf.py` | Turns the filled-in page into a PDF |
| `Reviews/` | Finished PDFs |
