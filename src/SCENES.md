# Writing walkthrough scenes

A lesson page shows one diagram, a line of facts, one explanation and the controls. A **scene** decides what goes in them, for one approach of one lesson. Scenes live in `src/scenes/<sheet>_<group>.py` (`a_a.py` = A. Basics, Group A), both approaches per lesson, in roadmap order. Read `scenes/a_a.py` and `scenes/b_a.py` first: they set the standard. The panel functions and their arguments are documented in `scene.py`.

## What good looks like

The learner is preparing for interviews and wants the *thinking*, not the code.

- **Every step answers "what did we just decide, and why?"** using the actual values. "Too big. Move the right end inward to get a smaller sum." Never "update the variable".
- **Never repeat a sentence through a whole run.** Explain the rule fully the first time, then say what is particular about *these* values (`say=lambda s: ...` with branches). The lint warns when one sentence appears more than 4 times: treat it as an error.
- **One idea per step.** No bookkeeping steps, no filler. Merge or skip moments that teach nothing.
- **Show the real structure**: bars for heights, arrows for lists, a table for DP with arrows from the cells it depends on, the tree for trees, the exploration tree for backtracking, a number line for intervals or answer ranges. Arrays only when the problem is about an array.
- **Show only what is needed to follow this step**, and always show what the explanation refers to (a hash map being searched must be on screen).
- **The opening frame never gives away the answer.** Pointers may already be at their starting positions (`start=`).
- **Both approaches use the same input**, so the learner can compare the work done. The brute-force ending should say what is wasteful; the optimized opening should say which insight removes it.

## The example input

Check it before writing anything. It must exercise the algorithm: failed attempts before success, a window that both grows and shrinks, both pointers moving, a branch that fails and backtracks, overlapping and separate intervals, DP cells that use every transition, a tree with uneven branches. Keep the current one unless it truly fails to exercise the algorithm; then replace it with `example(id, args, expected)`; keep it small (arrays 5-9 items, strings up to 9, grids up to 5x5, trees 6-9 nodes, graphs 5-7 vertices) and valid for the original problem. **Work out `expected` by hand**: the build runs both solutions against it. The old example is kept as a test automatically.

## Anatomy

    scene(ID, 'fast', view=view, start='while left < right',
          plan=['Start with the widest pair', 'Measure the area', 'Move the shorter wall inward'],
          intro='...', outro=lambda s: f'...',
          steps=[step('max_area = max', plan=1, tone='good', title=..., calc=..., say=...)],
          facts=lambda s: [('area', s.area), ('best', s.max_area, 'good')])

- `step(at)` matches the start of a statement in the solution, ignoring spaces. The snapshot is taken **after** it completes (`before=True` for just before). All text arguments may be functions of the state `s`.
- `s.name` is the live variable, `None` if not assigned yet. Inside nested functions, outer variables are visible too. Linked-list, tree and graph nodes have `.val .next .left .right .neighbors`.
- `s._branch` whether the matched condition held · `s._prev` state at the previous frame · `s._init` the untouched input · `s._ret` value being returned · `s._sub` item from `expand` · `s._phase` is `'start'`, `'step'` or `'end'` · `s._result` final answer · `s._calls`, `s._call` recursion · `s._n` frame number.
- `s._prev` is the previous *frame*, and loop variables keep old values after a loop: guard for stale values, `None`, and the end phase in `view`.
- `where=` drops uninteresting moments, and `expand=lambda s: range(n)` turns one built-in operation (a sort, a slice comparison) into several honest frames. `condense=(head, tail)` shortens long runs. Pass a third argument, `condense=(head, tail, describe)`, to summarize the work in the omitted frames. `describe` receives the omitted frame dictionaries.
- `plan`: 2-5 plain-English steps of the method; each frame highlights one.
- `view` must return **the same panels in every frame** (same function, label, side), empty when unused. Use at most three. `side=True` puts small helpers (map, stack) beside the diagram.
- `facts`: at most 5 live variables and their current values (see "Value cards" below). The answer is added to the last frame for you.

## Never skip work silently

A learner who sees a pointer jump from 1 to 8 thinks the page is broken. `check.py` compares passes through the solution's `for` and `while` statements with the frames. A frame covers a pass when it comes from within that pass, including from a helper called inside it. Resolve uncovered passes in this order of preference:

1. **Draw it.** Loosen `where=`. Up to 45 frames is fine for brute force. Never change the example to get fewer frames: learners know these inputs. Attempts (pairs, starts, windows, candidates, subsets) should be drawn whenever possible, above all in brute force: watching the loops move is the lesson.
2. **Say it.** `gap=lambda s: ...` on the scene writes a line above the step: *In between, not drawn: "R at 2 to 7 with L at 0. The level stays 1, so none beats width 8."* Build it from `s._gap`, a list of `(loop source, {variable: value})`, name what was tried, and make sure it is true.
3. **Declare it routine.** `routine={'while stack': 'the step shows the finished flood fill'}` is only for passes that are not separate attempts: scanning letters inside one comparison, building a map, checking four neighbours. The step's own text must describe that work as a whole. Never use it for a loop named in the plan.

## Traps earlier authors hit

- `step(at)` matches **every** statement with that prefix (three `left += 1` lines are three matches): use a longer prefix or `where=`.
- `condense` can drop the step that finds the answer. Check that the winning moment is still shown.
- A `before=True` step on a line that makes two recursive calls fires again when control returns to it: filter with `where=`.
- Inside recursion an unassigned variable shows the parent call's value: use `s._call` to be sure whose state you draw. At a call's own return line it is not yet marked done, so take its value from `s._ret`.
- After `results.append(...)` the count already points at the next call in `ops`: use `before=True`.
- Decision trees of plain choices use `nary`/`calltree`; anything with left and right children uses `tree`, which shows the side.
- `side=True` panels are 240px wide: long map values belong in the main column.
- A label must match its colour: `done` is muted green, only `dim` is faded.
- On a phone, long lists scroll and follow the pointer. Prefer 5-7 nodes and short pointer names.
- `bars` start at zero, so close values (69-76) look equal: choose values with visible differences.

## Colours mean the same thing everywhere

`active` orange: being looked at now · `good` green: accepted, found, best · `bad` red: rejected · `info` blue: window, candidate, reference · `alt` purple: second reference or target · `pink` third · `done` muted green: finished · `dim` faded: ruled out.

## Words

Plain, short, second-person-free sentences. Title up to 60 characters, `say` up to 230 (aim for 120), plan items up to 64. No Python, no `snake_case`, no `==`, no `a[i]`; use ×, −, ≤, ≠, → and quote strings with double quotes. Say "position" for index. Check grammar for singular/plural. Aim for 7-25 frames per approach, never above 45.

## Check, look, fix

    python3 src/check.py a_a            # lint the group
    python3 src/check.py a_a 1 206      # also print storyboards: read every line as a learner
    python3 src/build.py --group a_a    # write the pages
    node src/test_visual_quality.js --group a_a     # every frame, desktop and phone
    node src/shots.js /tmp/x.png 1366x768 1:fast:mid 1:brute:3 11:fast:end   # then open the image

The checks cannot tell whether a sentence is **true**. Compare each storyboard with the numbers in it, and look at real screenshots (opening, two middle frames and the end) for every lesson.

## Value cards (`facts`)

Value cards show the code's variables and the values they hold now (sizes for lists, maps and heaps), so the learner sees whether space stays constant or grows with n. Never show a complexity label such as O(1) or a work counter such as "pairs tried" in the interactive; complexity is stated only below, with the code. Show at most 5 per step.
