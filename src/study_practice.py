"""Add active-recall practice to lesson pages.

Each puzzle uses two adjacent authored scene frames and the existing drawing
engine. Nothing is simulated or invented, and the original walkthrough and
Python source are left untouched. Flashcards use the authored algorithm
outlines, thought process and interview question.
"""
import html
import json
import re


_MARKERS = ('<!-- STUDY_PRACTICE -->', '<!-- study-practice -->')
_LESSON = '\nlesson('


def _plain(value):
    return html.unescape(re.sub(r'<[^>]+>', '', value)).strip()


def _lesson_data(page):
    offset = page.rfind(_LESSON)
    if offset < 0:
        raise ValueError('Missing authored lesson data')
    raw = page[offset + len(_LESSON):]
    data, end = json.JSONDecoder().raw_decode(raw)
    if not raw[end:].startswith(');'):
        raise ValueError('Malformed authored lesson data')
    return offset, data


def _transition(frames, step=None):
    """Pick a genuine, interesting intermediate transition.

    Prefer a decision/operation with an explanation, rather than opening
    setup, an already-known final output or a sampled/grouped step.
    """
    if len(frames) < 2:
        raise ValueError('Cannot create a prediction puzzle without a transition')
    if step:  # picked by hand in study_notes.PUZZLE: the step number shown in the walkthrough
        return {'before': frames[step - 1], 'after': frames[step], 'step': step, 'total': len(frames)}
    candidates = list(range(1, len(frames) - 2)) or list(range(len(frames) - 1))
    if len(candidates) > 1:
        candidates = [i for i in candidates if frames[i + 1].get('title', '') != frames[i].get('title', '')] or candidates
    candidates = [i for i in candidates if not any(frame.get('gap') or frame.get('skipped') for frame in frames[i:i + 2])] or candidates

    def score(i):
        before, after = frames[i:i + 2]
        explanation = after.get('say', '').lower()
        title = after.get('title', '').lower()
        # Prefer an actual comparison/choice or state update with reasoning.
        return (
            4 * bool(re.search(r'\b(because|so|therefore|since|cannot|must|instead|only|otherwise)\b', explanation))
            + 3 * bool(after.get('calc'))
            + 2 * bool(re.search(r'\b(compare|match|skip|move|take|choose|update|extend|shrink|merge|visit|push|pop|add|remove|reject|keep|return|swap|connect|settle|found|count)\w*\b', title))
            + 2 * bool(before.get('facts'))
            - 6 * bool(after.get('gap') or after.get('skipped'))
            - 3 * bool(before.get('gap') or before.get('skipped'))
            - 5 * (after.get('title', '').lower() == 'done')
            - abs(i / (len(frames) - 1) - .47)
        )

    i = max(candidates, key=score)
    return {'before': frames[i], 'after': frames[i + 1], 'step': i + 1,
            'total': len(frames)}


def _practice_data(page, lesson, steps):
    title = _plain(re.search(r'<h1>(.*?)</h1>', page, re.S).group(1))
    brute_label = _plain(re.search(r'<button id="brute"[^>]*>(.*?)</button>', page, re.S).group(1))
    labels = {'brute': brute_label, 'fast': 'Optimized'}
    reasons = [_plain(reason) for reason in re.findall(r'<h3>Thought process</h3>\s*<p>(.*?)</p>', page, re.S)]
    flash = []
    # Recall the core invariant/idea, then reconstruct each approach's
    # algorithm outline from memory. The exact authored interview check is an
    # additional retrieval card, not an invented answer.
    if len(reasons) >= 2 and reasons[1]:
        flash.append({'kind': 'Key idea',
                      'question': f'What is the key idea behind the optimized approach to {title}?',
                      'answer': reasons[1]})
    for mode in ('brute', 'fast'):
        flash.append({'kind': labels[mode],
                      'question': f'Can you explain the {labels[mode].lower()} algorithm for {title}, in order, without code?',
                      'answer': lesson[mode]['plan']})
    interview = re.search(
        r'<h2>Interview check</h2>\s*<p>(.*?)</p>\s*<details[^>]*>\s*'
        r'<summary>.*?</summary>\s*<p>(.*?)</p>\s*</details>', page, re.S)
    if interview:
        flash.append({'kind': 'Interview check',
                      'question': _plain(interview.group(1)),
                      'answer': _plain(interview.group(2))})
    assert len(flash) == 4, f'{title}: expected 4 flashcards, got {len(flash)}'
    return {
        'puzzles': [dict(_transition(lesson[mode]['frames'], steps.get(mode)), label=labels[mode])
                    for mode in ('brute', 'fast')],
        'flash': flash,
    }


