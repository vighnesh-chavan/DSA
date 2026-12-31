"""Visualization-first lesson layout for the sets in study_sets.json.

This augments the canonical lesson shell rather than changing the authored scene
data or Python solutions. Applying it to an already-published page preserves
the exact trace (including frame order and variable values), tests and code.
"""
import html
import json
import re


# The study habit is stated once on the roadmap, not on every lesson.
STUDY_GUIDANCE = (
    '<p class="muted" id="study-guidance"><strong>All groups:</strong> Try each problem for '
    '15–20 minutes before revealing the intuition.</p>'
)


_STUDY_CSS = """
/* Active study stages; all content remains in the offline lesson. */
.study-stage{scroll-margin-top:12px}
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
#study-predict,.ask{display:inline;font-weight:700;color:var(--accent)}
@media(max-width:700px){.study-why-grid{grid-template-columns:1fr;gap:10px}.study-stage details{padding:10px 12px}}
"""

_PREDICTION_JS = r"""
/* Ask for a mental prediction from the currently visible state, never the
   unseen next state. Next still advances the real authored frame. The question
   may only use room the explanation already has: it is shortened or left out
   rather than making the walkthrough taller than the screen. */
function askPrediction(f,data,i,room){
 const p=$('story').querySelector('.now p');if(!p)return;
 const ask=document.createElement('span');ask.id='study-predict';p.append(' ',ask);
 for(const text of [studyPrediction(f,data,i),...(i===0?['First move?']:i===data.frames.length-2?['Anything left?']:[generalQuestion(f),'What next?'])]){ask.textContent=text;if($('story').offsetHeight<=room)return}
 ask.remove();
}
function studyPrediction(f,data,i){
 const last=data.frames.length-1;
 if(i===last)return 'Can you explain the result?';
 if(i===0)return 'What is your first move?';
 if(i===last-1)return 'Is there anything left to do?';
 /* Two steps of this problem's own plan: the one that comes next and one that does not. */
 const next=data.frames[i+1].plan,n=data.plan.length;
 if(next===undefined||n<2)return generalQuestion(f);
 const other=f.plan!==undefined&&f.plan!==next?f.plan:(next+1)%n;
 return 'What comes next: “'+data.plan[Math.min(next,other)]+'” or “'+data.plan[Math.max(next,other)]+'”?';
}
function generalQuestion(f){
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
        f'<details id="study-intuition-{mode}"><summary>{title}</summary>'
        f'<p>{opening}</p><ol>{steps}</ol></details>'
    )


def apply_study_flow(page, why_texts, dry_case=None, result_note=None):
    """Return active-study HTML; caller decides scope.

    Existing source and frame JSON are unchanged apart from wrapping source in
    reveal controls and inserting the study prompt. The transform is idempotent.
    """
    if 'id="study-intuition"' in page:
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
    args, expected = map(lambda v: _esc(json.dumps(v, ensure_ascii=False)), dry_case) if dry_case else _choose_case(body)
    note = f'<p class="muted">{_esc(result_note)}</p>' if result_note else ''
    titles = [m["title"] for m in approaches]
    modes = ["brute", "fast"]

    intuition = (
        '<section class="study-stage" id="study-intuition">'
        '<h2>Reveal the intuition</h2>'
        + "".join(_intuition(data[mode], title, mode) for mode, title in zip(modes, titles))
        + '</section>'
    )
    dry = (
        '<section class="study-stage" id="study-dry-run">'
        '<h2>Dry-run a different input</h2>'
        '<p>Dry-run the optimized approach and predict the output.</p>'
        f'<div class="study-case"><strong>Input</strong><code id="study-dry-run-input">{args}</code></div>'
        '<label for="study-dry-run-notes">Your dry-run notes (optional)</label>'
        '<textarea id="study-dry-run-notes" rows="3" placeholder="Initial state → next move → updated values → answer"></textarea>'
        '<details id="study-dry-run-answer"><summary>Reveal expected output</summary>'
        f'<div class="study-case"><code id="study-dry-run-expected">{expected}</code></div>{note}'
        '</details></section>'
    )
    why = (
        '<section class="study-stage" id="study-why">'
        '<h2>Why the algorithm works</h2>'
        '<div class="study-why-grid">'
        + "".join(
            f'<div class="study-reason"><h3>{m["title"]}</h3><p id="study-why-{mode}">{_esc(text)}</p></div>'
            for mode, m, text in zip(modes, approaches, why_texts)
        )
        + '</div></section>'
    )
    source = (
        '<section class="study-stage" id="study-source">'
        '<h2>Python solutions</h2>'
        + "".join(
            f'<details id="study-source-{mode}"><summary>{m["title"]} — Python, breakdown &amp; complexity</summary>'
            f'{m["reason"]}{m["source"]}</details>'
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
        '<p>Solve it from memory and test your solution.</p>'
        f'<p><a href="{practice[1]}">Write and submit your own solution on LeetCode</a></p>'
        '</section>'
    )

    body = (
        body[:edge_start] + dry + '<!-- study-practice -->' + why
        + body[edge_start:edge_end] + source + tests + body[tests_end:]
    )
    body = _once(body, '<section class="walk" id="walk">',
                 intuition + '<section class="walk" id="walk">')
    # Keep the prompt within the existing story paragraph and use the same
    # reserve() height measurement. No additional dock, controls or canvas.
    body = _once(body, "</style>", _STUDY_CSS + "</style>")
    body = _once(body, '</details></section><nav class="nav">',
                 '</details></section>' + implement + '<nav class="nav">')

    tail = _once(tail, "function story(f,data,i){", _PREDICTION_JS + "\nfunction story(f,data,i){")
    tail = _once(tail, "$('story').innerHTML=story(f,data[mode],pos);",
                 "$('story').innerHTML=story(f,data[mode],pos);askPrediction(f,data[mode],pos,room);")
    # Room for the question: what the tallest question needs, but never past the bottom of the screen.
    tail = _once(tail, "$('story').style.minHeight=b+'px';",
                 "const asked=each((f,i)=>story(f,data[mode],i).replace(/<\\/p><\\/div>(?=<ol)/,' <span class=\"ask\">'+studyPrediction(f,data[mode],i)+'</span></p></div>')),"
                 "top=$('visual').getBoundingClientRect().top-$('walk').getBoundingClientRect().top;"
                 "room=Math.max(b,Math.min(asked,Math.floor(window.innerHeight-top-a-document.querySelector('.dock').offsetHeight)-3));"
                 "$('story').style.minHeight=room+'px';")
    tail = _once(tail, "let mode='brute',pos=0,width=0;", "let mode='brute',pos=0,width=0,room=0;")
    return body + tail
