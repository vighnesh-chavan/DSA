"""Sheet D, Group C."""
from scene import *

def count_dc(values, one='entry', many='entries'):
    """A size card for a list, set or map, or nothing before it exists."""
    return None if values is None else f'{len(values)} {one if len(values) == 1 else many}'


def stepping(s): return s._phase == 'step'


# ---------------------------------------------------------------- 455 Assign Cookies
example(455, {'g': [4, 1, 6, 3], 's': [2, 1, 5, 3, 3]}, 3)

def view(s):
    greed = s.greed or s._args['g']
    avail = s.available if s.available is not None else s._args['s']
    fed = len(s._args['s']) - len(avail)
    mark = {i: 'done' for i in range(fed)}
    cmark = {}
    ptr = []
    picking = s._phase == 'step' and s.choices is not None
    if picking and fed < len(greed):
        now = fed if len(avail) == len((s._prev.available if s._prev else avail) or avail) else fed - 1
        mark[now] = 'good' if now < fed else 'active' if s.choices else 'bad'
        ptr = [('child', now, mark[now])]
        if now == fed and s.choices:
            cmark = {i: 'info' for i in s.choices}
            cmark[s.index] = 'good'
    if s._phase == 'end': mark.update({i: 'bad' for i in range(fed, len(greed))})
    return [array('Greed of each child', greed, ptr=ptr, mark=mark),
            array('Cookie sizes still on the table', avail, mark=cmark)]
def choose455(s):
    v, c = s.child, s.available[s.index]
    too_small = [x for x in s.available if x < v]
    if s.count == 0: return f'Serve the least greedy child first. Every cookie of size {v} or more would do, so spend the smallest one and keep big cookies for later.'
    if too_small: return f'Cookies smaller than {v} cannot feed this child. Of the ones that can, {c} is the smallest, so nothing bigger is wasted.'
    return f'The smallest cookie big enough is {c}.'
scene(455, 'brute', view=view,
      plan=['Sort the children by greed', 'Search every cookie for the smallest that fits', 'Hand it over, or stop if none fits'],
      intro='A child is content with a cookie at least as big as their greed, and each cookie goes to one child. The aim is to feed as many children as possible.',
      steps=[step('available=s[:]', plan=0, tone='move', title='Line the children up by greed',
                  say='The least greedy child is the easiest to please, so serving in this order can feed the most children.'),
             step('index=min(', plan=1, tone='info', title=lambda s: f'Greed {s.child}: the smallest fit is {s.available[s.index]}',
                  calc=lambda s: 'big enough: ' + ', '.join(str(s.available[i]) for i in s.choices), say=choose455),
             step('available.pop(index)', plan=2, tone='good', title=lambda s: f'The child with greed {s.child} is fed',
                  calc=lambda s: f'{len(s.available)} cookies left',
                  say=lambda s: ['That cookie leaves the table. The next child searches all remaining cookies again from the start.',
                                 'The table is one cookie shorter, yet the small leftovers are still checked for every later child.',
                                 'Three cookies are used up. Only the ones too small for the next child remain.'][min(s.count, 2)]),
             step('if not choices', where=lambda s: s._branch, plan=2, tone='bad', title=lambda s: f'Nothing feeds greed {s.child}',
                  calc=lambda s: f'largest cookie left: {max(s.available)} < {s.child}' if s.available else 'no cookies left',
                  say='No cookie is big enough for this child. Later children are even greedier, so the search can stop here.')],
      facts=lambda s: [('count', None if s.count is None else len(s.s) - len(s.available), 'good')],
      outro=lambda s: f'{s._result} children are fed. Each child scanned the whole table again, including cookies already known to be too small.')

def used455(greed, cookies, upto):
    child, used, skipped = 0, [], []
    for i, c in enumerate(cookies[:upto]):
        if child < len(greed) and c >= greed[child]: used.append(i); child += 1
        else: skipped.append(i)
    return used, skipped
def view(s):
    greed = s.greed or s._args['g']
    cookies = s.cookies or s._args['s']
    if s.greed is None:
        return [array('Greed of each child', greed), array('Cookie sizes (green used, faded skipped)', cookies)]
    end = s._phase == 'end'
    i = s.index
    upto = 0 if i is None else len(cookies) if end else i
    used, skipped = used455(greed, cookies, upto)
    child = len(used)
    mark = {j: 'done' for j in range(child)}
    cmark = {**{j: 'done' for j in used}, **{j: 'dim' for j in skipped}}
    ptr, cptr = [], []
    if i is not None and not end:
        t = 'good' if s._branch else 'bad'
        cmark[i] = t; mark[child] = t
        ptr, cptr = [('next child', child, t)], [('cookie', i, t)]
    elif end:
        mark.update({j: 'bad' for j in range(child, len(greed))})
    elif child < len(greed): ptr = [('next child', child, 'active')]
    return [array('Greed of each child', greed, ptr=ptr, mark=mark),
            array('Cookie sizes (green used, faded skipped)', cookies, ptr=cptr, mark=cmark)]
def take455(s):
    c, g = s.cookie, s.greed[s.child]
    if not s._branch: return f'This child needs at least {g}. Children still waiting need {g} or more, so no one can use a cookie of size {c}. Throw it away.'
    if c == g: return f'It fits exactly. The next child in line is the new one to please.'
    return f'Size {c} covers greed {g}. It is the first, so the smallest, cookie to reach it: feed this child and move to the next.'
scene(455, 'fast', view=view,
      plan=['Sort both children and cookies', 'Offer each cookie to the least greedy unfed child', 'It fits: feed. Too small: discard it'],
      intro='The repeated searching disappears if the cookies are sorted too. Then both lists can be walked once, side by side.',
      steps=[step('child=0', plan=0, tone='move', title='Sort both lists',
                  say='Now the smallest unused cookie is always next in line, and so is the easiest child to please.'),
             step('if child<len(greed)', plan=lambda s: 2, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Cookie {s.cookie} ' + (f'feeds greed {s.greed[s.child]}' if s._branch else f'is too small for {s.greed[s.child]}'),
                  calc=lambda s: f'{s.cookie} ≥ {s.greed[s.child]}' if s._branch else f'{s.cookie} < {s.greed[s.child]}', say=take455)],
      outro=lambda s: f'The cookies ran out with {s._result} children fed. Each cookie was looked at exactly once, so after sorting the work is a single pass.')

# ---------------------------------------------------------------- 452 Minimum Number of Arrows to Burst Balloons
example(452, {'points': [[9, 12], [1, 4], [13, 15], [4, 7], [2, 5], [8, 10]]}, 3)

def balloons452(points, tone, marker=None):
    return [intervals('Balloons: each bar is the range an arrow can hit', [('', [(a, b, tone(k, a, b), f'{a}–{b}') for k, (a, b) in enumerate(points)])],
                      marker=marker)]
def view(s):
    pts = s._args['points']
    left = [tuple(p) for p in (s.remaining if s.remaining is not None else pts)]
    before = [tuple(p) for p in ((s._prev.remaining if s._prev else None) or pts)]
    x = s.arrow if s._phase == 'step' else None
    def tone(k, a, b):
        if (a, b) not in left: return 'good' if (a, b) in before and s._phase == 'step' else 'done'
        return 'info' if x is not None and b == x else 'plain'
    return balloons452(pts, tone, (x, 'arrow') if x is not None else None)
def burst452(s):
    prev = [p for p in s._prev.remaining]
    hit = [p for p in prev if p not in s.remaining]
    names = ', '.join(f'{a}–{b}' for a, b in sorted(hit))
    if len(hit) == 1: return f'Only {names} reaches {s.arrow}, so this arrow bursts one balloon.'
    return f'One arrow at {s.arrow} passes through {names}. All of them leave the list.'
scene(452, 'brute', view=view,
      plan=['Find the balloon that ends first', 'Shoot at its right edge', 'Remove what the arrow bursts and repeat'],
      intro='An arrow shot at one point bursts every balloon whose range covers it. Find the fewest arrows that burst them all.',
      steps=[step('arrow=min', plan=0, tone='info', title=lambda s: f'The earliest right edge is {s.arrow}',
                  calc=lambda s: f'smallest right edge among {len(s.remaining)} = {s.arrow}',
                  say=lambda s: 'The balloon ending first must be hit somewhere. Its right edge is the point that also reaches furthest into the other balloons.' if s.arrows == 0 else
                      f'Among the balloons still up, the one ending at {s.arrow} is the most urgent. Aim at its last point.'),
             step('remaining=[p for p', plan=2, tone='good', title=lambda s: f'Arrow {s.arrows + 1} fired at {s.arrow}',
                  calc=lambda s: f'{len(s.remaining)} balloons remain' if len(s.remaining) != 1 else '1 balloon remains', say=burst452)],
      facts=lambda s: [('remaining', count_dc(s.remaining, 'balloon', 'balloons'), 'alt'),
                       ('arrows', (s.arrows or 0) + (1 if stepping(s) and s._prev and s.remaining is not None and len(s.remaining) < len(s._prev.remaining or []) else 0), 'good')],
      outro=lambda s: f'{s._result} arrows are enough. But every arrow searched all remaining balloons for the earliest edge, then searched them all again to remove the hits.')

def view(s):
    pts = s._args['points']
    if s.arrows is None: return balloons452(pts, lambda k, a, b: 'plain')
    order = sorted(pts, key=lambda p: p[1])
    x = s.arrow if s.arrow != -float('inf') else None
    cur = (s.start, s.end) if s._phase == 'step' and s.start is not None else None
    seen = len(order) if s._phase == 'end' else order.index(list(cur)) if cur else 0
    def tone(k, a, b):
        if cur == (a, b): return 'good'
        return 'done' if k < seen else 'plain'
    return balloons452(order, tone, (x, 'arrow') if x is not None else None)
def new452(s):
    if s.arrows == 1: return f'No arrow exists yet. Shoot at {s.end}, the right edge of the balloon that ends first.'
    return f'This balloon starts at {s.start}, after the last arrow at {s._prev.arrow}. That arrow misses it, so a new one is needed, placed at {s.end}.'
def old452(s):
    if s.start == s.arrow: return f'It starts exactly at {s.arrow}. Touching counts as a hit, so the last arrow already bursts it.'
    return f'It starts at {s.start}, on or before the arrow at {s.arrow}, and ends no earlier. The same arrow bursts it for free.'
scene(452, 'fast', view=view,
      plan=['Sort the balloons by right edge', 'Starts after the last arrow: fire a new one', 'Otherwise it is already burst'],
      intro='Sorting by right edge puts the balloons in order of urgency. Then only the last arrow ever needs checking.',
      steps=[step('arrow=-float', plan=0, tone='move', title='Sort by right edge',
                  say='Read the balloons from the one ending first to the one ending last. No searching for the earliest edge is needed after this.'),
             step('if start>arrow', where=lambda s: not s._branch, plan=2, tone='info', title=lambda s: f'{s.start}–{s.end} is already hit',
                  calc=lambda s: f'{s.start} ≤ {s.arrow}', say=old452),
             step('arrows+=1', plan=1, tone='good', title=lambda s: f'{s.start}–{s.end} needs a new arrow',
                  calc=lambda s: f'{s.start} > {fmt(s._prev.arrow) if s.arrows > 1 else "no arrow"}' if s.arrows > 1 else f'arrow 1 at {s.end}', say=new452)],
      outro=lambda s: f'{s._result} arrows. After one sort, each balloon was compared with a single number: the position of the last arrow.')

# ---------------------------------------------------------------- 211 Design Add and Search Words Data Structure
example(211, {'operations': [['addWord', 'bat'], ['addWord', 'bad'], ['addWord', 'cow'], ['search', 'pad'], ['search', 'ba'], ['search', '.ow'], ['search', 'b.d']]},
        [None, None, None, False, False, True, True])

def calls211(s, current):
    items = [('add ' if a == 'addWord' else 'search ') + f'"{w}"' for a, w in s._args['operations']]
    res = ['✓' if r is None else 'True' if r else 'False' for r in (s.results or [])]
    return ops('Calls in order', items, current=current, results=res)
def at211(s):
    """Index of the call being handled."""
    if s._phase != 'step': return None
    done = len(s.results or [])
    return done if s.action == 'search' and len(s._prev.results or [] if s._prev else []) == done and s._sub != 'returned' else done - 1
def cur211(s):
    if s._phase == 'start': return None
    if s._phase == 'end': return len(s._args['operations'])
    return len(s.results) if s._sub and s._sub[0] == 'try' else len(s.results) - 1
def view(s):
    words = stored211(s)
    rows, mark = [], {}
    pat, word = None, None
    if s._phase == 'step' and s.action == 'search' and s._sub and s._sub[0] == 'try':
        pat, word = s.pattern, s._sub[1]
    wmark = {words.index(word): 'active'} if word in words else {}
    if word:
        rows = [list(pat), list(word)]
        for c, (a, b) in enumerate(zip(pat, word)):
            mark[0, c] = mark[1, c] = 'good' if a == '.' or a == b else 'bad'
    elif pat: rows = [list(pat)]
    return [calls211(s, cur211(s)), chips('Stored words', words, mark=wmark, empty='none yet'),
            grid('Pattern compared with one word, letter by letter', rows, mark=mark, rows_head=['pattern', 'word'][:len(rows)] if rows else None, axis=False)]
fits211 = lambda p, w: len(p) == len(w) and all(a == '.' or a == b for a, b in zip(p, w))
def stored211(s):
    """Stored words in the order they were added."""
    return [w for a, w in s._args['operations'] if a == 'addWord' and w in (s.words or ())]
def tries211(s):
    words, out = stored211(s), []
    if not any(len(w) == len(s.pattern) for w in words): return [('try', None)]
    for w in words:
        out.append(('try', w))
        if fits211(s.pattern, w): break
    return out
def try211(s):
    w, p = s._sub[1], s.pattern
    if w is None: return f'Every stored word has 3 letters and "{p}" has {len(p)}. A word must have the same length, so none can match.'
    if fits211(p, w): return f'Every position agrees, with "." accepting any letter. The search stops here and returns True.'
    bad = next(i for i, (a, b) in enumerate(zip(p, w)) if a != '.' and a != b)
    left = stored211(s)
    if w == left[-1]: return f'Position {bad} differs as well, and there are no words left to try. The answer is False.'
    return f'Position {bad} differs: "{p[bad]}" against "{w[bad]}". Drop this word and start the comparison again on the next one.'
scene(211, 'brute', view=view,
      plan=['Store each added word in a set', 'For a search, try the words one at a time', 'A "." accepts any letter'],
      intro='Words are added and then searched for, and a "." in a search stands for any one letter. The direct way: keep all the words and compare the pattern with each.',
      steps=[step('words.add(pattern)', plan=0, tone='move', title=lambda s: f'Add "{s.pattern}"',
                  say=lambda s: ['Adding is cheap: the word simply goes into the collection.',
                                 'It shares "ba" with "bat", but this method stores the two words completely separately.',
                                 'Three words are stored. A search may now have to look at all of them.'][len(s.words) - 1]),
             step('results.append(any(', before=True, expand=tries211, plan=lambda s: 2 if '.' in s.pattern else 1,
                  tone=lambda s: 'good' if s._sub[1] and fits211(s.pattern, s._sub[1]) else 'bad',
                  title=lambda s: f'No word has {len(s.pattern)} letters' if s._sub[1] is None else f'"{s.pattern}" against "{s._sub[1]}": ' + ('match' if fits211(s.pattern, s._sub[1]) else 'no'),
                  say=try211)],
      outro='All searches are answered, but each one compared the pattern with whole words. With thousands of words sharing a start, the same letters are checked again and again.')

def prefix211(s, call):
    """Letters leading to the trie node a search call stands on."""
    by = {c.id: c for c in s._calls}
    path = []
    while call is not None and call.name == 'search':
        path.append(call); call = by.get(call.parent)
    path.reverse()
    text = ''
    for parent, child in zip(path, path[1:]):
        ch = parent.args['pattern'][parent.args['index']]
        if ch == '.':
            node = s.root
            for c in text: node = node[c]
            siblings = [c.id for c in s._calls if c.parent == parent.id and c.name == 'search']
            ch = [k for k in node if k != '#'][siblings.index(child.id)]
        text += ch
    return text