_MARKUP = r'''
<section id="study-practice" aria-labelledby="study-practice-heading">
  <h2 id="study-practice-heading">Prediction puzzles &amp; flashcards</h2>
  <article class="study-practice-card" aria-labelledby="study-puzzle-heading">
    <div class="study-practice-header">
      <h3 id="study-puzzle-heading">Predict the next operation</h3>
      <small id="study-puzzle-progress" aria-live="polite"></small>
    </div>
    <p class="muted">Predict the next state and why.</p>
    <div id="study-puzzle-current">
      <div id="study-puzzle-view" class="study-puzzle-view"></div>
      <div id="study-puzzle-facts" class="facts"></div>
      <p class="study-puzzle-state"><b>Current state:</b> <span id="study-puzzle-context"></span></p>
    </div>
    <label for="study-puzzle-prediction"><b>Your prediction</b> (think aloud or write it down)</label>
    <textarea id="study-puzzle-prediction" rows="2" placeholder="What changes next? Why?"></textarea>
    <div id="study-puzzle-answer" class="study-practice-answer" hidden>
      <h4 id="study-puzzle-result-title"></h4>
      <div id="study-puzzle-result" class="study-puzzle-view"></div>
      <div id="study-puzzle-result-facts" class="facts"></div>
      <p id="study-puzzle-result-calc" class="calc"></p>
      <p id="study-puzzle-result-why"></p>
    </div>
    <div class="study-practice-actions">
      <button id="study-puzzle-reveal" type="button" aria-controls="study-puzzle-answer" aria-expanded="false">Reveal next state</button>
      <button id="study-puzzle-reset" type="button">Try again</button>
      <button id="study-puzzle-switch" type="button">Try optimized puzzle →</button>
    </div>
  </article>
  <article class="study-practice-card" aria-labelledby="study-flash-heading">
    <div class="study-practice-header">
      <h3 id="study-flash-heading">Active-recall flashcards</h3>
      <small id="study-flash-progress" aria-live="polite"></small>
    </div>
    <p class="muted">Recall the answer before revealing it.</p>
    <div class="study-flashcard">
      <small id="study-flash-kind"></small>
      <p id="study-flash-question" tabindex="-1"></p>
      <div id="study-flash-answer" class="study-practice-answer" hidden></div>
    </div>
    <div class="study-practice-actions">
      <button id="study-flash-prev" type="button">← Previous</button>
      <button id="study-flash-reveal" type="button" aria-controls="study-flash-answer" aria-expanded="false">Reveal answer</button>
      <button id="study-flash-next" type="button">Next card →</button>
    </div>
  </article>
</section>
'''

