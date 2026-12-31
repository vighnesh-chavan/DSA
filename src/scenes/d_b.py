"""Sheet D, Group B."""
from scene import *


# ---------------------------------------------------------------- shared helpers
def count_db(values):
    """A size card for a list, set or map, or nothing before it exists."""
    return None if values is None else '1 entry' if len(values) == 1 else f'{len(values)} entries'


def mask_db(mask, n): return picks(mask)


def kids_db(s):
    """Finished calls made directly by the current call, in call order."""
    return [c.ret for c in s._calls if c.parent == s._call.id and c.done]


def seen_db(s):
    """How many finished calls already had the same arguments as the current one."""
    return sum(c.done and c.args == s._call.args and c.id != s._call.id for c in s._calls)


def nth_db(k): return {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth'}.get(k, f'{k}th')


def times_db(n, word): return f'{fmt(n)} {word}' + ('' if n == 1 else 's')


def tree_db(label, s, text, show=fmt, limit=40, side=False, opening=None, skip_root=False):
    """Call tree in which the call that is returning right now already shows its value."""
    if s._phase == 'end' and len(s._calls) > limit: s = s.clone(_call=s._calls[1])
    cur = s._call.id if s._call else None
    def name(c):
        t = text(c)
        if c.id == cur and not c.done and s._phase == 'step' and s._ret is not None: t += f' → {show(s._ret)}'
        return t
    if opening and not any(c.id or not skip_root for c in s._calls):
        return nary(label, [(0, None, opening(s), 'info')], side=side)
    return calltree(label, s, name=name, result=lambda c: (show(c.ret), 'done'), skip_root=skip_root, limit=limit, side=side)


def focus_db(label, s, text, edge, show=fmt, depth=2, arrow=' → '):
    """The current call and the next two levels below it, so deep recursions stay readable."""
    by = {c.id: c for c in s._calls}
    if len(by) < 2: return nary(label, [(0, None, text(None), 'info')])
    top = s._call if s._phase == 'step' else by[1]
    cur = top
    if top.parent and not any(c.parent == top.id for c in s._calls): top = by[top.parent]
    out = []
    def walk(c, parent, d):
        done = c.done or (c.id == cur.id and s._phase == 'step' and s._ret is not None)
        t = text(c) + (f'{arrow}{show(c.ret if c.done else s._ret)}' if done else '')
        tok = 'active' if c.id == cur.id and s._phase == 'step' else 'info' if c.id == top.id else 'plain'
        out.append((c.id, parent, t, tok, edge(by[parent], c) if parent is not None else ''))
        if d < depth:
            for k in s._calls:
                if k.parent == c.id: walk(k, c.id, d + 1)
    walk(top, None, 0)
    return nary(label, out)


def history_db(s):
    """This frame and every earlier one, newest first."""
    out, x = [], s
    while x is not None:
        out.append(x); x = x._prev
    return out


# ---------------------------------------------------------------- 496 Next Greater Element I
example(496, {'nums1': [2, 5, 1, 7], 'nums2': [6, 5, 2, 1, 4, 7]}, [4, 7, 4, -1])


def at496(s):
    """Position in the second list being looked at by the plain scan."""
    return None if s.candidate is None or s.greater is None else s.nums2.index(s.candidate)


def view496b(s):
    live = s._phase == 'step'
    home = s.index if live else None
    look = at496(s) if live and s._sub != 'home' else None
    q = s.nums1.index(s.number) if live else None
    done = s.answer or []
    mark2 = {}
    if home is not None:
        mark2 = {i: 'dim' for i in range(home)}
        mark2[home] = 'info'
        if look is not None:
            mark2.update({i: 'done' for i in range(home + 1, look)})
            mark2[look] = 'good' if s.candidate > s.number else 'bad'
    return [array('Asked values (first list)', s.nums1, ptr=[('asking', q, 'active')], index=False),
            array('Second list, where the search happens', s.nums2, ptr=[('start', home, 'info'), ('look', look, 'active')], mark=mark2),
            array('Answers', [done[i] if i < len(done) else None for i in range(len(s.nums1))], index=False,
                  mark={i: 'good' for i in range(len(done))})]


def cmp_say496(s):
    c, x = s.candidate, s.number
    if c > x:
        skipped = at496(s) - s.index - 1
        if not skipped: return f'{c} beats {x}, and it sits right next door. It is the first greater value, so this search stops.'
        passed = 'The smaller value before it did not count.' if skipped == 1 else f'The {skipped} smaller values before it did not count.'
        return f'{c} is the first value past {x} that is larger. {passed}'
    last = at496(s) == len(s.nums2) - 1
    return f'{c} is not larger than {x}' + (', and the list has ended.' if last else ', so keep walking right.')


scene(496, 'brute', view=view496b,
      plan=['Find the asked value in the second list', 'Walk right until something larger', 'Record it, or −1 if nothing is'],
      intro='For each asked value, what is the first larger value to its right in the second list? The direct way: find it, then walk right.',
      steps=[step('greater=-1', plan=0, tone='info', expand=lambda s: ['home'], title=lambda s: f'Search for {s.number}',
                  say=lambda s: f'{s.number} sits at position {s.index} of the second list. Only values to its right can answer.' if not s.answer else
                      f'Start again for {s.number}, at position {s.index}. Nothing learned in earlier walks was kept.'),
             step('if candidate>number', plan=1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{s.candidate} is larger than {s.number}' if s._branch else f'{s.candidate} is not larger than {s.number}',
                  calc=lambda s: f'{s.candidate} > {s.number}' if s._branch else f'{s.candidate} ≤ {s.number}', say=cmp_say496),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Answer for {s.number} is {fmt(s.greater)}',
                  say=lambda s: f'{s.number} is near the end and no later value beats it, so it gets −1.' if s.greater == -1 and s.index < len(s.nums2) - 1 else
                      f'{s.number} is the last value of the second list. There is nothing to its right, so it gets −1.' if s.greater == -1 else
                      f'Write {s.greater} under {s.number}. The walk from position {s.index} is thrown away.')],
      facts=lambda s: [('answer', count_db(s.answer), 'good')],
      outro=lambda s: 'Every asked value walked the second list on its own, so the same stretches were read again and again. One pass can answer everyone at once.')


def view496f(s):
    live = s._phase == 'step'
    asking = live and isinstance(s._sub, int)
    i = s.nums2.index(s.number) if live and not asking and s.number is not None else None
    st_ = s.stack or []
    g = s.greater or {}
    mark = {s.nums2.index(v): 'info' for v in st_}
    if i is not None: mark[i] = 'active'
    hit = {}
    if live and s._sub == 'pop': hit = {list(g)[-1]: 'good'}
    if asking and s.nums1[s._sub] in g: hit = {s.nums1[s._sub]: 'good'}
    answers = [fmt(s._result[j]) if s._phase == 'end' else fmt(g.get(v, -1)) if asking and j <= s._sub else '?' for j, v in enumerate(s.nums1)]
    return [array('Second list, read once', s.nums2, ptr=[('now', i, 'active')], mark=mark),
            array('Answers (asked value below each cell)', answers, heads=s.nums1, mark={s._sub: 'active'} if asking else {}),
            stack('Still waiting (top checked first)', st_),
            mapping('Value → next larger', g, mark=hit)]


def pop_say496(s):
    v = list(s.greater)[-1]; x = s.number
    if len(s.greater) == 1: return f'{x} is the first larger value after {v}: anything between them would have answered {v} earlier. So {v} is finished.'
    if s.stack and s.stack[-1] < x: return f'{x} also beats {s.stack[-1]} underneath, so keep popping after this one.'
    if s.stack: return f'{v} is answered. The next one down is {s.stack[-1]}, which {x} does not beat, so nothing deeper can be beaten either.'
    return f'{v} was the last one waiting: {x} answered every value on the stack.'


def push_say496(s):
    x = s.number
    if len(s.stack) == 1: return (f'Nothing is waiting yet. {x} starts the stack, waiting for something larger.' if not s.greater else f'The stack is empty, so {x} waits alone.')
    below = s.stack[-2]
    return f'{x} does not beat {below}, so {below} keeps waiting. {x} goes on top: the stack falls from bottom to top.'


scene(496, 'fast', view=view496f, start='for number',
      plan=['Read the second list left to right', 'Larger than the top? That answers it', 'Then the new value waits', 'Look up each asked value'],
      intro='Turn the question around. Each new value is the answer for every smaller value still waiting before it. Keep the waiting ones on a stack.',
      steps=[step('greater[stack.pop()]=number', plan=1, tone='good', expand=lambda s: ['pop'], title=lambda s: f'{s.number} answers {list(s.greater)[-1]}',
                  calc=lambda s: f'{list(s.greater)[-1]} < {s.number}', say=pop_say496),
             step('stack.append', plan=2, tone='move', title=lambda s: f'{s.number} waits for something larger', say=push_say496),
             step('return [greater.get', before=True, plan=3, tone='info', expand=lambda s: range(len(s.nums1)),
                  title=lambda s: f'Look up {s.nums1[s._sub]}: {fmt(s.greater.get(s.nums1[s._sub], -1))}',
                  say=lambda s: f'{s.nums1[s._sub]} was answered during the pass, so one lookup gives {s.greater[s.nums1[s._sub]]}.' if s.nums1[s._sub] in s.greater else
                      f'{s.nums1[s._sub]} never left the stack: nothing larger came after it. It gets −1.')],
      facts=lambda s: [('number', s.nums1[s._sub] if isinstance(s._sub, int) else s.number, 'info')],
      outro=lambda s: 'Each value was pushed once and popped at most once, so one pass replaced all the separate walks.')


# ---------------------------------------------------------------- 435 Non-overlapping Intervals
example(435, {'intervals': [[1, 4], [2, 3], [3, 6], [5, 7], [6, 8]]}, 2)
iv = lambda a: f'{a[0]}–{a[1]}'


def rows435(order, tones):
    return [(iv(a), [(a[0], a[1], t, iv(a))]) for a, t in zip(order, tones)]


def ok435(chosen): return all(chosen[i - 1][1] <= chosen[i][0] for i in range(1, len(chosen)))


def pick435(intervals, mask): return sorted(a for i, a in enumerate(intervals) if mask & 1 << i)


def clash435(chosen):
    return next(((a, b) for a, b in zip(chosen, chosen[1:]) if a[1] > b[0]), None)


def view435b(s):
    iv_ = s.intervals
    live = s._phase == 'step'
    tones = ['plain'] * len(iv_)
    if live:
        sel = s.selected
        bad = clash435(sel) or ()
        tones = ['bad' if a in bad else 'good' if a in sel and s._branch is not False else 'info' if a in sel else 'dim' for a in iv_]
    if s._phase == 'end':
        best = max((pick435(iv_, m) for m in range(1 << len(iv_)) if ok435(pick435(iv_, m))), key=len)
        tones = ['good' if a in best else 'dim' for a in iv_]
    return [intervals('Intervals on a number line (faded: left out)', rows435(iv_, tones))]


def listed435(s): return ', '.join(iv(x) for x in s.selected)


def newbest435(s): return len(s.selected) > (s._prev.best or 0) and len(s.selected) == s.best


def keep_say435(s):
    n = len(s.selected)
    if n == 0: return 'The empty set has nothing to clash, so it is allowed. It keeps 0: the score to beat.'
    if not newbest435(s) and n == 1: return f'{listed435(s)} alone is fine, but keeping 1 does not beat the {s.best} already found.'
    if not newbest435(s): return f'No two of {listed435(s)} overlap, but keeping {n} does not beat the {s.best} already found.'
    if n == 1: return 'A set with one interval can never clash, so at least 1 can be kept.'
    a, b = s.selected[:2]
    if n == 2: return f'{iv(a)} ends by the time {iv(b)} starts. Touching ends are allowed, so 2 can be kept.'
    return f'Each one ends before the next begins, so {n} can be kept: {listed435(s)}.'


def keep_title435(s):
    if not s.selected: return 'The empty set: 0 kept'
    return f'{times_db(s.best, "interval")} can be kept' if newbest435(s) else f'{listed435(s)}: fits, not a new best'


def rej_say435(s):
    a, b = clash435(s.selected)
    n = len(s.selected)
    why = f'The set {listed435(s)} fails: {iv(a)} ends at {a[1]}, after {iv(b)} starts at {b[0]}.'
    if n > s.best: return why + f' So {n} cannot replace the best of {s.best}.'
    return why + f' It could not beat {s.best} anyway.'


scene(435, 'brute', view=view435b,
      plan=['Try every subset of the intervals', 'Reject a subset if any two overlap', 'Remove everything outside the largest one'],
      intro='Removing the fewest means keeping the most. The direct way: try every possible set of intervals and keep the largest set with no overlap.',
      steps=[step('best=max', plan=lambda s: 1, tone=lambda s: 'good' if newbest435(s) else 'info', title=keep_title435, say=keep_say435),
             step('if all(', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'{listed435(s)}: overlap', say=rej_say435)],
      facts=lambda s: [('selected', count_db(s.selected), 'alt'), ('mask', mask_db(s.mask, len(s.intervals)), 'info')],
      outro=lambda s: f'{len(s.intervals) - s._result} intervals can stay, so {s._result} must go. Every possible set was built to learn that, including the hopeless ones.')


def view435f(s):
    order = sorted(s._args['intervals'], key=lambda x: x[1])
    live = s._phase == 'step'
    hist = history_db(s)
    kept = [[x.start, x.finish] for x in hist if x._phase == 'step' and x._branch is not False]
    gone = [[x.start, x.finish] for x in hist if x._phase == 'step' and x._branch is False]
    cur = [s.start, s.finish] if live else None
    tones = []
    for a in order:
        if a == cur: tones.append('good' if s._branch is not False else 'bad')
        elif a in kept: tones.append('done')
        elif a in gone: tones.append('dim')
        else: tones.append('plain')
    end = s.end if s._phase != 'start' and s.end is not None and s.end != float('-inf') else None
    return [intervals('Sorted by end time (line: last kept end)', rows435(order, tones), marker=(end, str(end)) if end is not None else None)]


def take_say435(s):
    if s.kept == 1: return f'{iv([s.start, s.finish])} ends earliest of all. Keeping it leaves the most room for everything that follows, so it is always safe.'
    prev = s._prev.end
    if s.start == prev: return f'It starts at {s.start}, exactly where the last one ends. Touching is not overlapping, so keep it.'
    return f'It starts at {s.start}, {"exactly at" if s.start == prev else "after"} the last kept end {prev}. No clash, so keep it.'


def drop_say435(s):
    e = s.end
    later = f'{s.finish} is no earlier than {e}'
    return f'{iv([s.start, s.finish])} begins before {e}. Swapping it in would not help: {later}, so it would leave no more room. Remove it.'


scene(435, 'fast', view=view435f, start='for start,finish',
      plan=['Sort by end time', 'Starts at or after the last end? Keep it', 'Otherwise remove it'],
      intro='Which interval deserves a place? The one that finishes first, because it blocks the least. Sort by end time and take every interval that still fits.',
      steps=[step('end=finish', plan=1, tone='good', title=lambda s: f'Keep {iv([s.start, s.finish])}',
                  calc=lambda s: f'start {s.start} ≥ ' + ('nothing yet' if s.kept == 1 else f'last end {s._prev.end}'), say=take_say435),
             step('if start>=end', plan=2, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Remove {iv([s.start, s.finish])}',
                  calc=lambda s: f'start {s.start} < last end {s.end}', say=drop_say435)],
      outro=lambda s: f'{len(s.intervals) - s._result} kept and {s._result} removed, after one sort and one pass.')


# ---------------------------------------------------------------- 503 Next Greater Element II
example(503, {'nums': [3, 1, 2, 4, 2]}, [4, 2, 4, -1, 3])


def answers503(s, settled, hot=None, found=None):
    a = list(s.answer or [-1] * len(s.nums))
    if found is not None: a[hot] = found
    end = s._phase == 'end'
    return array('Answers (? means not settled yet)', [a[i] if end or i in settled else '?' for i in range(len(a))],
                 mark={i: 'good' if i == hot else 'done' for i in (range(len(a)) if end else settled)})


def view503b(s):
    n = len(s.nums); live = s._phase == 'step'
    i = s.index if live else None
    j = (s.index + s.offset) % n if live else None
    mark = {}
    if live:
        mark = {(i + k) % n: 'done' for k in range(1, s.offset)}
        mark[i] = 'info'; mark[j] = 'good' if s.candidate > s.number else 'bad'
    settled = set(range(i or 0))
    if live and (s.candidate > s.number or s.offset == n - 1): settled.add(i)
    return [array('Circular list (after the end comes position 0)', s.nums, ptr=[('from', i, 'info'), ('look', j, 'active')], mark=mark),
            answers503(s, settled, i if live and i in settled else None, s.candidate if live and s.candidate > s.number else None)]


def cmp_say503(s):
    n = len(s.nums); j = (s.index + s.offset) % n; wrapped = s.index + s.offset >= n
    c, x = s.candidate, s.number
    if c > x:
        if wrapped: return f'The search ran past the end and came round to position {j}. Its {c} is the first value larger than {x}.'
        if s.offset == 1: return f'The very next value, {c}, is already larger than {x}.'
        return f'{c} is the first larger value, {s.offset} places on. The answer for position {s.index} is settled.'
    if s.offset == n - 1: return f'All {n - 1} other values have been checked and none beats {x}. It keeps −1.'
    if wrapped: return f'Wrapped round to position {j}: {c} still does not beat {x}. Keep going.'
    return f'{c} does not beat {x}, so look one place further.'


