"""Visualization-first lesson layout for Priority Group A.

This augments the canonical lesson shell rather than changing the authored scene
data or Python solutions. Applying it to an already-published page preserves
the exact trace (including frame order and variable values), tests and code.
"""
import html
import json
import re


_STUDY_CSS = """
/* Group A: active study stages; all content remains in the offline lesson. */
.study-stage{scroll-margin-top:12px}
.study-flow-route{color:var(--muted);font-size:.88rem;margin:0 0 12px}
.study-stage details{background:var(--bg);border:1px solid var(--border);border-radius:12px;margin:10px 0;padding:10px 14px}
.study-stage summary{color:var(--text);padding:3px 0}
.study-stage details[open]>summary{margin-bottom:10px}
.study-stage ol,.study-stage ul{padding-left:22px;margin:6px 0 10px}
.study-stage li+li{margin-top:4px}
.study-stage textarea{display:block;width:100%;min-height:76px;resize:vertical;color:var(--text);background:var(--bg);border:1px solid var(--border);border-radius:10px;padding:10px;font:inherit}
.study-stage textarea:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.study-stage label{display:block;margin:12px 0 6px;font-weight:650}
.study-case{display:block;padding:10px 12px;border-radius:10px;border:1px solid var(--border);overflow-wrap:anywhere;background:var(--bg)}
.study-case code{display:block;white-space:pre-wrap;overflow-wrap:anywhere}
.study-why-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.study-reason{min-width:0;background:var(--bg);border:1px solid var(--border);border-radius:12px;padding:12px 14px}
.study-reason h3{margin:4px 0 6px}
.study-reason .eyebrow{color:var(--accent)}
#study-source .code-part{background:var(--surface)}
#study-source .code-part pre{background:var(--bg)}
#study-predict{display:inline;font-weight:700;color:var(--accent)}
@media(max-width:700px){.study-why-grid{grid-template-columns:1fr;gap:10px}.study-stage details{padding:10px 12px}}
"""

_PREDICTION_JS = r"""
/* Ask for a mental prediction from the currently visible state, never the
   unseen next state. Next still advances the real authored frame. */
function studyPrediction(f,data,i){
 const last=data.frames.length-1;
 if(i===last)return 'Can you explain the result?';
 if(i===0)return 'What is your first move?';
 const kinds=new Set(f.view.map(p=>p.t));
 if(['linked','pairs'].some(t=>kinds.has(t)))return 'Next pointer or link change?';
 if(['tree','nary','graph'].some(t=>kinds.has(t)))return 'Which node or value is next?';
 if(['map','stack','heap','queue'].some(t=>kinds.has(t)))return 'What changes in storage next?';
 if(['grid','matrix','table'].some(t=>kinds.has(t)))return 'What cell or value changes next?';
 if(['array','bars','numline','lane'].some(t=>kinds.has(t)))return 'Which position or value is next?';
 return 'What happens next, and why?';
}
"""

# Lesson HTML follows the layout emitted by build.lesson_page. Match only the
# HTML before the data script, and fail rather than silently altering a page
# with a changed or missing structure.
_SECTION = re.compile(
    r'<section><h2>(?P<title>.*?)</h2>'
    r'(?P<reason><h3>Thought process</h3><p>.*?</p>)'
    r'(?P<source><h3>Python implementation</h3>.*?)</section>',
    re.S,
)
_EXAMPLE = re.compile(
    r'<div class="example"><b>Input</b><code>(.*?)</code>'
    r'<b>Output</b><code>(.*?)</code></div>', re.S
)
_TEST_ROW = re.compile(
    r'<tr><td><code>(.*?)</code></td><td><code>(.*?)</code>'
    r'</td><td class="answer">Pass</td></tr>', re.S
)


def _esc(value):
    return html.escape(str(value))


def _once(page, old, new):
    if page.count(old) != 1:
        raise ValueError(f"Expected exactly one lesson marker: {old[:85]!r}")
    return page.replace(old, new, 1)