def trie211(s, mark):
    out = []
    def walk(node, pre, parent):
        text = '•' if not pre else pre[-1] + (' ✓' if '#' in node else '')
        out.append((pre or '•', parent, text, mark.get(pre, 'plain')))
        for c, child in node.items():
            if c != '#': walk(child, pre + c, pre or '•')
    walk(s.root or {}, '', None)
    return nary('Prefix tree (✓ marks the end of a word)', out)
def view(s):
    mark, cur = {}, None
    if s._phase == 'step':
        if s._call and s._call.name == 'search':
            here = prefix211(s, s._call)
            for c in s._calls:
                if c.name == 'search' and c.done and c.ret is False and c.parent is not None:
                    by = {x.id: x for x in s._calls}
                    root = c
                    while by[root.parent].name == 'search': root = by[root.parent]
                    if root.pattern == s._call.pattern: mark[prefix211(s, c)] = 'bad'
            for i in range(len(here)): mark[here[:i]] = 'info'
            ch = s.pattern[s.index] if s.index < len(s.pattern) else None
            node = s.root
            for c in here: node = node[c]
            mark[here] = ('good' if '#' in node else 'bad') if ch is None else 'bad' if ch != '.' and ch not in node else 'active'
        elif s.action == 'addWord':
            w = s.pattern
            for i in range(len(w) + 1): mark[w[:i]] = 'good'
        elif s._sub == 'returned':
            w = s.pattern
            if s.results[-1]:
                for word in s._args['operations']:
                    if word[0] == 'addWord' and fits211(w, word[1]):
                        for i in range(len(word[1]) + 1): mark[word[1][:i]] = 'good'
                        break
    if s._phase == 'start': current = None
    elif s._phase == 'end': current = len(s._args['operations'])
    else: current = len(s.results) - 1 if s._sub == 'returned' else len(s.results)
    return [calls211(s, current), trie211(s, mark)]
def step211(s):
    p, i = s.pattern, s.index
    here = prefix211(s, s._call)
    node = s.root
    for c in here: node = node[c]
    kids = [k for k in node if k != '#']
    at = f'"{here}"' if here else 'the root'
    if i == len(p):
        return (f'The pattern is used up on a node marked as a word end, so "{here}" was really added.' if '#' in node else
                f'The letters "{here}" exist, but only as the start of longer words. No mark means no such word, so the answer here is no.')
    ch = p[i]
    if ch == '.':
        if len(kids) == 1: return f'"." accepts any letter. From {at} only "{kids[0]}" leads on.'
        return f'"." accepts any letter, so try each child of {at} in turn: {", ".join(kids)}. One success is enough.'
    if ch in node:
        if not here and p == 'ba': return f'The root has a child "{ch}", so step down. Every word starting with another letter is skipped at once.'
        if p == 'ba': return f'"{here}" has a child "{ch}" too. Two words run through it, and they are followed as one path.'
        if p == '.ow': return f'"{here}" has a child "{ch}", so this branch is still alive.'
        if not here: return 'The first letter is fixed, so there is only one way to go.'
        return f'Below "{here}" there is a "{ch}". One letter of the pattern, one step down.'
    if not here: return f'No word starts with "{ch}". The search ends at the very first letter, without looking at any stored word.'
    return f'No word continues from "{here}" with "{ch}". This branch is dead, so go back and try another choice.'
def node211(s):
    if s._phase != 'step' or s._sub == 'returned' or not s._call or s._call.name != 'search': return 'hidden'
    here = prefix211(s, s._call)
    return f'after "{here}"' if here else 'root'


def title211(s):
    p, i = s.pattern, s.index
    here = prefix211(s, s._call)
    node = s.root
    for c in here: node = node[c]
    at = f'"{here}"' if here else 'the root'
    if i == len(p): return f'"{here}" ' + ('is a stored word' if '#' in node else 'is not a stored word')
    if p[i] == '.': return f'At {at}: "." can be any child'
    return f'At {at}: ' + (f'follow "{p[i]}"' if p[i] in node else f'no child "{p[i]}"')
def added211(s):
    w = s.pattern
    if not s.results: return 'Each letter is one step down from the root. The last node gets a mark saying a word ends here.'
    if w == 'bad': return 'The path for "ba" already exists, so only the "d" is new. Shared beginnings are stored once.'
    return f'No existing path starts with "{w[0]}", so "{w}" becomes a new branch of its own.'
scene(211, 'fast', view=view,
      plan=['Add a word as a path of letters, mark its end', 'Search by walking down the tree', 'On ".", try every child until one works', 'Out of letters: is this a word end?'],
      intro='Store the words as a tree of letters, so words with the same beginning share a path. A search then follows letters instead of comparing whole words.',
      steps=[step('node["#"]=True', plan=0, tone='move', title=lambda s: f'Add "{s.pattern}"', say=added211),
             step('if index==len(pattern)', plan=lambda s: 3 if s.index == len(s.pattern) else 2 if s.pattern[s.index] == '.' else 1,
                  tone=lambda s: 'bad' if title211(s).find(' no ') >= 0 or 'not a stored' in title211(s) else 'good' if 'is a stored' in title211(s) else 'info',
                  title=title211, calc=lambda s: f'searching "{s.pattern}", position {s.index}', say=step211),
             step('else:results.append(search', expand=lambda s: ['returned'], plan=lambda s: 2 if '.' in s.pattern else 1, tone=lambda s: 'good' if s.results[-1] else 'bad',
                  title=lambda s: f'search "{s.pattern}" returns {s.results[-1]}',
                  say=lambda s: {'pad': 'One missing child settled it.', 'ba': 'Having the path is not enough: only marked nodes count as words.',
                                 '.ow': 'The "b" branch failed and the "c" branch succeeded. Trying one child after another is the whole job of ".".',
                                 'b.d': 'A fixed letter goes straight down one path. Only the "." had to consider the children.'}[s.pattern])],
      facts=lambda s: [('action', 'hidden'), ('index', s.index if s._sub != 'returned' else 'hidden', 'info'), ('pattern', s.pattern, 'info'), ('root', 'hidden'),
                       ('node', node211(s), 'alt'), ('child', 'hidden'), ('key', 'hidden')],
      routine={'for char in pattern:node=node.setdefault': 'inserting the letters of one word; the step shows the whole path added'},
      outro='A search now costs about one step per letter. Only "." can fan out into several branches, and even then words with shared beginnings are walked once.')

# ---------------------------------------------------------------- 307 Range Sum Query - Mutable
example(307, {'nums': [2, 1, 4, 3, 5, 2], 'operations': [['sumRange', 1, 4], ['update', 2, 1], ['sumRange', 1, 4]]}, [13, None, 10])

def calls307(s):
    items = [f'sum {a} to {b}' if k == 'sumRange' else f'set position {a} to {b}' for k, a, b in s._args['operations']]
    res = ['✓' if r is None else r for r in (s.results or [])]
    if s._phase == 'start': cur = None
    elif s._phase == 'end': cur = len(items)
    elif s.action is None: cur = None
    else: cur = len(res) - 1 if s._sub == 'done' or (s.action == 'update' and len(res) > (s._prev.results and len(s._prev.results) or 0)) else len(res)
    return ops('Calls in order', items, current=cur, results=res)
def view(s):
    nums = s.nums
    mark, ptr, win = {}, [], None
    if s._phase == 'step':
        if s.action == 'update': mark, ptr = {s.left: 'good'}, [('changed', s.left, 'good')]
        else:
            win = (s.left, s.right, 'info')
            if s._sub is not None and s._sub != 'done': mark, ptr = {s._sub: 'active'}, [('add', s._sub, 'active')]
    items = [f'sum {a} to {b}' if k == 'sumRange' else f'set position {a} to {b}' for k, a, b in s._args['operations']]
    res = ['✓' if r is None else r for r in (s.results or [])]
    if s._phase == 'start': cur = None
    elif s._phase == 'end': cur = len(items)
    elif s._sub is not None and s._sub != 'done': cur = len(res)
    else: cur = len(res) - 1
    return [ops('Calls in order', items, current=cur, results=res), array('Current values', nums, ptr=ptr, mark=mark, window=win)]
def add307(s):
    i = s._sub
    part = s.nums[s.left:i + 1]
    if len(part) == 1: return f'The range starts at position {s.left}. Add every value from there to position {s.right}, one by one.'
    if i == s.right: return f'Position {i} is the last one in the range.'
    return f'Running total of positions {s.left} to {i}.'
scene(307, 'brute', view=view,
      plan=['Sum: add every value in the range', 'Update: overwrite one value'],
      intro='Two kinds of call arrive in any order: add up a stretch of the list, or change one value. The direct way does exactly what is asked.',
      steps=[step('else:results.append(sum', before=True, expand=lambda s: range(s.left, s.right + 1), plan=0, tone='info',
                  title=lambda s: f'Add the value at position {s._sub}',
                  calc=lambda s: ' + '.join(map(str, s.nums[s.left:s._sub + 1])) + (f' = {sum(s.nums[s.left:s._sub + 1])}' if s._sub > s.left else ''), say=add307),
             step('nums[left]=right;results', plan=1, tone='move', title=lambda s: f'Position {s.left} becomes {s.right}',
                  say='An update is instant: one value is overwritten. Any total worked out earlier is now out of date, and none was kept.')],
      outro=lambda s: f'Answers {s._result[0]} and {s._result[2]}. Updates cost one step, but every sum walks its whole range, which is slow when ranges are long and frequent.')

lowbit = lambda i: i & -i
def blocks307(s, mark, done):
    """Grid: the values, then one row per block showing which positions it covers."""
    n = len(s.nums)
    rows = [list(s.nums) + ['']]
    cells = {}
    for b in range(1, n + 1):
        cover = range(b - lowbit(b), b)
        rows.append([(s.nums[p] if p in cover else '') for p in range(n)] + [s.bit[b] if b <= done else None])
        for p in cover: cells[b, p] = 'info'
        if b in mark:
            for p in list(cover) + [n]: cells[b, p] = mark[b]
    return grid('Each block stores the total of the positions it covers', rows, mark=cells,
                rows_head=['values'] + [f'block {b}' for b in range(1, n + 1)], cols_head=list(range(n)) + ['total'], cell=38)
def view(s):
    mark, done = {}, 0
    n = len(s.nums)
    if s.bit is not None and (s._phase != 'step' or s.action is not None): done = n
    if s._phase == 'step':
        if s._sub and s._sub[0] == 'build': done = s._sub[1]; mark = {done: 'active'}
        elif s._call.name == 'prefix':
            start = s._call.args['index'] + 1
            seen, i = [], start
            while i > 0 and i >= s.index: seen.append(i); i -= lowbit(i)
            mark = {b: 'good' for b in seen}; mark[s.index] = 'active'
        elif s._call.name == 'add':
            i = s._call.args['index'] + 1
            while i <= s.index: mark[i] = 'good'; i += lowbit(i)
            mark[s.index] = 'active'
    items = [f'sum {a} to {b}' if k == 'sumRange' else f'set position {a} to {b}' for k, a, b in s._args['operations']]
    res = ['✓' if r is None else r for r in (s.results or [])]
    if s._phase == 'end': cur = len(items)
    elif s._phase == 'start' or s.action is None: cur = None
    elif s._call.name == 'simulate' and len(res) > len(s._prev.results or []): cur = len(res) - 1
    else: cur = len(res)
    return [ops('Calls in order', items, current=cur, results=res), blocks307(s, mark, done)]
def build307(s):
    b = s._sub[1]
    cover = lowbit(b)
    if b == 1: return 'The blue cells show what a block covers. A block with an odd number covers one position. If its number divides by 2 it covers two, by 4 it covers four.'
    if b == 2: return 'Two divides 2, so block 2 covers two positions: 0 and 1.'
    if b == 3: return 'Block 3 is odd, so it covers just one position.'
    if b == 4: return 'Four divides 4, so this block covers the first four positions at once.'
    if b == 5: return 'Block 5 is odd again: only position 4.'
    return f'{b} divides by 2 but not by 4, so it covers two positions: 4 and 5. Every position is now inside a few blocks.'
def query307(s):
    start = s._call.args['index'] + 1
    b = s.index
    lo, hi = b - lowbit(b), b - 1
    what = f'position {lo}' if lo == hi else f'positions {lo} to {hi}'
    rest = b - lowbit(b)
    if start == 1: return 'This second total is what lies before the range. It is only position 0, held by block 1.'
    if s.results:
        if rest: return f'The same blocks are read as before. Block {b} was not touched by the update.'
        return f'Block {b} already includes the new value, so nothing has to be re-added.'
    if rest: return f'Block {b} supplies {what} in one step. The next block needed is the one ending just before it: block {rest}.'
    return f'Block {b} supplies {what}. That reaches the start of the list, so this running total is complete.'
def upd307(s):
    b = s.index
    nxt = b + lowbit(b)
    head = f'Block {b} covers position {s.left}, so its total must change by the same amount. '
    return head + (f'The next block covering it is block {nxt}.' if nxt <= len(s.nums) else 'No larger block exists, so the update is finished.')
scene(307, 'fast', view=view,
      gap=lambda s: 'Before any call, each value was added into every block covering it. The finished blocks follow one by one.' if any('value' in v for _, v in s._gap) else '',
      plan=['Precompute block totals', 'A sum joins a few whole blocks', 'An update fixes only blocks covering it'],
      intro='Keeping one running total per position would make updates slow. Keep totals of blocks instead, sized by powers of two: a Fenwick tree.',
      steps=[step('results=[]', expand=lambda s: [('build', b) for b in range(1, len(s.nums) + 1)], plan=0, tone='move',
                  title=lambda s: f'Block {s._sub[1]} holds {s.bit[s._sub[1]]}',
                  calc=lambda s: ' + '.join(str(s.nums[p]) for p in range(s._sub[1] - lowbit(s._sub[1]), s._sub[1])) + (f' = {s.bit[s._sub[1]]}' if lowbit(s._sub[1]) > 1 else ''),
                  say=build307),
             step('total+=bit[index]', plan=1, tone='info',
                  title=lambda s: (f'Positions 0 to {s._call.args["index"]}' if s._call.args['index'] else 'Position 0') + f': take block {s.index}',
                  calc=lambda s: f'running total = {s.total}', say=query307),
             step('else:results.append(prefix', plan=1, tone='good', title=lambda s: f'Sum {s.left} to {s.right} is {s.results[-1]}',
                  calc=lambda s: f'{sum(s.nums[:s.right + 1])} − {sum(s.nums[:s.left])} = {s.results[-1]}',
                  say=lambda s: f'Total up to position {s.right}, minus the total before position {s.left}, leaves exactly the range asked for.'),
             step('delta=right-nums[left]', plan=2, tone='move', title=lambda s: f'Position {s.left}: {s.nums[s.left]} becomes {s.right}',
                  calc=lambda s: f'change = {s.right} − {s.nums[s.left]} = {fmt(s.delta)}',
                  say='Block totals only care how much the value changed. Add that difference to each block containing the position, and to no other.'),
             step('bit[index]+=delta', where=lambda s: s.action == 'update', plan=2, tone='good',
                  title=lambda s: f'Block {s.index} drops to {s.bit[s.index]}',
                  calc=lambda s: f'{s.bit[s.index] - s.delta} − {-s.delta} = {s.bit[s.index]}', say=upd307)],
      facts=lambda s: [('action', 'hidden'), ('results', 'hidden'), ('bit', count_dc(s.bit), 'alt'), ('index', s.index, 'info'), ('total', s.total, 'good'),
                       ('delta', s.delta if s.action == 'update' else 'hidden', 'good'), ('left', s.left, 'info'), ('right', s.right, 'info')],
      outro=lambda s: f'Answers {s._result[0]} and {s._result[2]}. A sum or an update touches only about as many blocks as the length has binary digits.')

# ---------------------------------------------------------------- 729 My Calendar I
example(729, {'operations': [[10, 20], [30, 40], [15, 25], [50, 60], [45, 55], [20, 30], [35, 45]]},
        [True, True, False, True, False, True, False])