scene(503, 'brute', view=view503b,
      plan=['Start from each position in turn', 'Look ahead, wrapping round, at most once', 'Stop at the first larger value'],
      intro='The list is a circle, so the search for a larger value may continue from the start. The direct way: from each position, walk round until something bigger appears.',
      steps=[step('if candidate>number', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'From {s.number}: {s.candidate} ' + ('is larger' if s._branch else 'is not larger'),
                  calc=lambda s: f'{s.candidate} {">" if s._branch else "≤"} {s.number}', say=cmp_say503)],
      facts=lambda s: [('answer', count_db(s.answer), 'good')],
      outro=lambda s: 'Each position started its own walk round the circle. A value that looks far ahead is read again by its neighbours.')


def view503f(s):
    n = s.n or len(s.nums); live = s._phase == 'step'
    i = s.index if live else None
    st_ = s.stack or []
    a = s.answer or [-1] * len(s.nums)
    settled = {k for k in range(len(a)) if a[k] != -1}
    hot = popped503(s) if live and s._sub == 'pop' else None
    mark = {k: 'info' for k in st_}
    if i is not None: mark[i] = 'active'
    return [array('Circular list, read twice round', s.nums, ptr=[('now', i, 'active')], mark=mark),
            answers503(s, settled, hot),
            stack('Positions still waiting (position: value)', st_, show=lambda k: f'{k}: {s.nums[k]}')]


def popped503(s):
    return next(k for k, (a, b) in enumerate(zip(s.answer, s._prev.answer)) if a != b)


def pop_say503(s):
    k = popped503(s); x = s.nums[s.index]
    lap = 'On the second lap, ' if s.step >= s.n else ''
    if s.stack and s.nums[s.stack[-1]] < x: return lap + f'{x} beats the waiting {s.nums[k]}, and the next one down is smaller than {x} too.'
    if s.step >= s.n: return f'Second lap: {x} comes round again and answers the {s.nums[k]} that was waiting near the end.'
    if len([v for v in s.answer if v != -1]) == 1: return f'{x} is the first larger value after position {k}, so that position is settled and leaves the stack.'
    return f'{x} beats {s.nums[k]} at position {k}. It waited through every smaller value in between.'


def rest_say503(s):
    x = s.nums[s.index]
    if s.step < s.n:
        if len(s.stack) == 1:
            return f'Nothing waits yet, so position 0 joins the stack.' if s.step == 0 else f'Everything earlier is answered, so position {s.index} waits alone.'
        return f'{x} does not beat {s.nums[s.stack[-2]]}, so both wait. The waiting values never rise towards the top.'
    if not (s.stack and s.nums[s.stack[-1]] >= x): return 'Nothing left to answer here.'
    top = s.nums[s.stack[-1]]
    if s.step == 2 * s.n - 1: return f'The second lap is over. The {top} still waiting has been compared with every other value.'
    if x == top: return f'{x} only equals the waiting {top}, and the answer must be strictly larger.'
    if s.step == s.n + 1: return f'{x} is below the waiting {top}. It is not added again: position {s.index} already had its turn.'
    return f'{x} cannot help the {top} either. The second lap only hands out answers.'


scene(503, 'fast', view=view503f, start='for step',
      plan=['Read the circle twice', 'Larger than a waiting value? Answer it', 'First lap only: the position waits'],
      intro='Let waiting positions sit on a stack until a larger value arrives. A second lap lets values near the start answer those near the end, without adding anyone twice.',
      steps=[step('answer[stack.pop()]=nums[index]', plan=1, tone='good', expand=lambda s: ['pop'], title=lambda s: f'{s.nums[s.index]} answers position {popped503(s)}',
                  calc=lambda s: f'{s.nums[popped503(s)]} < {s.nums[s.index]}', say=pop_say503),
             step('if step<n', plan=lambda s: 2 if s.step < s.n else 0, tone='move',
                  where=lambda s: s.step < s.n or not (s._prev._sub == 'pop' and s._prev.step == s.step),
                  title=lambda s: f'Position {s.index} waits' if s.step < s.n else f'Second lap: {s.nums[s.index]} answers nobody', say=rest_say503)],
      facts=lambda s: [('answer', count_db(s.answer), 'good'), ('n', 'hidden', 'info')],
      outro=lambda s: 'Only the largest value never finds anything bigger. Two laps and one stack: each position was pushed once and popped at most once.')


# ---------------------------------------------------------------- 63 Unique Paths II
example(63, {'obstacleGrid': [[0, 0, 0], [1, 0, 0], [0, 0, 0]]}, 3)


def inside_db(s, text, opening, depth=None):
    """Recursion tree of the cells inside the grid; moves off the grid are not drawn."""
    calls = [c for c in s._calls if c.id and c.row < s.rows and c.col < s.cols]
    if not calls: return nary(text, [(0, None, opening, 'info')])
    keep = {c.id for c in calls}
    cur = s._call.id if s._call else None
    path, c = set(), s._call
    by = {c.id: c for c in s._calls}
    while c is not None: path.add(c.id); c = by.get(c.parent)
    if depth is not None:
        keep = {c.id for c in calls if c.row + c.col <= depth or c.parent in path}
    out = []
    for c in calls:
        if c.id not in keep: continue
        label = f'{c.row},{c.col}'
        done = c.done or (c.id == cur and s._phase == 'step' and s._ret is not None)
        if done: label += f' → {fmt(c.ret if c.done else s._ret)}'
        out.append((c.id, c.parent if c.parent in keep else None, label, 'good' if s._phase == 'end' and c is calls[0] else 'active' if c.id == cur else 'info' if c.id in path else 'dim'))
    return nary(text, out)


def board63(s, cur, mark=None, cell=None):
    g = s.obstacleGrid
    m = {(r, c): 'bad' for r, row in enumerate(g) for c, v in enumerate(row) if v}
    m.update(mark or {})
    return grid('Grid (✕ is blocked, orange: current cell)', [['✕' if v else '' for v in row] for row in g], mark=m, side=True, cell=cell)


def cell_db(s):
    return (s.row, s.col) if s._phase == 'step' and s.row is not None and s.row < s.rows and s.col < s.cols else None


def view63b(s):
    return [inside_db(s, 'Box: row,col from 0 → paths to the finish', '0,0'),
            board63(s, cell_db(s), {cell_db(s): 'active'} if cell_db(s) else {}, cell=36)]


def out_db(s): return s.row == s.rows or s.col == s.cols


def first_of(s, test):
    """True when no earlier finished call passes the test."""
    return not any(c.done and c.id != s._call.id and c.args and test(c) for c in s._calls if c.id)


def dead_say63(s):
    g = s.obstacleGrid
    if first_of(s, lambda c: c.row < s.rows and c.col < s.cols and g[c.row][c.col]): return 'No path may use a blocked cell, so it counts 0.'
    return 'The block is hit again, this time from another neighbour. Still 0.'


def sum_say63(s):
    a, b = kids_db(s)
    if seen_db(s): return f'Solved before, but nothing was saved, so it was explored again for the same {s._ret}.'
    if s.row == 0 and s.col == 0: return f'From the start, moving down leads to {times_db(a, "path")} and moving right to {b}.'
    if not a and not b: return 'Neither move leads anywhere.'
    if not a: return f'Down is a dead end. Going right gives {b}.'
    if not b: return f'Right is a dead end. Going down gives {a}.'
    if not any(c.done and c.ret > 1 for c in s._calls if c.id): return 'Down and right lead to different paths, so their counts add.'
    return f'{a} by going down and {b} by going right. No path does both first moves.'


scene(63, 'brute', view=view63b,
      plan=['Off grid or blocked: 0', 'At the finish: 1', 'Else add down and right'],
      intro='Count down/right paths that avoid the block. From each cell, ask both neighbours and add.',
      steps=[step('if row==rows or col==cols', plan=0, tone='bad', where=lambda s: s._branch and not out_db(s),
                  title=lambda s: f'Row {s.row}, column {s.col} is blocked: 0', say=dead_say63),
             step('if (row,col)==(rows-1,cols-1)', plan=1, tone='good', where=lambda s: s._branch and first_of(s, lambda c: (c.row, c.col) == (s.rows - 1, s.cols - 1)),
                  title='Reached the finish: 1 path', say='Arriving here completes one path. Every sum is built from this 1.'),
             step('return visit(row+1,col)+visit', plan=2, tone='info', title=lambda s: f'Row {s.row}, column {s.col}: {times_db(s._ret, "path")}',
                  calc=lambda s: ' + '.join(fmt(x) for x in kids_db(s)) + f' = {s._ret}', say=sum_say63)],
      outro=lambda s: f'{s._result} paths. But some cells were counted again on every route through them.')


def view63f(s):
    g = s.obstacleGrid; rows, cols = len(g), len(g[0]); live = s._phase == 'step'
    now = s.row * cols + s.col if live else (rows * cols if s._phase == 'end' else 0)
    vals = [['✕' if g[r][c] else (s.dp[r][c] if r * cols + c <= now else None) for c in range(cols)] for r in range(rows)]
    mark = {(r, c): 'bad' for r in range(rows) for c in range(cols) if g[r][c]}
    arrows = []
    if live:
        r, c = s.row, s.col
        if not g[r][c]:
            mark[r, c] = 'active'
            arrows = [((a, b), (r, c), t) for a, b, t in ((r - 1, c, 'alt'), (r, c - 1, 'info')) if a >= 0 and b >= 0]
    if s._phase == 'end': mark[rows - 1, cols - 1] = 'good'
    return [grid('Paths from the start into each cell', vals, mark=mark, arrows=arrows,
                 rows_head=[f'row {r}' for r in range(rows)], cols_head=[f'col {c}' for c in range(cols)])]


def parts63(s):
    r, c = s.row, s.col
    return (s.dp[r - 1][c] if r else 0), (s.dp[r][c - 1] if c else 0)


def fill_say63(s):
    r, c = s.row, s.col; a, b = parts63(s); g = s.obstacleGrid
    if r == 0: return 'The top row can only be entered from the left, so the single path just carries along.' if c == 1 else 'Still one way along the top row: keep moving right.'
    if c == 0 and g[r - 1][c]: return 'The only way into this cell is from above, and above is the block. No path reaches it: 0.'
    if c == 0: return 'The left column can only be entered from above, so it copies the cell above, even when that is 0.'
    if g[r - 1][c]: return f'Above is the block, which brings nothing. Every path here comes from the left: {b}.'
    if g[r][c - 1]: return f'The left neighbour is blocked, so only the {a} from above can arrive.'
    if (r, c) == (s.rows - 1, s.cols - 1): return f'The finish is entered from above ({a}) or from the left ({b}).'
    return f'A path arrives from above ({a}) or from the left ({b}), never both, so add.'


scene(63, 'fast', view=view63f, start='for row in range(rows)',
      gap=lambda s: 'Row 0, column 0 is the start. Its value was set before the loops, so they pass over it.',
      plan=['One way to stand on the start', 'A blocked cell stays at 0', 'Each open cell adds above and left'],
      intro='Turn the question round: how many paths lead into each cell? Fill row by row, so the cell above and the cell to the left are always ready.',
      steps=[step('if obstacleGrid[row][col] or', plan=1, tone='bad', where=lambda s: s.obstacleGrid[s.row][s.col], title=lambda s: f'Row {s.row}, column {s.col} is blocked',
                  say='A path cannot stand here, so this cell is skipped and stays at 0. Its neighbours will get nothing from it.'),
             step('dp[row][col]=(', plan=2, tone=lambda s: 'good' if s.dp[s.row][s.col] else 'bad', title=lambda s: f'Row {s.row}, column {s.col}: {times_db(s.dp[s.row][s.col], "path")}',
                  calc=lambda s: f'{parts63(s)[0]} from above + {parts63(s)[1]} from the left = {s.dp[s.row][s.col]}', say=fill_say63)],
      outro=lambda s: f'{s._result} paths. Each cell was filled once from at most two neighbours, and the block needed no special case beyond staying 0.')


# ---------------------------------------------------------------- 64 Minimum Path Sum
def costs64(s, cur=None, path=None, side=True, cell=None):
    m = {c: 'good' if s._phase == 'end' else 'info' for c in path or []}
    if cur: m[cur] = 'active'
    return grid('Cost of each cell', s.grid, mark=m, side=side, cell=cell, axis=False)


def path64(s):
    """Cells on the recursion path from the start to the current call."""
    by = {c.id: c for c in s._calls}; c = s._call; out = []
    while c is not None and c.id:
        out.append((c.row, c.col)); c = by.get(c.parent)
    return out


def cheapest64(g):
    best = {}
    for r in range(len(g)):
        for c in range(len(g[0])):
            before = [best[q] for q in ((r - 1, c), (r, c - 1)) if q in best]
            total, way = min(before) if before else (0, [])
            best[r, c] = (total + g[r][c], way + [(r, c)])
    return best[len(g) - 1, len(g[0]) - 1][1]


def view64b(s):
    cur = cell_db(s)
    p = [q for q in path64(s) if q[0] < s.rows and q[1] < s.cols] if s._phase == 'step' else cheapest64(s.grid) if s._phase == 'end' else []
    return [inside_db(s, 'Box: row,col from 0 → cheapest cost from it', '0,0', depth=2), costs64(s, cur, p, cell=42)]


def best_say64(s):
    a, b = kids_db(s); v = s.grid[s.row][s.col]
    if seen_db(s): return f'Visit number {seen_db(s) + 1} to this cell. Its branch was rebuilt just to get {s._ret} again.'
    if s.row == 0 and s.col == 0: return f'Down costs {fmt(a)} more, right {fmt(b)}. Take the smaller and add the start cell, {v}.'
    if a == float('inf'): return f'Down leaves the grid, so go right and add this cell, {v}.'
    if b == float('inf'): return f'Right leaves the grid, so go down and add this cell, {v}.'
    pick = 'down' if a < b else 'right'
    if a == b: return f'Both moves cost {a} from here on, so either will do. Add this cell, {v}.'
    return f'Going {pick} is cheaper: {min(a, b)} against {max(a, b)}. Add this cell, {v}.'


scene(64, 'brute', view=view64b,
      plan=['Off the grid costs ∞', 'Finish costs its own value', 'Else cell + cheaper move'],
      intro='Find the cheapest down/right path. From each cell, solve both moves, keep the cheaper.',
      steps=[step('if (row,col)==(rows-1,cols-1)', plan=1, tone='good', where=lambda s: s._branch and first_of(s, lambda c: (c.row, c.col) == (s.rows - 1, s.cols - 1)),
                  title=lambda s: f'At the finish: cost {s.grid[s.row][s.col]}', say='The last cell costs just itself.'),
             step('return grid[row][col]+min', plan=2, tone='info', title=lambda s: f'Row {s.row}, column {s.col}: cost {s._ret}',
                  calc=lambda s: f'{s.grid[s.row][s.col]} + min(' + ', '.join(fmt(x) for x in kids_db(s)) + f') = {s._ret}', say=best_say64)],
      outro=lambda s: f'The cheapest path, in green, costs {s._result}. But some cells were priced again on every route through them.')


def route64(s):
    r, c = s.rows - 1, s.cols - 1; out = [(r, c)]
    while r or c:
        if r and (not c or s.dp[r - 1][c] <= s.dp[r][c - 1]): r -= 1
        else: c -= 1
        out.append((r, c))
    return out


def view64f(s):
    rows, cols = len(s.grid), len(s.grid[0]); live = s._phase == 'step'
    now = s.row * cols + s.col if live else (rows * cols if s._phase == 'end' else 0)
    vals = [[s.dp[r][c] if r * cols + c <= now else None for c in range(cols)] for r in range(rows)]
    mark, arrows, cur = {}, [], None
    if live:
        r, c = cur = (s.row, s.col)
        mark[cur] = 'active'
        from_up = r and (not c or s.above <= s.left)
        arrows = [((a, b), cur, 'good' if best else 'dim') for a, b, best in ((r - 1, c, from_up), (r, c - 1, not from_up)) if a >= 0 and b >= 0]
    if s._phase == 'end': mark = {q: 'good' for q in route64(s)}
    return [grid('Cheapest total from the start to each cell', vals, mark=mark, arrows=arrows,
                 rows_head=[f'row {r}' for r in range(rows)], cols_head=[f'col {c}' for c in range(cols)]),
            costs64(s, cur, route64(s) if s._phase == 'end' else None)]


def fill_say64(s):
    r, c = s.row, s.col; v = s.grid[r][c]; a, b = s.above, s.left
    if r == 0: return f'The only way in here is from the left: {b} plus this {v}.' if c == 1 else f'Still the top row: {b} so far, plus {v}.'
    if c == 0: return f'The only way in here is from above: {a} plus this {v}.' if r == 1 else f'Left column again: {a} from above, plus {v}.'
    if (r, c) == (1, 1): return f'Now there is a choice. Arriving from above costs {a}, from the left {b}. Only the cheaper one, {min(a, b)}, can be on a best path.'
    if a == b: return f'Both neighbours cost {a}, so either way in is equally good.'
    side, other = ('above', 'left') if a < b else ('left', 'above')
    way = {'above': 'from above', 'left': 'from the left'}
    if (r, c) == (s.rows - 1, s.cols - 1): return f'The finish: {min(a, b)} arriving {way[side]} beats {max(a, b)}, then pay the last {v}.'
    return f'Coming {way[side]} ({min(a, b)}) beats {way[other]} ({max(a, b)}), so that way is kept.'


