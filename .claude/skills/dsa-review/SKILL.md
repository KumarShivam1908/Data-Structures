---
name: dsa-review
description: Reviews the user's own solution to a DSA / LeetCode / GFG / Codeforces / interview coding problem and produces a study PDF - what to improve in their code, brute force (spoken only), better and optimal approaches, every edge case, and TC/SC judged against the constraints. Use this whenever the user pastes a coding problem together with code they wrote, names a problem and shares their attempt, or asks things like "review my solution", "can this be optimised", "why TLE / wrong answer", "what edge cases did I miss", "make notes for this question" - even if they never say "PDF" or "review".
---

# DSA Review

The user solves a problem, pastes the question and their own code, and wants a PDF they can revise from. Centre it on **their attempt**: what it gets right, where it breaks, and how to get from it to the optimal. A generic editorial is something they could find anywhere.

## What you need

- **Question**: full text, or just a name or link to a well-known problem.
- **Their solution**, in C++.

Every solution in the PDF is C++ only. If they paste code in another language, review it as it is, but still write the better and optimal solutions in C++.

If the solution is missing, ask for it and stop, because showing the optimal first would spoil their attempt. If the constraints are missing, use the well-known problem's published ones if you are sure of them. Otherwise assume sensible ones. Either way, say in the PDF where they came from.

## Workflow

Work in a temporary folder (the scratchpad if there is one). Only the PDF and the README row (step 5) go in the user's folder.

### 1. Save the code files

- `user.cpp`: their code exactly as pasted, bugs and formatting included. Line numbers in the review refer to this file.
- `brute.cpp`: the simplest solution that is obviously correct. It is the answer key for testing and is **never printed in the PDF**.
- `better.cpp` and `optimal.cpp`, where they exist, with the same function signature as the user's.

### 2. Run them

Reading code misses bugs and running it finds them, so base every claim in the PDF on a run.

1. **Edge cases**: list them from the constraints and the structure of the problem (see the checklist below). Run all versions on each one and record what the user's code actually returned.
2. **Random test**: a few thousand small inputs with small values, so that duplicates and ties are common. Compare every version with the brute force. If the user's code fails, shrink the input to the smallest failing case, which makes the best teaching example.
3. **Time at the maximum constraint**: time the user's, better and optimal versions on the worst-case input for each. Use a timeout so an infinite loop can't hang the session.

One harness can hold every version even though each defines `class Solution`. Compile with `g++ -std=c++17 -O2`, and once more with `-Wall -Wextra -D_GLIBCXX_ASSERTIONS -ftrapv` for the edge cases, so that out-of-range access and signed overflow crash instead of passing by luck:

```cpp
#include <bits/stdc++.h>
using namespace std;
namespace U { 
#include "user.cpp"
}
namespace O { 
#include "optimal.cpp"
}
```

If the code can't be run, trace it by hand and say in the PDF that the results were traced, not run.

### 3. Write the page

Copy `assets/template.html` from this skill to `body.html` in the work folder and fill it in. Its comments say what belongs in each section, and every `«...»` is a placeholder to replace. Delete sections that don't apply, along with all the comments.

Print whole solutions with `<code-file src="optimal.cpp"></code-file>` instead of pasting them, so that the code in the PDF is the code you tested. Use `<code-block lang="cpp">...</code-block>` for short snippets.

### 4. Render and look

```
python <skill>/scripts/render_pdf.py body.html "<user folder>/Reviews/<number> <Problem Title>.pdf" --title "<Problem Title>"
```

Leave out the number if the problem has none. If that PDF already exists, it is an earlier attempt worth keeping, so add `(attempt 2)` and so on to the new name.

Open the PDF with the Read tool and look at every page for cut-off code, a heading stranded at the bottom of a page, or an overflowing table. Check that every "Line N" in the improvements matches the numbered listing. Fix and render again if needed.

### 5. Add it to the revision README

`README.md` in the user's folder is their revision sheet: a table of every problem they have done, then revision notes grouped by pattern. Each review adds one row to both. Create it if it is missing. Keep it to revision only, with no setup or usage notes.

```
# DSA Revision

## Problems

| # | Problem | Pattern | Solution |
|---|---|---|---|
| <next number> | [<Title>](<problem link>) | [<Pattern>](#<pattern-heading-anchor>) | [PDF](Reviews/<file, spaces as %20>) |

# Patterns

## <Pattern>

**Spot it:** <words or constraints that point to this pattern>

| Problem | Key idea | Don't forget | My attempt | Optimal |
|---|---|---|---|---|
| <Title> | <one line> | <one line> | <approach>: <TC> time, <SC> space | <TC> time, <SC> space |
```

