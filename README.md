# DSA Study

[Open the study site](https://vighnesh-chavan.github.io/DSA/)

An interactive, offline-friendly Python interview study project based on the ProductBased-Roadmap's four DSA sheets. The roadmap preserves the original sheet order, priority groups (A–E), serial numbers, problem links and difficulties.

## Current checkpoint
- **A. Basics → Group A:** all 20 lessons written, with executable brute-force and optimized Python implementations, examples and tests.
- **A. Basics → Group B:** all 20 lessons authored and test-checked.
- **A. Basics → Group C:** all 20 lessons authored and test-checked.
- **A. Basics → Group D:** all 20 lessons authored and test-checked.
- **A. Basics → Group E:** all 20 lessons authored and test-checked.
- **B. Intermediate → Group A:** all 20 lessons authored and test-checked.
- **B. Intermediate → Group B:** all 20 lessons authored and test-checked.
- **B. Intermediate → Group C:** all 20 lessons authored and test-checked.
- **B. Intermediate → Group D:** all 20 lessons authored and test-checked.
- **B. Intermediate → Group E:** all 20 lessons authored and test-checked.
- **C. Trees & Graphs → Group A:** all 20 lessons authored and test-checked.
- **C. Trees & Graphs → Group B:** all 20 lessons authored and test-checked.
- **C. Trees & Graphs → Group C:** all 20 lessons authored and test-checked.
- **C. Trees & Graphs → Group D:** all 20 lessons authored and test-checked.
- **C. Trees & Graphs → Group E:** all 20 lessons authored and test-checked.
- **D. Advanced → Group A:** all 20 lessons authored and test-checked.
- **D. Advanced → Group B:** all 20 lessons authored and test-checked.
- **D. Advanced → Group C:** all 20 lessons authored and test-checked.
- **D. Advanced → Group D:** all 20 lessons authored and test-checked.
- **D. Advanced → Group E:** all 20 lessons authored and test-checked.
- **Complete:** 400/400 roadmap problems, 20/20 priority groups. Both implementations pass 2,324 example and edge-case executions; all 10,902 interactive frames pass the automated runtime checks.
- Pending problems are listed, not labeled as completed. Personal studied status is stored in the browser, not synced to a spreadsheet.

## Study
Open `index.html` in a browser. Every lesson is a self-contained HTML page. Initial theme is dark, with a light-mode toggle. Switch approaches, step forward/back, inspect pointers and variable state, and reset. The interactive displays semantic algorithm events, not Python lines. Every Next step is one completed candidate, meaningful data structure transition or decision. Python is explained separately. Actual execution is used internally to validate event values. Color-coded pointers, genuine links, water fills, matrix and graph states, formula panels, seek controls and execution history make each transition visible.

## Maintain
The source files live in `src/`. Run `python src/build.py` to generate `src/site/`, then copy its contents to the repository root (preserving README and src). Python examples and edge tests are checked as part of generation. Run `node src/test_events.js src/site/lessons` to verify every event changes visual/working state. `node src/test_visual_quality.js src/site/lessons` checks diagram contracts, pointer and water behavior, seek and history. `src/test_site.py` provides a browser regression test; it needs Playwright and Chromium installed.

For GitHub Pages, choose **Settings → Pages → Deploy from a branch → main → / (root)** if not already enabled. Push verified changes to main whenever ready.