scene(64, 'fast', view=view64f, start='for row in range(rows)',
      gap=lambda s: 'Row 0, column 0 is the start. Its value was set before the loops, so they pass over it.',
      plan=['The start costs its own value', 'Each cell: its cost + cheaper of above, left', 'The last cell holds the answer'],
      intro='Instead of exploring whole paths, record the cheapest total that reaches each cell. A best path to a cell must extend a best path to a neighbour.',
      steps=[step('dp[row][col]=grid', plan=1, tone='good', title=lambda s: f'Row {s.row}, column {s.col}: cheapest is {s.dp[s.row][s.col]}',
                  calc=lambda s: f'{s.grid[s.row][s.col]} + min({fmt(s.above)}, {fmt(s.left)}) = {s.dp[s.row][s.col]}', say=fill_say64)],
      outro=lambda s: f'Cheapest total {s._result}, traced in green. Each cell was solved once, no matter how many paths run through it.')


# ---------------------------------------------------------------- 213 House Robber II
example(213, {'nums': [5, 1, 2, 4, 6]}, 9)


def chosen213(nums, mask): return [i for i in range(len(nums)) if mask >> i & 1]


def total213(nums, mask): return sum(nums[i] for i in chosen213(nums, mask))


def clashes213(nums, mask):
    n = len(nums)
    return [(i, (i + 1) % n) for i in range(n) if mask >> i & 1 and mask >> ((i + 1) % n) & 1]


def best213(nums, upto):
    """Best legal total among the sets before this one."""
    return max((total213(nums, m) for m in range(upto) if not clashes213(nums, m)), default=0)


def circle213(s, chosen, bad):
    n = len(s.nums)
    edges = [(i, (i + 1) % n) for i in range(n)]
    hit = {x for pair in bad for x in pair}
    return graph('Houses on a circle (money inside)', range(n), edges, names={i: s.nums[i] for i in range(n)},
                 sub={i: f'house {i}' for i in range(n)}, edge_mark={e: 'bad' for e in bad},
                 mark={i: 'bad' if i in hit else 'good' for i in chosen}, height=290)


def view213b(s):
    if s._phase == 'step': return [circle213(s, chosen213(s.nums, s.mask), clashes213(s.nums, s.mask))]
    if s._phase == 'end':
        m = next(m for m in range(1 << len(s.nums)) if not clashes213(s.nums, m) and total213(s.nums, m) == s._result)
        return [circle213(s, chosen213(s.nums, m), [])]
    return [circle213(s, [], [])]


def names213(s): return ' + '.join(str(s.nums[i]) for i in chosen213(s.nums, s.mask))


def title213(s):
    total = total213(s.nums, s.mask)
    if not s.mask: return 'No house robbed: 0'
    if len(chosen213(s.nums, s.mask)) == 1 and total <= best213(s.nums, s.mask): return f'Only house {chosen213(s.nums, s.mask)[0]}, {total}: not better'
    if clashes213(s.nums, s.mask): return f'{names213(s)} = {total}: not allowed'
    if total > best213(s.nums, s.mask): return f'{names213(s)}: ' + (f'{total} is a new best' if '+' in names213(s) else 'a first best')
    return f'{names213(s)} = {total}: allowed, not better'


def say213(s):
    n, m = len(s.nums), s.mask
    bad = clashes213(s.nums, m); total = total213(s.nums, m); picks = chosen213(s.nums, m); top = best213(s.nums, m)
    who = ' and '.join(map(str, picks)) if len(picks) < 3 else ', '.join(map(str, picks))
    if not picks: return 'Robbing nothing is always allowed and takes 0. Every other set has to beat that.'
    if not bad:
        if total <= top: return (f'House {who} alone is' if len(picks) == 1 else f'Houses {who} are') + f' allowed, but {total} does not beat {top}.'
        if len(picks) == 1: return 'One house alone never triggers the alarm, so it is a legal plan.'
        return f'Houses {who} are not neighbours, not even across the join of the circle.'
    if bad == [(n - 1, 0)]:
        if len(picks) == 2: return f'On a straight street this would be fine. Here houses {n - 1} and 0 are neighbours, so the alarm rings.'
        return f'Houses {who} only clash across the join: house {n - 1} touches house 0.'
    if len(picks) == 2: return f'Houses {who} are next-door neighbours, so this pair is not allowed' + (f', even though {total} would beat {top}.' if total > top else '.')
    pairs = ' and '.join(f'{a}–{b}' for a, b in bad)
    return f'In houses {who}, the neighbouring pair{"s" if len(bad) > 1 else ""} {pairs} would ring the alarm' + (f', so {total} does not count.' if total > top else '.')


scene(213, 'brute', view=view213b,
      plan=['Try every set of houses', 'Throw out sets with two neighbours', 'Keep the largest total'],
      intro='Take as much money as possible without robbing two neighbours. The houses form a circle, so the first and last are neighbours too. Direct way: test every set.',
      steps=[step('if any(', before=True, plan=lambda s: 1 if clashes213(s.nums, s.mask) else 2,
                  tone=lambda s: 'bad' if clashes213(s.nums, s.mask) else 'good' if total213(s.nums, s.mask) > best213(s.nums, s.mask) else 'info',
                  title=title213, say=say213)],
      facts=lambda s: [('best', s._result if s._phase == 'end' else max(best213(s.nums, s.mask), 0 if clashes213(s.nums, s.mask) else total213(s.nums, s.mask)) if s._phase == 'step' else None, 'good'),
                       ('total', None if s.mask is None else '–' if clashes213(s.nums, s.mask) else total213(s.nums, s.mask), 'info'), ('mask', mask_db(s.mask, len(s.nums)), 'alt'), ('n', 'hidden', 'info')],
      outro=lambda s: f'The best plan takes {s._result}. Every set of houses was examined, including those with neighbours that can never be robbed together.')


def pass_rows213(s):
    """best[i] for both passes, read from the history; None where not reached."""
    n = len(s._args['nums']); a, b = [None] * n, [None] * n
    for x in history_db(s):
        if x._phase == 'step' and x.index is not None and x.current is not None and x._sub == 'house':
            (a if x.start == 0 else b)[x.index] = x.current
    return a, b


def view213f(s):
    nums = s._args['nums']; n = len(nums); live = s._phase == 'step' and s._sub == 'house'
    a, b = pass_rows213(s)
    done = s._phase == 'end' or s._sub == 'join'
    kept = [('previous', s.index, 'active')] + ([('two_back', s.index - 1, 'info')] if s.index > s.start else []) if live else []
    show = lambda row, skip: ['–' if i == skip else row[i] for i in range(n)]
    ma = {n - 1: 'dim'}; mb = {0: 'dim'}
    if live: (ma if s.start == 0 else mb)[s.index] = 'active'
    if done:
        ra, rb = a[n - 2], b[n - 1]
        ma[n - 2] = 'good' if ra >= rb else 'info'; mb[n - 1] = 'good' if rb >= ra else 'info'
    return [array('Money in each house (the two ends are neighbours)', nums, ptr=[('now', s.index if live else None, 'active')],
                  window=(s.start, s.end - 1) if live else None),
            array('Pass 1, last house left out: best up to here', show(a, n - 1), mark=ma, ptr=kept if live and s.start == 0 else []),
            array('Pass 2, first house left out: best up to here', show(b, 0), mark=mb, ptr=kept if live and s.start else [])]


def choose213(s):
    i = s.index; money = s._args['nums'][i]
    skip = s.previous if s.current != s.two_back + money else None
    before = s._prev
    prev = prev213(s, 1); two = prev213(s, 2)
    return prev, two, money


def prev213(s, back):
    a, b = pass_rows213(s); row = a if s.start == 0 else b
    j = s.index - back
    return row[j] if j >= s.start else 0


def house_say213(s):
    prev, two, money = prev213(s, 1), prev213(s, 2), s._args['nums'][s.index]
    take = two + money
    lead = ''
    if s.index == s.start:
        return 'First pass: pretend the last house does not exist. The rest is a straight street, and its first house is simply worth taking.' if s.start == 0 else \
            f'Second pass: now drop house 0 instead. Start counting afresh from house 1, worth {money}.'
    if take > prev: return f'Robbing house {s.index} adds {money} to the best from two houses back, {two}. That {take} beats skipping it, {prev}.'
    if take == prev: return f'Robbing gives {two} + {money} = {take}, the same as skipping. Either way the best is {prev}.'
    return f'Skip house {s.index}: its {money} plus {two} is only {take}, while leaving it keeps {prev}.'


def results213(s): return [c.ret for c in s._calls if c.name == 'linear']


scene(213, 'fast', view=view213f, start='return max(',
      plan=['Break the circle: leave out one end', 'At each house: skip it, or take it', 'Return the better of the two passes'],
      intro='A best plan cannot use both end houses, so it lies entirely in the street without the last house, or without the first. Solve those two straight streets.',
      steps=[step('two_back,previous=previous,current', plan=1, tone=lambda s: 'good' if s.current > prev213(s, 1) else 'info', expand=lambda s: ['house'],
                  title=lambda s: f'Pass {1 if s.start == 0 else 2}, house {s.index}: best {s.current}',
                  calc=lambda s: f'max(skip {prev213(s, 1)}, take {prev213(s, 2)} + {s._args["nums"][s.index]}) = {s.current}',
                  say=house_say213),
             step('return max(', plan=2, tone='good', expand=lambda s: ['join'], title=lambda s: f'Better pass: {max(results213(s))}',
                  calc=lambda s: f'max({results213(s)[0]}, {results213(s)[1]}) = {max(results213(s))}',
                  say=lambda s: f'Each pass obeys the circle rule, and between them they cover every legal plan. So the answer is the larger one.')],
      outro=lambda s: f'{s._result} is the most. Two straight passes replaced checking every set, using only two running numbers each.')


# ---------------------------------------------------------------- 279 Perfect Squares
def first_solve279(s):
    return not any(c.done and c.args == s._call.args and c.id != s._call.id for c in s._calls)


def options279(s):
    """(square, fewest for the rest) for the current call."""
    r = s._call.remaining
    done = [c for c in s._calls if c.parent == s._call.id and c.done]
    return [(r - c.remaining, c.ret) for c in done]


def view279b(s):
    squares = [k * k for k in range(1, int((s._args['n']) ** .5) + 1)]
    used = None
    if s._phase == 'step' and s._call.remaining:
        used = min(options279(s), key=lambda q: (q[1], -q[0]))[0]
    return [focus_db('Amount left → fewest squares (this call, two levels down)', s, lambda c: str(c.remaining if c else s._args['n']),
                     lambda p, c: f'−{p.remaining - c.remaining}', arrow='→'),
            chips('Squares that may be used', squares, mark={squares.index(used): 'good'} if used else {})]


def say279(s):
    r = s._call.remaining
    if r == 0: return 'Nothing is left to make, so no more squares are needed. Every count is built up from this 0.'
    opts = options279(s); best = min(q for _, q in opts) + 1
    if r == 1: return 'Only the square 1 fits, leaving nothing. So 1 needs exactly one square.'
    if r == 2: return 'Again only 1 fits. Taking it leaves 1, which already costs one square.'
    if r == 3: return 'The square 4 is too big for 3, so it has to be three 1s.'
    if r == 4: return 'Two choices now. Taking 4 finishes in one step, far better than 1 followed by three more.'
    wins = [a for a, q in opts if q + 1 == best]
    big = max(a for a, _ in opts)
    if r == s._args['n']:
        return f'Starting with {big} needs {dict(opts)[big] + 1} squares in total. Starting with {wins[0]} needs only {best}. Grabbing the largest square first would miss this.'
    if big not in wins: return f'Taking {big} first costs {dict(opts)[big] + 1}, but taking {wins[0]} costs {best}. The biggest square is not always right.'
    if best == 1: return f'{r} is itself a square, so one is enough.'
    return f'Best is to take {wins[-1]}, then solve the remaining {r - wins[-1]}, for {best} in all.'


def gap279(s):
    if s._prev._call is None or len(s._prev._calls) < 2: return f'The square 1 was taken again and again, from {s._args["n"]} down to 1, before any amount could be answered.'
    more = len(s._calls) - len(s._prev._calls)
    return f'{more} more call{"s" if more > 1 else ""} asked for amounts already answered above, and worked them out again.' if more else ''


scene(279, 'brute', view=view279b, start='if remaining==0', gap=gap279,
      plan=['Nothing left: zero squares', 'Try every square that fits', 'Keep the smallest count, plus one'],
      intro=lambda s: f'Make {s._args["n"]} from as few square numbers as possible. The direct way: try each square as the next piece, then solve what is left. Answers come back from the smallest amounts first.',
      steps=[step('if remaining==0', plan=0, tone='good', where=lambda s: s._branch and first_solve279(s), title='0 left: 0 squares', say=say279),
             step('return best', plan=2, tone=lambda s: 'good' if s._call.remaining == s._args['n'] else 'info', where=first_solve279,
                  title=lambda s: f'{s._call.remaining} needs {s._ret}',
                  calc=lambda s: '1 + min(' + ', '.join(str(q) for _, q in options279(s)) + f') = {s._ret}', say=say279)],
      facts=lambda s: [('n', s.n, 'alt'), ('root', 'hidden', 'info')],
      outro=lambda s: f'{s._result} squares (4 + 4 + 4). The same leftover amounts were solved again and again, so most of the work was repeated.')


def upto279(s):
    """Totals whose value is final or being worked on."""
    if s._phase == 'end': return s.n
    return s.total if s._phase == 'step' else 0


def view279f(s):
    n = s.n; cur = upto279(s); live = s._phase == 'step'
    vals = [s.dp[i] if i <= cur else None for i in range(n + 1)]
    mark = {}
    if live:
        mark = {s.total: 'active', s.total - s.root * s.root: 'info'}
    if s._phase == 'end': mark = {i: 'good' for i in (0, 4, 8, 12) if i <= n}
    half = n // 2 + 1
    def row(label, lo, hi):
        return array(label, vals[lo:hi], mark={i - lo: tok for i, tok in mark.items() if lo <= i < hi}, heads=list(range(lo, hi)),
                     ptr=[('total', s.total - lo, 'active')] if live and lo <= s.total < hi else [])
    return [row('Fewest squares for every total (orange: now, blue: reused)', 0, half), row('Totals continued', half, n + 1)]


def best_before279(s):
    return s.total if s.root == 1 else min([s.total] + [1 + s.dp[s.total - k * k] for k in range(1, s.root)])


def say279f(s):
    t, r = s.total, s.root; sq = r * r; rest = t - sq; got = s.dp[rest] + 1
    before = t if r == 1 else min(t, min(1 + s.dp[t - k * k] for k in range(1, r)))
    if t == 1: return 'Total 1 is one square on top of total 0.'
    if r == 1 and t <= 3: return f'Only 1 fits: it sits on the answer for {rest}, giving {got}.'
    if r == 1: return f'First guess for {t}: one 1 on top of the {s.dp[rest]} needed for {rest}. Bigger squares must beat {got}.'
    if got < before:
        if got == 1: return f'{t} is itself a square: one piece, on top of nothing.'
        return f'Using {sq} on top of {rest} gives {got}, better than {before}.'
    if got == before: return f'{sq} on top of {rest} also gives {got}. No change.'
    return f'{sq} on top of {rest} would need {got}, worse than {before}. A bigger square is not always better.'


scene(279, 'fast', view=view279f, start='for total',
      plan=['0 needs nothing', 'For each total, try each square that fits', 'Take 1 + the best smaller total'],
      intro='The same amounts kept returning, so solve each just once, smallest first. A total is one square plus a smaller total that is already solved.',
      steps=[step('dp[total]=min', plan=1, tone=lambda s: 'good' if s.root > 1 and s.dp[s.total] < best_before279(s) else 'info',
                  title=lambda s: f'Total {s.total}, try {s.root * s.root}: best {s.dp[s.total]}',
                  calc=lambda s: f'1 + answer for {s.total - s.root ** 2} = {1 + s.dp[s.total - s.root ** 2]}', say=say279f)],
      facts=lambda s: [('n', s.n, 'alt')],
      outro=lambda s: f'{s.n} needs {s._result} squares: 4 + 4 + 4. Every total was solved once, from totals already filled in.')


# ---------------------------------------------------------------- 309 Best Time to Buy and Sell Stock with Cooldown
def who309(c): return f'day {c.day}, ' + ('holding' if c.holding else 'free')


def money(v): return '−∞' if v == float('-inf') else fmt(v)


def label309(c): return ('H' if c.holding else 'F') + str(c.day)


def first309(s):
    return s._call.day < len(s._args['prices']) and not any(c.done and c.args == s._call.args and c.id != s._call.id for c in s._calls)


def view309b(s):
    d = s._call.day if s._phase == 'step' else None
    n = len(s._args['prices'])
    return [array('Price on each day', s._args['prices'], ptr=[('day', d if d is not None and d < n else None, 'active')], heads=[f'day {i}' for i in range(n)]),
            focus_db('F3: free on day 3, H3: holding → best still to earn', s, lambda c: label309(c) if c else 'F0', edge309, show=money)]


