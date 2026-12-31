# Project instructions

## Top rules

1. Never mention Claude or any other AI agent's name in commits: no names in the message and no `Co-Authored-By` or "Generated with" lines.
2. For big changes, use subagent-driven development to get them done fast: a stronger model orchestrates (e.g. Opus) and faster models run as subagents (e.g. Sonnet).
3. Never forget rules 1 and 2.

## Walkthrough layout

Order is fixed: diagram, then current values, then the explanation, then the Previous / Next controls. **Controls always go below the diagram and explanation, never on top.** Keep the normal walkthrough button label “Next step →”; do not rename it to “Reveal next”. To make everything fit on screen, remove wasted space; do not move the controls or shrink the data.

## Who this is for

This project is for its owner and for any beginner who wants to understand DSA just by looking at the interactive. A lesson that is correct and passes every script but is hard to learn from has failed. Judge each lesson by looking at the rendered steps as a beginner, using the learner test (4.0) in `docs/interactive-testing-guide.md`, before calling it tested. When one problem is reported in a lesson, recheck the whole lesson.

## General

- Value cards under the diagram show the code's variables and the values they hold now (sizes for lists, maps and heaps), so the learner sees whether space stays constant or grows with n. Never show a complexity label such as O(1) or a work counter such as "pairs tried" in the interactive; complexity is stated only below, with the code.
- When testing or reviewing lessons, follow `docs/interactive-testing-guide.md`.
- Follow the exact order in src/roadmap.json: A. Basics groups A–E; B. Intermediate A–E; C. Trees & Graphs A–E; D. Advanced A–E. Keep original question serials and priorities.
- Only mark a lesson ready when both approaches, real algorithm trace, examples, edge cases, test cases, correctness rationale, complexity with variable definitions, and an interview check are present.
- Use readable Python, conventional signatures, snake_case variable names, concise explanatory comments and straightforward logic. For in-place mutations or design problems, test the actual mutation/operation contract.
- Put the interactive before complete code. Show real state, not a generic static dry run. Spatial indices/pointers, actual bars/water, matrix cells, window, hash map, linked-node arrows, tree/graph edges or DP cells as appropriate. The visual state and code must agree. Give previous/next/reset, approach switch, progress and next logical operation.
- Dark default, accessible sun/moon toggle, mobile-first responsive pages, no external runtime libraries or network dependency. Preserve the self-contained HTML note format.
- Verify examples and edge tests, and exercise controls in a browser when available; disclose exceptions. Do not fabricate completed lessons or modify the source workbook.
- Push verified changes to main whenever ready. Work branches are optional; deploy only from main. Do not change unrelated repositories.

Latest teaching preference (applies to **every** question): use the interactive to teach logic, thought process and flow, with visible current pseudocode or natural-language logic plus an explanation of why and real state changes. The complete Python code belongs in separate solution sections, each followed by a code breakdown with small snippets explaining what that piece does and why. Do not substitute a syntax-only trace for algorithm thinking. Regenerate prior lessons if this format changes.

MANDATORY correction: the interactive must never contain actual Python, code-line numbers, code highlighting, or a line trace. It is a logic-only algorithm animation. Every Next/Previous step changes a meaningful visual state (pointer, candidate, window, meaningful map/queue/stack, decision or answer), not an individual statement. Write an authored scene in `src/scenes/` for each problem and both approaches (see `src/SCENES.md`); group calculations and bookkeeping. Summarize what happened and why in natural language; keep all Python implementation and breakdowns below the interactive. Run `python3 src/check.py all` and `node src/test_events.js` for all generated pages and reject any unchanged visual frame. For water, show fill and actual evaluated pair/cell, record best or accumulated water in the same event. For lists, trees, graphs and DP, use genuine spatial representations, not just serialized data.

Diagram quality: use role-specific colors and readable labels, visible movement or meaningful state changes, compact responsive stages, current calculation and reason, and seekable execution history. Keep diagrams faithful to the demonstrated algorithm, including actual arrow direction and null references. Run test_visual_quality.js as well as test_events.js before publishing.

## Visualization-first study flow

For the lessons in every set listed in `src/study_sets.json` (sheet and priority group, such as `a_b`), follow this exact learning sequence: problem overview and existing example → independent 15–20 minute attempt → reveal both approaches' intuition without code → predict and visualize → independent dry-run of a different input → puzzles and flashcards → why the algorithm works → reveal Python, breakdown and complexity → independently implement. State the attempt guidance only once on the roadmap homepage; do not add an attempt card, repeated learning-flow list, or generic study instructions to every lesson. Use concise section headings and problem-specific content, not boilerplate. The user explicitly wants the complete learning sequence, not separate end-to-end brute-force/optimized tracks. Preserve the authored diagram, live variable cards and controls in their original order. Ask the learner to predict the next logical state before revealing it. Provide a distinct dry-run input with an answer reveal, a problem-specific trace prediction puzzle and revealable flashcards. Explain why the method works before the initially collapsed Python and its breakdown; finish with independent implementation and testing. Write each lesson's "Why the algorithm works" text and dry-run input by hand in `src/study_notes.py`: the why must explain what stays true and why skipped options cannot be the answer, never repeat the steps, and the dry-run input must reach the optimized approach's key decision. The question after the explanation must never make the walkthrough taller than the screen. Keep Groups C–E unchanged until the owner requests their rollout; Group B was requested on 2026-12-31. Do not replace real traces or existing tests with generic teaching content.