- Problem link: use the one the user gave. Otherwise link the same problem on LeetCode, after checking that the page exists. If there is none, write the title without a link; never guess a URL.
- Group by the pattern of the **optimal** solution, and use the same name in the PDF. Reuse an existing heading when one fits, and use standard names (Two Pointers, Sliding Window, Prefix Sum, Binary Search, Monotonic Stack...), because the mapping only helps if similar problems land together.
- Keep each cell to one short line. If their attempt was wrong, say so in "My attempt" ("Sorting, failed on duplicates").
- For a repeat attempt, update the existing rows and link the new PDF instead of adding new ones.
- If a new problem shows another way to recognise the pattern, add it to "Spot it".

Commit or push only when the user asks.

### 6. Reply

Keep the chat reply short: whether their solution passes, the biggest improvement, their TC/SC against the optimal, and a link to the PDF. The detail is in the PDF.

## What makes the content good

**Be honest about their code.** If it is wrong, say so first and give the smallest failing input. If it is already optimal, say so and keep the improvements section short. Invented criticism teaches them to distrust correct work. Separate real problems (wrong answer, TLE, overflow) from style.

**Improvements are specific.** Each one names the line, says what goes wrong and on which input, and shows the fix as a small before/after. Then give the one idea that would have taken them from their approach to the next one, since that is the step they missed.

**Brute force is spoken only.** Write it as two to four sentences they could say to an interviewer: the idea, its TC/SC, and why the constraints rule it out (or don't). No code and no pseudocode.

**Better and optimal only if they really exist.** Better means a real step up from brute force that is still worse than optimal. If there is none, say so in one line. If the user's own solution is the better or optimal one, label it that way and don't print nearly the same code twice. If their approach is right but has bugs, print the corrected full version under that label ("Better: your approach, fixed"). For each approach give the intuition, the code, and TC/SC. Give the optimal a dry run on a small input as well.

**TC, SC and constraints get the most emphasis**, because they are what an interviewer pushes on:

- Derive each complexity from the code ("the outer loop runs n times, and each element enters the inner `while` at most once, so O(n) in total"). Never just state it.
- Define every variable (n, m, k, V). Separate average from worst case where they differ, such as with hashing or quickselect. Say whether SC counts the output, and include the recursion stack and the sort's own stack.
- Read the constraints as hints: the maximum n gives the slowest complexity that passes, the value range decides `int` or `long long` and whether counting arrays are possible, and the minimum n tells you whether empty input can happen.
- Put the maximum n into each complexity and give the operation count with a pass/TLE verdict. About 10^8 simple operations per second is the usual guide.
- Report the measured times as they came out. If the lower TC ran slower (a hash set often loses to sorting at n = 10^5), say so and explain why, and still say which one the interviewer expects.

| Max n | Slowest complexity that usually passes |
|---|---|
| 10-12 | O(n!) |
| 20-25 | O(2^n) |
| 100 | O(n^4) |
| 500 | O(n^3) |
| 5,000 | O(n^2) |
| 10^5 - 10^6 | O(n log n) |
| 10^7 - 10^8 | O(n) |
| above 10^9 | O(log n) or O(1) |

**Edge cases are for studying.** Each needs the input, the expected output, what the user's code returned, why it is tricky, and **a short C++ snippet that handles it**. Work through these and keep the ones this problem's constraints allow:

- Size: empty, one element, two elements, maximum n
- Values: all equal, duplicates, zero, negatives, the minimum and maximum allowed
- Order: sorted, reverse sorted, already the answer
- Answer: none exists, several exist, at the very start, at the very end, the whole input
- Arithmetic: overflow in sums, products or midpoints, division or modulo with negatives
- Structure: null or single-node list, cycle, skewed tree (recursion depth), disconnected graph, self-loops
- Strings: one character, all the same, case, spaces
- Queries or k: k = 0, k = 1, k = n, k > n

The snippet is the one to four lines that deal with that case, with a comment saying what they do: a guard, a comparison, a `long long` cast, a check done in the right order. Use the variable names of the code in the PDF. If nothing special is needed, show the existing line that already covers the case. Take snippets from the tested files, and test any that aren't in them (such as an extra check for a case the constraints forbid) before printing them.

Leave out cases the constraints forbid, except a classic one, which can be listed as "not possible here because...".

**Write simply.** Short sentences and plain English, with technical terms only where an interviewer would use them. The PDF usually comes to 3-6 pages.
