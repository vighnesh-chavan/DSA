# DSA Study

[Open the study site](https://vighnesh-chavan.github.io/DSA/)

An interactive, offline-friendly Python interview study project based on the ProductBased-Roadmap's four DSA sheets. The roadmap preserves the original sheet order, priority groups (A–E), serial numbers, problem links and difficulties.

## Contents
400 lessons, 20 priority groups. Each lesson has a brute-force and an optimized approach, both with an interactive walkthrough, readable Python, a breakdown, complexity, edge cases, tests and an interview check. Studied status is stored in the browser.

## Study
Open `index.html` in a browser. Every lesson is one self-contained HTML page with a dark and a light theme. Switch approaches, step forward or back, jump with the slider, or start again. The walkthrough shows the algorithm's real state (arrays, pointers, linked nodes, trees, graphs, tables) and explains each decision in plain words. The Python is explained separately below it.

### Visualization-first practice

For the sets listed in `src/study_sets.json`, the study sequence is: understand the problem, attempt it for 15–20 minutes, reveal the intuition without code, predict and step through both approaches, dry-run a different input, practise with prediction puzzles and flashcards, understand the reasoning, then reveal the Python and implement it independently. The 15–20 minute attempt guidance appears only on the roadmap homepage; lesson pages implement the sequence through their actual content, not repeated study instructions. The hand-written reasoning and dry-run inputs live in `src/study_notes.py`. All four sheets and all five priority groups use this sequence.

Prefer predicting a state change before revealing it. A lesson is learned when you can explain and implement the algorithm yourself, not just recognize the solution.

## Maintain
Sources live in `src/`. Walkthrough scenes are in `src/scenes/`, one file per priority group; `src/SCENES.md` explains how to write them. The build runs the real solution to collect each step's state, and checks every example and test case.

Use Python 3.14 or newer for building and checking the scenes. Python 3.12 traces one-line loops differently and drops steps from lessons such as 959 and 212.

```
python3 src/build.py                 # writes src/site/
python3 src/test_scene_coverage.py   # loop coverage regression tests
python3 src/check.py all             # scene checks
node src/test_events.js              # every step changes something visible
node src/test_visual_quality.js      # every step in a browser, desktop and phone
node src/test_study_flow.js          # study flow and practice UI in a browser (--group a_b)
node src/test_study_flow_dom.js      # study flow data and JavaScript checks (no browser)
cd src && node test_roadmap.js site/index.html
```

The browser checks need `npm install` in `src/` and a Playwright Chromium. To publish, copy `src/site/index.html`, `src/site/favicon.svg`, and `src/site/lessons/` to the repository root and push to `main`; GitHub Pages deploys from there.
