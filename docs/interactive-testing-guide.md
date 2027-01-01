# DSA Interactive Testing Guide

How to test the interactives on this site (https://vighnesh-chavan.github.io/DSA/).
Written for an AI coding agent or a human tester.
Follow this exactly so test reports are consistent week to week.

## 1. What testing means here

Testing = verifying the **logic/flow shown in the interactive is correct**,
for **both** the brute-force and the optimized approach.

**Correct is not enough: it must also teach.** This site is for its owner and
for any beginner who wants to understand a DSA problem just by looking at the
interactive. A lesson that is correct, passes every script and is still hard to
learn from has FAILED. Do the learner test (4.0) first, before the correctness
checks.

It is **not** mainly about whether buttons work. Only mention a control/button
issue if it prevents following the logic.

For every lesson in scope, step through both visualisations from start to
finish and check every step. Do not sample a few steps and assume the rest.

## 2. Scope rules

- Test **by priority group only**, one group at a time, as instructed for that
  session (e.g. "Priority Group A of Sheets A, B and C").
- The site has 4 sheets (A Basics, B Intermediate, C Trees & Graphs,
  D Advanced), each with priority groups A-E of 20 lessons.
  One priority group across all sheets = 80 lessons. Confirm the exact scope
  (which sheets, which group) before starting, and state it in the report.
- Do not test lessons outside the instructed scope.
- Testing happens week by week on request. Do not assume a standing schedule.
- Never claim a lesson was tested if it was only enumerated. If coverage is
  partial, list exactly which lessons remain untested.

## 3. Intentional design — do NOT flag these

- **The final diagram shows the best/answer state**, not necessarily the
  algorithm's literal end state (e.g. Container With Most Water ends
  highlighting the best pair). This is deliberate: it shows which state was
  the correct answer. Do not report it as a bug.
  - Exception: if the values/labels inside that final state are themselves
    wrong (wrong counts, wrong cut position, "shortest window: N" when the
    answer is "BANC"), that IS an issue. The state shown must be a correct
    answer state.
- Group/subset output order may differ from the stated output when order is
  not significant — only flag it as a minor "note that order doesn't matter"
  item, not a logic error.

## 4. Per-lesson checklist

Run this checklist twice per lesson: once for brute force, once for optimized.

### 4.0 Learner test (do this first)
Look at the rendered steps as someone who has never seen this problem. Do not
rely on knowing the algorithm or the code. Scripts cannot answer these
questions; only looking at the pictures can.

- [ ] **Right method.** The optimized approach is the one an interviewer
      expects, and the first approach is a natural first idea. If a better
      known method exists, teach that one.
- [ ] **The picture carries the idea.** Cover the text: the key idea is still
      visible in the diagram. The layout itself should explain it (e.g. in 138
      each copy sits below its original, so weaving is only arrows changing).
- [ ] **Eyes know where to look.** At each step the arrow, cell, pointer or
      value that matters stands out, and everything else is quiet.
- [ ] **One meaning per colour**, the same through the whole walkthrough, with
      a legend or label when it is not obvious.
- [ ] **The goal is clear at the start.** The opening says what we want and
      why the approach should work, in plain words.
- [ ] **Phases are named** when the algorithm has them (Pass 1, Pass 2, ...).
- [ ] **Every step teaches something.** Merge pure bookkeeping into the
      operation it belongs to and say so in the text. Never skip it silently.
- [ ] **Why, not only what.** Each decision gives its reason in simple words.
- [ ] **The two approaches show the gain.** After both, a beginner can say what
      the optimized one avoids.
- [ ] **Nothing misleads.** The picture shows what the code really stores and
      compares, not a simplified stand-in:
      nodes in a map or set appear as addresses (`A1 → B1`), not values;
      stored positions appear as positions (`4: 7` = position: value);
      a key appears as the real key (letter counts, not sorted letters);
      a count is labelled as a count (`4 records`, not `4`);
      equal items can be told apart (`1 · list 2`);
      every card is a real variable; no text claims more than is true.
- [ ] After the last step, a beginner could explain the method in their own
      words. If not, name what is missing and redesign that part. Fixing only
      the reported sentence is not enough.

When a tester or the owner reports one problem in a lesson, repeat this whole
test for that lesson, not only the reported point.

### 4.1 Algorithm correctness
- [ ] The algorithm shown is actually the correct algorithm for the problem.
- [ ] It computes the correct final answer for the example input.
- [ ] The final answer matches the stated expected output.
- [ ] Edge cases the flow touches are handled correctly (empty input,
      duplicates, negatives, single element, already-sorted, etc. — whichever
      the example or narration claims).