def edge309(p, c):
    if p.holding: return 'wait' if c.holding else 'sell'
    return 'buy' if c.holding else 'wait'


def say309b(s):
    d, h = s._call.day, s._call.holding; p = s._args['prices']; a, b = kids_db(s)
    wait = a; act = b
    last = d == len(p) - 1
    if h:
        sell = p[d] + b
        if last: return f'On the last day, selling earns {p[d]}. Ending with the share unsold is forbidden, so that branch is −∞.'
        if sell > a: return f'Sell at {p[d]}, sit out a day, then earn {money(b)}: {money(sell)}. That beats waiting, {money(a)}.'
        if sell == a: return f'Selling now gives {money(sell)}, and so does waiting.'
        return f'Waiting earns {money(a)}. Selling at {p[d]} now would bring only {money(sell)}.'
    buy = -p[d] + b
    if last: return f'A share bought on the last day can never be sold, so buying is impossible to finish: −∞. Staying out earns {a}.'
    if buy > a: return f'Buying at {p[d]} is worth {money(buy)}: pay {p[d]}, then earn {money(b)} while holding. Waiting gives only {money(a)}.'
    if buy == a: return f'Buying now and waiting both give {money(a)}.'
    return f'Staying out is worth {money(a)}. Buying at {p[d]} would net only {money(buy)}.'


scene(309, 'brute', view=view309b, start='if day>=len(prices)',
      plan=['Holding: wait, or sell and skip a day', 'Free: wait, or buy', 'Past the last day: nothing more to earn'],
      intro='Buy and sell as often as wanted, but rest one day after each sale. The direct way: on every day, try both things that can be done. Answers come back from the last day first.',
      steps=[step('return max(visit(day+1,True)', plan=0, tone='info', where=first309, title=lambda s: f'Holding on day {s._call.day}: {money(s._ret)}',
                  calc=lambda s: f'max(wait {money(kids_db(s)[0])}, sell {s._args["prices"][s._call.day]} + {money(kids_db(s)[1])}) = {money(s._ret)}', say=say309b),
             step('return max(visit(day+1,False)', plan=1, tone='info', where=first309, title=lambda s: f'Free on day {s._call.day}: {money(s._ret)}',
                  calc=lambda s: f'max(wait {money(kids_db(s)[0])}, buy {"−" if s._args["prices"][s._call.day] else ""}{s._args["prices"][s._call.day]} + {money(kids_db(s)[1])}) = {money(s._ret)}', say=say309b)],
      outro=lambda s: f'The most profit is {s._result}. The same day and situation were reached by many routes and solved again each time.')


def states309(s):
    """(hold, sold, rest) after each day processed so far."""
    out = {}
    for x in history_db(s):
        if x._phase == 'step' and x.day is not None and x.day not in out: out[x.day] = ((x.hold, x.sold, x.rest), x._sub)
    return out


ORDER309 = ['hold', 'sold', 'rest']


def view309f(s):
    p = s._args['prices']; n = len(p); got = states309(s)
    live = s._phase == 'step'
    rows = [[money(float('-inf')), *[None] * n], ['−∞', *[None] * n], ['0', *[None] * n]]
    for d, (vals, sub) in got.items():
        upto = 3 if not (live and d == s.day) else ORDER309.index(sub) + 1
        for r in range(upto): rows[r][d + 1] = money(vals[r])
    if s._phase == 'end':
        for r, v in enumerate((s.hold, s.sold, s.rest)): rows[r][n] = money(v)
    mark, arrows = {}, []
    if live:
        d = s.day; r = ORDER309.index(s._sub); cur = (r, d + 1); mark[cur] = 'active'
        src = {'hold': [(0, d), (2, d)], 'sold': [(0, d)], 'rest': [(2, d), (1, d)]}[s._sub]
        arrows = [(a, cur, 'info') for a in src]
    if s._phase == 'end': mark = {(1 if s.sold >= s.rest else 2, n): 'good'}
    return [array('Price on each day', p, ptr=[('today', s.day if live else None, 'active')], heads=[f'day {i}' for i in range(n)]),
            grid('Best money after each day: hold a share, just sold, or rest', rows, mark=mark, arrows=arrows,
                 rows_head=['hold', 'sold', 'rest'], cols_head=['start'] + [f'day {i}' for i in range(n)])]


def old309(s): return (s._prev.hold, s._prev.sold, s._prev.rest) if s.day else (float('-inf'), float('-inf'), 0)


def before309(s):
    got = states309(s)
    return got[s.day - 1][0] if s.day else (float('-inf'), float('-inf'), 0)


def say309f(s):
    hold, sold, rest = before309(s); p = s._args['prices'][s.day]
    if s._sub == 'hold':
        if s.day == 0: return f'To hold a share after day 0, it must be bought today, from resting money 0. That leaves {money(-p)}.'
        if rest - p > hold: return f'Buying today at {p} out of resting money {rest} leaves {rest - p}, better than the share already held, {money(hold)}.'
        return f'Keeping the old share ({money(hold)}) is at least as good as buying today at {p} ({money(rest - p)}).'
    if s._sub == 'sold':
        if s.day == 0: return 'Selling needs a share from an earlier day. There is none, so this stays impossible.'
        return f'Sell today: yesterday\'s holding money {money(hold)} plus the price {p} gives {money(hold + p)}.'
    if s.day == 0: return 'Doing nothing keeps 0.'
    if sold > rest: return f'Yesterday\'s sale ({money(sold)}) has now cooled down, so resting money rises from {money(rest)}. Only this state may buy.'
    return f'Stay resting with {money(rest)}. Yesterday\'s just sold value, {money(sold)}, is no higher.'


def calc309(s):
    hold, sold, rest = before309(s); p = s._args['prices'][s.day]
    if s._sub == 'hold': return f'max(keep {money(hold)}, buy {money(rest)} − {p}) = {money(s.hold)}'
    if s._sub == 'sold': return f'{money(hold)} + {p} = {money(s.sold)}'
    return f'max(rest {money(rest)}, sold {money(sold)}) = {money(s.rest)}'


scene(309, 'fast', view=view309f, start='for day',
      plan=['Holding: keep the share, or buy from rest', 'Just sold: yesterday\'s holding + price', 'Resting: kept resting, or cooled down'],
      intro='Only three situations matter at the end of a day: holding a share, just sold, or resting and free to buy. Keep the best money for each.',
      steps=[step('hold,sold,rest=', plan=lambda s: ORDER309.index(s._sub), tone=lambda s: {'hold': 'info', 'sold': 'move', 'rest': 'good'}[s._sub], expand=lambda s: ORDER309,
                  title=lambda s: f'Day {s.day}, {dict(hold="holding", sold="just sold", rest="resting")[s._sub]}: {money(getattr_309(s))}',
                  calc=calc309, say=say309f)],
      facts=lambda s: [] if s._phase != 'step' else [('sold', money(before309(s)[1] if s._sub == 'hold' else s.sold), 'info'), ('rest', money(s.rest if s._sub == 'rest' else before309(s)[2]), 'info')],
      outro=lambda s: f'The most profit is {s._result}: the better of ending just sold or resting. One pass, with three numbers carried from day to day.')


def getattr_309(s): return {'hold': s.hold, 'sold': s.sold, 'rest': s.rest}[s._sub]