clash729 = lambda s, b: not (s.end <= b[0] or s.start >= b[1])
def draw729(s, booked, marks, req):
    lo = min(a for a, _ in s._args['operations']); hi = max(b for _, b in s._args['operations'])
    rows = [('Time line', [(lo, hi, 'dim', f'all requests fall in {lo}–{hi}')]),
            ('Booked', [(a, b, marks.get((a, b), 'plain'), f'{a}–{b}') for a, b in booked])]
    rows.append(('New request', [(req[0], req[1], req[2], f'{req[0]}–{req[1]}')] if req else []))
    return intervals('Calendar (end time not included)', rows)
def chips729(s):
    res = s.results or []
    cur = len(s._args['operations']) if s._phase == 'end' else None if s._phase == 'start' else len(res) - (1 if s._sub == 'verdict' else 0)
    return ops('Requests in order (✓ booked, ✗ refused)', [f'{a}–{b}' for a, b in s._args['operations']], current=cur, results=['✓' if r else '✗' for r in res])
def view(s):
    booked = [tuple(b) for b in (s.booked or [])]
    marks, req = {}, None
    if s._phase == 'step':
        ok = s.allowed
        if s._sub and s._sub != 'verdict':
            b = s._sub
            bad = clash729(s, b)
            marks = {b: 'bad' if bad else 'active'}
            req = (s.start, s.end, 'bad' if bad else 'active')
        else:
            req = (s.start, s.end, 'good' if ok else 'bad')
            if ok: marks = {(s.start, s.end): 'good'}
            else: marks = {b: 'bad' for b in booked if clash729(s, b)}
    return [draw729(s, sorted(booked), marks, req), chips729(s)]
def checks729(s):
    out = []
    for b in s.booked:
        out.append(tuple(b))
        if clash729(s, b): break
    return out
def cmp729(s):
    a, b = s._sub
    first = len(s.booked) == 1 and s.start == 30
    if s.end <= a: return f'The request is over by {s.end}, before this booking starts at {a}. No shared time.'
    if s.start >= b:
        if first: return f'Two stretches are apart when one is over before the other starts. This booking ends at {b}, long before {s.start}.'
        if s.start == b: return f'This booking ends at {b}, exactly where the request begins. The end is not included, so they only touch.'
        return f'The booking {a}–{b} is already over when the request starts at {s.start}.'
    return f'Each one starts before the other ends, so they share time from {max(a, s.start)} to {min(b, s.end)}. One clash is enough to refuse.'
def done729(s):
    if not s.allowed: return 'It is refused, and the calendar stays as it was.'
    if len(s.booked) == 1: return 'The calendar is empty, so there is nothing to clash with. Book it.'
    return 'It passed every booking on the list, so it is added.'
scene(729, 'brute', view=view,
      plan=['Take the next request', 'Compare it with every existing booking', 'No clash: add it to the list'],
      intro='Accept a request only if it overlaps nothing already booked. The direct way compares it with every booking.',
      steps=[step('allowed=all', expand=checks729, plan=1, tone=lambda s: 'bad' if clash729(s, s._sub) else 'info',
                  title=lambda s: f'{s.start}–{s.end} against {s._sub[0]}–{s._sub[1]}: ' + ('clash' if clash729(s, s._sub) else 'apart'),
                  calc=lambda s: f'{s.end} ≤ {s._sub[0]}' if s.end <= s._sub[0] else f'{s.start} ≥ {s._sub[1]}' if s.start >= s._sub[1] else f'{s.start} < {s._sub[1]} and {s._sub[0]} < {s.end}',
                  say=cmp729),
             step('results.append(allowed)', expand=lambda s: ['verdict'], plan=2, tone=lambda s: 'good' if s.allowed else 'bad',
                  title=lambda s: f'{s.start}–{s.end} ' + ('is booked' if s.allowed else 'is refused'), say=done729)],
      facts=lambda s: [('=start', s.start, 'info'), ('=end', s.end, 'info'), ('allowed', s.allowed if s._sub == 'verdict' else '–', 'good')] if stepping(s) else [],
      outro='Every request is answered. A request far from all bookings was still compared with each one, because the list is in no useful order.')

def view(s):
    booked = [tuple(b) for b in (s.booked or [])]
    marks, req = {}, None
    if s._phase == 'step':
        new = (s.start, s.end)
        others = [b for b in booked if b != new]
        i = s.index
        near = others[max(0, i - 1):i + 1]
        if s._sub == 'look':
            marks = {b: 'info' for b in near}; req = (s.start, s.end, 'active')
        else:
            req = (s.start, s.end, 'good' if s.allowed else 'bad')
            marks = {b: 'bad' if clash729(s, b) else 'info' for b in near}
            if new in booked: marks[new] = 'good'
    return [draw729(s, booked, marks, req), chips729(s)]
def near729(s):
    before = tuple(s.booked[s.index - 1]) if s.index else None
    after = tuple(s.booked[s.index]) if s.index < len(s.booked) else None
    return before, after
def look729(s):
    before, after = near729(s)
    if not s.booked: return 'The sorted list is empty, so there are no neighbours to check.'
    if before and after: return f'It belongs between {before[0]}–{before[1]} and {after[0]}–{after[1]}. Only these two neighbours can possibly overlap it.'
    if before: return f'It starts after every booking, so only the last one, {before[0]}–{before[1]}, can reach into it.'
    return f'It starts before every booking, so only the first one, {after[0]}–{after[1]}, can collide.'
def verdict729(s):
    before, after = near729(s)
    if before and before[1] > s.start: return f'The booking before it runs until {before[1]}, past the start at {s.start}. Refuse it.'
    if after and s.end > after[0]: return f'The booking after it starts at {after[0]}, before the request ends at {s.end}. Refuse it.'
    if before and after: return f'The earlier one ends by {s.start} and the later one starts no sooner than {s.end}. It fits in the gap.'
    if before: return f'The last booking ends at {before[1]}, no later than {s.start}, so the request fits after it.'
    return 'Nothing is booked yet, so the request is free.'
scene(729, 'fast', view=view,
      plan=['Keep bookings sorted by start time', 'Find where the request would go', 'Check only the neighbour on each side', 'No clash: insert it there'],
      intro='Keep bookings in time order. Then a new request can only collide with its immediate neighbours.',
      steps=[step('index=bisect_left', expand=lambda s: ['look'], plan=1, tone='info',
                  title=lambda s: f'Where would {s.start}–{s.end} go?', calc=lambda s: f'slot {s.index} of {len(s.booked)}', say=look729),
             step('allowed=(index==0', plan=2, tone=lambda s: 'good' if s.allowed else 'bad',
                  title=lambda s: f'{s.start}–{s.end} ' + ('is free' if s.allowed else 'clashes'), say=verdict729),
             step('if allowed:booked.insert', where=lambda s: s.allowed, plan=3, tone='move', title=lambda s: f'Insert {s.start}–{s.end}',
                  say=lambda s: 'It becomes the first booking.' if len(s.booked) == 1 else f'It goes into slot {s.index}, so the list stays sorted and the next request can rely on that.')],
      outro='Binary search finds the slot in a few steps and only two neighbours are checked. Inserting into a plain list still shifts items; a balanced tree would avoid that.')

# ---------------------------------------------------------------- 97 Interleaving String
example(97, {'s1': 'aab', 's2': 'aac', 's3': 'aaacab'}, True)

def split97(s, call):
    """Which word supplied each target letter on the way to this call."""
    by = {c.id: c for c in s._calls}
    path = []
    while call is not None and call.name == 'visit':
        path.append(call); call = by.get(call.parent)
    path.reverse()
    return [1 if b.args['i'] > a.args['i'] else 2 for a, b in zip(path, path[1:])]
def words97(s, used):
    mark = {k: 'info' if w == 1 else 'alt' for k, w in enumerate(used)}
    if s._phase == 'step' and len(used) < len(s.s3): mark[len(used)] = 'active'
    return array('Target (blue: first, purple: second)', list(s._args['s3']), mark=mark, side=True, small=True, index=False)
def view(s):
    if s._phase == 'step':
        used = split97(s, s._call); i, j = s.i, s.j
    elif s._phase == 'end':
        win = [c for c in s._calls if c.name == 'visit' and c.done and c.ret]
        used = split97(s, win[-1]) if win else []
        used = split97(s, max(win, key=lambda c: c.args['i'] + c.args['j'])); i, j = len(s.s1), len(s.s2)
    else:
        used, i, j = [], 0, 0
    return [words97(s, used),
            calltree(f'Letters taken from "{s._args["s1"]}", "{s._args["s2"]}"', s, name=lambda c: f'{c.i},{c.j}', only='visit', skip_root=False,
                     result=lambda c: ('✓', 'good') if c.ret else ('✗', 'bad'))]
def earlier97(s):
    return [c for c in s._calls if c.name == 'visit' and c.id < s._call.id and c.args['i'] == s.i and c.args['j'] == s.j]
def opts97(s):
    i, j = s.i, s.j
    k = i + j
    c = s.s3[k]
    return c, i < len(s.s1) and s.s1[i] == c, j < len(s.s2) and s.s2[j] == c
def say97(s):
    if s.i + s.j == len(s.s3): return 'All six target letters are accounted for, each word used in its own order. That answers True all the way up.'
    c, one, two = opts97(s)
    if earlier97(s): return f'This same pair of counts was already explored and failed. The letters left are identical, yet the search does all of it again.'
    if one and two:
        if s.i + s.j == 0: return f'Both words offer "{c}". Take it from the first word now; if that fails, come back and take it from the second.'
        if s.j == 0: return f'Again both can supply "{c}". The first word is tried first, so this second choice is left waiting.'
        return f'The next "{c}" could come from either side. Try the first word, keep the second in reserve.'
    if one: return f'Only the first word offers "{c}" next.'
    if two: return f'The first word cannot give "{c}", but the second can.'
    return f'The target needs "{c}", and neither word has it next. Dead end: back up to the last choice.'
def title97(s):
    if s.i + s.j == len(s.s3): return 'The whole target is built'
    c, one, two = opts97(s)
    if earlier97(s): return f'State {s.i},{s.j} again'
    return f'Need "{c}": ' + ('either word' if one and two else 'first word' if one else 'second word' if two else 'neither word')
scene(97, 'brute', view=view,
      plan=['Give the next target letter to a word that has it', 'If both can, try one then the other', 'No word can: back up'],
      intro=lambda s: f'Weave "{s._args["s1"]}" and "{s._args["s2"]}" into the target, each keeping its letter order. Try whichever word can give the next letter.',
      steps=[step('if i+j==len(s3)', plan=lambda s: 0 if s.i + s.j == len(s.s3) else 2 if not any(opts97(s)[1:]) else 1 if all(opts97(s)[1:]) else 0,
                  tone=lambda s: 'good' if s.i + s.j == len(s.s3) else 'bad' if not any(opts97(s)[1:]) else 'info',
                  title=title97, calc=lambda s: f'{s.i} from first + {s.j} from second = {s.i + s.j} letter' + ('' if s.i + s.j == 1 else 's'), say=say97)],
      outro='The answer is True. The catch: different choices can lead to the same counts, and everything after them is then searched again. Those counts are all that matter.')

def cell97(s):
    return (s.row, s.col) if s._phase == 'step' and s.row is not None else (0, 0) if s._phase == 'step' else None
def view(s):
    s1, s2, s3 = s.s1 or s._args['s1'], s.s2 or s._args['s2'], s.s3 or s._args['s3']
    m, n = len(s1), len(s2)
    cur = cell97(s)
    done = -1 if s.dp is None or cur is None and s._phase != 'end' else (m + 1) * (n + 1) if s._phase == 'end' else cur[0] * (n + 1) + cur[1]
    rows = [[('✓' if s.dp[r][c] else '✗') if r * (n + 1) + c <= done else None for c in range(n + 1)] for r in range(m + 1)]
    mark, arrows, tmark = {}, [], {}
    if s._phase == 'step':
        r, c = cur
        mark[r, c] = 'good' if s.dp[r][c] else 'bad'
        if r or c:
            tmark[r + c - 1] = 'active'
            if r and s.dp[r - 1][c] and s1[r - 1] == s3[r + c - 1]: arrows.append(((r - 1, c), (r, c), 'info'))
            if c and s.dp[r][c - 1] and s2[c - 1] == s3[r + c - 1]: arrows.append(((r, c - 1), (r, c), 'alt'))
    if s._phase == 'end': mark[m, n] = 'good'
    return [array('Target', list(s3), mark=tmark),
            grid('Can these prefixes build the start of the target?', rows, mark=mark, arrows=arrows,
                 rows_head=['∅ 0'] + [f'+{ch} {k}' for k, ch in enumerate(s1, 1)], cols_head=['∅ 0'] + [f'+{ch} {k}' for k, ch in enumerate(s2, 1)])]
def say97f(s):
    r, c = s.row, s.col
    k = r + c - 1
    ch = s.s3[k]
    up = r > 0 and s.s1[r - 1] == ch
    left = c > 0 and s.s2[c - 1] == ch
    via_up, via_left = up and s.dp[r - 1][c], left and s.dp[r][c - 1]
    if via_up and via_left: return f'"{ch}" can come last from either word, and both smaller cells work. One is enough.'
    if via_up: return f'The last letter "{ch}" comes from the first word, and the cell above already works.'
    if via_left: return f'The last letter "{ch}" comes from the second word, and the cell on the left already works.'
    if up or left: return f'A word does end with "{ch}" here, but what comes before it could not be built.'
    return f'Neither prefix ends with "{ch}", so nothing can supply letter {k + 1} of the target.'
def title97f(s):
    return f'{s.row} of first + {s.col} of second: ' + ('possible' if s.dp[s.row][s.col] else 'impossible')
step97 = dict(plan=1, tone=lambda s: 'good' if s.dp[s.row][s.col] else 'bad', title=title97f, say=say97f,
              calc=lambda s: f'target letter {s.row + s.col} is "{s.s3[s.row + s.col - 1]}"')
scene(97, 'fast', view=view,
      gap=lambda s: 'The loop also passes the empty-and-empty cell. It is already ✓ and has nothing before it.',
      plan=['Empty plus empty builds the empty start', 'A cell works if a smaller cell plus one letter does', 'Read the bottom-right cell'],
      intro='Only the number of letters taken from each word matters, not the order they were chosen in. So answer each pair of counts once, in a table.',
      steps=[step('dp[0][0]=True', plan=0, tone='good', title='Nothing from either word', say='Using no letters builds an empty start of the target. Every other cell grows from this one.'),
             step('dp[row][col]|=dp[row-1][col]', where=lambda s: s.col == 0, **step97),
             step('dp[row][col]|=dp[row][col-1]', **step97)],
      outro='The bottom-right cell is ✓, so the answer is True. Each pair of counts was answered once from at most two neighbours.')

# ---------------------------------------------------------------- 120 Triangle
example(120, {'triangle': [[2], [3, 4], [6, 5, 1], [4, 8, 7, 2]]}, 9)

def draw120(tri, label, mark, sub, edges=None, height=330):
    n = len(tri)
    nodes = [(r, c) for r in range(n) for c in range(r + 1)]
    pos = {(r, c): (.5 + (c - r / 2) / n * 1.25, r / (n - 1)) for r, c in nodes}
    return graph(label, nodes, [(a, (a[0] + d, a[1] + e)) for a in nodes if a[0] < n - 1 for d, e in ((1, 0), (1, 1))], names={v: tri[v[0]][v[1]] for v in nodes},
                 pos=pos, mark=mark, sub=sub, edge_mark=edges, height=height)
def best120(tri, r, c):
    return tri[r][c] + (min(best120(tri, r + 1, c), best120(tri, r + 1, c + 1)) if r < len(tri) - 1 else 0)
def pick120(tri, r, c):
    return (r + 1, c) if best120(tri, r + 1, c) <= best120(tri, r + 1, c + 1) else (r + 1, c + 1)
def path120(tri):
    mark, edges, v = {(0, 0): 'good'}, {}, (0, 0)
    while v[0] < len(tri) - 1:
        w = pick120(tri, *v); edges[v, w] = 'good'; mark[w] = 'good'; v = w
    return mark, edges