### 4.2 Step-by-step flow
- [ ] Every step's pointer/variable movement is correct for that algorithm.
- [ ] Comparisons shown are the comparisons the code actually makes, in the
      same order, with the operands written the right way round
      (e.g. not "right half in order: 8 > 1" when the code compared left vs mid).
- [ ] Variable value cards/labels match the diagram at every step
      (counts, window contents, stack/heap contents, visited sets, DP table).
- [ ] **One logical operation per step.** Inserting a node or separating a
      pair is one operation even if it changes two arrows. Flag steps that combine operations
      (e.g. record answer + move both pointers + skip duplicates in one
      narration) and operations that are silently omitted
      (e.g. duplicate-skipping, neighbour mismatch checks, null-pointer
      wiring, forced closing brackets).
- [ ] **Pointers that move together are one step.** If the code moves two
      pointers in the same round with no check between them (slow one step and
      fast two, or both one step), show both moves in a single step and check
      the loop condition before or after the pair, never between. Splitting them
      looks like two rounds and breaks the gap the method relies on. This also
      holds when reversing a list: `previous` and `current` move in one step
      after the arrow is flipped. Keep moves apart only when a check or a
      changed link comes between them.
- [ ] If steps are sampled or combined deliberately, the narration must say
      so. Flag any claim like "built every candidate" when only a subset is
      shown (e.g. 25 of 64 candidates).
- [ ] No duplicated steps: consecutive steps with identical narration/diagram
      are an issue, especially when an index changed but is not shown.
- [ ] Iteration order is deterministic and pedagogically sane
      (row-major for grids, index order for arrays). Flag set-iteration or
      hash-order traversal in visualisations.
- [ ] Recursion flows show call/return clearly: remaining subproblem, choice
      tried, and what min()/max() arguments mean (answers, not amounts).
      Claimed call counts must match steps shown.

### 4.3 Narration and reasoning
- [ ] Narration text matches what the diagram does at that step.
- [ ] The **invariant/reasoning** for each non-obvious move is stated and
      valid (why moving the shorter wall is safe, why the window can shrink,
      why a run only starts at a value with no predecessor).
- [ ] Historical/monotonic variables are explained when they behave
      counter-intuitively (e.g. max_frequency never decreases, so the current
      window may look invalid while the recorded answer stays correct).
- [ ] Non-improving candidates are either recorded or explicitly skipped
      with a reason, so the learner can see why they were rejected.
- [ ] Skipping rules (irrelevant characters, visited cells) are applied
      consistently, or the inconsistency is explained.

### 4.4 Code shown
- [ ] The logic step shown matches what the code does at that point. The
      interactive itself must not contain code, line numbers or line
      highlighting (see `AGENTS.md`); the full code sits below it.
- [ ] The code itself is correct, idiomatic Python, and uses descriptive
      variable names (start/end, left/right, current_char, last_seen,
      longest_length — never bare i, j, k, ch, s).
- [ ] The same variable names are used in diagram labels, value cards,
      narration, breakdown, and code.
- [ ] **Code breakdown completeness:** every meaningful line of the solution
      appears in the breakdown. Flag omitted key lines
      (e.g. the answer.append(...) line, a recursive call to one child,
      an indegree increment, a relaxation update).
- [ ] **Code breakdown accuracy:** each bullet explains what that line does
      *in this lesson*. Flag generic/template text that is wrong or
      meaningless here (e.g. `mid += 1` described as a binary-search
      midpoint in Dutch-flag partition; sorting described as preparation
      for "the next search"; a child-gain variable called a "left boundary";
      "compute the next X using the expression on the right").

### 4.5 Complexity claims (in the code section below, never in the interactive)
- [ ] Time and space complexity match the flow actually shown.
- [ ] Variables in the bound are defined (n = ?, k = ?).
- [ ] Space claim is justified (what structure holds what).
- [ ] "Expected/average time" is used only for genuine hash-table
      average-case claims, and explained. Deterministic loops get
      deterministic bounds.
- [ ] Recursion/stack space is related to input/tree height where relevant.
- [ ] No trivial special-case notes that add no insight
      (e.g. "O(n) when k=1" for an O(n log k) heap solution).

### 4.6 Quiz
- [ ] Reveal the quiz answer and verify it is actually correct.
- [ ] The explanation is sound and targets the most common mistake.
- [ ] No other option is also defensibly correct.