def _size(value):
    """A rough manual-work estimate for choosing a nontrivial verified test."""
    if isinstance(value, dict):
        return sum(_size(v) for v in value.values())
    if isinstance(value, list):
        return sum(_size(v) for v in value)
    if isinstance(value, str):
        return len(value)
    return 1


def _choose_case(body):
    main = _EXAMPLE.search(body)
    if not main:
        raise ValueError("Lesson has no main example")
    main_input = json.loads(html.unescape(main[1]))
    tests = [
        (args, expected)
        for args, expected in _TEST_ROW.findall(body)
        if json.loads(html.unescape(args)) != main_input
    ]
    if not tests:
        raise ValueError("Lesson has no distinct verified dry-run input")
    # Favor a case with enough operations to practice but not a long trace.
    # Every candidate's expected value was already verified by both solutions.
    def score(case):
        size = _size(json.loads(html.unescape(case[0])))
        return min(size, 8) - max(0, size - 18) / 8
    return max(tests, key=score)


def _intuition(approach, title, mode):
    opening = _esc(approach["frames"][0]["say"])
    steps = "".join(f"<li>{_esc(step)}</li>" for step in approach["plan"])
    return (
        f'<details id="study-intuition-{mode}"><summary>{title} — intuition</summary>'
        f'<p>{opening}</p><ol>{steps}</ol></details>'
    )