# ---------------------------------------------------------------- 518 Coin Change II
def tree518(s):
    coins = s._args['coins']
    calls = [c for c in s._calls if c.id]
    if not calls: return nary('Box: amount left → ways. Edge: how many of that coin', [(0, None, str(s._args['amount']), 'info')])
    by = {c.id: c for c in s._calls}
    cur = s._call.id if s._call else None
    path, c = set(), s._call
    while c is not None and c.id: path.add(c.id); c = by.get(c.parent)
    shown = calls
    if len(calls) > 14:
        keep = [c for c in calls if c.id == 1 or c.id in path or c.parent in path or c.parent == 1]
        shown = keep if keep else calls[:14]
    ids = {c.id for c in shown}
    out = []
    for c in shown:
        done = c.done or (c.id == cur and s._phase == 'step' and s._ret is not None)
        ret = c.ret if c.done else s._ret
        text = f'{c.remaining}' + (f'→{ret}' if done else '')
        tok = 'active' if c.id == cur else 'info' if c.id in path else 'good' if c.done and c.ret else 'dim'
        edge = ''
        if c.parent in ids:
            par = by[c.parent]
            edge = str((par.remaining - c.remaining) // coins[par.index])
        out.append((c.id, c.parent if c.parent in ids else None, text, tok, edge))
    return nary('Box: amount left → ways. Edge: how many of that coin', out)


def view518b(s):
    coins = s._args['coins']
    i = s.index if s._phase == 'step' else None
    return [tree518(s), chips('Coin kinds, decided in this order', coins, mark={i: 'active'} if i is not None and i < len(coins) else {})]


def combo518(s):
    """Coins taken on the way to the current call, as text."""
    by = {c.id: c for c in s._calls}; c = s._call; used = []
    coins = s._args['coins']
    while c.parent is not None and c.parent in by and c.id:
        par = by[c.parent]
        if par.id: used += [coins[par.index]] * ((par.remaining - c.remaining) // coins[par.index])
        c = par
    return ' + '.join(map(str, sorted(used)))


def leaf518_say(s):
    used = combo518(s)
    if s.remaining == 0:
        found = sum(c.done and c.index == len(s._args['coins']) and c.remaining == 0 for c in s._calls if c.id != s._call.id) + 1
        return f'{used} pays the full amount with every coin kind decided. That is combination number {found}.'
    return f'All coin kinds are decided. Using {used or "no coins"} still leaves {s.remaining} unpaid, so this branch counts 0.'


def node_say518(s):
    c = s.coins[s.index]; r = s.remaining; got = s._ret
    if s.index == 0: return f'Each way uses some fixed number of {c}s, from 0 to {r}. Those groups never overlap, so their counts add up to the answer.'
    if s.index == 1:
        if r == 0: return 'Nothing is left to pay, so the only option is to take none of the remaining coins.'
        ways = f'{got} way' + ('' if got == 1 else 's')
        if r < c: return f'Only {r} is left, too little for a {c}. The later coins cannot pay it either: 0 ways.' if not got else f'Only {r} is left, too little for a {c}. Later coins give {ways}.'
        return f'With {r} left, a {c} can be used up to {r // c} time{"s" if r // c > 1 else ""}, or not at all. Together that gives {ways}.'
    after = f'After {combo518(s)}' if combo518(s) else 'With no earlier coins'
    if r == 0: return f'{after}, nothing is left: taking no {c} is the 1 way.'
    if r < c: return f'{after}, {r} is left. A {c} is too big and no kind remains: 0 ways.'
    return f'{after}, {r} is left. One {c} pays it exactly, and using none does not: 1 way.'


def gap518(s):
    by = {c.id: c for c in s._calls}; c = s._call; coins = s._args['coins']; took = []
    while c.id and c.parent in by and by[c.parent].id:
        par = by[c.parent]
        n = (par.remaining - c.remaining) // coins[par.index]
        took.append(f'{coins[par.index]}s: {n}')
        c = par
    return 'Coins counted on the way here. ' + ', '.join(reversed(took)) + '.' if took else 'A count is chosen for each kind on the way down.'


scene(518, 'brute', view=view518b, start='if index==len(coins)', gap=gap518,
      plan=['Pick how many of this coin to use', 'Move on to the next coin kind', 'All kinds decided: 1 way if paid exactly'],
      intro=lambda s: f'Count the different combinations that pay {s.amount}. To avoid counting one twice in another order, decide each coin kind once: how many to use.',
      steps=[step('if index==len(coins)', plan=2, tone=lambda s: 'good' if s.remaining == 0 else 'bad', where=lambda s: s._branch,
                  title=lambda s: f'Paid: {combo518(s)}' if s.remaining == 0 else f'{s.remaining} left over: not a way', say=leaf518_say),
             step('return count', plan=0, tone='info',
                  title=lambda s: f'{s.remaining} from coin {s.coins[s.index]} onward: {s._ret} way' + ('' if s._ret == 1 else 's'),
                  calc=lambda s: ' + '.join(str(x) for x in kids_db(s)) + f' = {s._ret}' if len(kids_db(s)) > 1 else None, say=node_say518)],
      facts=lambda s: [('amount', s.amount, 'alt')],
      outro=lambda s: f'{s._result} combinations. Deeper finished calls are not drawn, and some questions, like "pay 1 using only 5s", were asked twice or more.')


def view518f(s):
    live = s._phase == 'step'
    arcs, mark = [], {}
    if live:
        a = s.total - s.coin
        arcs = [(a, s.total, 'info', f'+{s.coin}')]
        mark = {s.total: 'active', a: 'info'}
    if s._phase == 'end': mark = {s.amount: 'good'}
    ci = s.coins.index(s.coin) if live else None
    return [array('Ways to pay each amount', s.dp, arcs=arcs, mark=mark),
            chips('Coins (green: already allowed)', s.coins, mark={**{i: 'good' for i in range(ci or 0)}, ci: 'active'} if live else
                  {i: 'good' for i in range(len(s.coins))} if s._phase == 'end' else {})]


def say518f(s):
    c, t = s.coin, s.total; new = s.dp[t - c]; had = s.dp[t] - new
    if c == s.coins[0]:
        if t == c: return f'Only {c}s are allowed so far. Paying {t} means one {c} on top of the single way to pay 0.'
        return f'Still only {c}s: put one more on the way to pay {t - c}.'
    if t == c: return f'A single {c} pays {t}: that is new, next to the {had} way{"s" if had != 1 else ""} without it.'
    if t == s.amount and c == s.coins[-1]: return f'Last update: {had} ways without {c}, plus {new} that end by adding a {c}.'
    return f'Keep the {had} way{"s" if had != 1 else ""} without a {c}. Add {new}: each way to pay {t - c}, plus one {c}.'


scene(518, 'fast', view=view518f, start='for coin',
      plan=['One way to pay 0: use nothing', 'Allow one coin kind at a time', 'Add the ways for amount minus coin'],
      intro='Let coin kinds in one at a time. Because a whole kind is finished before the next, 1 + 2 and 2 + 1 can never both be counted.',
      steps=[step('dp[total]+=dp[total-coin]', plan=2, tone='good', title=lambda s: f'Coin {s.coin}, amount {s.total}: {s.dp[s.total]} way' + ('' if s.dp[s.total] == 1 else 's'),
                  calc=lambda s: f'{s.dp[s.total] - s.dp[s.total - s.coin]} + {s.dp[s.total - s.coin]} = {s.dp[s.total]}', say=say518f)],
      facts=lambda s: [('amount', s.amount, 'alt')],
      outro=lambda s: f'{s._result} ways to pay {s.amount}. Each coin updated each amount once, using one array.')


# ---------------------------------------------------------------- 45 Jump Game II
example(45, {'nums': [2, 3, 1, 1, 2, 1, 4]}, 3)


def pos45(s): return s._call.index


def first45(s):
    return not any(c.done and c.args == s._call.args and c.id != s._call.id for c in s._calls)


def view45b(s):
    nums = s._args['nums']; live = s._phase == 'step'
    i = pos45(s) if live else None
    mark = {}
    if live:
        for j in range(i + 1, min(i + nums[i], len(nums) - 1) + 1): mark[j] = 'info'
        mark[i] = 'active'
    return [array('Longest jump allowed from each position', nums, ptr=[('here', i, 'active'), ('goal', len(nums) - 1, 'good')], mark=mark),
            focus_db('Position → fewest jumps to the end (two levels down)', s, lambda c: str(c.index if c else 0),
                     lambda p, c: f'+{c.index - p.index}')]


def say45b(s):
    nums = s._args['nums']; i = pos45(s); n = len(nums)
    if i >= n - 1: return 'Standing on the last position needs no more jumps. All counts are built from this.'
    got = kids_db(s); best = min(got)
    hi = i + nums[i]
    if nums[i] == 1: return f'From position {i} only one move exists, to {i + 1}. So it needs one jump more than {i + 1} does.'
    if i == 0: return f'From the start, landing on position 1 leaves {got[0]} jumps, landing on 2 leaves {got[1]}. Take position 1.'
    land = i + 1 + got.index(best)
    return f'Positions {i + 1} to {i + len(got)} are reachable. Landing on {land} is best: {best} more.'


scene(45, 'brute', view=view45b, start='if index>=len(nums)-1',
      plan=['At the end: 0 jumps', 'Try every jump length from here', 'Keep the fewest, plus one'],
      intro='Reach the last position in as few jumps as possible. Each number is the longest jump allowed there. The direct way: try every length from every position. Answers come back from the last position first.',
      steps=[step('if index>=len(nums)-1', plan=0, tone='good', where=lambda s: s._branch and first45(s), title=lambda s: f'Position {s.index} is the end: 0', say=say45b),
             step('return min(', plan=2, tone='info', where=first45, title=lambda s: f'Position {pos45(s)} needs {s._ret}',
                  calc=lambda s: '1 + min(' + ', '.join(str(x - 0) for x in kids_db(s)) + f') = {s._ret}', say=say45b)],
      facts=lambda s: [('step', 'hidden', 'info')],
      outro=lambda s: f'{s._result} jumps. But a position was solved again each time it was reached.')


def landing45(nums):
    """Positions of one shortest route: always land where the next jump reaches farthest."""
    out = [0]
    while out[-1] < len(nums) - 1:
        i = out[-1]
        out.append(len(nums) - 1 if i + nums[i] >= len(nums) - 1 else max(range(i + 1, i + nums[i] + 1), key=lambda j: j + nums[j]))
    return out


def view45f(s):
    nums = s._args['nums']; live = s._phase == 'step'
    i = s.index if live else None
    far = s.farthest if s._phase != 'start' and s.farthest is not None else None
    end = s.end if s._phase != 'start' and s.end is not None else 0
    mark = {}
    window = None
    if live:
        mark[i] = 'active'
        window = (i, end) if end >= i else None
    if s._phase == 'end': mark = {q: 'good' for q in landing45(nums)}
    return [array('Longest jump allowed from each position', nums, mark=mark, window=window,
                  ptr=[('here', i, 'active'), ('edge', end if live else None, 'info'), ('farthest', far if live else None, 'good')])]


def far_say45(s):
    i = s.index; v = s._args['nums'][i]; reach = i + v
    old = s._prev.farthest if s._prev.farthest is not None else 0
    if i == 0: return f'From position 0 a jump can reach up to {reach}. Record that as the farthest point seen.'
    if reach > old: return f'Position {i} can reach {reach}, beyond {old}. So the next jump, launched from somewhere in this stretch, can get to {reach}.'
    if reach == old: return f'Position {i} reaches {reach}, which only ties the farthest point. Nothing changes.'
    return f'Position {i} reaches only {reach}, short of {old}. It would not be a better launch point.'


def jump_say45(s):
    if s.jumps == 1: return f'The start is the whole first stretch, so one jump must be taken. It covers everything up to {s.end}.'
    if s.end >= len(s._args['nums']) - 1: return f'The stretch reachable with {s.jumps - 1} jumps is used up. One more reaches {s.end}, which includes the last position.'
    return f'Position {s.index} is the edge of what {s.jumps - 1} jump{"s" if s.jumps > 2 else ""} can reach. Going on needs another, which stretches to {s.end}.'


scene(45, 'fast', view=view45f, start='for index',
      plan=['Scan the stretch the current jumps reach', 'Track the farthest point any of it reaches', 'At the edge, count a jump and extend'],
      intro='Think in stretches: what 1 jump reaches, then 2, and so on. "end" is where the current stretch stops. While scanning it, note how far the next can go.',
      steps=[step('farthest=max', plan=1, tone='info', title=lambda s: f'At {s.index}: farthest reach is {s.farthest}',
                  calc=lambda s: f'max(before, {s.index} + {s._args["nums"][s.index]}) = {s.farthest}', say=far_say45),
             step('end=farthest', plan=2, tone='good', title=lambda s: f'Jump {s.jumps}: reach up to {s.end}', say=jump_say45)],
      outro=lambda s: f'{s._result} jumps, found in one pass. Green shows one such route: positions {" → ".join(map(str, landing45(s._args["nums"])))}. The pass itself only tracked how far each jump count reaches.')


# ---------------------------------------------------------------- 134 Gas Station
example(134, {'gas': [5, 1, 2, 3, 4], 'cost': [4, 4, 1, 5, 1]}, 4)


def ring134(s, marks=None, edges=None):
    g, c = s._args['gas'], s._args['cost']; n = len(g)
    links = [(i, (i + 1) % n, f'−{c[i]}') for i in range(n)]
    return graph('Stations on a one-way loop (+ gas there, − fuel for the next road)', range(n), links, directed=True,
                 sub={i: f'+{g[i]}' for i in range(n)}, mark=marks or {}, edge_mark=edges or {}, height=290)


def view134b(s):
    n = len(s._args['gas'])
    if s._phase == 'end': return [ring134(s, {s._result: 'good'}, {(i, (i + 1) % n): 'good' for i in range(n)})]
    if s._phase != 'step': return [ring134(s)]
    i = s.index; nxt = (i + 1) % n
    edges = {((s.start + k) % n, (s.start + k + 1) % n): 'good' for k in range(s.offset)}
    edges[i, nxt] = 'bad' if s.tank < 0 else 'good'
    marks = {s.start: 'info', nxt: 'bad' if s.tank < 0 else 'active'}
    return [ring134(s, marks, edges)]


def leg134(s):
    g, c = s._args['gas'][s.index], s._args['cost'][s.index]; n = len(s._args['gas']); nxt = (s.index + 1) % n
    before = s.tank - g + c
    if s.tank < 0:
        if s.offset == 0: return f'Station {s.index} gives {g} but its road needs {c}. This start cannot even take the first road.'
        return f'Leaving station {s.index} there is {before} + {g} = {before + g} in the tank, short of the {c} needed. Start {s.start} fails.'
    if s.offset == n - 1: return f'Back at station {s.start} with {s.tank} to spare: the whole loop is done.'
    if s.offset == 0: return f'Try starting at station {s.start} with an empty tank: take {g}, spend {c}, and reach station {nxt}.'
    return f'Add {g}, spend {c}. The tank never dropped below zero, so drive on to station {nxt}.'


scene(134, 'brute', view=view134b,
      plan=['Choose a starting station', 'Drive road by road, tracking the tank', 'Tank below zero: this start fails'],
      intro='Which station allows a full loop starting with an empty tank? The direct way: try each start and simply drive until the loop closes or the fuel runs out.',
      steps=[step('if tank<0', plan=lambda s: 2 if s.tank < 0 else 1 if s.offset else 0, tone=lambda s: 'bad' if s.tank < 0 else 'good',
                  title=lambda s: f'Start {s.start}: stuck after station {s.index}' if s.tank < 0 else f'Start {s.start}: reach station {(s.index + 1) % len(s.gas)}',
                  calc=lambda s: f'{s.tank - s.gas[s.index] + s.cost[s.index]} + {s.gas[s.index]} − {s.cost[s.index]} = {fmt(s.tank)}', say=leg134)],
      facts=lambda s: [('n', 'hidden', 'info')],
      outro=lambda s: f'Station {s._result} works. Each failed start was thrown away whole, and roads already driven were driven again from the next start.')


def view134f(s):
    g, c = s._args['gas'], s._args['cost']; n = len(g)
    nets = [a - b for a, b in zip(g, c)]
    live = s._phase == 'step'
    seen = n if s._phase == 'end' else (s.index + 1 if live else 0)
    tank, run = {}, 0
    for i, v in enumerate(nets):
        run += v; tank[i] = run
        if run < 0: run = 0
    mark = {}
    if live:
        mark = {i: 'dim' for i in range(s.start if s._sub != 'restart' else s.index + 1)}
        mark[s.index] = 'bad' if s._sub == 'restart' else 'active'
    if s._phase == 'end': mark = {s._result: 'good'}
    start = s._result if s._phase == 'end' else (s.start if live else 0 if s._phase == 'start' else None)
    return [array('Gain at each station: gas there − fuel for the next road', [('+' if v >= 0 else '') + fmt(v) for v in nets],
                  ptr=[('start', start if start is not None and start < n else None, 'good'), ('here', s.index if live else None, 'active')], mark=mark, ends=True),
            array('Tank since the current start, after each station', [tank[i] if i < seen and i in tank else None for i in range(n)],
                  mark={i: 'bad' if v < 0 else 'info' for i, v in tank.items() if i < seen})]


def net134(s): return s.gas[s.index] - s.cost[s.index]


def drive134(s):
    n = len(s.gas); v = net134(s)
    if s.index == 0: return f'Station 0 gains {v}. Start there for now. The total over all stations is also being added up.'
    if s.tank == v and s.start == s.index: return f'A fresh tank at station {s.index} gains {v}. It is the new candidate start.'
    if s.index == n - 1: return f'The list ends with {s.tank} in the tank from start {s.start}.'
    return f'{"A gain" if v > 0 else "A loss"} of {abs(v)} leaves {s.tank}: still not empty, so start {s.start} stays a candidate.'


def dry134(s):
    """Tank value at the moment this candidate ran dry."""
    run = 0
    for i in range(s.index + 1):
        run += s._args['gas'][i] - s._args['cost'][i]
        if i < s.index and run < 0: run = 0
    return run


def restart_say134(s):
    old = before_start134(s)
    if old == s.index: return f'Station {s.index} cannot even pay for its own road, so the next candidate is {s.index + 1}.'
    if old + 1 == s.index:
        if old == 0: return f'Start {old} runs dry here. Station {s.index} need not be tried: starting there only throws away the fuel carried in. Jump to {s.index + 1}.'
        return f'Again the station after {old} is where it runs dry, so no start up to {s.index} works. Only {s.index + 1} is left to hope for.'
    return f'Start {old} runs dry here. Any start from {old + 1} to {s.index} would arrive with less help, so all of them fail too. Jump to {s.index + 1}.'


def before_start134(s):
    """The candidate that has just failed."""
    nets = [a - b for a, b in zip(s._args['gas'], s._args['cost'])]
    start = tank = 0
    for i in range(s.index + 1):
        tank += nets[i]
        if tank < 0:
            if i == s.index: return start
            start, tank = i + 1, 0
    return start


scene(134, 'fast', view=view134f, start='for index',
      plan=['Add each station\'s gain to the tank', 'Tank below zero: restart after this station', 'Enough gas in total? The candidate works'],
      intro='Failed starts teach something. If start A first runs dry at station B, no station between them can succeed either. So one pass can skip them all.',
      steps=[step('tank+=net', plan=0, tone='info', where=lambda s: s.tank >= 0, expand=lambda s: ['go'], title=lambda s: f'Station {s.index}: tank {s.tank}',
                  calc=lambda s: f'{s.tank - net134(s)} {"+" if net134(s) >= 0 else "−"} {abs(net134(s))} = {s.tank}', say=drive134),
             step('tank=0', plan=1, tone='bad', where=lambda s: s.index is not None, expand=lambda s: ['restart'], title=lambda s: f'Dry: the next candidate is station {s.index + 1}',
                  calc=lambda s: f'tank fell to {fmt(dry134(s))}, below 0', say=restart_say134)],
      outro=lambda s: f'The total gain is 0 or more, so a full loop exists, and station {s._result} is the only candidate left. One pass instead of trying every start.')


# ---------------------------------------------------------------- 678 Valid Parenthesis String
example(678, {'s': '(*)*)'}, True)


def choice678(p, c, text):
    if text[p.index] != '*': return text[p.index]
    return {1: '(', -1: ')', 0: 'skip'}[c.balance - p.balance]


def tree678(s):
    calls = [c for c in s._calls if c.id]
    text = s._args['s']
    title = f'Reading "{text}": box = brackets open, edge = character'
    if not calls: return nary(title, [(0, None, '0 open', 'info')])
    by = {c.id: c for c in s._calls}
    cur = s._call.id if s._call else None
    path, c = set(), s._call
    while c is not None: path.add(c.id); c = by.get(c.parent)
    out = []
    for c in calls:
        done = c.done or (c.id == cur and s._phase == 'step' and s._ret is not None)
        ret = c.ret if c.done else s._ret
        label = fmt(c.balance) + ((' ✓' if ret else ' ✗') if done else '')
        tok = 'active' if c.id == cur else 'good' if done and ret else 'info' if c.id in path else 'dim'
        out.append((c.id, c.parent if c.parent in by and c.parent else None, label, tok, choice678(by[c.parent], c, text) if c.parent else ''))
    return nary(title, out)


def view678b(s):
    return [tree678(s)]


def read678(s):
    """The reading that led to the current call."""
    by = {c.id: c for c in s._calls}; c = s._call; out = []
    while c.parent:
        p = by[c.parent]; t = choice678(p, c, s._args['s'])
        out.append('' if t == 'skip' else t); c = p
    return ''.join(reversed(out))


def stars678(s):
    """Meanings chosen for the stars on the way to this call."""
    by = {c.id: c for c in s._calls}; c = s._call; out = []
    while c.parent:
        p = by[c.parent]; t = choice678(p, c, s._args['s'])
        if s._args['s'][p.index] == '*': out.append({'(': '"("', ')': '")"', 'skip': 'nothing'}[t])
        c = p
    out.reverse()
    return ('the * read as ' if len(out) == 1 else 'the stars read as ') + ', then '.join(out) if out else 'no stars used yet'


def leaf678(s):
    n = len(s._args['s']); b = s._call.balance
    stars = stars678(s)
    if b < 0: return f'With {stars}, the text so far is "{read678(s)}". Its last ")" has no partner, and nothing later can repair that.'
    if b == 0: return f'The whole string is used and every bracket is closed. The reading "{read678(s)}" is valid.'
    return f'The string ended with {b} still open in "{read678(s)}", so this reading fails.'


def node678(s):
    ch = s.s[s._call.index]; b = s._call.balance
    if s._ret:
        if s._call.index == 0: return 'One full reading succeeded, so the answer is True. Readings not yet tried no longer matter.'
        if ch == '*': return 'One meaning of this * led to success, so there is no need to try the rest.'
        return f'The forced "{ch}" led to success, so this position succeeds too.'
    if ch == '*': return f'All three meanings of this * fail with {b} open. The choice made earlier must change.'
    return f'"{ch}" leaves no choice, and it failed, so go back to the last * above.'


def calc678(s): return f'open = {fmt(s._call.balance)}'


scene(678, 'brute', view=view678b, start='if balance<0', condense=(16, 6),
      plan=['Fixed brackets change the open count', 'A *: try ), nothing, then (', 'Never below zero; end at exactly zero'],
      intro='Each * may be "(", ")" or nothing. The direct way: try every meaning, keeping count of brackets still open, and back up when a reading breaks. Each step shown is a place where a reading ends.',
      steps=[step('if balance<0', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: 'A ")" with nothing to close', say=leaf678),
             step('if index==len(s)', plan=2, tone=lambda s: 'good' if s._call.balance == 0 else 'bad', where=lambda s: s._branch,
                  title=lambda s: 'End reached, all closed' if s._call.balance == 0 else f'End reached, {s._call.balance} left open', say=leaf678),
             step('return any(', where=lambda s: s._ret or s.s[s._call.index] == '*', plan=lambda s: 1 if s.s[s._call.index] == '*' else 0, tone=lambda s: 'good' if s._ret else 'bad',
                  title=lambda s: f'Position {s._call.index} with {s._call.balance} open: ' + ('works' if s._ret else 'fails'), say=node678)],
      facts=lambda s: [('choices', 'hidden', 'info')],
      outro=lambda s: f'A valid reading exists, so the answer is {s._result}. With many stars the number of readings triples with each one.')


def view678f(s):
    text = s._args['s']; live = s._phase == 'step'
    i = s.index if live else None
    lo, hi = (s.low, s.high) if s.low is not None and s._phase != 'start' else (0, 0)
    return [array('The string', list(text), ptr=[('now', i, 'active')], mark={j: 'done' for j in range(i if i is not None else (len(text) if s._phase == 'end' else 0))}),
            numline('Open counts that some reading can have right now', 0, 4, ptr=[('low', lo, 'good'), ('high', hi, 'active')], window=(lo, hi))]


def say678f(s):
    c = s.char; lo, hi = s.low, s.high
    plo = (s._prev.low if s._prev.low is not None and s.index else 0); phi = (s._prev.high if s._prev.high is not None and s.index else 0)
    clamped = plo == 0 and c != '('
    if c == '(':
        return 'An "(" opens one bracket in every reading, so both ends of the range go up.' if s.index == 0 else f'Another "(" lifts every reading: now {lo} to {hi} open.'
    if c == ')':
        if s.index == len(s.s) - 1: return f'The last ")" closes one more everywhere. The range is now {lo} to {hi}, and it still reaches 0.'
        if clamped and ')' in s.s[:s.index]: return f'The same again: counts drop by one and the reading already at 0 falls away, leaving {lo} to {hi}.'
        if clamped: return f'A ")" lowers every count. A reading already at 0 would go negative, so it is dropped: the fewest stays 0, the most falls to {hi}.'
        return f'A ")" closes one in every reading: {plo} to {phi} becomes {lo} to {hi}.'
    if clamped: return f'This * spreads the range both ways. Going below 0 is illegal, so the low end is held at 0 and the range is {lo} to {hi}.'
    return f'A * could close, do nothing or open, so the range widens at both ends: {lo} to {hi}.'


scene(678, 'fast', view=view678f, start='for index',
      plan=['Track the fewest and most open brackets', '"(" raises both, ")" lowers both, * widens', 'Most below zero means fail', 'At the end, fewest must be zero'],
      intro='Rather than follow readings one by one, keep the whole set of possible open counts. It is always an unbroken range, so two numbers describe it.',
      steps=[step('low=max(0,low)', plan=1, tone='info', title=lambda s: f'Read "{s.char}": open count is {s.low} to {s.high}' if s.low != s.high else f'Read "{s.char}": open count is {s.low}',
                  calc=lambda s: f'low {s.low}, high {s.high}', say=say678f)],
      outro=lambda s: f'The most never went below 0 and the fewest ends at 0, so some reading closes everything: {s._result}. One pass, two numbers.')


# ---------------------------------------------------------------- 763 Partition Labels


def parts763(s, cuts):
    out, a = [], 0
    for size in cuts or []:
        out.append((a, a + size - 1)); a += size
    return out


def view763b(s):
    live = s._phase == 'step'
    mark = {}
    for k, (a, b) in enumerate(parts763(s, s.answer if s._phase != 'start' else [])):
        for i in range(a, b + 1): mark[i] = 'good' if k % 2 == 0 else 'alt'
    text = s._args['s']
    i = s.index if live and s._sub == 'grow' else None
    last = text.rfind(text[i]) if i is not None else None
    if i is not None: mark[i] = 'active'
    window = (s.start, s.end) if live and s._sub != 'cut' else None
    return [array('The string (shaded: the part being built)', list(text), window=window, mark=mark, small=True,
                  ptr=[('start', s.start if window else None, 'info'), ('check', i, 'active'), ('end', s.end if window else None, 'good')],
                  arcs=[(i, last, 'active', 'last copy')] if i is not None and last != i else []),
            chips('Part lengths', s.answer if s._phase != 'start' else [], empty='none yet')]


def open_say763(s):
    c = s.s[s.start]
    if s.start == 0: return f'A part that holds one "{c}" must hold them all. Search the whole string for its last copy: position {s.end}.'
    if s.end == s.start: return f'"{c}" never appears again, but it still has to be checked as its own part.'
    return f'A new part starts at position {s.start}. Find the last "{c}": position {s.end}.'


def grow_say763(s):
    i = s.index; c = s.s[i]; last = s.s.rfind(c); old = s._prev.end
    if last > old: return f'"{c}" appears again at position {last}, beyond {old}. The part has to stretch to {last}.'
    if last == i: return f'This is the final "{c}", and it is inside the part. Nothing changes.'
    return f'The last "{c}" is at position {last}, still inside the part.'


scene(763, 'brute', view=view763b, start='while start<len(s)',
      plan=['Start a part, find its first letter\'s last copy', 'Each letter inside may push the end further', 'Reached the end: cut the part'],
      intro='Cut the string into as many parts as possible so that no letter appears in two parts. The direct way: whenever a letter joins, search for its last copy.',
      steps=[step('end=s.rfind(s[start])', plan=0, tone='move', expand=lambda s: ['open'], title=lambda s: f'Part from {s.start} must reach {s.end}', say=open_say763),
             step('end=max(end,s.rfind', plan=1, tone=lambda s: 'move' if s.s.rfind(s.s[s.index]) > s._prev.end else 'info', expand=lambda s: ['grow'],
                  title=lambda s: f'Check "{s.s[s.index]}" at position {s.index}',
                  calc=lambda s: f'end = max({s._prev.end}, {s.s.rfind(s.s[s.index])}) = {s.end}', say=grow_say763),
             step('answer.append', plan=2, tone='good', expand=lambda s: ['cut'], title=lambda s: f'Cut: "{s.s[s.start:s.end + 1]}" is a part',
                  calc=lambda s: f'length {s.end - s.start + 1}',
                  say=lambda s: f'Every letter up to position {s.end} has its last copy inside, so cutting here is safe.' + (' Cutting as early as allowed gives the most parts.' if s.start == 0 else ''))],
      facts=lambda s: [('answer', count_db(s.answer), 'good')],
      outro=lambda s: f'Parts of lengths {", ".join(map(str, s._result))}. Each letter triggered a fresh search of the string for its last copy, even repeated letters.')


def view763f(s):
    text = s._args['s']; live = s._phase == 'step'
    i = s.index if live else None
    mark = {}
    for k, (a, b) in enumerate(parts763(s, s.answer)):
        for j in range(a, b + 1): mark[j] = 'good' if k % 2 == 0 else 'alt'
    if i is not None and s._sub != 'cut': mark[i] = 'active'
    window = (s.start, s.end) if live and s._sub != 'cut' else None
    return [array('The string (shaded: the part being built)', list(text), window=window, mark=mark, small=True,
                  ptr=[('start', s.start if window else None, 'info'), ('now', i, 'active'), ('end', s.end if window else None, 'good')]),
            mapping('Letter → position of its last copy', s.last, side=False, mark={text[i]: 'active'} if i is not None else {}),
            chips('Part lengths', s.answer, empty='none yet')]


def read_say763(s):
    i = s.index; c = s.char; last = s.last[c]; old = s._prev.end if s._prev.end is not None and i else 0
    if i == s.start: return f'"{c}" opens a part. Its last copy is at {last}, so the part runs at least that far.'
    if last > old: return f'"{c}" lives until {last}, past {old}. Stretch the end.'
    if i == s.end: return f'Position {i} is the end itself, and "{c}" reaches no farther.'
    return f'"{c}" ends at {last}, within the current end {s.end}.'


scene(763, 'fast', view=view763f, start='for index',
      plan=['Note where each letter appears last', 'Stretch the end to cover each letter', 'Position meets the end: cut'],
      intro='One first pass records the last position of every letter. After that no searching is needed: each letter says at once how far its part must reach.',
      steps=[step('end=max', plan=1, tone=lambda s: 'move' if s.index and s.index != s.start and s.end > s._prev.end else 'info', expand=lambda s: ['read'],
                  title=lambda s: f'"{s.char}" at {s.index}: end is {s.end}', say=read_say763),
             step('answer.append', plan=2, tone='good', expand=lambda s: ['cut'], title=lambda s: f'Cut after position {s.index}',
                  calc=lambda s: f'{s.index} − {s.start} + 1 = {s.answer[-1]}',
                  say=lambda s: f'The scan has caught up with the end, so no letter seen in this part appears later. Its length is {s.answer[-1]}.' if len(s.answer) == 1 else
                      f'Position {s.index} is the end again: part number {len(s.answer)} is closed, {s.answer[-1]} letters long.')],
      facts=lambda s: [('answer', count_db(s.answer), 'good'), ('char', 'hidden', 'info')],
      outro=lambda s: f'Parts of lengths {", ".join(map(str, s._result))}. Two passes over the string and no repeated searching.')


# ---------------------------------------------------------------- 1268 Search Suggestions System
example(1268, {'products': ['mouse', 'mud', 'mobile', 'moose', 'monitor', 'money', 'mousepad'], 'searchWord': 'mous'},
        [['mobile', 'money', 'monitor'], ['mobile', 'money', 'monitor'], ['mouse', 'mousepad'], ['mouse', 'mousepad']])


def results1268(s, count):
    word = s._args['searchWord']
    got = (s.answer or [])[:count]
    return table('Suggestions after each letter', ['typed', 'up to three products'], [[word[:k + 1], ', '.join(got[k])] for k in range(len(got))])


def view1268b(s):
    live = s._phase == 'step'
    word = s._args['searchWord']
    n = s.length if live else 0
    items = s._args['products']
    mark = {}
    if live:
        keep = sorted(p for p in items if p.startswith(word[:n]))[:3]
        mark = {i: ('good' if p in keep and s._sub == 'top' else 'info' if p.startswith(word[:n]) else 'dim') for i, p in enumerate(items)}
    return [chips('Products, unsorted (faded: wrong start)', items, mark=mark), results1268(s, len(s.answer or []))]


def match_say1268(s):
    n = s.length; pre = s.prefix; total = len(s._args['products']); m = len(s.matches)
    if n == 1: return f'Test all {total} products against "{pre}". All {m} start with it. They must then be sorted to find the first three.'
    before = [p for p in s._args['products'] if p.startswith(pre[:-1])]
    old = len(before); gone = [p for p in before if not p.startswith(pre)]
    if m == old: return f'All {total} are tested again for "{pre}", and the same {m} match and get sorted again.'
    if old == total: return f'All {total} are tested from the start again. Only "{gone[0]}" drops out this time.'
    return f'All {total} are tested, though only the {old} earlier matches could still qualify. {len(gone)} of those drop out.'


scene(1268, 'brute', view=view1268b,
      plan=['Take the next prefix', 'Collect every product that starts with it', 'Sort them and keep three'],
      intro='After each typed letter, suggest the three alphabetically smallest products that start with the text. The direct way: filter and sort every time.',
      steps=[step('matches=sorted', plan=1, tone='info', expand=lambda s: ['match'], title=lambda s: f'"{s.prefix}": {len(s.matches)} products match', say=match_say1268),
             step('answer.append', plan=2, tone='good', expand=lambda s: ['top'], title=lambda s: f'Suggest {", ".join(s.answer[-1])}' if len(', '.join(s.answer[-1])) < 45 else f'Suggest the first {len(s.answer[-1])}',
                  calc=lambda s: f'sorted: {", ".join(s.matches)}',
                  say=lambda s: f'Alphabetical order decides. The first three win; {len(s.matches) - 3} more were sorted only to be thrown away.' if len(s.matches) > 3 else
                      f'Only {len(s.matches)} match "{s.prefix}", so all of them are suggested.')],
      facts=lambda s: [('answer', count_db(s.answer), 'good')],
      outro=lambda s: f'Every one of the {len(s._args["searchWord"])} letters caused a full filter and sort of the product list. Sorting once up front removes that.')


def view1268f(s):
    live = s._phase == 'step'
    word = s._args['searchWord']
    items = s.products if s._phase != 'start' and s.products else sorted(s._args['products'])
    l = s.left if s.left is not None else 0
    r = s.right if s.right is not None else len(items) - 1
    top = set(range(l, min(l + 3, r + 1))) if live and s._sub == 'top' else set()
    mark = {i: ('good' if i in top else 'info' if l <= i <= r else 'dim') for i in range(len(items))}
    if live and s._sub == 'left': mark[l - 1] = 'bad'
    if live and s._sub == 'right': mark[r + 1] = 'bad'
    if s._phase != 'step': mark = {}
    return [chips('Products, sorted once, with positions (faded: outside left to right)', [f'{i} {x}' for i, x in enumerate(items)], mark=mark),
            results1268(s, len(s.answer or []))]


def why1268(s, p):
    i = s.index; pre = s._args['searchWord'][:i + 1]
    if len(p) <= i: return f'"{p}" is too short to start with "{pre}".'
    return f'Letter {i + 1} of "{p}" is "{p[i]}", not "{s.char}".'


def left_say1268(s):
    p = s.products[s.left - 1]
    first = s.left == 1 or s.products[s.left - 2][s.index:s.index + 1] == s.char
    return why1268(s, p) + (' Sorted order keeps the matches together, so anything failing at the left edge is out for good.' if first else ' Drop it too.')


def top_say1268(s):
    width = s.right - s.left + 1; pre = s._args['searchWord'][:s.index + 1]
    if s.index == 0: return f'Every product still in the range starts with "{pre}". Being sorted, the first three of the range are the answer.'
    if width > 3: return f'No edge failed, so the range stands. Its first three answer "{pre}" with no new sorting.'
    if s.index == len(s._args['searchWord']) - 1: return f'Both ends also match "{pre}", so everything between does too. The same two are suggested again.'
    return f'Only {width} remain in the range, and both are suggested.' if width == 2 else f'{width} remain, and all are suggested.'


scene(1268, 'fast', view=view1268f, start='for index',
      plan=['Sort the products once', 'Shrink the range from both ends', 'Take the first three in the range'],
      intro='In sorted order, all products sharing a prefix sit side by side. So keep just the two ends of that block and tighten them as each letter arrives.',
      steps=[step('left+=1', plan=1, tone='move', expand=lambda s: ['left'], title=lambda s: f'Left end drops "{s.products[s.left - 1]}"', say=left_say1268),
             step('right-=1', plan=1, tone='move', expand=lambda s: ['right'], title=lambda s: f'Right end drops "{s.products[s.right + 1]}"',
                  say=lambda s: why1268(s, s.products[s.right + 1]) + ' It sorts after the block of matches, so the right end moves in.'),
             step('answer.append', plan=2, tone='good', expand=lambda s: ['top'], title=lambda s: f'"{s._args["searchWord"][:s.index + 1]}": take {len(s.answer[-1])}',
                  say=top_say1268)],
      facts=lambda s: [('answer', count_db(s.answer), 'good')],
      outro=lambda s: 'The range only ever narrowed. The list was sorted once, and no product that had dropped out was looked at again.')


# ---------------------------------------------------------------- 402 Remove K Digits
example(402, {'num': '4310219', 'k': 3}, '219')


def view402b(s):
    num = s._args['num']; live = s._phase == 'step'
    kept = set(s.indices or []) if live else set()
    if s._phase == 'end':
        from itertools import combinations
        kept = set(min(combinations(range(len(num)), len(num) - s._args['k']), key=lambda q: ''.join(num[i] for i in q)))
    mark = {i: 'good' if i in kept else 'dim' for i in range(len(num))} if kept else {}
    return [array('Digits (green: kept, faded: removed)', list(num), mark=mark),
            array('Smallest result so far', list(s._result) if s._phase == 'end' else list(s.best) if s.best and s._phase != 'start' else [''] * (len(num) - s._args['k']),
                  mark={i: 'good' for i in range(len(num) - s._args['k'])} if live else {}, index=False)]


def differs402(a, b): return next((i for i in range(len(a)) if a[i] != b[i]), None)


def better_say402(s):
    c = s.candidate
    spots = ', '.join(map(str, s.indices))
    if not s._branch:
        i = differs402(c, s.best)
        if i is None: return f'Keeping positions {spots} spells {c} too: the same as the best, so nothing changes.'
        return f'Positions {spots} give {c}. At digit {i + 1}, {c[i]} is above {s.best[i]}, so {s.best} stays.'
    old = s._prev.best if s._phase == 'step' else None
    if not old: return f'The first choice keeps the first {len(c)} digits. It is the one to beat.'
    i = differs402(c, old)
    if c[0] == '0' and old[0] != '0': return 'A 0 can now lead. It beats every other start; leading zeros are stripped at the very end.'
    where = 'the first digit' if i == 0 else f'digit {i + 1}'
    return f'Same length, so compare left to right. {c} wins at {where}: {c[i]} is below {old[i]}.'


scene(402, 'brute', view=view402b,
      plan=['Choose which digits to keep, in order', 'Keep the smallest result', 'Strip leading zeros'],
      intro=lambda s: f'Remove exactly {s._args["k"]} digits to make the smallest number. The direct way: build every possible choice of kept digits and compare them all.',
      steps=[step('if best is None', plan=1, tone=lambda s: 'good' if s._branch else 'bad', title=lambda s: f'New smallest: {s.best}' if s._branch else f'{s.candidate} is not smaller',
                  calc=lambda s: (f'{s.candidate} < {s._prev.best}' if s._prev.best else None) if s._branch else f'{s.candidate} ≥ {s.best}', say=better_say402)],
      facts=lambda s: [('k', s.k, 'alt'), ('indices', 'hidden', 'info')],
      outro=lambda s: f'"{s.best}" becomes "{s._result}" once the zero is stripped. All 35 choices were built to find it, and longer numbers have vastly more.')


def view402f(s):
    num = s._args['num']; live = s._phase == 'step'
    i = s.index if s._phase == 'step' and s._sub != 'strip' else None
    st_ = s.stack if s._phase != 'start' and s.stack else []
    mark = {j: 'done' for j in range(i or 0)}
    if i is not None: mark[i] = 'active'
    result = []
    if s._phase == 'end': result = list(s._result)
    return [array('Digits of the number', list(num), ptr=[('now', i, 'active')], mark=mark if s._phase != 'end' else {}),
            array('Kept digits (a stack, newest on the right)', list(st_), ptr=[('top', len(st_) - 1 if st_ and s._phase != 'end' else None, 'info')],
                  mark={0: 'bad'} if live and s._sub == 'strip' else {}, index=False),
            array('Answer, read at the end', result, index=False, mark={j: 'good' for j in range(len(result))})]


def pop_say402(s):
    old = s._prev.stack[-1]; c = s.char
    if s._prev.k == s._args['k']: return f'{c} is smaller than the {old} before it. Deleting {old} lets {c} move into a more important place, which makes the number smaller.'
    if s.k == 0: return f'The new {c} is smaller than the {old} on top, so {old} goes. That was the last removal allowed.'
    return f'Again a smaller digit arrives: {c} should stand where {old} is, so {old} is deleted.'


def push_say402(s):
    c = s.char; st_ = s.stack
    if len(st_) == 1: return f'Nothing is left in front of {c}, so keep it for now.' if s.index else f'The first digit, {c}, is kept until something smaller shows up.'
    below = st_[-2]
    if not s.k and below > c: return f'{below} is bigger than {c}, but no removals remain, so {c} is simply added.'
    if not s.k: return f'No removals remain: {c} is added as it is.'
    return f'{below} is not bigger than {c}, so removing it would not help. Keep {c}.'


scene(402, 'fast', view=view402f, start='for index',
      plan=['Read digits left to right', 'Drop bigger digits standing before a smaller one', 'Keep the digit; trim and strip at the end'],
      intro=lambda s: f'Early digits matter most. When a smaller digit arrives, a bigger one just before it should be deleted, as long as some of the {s._args["k"]} removals remain.',
      steps=[step('k-=1', plan=1, tone='bad', title=lambda s: f'Remove {s._prev.stack[-1]}: {s.char} is smaller', calc=lambda s: f'{s._prev.stack[-1]} > {s.char}, removals left: {s.k}', say=pop_say402),
             step('stack.append', plan=2, tone='move', title=lambda s: f'Keep {s.char}', say=push_say402),
             step('return "".join(stack)', before=True, plan=2, tone='info', expand=lambda s: ['strip'], title='Strip the leading zero',
                  calc=lambda s: f'"{"".join(s.stack)}" → "{"".join(s.stack).lstrip("0") or "0"}"',
                  say='All removals are used, so nothing is cut from the end. A number is not written with a leading 0, so drop it.')],
      facts=lambda s: [('k', s._args['k'] if s.k is None else s.k, 'alt')],
      outro=lambda s: f'The answer is "{s._result}". Each digit was pushed once and popped at most once, so one pass is enough.')


# ---------------------------------------------------------------- 907 Sum of Subarray Minimums
example(907, {'arr': [3, 1, 4, 2, 2]}, 25)


def view907b(s):
    live = s._phase == 'step'
    mark, window = {}, None
    if live:
        window = (s.left, s.right)
        mark[s.arr.index(s.minimum, s.left)] = 'good'
    return [array('Numbers (shaded: this block, green: its smallest)', s.arr, window=window, mark=mark,
                  ptr=[('left', s.left if live else None, 'info'), ('right', s.right if live else None, 'active')])]


def say907b(s):
    l, r, m = s.left, s.right, s.minimum; x = s.arr[r]
    if l == r:
        if l == 0: return f'The block holding only {x} has {x} as its smallest value.'
        return f'Now blocks starting at position {l}. Alone, {x} is its own minimum.'
    old = min(s.arr[l:r])
    if x < old: return f'The new value {x} is below {old}, so it takes over as the minimum.'
    if x == old: return f'The new {x} ties the minimum, which stays {m}.'
    if r == len(s.arr) - 1 and l == 0: return f'{x} is larger than {m}, so this block still counts {m}. Every block from position 0 is now done.'
    return f'{x} does not go under {m}, so the longer block adds {m} again.'


scene(907, 'brute', view=view907b,
      plan=['Fix where the block starts', 'Extend it, keeping its smallest value', 'Add that smallest value to the total'],
      intro='Add up the smallest value of every unbroken block of numbers. The direct way: walk through every block and add its minimum.',
      steps=[step('total+=minimum', plan=2, tone='info', title=lambda s: f'Block {s.arr[s.left:s.right + 1]}: add {s.minimum}',
                  calc=lambda s: f'total = {s.total - s.minimum} + {s.minimum} = {s.total}', say=say907b)],
      outro=lambda s: f'The total is {s._result}. All {len(s.arr) * (len(s.arr) + 1) // 2} blocks were visited one by one, although many share the same minimum.')


def view907f(s):
    live = s._phase == 'step'
    a = s._args['arr']; n = len(a)
    pop = live and s._sub == 'pop'
    st_ = s.stack or []
    box = (s.left + 1, s.right - 1, a[s.index], 'good') if pop else None
    ptr = []
    if live:
        if s.right < n: ptr.append(('now', s.right, 'active'))
        if pop: ptr.append(('counted', s.index, 'good'))
        if pop and s.left >= 0: ptr.append(('left', s.left, 'info'))
    return [bars('Numbers (box: blocks where the counted bar is smallest)', a, ptr=ptr, box=box,
                 mark={**{k: 'info' for k in st_}, **({s.index: 'good'} if pop else {})}),
            stack('Positions still waiting (position: value)', st_, show=lambda k: f'{k}: {a[k]}')]


def count907(s): return (s.index - s.left) * (s.right - s.index)


def pop_say907(s):
    a = s.arr; i, l, r = s.index, s.left, s.right; x = a[i]; n = len(a)
    starts, ends = i - l, r - i
    edge = 'the end of the list is reached' if r == n else f'{a[r]} at position {r} is ' + ('equal' if a[r] == x else 'smaller')
    why = f'For {x} at position {i}, {edge} on the right'
    left = 'nothing smaller is on the left' if l < 0 else f'{a[l]} at position {l} bounds the left'
    return f'{why} and {left}. So its blocks have {starts} possible start{"s" if starts > 1 else ""} and {ends} possible end{"s" if ends > 1 else ""}.'


def push_say907(s):
    a = s.arr; i = s.right; x = a[i]
    if len(s.stack) == 1:
        if i == 0: return f'Nothing is waiting. {x} cannot be settled yet, because how far right it stays smallest is unknown.'
        return f'{x} is the smallest value so far, so nothing is left underneath it.'
    below = a[s.stack[-2]]
    return f'{x} is larger than {below}, so {below} still reaches past it. {x} waits on top.'


scene(907, 'fast', view=view907f, start='for right',
      plan=['Keep waiting values rising on a stack', 'A value not larger arrives: settle the top', 'Count its blocks: left choices × right choices'],
      intro='Turn the question round: for each value, in how many blocks is it the smallest? That needs only the nearest smaller value on each side.',
      steps=[step('total+=', plan=lambda s: 2, tone='good', expand=lambda s: ['pop'], title=lambda s: f'{s.arr[s.index]} is the minimum of {count907(s)} block' + ('' if count907(s) == 1 else 's'),
                  calc=lambda s: f'{s.arr[s.index]} × {s.index - s.left} × {s.right - s.index} = {s.arr[s.index] * count907(s)}', say=pop_say907),
             step('if right<n', plan=0, tone='move', where=lambda s: s.right < s.n, title=lambda s: f'{s.arr[s.right]} at position {s.right} waits', say=push_say907)],
      outro=lambda s: f'The total is {s._result}. Ties are counted on one side only, so no block is counted twice. Each position was pushed and popped once.')


# ---------------------------------------------------------------- 1143 Longest Common Subsequence
def rest(text, k): return text[k:] or '∅'


def box1143(a, b): return lambda c: f'{rest(a, c.i)} | {rest(b, c.j)}' if c else f'{a} | {b}'


def view1143b(s):
    a, b = s._args['text1'], s._args['text2']
    def edge(p, c):
        if c.i > p.i and c.j > p.j: return f'keep {a[p.i]}'
        return f'drop {a[p.i]}' if c.i > p.i else f'drop {b[p.j]}'
    return [focus_db('Letters left in each string → longest match', s, box1143(a, b), edge)]


def base_say1143(s):
    a, b = s.text1, s.text2; i, j = s._call.i, s._call.j
    empty, other = ('first', b[j:]) if i == len(a) else ('second', a[i:])
    if not other: return 'Both strings are used up together, so nothing more can match.'
    return f'The {empty} string is used up. Whatever remains of the other, "{other}", has no partner: 0.'


def same_say1143(s):
    c = s.text1[s._call.i]
    if seen_db(s): return f'"{c}" heads both pieces again. It is worked out afresh, although this pair was solved before.'
    return f'Both pieces start with "{c}". Matching them is never worse than skipping one, so keep it and count 1.'


def diff_say1143(s):
    a, b = s.text1[s._call.i], s.text2[s._call.j]; x, y = kids_db(s)
    if seen_db(s): return f'This pair of pieces was solved earlier, but nothing was stored, so both branches are explored again.'
    if x == y: return f'"{a}" and "{b}" cannot both be the next letter. Dropping either one leads to {x}.'
    drop, keep = (a, x) if x > y else (b, y)
    return f'"{a}" and "{b}" differ, so one must go. Dropping "{drop}" finds {keep}, the longer of the two.'


scene(1143, 'brute', view=view1143b, start='if i==len(text1)',
      plan=['A string used up: 0', 'First letters equal: count 1, move both', 'Else drop one letter, try both ways'],
      intro=lambda s: f'Find the longest run of letters appearing in order in both "{s._args["text1"]}" and "{s._args["text2"]}". Gaps are allowed. Compare from the front; answers come back from the ends of the strings first.',
      steps=[step('if i==len(text1)', plan=0, tone='info', where=lambda s: s._branch and not any(c.done and c.id != s._call.id and (c.i == len(s.text1) or c.j == len(s.text2)) for c in s._calls[1:]),
                  title='Nothing left to match: 0', say=base_say1143),
             step('if text1[i]==text2[j]', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'"{s.text1[s._call.i]}" matches: length {s._ret}',
                  calc=lambda s: f'1 + {kids_db(s)[0]} = {s._ret}', say=same_say1143),
             step('return max(visit(i+1,j)', plan=2, tone='info', title=lambda s: f'"{s.text1[s._call.i]}" ≠ "{s.text2[s._call.j]}": best is {s._ret}',
                  calc=lambda s: f'max({kids_db(s)[0]}, {kids_db(s)[1]}) = {s._ret}', say=diff_say1143)],
      outro=lambda s: f'The longest common subsequence has length {s._result}. But the same leftover pieces can be compared again on different routes.')


def view1143f(s):
    a, b = s._args['text1'], s._args['text2']; m, n = len(a), len(b); live = s._phase == 'step'
    now = (s.row, s.col) if live else ((m, n) if s._phase == 'end' else (0, n))
    vals = [[s.dp[r][c] if r == 0 or c == 0 or (r, c) <= now else None for c in range(n + 1)] for r in range(m + 1)]
    mark, arrows = {}, []
    if live:
        r, c = now; mark[now] = 'active'
        if a[r - 1] == b[c - 1]: arrows = [((r - 1, c - 1), now, 'good')]
        else: arrows = [((r - 1, c), now, 'good' if s.dp[r - 1][c] >= s.dp[r][c - 1] else 'dim'), ((r, c - 1), now, 'good' if s.dp[r][c - 1] > s.dp[r - 1][c] else 'dim')]
    if s._phase == 'end':
        r, c = m, n
        while r and c:
            if a[r - 1] == b[c - 1]: mark[r, c] = 'good'; r -= 1; c -= 1
            elif s.dp[r - 1][c] >= s.dp[r][c - 1]: r -= 1
            else: c -= 1
    return [grid('Longest match between the two beginnings', vals, mark=mark, arrows=arrows, rows_head=[f'{c} {k}' for k, c in enumerate('∅' + ''.join(a))], cols_head=[f'{c} {k}' for k, c in enumerate('∅' + ''.join(b))])]


def match_say1143(s):
    r, c = s.row, s.col; x = s.text1[r - 1]; d = s.dp[r - 1][c - 1]
    if d == 0: return f'Both beginnings end in "{x}". It can close a match on its own: 1 more than the diagonal.'
    return f'"{x}" matches again and extends the best of the two shorter beginnings, {d}, to {d + 1}.'


def miss_say1143(s):
    r, c = s.row, s.col; x, y = s.text1[r - 1], s.text2[c - 1]; up, left = s.dp[r - 1][c], s.dp[r][c - 1]
    if r == 1 and c == 2: return f'"{x}" and "{y}" differ, so at least one of them is unused. Take the better of dropping either: above or left.'
    if up > left: return f'Without "{x}" the best is {up}, without "{y}" only {left}. Keep the one from above.'
    if left > up: return f'Without "{y}" the best is {left}, without "{x}" only {up}. Keep the one from the left.'
    if not up: return f'"{x}" and "{y}" differ and nothing has matched yet: stays 0.'
    return f'"{x}" differs from "{y}". Both shorter pairs already hold {up}, so it carries over.'


scene(1143, 'fast', view=view1143f, start='for row',
      plan=['An empty beginning matches nothing', 'Same last letter: diagonal + 1', 'Different: larger of above and left'],
      intro='Solve every pair of beginnings once, shortest first. Each cell asks only about the last letter of each beginning.',
      steps=[step('dp[row][col]=1+', plan=1, tone='good', title=lambda s: f'"{s.text1[s.row - 1]}" = "{s.text2[s.col - 1]}": write {s.dp[s.row][s.col]}',
                  calc=lambda s: f'1 + diagonal {s.dp[s.row - 1][s.col - 1]} = {s.dp[s.row][s.col]}', say=match_say1143),
             step('dp[row][col]=max', plan=2, tone='info', title=lambda s: f'"{s.text1[s.row - 1]}" ≠ "{s.text2[s.col - 1]}": write {s.dp[s.row][s.col]}',
                  calc=lambda s: f'max(above {s.dp[s.row - 1][s.col]}, left {s.dp[s.row][s.col - 1]}) = {s.dp[s.row][s.col]}', say=miss_say1143)],
      outro=lambda s: f'Length {s._result}: the green diagonal steps spell the common letters. Each pair of beginnings was solved exactly once.')


# ---------------------------------------------------------------- 10 Regular Expression Matching
tick = lambda v: '✓' if v else '✗'


def box10(a, b): return lambda c: f'{rest(a, c.i)} | {rest(b, c.j)}'


def view10b(s):
    a, b = s._args['s'], s._args['p']
    return [tree_db(f'Text left | pattern left, from "{a}" and "{b}"', s, text=box10(a, b), show=tick, opening=lambda s: f'{a} | {b}', skip_root=True)]


def star10(s): return s._call.j + 1 < len(s.p) and s.p[s._call.j + 1] == '*'


def end_say10(s):
    if s._ret: return 'Pattern and text are both used up. That is a full match.'
    return f'The pattern is used up, but "{s.s[s._call.i:]}" is still unmatched. This route fails.'


def star_say10(s):
    i, j = s._call.i, s._call.j; c = s.p[j]; fits = i < len(s.s) and c in (s.s[i], '.')
    got = kids_db(s)
    if s._ret:
        if len(got) == 1: return f'Skipping "{c}*", that is using it zero times, already succeeds.'
        return f'Zero copies of "{c}" failed, but letting "{c}*" swallow one "{s.s[i]}" and stay in place succeeds.'
    if not fits: return f'The next letter is not "{c}", so "{c}*" can only be used zero times, and that fails.'
    return f'Both choices for "{c}*" fail: zero copies, and eating one more letter.'


def plain_say10(s):
    i, j = s._call.i, s._call.j; c = s.p[j]
    if i >= len(s.s): return f'The pattern still needs "{c}" but the text is finished.'
    if c not in (s.s[i], '.'): return f'The pattern needs "{c}" here and the text has "{s.s[i]}". No choice to make: fail.'
    return f'"{c}" matches "{s.s[i]}", and the rest ' + ('matches too.' if s._ret else 'does not.')


scene(10, 'brute', view=view10b, start='if j==len(p)',
      plan=['Pattern used up: text must be too', 'x* : skip it, or eat one x and stay', 'Plain letter: must match, move both'],
      intro=lambda s: f'Does "{s.p}" match all of "{s.s}"? A star lets the letter before it appear any number of times. The direct way: try each choice a star offers.',
      steps=[step('if j==len(p)', plan=0, tone=lambda s: 'good' if s._ret else 'bad', where=lambda s: s._branch, title=lambda s: 'Full match' if s._ret else 'Pattern finished too early', say=end_say10),
             step('return visit(i,j+2)', where=lambda s: s._ret is not None, plan=1, tone=lambda s: 'good' if s._ret else 'bad', title=lambda s: f'"{s.p[s._call.j]}*" on "{rest(s.s, s._call.i)}": ' + ('works' if s._ret else 'fails'), say=star_say10),
             step('return first and visit(i+1,j+1)', where=lambda s: s._ret is not None, plan=2, tone=lambda s: 'good' if s._ret else 'bad', title=lambda s: f'"{s.p[s._call.j]}" against "{rest(s.s, s._call.i)}": ' + ('works' if s._ret else 'fails'), say=plain_say10)],
      outro=lambda s: f'The answer is {s._result}. This one was short, but with several stars in a row the same leftovers would be tried again and again.')


def view10f(s):
    a, b = s._args['s'], s._args['p']; m, n = len(a), len(b); live = s._phase == 'step'
    done = lambda i, j: j == n or s._phase == 'end' or (live and (i > s.i or (i == s.i and j >= s.j)))
    cols = [j for j in range(n + 1) if j == n or b[j] != '*']
    at = lambda i, j: (i, cols.index(j))
    vals = [[tick(s.dp[i][j]) if done(i, j) else None for j in cols] for i in range(m + 1)]
    mark, arrows = {}, []
    if live and b[s.j] != '*':
        i, j = s.i, s.j; cur = at(i, j); mark[cur] = 'active'
        first = i < m and b[j] in (a[i], '.')
        if j + 1 < n and b[j + 1] == '*':
            arrows = [(at(i, j + 2), cur, 'info')] + ([(at(i + 1, j), cur, 'alt' if first else 'dim')] if i < m else [])
        elif i < m: arrows = [(at(i + 1, j + 1), cur, 'info' if first else 'dim')]
    if s._phase == 'end': mark[0, 0] = 'good'
    return [grid('Does the rest of the text match the rest of the pattern?', vals, mark=mark, arrows=arrows,
                 rows_head=[f'{rest(a, i)} {i}' for i in range(m + 1)], cols_head=[f'{rest(b, j)} {j}' for j in cols])]


def cell_say10(s):
    i, j = s.i, s.j; a, b = s.s, s.p; m, n = len(a), len(b)
    c = b[j]; first = i < m and c in (a[i], '.'); val = s.dp[i][j]
    if j + 1 < n and b[j + 1] == '*':
        skip = s.dp[i][j + 2]
        if skip: return f'Use "{c}*" zero times: the next cell to the right, past the pair, is ✓, so this one is too.'
        if not first: return f'Zero copies fails, and "{c}*" cannot eat ' + (f'"{a[i]}".' if i < m else 'from an empty text.')
        if val: return f'"{c}*" eats one "{a[i]}" and stays available: the cell below is ✓.'
        return f'"{c}*" can eat "{a[i]}", yet neither that nor skipping reaches a ✓.'
    if i == m: return f'No text is left to supply the "{c}".'
    if not first: return f'"{c}" does not match "{a[i]}", so nothing after it matters.'
    return f'"{c}" matches "{a[i]}". The answer is whatever the diagonal cell says: ' + ('✓.' if val else '✗.')


scene(10, 'fast', view=view10f, start='for i in range',
      gap=lambda s: 'Endings that start with "*" are filled with ✗ too. Nothing ever reads them.' if all(s.p[v['j']] == '*' for loop, v in s._gap if 'j' in v) else '',
      plan=['Empty text and empty pattern match', 'Star pair: skip it, or eat one letter', 'Plain letter: match, then look diagonally'],
      intro='Each question is "do these two endings match?" Answer the shortest endings first. A letter and its star are taken together, so no column starts with a star.',
      steps=[step('dp[i][j]=dp[i][j+2]', plan=1, tone=lambda s: 'good' if s.dp[s.i][s.j] else 'bad', title=lambda s: f'"{rest(s.s, s.i)}" with "{s.p[s.j:]}": {tick(s.dp[s.i][s.j])}', say=cell_say10),
             step('dp[i][j]=first and', where=lambda s: s.p[s.j] != '*', plan=2, tone=lambda s: 'good' if s.dp[s.i][s.j] else 'bad', title=lambda s: f'"{rest(s.s, s.i)}" with "{s.p[s.j:]}": {tick(s.dp[s.i][s.j])}', say=cell_say10)],
      facts=lambda s: [('m', 'hidden', 'info')],
      outro=lambda s: f'The top-left cell, the whole text against the whole pattern, is ✓: the answer is {s._result}. Every pair of endings was answered once.')


# ---------------------------------------------------------------- 115 Distinct Subsequences
example(115, {'s': 'babag', 't': 'bag'}, 3)


def view115b(s):
    a, b = s._args['s'], s._args['t']
    def edge(p, c): return f'use {a[p.i]}' if c.j > p.j else f'skip {a[p.i]}'
    return [focus_db(f'Left of "{a}" | left of "{b}" → ways', s, lambda c: f'{rest(a, c.i)} | {rest(b, c.j)}' if c else f'{a} | {b}', edge)]


def base_say115(s):
    if s._call.j == len(s.t):
        return 'Every letter of the target has been picked. That is exactly one way, whatever letters remain.'
    return f'The text is used up while "{s.t[s._call.j:]}" is still wanted. No way down this route.'


def node_say115(s):
    i, j = s._call.i, s._call.j; c = s.s[i]; got = kids_db(s)
    if seen_db(s): return 'Solved earlier but not saved, so this whole branch is walked again.'
    if len(got) == 1: return f'"{c}" is not the wanted "{s.t[j]}", so the only option is to skip it.'
    a, b = got
    if not a: return f'Skipping this "{c}" leads nowhere. Every way here uses it: {b}.'
    if not b: return f'Using this "{c}" leads nowhere, so all {a} way' + ('s' if a > 1 else '') + ' skip it.'
    return f'This "{c}" fits, so both choices are real and give different selections: {a} by skipping it, {b} by using it.'


def first_base115(s, done):
    return not any(c.done and c.id != s._call.id and (c.j == len(s.t)) == done and (done or c.i == len(s.s)) for c in s._calls[1:])


scene(115, 'brute', view=view115b, start='if j==len(t)',
      plan=['Target complete: 1 way', 'Text used up first: 0 ways', 'Skip the letter, and use it if it fits'],
      intro=lambda s: f'In how many ways can letters of "{s.s}", kept in order, spell "{s.t}"? The direct way: for each letter, try skipping it, and using it if it fits. Answers come back from the ends first.',
      steps=[step('if j==len(t)', plan=0, tone='good', where=lambda s: s._branch and first_base115(s, True), title='Target spelled: 1 way', say=base_say115),
             step('if i==len(s)', plan=1, tone='bad', where=lambda s: s._branch and first_base115(s, False), title='Out of letters: 0 ways', say=base_say115),
             step('return count', plan=2, tone='info', title=lambda s: f'"{rest(s.s, s._call.i)}" spells "{s.t[s._call.j:]}" in {s._ret} way' + ('' if s._ret == 1 else 's'),
                  calc=lambda s: ' + '.join(str(x) for x in kids_db(s)) + f' = {s._ret}' if len(kids_db(s)) > 1 else None, say=node_say115)],
      outro=lambda s: f'{s._result} ways. But the same pair of endings was often solved more than once.')


def view115f(s):
    a, b = s._args['s'], s._args['t']; m, n = len(a), len(b); live = s._phase == 'step'
    now = (s.row, s.col) if live else ((m, n) if s._phase == 'end' else (0, n))
    vals = [[s.dp[r][c] if r == 0 or c == 0 or (r, c) <= now else None for c in range(n + 1)] for r in range(m + 1)]
    mark, arrows = {}, []
    if live:
        r, c = now; mark[now] = 'active'
        arrows = [((r - 1, c), now, 'info')] + ([((r - 1, c - 1), now, 'good')] if a[r - 1] == b[c - 1] else [])
    if s._phase == 'end': mark = {(m, n): 'good'}
    return [grid('Ways for the first letters of each string', vals, mark=mark, arrows=arrows, rows_head=[f'{c} {k}' for k, c in enumerate('∅' + ''.join(a))], cols_head=[f'{c} {k}' for k, c in enumerate('∅' + ''.join(b))])]


def skip_say115(s):
    r, c = s.row, s.col; x, y = s.s[r - 1], s.t[c - 1]; v = s.dp[r][c]
    if not v: return f'"{x}" is not "{y}", and the shorter text could not spell this yet: still 0.'
    return f'"{x}" cannot stand for "{y}", so it adds nothing: copy the {v} from above.'


def add_say115(s):
    r, c = s.row, s.col; x = s.s[r - 1]; up, diag = s.dp[r - 1][c], s.dp[r - 1][c - 1]
    if not diag: return f'"{x}" fits, but the part of the target before it cannot be spelled yet, so using it adds 0.'
    if not up: return f'First time the target part can be finished: put this "{x}" after ' + ('the one way' if diag == 1 else f'any of the {diag} ways') + ' of spelling what comes before.'
    return f'Two kinds of ways: ignore this "{x}" ({up}), or end on it after spelling the rest ({diag}).'


scene(115, 'fast', view=view115f, start='for row in range(1',
      gap=lambda s: 'First, every row of column ∅ was set to 1, one row at a time: the empty target has one way.',
      plan=['The empty target has one way', 'Copy the ways that skip this letter', 'Letters equal: add the diagonal'],
      intro='Count ways for every pair of beginnings. Each new letter of the text is either left out, or used as the last letter of the target part.',
      steps=[step('dp[row][col]=dp[row-1][col]', plan=1, tone='info', where=lambda s: s.s[s.row - 1] != s.t[s.col - 1],
                  title=lambda s: f'"{s.s[s.row - 1]}" ≠ "{s.t[s.col - 1]}": {s.dp[s.row][s.col]} way' + ('' if s.dp[s.row][s.col] == 1 else 's'),
                  calc=lambda s: f'above {s.dp[s.row - 1][s.col]}', say=skip_say115),
             step('dp[row][col]+=', plan=2, tone='good',
                  title=lambda s: f'"{s.s[s.row - 1]}" = "{s.t[s.col - 1]}": {s.dp[s.row][s.col]} way' + ('' if s.dp[s.row][s.col] == 1 else 's'),
                  calc=lambda s: f'above {s.dp[s.row - 1][s.col]} + diagonal {s.dp[s.row - 1][s.col - 1]} = {s.dp[s.row][s.col]}', say=add_say115)],
      outro=lambda s: f'{s._result} ways to spell "{s.t}". Each cell used at most two cells from the row above, filled once.')


# ---------------------------------------------------------------- 212 Word Search II
example(212, {'board': [['o', 'a', 'n'], ['e', 't', 'h'], ['i', 'k', 'r']], 'words': ['oath', 'oat', 'eat']}, ['oat', 'oath'])


def path212(s):
    """Cells on the current search path, start first."""
    by = {c.id: c for c in s._calls}; c = s._call; out = []
    while c is not None and c.name == 'visit':
        out.append((c.row, c.col)); c = by.get(c.parent)
    return out[::-1]


def board212(s, marks, cur=None):
    return grid('Board (blue: path so far, orange: current cell)', s._args['board'], mark=marks)


def longest212(s):
    """Cells of the longest found word, start first."""
    b = s._args['board']; word = max(s._result, key=len)
    todo = [[(r, c)] for r in range(len(b)) for c in range(len(b[0])) if b[r][c] == word[0]]
    for p in todo:
        if len(p) == len(word): return p
        r, c = p[-1]
        todo += [p + [q] for q in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if 0 <= q[0] < len(b) and 0 <= q[1] < len(b[0]) and q not in p and b[q[0]][q[1]] == word[len(p)]]


def view212b(s):
    live = s._phase == 'step'
    b = s._args['board']; words = s._args['words']
    found = list(s.answer or [])
    path = path212(s) if live else []
    marks = {q: 'info' for q in path}
    if live and s._sub in ('take', 'back', 'last'):
        marks[s.row, s.col] = {'take': 'active', 'back': 'bad', 'last': 'good'}[s._sub]
    if live and s._sub == 'found': marks = {}
    if s._phase == 'end': marks = {q: 'good' for q in longest212(s)}
    wm = {i: 'good' for i, w in enumerate(words) if w in found}
    if live and s.word not in found: wm[words.index(s.word)] = 'bad' if s._sub == 'none' else 'active'
    return [board212(s, marks), chips('Words to find (green: found)', words, mark=wm)]


def spelled212(s): return ''.join(s._args['board'][r][c] for r, c in path212(s))


def take_say212(s):
    w = s.word; i = s.index
    if i == 0: return f'This cell holds "{w[0]}", the first letter of "{w}". Mark it used and look at the four neighbours for "{w[1]}".'
    return f'"{spelled212(s)}" matches so far. Now a neighbour must supply "{w[i + 1]}".'


def back_say212(s):
    w = s.word; i = s.index
    return f'No unused neighbour continues "{spelled212(s)}" towards "{w[i + 1]}". Free this cell and go back.'


scene(212, 'brute', view=view212b,
      plan=['Take one word at a time', 'Start at any cell with its first letter', 'Step to neighbours, never reusing a cell', 'Stuck? Undo the step and try elsewhere'],
      intro='Which words can be traced through side-by-side cells, using no cell twice? The direct way: search the whole board separately for each word.',
      steps=[step('used.add', plan=lambda s: 1 if s.index == 0 else 2, tone='info', expand=lambda s: ['take'], title=lambda s: f'"{s.word[s.index]}" found for "{s.word}"', say=take_say212),
             step('if index==len(word)-1', plan=2, tone='good', where=lambda s: s._branch, expand=lambda s: ['last'], title=lambda s: f'Last letter "{s.word[-1]}": "{s.word}" is complete',
                  say=lambda s: f'Every letter of "{s.word}" has its own cell, each next to the one before. One route is enough.'),
             step('used.remove', plan=3, tone='bad', where=lambda s: not s.found, expand=lambda s: ['back'], title=lambda s: f'Dead end at "{s.word[s.index]}"', say=back_say212),
             step('if any(visit', plan=0, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['none'], title=lambda s: f'"{s.word}" is not on the board',
                  say=lambda s: f'Every one of the 9 starting cells was tried and no route spells "{s.word}".'),
             step('answer.append', plan=0, tone='good', expand=lambda s: ['found'], title=lambda s: f'Record "{s.word}"',
                  say=lambda s: f'"{s.word}" is kept. The next word starts again on a clean board' + (', repeating letters already traced.' if len(s.answer) == 1 else '.'))],
      facts=lambda s: [('answer', count_db(s.answer), 'good'), ('index', 'hidden', 'info')],
      outro=lambda s: f'Found {", ".join(s._result)}. Each word was traced from scratch, so shared beginnings such as "oa" were walked more than once.')


def start_trie212(s):
    root = {}
    for w in s._args['words']:
        node = root
        for ch in w: node = node.setdefault(ch, {})
        node['#'] = w
    return root


def letters212(root, path, found=()):
    """The letter tree without its empty root, one branch per first letter."""
    out = []
    def walk(node, parent, ch, prefix):
        i = len(out)
        on = path and path.startswith(prefix)
        tok = 'active' if path == prefix else 'info' if on else 'good' if prefix in found else 'alt' if node.get('#') else 'plain'
        out.append((i, parent, ch, tok))
        for k, v in node.items():
            if k != '#': walk(v, i, k, prefix + k)
    for k, v in (root or {}).items(): walk(v, None, k, k)
    return nary('Letter tree (purple: word ends, green: found)', out)


def view212f(s):
    live = s._phase == 'step'
    path = path212(s) if live else []
    marks = {q: 'info' for q in path}
    if live: marks[s.row, s.col] = {'miss': 'bad', 'take': 'active', 'found': 'good', 'back': 'done'}[s._sub]
    if s._phase == 'end': marks = {q: 'good' for q in longest212(s)}
    root = s.root if s._phase != 'start' and s.root else start_trie212(s)
    p = None
    if live:
        p = ''.join(s._args['board'][r][c] for r, c in path)
        if s._sub == 'miss': p = p[:-1]
    return [grid('Board (blue: path, orange: current)', s._args['board'], mark=marks, side=True), letters212(root, p, s.answer or [])]


def take_say212f(s):
    ch = s.char; depth = len(path212(s)); kids = [k for k in s.child if k != '#']
    wants = ' or '.join(f'"{k}"' for k in kids)
    if not kids: return f'"{ch}" ends this branch of the letter tree. No longer word goes through it.'
    if depth == 1: return f'Some word starts with "{ch}". Follow that branch and ask the neighbours for {wants}.'
    return f'"{spelled212(s)}" is still the start of some word, so keep going: the next letter must be {wants}.'


MISS212 = {'a': 'The words do use "a", but never as a first letter, so no walk begins here.',
           'n': 'No word contains "n" at all. One check rejects this cell for every word together.',
           't': '"t" sits inside all three words, yet none begins with it.',
           'h': 'Only "oath" uses "h", and it is the last letter, so nothing starts here.',
           'i': 'The letter tree has no "i" anywhere, so the walk stops before it starts.',
           'k': '"k" is in no word either. The tree offers only "o" and "e" as first letters.',
           'r': 'The last cell, "r", has no branch in the tree.'}


def miss_say212(s):
    if len(path212(s)) == 1: return MISS212[s.char]
    return f'"{spelled212(s)}" is not the start of any word, so stop here.'


def back_say212f(s):
    text = spelled212(s)
    if text == 'e': return 'No neighbour of this "e" is an "a", so nothing can grow from it. Unmark it.'
    if len(text) == 1: return f'Everything reachable from this "{text}" has been explored. Unmark it and start from the next cell.'
    return f'All neighbours of "{text[-1]}" are checked. Free the cell for other paths.'


def first_miss212(s):
    return not any(c.done and c.id != s._call.id and c.parent == 0 for c in s._calls[1:]) or (s._call.parent == 0 and (s.row, s.col) == (0, 1))


def gap212(s):
    b = s._args['board']; seen = []; off = 0
    for loop, v in s._gap:
        if 'r' not in v: continue
        if 0 <= v['r'] < len(b) and 0 <= v['c'] < len(b[0]): seen.append(f'"{b[v["r"]][v["c"]]}"')
        else: off += 1
    parts = ([f'cell{"s" if len(seen) > 1 else ""} {", ".join(seen)}'] if seen else []) + ([f'{off} place{"s" if off > 1 else ""} off the board'] if off else [])
    if parts: return f'No continuation through {" or ".join(parts)}.'
    return 'Every cell of the board has now had its turn as a start.' if s._phase == 'end' else ''


scene(212, 'fast', view=view212f, start='for row in range(rows):', gap=gap212,
      routine={'for word in words': 'building the letter tree, shown whole in the diagram from the start',
               'for char in word': 'inserting the letters of one word into the tree'},
      plan=['Put all words into one letter tree', 'Walk board and tree together', 'A letter not in the tree: stop', 'Word end reached: record it'],
      intro='Put all words in one letter tree, then walk the board once.',
      steps=[step('if char not in node', plan=2, tone='bad', where=lambda s: s._branch and s._call.parent == 0, expand=lambda s: ['miss'],
                  title=lambda s: f'Start "{s.char}": no word begins so', say=miss_say212),
             step('used.add', plan=1, tone='info', expand=lambda s: ['take'], title=lambda s: f'Look beyond "{spelled212(s)}"' if s._prev._sub == 'found' else f'Follow "{s.char}"', say=take_say212f),
             step('if "#" in child', plan=3, tone='good', where=lambda s: s._branch, expand=lambda s: ['found'], title=lambda s: f'"{s.char}" completes "{s.answer[-1]}"',
                  say=lambda s: ('A whole word is spelled. Remove its end mark so it counts once, and walk on.' if len(s.answer) == 1 else
                                 f'"{s.answer[-1]}" extends "{s.answer[-2]}" by one letter. The shared part was walked only once.')),
             step('used.remove', plan=1, tone='move', expand=lambda s: ['back'], title=lambda s: f'Leave "{s.char}"', say=back_say212f)],
      facts=lambda s: [('answer', count_db(s.answer), 'good'), ('node', 'hidden', 'info'), ('child', 'hidden', 'info'), ('root', 'hidden', 'info'), ('rows', 'hidden', 'info'), ('cols', 'hidden', 'info')],
      outro=lambda s: f'Found {", ".join(s._result)}. "eat" never appears: no "a" sits next to the "e". One walk served all the words.')