def view(s):
    tri = s._args['triangle']
    sub, mark, edges = {}, {}, {}
    for c in s._calls:
        if c.name == 'visit' and c.done: sub[c.args['row'], c.args['col']] = c.ret
    if s._phase == 'step':
        r, c = s.row, s.col
        sub[r, c] = s._ret
        kids = [(r + 1, c), (r + 1, c + 1)]
        mark = {(r, c): 'active', **{k: 'info' for k in kids}}
        w = pick120(tri, r, c); mark[w] = 'good'; edges = {((r, c), w): 'good'}
    if s._phase == 'end': mark, edges = path120(tri)
    return [draw120(tri, 'Number beside each circle: cheapest path down from it', mark, sub, edges)]
def say120(s):
    r, c, t = s.row, s.col, s.triangle
    a, b = best120(t, r + 1, c), best120(t, r + 1, c + 1)
    seen = any(x.id < s._call.id and x.done and x.args['row'] == r and x.args['col'] == c for x in s._calls if x.name == 'visit')
    if seen: return f'This spot is reachable from two parents, so it is solved a second time. Same spot, same answer: {s._ret}.'
    if r == 2 and c == 0: return f'Both numbers below were walked to. From {t[r][c]}, the cheaper way down costs {min(a, b)} more.'
    if r == 0: return f'The top sees totals of {a} and {b} below it. Note that 3 looked smaller than 4, yet leads to the dearer side.'
    if r == 1: return f'Its two children offer {a} and {b}. Add the cheaper one to {t[r][c]}.'
    return f'Below it the choices cost {a} and {b}. Keep {min(a, b)} and add {t[r][c]}.'
scene(120, 'brute', view=view,
      plan=['From each number, try both numbers below', 'Keep the cheaper of the two totals', 'Add the number itself'],
      intro='Walk from the top to the bottom, stepping to one of the two numbers below, and make the sum as small as possible. Picking the smaller neighbour each time can fail, so try every path.',
      steps=[step('return triangle[row][col]+min', plan=1, tone='info', title=lambda s: f'Best from {s.triangle[s.row][s.col]} down: {s._ret}',
                  calc=lambda s: f'{s.triangle[s.row][s.col]} + min({best120(s.triangle, s.row + 1, s.col)}, {best120(s.triangle, s.row + 1, s.col + 1)}) = {s._ret}', say=say120)],
      outro=lambda s: f'The cheapest path sums to {s._result}. But spots shared by two routes were worked out again on each of them.')

def view(s):
    tri = s._args['triangle']; n = len(tri)
    dp = s.dp if s.dp is not None else []
    sub, mark, edges, amark = {}, {}, {}, {}
    if s.dp is not None:
        sub = {(n - 1, c): tri[-1][c] for c in range(n)}
        r, c = s.row, s.col
        if s._phase == 'step' and s.number is not None:
            for rr in range(n - 2, r - 1, -1):
                for cc in range(rr + 1 if rr > r else c + 1): sub[rr, cc] = best120(tri, rr, cc)
            w = pick120(tri, r, c)
            mark = {(r, c): 'active', (r + 1, c): 'info', (r + 1, c + 1): 'info', w: 'good'}
            edges = {((r, c), w): 'good'}
            amark = {c: 'active', c + 1: 'info'}
    if s._phase == 'end':
        sub = {(r, c): best120(tri, r, c) for r in range(n) for c in range(r + 1)}
        mark, edges = path120(tri); amark = {0: 'good'}
    return [draw120(tri, 'Number beside each circle: cheapest path down from it', mark, sub, edges, 312),
            array('One working list, one slot per column', dp, mark=amark)]
def old120(s):
    t, r, c = s.triangle, s.row, s.col
    return best120(t, r + 1, c), best120(t, r + 1, c + 1)
def say120f(s):
    t, r, c = s.triangle, s.row, s.col
    a, b = old120(s)
    if r == 2 and c == 0: return f'The slots still hold the row below. {t[r][c]} can step onto slot 0 or slot 1, so take the cheaper, {min(a, b)}.'
    if r == 2 and c == 1: return f'Slot 0 is already overwritten, but it is never needed again. {t[r][c]} reads slots 1 and 2.'
    if r == 2: return f'The row of three is finished. Its slots now answer "cheapest way down from here".'
    if r == 1: return f'No need to walk any deeper: {a} and {b} already summarise everything below {t[r][c]}.'
    return f'One choice remains at the top: {a} on the left or {b} on the right.'
scene(120, 'fast', view=view,
      plan=['Start with the bottom row as the answers', 'Go up: number plus the cheaper answer below', 'The top slot is the result'],
      intro='Solve from the bottom up. On the last row the cheapest way down is just the number itself, and each row above needs only the answers directly below.',
      steps=[step('dp=triangle[-1][:]', plan=0, tone='move', title='Copy the bottom row', say='From a bottom number there is nowhere left to go, so its cost is itself.'),
             step('dp[col]=number+min', plan=1, tone='good', title=lambda s: f'{s.number} now costs {s.dp[s.col]}',
                  calc=lambda s: f'{s.number} + min({old120(s)[0]}, {old120(s)[1]}) = {s.dp[s.col]}', say=say120f)],
      outro=lambda s: f'The top slot holds {s._result}. Each number was handled exactly once, using a list only as long as the bottom row.')

# ---------------------------------------------------------------- 221 Maximal Square
example(221, {'matrix': [['1', '0', '1', '1', '1'], ['1', '1', '1', '1', '1'], ['0', '1', '1', '1', '1']]}, 9)

def square221(r, c, k): return [(i, j) for i in range(r, r + k) for j in range(c, c + k)]
def view(s):
    m = s._args['matrix']
    mark, ptr = {}, []
    if s._phase == 'step':
        r, c, k = s.row, s.col, s.side
        for i, j in square221(r, c, k): mark[i, j] = 'good' if s._branch else 'info' if m[i][j] == '1' else 'bad'
        ptr = [('corner', (r, c), 'active')]
    if s._phase == 'end': mark = {q: 'good' for q in square221(0, 2, 3)}
    return [grid('Matrix: test squares by their top-left corner', m, mark=mark, ptr=ptr)]
best221 = lambda s: max(s.best or 0, s.side if s._branch else 0)
def say221(s):
    m, r, c, k = s.matrix, s.row, s.col, s.side
    room = min(s.rows - r, s.cols - c)
    if not s._branch:
        zero = next((i, j) for i, j in square221(r, c, k) if m[i][j] != '1')
        where = f'row {zero[0]}, column {zero[1]}'
        if k == 1: return f'The corner itself is a 0, at {where}, so no square can start here.'
        return f'The {k} by {k} square takes in the 0 at {where}. A larger one would contain it too, so stop growing from this corner.'
    if k < room: return f'The corner at row {r}, column {c} holds a 1, so try side 2 next.' if k == 1 else f'All {k * k} cells from row {r}, column {c} are 1s. Grow to side {k + 1}.'
    if k == 1: return f'The corner at row {r}, column {c} is a 1, and the edge of the matrix leaves no room to grow.'
    return f'Every cell of this {k} by {k} square is a 1, and the matrix ends before it can grow further.'
scene(221, 'brute', view=view,
      plan=['Pick a top-left corner', 'Grow the square one size at a time', 'Stop at the first 0 and keep the best side'],
      intro='Find the biggest square made only of 1s. The direct way: from every corner, keep growing a square and check all its cells each time.',
      steps=[step('if all(', plan=lambda s: 1 if s._branch else 2, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Corner {s.row},{s.col}: ' + (f'side {s.side} fits' if s._branch else f'side {s.side - 1} is the limit' if s.side > 1 else 'nothing here'),
                  calc=lambda s: f'largest side from here: {s.side if s._branch else s.side - 1}', say=say221)],
      facts=lambda s: [('rows', 'hidden'), ('cols', 'hidden'), ('best', best221(s) if stepping(s) else s.best, 'good')],
      outro=lambda s: f'The largest square has side 3, so the area is {s._result}. Overlapping squares re-read the same cells again and again.')

def view(s):
    m = s._args['matrix']; R, C = len(m), len(m[0])
    r = c = None
    if s._phase == 'step' and s.row is not None and s.col is not None: r, c = s.row - 1, s.col - 1
    done = R * C if s._phase == 'end' else -1 if r is None else r * C + c
    rows = [[s.dp[i + 1][j + 1] if i * C + j <= done else None for j in range(C)] for i in range(R)]
    mm, dm, arrows = {}, {}, []
    if r is not None:
        one = m[r][c] == '1'
        mm[r, c] = 'active'; dm[r, c] = 'good' if one else 'bad'
        if one:
            for a, b in ((r - 1, c), (r, c - 1), (r - 1, c - 1)):
                if a >= 0 and b >= 0: dm[a, b] = 'info'; arrows.append(((a, b), (r, c), 'info'))
    if s._phase == 'end':
        mm = {q: 'good' for q in square221(0, 2, 3)}; dm = {(2, 4): 'good'}
    return [grid('Matrix', m, mark=mm, side=True), grid('Side of the largest square ending at each cell', rows, mark=dm, arrows=arrows)]
def three221(s):
    r, c, d = s.row, s.col, s.dp
    return d[r - 1][c], d[r][c - 1], d[r - 1][c - 1]
def say221f(s):
    r, c = s.row - 1, s.col - 1
    up, left, diag = three221(s)
    v = s.dp[s.row][s.col]
    if r == 0 or c == 0: return 'On the top row or left column there is nothing beyond the edge, so a 1 makes a square of side 1.' if (r, c) in ((0, 0), (0, 2)) else f'Still on an edge: the square ending at row {r}, column {c} is just this cell.'
    if v == 1: return f'Above reads {up}, left reads {left}, diagonal reads {diag}. A 0 among them means no 2 by 2 square closes here.'
    if up == left == diag: return f'All three neighbours reach side {up}. Together with this cell they close a square of side {v}.'
    return f'The neighbours reach {up}, {left} and {diag}. The smallest, {min(up, left, diag)}, limits the square: side {v}.'
scene(221, 'fast', view=view,
      plan=['A 0 ends no square', 'A 1 extends the smallest of three neighbours', 'The largest side, squared, is the area'],
      intro='Turn the question around: what is the largest square whose bottom-right corner is this cell? The answer comes from the three cells before it.',
      steps=[step('if matrix[row-1][col-1]=="1"', where=lambda s: not s._branch, plan=0, tone='bad', title=lambda s: f'Row {s.row - 1}, column {s.col - 1} is a 0',
                  say=lambda s: 'No square of 1s can have a 0 as its corner, so the table records 0.' if (s.row, s.col) == (1, 2) else 'This 0 gets side 0. It will also hold back any square that touches it.'),
             step('best=max', plan=1, tone='good', title=lambda s: f'Row {s.row - 1}, column {s.col - 1}: side {s.dp[s.row][s.col]}',
                  calc=lambda s: f'1 + min({three221(s)[0]}, {three221(s)[1]}, {three221(s)[2]}) = {s.dp[s.row][s.col]}', say=say221f)],
      facts=lambda s: [('rows', 'hidden'), ('cols', 'hidden')] +
                      ([('row', f'{s.row} (cell {s.row - 1})', 'info'), ('col', f'{s.col} (cell {s.col - 1})', 'info')] if stepping(s) and s.row and s.col else []),
      outro=lambda s: f'The largest side is 3, so the area is {s._result}. Each cell was computed once from three neighbours.')

# ---------------------------------------------------------------- 377 Combination Sum IV
def seq377(s, call):
    by = {c.id: c for c in s._calls}
    path = []
    while call is not None and call.name == 'visit':
        path.append(call.args['remaining']); call = by.get(call.parent)
    path.reverse()
    return [a - b for a, b in zip(path, path[1:])]
def view(s):
    found = [' + '.join(map(str, seq377(s, c))) for c in s._calls if c.name == 'visit' and c.args['remaining'] == 0]
    return [calltree('Each box: amount still to make → ways found', s, name=lambda c: str(c.remaining), only='visit', skip_root=False,
                     result=lambda c: (f'{c.ret}', 'good' if c.args['remaining'] == 0 else 'done') if c.args['remaining'] else ('✓', 'good')),
            chips('Ordered sums found', found, mark={len(found) - 1: 'good'} if s._phase == 'step' and s.remaining == 0 else {}, empty='none yet')]