def apply_study_flow(page):
    """Return Group A active-study HTML; caller decides scope.

    Existing source and frame JSON are unchanged apart from wrapping source in
    reveal controls and inserting the study prompt. The transform is idempotent.
    """
    if 'id="study-attempt"' in page:
        return page
    if '<section class="walk" id="walk">' not in page:
        raise ValueError("A study flow requires an authored walkthrough")
    script_at = page.rfind("\nlesson(")
    script_end = page.rfind(");</script>")
    if script_at < 0 or script_end < script_at:
        raise ValueError("Lesson trace marker not found")
    data = json.loads(page[script_at + len("\nlesson("):script_end])

    end_main = page.index("</main>")
    body = page[:end_main]
    tail = page[end_main:]
    edge_start = body.index("<section><h2>Edge cases</h2>")
    edge_end = body.index("</section>", edge_start) + len("</section>")
    tests_start = body.index("<section><h2>Test cases</h2>", edge_end)
    tests_end = body.index("</section>", tests_start) + len("</section>")
    original_solutions = body[edge_end:tests_start]
    approaches = list(_SECTION.finditer(original_solutions))
    if len(approaches) != 2 or "".join(m[0] for m in approaches) != original_solutions:
        raise ValueError("Expected exactly two canonical solution sections")
    args, expected = _choose_case(body)
    titles = [m["title"] for m in approaches]
    modes = ["brute", "fast"]

    attempt = (
        '<section class="study-stage" id="study-attempt">'
        '<h2>Attempt before revealing</h2>'
        '<p class="study-flow-route">Understand → Attempt → Intuition → Predict &amp; visualize'
        ' → Dry-run → Explain → Code → Implement</p>'
        '<p>Give yourself 15–20 minutes. Read the goal and example, then sketch a solution '
        'without looking at the explanations or code. Try a direct approach first.</p>'
        '<p>If stuck, reveal the intuition below — not the Python.</p></section>'
    )
    intuition = (
        '<section class="study-stage" id="study-intuition">'
        '<h2>Understand the intuition</h2>'
        '<p>Reveal one approach at a time. Picture its operations in your head, '
        'then use the matching walkthrough to check your thinking.</p>'
        + "".join(_intuition(data[mode], title, mode) for mode, title in zip(modes, titles))
        + '<p><strong>Predict first:</strong> Before each reveal in the diagram, say what will '
        'change next and why. Compare your prediction with the actual next state; '
        'use Previous to revisit a move.</p></section>'
    )
    dry = (
        '<section class="study-stage" id="study-dry-run">'
        '<h2>Dry-run a different input</h2>'
        '<p>Without looking at the source or the expected result, manually run the optimized '
        'approach for this new input. Draw the relevant data structure, track the '
        'variables after each operation, and work out the final answer.</p>'
        f'<div class="study-case"><strong>Input</strong><code id="study-dry-run-input">{args}</code></div>'
        '<label for="study-dry-run-notes">Your dry-run notes (optional)</label>'
        '<textarea id="study-dry-run-notes" rows="3" placeholder="Initial state → next move → updated values → answer"></textarea>'
        '<details id="study-dry-run-answer"><summary>Reveal expected output</summary>'
        f'<div class="study-case"><code id="study-dry-run-expected">{expected}</code></div>'
        '<p class="muted">Compare with your result. If it differs, find the first state '
        'where your reasoning went wrong and revisit the walkthrough.</p></details></section>'
    )
    why = (
        '<section class="study-stage" id="study-why">'
        '<h2>Explain why the algorithm works</h2>'
        '<p>Try explaining both approaches in your own words. What does each step guarantee, '
        'and what repeated work does the optimized approach avoid?</p>'
        '<div class="study-why-grid">'
        + "".join(
            f'<div class="study-reason"><div class="eyebrow">{m["title"]}</div>{m["reason"]}</div>'
            for m in approaches
        )
        + '</div></section>'
    )
    source = (
        '<section class="study-stage" id="study-source">'
        '<h2>Connect the algorithm to Python</h2>'
        '<p>Only reveal the implementation once you can predict the walkthrough and '
        'dry-run the different input. Match each part of the code to the state changes '
        'you just practiced.</p>'
        + "".join(
            f'<details id="study-source-{mode}"><summary>{m["title"]} — Python, breakdown &amp; complexity</summary>'
            f'{m["source"]}</details>'
            for mode, m in zip(modes, approaches)
        )
        + '</section>'
    )
    original_tests = body[tests_start:tests_end]
    tests = _once(
        original_tests,
        '<section><h2>Test cases</h2>',
        '<section class="study-stage"><h2>Test cases</h2><details id="study-tests"><summary>Reveal verified test cases</summary>',
    )
    tests = _once(tests, '</section>', '</details></section>')
    practice = re.search(r'<a href="([^"]+)">Practice on LeetCode</a>', body)
    if not practice:
        raise ValueError("Lesson practice link not found")
    implement = (
        '<section class="study-stage" id="study-implement">'
        '<h2>Implement it independently</h2>'
        '<ol><li>Close the Python reveals and reproduce both approaches from memory.</li>'
        '<li>Explain the meaning of each variable and why each move is safe.</li>'
        '<li>Test your code using edge cases and the independent dry-run input.</li></ol>'
        f'<p><a href="{practice[1]}">Write and submit your own solution on LeetCode</a></p>'
        '<p class="muted">If you get stuck, return to the visualization rather than copying the source.</p>'
        '</section>'
    )

    body = (
        body[:edge_start] + dry + '<!-- study-practice -->' + why
        + body[edge_start:edge_end] + source + tests + body[tests_end:]
    )
    body = _once(body, '<section class="walk" id="walk">',
                 attempt + intuition + '<section class="walk" id="walk">')
    body = _once(body, '<button id="next" class="primary">Next step →</button>',
                 '<button id="next" class="primary" title="Reveal the next state after predicting">Reveal next →</button>')
    # Keep the prompt within the existing story paragraph and use the same
    # reserve() height measurement. No additional dock, controls or canvas.
    body = _once(body, "</style>", _STUDY_CSS + "</style>")
    body = _once(body, '</details></section><nav class="nav">',
                 '</details></section>' + implement + '<nav class="nav">')

    tail = _once(tail, "function story(f,data,i){", _PREDICTION_JS + "\nfunction story(f,data,i){")
    tail = _once(
        tail, "<p>'+esc(f.say)+'</p>",
        "<p>'+esc(f.say)+' <span id=\"study-predict\">'"
        "+esc(studyPrediction(f,data,i))+'</span></p>",
    )
    return body + tail