### 4.7 Variable cards = live variables and their values
The interactive must not mention time or space complexity anywhere. The cards
under the diagram show the variables and data structures the code actually
uses, with the values they hold now, so the learner can see for themselves
whether the space stays constant or grows with n. The stepping itself (Previous/Next through
the operations) represents the **time** the algorithm takes. Keep those two
roles clean:

- [ ] Every variable card corresponds to a real variable or auxiliary data
      structure in the shown code (e.g. a hash map, a stack, left/right
      pointers, a running best). If it is not in the code, it should not be
      a card.
- [ ] Arrows in the diagram use the same names as the cards and the code
      (`left`, not "start"; `index`, not "now"). Role words such as "cheapest"
      are fine when they explain something. `src/pointer_names.py` holds the
      mapping, and the build refuses the vague names.
- [ ] The build refuses a page whose card name is not a variable or argument in
      the code shown on it, or that has no cards. Values still need checking.
- [ ] Cards show variables and their current values, never a complexity label
      such as "O(1)". Complexity is stated below the interactive only.
- [ ] No invented metrics/counters that are not part of the algorithm
      (e.g. "pairs tried: 3" in Two Sum brute force — the code has no such
      variable, and it does not represent extra space; the number of steps
      already shows the time taken).
- [ ] All significant auxiliary space is represented: if the code builds a
      map/set/stack/DP table, a card/structure view shows it growing.
- [ ] Brute force vs optimized cards make the space trade-off visible
      through values alone (e.g. brute force keeps two variables, while the
      optimized map gains entries), with no complexity written.
- [ ] Card values update exactly when the code updates that variable —
      no earlier, no later.

### 4.8 Final state
- [ ] Final diagram shows the best/answer state (intentional, see section 3)
      **and** every label/value in it is correct for that state.
- [ ] No artefacts that look like data (e.g. "None" drawn as list elements,
      stale "before round" rows equal to final rows, queues left non-empty
      with no explanation).

## 5. Site-level checks (brief, secondary)

Only after lesson logic, and only briefly:
- Home page: sheet/group filters combine correctly, search matches problem
  name and LeetCode number, studied checkboxes update the progress count.
- Empty search/filter result shows a "no results" message, not just "0".
- Theme choice persists across pages.
- Sticky step controls do not cover diagram labels/values at narrow widths.
- Lesson-to-lesson and LeetCode links point to the right targets.
- No broken images/assets on tested pages.

## 6. How to report

Report **problem by problem, listing only the problems that have an issue**.
Do not list clean problems. Do not pad the report with passes.

Format:

```
Scope tested: <sheets + priority group> (<n> lessons, brute + optimized)
Headline: <one line — e.g. all answers correct, issues are flow presentation>

A. Basics
- <Problem name> — <issue: approach (brute/optimized), step if known,
  what the interactive shows, why it is wrong/misleading,
  what it should show instead>
- ...

B. Intermediate
- ...

C. Trees & Graphs
- ...

Recurring patterns: <generator-level issues seen across lessons,
e.g. generic breakdown text, omitted breakdown lines, combined steps>
Not tested: <anything in scope not covered, exactly>
```

Rules for the report:
- Every issue names the problem, the approach (brute/optimized/both), and
  the step number when there is one.
- Say what it should show instead, not just that it is wrong.
- Separate logic errors (wrong flow/values/claims) from minor presentation
  notes, but keep both in the same per-problem list.
- Call out recurring generator-level patterns once at the end instead of
  repeating them under every problem.
- Only report issues actually observed while stepping through. Never invent
  or infer an issue in a lesson that was not opened.
- State coverage honestly: lessons tested / lessons in scope, and the exact
  remainder if incomplete.

## 7. Known recurring issue patterns (from Group A, Sheets A-C, 2026-12-30)

Watch for these first in new groups; they likely come from the generator:
1. Generic code-breakdown bullets that do not match the lesson.
2. Key code lines omitted from the breakdown.
3. Combined or silently omitted operations in narration.
4. Final-state labels/values wrong inside an otherwise intended answer state.
5. "Expected time" used for deterministic bounds.
6. Identical consecutive steps when an unshown index changed.
7. Sampled enumeration narrated as exhaustive.
8. Non-deterministic (set/hash) iteration order in visualisations.
9. Variable cards showing invented metrics (e.g. "pairs tried") instead of
   the actual auxiliary variables/structures that make up the extra space.