_CSS = '''
/* Active recall practice */
#study-practice .study-practice-card{border:1px solid var(--border);border-radius:12px;background:var(--bg);padding:clamp(12px,2vw,20px);margin-top:14px;min-width:0}
#study-practice .study-practice-header{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap}
#study-practice .study-practice-header h3{margin:0}
#study-practice .study-practice-header small{font-variant-numeric:tabular-nums}
#study-practice .study-puzzle-view{display:grid;align-items:start;min-width:0;overflow:hidden}
#study-practice .study-puzzle-view table{overflow-wrap:normal}
#study-practice .study-puzzle-view :is(th,td){padding:7px 5px}
#study-practice #study-puzzle-current{border:1px solid var(--border);border-radius:10px;background:var(--surface);padding:10px;margin:12px 0;min-width:0}
#study-practice .study-puzzle-state{margin:10px 0 0;color:var(--muted);font-size:.95rem}
#study-practice textarea{display:block;width:100%;resize:vertical;min-height:72px;border:1px solid var(--border);background:var(--surface);color:var(--text);border-radius:9px;padding:9px 12px;font:inherit;margin:4px 0 10px}
#study-practice .study-practice-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
#study-practice .study-practice-actions button{flex:1;min-width:max-content}
#study-practice .study-practice-answer{background:var(--surface);border-left:3px solid var(--k-good);padding:12px;border-radius:8px;margin-top:12px;min-width:0;overflow-wrap:anywhere}
#study-practice .study-practice-answer h4{margin:0 0 8px;color:var(--green)}
#study-practice .study-practice-answer p:last-child{margin-bottom:0}
#study-practice .study-practice-answer ol{margin:0;padding-left:1.4em}
#study-practice .study-flashcard{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:14px}
#study-practice #study-flash-kind{color:var(--accent);font-weight:650}
#study-practice #study-flash-question{font-size:1.05rem;font-weight:650;margin:6px 0}
#study-practice #study-puzzle-reveal,#study-practice #study-flash-reveal{background:var(--active);border-color:var(--accent)}
@media(max-width:500px){#study-practice .study-practice-actions button{flex-basis:100%;min-width:0}}
'''