def again377(s): return any(c.name == 'visit' and c.id < s._call.id and c.args['remaining'] == s.remaining for c in s._calls)
def say377(s):
    r = s.remaining
    if r == 0:
        seq = ' + '.join(map(str, seq377(s, s._call)))
        n = sum(c.name == 'visit' and c.args['remaining'] == 0 for c in s._calls)
        if n == 1: return f'Nothing is left, so {seq} is one way. Count 1 and back up.'
        if seq == '2 + 1 + 1': return f'{seq} counts separately from 1 + 1 + 2: order matters here.'
        return f'{seq} reaches the target exactly. That makes {n}.'
    if again377(s):
        times = sum(c.name == 'visit' and c.id <= s._call.id and c.args['remaining'] == r for c in s._calls)
        nth = {2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth'}.get(times, 'next')
        return f'This is the {nth} time the amount {r} is being solved, and its count of ways cannot have changed.'
    if s._call.id == 1: return f'Choose what the first number is: {", ".join(str(x) for x in s.nums if x <= r)}. Each choice leaves a smaller amount to make.'
    fits = [str(x) for x in s.nums if x <= r]
    return f'{r} is left. The next number can be {", ".join(fits)}.' if len(fits) > 1 else f'Only a 1 fits into {r}.'
scene(377, 'brute', view=view,
      plan=['Try every number as the next one', 'Nothing left: that is one way', 'Add up the ways from all choices'],
      intro=lambda s: f'Count the ordered ways to add up to {s.target} using {", ".join(map(str, s.nums))}, each usable any number of times. Build the sum one number at a time.',
      steps=[step('if remaining==0', plan=lambda s: 1 if s.remaining == 0 else 0, tone=lambda s: 'good' if s.remaining == 0 else 'bad' if again377(s) else 'info',
                  title=lambda s: 'One complete way' if s.remaining == 0 else f'{s.remaining} still to make' + (', again' if again377(s) else ''), say=say377)],
      facts=lambda s: [('target', s.target, 'info')],
      outro=lambda s: f'{s._result} ordered ways. The same leftover amount was solved many times, although its number of ways never changes.')

def view(s):
    dp = s.dp
    t = s._args['target']
    vals = [None] * (t + 1)
    mark, arcs = {}, []
    if dp is not None:
        upto = t if s._phase == 'end' else s.total if s._phase == 'step' and s.total is not None else 0
        vals = [dp[i] if i <= upto else None for i in range(t + 1)]
        if s._phase == 'step' and s.total is not None:
            mark = {s.total: 'active', s.total - s.number: 'info'}
            arcs = [(s.total - s.number, s.total, 'info', f'+{s.number}')]
    if s._phase == 'end': mark = {t: 'good'}
    return [array('Number of ordered ways to make each total', vals, mark=mark, arcs=arcs),
            chips('Allowed numbers', s._args['nums'], mark={s._args['nums'].index(s.number): 'active'} if s._phase == 'step' and s.number is not None else {})]
def say377f(s):
    t, x = s.total, s.number
    prev = s.dp[t - x]
    if t == x: return f'Using {x} on its own is one new way: it follows the empty sum.'
    if t == 1: return 'The only way to make 1 is to use a 1.'
    if x == 1: return f'Ways that end in 1: put a 1 after each of the {prev} ways to make {t - 1}.' if prev > 1 else f'Put a 1 after the single way to make {t - 1}.'
    if x == 2: return f'Ways that end in 2: put a 2 after each way to make {t - 2}. That adds {prev}.'
    return f'Ways that end in 3 come from total {t - 3}. That completes total {t}.'
def gap377(s):
    t = s._prev.total
    big = [str(v['number']) for _, v in s._gap if 'number' in v and v['number'] > t]
    return f'Too big to be the last number of total {t}: {" and ".join(big)}. Nothing is added.' if big else ''


scene(377, 'fast', view=view, gap=gap377,
      plan=['Total 0 has one way: use nothing', 'Group the ways by their last number', 'Add the counts for the smaller totals'],
      intro='Every ordered sum ends in some last number. Remove it and an ordered sum of a smaller total remains, so count small totals first and reuse them.',
      steps=[step('dp[0]=1', plan=0, tone='good', title='One way to make 0', say='Choosing nothing is a single, valid way. It is the seed for every other count.'),
             step('dp[total]+=dp[total-number]', plan=2, tone='info', title=lambda s: f'Total {s.total}, last number {s.number}',
                  calc=lambda s: f'{s.dp[s.total] - s.dp[s.total - s.number]} + {s.dp[s.total - s.number]} = {s.dp[s.total]}', say=say377f)],
      facts=lambda s: [('target', s.target, 'info')],
      outro=lambda s: f'{s._result} ways to make {len(s.dp) - 1}. Each total was built once from at most three earlier totals.')

# ---------------------------------------------------------------- 474 Ones and Zeroes
example(474, {'strs': ['0001', '10', '1', '0'], 'm': 3, 'n': 2}, 3)

count474 = lambda k, unit: f'{k} {unit}' + ('' if k == 1 else 's')
cost474 = lambda w: f'{w.count("0")} zero' + ('' if w.count('0') == 1 else 's') + f', {w.count("1")} one' + ('' if w.count('1') == 1 else 's')
def view(s):
    mark = {}
    if s._phase == 'step':
        ok = s.zeros <= s.m and s.ones <= s.n
        mark = {i: 'good' if ok else 'bad' for i in range(len(s.strs)) if s.mask & (1 << i)}
    if s._phase == 'end': mark = {i: 'good' for i in (1, 2, 3)}
    return [array('Words (highlighted: this group)', s._args['strs'], mark=mark)]
def say474(s):
    ok = s.zeros <= s.m and s.ones <= s.n
    group = ', '.join(f'"{w}"' for w in s.chosen)
    if not ok:
        over = 'zeros and too many ones' if s.zeros > s.m and s.ones > s.n else 'zeros' if s.zeros > s.m else 'ones'
        return f'{group} need{"s" if len(s.chosen) == 1 else ""} too many {over}, so this group is rejected.'
    if len(s.chosen) > (s._prev.best or 0): return f'This group fits the budget and has {len(s.chosen)} word{"s" if len(s.chosen) > 1 else ""}, more than any before.'
    return f'{group} fit{"s" if len(s.chosen) == 1 else ""}, but {len(s.chosen)} word{"s do" if len(s.chosen) > 1 else " does"} not beat {s.best}.'
scene(474, 'brute', view=view,
      gap=lambda s: 'First came the empty group. It costs nothing and holds 0 words, so it sets no new best.',
      plan=['Form every possible group of words', 'Count its zeros and ones', 'Within budget: keep the largest size'],
      intro=lambda s: f'Pick as many words as possible while using at most {s.m} zeros and {s.n} ones in total. The direct way checks every group.',
      steps=[step('if zeros<=m and ones<=n', where=lambda s: s.mask > 0, plan=lambda s: 2 if s.zeros <= s.m and s.ones <= s.n else 1,
                  tone=lambda s: 'good' if s.zeros <= s.m and s.ones <= s.n else 'bad',
                  title=lambda s: f'Group of {len(s.chosen)}: ' + ('fits' if s.zeros <= s.m and s.ones <= s.n else 'over budget'),
                  calc=lambda s: f'zeros {s.zeros} of {s.m}, ones {s.ones} of {s.n}', say=say474)],
      facts=lambda s: [('mask', picks(s.mask), 'alt'), ('best', max(s.best or 0, len(s.chosen) if stepping(s) and s.zeros <= s.m and s.ones <= s.n else 0), 'good')],
      outro=lambda s: f'At most {s._result} words. But every possible group of words was built, even those far over the limit.')

def view(s):
    strs = s._args['strs']
    m, n = s._args['m'], s._args['n']
    dp = s.dp if s.dp is not None else [[0] * (n + 1) for _ in range(m + 1)]
    cur = strs.index(s.word) if s._phase == 'step' and s.word is not None else None
    mark, arrows = {}, []
    if s._sub == 'cell':
        a, b = s.row - s.zeros, s.col - s.ones
        mark = {(s.row, s.col): 'good', (a, b): 'info'}
        arrows = [((a, b), (s.row, s.col), 'info')]
    if s._phase == 'end': mark = {(m, n): 'good'}
    return [array('Words, taken one at a time', strs, ptr=[('now', cur, 'active')],
                  mark={**{i: 'done' for i in range(len(strs) if s._phase == 'end' else cur or 0)}, **({cur: 'active'} if cur is not None else {})}),
            grid('Most words for each budget: rows zeros, columns ones', dp, mark=mark, arrows=arrows,
                 rows_head=[count474(i, 'zero') for i in range(m + 1)], cols_head=[count474(i, 'one') for i in range(n + 1)])]
def take474(s):
    w = s.word
    if w == '0001': return 'It needs the whole zero budget. Only budgets that can pay for it may change.'
    if w == '10': return 'Every budget with at least one zero and one one is a candidate.'
    if w == '1': return 'This word costs no zeros, so even the 0 zeros row can use it.'
    return 'This word costs no ones. Budgets with at least one zero are checked.'
def cell474(s):
    a, b = s.row - s.zeros, s.col - s.ones
    rest = s.dp[a][b]
    here = f'{count474(s.row, "zero")}, {count474(s.col, "one")}'
    left = f'{count474(a, "zero")} and {count474(b, "one")}'
    was = s._prev.dp[s.row][s.col]
    if s.dp[s.row][s.col] == was: return f'At {here}, taking "{s.word}" gives 1 + {rest}. That does not beat the {was} already there.'
    if rest == 0: return f'At {here}, no earlier word fits in the {left} left over, so the cell holds just "{s.word}".'
    return f'Pay for "{s.word}". The {left} left over already hold {count474(rest, "word")}, so take that and add one.'
scene(474, 'fast', view=view,
      plan=['Take one word and count its cost', 'Visit budgets from large to small', 'Keep the better of skip and take'],
      intro='Keep, for every smaller budget, the most words that fit. Then add the words one by one: each either stays out or takes its cost and builds on a smaller budget.',
      steps=[step('ones=len(word)-zeros', plan=0, tone='move', title=lambda s: f'Consider "{s.word}"', calc=lambda s: cost474(s.word), say=take474),
             step('dp[row][col]=max', expand=lambda s: ['cell'], plan=2, tone=lambda s: 'good' if s.dp != s._prev.dp else 'info',
                  title=lambda s: f'Budget {count474(s.row, "zero")}, {count474(s.col, "one")}: ' + (f'now {s.dp[s.row][s.col]}' if s.dp != s._prev.dp else f'stays {s.dp[s.row][s.col]}'),
                  calc=lambda s: f'max({s._prev.dp[s.row][s.col]}, 1 + {s.dp[s.row - s.zeros][s.col - s.ones]}) = {s.dp[s.row][s.col]}', say=cell474)],
      facts=lambda s: [('m', 'hidden'), ('n', 'hidden'), ('word', 'hidden'), ('zeros', s.zeros, 'info'), ('ones', s.ones, 'info'),
                       ('row', s.row if s._sub == 'cell' else 'hidden', 'info'), ('col', s.col if s._sub == 'cell' else 'hidden', 'info')],
      outro=lambda s: f'The full budget holds {s._result} words. Budgets were visited from large to small so the smaller cell read was still from before this word, never using a word twice.')

# ---------------------------------------------------------------- 376 Wiggle Subsequence
example(376, {'nums': [1, 4, 6, 3, 3, 5]}, 4)

def leftmost376(nums, values):
    out, at = [], 0
    for v in values:
        at = nums.index(v, at); out.append(at); at += 1
    return out
def wiggles376(c):
    d = [b - a for a, b in zip(c, c[1:])]
    return all(d) and all(a * b < 0 for a, b in zip(d, d[1:]))
def heights376(label, nums, mark, ptr=None):
    return bars(label, nums, mark=mark, ptr=ptr)
def view(s):
    nums = s._args['nums']
    mark = {}
    if s._phase == 'step':
        ok = wiggles376(s.candidate)
        mark = {i: 'dim' for i in range(len(nums))}
        mark.update({i: 'good' if ok else 'bad' for i in leftmost376(nums, s.candidate)})
    if s._phase == 'end': mark = {i: 'good' if i in (0, 1, 3, 5) else 'dim' for i in range(len(nums))}
    return [heights376('Values (the chosen ones are coloured)', nums, mark)]
def shape376(c): return ', '.join(map(str, c))
def why376(s):
    c = s.candidate
    d = [b - a for a, b in zip(c, c[1:])]
    if wiggles376(c):
        if len(c) == 2: return f'Any two different values count: one rise or one fall. So length 2 is possible.'
        if len(c) == 3: return f'{shape376(c)} goes up and then down, so the turns alternate. Length 3 is possible.'
        return f'{shape376(c)} goes up, down, up. Every step reverses the one before, so length {len(c)} is possible.'
    if 0 in d: return f'{shape376(c)} contains a flat step between equal values. A flat step is neither up nor down, so it fails.'
    return f'{shape376(c)} takes two steps in the same direction, so it is not a wiggle.'
def keep376(s):
    c = tuple(s.candidate)
    nums = s.nums
    from itertools import combinations
    ordered = [x for x in combinations(nums, len(c))]
    good = [x for x in ordered if wiggles376(x)]
    if wiggles376(c): return good and c == good[0]
    return c == ordered[0] and len(c) >= 3
def gap376(s):
    from itertools import combinations
    every = [c for n in range(2, len(s.nums) + 1) for c in combinations(s.nums, n)]
    at = lambda st: every.index(tuple(st.candidate)) if st is not None and st.candidate is not None else -1
    skipped = every[at(s._prev) + 1:at(s) if s._phase != 'end' else len(every)]
    if not skipped: return ''
    ok = [len(c) for c in skipped if wiggles376(c)]
    tail = f'{len(ok)} wiggle, none longer than {max(ok)}, already found.' if ok else 'none of them wiggles.'
    return f'{len(skipped)} other choices were tested: ' + tail


scene(376, 'brute', view=view, gap=gap376,
      plan=['Choose any values, keeping their order', 'Check that the steps alternate up and down', 'Keep the longest choice that passes'],
      intro='A wiggle goes up, down, up, down. Find the most values that can be kept, in order, so that they wiggle. The direct way tests every choice.',
      steps=[step('if all(differences)', where=lambda s: keep376(s) and s.candidate != s._prev.candidate, plan=1, tone=lambda s: 'good' if wiggles376(s.candidate) else 'bad',
                  title=lambda s: f'Length {s.length}: ' + ('found a wiggle' if wiggles376(s.candidate) else 'first choice fails'),
                  calc=lambda s: 'steps: ' + ' '.join('↑' if b > a else '↓' if b < a else '=' for a, b in zip(s.candidate, s.candidate[1:])), say=why376)],
      facts=lambda s: [('best', len(s.candidate) if stepping(s) and wiggles376(s.candidate) else s.best, 'good')] +
                      ([('candidate', ', '.join(map(str, s.candidate)), 'info'), ('differences', ', '.join(map(fmt, s.differences)), 'info')] if stepping(s) else []),
      outro=lambda s: f'The longest wiggle keeps {s._result} values. Only the telling choices were shown: every value could be kept or skipped.')

def view(s):
    nums = s._args['nums']
    i = s.index
    mark, ptr = {}, []
    if s._phase == 'step' and i is not None:
        ptr = [('now', i, 'active'), ('before', i - 1, 'info')]
    if s._phase == 'end': mark = {k: 'good' if k in (0, 1, 3, 5) else 'dim' for k in range(len(nums))}
    return [bars('Values (at the end: one longest wiggle)', nums, mark=mark, ptr=ptr)]
def say376(s):
    i = s.index
    a, b = s.nums[i - 1], s.nums[i]
    old_up, old_down = (s._prev.up or 1), (s._prev.down or 1)
    if b > a:
        if i == 1: return f'A rise from {a} to {b}. It can follow any wiggle that ended on a fall, including the single first value. So "ends rising" becomes {s.up}.'
        if s.up == old_up: return f'Another rise. Ending on {b} is as good as ending on {a} and no worse for a later fall, but it adds no length.'
        return f'A rise after a fall: a real turn. The best wiggle ending on a fall has {old_down}, so a rising one now has {s.up}.'
    if b < a: return f'A fall from {a} to {b}. It extends the best wiggle that ended rising, of length {old_up}, giving {s.down}.'
    return f'{a} to {b} is flat: no direction at all. Neither count may change.'
def step376(s):
    a, b = s.nums[s.index - 1], s.nums[s.index]
    return f'{a} → {b}: ' + ('up' if b > a else 'down' if b < a else 'flat')
base376 = dict(say=say376, title=step376)
scene(376, 'fast', view=view,
      plan=['Track the best length ending on a rise', 'And the best ending on a fall', 'Each new direction extends the other one'],
      intro='Only the direction of each step matters. Keep two numbers: the longest wiggle so far that ends going up, and the longest that ends going down.',
      steps=[step('if nums[index]>nums[index-1]', where=lambda s: s.nums[s.index] == s.nums[s.index - 1], plan=2, tone='bad', **base376),
             step('up=down+1', plan=2, tone='good', calc=lambda s: f'ends rising = {s.down} + 1 = {s.up}', **base376),
             step('down=up+1', plan=2, tone='good', calc=lambda s: f'ends falling = {s.up} + 1 = {s.down}', **base376)],
      outro=lambda s: f'The larger of the two is {s._result}. One pass and two numbers replace testing every choice.')

# ---------------------------------------------------------------- 659 Split Array into Consecutive Subsequences
example(659, {'nums': [1, 2, 3, 3, 4, 5, 6]}, True)

def view659g(s):
    nums = s._args['nums']
    mark, ptr = {}, []
    if s._phase == 'step' and s.index is not None:
        i = s.index
        mark = {k: 'done' for k in range(i if i < len(nums) else len(nums))}
        if i < len(nums): mark[i] = 'active'; ptr = [('next', i, 'active')]
    groups = s.groups or []
    rows = [[f'group {k + 1}', ', '.join(map(str, g)), len(g)] for k, g in enumerate(groups)]
    end = s._phase == 'step' and s.index == len(nums)
    return [array('Numbers to place, in order', nums, ptr=ptr, mark=mark),
            table('Groups built so far', ['group', 'run', 'length'], rows, mark={k: 'good' if len(g) >= 3 else 'bad' for k, g in enumerate(groups)} if end or s._phase == 'end' else {})]
def enter659(s):
    i = s.index
    nums = s.nums
    if i == len(nums):
        short = [g for g in s.groups if len(g) < 3]
        if not short: return 'Everything is placed and each run has at least three numbers. The split works.'
        bad = ', '.join('[' + ', '.join(map(str, g)) + ']' for g in short[:-1]) + (' and ' if len(short) > 1 else '') + '[' + ', '.join(map(str, short[-1])) + ']'
        return f'Everything is placed, but {bad} ' + ('has fewer than three numbers. Undo the latest choice and try the next one.' if len(short) == 1 else ('both' if len(short) == 2 else 'all') + ' fall short of three numbers. Back up again.')
    x = nums[i]
    fits = [g for g in s.groups if g[-1] + 1 == x]
    before = s._prev.index
    if before is not None and i <= before:
        y = nums[i - 1]; g = [g for g in s.groups if g[-1] == y][-1]
        where = 'starts its own run' if len(g) == 1 else 'joins the run ' + ', '.join(map(str, g[:-1]))
        return f'Back up: every split that followed the earlier place for {y} failed. Now {y} {where} instead, and {x} comes next.'
    if not s.groups: return f'There are no runs yet, so {x} must start one.'
    if len(fits) > 1: return f'{x} could extend more than one run. Try them in turn.'
    if fits: return f'{x} can continue the run ending in {x - 1}. Try that first; starting a new run is kept in reserve.'
    return f'No run ends in {x - 1}, so {x} has to start a new one.'
def title659(s):
    if s.index == len(s.nums): return 'Check: ' + ('all runs are long enough' if all(len(g) >= 3 for g in s.groups) else 'a run is too short')
    return f'Place {s.nums[s.index]}'
scene(659, 'brute', view=view659g,
      gap=lambda s: 'Other runs were looked at too. They do not end one below the number, so they cannot take it.',
      plan=['Take numbers in order', 'Extend a run that ends one below, or start one', 'At the end every run needs 3 or more', 'Otherwise undo and try another choice'],
      intro='Split the sorted numbers into runs of consecutive values, each at least 3 long. The direct way tries every possible home for every number.',
      steps=[step('if index==len(nums)', plan=lambda s: 2 if s.index == len(s.nums) else 1, tone=lambda s: ('good' if all(len(g) >= 3 for g in s.groups) else 'bad') if s.index == len(s.nums) else 'info',
                  title=title659, calc=lambda s: f'{s.index} of {len(s.nums)} placed', say=enter659)],
      facts=lambda s: [('groups', count_dc(s.groups, 'group', 'groups'), 'alt'), ('index', s.index, 'info')],
      outro='A valid split exists, so the answer is True. Every choice was tried both ways, and most branches were doomed by one short run.')

def view(s):
    nums = s._args['nums']
    remaining = s.remaining if s.remaining is not None else {}
    mark, ptr = {}, []
    if s._phase == 'step' and s.number is not None:
        i = s._sub
        ptr = [('now', i, 'active')]; mark = {i: 'active'}
    if s._phase == 'end': mark = {k: 'done' for k in range(len(nums))}
    return [array('Numbers in sorted order', nums, ptr=ptr, mark=mark),
            mapping('Copies not yet used: value → count', {k: v for k, v in sorted(remaining.items()) if v}, side=False),
            mapping('Runs waiting to grow: last value → how many', {k: v for k, v in sorted((s.ends or {}).items()) if v}, side=False)]
def extend659(s):
    x = s.number
    return f'A run ends in {x - 1}. Adding {x} there is safest: an existing run gets longer and nothing new has to reach length 3.'
def start659(s):
    x = s.number
    if x == 1: return f'No run can accept {x}. A new run must reach three, so reserve {x + 1} and {x + 2} at once.'
    return f'One copy of {x} is left over and no run ends in {x - 1}. It starts its own run and claims {x + 1} and {x + 2} immediately.'
def used659(s):
    return {2: 'This 2 was already taken by the run 1, 2, 3, so there is nothing to do.',
            3: 'Both copies of 3 are now in runs. Skip this one.',
            4: 'The 4 was reserved the moment the run 3, 4, 5 started.',
            5: 'Likewise the 5 already belongs to that run.'}[s.number]
def seq659(s):
    return s._prev._sub + 1 if s._prev and s._prev._sub is not None else 0
base659 = lambda kw: dict(expand=lambda s: [seq659(s)], **kw)
scene(659, 'fast', view=view,
      plan=['Count how many of each value remain', 'Extend a run ending one below, if any', 'Else start a run by taking three at once', 'Neither possible: False'],
      intro='There is no need to try both choices. Extending an existing run is never worse than starting a new one, and a new run must take three values right away.',
      steps=[step('ends=Counter()', plan=0, tone='move', title='Count the values', say='Nothing is placed yet. The counts say how many copies of each value still need a home.'),
             step('if not remaining[number]', where=lambda s: s._branch, expand=lambda s: [seq659(s)], plan=0, tone='info', title=lambda s: f'{s.number} is already used', say=used659),
             step('ends[number]+=1', expand=lambda s: [seq659(s)], plan=1, tone='good', title=lambda s: f'{s.number} extends a run', calc=lambda s: f'run ending {s.number - 1} now ends {s.number}', say=extend659),
             step('ends[number+2]+=1', expand=lambda s: [seq659(s)], plan=2, tone='good', title=lambda s: f'Start run {s.number}, {s.number + 1}, {s.number + 2}', say=start659)],
      facts=lambda s: [('remaining', None if s.remaining is None else f'{sum(s.remaining.values())} left', 'alt'),
                       ('ends', None if s.ends is None else f'{sum(s.ends.values())} ' + ('run' if sum(s.ends.values()) == 1 else 'runs'), 'alt')],
      outro='Every value was placed, so the answer is True. Each number needed only a couple of count lookups and no decision was ever undone.')

# ---------------------------------------------------------------- 846 Hand of Straights
example(846, {'hand': [3, 2, 6, 1, 7, 2, 8, 3, 1], 'groupSize': 3}, True)

def groups846(taken, size):
    return [' '.join(map(str, taken[i:i + size])) for i in range(0, len(taken), size)]
def view(s):
    cards = s.remaining if s.remaining is not None else s._args['hand']
    size = s._args['groupSize']
    taken = list(s._prev._taken846 or []) if s._prev is not None else []
    if s._phase == 'step': taken.append(s.value)
    s.__dict__['_taken846'] = taken
    mark = {}
    if s._phase == 'step' and s.value - s.start < size - 1 and s.value + 1 in cards: mark = {cards.index(s.value + 1): 'info'}
    return [array('Cards still in the hand (blue: needed next)', cards, mark=mark),
            chips('Groups built', groups846(taken, size), empty='none yet')]
def take846(s):
    k = len(s._args['hand']) - len(s.remaining)
    pos = s.value - s.start
    if k == 1: return f'The smallest card, {s.start}, has no smaller neighbour. It can only be the start of a run, so take it first.'
    if pos == 0: return f'{s.start} is now the smallest card left, so a new run has to start there.'
    if pos == s.groupSize - 1: return f'{s.value} completes a run of {s.groupSize}.'
    return f'The run started at {s.start} must continue with {s.value}. Find one in the hand and remove it.'
scene(846, 'brute', view=view,
      plan=['Find the smallest card left', 'Remove it and the next values in order', 'A missing value means it cannot be done'],
      intro=lambda s: f'Split the cards into groups of {s._args["groupSize"]} consecutive values. The direct way: build one group at a time, always from the smallest card left.',
      steps=[step('remaining.remove(value)', plan=lambda s: 0 if s.value == s.start else 1, tone=lambda s: 'good' if s.value - s.start == s.groupSize - 1 else 'move',
                  title=lambda s: f'Take the {s.value}', calc=lambda s: f'run from {s.start}: card {s.value - s.start + 1} of {s.groupSize}', say=take846)],
      facts=lambda s: [('groupSize', s.groupSize, 'info')],
      outro='The hand is empty, so it can be done. But every group searched the whole hand for its smallest card and for each following value.')

def view(s):
    values = sorted(set(s._args['hand']))
    counts = s.counts if s.counts is not None else {}
    mark, ptr = {}, []
    if s._phase == 'step' and s.start is not None:
        i = values.index(s.start)
        ptr = [('start', i, 'info')]
        if s._sub == 'skip': mark = {i: 'dim'}
        else:
            j = values.index(s.value); mark = {j: 'good'}; ptr = [('start', i, 'info'), ('value', j, 'active')]
    row = [counts.get(v, 0) for v in values] if s.counts is not None else []
    return [array('Hand as dealt', s._args['hand'], small=True, index=False),
            chips('Runs built', runs846(s), empty='none yet'),
            array('Copies left of each card value', row, heads=values if row else None, ptr=ptr if row else [], mark=mark if row else {})]
def runs846(s):
    """Runs started so far; equal runs are built together, one value at a time."""
    out, p, frames = [], s, []
    while p is not None:
        if p._phase == 'step' and p._sub == 'take': frames.append(p)
        p = p._prev
    for f in reversed(frames):
        if f.value == f.start: out += [[] for _ in range(f.copies)]
        for run in out[-f.copies:]: run.append(f.value)
    return [' '.join(map(str, r)) for r in out]
def take846f(s):
    k = s.value - s.start
    if k == 0:
        return f'{s.copies} cards of value {s.start} are the smallest left. Each must start its own run, so {s.copies} runs begin together.' if s.copies > 1 else f'One {s.start} is the smallest card left, so one run starts here.'
    word = 'runs' if s.copies > 1 else 'run'
    if k == s.groupSize - 1: return f'{s.value} is the last value the {word} from {s.start} need{"s" if s.copies == 1 else ""}.'
    return f'The {word} from {s.start} continue{"s" if s.copies == 1 else ""} with {s.value}: take {s.copies}.'
scene(846, 'fast', view=view,
      plan=['Count the copies of each value', 'Visit values from smallest to largest', 'All copies of the smallest start runs at once', 'Too few of a value: False'],
      intro='What matters is how many copies of each value are left, not where the cards are. Count them once, then handle equal cards together.',
      steps=[step('counts=Counter(hand)', plan=0, tone='move', title='Count every value', say='The counts replace the unordered hand. Work through the values from smallest to largest.'),
             step('if copies:', where=lambda s: not s._branch, expand=lambda s: ['skip'], plan=1, tone='info', title=lambda s: f'No {s.start} left',
                  say=lambda s: f'Every {s.start} was already used by a run that started lower, so nothing has to start here.'),
             step('counts[value]-=copies', expand=lambda s: ['take'], plan=2, tone='good', title=lambda s: f'Use {s.copies} of value {s.value}',
                  calc=lambda s: f'{s.counts[s.value] + s.copies} − {s.copies} = {s.counts[s.value]}', say=take846f)],
      facts=lambda s: [('groupSize', s.groupSize, 'info')],
      outro='All counts reached zero without ever running short, so the answer is True. Each value started runs at most once, all copies in one go.')

# ---------------------------------------------------------------- 316 Remove Duplicate Letters
def embed316(text, word):
    out, at = [], 0
    for c in word:
        at = text.index(c, at); out.append(at); at += 1
    return out
def view(s):
    text = s._args['s']
    mark = {}
    if s._phase == 'step':
        ok = len(set(s.candidate)) == s.size
        mark = {i: 'good' if ok else 'bad' for i in embed316(text, s.candidate)}
    if s._phase == 'end': mark = {i: 'good' for i in embed316(text, s._result)}
    return [array('Text: coloured letters are the ones kept', list(text), mark=mark),
            chips('Best word so far', list(s.best or ''))]
word316 = lambda s: ''.join(s.candidate)
def better316(s): return s.word == s.best and s._prev.best != s.best
def say316(s):
    old = s._prev.best
    if old is None: return f'"{s.best}" uses each of the four letters exactly once, so it is the first word to beat.'
    i = next(i for i, (a, b) in enumerate(zip(s.best, old)) if a != b)
    if i == 0: return f'"{s.best}" starts with "{s.best[0]}", which comes before the "{old[0]}" of "{old}". The first letter decides.'
    return f'"{s.best}" and "{old}" agree for {i} letter{"s" if i != 1 else ""}, then "{s.best[i]}" comes before "{old[i]}". Smaller first difference wins.'
def gap316(s):
    from itertools import combinations
    every = [''.join(c) for c in combinations(s._args['s'], s.size)]
    def at(st):
        if st is None or st.candidate is None: return -1
        return every.index(''.join(st.candidate))
    skipped = every[at(s._prev) + 1:at(s) if s._phase != 'end' else len(every)]
    if not skipped: return ''
    repeat = sum(len(set(w)) < s.size for w in skipped)
    rest = len(skipped) - repeat
    return f'{len(skipped)} other choices: {repeat} repeat a letter' + (f', {rest} are valid but beat no best.' if rest else '.')


scene(316, 'brute', view=view, gap=gap316,
      plan=['Choose as many letters as there are different ones', 'Reject choices with a repeated letter', 'Keep the alphabetically smallest'],
      intro='Delete letters until each one appears exactly once, keeping the order of what remains. Among all such words, find the alphabetically smallest.',
      steps=[step('if len(set(candidate))==size', where=lambda s: not s._branch and s._prev.candidate is None, plan=1, tone='bad', title=lambda s: f'"{word316(s)}" repeats a letter',
                  say=lambda s: f'There are {s.size} different letters, so the word needs {s.size}. This choice has one twice and misses another.'),
             step('if best is None or word<best', where=better316, plan=2, tone='good', title=lambda s: f'New best: "{s.best}"', say=say316)],
      facts=lambda s: [('size', s.size, 'alt'), ('word', 'hidden'), ('best', s.best or '–', 'good'), ('candidate', ''.join(s.candidate or ()) or None, 'info')],
      outro=lambda s: f'The smallest is "{s._result}". Only the telling choices were shown: every choice of positions was generated, which explodes as the text grows.')

def focus316(s):
    """The letter whose last position the explanation is talking about."""
    if s._phase != 'step': return None
    if s._sub: return s._sub
    if not s.stack: return None
    st = s.stack
    if len(st) > 1 and st[-1] == s.char and st[-2] > s.char: return st[-2]
    return s.char
def view(s):
    text = s._args['s']
    i = s.index if s._phase == 'step' else None
    mark = {}
    if i is not None: mark = {**{k: 'done' for k in range(i)}, i: 'active'}
    return [array('Text, read once from left to right', list(text), ptr=[('now', i, 'active')], mark=mark),
            stack('Kept letters (a stack: last added on top)', s.stack, side=False),
            mapping('Last position of each letter', s.last, mark={focus316(s): 'info'} if focus316(s) else {}, side=True)]
def pop316(s):
    gone = s._prev.stack[-1] if len(s._prev.stack or []) > len(s.stack) else None
    return next(c for c in s.last if c not in s.stack and s.last[c] > s.index and c > s.char and c not in s.used) if gone is None else gone
def popped316(s):
    before = list(s.stack)
    return next(c for c in sorted(s.last, reverse=True) if c not in s.used and c > s.char and s.last[c] > s.index and c in s._args['s'][:s.index])
def gone316(s): return s._sub
def why_push316(s):
    st, c = s.stack, s.char
    if len(st) == 1 and s.last[c] == s.index: return f'"{c}" starts the word. No other "{c}" comes later, so it is now fixed in front.'
    if len(st) == 1: return f'"{c}" starts the word. It can still be thrown out later, as long as another "{st[0]}" is coming.'
    below = st[-2]
    if below < c: return f'"{below}" is smaller than "{c}", so keeping "{below}" in front is already the best order.'
    return f'"{below}" is bigger than "{c}", but its last copy is at position {s.last[below]}, already passed. Removing it would lose the letter.'
def why_pop316(s):
    g = s._sub
    return f'"{g}" is bigger than "{s.char}" and another "{g}" comes at position {s.last[g]}. Drop it now and take it later, behind "{s.char}".'
scene(316, 'fast', view=view,
      plan=['Skip a letter that is already kept', 'Pop bigger letters that will appear again', 'Push the current letter'],
      intro='Build the word left to right. A bigger letter at the end should give way to a smaller one, but only if the bigger letter appears again later.',
      steps=[step('if char in used', where=lambda s: s._branch, plan=0, tone='info', title=lambda s: f'"{s.char}" is already kept',
                  say=lambda s: f'Each letter appears once in the answer, and the kept "{s.char}" sits earlier, which is at least as good.'),
             step('used.remove(stack.pop())', expand=lambda s: [sorted(set(s._prev.stack or []) - set(s.stack))[-1]], plan=1, tone='bad',
                  title=lambda s: f'Pop "{s._sub}"', calc=lambda s: f'"{s._sub}" > "{s.char}" and it returns later', say=why_pop316),
             step('used.add(char)', plan=2, tone='good', title=lambda s: f'Keep "{s.char}"', calc=lambda s: f'word so far: "{"".join(s.stack)}"', say=why_push316)],
      outro=lambda s: f'The stack reads "{s._result}". Each position in the text is pushed and popped at most once.')

# ---------------------------------------------------------------- 456 132 Pattern
example(456, {'nums': [7, 2, 6, 1, 4]}, True)

def view(s):
    nums = s._args['nums']
    mark, ptr = {}, []
    if s._phase == 'step':
        ok = s._branch
        ptr = [('i', s.i, 'info'), ('j', s.j, 'alt'), ('k', s.k, 'active')]
        mark = {x: 'good' for x in (s.i, s.j, s.k)} if ok else {}
    if s._phase == 'end': mark = {x: 'good' for x in (1, 2, 4)}
    return [bars('Values: pick i, then j, then k from left to right', nums, mark=mark, ptr=ptr)]
def say456(s):
    a, b, c = s.nums[s.i], s.nums[s.j], s.nums[s.k]
    if s._branch: return f'{a} < {c} < {b}: a low value, then a high one, then one in between. That is the pattern.'
    if c <= a: return f'The third value {c} is not above the first, {a}.'
    if c >= b: return f'The third value {c} is not below the second, {b}.'
    return f'The second value {b} does not rise above {c}.'
def calc456(s): return f'first {s.nums[s.i]}, second {s.nums[s.j]}, third {s.nums[s.k]}'
scene(456, 'brute', view=view,
      gap=lambda s: 'When the second value is the last one in the list, no third value is left to try.',
      plan=['Choose three positions in order', 'Check: first < third < second'],
      intro='Look for three values in order where the first is smallest, the second largest and the third in between. The direct way tries every triple.',
      steps=[step('if nums[i]<nums[k]<nums[j]', plan=1, tone=lambda s: 'good' if s._branch else 'bad', title=lambda s: 'Pattern found' if s._branch else f'{s.nums[s.i]}, {s.nums[s.j]}, {s.nums[s.k]} is not it',
                  calc=calc456, say=say456)],
      outro='The answer is True. Without luck, every group of three would have to be tested.')

def view(s):
    nums = s._args['nums']
    i = s.index if s._phase == 'step' else None
    mid = s.middle if s.middle not in (None, -float('inf')) else None
    mark = {}
    if i is not None:
        mark = {k: 'done' for k in range(i + 1, len(nums))}
        mark[i] = 'good' if s._ret else 'active'
    if mid is not None: mark[nums.index(mid)] = 'alt'
    if s._phase == 'end': mark = {1: 'good', 2: 'good', 4: 'good'}
    return [bars('Values, read from right to left (purple: best "third", saved as middle)', nums, mark=mark, ptr=[('now', i, 'active')]),
            stack('Waiting (popped ones become "third")', s.stack)]
def push456(s):
    x, st = s.number, s.stack
    if s.middle == -float('inf'):
        if len(st) == 1: return f'{x} is the first value seen from the right. It waits on the stack.'
        return f'{x} is not bigger than {st[-2]}, so nothing is popped. There is no "third" yet: {x} just waits.'
    return f'{x} is the "second" for the saved "third", {s.middle}, so any value below {s.middle} further left finishes a pattern. {x} also waits: a larger value could make it the "third".'
def pop456(s): return f'{s.number} is larger than {s.middle}. So {s.middle} has a bigger value on its left: it can be the "third", with {s.number} as the "second".'
scene(456, 'fast', view=view,
      plan=['Read from the right', 'Smaller than the best "third"? Found', 'Pop smaller values: they can be "third"', 'Push this value to wait on the stack'],
      intro='For each first value we want the largest possible "third" that has a bigger "second" before it. Reading from the right, a stack can keep track of that.',
      steps=[step('if number<middle:return True', where=lambda s: s._ret is True, plan=1, tone='good', title=lambda s: f'{s.number} < {s.middle}: found',
                  calc=lambda s: f'{s.number} < {s.middle} < {s.stack[-1]}', say=lambda s: f'{s.number} is below the saved "third", which already has a larger value in front of it. The three form the pattern.'),
             step('middle=stack.pop()', plan=2, tone='info', title=lambda s: f'Pop {s.middle}: it becomes the "third"', calc=lambda s: f'{s.number} > {s.middle}', say=pop456),
             step('stack.append(number)', plan=3, tone='move', title=lambda s: f'Push {s.number}', say=push456)],
      outro='Found in a single right to left pass. Every value is pushed once and popped at most once.')

# ---------------------------------------------------------------- 901 Online Stock Span
def view(s):
    p = s._args['prices']
    i = s.index if s._phase == 'step' else None
    mark, ptr = {}, []
    if i is not None:
        mark = {k: 'info' for k in range(i - s.span + 1, i)}
        mark[i] = 'active'
        ptr = [('today', i, 'active')]
        if s._sub is None and i - s.span >= 0: ptr.append(('next', i - s.span, 'info'))
    return [bars('Price on each day (blue: days inside the span)', p, mark=mark, ptr=ptr),
            chips('Spans answered', s.answer or [], empty='none yet')]
def grow901(s):
    i, k = s.index, s.index - s.span + 1
    x = s.prices[k]
    if s.span == 2: return f'The day before, {x}, is not higher than today, {s.price}. It joins the span.'
    if x == s.price: return f'{x} equals today, and equal days count.'
    return f'Day {k} at {x} is also at most {s.price}. Keep walking back.'
def done901(s):
    i = s.index
    k = i - s.span
    if k < 0: return f'The walk reached the first day, so the span covers all {s.span} days so far.' if s.span > 1 else 'There is no earlier day, so the span is just today.'
    return f'Day {k} has price {s.prices[k]}, higher than {s.price}. The span stops here.'
scene(901, 'brute', view=view,
      plan=['Start with today', 'Walk back while prices are not higher', 'Report how many days were counted'],
      intro='The span of a day is the number of days in a row, ending today, with a price no higher than today. The direct way walks back day by day.',
      steps=[step('span+=1', plan=1, tone='info', title=lambda s: f'Day {s.index - s.span + 1} is inside: span {s.span}', calc=lambda s: f'{s.prices[s.index - s.span + 1]} ≤ {s.price}', say=grow901),
             step('answer.append(span)', expand=lambda s: ['done'], plan=2, tone='good', title=lambda s: f'Day {s.index}: span {s.span}', say=done901)],
      facts=lambda s: [('answer', count_dc(s.answer), 'good')],
      outro='All spans are found. A run of rising prices makes each day walk back over every earlier day again.')

def stacked901(s):
    idx, end = [], -1
    for price, span in s.stack or []:
        end += span; idx.append(end)
    return idx
def view(s):
    p = s._args['prices']
    n = len(s.answer or [])
    today = None
    if s._phase == 'step': today = n - 1 if s._sub == 'push' else n
    kept = stacked901(s)
    mark = {}
    if today is not None:
        mark = {k: 'dim' for k in range(today)}
        for k in kept:
            if k != today: mark[k] = 'info'
        mark[today] = 'active'
    return [bars('Price each day (blue: days still on the stack)', p, mark=mark, ptr=[('today', today, 'active')]),
            stack('Stack: price (days covered)', s.stack, show=lambda e: f'{e[0]} ({e[1]})'),
            chips('Spans answered', s.answer or [], empty='none yet')]
def popn901(s): return s._prev.stack[-1] if s._prev and s._prev.stack else (0, 0)
def pop901(s):
    x, n = s._sub
    if n == 1: return f'{x} is not above {s.price}. Today covers it, and any later day that covers today covers it too, so pop it.'
    return f'This one entry stands for {n} days, all at most {x}. Today absorbs them in one step, without looking at each.'
def push901(s):
    if len(s.stack) == 1: return 'Nothing higher is left below, so today covers every day so far.' if s.span > 1 else 'The first day can only count itself.'
    top = s.stack[-2][0]
    return f'The {top} underneath is higher than {s.price} and blocks the walk. Save today with the {s.span} day{"s" if s.span > 1 else ""} it covers.'
def removed901(s):
    before = list(s._prev.stack or [])
    return before[len(s.stack)]
scene(901, 'fast', view=view,
      plan=['Today starts with a span of 1', 'Pop prices not above today, adding their days', 'Push today with its total span'],
      intro='Once a day is covered by a higher or equal price, it never needs to be looked at again. Keep only the days that can still block a future walk.',
      steps=[step('span+=stack.pop()[1]', expand=lambda s: [removed901(s)], plan=1, tone='bad', title=lambda s: f'Pop {s._sub[0]}: span grows to {s.span}',
                  calc=lambda s: f'{s.span - s._sub[1]} + {s._sub[1]} = {s.span}', say=pop901),
             step('answer.append(span)', expand=lambda s: ['push'], plan=2, tone='good', title=lambda s: f'Today {s.price}: span {s.span}', say=push901)],
      facts=lambda s: [('answer', count_dc(s.answer), 'good')],
      outro='Each day is pushed once and popped at most once, so the total work grows only in line with the number of days.')

# ---------------------------------------------------------------- 123 Best Time to Buy and Sell Stock III
def trade123(p, a, b):
    best = (0, None, None)
    for i in range(a, b):
        for j in range(i + 1, b):
            if p[j] - p[i] > best[0]: best = (p[j] - p[i], i, j)
    return best
def view(s):
    p = s._args['prices']
    mark, ptr = {}, []
    split = None
    if s._phase == 'step': split = s.split
    if s._phase == 'end': split = next(k for k in range(len(p) + 1) if trade123(p, 0, k)[0] + trade123(p, k, len(p))[0] == s._result)
    if split is not None:
        a, b = trade123(p, 0, split), trade123(p, split, len(p))
        mark = {**{i: 'info' for i in range(split)}, **{i: 'alt' for i in range(split, len(p))}}
        for (v, i, j), t, n in ((a, 'good', '1'), (b, 'good', '2')):
            if i is not None:
                mark[i] = mark[j] = 'good'
                ptr += [('buy ' + n, i, 'good'), ('sell ' + n, j, 'good')]
    return [bars('Prices (blue: first part, purple: second part)', p, mark=mark, ptr=ptr)]
def parts123(s):
    p = s.prices
    return trade123(p, 0, s.split)[0], trade123(p, s.split, len(p))[0]
def say123(s):
    a, b = parts123(s)
    total = a + b
    old = s._prev.best or 0
    where = 'Everything is in the second part' if s.split == 0 else 'Everything is in the first part' if s.split == len(s.prices) else f'Cut before day {s.split}'
    if total > old: return f'{where}: one trade gains {a} and the other {b}. Together {total}, the best yet.'
    return f'{where}: {a} from one side and {b} from the other make {total}, no better than {old}.'
def gap123(s):
    n, k = len(s.prices), s.split
    pairs = lambda m: m * (m - 1) // 2
    return f'Every buy and sell pair was tried: {pairs(k)} before the cut, {pairs(n - k)} after it. Only the best of each side is kept.'


scene(123, 'brute', view=view, gap=gap123,
      plan=['Cut the days into two parts', 'Find the best single trade in each', 'Keep the best sum over all cuts'],
      intro='At most two trades, one after the other. So some cut separates them: try every cut and take the best single trade on each side.',
      steps=[step('best=max(best,single', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info', title=lambda s: f'Cut at {s.split}: total {sum(parts123(s))}',
                  calc=lambda s: f'{parts123(s)[0]} + {parts123(s)[1]} = {sum(parts123(s))}', say=say123)],
      outro=lambda s: f'The most two trades can earn is {s._result}. Each cut searched both sides again from scratch.')

NAMES123 = ['buy1', 'sell1', 'buy2', 'sell2']
def values123(s): return [s.buy1, s.sell1, s.buy2, s.sell2]
def view(s):
    p = s._args['prices']
    n = len(p)
    hist = s._prev._hist123 if s._prev is not None and s._prev._hist123 is not None else []
    if s._phase == 'step': hist = hist + [values123(s)]
    s.__dict__['_hist123'] = hist
    day = len(hist) - 1 if s._phase == 'step' else None
    rows = [[hist[d][k] if d < len(hist) else None for d in range(n)] for k in range(4)]
    mark = {}
    if day is not None:
        for k in range(4):
            prev = hist[day - 1][k] if day else None
            mark[k, day] = 'good' if prev != hist[day][k] else 'active'
    if s._phase == 'end': mark = {(3, n - 1): 'good'}
    return [array('Price each day', p, ptr=[('today', day, 'active')]),
            grid('Best cash in each situation. Only the newest column is stored', rows, mark=mark, rows_head=NAMES123, cols_head=list(range(n)))]
def changed123(s):
    old = s._prev._hist123[-1] if s._prev._hist123 else [None] * 4
    return [NAMES123[k] for k in range(4) if old[k] != values123(s)[k]]
def say123f(s):
    day = len(s._prev._hist123 or [])
    price = s.price
    if day == 0: return f'Buying today costs {price}, so cash is {fmt(-price)}. Selling right away gives 0, and the second trade starts from that.'
    if day == 1: return 'Same price as yesterday, so no situation can improve.'
    if day == 2: return f'Price {price}. Selling the first buy now gains {s.sell1}. A second sale can match it.'
    if day == 3: return f'Price {price}: a free buy. The second buy is made with the {s.sell1} already earned, leaving {s.buy2}.'
    if day == 4: return 'The price is still 0, and every situation already uses it.'
    if day == 5: return f'Selling at {price} after buying at 0 makes {price} for one trade, while the second trade reaches {s.sell2}.'
    if day == 6: return f'At {price}, rebuying keeps {s.buy2} in hand: the first profit of {s.sell1} minus {price}.'
    return f'Sell at {price}. The first trade alone gives {s.sell1}; adding the second reaches {s.sell2}.'
scene(123, 'fast', view=view,
      plan=['Track four situations: after each buy and sale', 'Each day, either do nothing or act', 'The last row is the answer'],
      intro='There are only four situations to be in after trading starts. buy1 and sell1 are the most cash after the first buy and sale, buy2 and sell2 after the second. Update all four every day.',
      steps=[step('sell2=max', plan=1, tone='info', title=lambda s: f'Day {len(s._prev._hist123 or [])}, price {s.price}',
                  calc=lambda s: ('changed: ' + ', '.join(changed123(s))) if changed123(s) else 'nothing changes', say=say123f)],
      outro=lambda s: f'The answer is {s._result}. One pass over the prices with four numbers, instead of a new search for every cut.')

# ---------------------------------------------------------------- 329 Longest Increasing Path in a Matrix
def up329(m, r, c):
    return [(a, b) for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if 0 <= a < len(m) and 0 <= b < len(m[0]) and m[a][b] > m[r][c]]
def path329(m, r, c):
    return [(r, c)] + max((path329(m, a, b) for a, b in up329(m, r, c)), key=len, default=[])
def arrows329(path): return [(a, b, 'good') for a, b in zip(path, path[1:])]
def view(s):
    m = s._args['matrix']
    mark, path = {}, []
    if s._phase == 'step':
        path = path329(m, s.row, s.col)
    if s._phase == 'end':
        path = max((path329(m, r, c) for r in range(3) for c in range(3)), key=len)
    mark = {q: 'good' for q in path}
    if path and s._phase == 'step': mark[path[0]] = 'active'
    return [grid('Each arrow steps to a strictly larger neighbour', m, mark=mark, arrows=arrows329(path))]
def say329(s):
    m, r, c = s.matrix, s.row, s.col
    nxt = up329(m, r, c)
    path = path329(m, r, c)
    values = ' → '.join(str(m[a][b]) for a, b in path)
    seen = again329(s)
    if seen:
        nth = {1: 'second', 2: 'third', 3: 'fourth', 4: 'fifth'}.get(seen, 'yet another')
        return f'Cell {r},{c} is being walked for the {nth} time' + (f', and again finds {values}.' if nxt else '. It still has no larger neighbour.') + ' Nothing was written down, so the work is repeated.'
    if not nxt: return f'No neighbour is larger than {m[r][c]}, so a path from here is only the cell itself.'
    if len(path) == 2: return f'From {m[r][c]} the best is one step up: {values}.'
    return f'The longest climb is {values}. Every branch from here was walked to the end to find it.'
best329 = lambda s: max(len(path329(s.matrix, c.args['row'], c.args['col'])) for c in s._calls if c.name == 'visit' and c.parent == 0)
def longest329(s):
    if s._phase == 'end': return best329(s)
    return max(len(path329(s.matrix, c.args['row'], c.args['col'])) for c in s._calls if c.name == 'visit' and (c.done or c.id == s._call.id))
def again329(s):
    return sum(1 for c in s._calls if c.name == 'visit' and c.id < s._call.id and c.args['row'] == s.row and c.args['col'] == s.col)
scene(329, 'brute', view=view,
      gap=lambda s: 'Sides that are off the grid or not larger are passed over without a visit.',
      plan=['Start a walk from every cell', 'Step only to larger neighbours', 'Keep the longest path found'],
      intro='Find the longest path that moves up, down, left or right, always to a larger number. The direct way explores every walk from every cell.',
      steps=[step('return best', plan=lambda s: 2 if s._call.parent == 0 else 1, tone=lambda s: 'bad' if again329(s) else 'good' if s._call.parent == 0 else 'info',
                  title=lambda s: (f'From row {s.row}, column {s.col}: length {s._ret}' if s._call.parent == 0 else f'On the way: {s.row},{s.col} gives {s._ret}'),
                  calc=lambda s: ' → '.join(str(s.matrix[a][b]) for a, b in path329(s.matrix, s.row, s.col)), say=say329)],
      facts=lambda s: [('cols', 'hidden'), ('rows', 'hidden')],
      outro=lambda s: f'The longest path has {s._result} cells. The same climbs were walked again from several starting cells.')

def view(s):
    m = s._args['matrix']
    dp = s.dp if s.dp is not None else [[0] * len(m[0]) for _ in m]
    rows = [[x or None for x in row] for row in dp]
    mm, mark, arrows = {}, {}, []
    if s._phase == 'step':
        q = (s.row, s.col)
        mm = {q: 'active', **{a: 'info' for a in up329(m, *q)}}
        mark = {q: 'good' if s._branch is None else 'alt'}
        if s._branch is None:
            for a in up329(m, *q): mark[a] = 'info'; arrows.append((a, q, 'info'))
    if s._phase == 'end':
        best = next((r, c) for r in range(3) for c in range(3) if dp[r][c] == s._result)
        path = path329(m, *best)
        mm = {q: 'good' for q in path}; mark = dict(mm)
    return [grid('Longest climbing path starting at each cell', rows, mark=mark, arrows=arrows), grid('Matrix', m, mark=mm, side=True)]
def say329f(s):
    m, r, c = s.matrix, s.row, s.col
    nxt = up329(m, r, c)
    if not nxt: return f'{m[r][c]} has no larger neighbour, so its answer is 1.'
    vals = [s.dp[a][b] for a, b in nxt]
    if len(vals) == 1: return f'The only larger neighbour is {m[nxt[0][0]][nxt[0][1]]}, whose answer is {vals[0]}. Add this cell.'
    return f'The larger neighbours have answers {" and ".join(map(str, vals))}. Take the biggest and add this cell.'
scene(329, 'fast', view=view,
      gap=lambda s: 'The sides not followed are off the grid or not larger.',
      plan=['Visit a cell: first solve larger neighbours', 'Its answer is 1 plus the best of them', 'Remember it and never walk it again'],
      intro='A cell has one longest climb, however you reach it. Solve it once and reuse it. Steps only go up, so no loops.',
      steps=[step('dp[row][col]=best', plan=1, tone='good', title=lambda s: f'The {s.matrix[s.row][s.col]} at {s.row},{s.col} scores {s.dp[s.row][s.col]}',
                  calc=lambda s: f'1 + {s.dp[s.row][s.col] - 1} = {s.dp[s.row][s.col]}', say=say329f),
             step('if dp[row][col]:return', where=lambda s: s._branch and s._call.parent != 0, plan=2, tone='info', title=lambda s: f'Reuse {s.row},{s.col}: {s.dp[s.row][s.col]}',
                  say=lambda s: f'Another walk reaches the {s.matrix[s.row][s.col]} at row {s.row}, column {s.col}. Its answer is written, so stop here.')],
      facts=lambda s: [('cols', 'hidden'), ('rows', 'hidden')],
      outro=lambda s: f'The largest entry is {s._result}. Each cell was solved once and then only looked up.')

# ---------------------------------------------------------------- 315 Count of Smaller Numbers After Self
example(315, {'nums': [5, 2, 6, 1, 2]}, [3, 1, 2, 0, 0])

def view(s):
    nums = s._args['nums']
    mark, ptr = {}, []
    if s._phase == 'step':
        ptr = [('current', s.index, 'active')]
        mark = {s.index: 'active'}
        if s._sub != 'save':
            ptr.append(('later', s.right, 'info')); mark[s.right] = 'good' if s._branch else 'bad'
    ans = list(s.answer or [])
    return [array('Numbers', nums, ptr=ptr, mark=mark),
            array('Answer: smaller numbers to the right', ans + [None] * (len(nums) - len(ans)))]
def cmp315(s):
    x, v = s.nums[s.right], s.value
    if x < v: return f'{x} is smaller than {v} and sits to its right, so it counts.'
    if x == v: return f'{x} equals {v}. Only strictly smaller numbers count.'
    return f'{x} is larger than {v}, so it does not count.'
scene(315, 'brute', view=view,
      plan=['Take each number', 'Look at every number to its right', 'Count the smaller ones'],
      intro='For every position, count how many numbers further right are smaller than it. The direct way compares each with all later ones.',
      steps=[step('if nums[right]<value', plan=1, tone=lambda s: 'good' if s._branch else 'bad', title=lambda s: f'Is {s.nums[s.right]} below {s.value}?',
                  calc=lambda s: f'count for position {s.index}: {s.count}', say=cmp315),
             step('answer.append(count)', expand=lambda s: ['save'], plan=2, tone='info', title=lambda s: f'{s.value} has {s.count} smaller to its right',
                  say=lambda s: 'Nothing lies to the right of the last number.' if s.index == len(s.nums) - 1 else f'Every later number has been checked, so position {s.index} is final.')],
      facts=lambda s: [('answer', count_dc(s.answer), 'good')],
      outro='The counts are complete, but each number rescanned the whole tail of the list, although the tails overlap almost completely.')

def view(s):
    nums = s._args['nums']
    values = sorted(set(nums))
    n = len(values)
    bit = s.bit if s.bit is not None else [0] * (n + 1)
    i = s.index if s._phase == 'step' else None
    def seen(b, p):
        """Copies of column p already added to block b; blocks further along the update still miss the current value."""
        first = 0 if s._phase == 'end' else len(nums) if i is None else i if s._sub[0] == 'active' and b <= s.position else i + 1
        return nums[first:].count(values[p])
    rows, cells = [], {}
    for b in range(1, n + 1):
        cover = range(b - (b & -b), b)
        rows.append([seen(b, p) if p in cover else '' for p in range(n)] + [bit[b]])
        for p in cover: cells[b - 1, p] = 'info'
        if s._phase == 'step' and s._sub and b in s._sub[1]:
            for p in list(cover) + [n]: cells[b - 1, p] = s._sub[0]
    answer = s.answer if s.answer is not None else [0] * len(nums)
    done = len(nums) if s._phase == 'end' else 0
    if i is not None: done = len(nums) - i
    shown = [answer[k] if k >= len(nums) - done else None for k in range(len(nums))]
    if s.answer is None: rows, cells = [], {}
    return [array('Numbers (under each: its answer, once known)', nums, ptr=[('now', i, 'active')], mark={i: 'active'} if i is not None else {},
                  heads=['?' if x is None else x for x in shown]),
            grid('Seen values: copies in each column, total per block', rows, mark=cells, rows_head=[f'block {b}' for b in range(1, n + 1)],
                 cols_head=[f'value {v}' for v in values] + ['total'])]
def chain315(k):
    out = []
    while k > 0: out.append(k); k -= k & -k
    return out
def query315(s): return ('good', chain315(s.rank - 1))
def ask315(s):
    v, c = s.nums[s.index], s.answer[s.index]
    blocks = chain315(s.rank - 1)
    if not blocks: return f'{v} is the smallest value of all, so no block needs reading. The count is 0.'
    if s.index == len(s.nums) - 1: return f'Nothing has been seen yet, so every block is empty: nothing to the right is smaller than {v}.'
    what = ' and '.join(f'block {b}' for b in blocks)
    return f'Everything seen so far lies to the right. Values below {v} are covered by {what}, giving {c}.'
def add315(s):
    v, b = s.nums[s.index], s.position
    if s.rank == b: return f'Now record {v} itself, so numbers further left can count it. Start with the block ending at this value.'
    return f'Block {b} also covers the value {v}, so its total goes up too.'
scene(315, 'fast', view=view,
      plan=['Give each value a place in sorted order', 'Right to left: count smaller values seen', 'Then record the current value'],
      intro='Walking from the right, the question becomes: how many values seen so far are smaller than this one? Totals of blocks of values answer that without rescanning (a Fenwick tree).',
      steps=[step('answer=[0]*len(nums)', plan=0, tone='move', title='One column per distinct value', say='The values in sorted order become columns. Blue cells show what each block covers: block 1 the first column, block 2 the first two, block 4 all four. A block counts the seen values in its columns.'),
             step('answer[index]=count', expand=lambda s: [query315(s)], plan=1, tone='good', title=lambda s: f'{s.nums[s.index]}: {s.count} smaller to the right',
                  calc=lambda s: 'count = ' + (' + '.join(str(s.bit[b]) for b in chain315(s.rank - 1)) or '0'), say=ask315),
             step('bit[position]+=1', expand=lambda s: [('active', [s.position])], plan=2, tone='move', title=lambda s: f'Add {s.nums[s.index]} to block {s.position}',
                  calc=lambda s: f'block {s.position} total = {s.bit[s.position]}', say=add315)],
      routine={'while position:': 'reading the blocks for one count; the step names every block read and the sum'},
      facts=lambda s: [('answer', count_dc(s.answer), 'good'), ('ranks', 'hidden'), ('index', 'hidden'), ('bit', count_dc(s.bit), 'alt'),
                       ('rank', s.rank, 'info'), ('position', s.position, 'info'), ('count', s.count, 'info')] if stepping(s) else [],
      outro='Each number read and updated only a few blocks, about as many as the binary digits of the count of distinct values.')

# ---------------------------------------------------------------- 85 Maximal Rectangle

area85 = lambda s: (s.bottom - s.top + 1) * (s.right - s.left + 1)
def cells85(t, l, b, r): return [(i, j) for i in range(t, b + 1) for j in range(l, r + 1)]
def view(s):
    m = s._args['matrix']
    mark = {}
    if s._phase == 'step':
        for i, j in cells85(s.top, s.left, s.bottom, s.right): mark[i, j] = 'good' if s._branch else 'info' if m[i][j] == '1' else 'bad'
    if s._phase == 'end': mark = {q: 'good' for q in cells85(1, 2, 2, 4)}
    return [grid('Matrix', m, mark=mark)]
def keep85(s):
    if s._branch: return area85(s) > s.best
    p = s._prev
    return area85(s) > s.best and not (p._branch is False and (p.top, p.left) == (s.top, s.left))
def say85(s):
    h, w = s.bottom - s.top + 1, s.right - s.left + 1
    if s._branch: return f'Every cell in this {h} by {w} rectangle is a 1, and {h * w} beats the previous {s.best}.'
    i, j = next(q for q in cells85(s.top, s.left, s.bottom, s.right) if s.matrix[q[0]][q[1]] != '1')
    return f'This {h} by {w} rectangle would beat {s.best}, but the 0 at row {i}, column {j} spoils it.'
def gap85(s):
    m = s._args['matrix']; R, C = len(m), len(m[0])
    every = [(t, l, b, r) for t in range(R) for l in range(C) for b in range(t, R) for r in range(l, C)]
    at = lambda st: every.index((st.top, st.left, st.bottom, st.right)) if st is not None and st.right is not None else -1
    n = (at(s) if s._phase != 'end' else len(every)) - at(s._prev) - 1
    if n <= 0: return ''
    best = s._prev.best or 0
    if s._prev._branch: best = max(best, area85(s._prev))
    return f'{n} other rectangle{"s were" if n > 1 else " was"} checked: each holds a 0 or is no bigger than {best}.'


scene(85, 'brute', view=view, gap=gap85,
      plan=['Pick a top-left and a bottom-right corner', 'Check every cell inside', 'Keep the largest all-ones area'],
      intro='Find the largest rectangle containing only 1s. The direct way tries every pair of corners and reads every cell between them.',
      steps=[step('if all(', where=keep85, plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'New best area {area85(s)}' if s._branch else f'Area {area85(s)} from corner {s.top},{s.left} is broken', calc=lambda s: f'{s.bottom - s.top + 1} × {s.right - s.left + 1} = {area85(s)}', say=say85)],
      facts=lambda s: [('best', max(s.best or 0, area85(s)) if stepping(s) and s._branch else s.best, 'good')],
      outro=lambda s: f'The largest area is {s._result}. Only the telling moments were shown: most rectangles were checked and were no improvement.')

def view(s):
    m = s._args['matrix']
    heights = s.heights if s.heights is not None else [0] * len(m[0])
    row = s.row if s._phase == 'step' else []
    box, ptr = None, []
    if s._sub == 'pop':
        h = s.previous
        box = (s.start, s.index - 1, h, 'good', '')
        ptr = [('stop', s.index, 'active')]
    if s._sub == 'push': ptr = [('now', s.index, 'active')]
    if s._phase == 'end':
        best = s._prev
        while best and not (best._sub == 'pop' and best.previous * (best.index - best.start) == s._result):
            best = best._prev
        if best:
            row, heights = best.row, best.heights
            box = (best.start, best.index - 1, best.previous, 'good', '')
    return [array('Matrix row used for the bars', row, small=True, index=False, side=True),
            bars('Bar height: 1s stacked up to this row', heights, box=box, ptr=ptr),
            stack('Open bars: height from column', s.stack if s._phase == 'step' else [], show=lambda e: f'{e[1]} from {e[0]}', side=False)]
def pop85(s):
    h, w = s.previous, s.index - s.start
    area = h * w
    why = 'The row is over' if s.index == len(s.heights) else f'Column {s.index} is only {s.height} high'
    extra = f'{area} is the largest yet.' if area > s._prev.best85 else f'Its area {area} does not beat {s._prev.best85}.'
    if h == 0: return f'{why}. A height of 0 holds no area; drop it.'
    if s.matrix.index(s.row) == 0 and s.start == 0: return f'{why}, so the bar of height {h} that began at column {s.start} cannot extend further. {extra}'
    return f'{why}: close the bar of height {h} that began at column {s.start}. {extra}'
def view85(s):
    s.__dict__['best85'] = s.best or 0
    return view(s)
def row85(s):
    r = s.matrix.index(s.row)
    if r == 0: return 'Treat each row as the floor of a histogram. For now a bar is 1 where the cell is 1, and 0 elsewhere.'
    if r == 1: return 'A 1 makes its column one taller. A 0 cuts the column back to nothing. Every rectangle resting on this row fits under these bars.'
    if r == 2: return 'Columns 0, 2, 3 and 4 keep growing, and column 1 starts. The adjacent bars at columns 2 through 4 are all at least 2 high.'
    return 'Only columns 0 and 3 keep growing. The zeroes split them apart, so no rectangle resting on this row spans both.'
def push85(s):
    i, h, start = s.index, s.height, s.start
    if i == len(s.heights): return 'The extra 0 after the last column has closed every bar that could hold area, so this row is done.'
    if start < i and h == 0: return f'Column {i} is empty. No bar with any height can cross it, so nothing open so far carries on past this column.'
    if start < i: return f'Column {i} has height {h}. Every column of the bars just closed was at least that high, so this bar starts back at column {start}.'
    if h == 0: return f'Column {i} is empty. A bar of height 0 is noted, and it can never hold area.'
    return f'Column {i} has height {h}. Open a bar there: how far right it reaches is not known yet.'


scene(85, 'fast', view=view85,
      routine={'for col,value in enumerate(row)': 'updating the bar heights of one row; the step shows all the new heights'},
      plan=['Build bar heights for the current row', 'Open each column\'s bar, after closing taller ones', 'Measure each bar as it closes'],
      intro='Every rectangle of 1s rests on some row. For each row, stack up the 1s above it into bars, then find the largest rectangle under those bars.',
      steps=[step('stack=[]', plan=0, tone='move', title=lambda s: f'Row {s.matrix.index(s.row)}: heights {s.heights}', say=row85),
             step('best=max(best', expand=lambda s: ['pop'], plan=2, tone=lambda s: 'good' if s.previous * (s.index - s.start) > s._prev.best85 else 'info',
                  title=lambda s: f'Height {s.previous} × width {s.index - s.start} = {s.previous * (s.index - s.start)}',
                  calc=lambda s: f'columns {s.start} to {s.index - 1}', say=pop85),
             step('stack.append', expand=lambda s: ['push'], plan=1, tone='move',
                  title=lambda s: f'Column {s.index}: open height {s.height} from {s.start}' if s.index < len(s.heights) else 'Past the last column', say=push85)],
      facts=lambda s: [('row', 'hidden'), ('height', s.height, 'info')],
      outro=lambda s: f'The largest rectangle has area {s._result}. Each row costs one pass, since every bar is pushed once and popped at most once.')