_JS = r'''
/* Active recall uses authored adjacent scenes, never a parallel algorithm. */
(function(){
 const practice=__PRACTICE_DATA__;
 const puzzleView=$('study-puzzle-view'),prediction=$('study-puzzle-prediction'),
       puzzleAnswer=$('study-puzzle-answer'),puzzleReveal=$('study-puzzle-reveal'),
       flashAnswer=$('study-flash-answer'),flashReveal=$('study-flash-reveal');
 let puzzleIndex=0,cardIndex=0;
 const current=()=>practice.puzzles[puzzleIndex];
 function paint(el,frame,previous){
   const w=Math.max(260,Math.floor(el.clientWidth||260));
   // Fit N-ary scenes at native text size, as the walkthrough does.
   for(const p of frame.view){
     if(p.t==='nary'&&p.nodes.length){
       const inner=p.side&&w>=820?240:w>=820&&frame.view.some(q=>q.side)?w-268:w;
       let k=0;while(k<NARY.length-1&&!draw.nary({...p,size:k,probe:1},inner))k++;
       p.size=k;
     }
   }
   el.innerHTML=stage(frame,w,previous);
   for(const s of el.querySelectorAll('.scroll')){
     if(s.dataset.fx!==undefined)s.scrollLeft=+s.dataset.fx-s.clientWidth/2;
     const o=s.dataset.op&&s.querySelector('.now');
     if(o){const first=[...s.querySelectorAll('.op')].find(q=>o.offsetLeft+o.offsetWidth-q.offsetLeft<=s.clientWidth);if(first)s.scrollLeft=first.offsetLeft-s.offsetLeft}
   }
 }
 function facts(el,frame){
   el.innerHTML=(frame.facts||[]).map(([k,v,t])=>'<div class="fact" '+tone(t)+'><small>'+esc(k)+'</small><b>'+esc(v)+'</b></div>').join('');
 }
 function paintPuzzle(){
   const p=current();
   paint(puzzleView,p.before);
   facts($('study-puzzle-facts'),p.before);
   $('study-puzzle-context').textContent=p.before.title;
   if(!puzzleAnswer.hidden){
     paint($('study-puzzle-result'),p.after,p.before);
     facts($('study-puzzle-result-facts'),p.after);
   }
 }
 function resetPuzzle(){
   const p=current();
   prediction.value='';
   puzzleAnswer.hidden=true;puzzleReveal.disabled=false;
   puzzleReveal.setAttribute('aria-expanded','false');
   $('study-puzzle-result-title').textContent='';
   $('study-puzzle-result').replaceChildren();$('study-puzzle-result-facts').replaceChildren();
   $('study-puzzle-result-calc').textContent='';$('study-puzzle-result-why').textContent='';
   $('study-puzzle-progress').textContent=p.label+' · State '+p.step+' of '+p.total;
   $('study-puzzle-switch').textContent=puzzleIndex===0?'Try optimized puzzle →':'← Try '+practice.puzzles[0].label.toLowerCase()+' puzzle';
   paintPuzzle();
 }
 puzzleReveal.onclick=()=>{
   const p=current();
   puzzleAnswer.hidden=false;puzzleReveal.disabled=true;puzzleReveal.setAttribute('aria-expanded','true');
   $('study-puzzle-result-title').textContent='Actual next state: '+p.after.title;
   $('study-puzzle-result-calc').textContent=p.after.calc||'';
   $('study-puzzle-result-why').textContent=(p.after.gap?'In between, not drawn: '+p.after.gap+' ':'')+(p.after.skipped?p.after.skipped+' similar steps skipped. ':'')+p.after.say;
   paintPuzzle();
   $('study-puzzle-result-title').tabIndex=-1;
   $('study-puzzle-result-title').focus({preventScroll:true});
 };
 $('study-puzzle-reset').onclick=()=>{resetPuzzle();prediction.focus({preventScroll:true})};
 $('study-puzzle-switch').onclick=()=>{puzzleIndex=1-puzzleIndex;resetPuzzle()};
 function showCard(){
   const c=practice.flash[cardIndex];
   $('study-flash-progress').textContent='Card '+(cardIndex+1)+' of '+practice.flash.length;
   $('study-flash-kind').textContent=c.kind;
   $('study-flash-question').textContent=c.question;
   flashAnswer.hidden=true;flashAnswer.replaceChildren();
   flashReveal.textContent='Reveal answer';flashReveal.setAttribute('aria-expanded','false');
   $('study-flash-prev').disabled=cardIndex===0;
   $('study-flash-next').disabled=cardIndex===practice.flash.length-1;
 }
 flashReveal.onclick=()=>{
   const c=practice.flash[cardIndex],show=flashAnswer.hidden;
   flashAnswer.hidden=!show;
   flashReveal.textContent=show?'Hide answer':'Reveal answer';
   flashReveal.setAttribute('aria-expanded',String(show));
   flashAnswer.replaceChildren();
   if(!show)return;
   if(Array.isArray(c.answer)){
     const ol=document.createElement('ol');
     for(const step of c.answer){const li=document.createElement('li');li.textContent=step;ol.append(li)}
     flashAnswer.append(ol);
   }else{
     const p=document.createElement('p');p.textContent=c.answer;flashAnswer.append(p);
   }
 };
 $('study-flash-prev').onclick=()=>{if(cardIndex>0){cardIndex--;showCard();$('study-flash-question').focus({preventScroll:true})}};
 $('study-flash-next').onclick=()=>{if(cardIndex<practice.flash.length-1){cardIndex++;showCard();$('study-flash-question').focus({preventScroll:true})}};
 let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(paintPuzzle,120)});
 resetPuzzle();showCard();
})();
'''


def apply_study_practice(page, steps=None):
    """Replace the learning-flow marker with offline practice UI."""
    if 'id="study-practice"' in page:
        return page
    marker = next((m for m in _MARKERS if m in page), None)
    if not marker:
        raise ValueError('Study-practice marker missing')
    _, lesson = _lesson_data(page)
    data = _practice_data(page, lesson, steps or {})
    payload = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    page = page.replace(marker, _MARKUP, 1)
    page = page.replace('</style>', _CSS + '</style>', 1)
    offset, _ = _lesson_data(page)
    return page[:offset] + _JS.replace('__PRACTICE_DATA__', payload) + page[offset:]
