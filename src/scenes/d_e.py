"""D. Advanced, Group E."""
from collections import deque
from scene import *

def count_de(values, one='entry', many='entries'):
    """A size card for a list, set or map, or nothing before it exists."""
    return None if values is None else f'{len(values)} {one if len(values) == 1 else many}'
def stepping(s): return s._phase == 'step'
def joined(values): return None if values is None else ' '.join(map(str, values))

# ---------------------------------------------------------------- 1475 Final Prices With a Special Discount
example(1475, {'prices': [8, 4, 6, 2, 2, 3]}, [4, 2, 4, 0, 2, 3])

def view(s):
    p = s._init.prices; end = s._phase == 'end'
    l, r = (s.left, s.right) if s._phase == 'step' else (None, None)
    if s._phase == 'step' and l is not None and l == len(p) - 1: r = None
    hit = r is not None and p[r] <= p[l]
    shown = [s.answer[i] if end or (l is not None and (i < l or (i == l and (hit or r is None or r == len(p) - 1)))) else '' for i in range(len(p))]
    mark = {} if l is None else {**{i: 'done' for i in range(l)}, l: 'active', **({r: 'good' if hit else 'bad'} if r is not None else {})}
    return [array('Prices', p, ptr=[('item', l, 'active'), ('check', r, 'good' if hit else 'bad')], mark=mark),
            array('Final price paid', shown, mark={l: 'good'} if l is not None and shown[l] != '' else {})]
def miss1475(s):
    p, l, r = s._init.prices, s.left, s.right
    if r == len(p) - 1: return f'{p[r]} is dearer than {p[l]} and nothing is left to check, so this item gets no discount and costs {p[l]}.'
    if l == 1: return f'{p[r]} costs more than {p[l]}, so it is no discount. Keep looking to the right.'
    return f'{p[r]} is above {p[l]}. Only a price of {p[l]} or less counts, so look further.'
def hit1475(s):
    p, l, r = s._init.prices, s.left, s.right
    if l == 0: return f'The discount is the first later price that is no higher. Here {p[r]} is the first one, so pay {p[l]} − {p[r]}.'
    if p[r] == p[l]: return f'An equal price counts too: "no higher" includes {p[r]}. The discount wipes out the whole price.'
    if r - l > 1: return f'The {p[r]} is the first price after {p[l]} that is no higher, found after skipping {r - l - 1}.'
    return f'The very next price, {p[r]}, is no higher than {p[l]}, so the search for this item stops at once.'
scene(1475, 'brute', view=view, start='for left',
      plan=['Take one item', 'Walk right to the first price that is no higher', 'Subtract it, or pay full price'],
      intro='Each item is discounted by the first later price that is not higher than its own. Direct method: for every item, walk right until such a price appears.',
      steps=[step('if prices[right]<=prices[left]', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'{s._init.prices[s.right]} does not discount {s._init.prices[s.left]}',
                  calc=lambda s: f'{s._init.prices[s.right]} > {s._init.prices[s.left]}', say=miss1475),
             step('answer[left]-=prices[right]', plan=2, tone='good',
                  title=lambda s: f'Item {s.left} pays {s.answer[s.left]}',
                  calc=lambda s: f'{s._init.prices[s.left]} − {s._init.prices[s.right]} = {s.answer[s.left]}', say=hit1475),
             step('for left in range(len(prices))', where=lambda s: s.left == len(s.answer) - 1, plan=2, tone='good', title=lambda s: f'Item {len(s.answer) - 1} pays {s.answer[-1]}',
                  say=lambda s: f'No price follows the last {s.answer[-1]}, so there is nothing to check and it is paid in full.')],
      facts=lambda s: [('answer', count_de(s.answer), 'alt')],
      outro='The last item has nothing after it, so it keeps its price. The same later prices were walked over again for different items: a stack avoids that.')

def view(s):
    p = s._init.prices; end = s._phase == 'end'
    i = s.index if s._phase == 'step' else None
    st_ = list(s.stack or [])
    pushed = i is not None and st_[-1:] == [i]
    cur = s.previous if i is not None and not pushed else None
    n = len(p)
    shown = [s.answer[k] if end or (i is not None and k <= i and k not in st_ and not (k == i)) else '' for k in range(n)]
    mark = {k: 'done' for k in range(n) if shown[k] != ''}
    if cur is not None: mark[cur] = 'good'
    return [array('Prices', p, ptr=[('new', i, 'active'), ('settled', cur, 'good')], mark={**{k: 'info' for k in st_}, **({i: 'active'} if i is not None else {})}),
            array('Final price paid', shown, mark={cur: 'good'} if cur is not None else {}),
            stack('Waiting for a discount (position: price)', st_, show=lambda k: f'{k}: {p[k]}')]
def pop1475(s):
    p, i, k = s._init.prices, s.index, s.previous
    if k == 0: return f'{p[i]} is the first price no higher than the waiting {p[k]}, so that item is settled and leaves the stack.'
    if p[k] == p[i]: return f'The waiting price equals the new one. Equal still counts as a discount, so position {k} pays nothing.'
    if i - k > 1: return f'{p[i]} also reaches further back: the {p[k]} at position {k} has been waiting since before the last price.'
    return f'The new {p[i]} is no higher than the {p[k]} on top, and nothing in between was, so it is the discount.'
def push1475(s):
    p, i, st_ = s._init.prices, s.index, list(s.stack)
    if i == 0: return 'Nothing later has been seen yet. Put the item on the stack to wait for a price that is no higher.'
    if len(st_) == 1: return f'The stack was emptied, so only this {p[i]} is waiting now.'
    below = p[st_[-2]]
    if i == len(p) - 1: return f'The {below} below is cheaper than {p[i]}, so it stays. No prices remain: whatever still waits pays full price.'
    return f'The {below} below is cheaper than {p[i]}, so {p[i]} cannot discount it, nor anything deeper. It now waits too.'
scene(1475, 'fast', view=view, start='for index',
      plan=['Read prices left to right', 'Settle every waiting price the new one can discount', 'Make the new price wait'],
      intro='Turn the question around. Instead of each item searching forward, each new price is checked against the items still waiting for a discount.',
      steps=[step('answer[previous]-=price', plan=1, tone='good', title=lambda s: f'{s.price} discounts position {s.previous}',
                  calc=lambda s: f'{s._init.prices[s.previous]} − {s.price} = {s.answer[s.previous]}', say=pop1475),
             step('stack.append(index)', plan=2, tone='move', title=lambda s: f'{s.price} waits', say=push1475)],
      facts=lambda s: [('answer', count_de(s.answer), 'alt')],
      outro=lambda s: 'Items still on the stack never met a price low enough, so they pay in full. Each position was pushed once and popped at most once.')

# ---------------------------------------------------------------- 820 Short Encoding of Words
example(820, {'words': ['sun', 'un', 'run', 'log']}, 12)

def host820(words, w): return next((o for o in words if o != w and o.endswith(w)), None)
def view(s):
    words = s._init.words
    done = len(words) if s._phase == 'end' else (s._sub + 1 if s._sub is not None else 0)
    rows, text = [], []
    for k, w in enumerate(words):
        h = host820(words, w)
        rows.append([w, '?' if k >= done else h or 'no', '?' if k >= done else 0 if h else len(w) + 1])
        if k < done and not h: text += list(w) + ['#']
    cur = s._sub if s._phase == 'step' else None
    mark = {}
    if cur is not None: mark[cur] = 'bad' if host820(words, words[cur]) else 'good'
    return [table('Words', ['word', 'ends which other word?', 'characters added'], rows, mark=mark),
            array('Encoded string so far (each word closed by #)', text, index=False, small=True)]
def word820(s):
    words = s._init.words; w = words[s._sub]; h = host820(words, w)
    if h: return f'"{w}" is the tail of "{h}". A reader can start inside "{h}" and stop at its #, so "{w}" costs nothing extra.'
    if s._sub == 0: return f'"{w}" is not the tail of another word, so it must be written out, plus one # to close it.'
    if any(o != w and o[-2:] == w[-2:] for o in words): return f'"{w}" shares an ending with another word, but sharing is not enough: the whole of "{w}" must be a tail. It is written in full.'
    return f'No other word ends with "{w}", so write it and its closing #.'
scene(820, 'brute', view=view, start='total=0',
      plan=['Drop repeated words', 'Check whether a word is the tail of another', 'Count only words that are not'],
      intro='Words are read from a start position up to the next #. So a word that is the tail of another word can reuse its letters.',
      steps=[step('total=0', plan=lambda s: 1 if host820(s._init.words, s._init.words[s._sub]) else 2,
                  expand=lambda s: range(len(s._init.words)),
                  tone=lambda s: 'bad' if host820(s._init.words, s._init.words[s._sub]) else 'good',
                  title=lambda s: f'"{s._init.words[s._sub]}" ' + ('hides inside another' if host820(s._init.words, s._init.words[s._sub]) else 'needs its own space'),
                  calc=lambda s: 'adds 0' if host820(s._init.words, s._init.words[s._sub]) else f'{len(s._init.words[s._sub])} letters + 1 = {len(s._init.words[s._sub]) + 1}',
                  say=word820)],
      routine={'for word in words': 'the per-word steps show all four checks; the code walks an unordered set, so they are drawn in input order'},
      facts=lambda s: [('=word', s._init.words[s._sub], 'active'), ('=total', sum(len(w) + 1 for w in s._init.words[:s._sub + 1] if not host820(s._init.words, w)), 'good')] if stepping(s) and s._sub is not None else [],
      outro=lambda s: f'The shortest encoding has length {s._result}. Each word was checked against the other words, though only endings ever mattered.')

def nodes820(s):
    """Boxes drawn so far, the top one included."""
    words = s._init.words if s._call is not None and s._call.name == 'visit' else s._init.words[:s._sub + 1]
    return 1 + len({w[::-1][:k] for w in words for k in range(1, len(w) + 1)})
def path820(s):
    chain_, c, by = [], s._call, {c.id: c for c in s._calls}
    while c is not None and c.name == 'visit': chain_.append(c); c = by.get(c.parent)
    chain_.reverse(); out = ''
    for up, c in zip(chain_, chain_[1:]):
        sibs = [x for x in s._calls if x.parent == up.id and x.name == 'visit']
        out += list(up.args['node'])[[x.id for x in sibs].index(c.id)]
    return out
def leaves820(s):
    return [c for c in s._calls if c.name == 'visit' and not c.args['node'] and c.id <= s._call.id] if s._call else []
def view(s):
    words = s._init.words
    visiting = s._call is not None and s._call.name == 'visit' and s._phase == 'step'
    upto = len(words) if visiting or s._phase == 'end' else (s._sub + 1 if s._sub is not None else 0)
    new = words[s._sub][::-1] if s._sub is not None and not visiting and s._phase == 'step' else None
    here = path820(s) if visiting else None
    if s._phase == 'end': counted_paths = [w[::-1] for w in words if not host820(words, w)]
    else: counted_paths = [path820(s.clone(_call=c)) for c in leaves820(s)] if visiting else []
    order, seen = [], set()
    for w in words[:upto]:
        r = w[::-1]
        for k in range(1, len(r) + 1):
            if r[:k] not in seen: seen.add(r[:k]); order.append(r[:k])
    nodes = [('', None, '•', 'plain')]
    for p in order:
        tok = 'plain'
        if new is not None and new.startswith(p): tok = 'info'
        if p in counted_paths: tok = 'good'
        if here == p: tok = 'active' if p not in counted_paths else 'good'
        nodes.append((p or 'root', p[:-1], p[-1], tok))
    return [nary('Tree of the words spelled backwards (read down from the dot)', nodes),
            chips('Words', words, mark={s._sub: 'info'} if new is not None else {})]
def add820(s):
    words = s._init.words; w = words[s._sub]; r = w[::-1]
    before = {o[::-1][:k] for o in words[:s._sub] for k in range(1, len(o) + 1)}
    shared = max([k for k in range(1, len(r) + 1) if r[:k] in before], default=0)
    if s._sub == 0: return f'Spell "{w}" backwards, {" ".join(r)}, one letter per level. Words with the same ending will now share the same top path.'
    if shared == len(r): return f'"{w}" adds no new node: its backwards path already exists, so it stops in the middle of a longer word.'
    if shared: return f'"{w}" follows the shared path "{r[:shared]}" and then branches off with its own letters.'
    return f'"{w}" ends differently from every earlier word, so it starts a separate branch at the top.'
def leaf820(s):
    d = s.depth; w = path820(s)[::-1]; n = len(leaves820(s))
    if n == 1: return f'A leaf is a word no other word extends backwards. "{w}" must be written: its {d} letters and a #.'
    if n == sum(1 for o in s._init.words if not host820(s._init.words, o)): hidden = next(o for o in s._init.words if host820(s._init.words, o)); return f'The last leaf is "{w}". The word "{hidden}" never became a leaf, so it was never counted.'
    return f'Leaf "{w}" is {d} levels deep, so it costs {d} letters plus a #.'
def total820(s): return sum(c.args['depth'] + 1 for c in leaves820(s))
scene(820, 'fast', view=view, start='root={}',
      plan=['Insert every word backwards into a tree', 'A shared ending becomes a shared path', 'Add depth plus one for every leaf'],
      intro='A word can be reused only when it is the ending of another. Spelled backwards, endings become beginnings, and a letter tree stores shared beginnings once.',
      steps=[step('return visit(root,0)', before=True, plan=lambda s: 0 if s._sub == 0 else 1, tone='info', expand=lambda s: range(len(s._init.words)),
                  title=lambda s: f'Insert "{s._init.words[s._sub]}" backwards', say=add820),
             step('if not node', plan=2, tone='good', where=lambda s: bool(s._branch),
                  title=lambda s: f'Leaf "{path820(s)[::-1]}" costs {s.depth + 1}',
                  calc=lambda s: f'total: {total820(s) - s.depth - 1} + {s.depth} + 1 = {total820(s)}', say=leaf820)],
      routine={'for word in words': 'the insert steps show each word going into the tree',
               'for char in reversed(word)': 'letter-by-letter insertion of one word, described whole by its insert step',
               'for child in node.values()': 'walking down the tree to the next leaf; every leaf has its own step'},
      facts=lambda s: ([('=root', f'{nodes820(s)} nodes', 'alt'), ('node', 'hidden')] + ([('=total', total820(s), 'good')] if s._call is not None and s._call.name == 'visit' else [('=word', s._init.words[s._sub], 'active')])) if stepping(s) else [],
      outro=lambda s: f'The answer is {s._result}. Only leaves are counted, so every word hidden at the end of another costs nothing, with no word-to-word comparisons.')

# ---------------------------------------------------------------- 1124 Longest Well-Performing Interval
example(1124, {'hours': [9, 6, 6, 6, 9, 9, 6, 9]}, 5)

score1124 = lambda h: [1 if x > 8 else -1 for x in h]
def best_span1124(h):
    v = score1124(h); n = len(v)
    return max(((i, j) for i in range(n) for j in range(i, n) if sum(v[i:j + 1]) > 0), key=lambda q: q[1] - q[0], default=None)
def view(s):
    h = s._init.hours; end = s._phase == 'end'
    l, r = (s.left, s.right) if s._phase == 'step' else (None, None)
    if end: l, r = best_span1124(h)
    tone = 'good' if end or (l is not None and s.balance > 0) else 'info'
    w = (l, r, tone) if l is not None else None
    return [array('Hours worked each day', h, window=w, ptr=[('start', None if end else l, 'info'), ('end', None if end else r, 'active')]),
            array('Day score: +1 if over 8 hours, else −1', ['+1' if x > 0 else '−1' for x in score1124(h)], window=w)]
def improved1124(s): return s.best > (s._prev.best or 0)
def brute1124(s):
    part = score1124(s._init.hours)[s.left:s.right + 1]
    a, b, n = part.count(1), part.count(-1), len(part)
    days = f'Day {s.left} alone' if n == 1 else f'Days {s.left} to {s.right}'
    if s.left == 0 and n == 1: return 'Day 0 alone has one tiring day and no other, so it is well-performing: length 1.'
    count = f'{a} tiring against {b} other' + ('' if b == 1 else 's')
    if improved1124(s): return f'{days}: {count}. The total is above zero and this is longer than anything before: {n}.'
    if s.balance > 0: return f'{days}: {count}, so it is good. Length {n} does not beat {s.best}.'
    if s.left == 0 and n == 2: return f'{days}: {count}. The total is not above zero, so this stretch does not count.'
    verdict = 'a draw is not enough' if a == b else f'{b - a} short of even'
    return f'{days}: {count}, {verdict}.'
scene(1124, 'brute', view=view, start='for left',
      plan=['Fix the first day', 'Extend the last day and keep a running total', 'Total above zero means well-performing'],
      intro='Score a tiring day (over 8 hours) as +1 and any other day as −1. A stretch is good when its total is above zero. Try every stretch.',
      steps=[step('if balance>0:best=max', plan=lambda s: 2 if s.balance > 0 else 1, tone=lambda s: 'good' if improved1124(s) else 'info' if s.balance > 0 else 'bad',
                  title=lambda s: f'Longer good stretch: {s.best}' if improved1124(s) else (f'Day {s.left}: ' if s.left == s.right else f'Days {s.left}–{s.right}: ') + ('good, not longer' if s.balance > 0 else 'not good'),
                  calc=lambda s: (f'day {s.left}' if s.left == s.right else f'days {s.left} to {s.right}') + f': total {fmt(s.balance)}', say=brute1124)],
      outro=lambda s: f'The longest well-performing stretch has {s._result} days. Each start re-added the same day scores again.')

def view(s):
    h = s._init.hours; n = len(h); end = s._phase == 'end'
    i = s.index if s._phase == 'step' else None
    bal, t = [], 0
    for x in score1124(h): t += x; bal.append(t)
    upto = n if end else (i + 1 if i is not None else 0)
    w, ref = None, None
    if i is not None:
        if s.balance > 0: w = (0, i, 'good')
        elif s.balance - 1 in s.first and s.first[s.balance - 1] < i:
            ref = s.first[s.balance - 1]; w = (ref + 1, i, 'good')
    if end: w = (*best_span1124(h), 'good')
    return [array('Hours worked each day', h, window=w, ptr=[('today', i, 'active')]),
            array('Running total after each day (+1 tiring, −1 not)', [fmt(bal[k]) if k < upto else '' for k in range(n)], window=w,
                  mark={**({ref: 'alt'} if ref is not None else {}), **({i: 'active'} if i is not None else {})}),
            mapping('First day each total appeared (total → day)', {} if s._phase == 'start' else s.first, mark={s.balance - 1: 'alt'} if ref is not None else {}, side=False)]
def pos1124(s):
    if s.index == 0: return 'The total is above zero, so everything from day 0 to today is well-performing. No stretch ending today can be longer than this one.'
    return f'The total is positive, so the whole stretch from day 0 counts.'
def rest1124(s):
    i, b, first = s.index, s.balance, s.first
    if b - 1 in first and first[b - 1] < i:
        d = first[b - 1]; ln = i - d
        if s.best > (s._prev.best or 0): return f'A stretch is good when the total rose across it. Total {fmt(b - 1)} first appeared on day {d}, so days {d + 1} to {i} gain 1. Length {ln}.'
        span_ = f'days {d + 1} to {i} are' if ln > 1 else f'day {i} alone is'
        return f'Total {fmt(b - 1)} first appeared on day {d}: {span_} good, but length {ln} does not beat {s.best}.'
    if i == 1: return f'The total is not positive. A good stretch ending today must start where the total was lower, here {fmt(b - 1)}. That total has not appeared yet.'
    return f'No earlier day had total {fmt(b - 1)}, and anything lower would have passed through it first. Nothing good ends here.'
scene(1124, 'fast', view=view, start='for index',
      plan=['Keep a running total of day scores', 'Positive total: the stretch from day 0 is good', 'Otherwise find the first day at total minus 1', 'Store only the first day of each total'],
      intro='A stretch is good when the running total is higher at its end than just before its start. So remember where each total first happened.',
      steps=[step('best=index+1', plan=1, tone='good', title=lambda s: f'Day {s.index}: total {fmt(s.balance)}',
                  calc=lambda s: f'length {s.index} + 1 = {s.best}', say=pos1124),
             step('first.setdefault', plan=lambda s: 2 if s.balance - 1 in s.first and s.first[s.balance - 1] < s.index else 3,
                  tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Day {s.index}: total {fmt(s.balance)}',
                  calc=lambda s: f'day {s.index} − day {s.first[s.balance - 1]} = {s.index - s.first[s.balance - 1]}' if s.balance - 1 in s.first and s.first[s.balance - 1] < s.index else f'looking for total {fmt(s.balance - 1)}: none',
                  say=rest1124)],
      outro=lambda s: f'The answer is {s._result}. One pass and one lookup per day replaced trying every start.')

# ---------------------------------------------------------------- 264 Ugly Number II
def factors264(x):
    steps = []
    for p in (2, 3, 5):
        while x % p == 0: x //= p; steps.append(p)
    return steps, x
def view(s):
    n = s._init.n
    c = s.candidate if s._phase == 'step' else s._result if s._phase == 'end' else None
    found = [x for x in range(1, (s.candidate or 0) + 1) if factors264(x)[1] == 1]
    divs, rest = factors264(c) if c else ([], None)
    return [array('Ugly numbers found, in order', found + [''] * (n - len(found)), mark={len(found) - 1: 'good'} if c and rest == 1 else {}),
            chips('Factors 2, 3 and 5 divided out of the candidate, then what is left',
                  [f'÷ {d}' for d in divs] + ([f'left: {rest}'] if c else []), mark={len(divs): 'good' if rest == 1 else 'bad'} if c else {}, empty='no candidate yet')]
def test264(s):
    c = s.candidate; divs, rest = factors264(c)
    if c == 1: return 'By definition 1 is the first ugly number: there is nothing to divide out and 1 is left.'
    if rest != 1: return f'{rest} is left over, a prime other than 2, 3 and 5, so {c} is not ugly. The work on it is thrown away.'
    if c == 2: return 'Divide out 2, 3 and 5 as often as they fit. If only 1 is left, the number is ugly.'
    if len(set(divs)) > 1: return f'{c} mixes factors ({" × ".join(map(str, divs))}), and nothing else remains. It counts.'
    return f'{c} is built from {divs[0]} alone, so it counts as ugly.'
def divide264(s):
    x, parts = s.candidate, []
    for p in (2, 3, 5):
        while x % p == 0: parts.append(f'{x} ÷ {p} = {x // p}'); x //= p
    if parts: return ('The divisions ' if len(parts) > 1 else 'The division ') + ', '.join(parts) + '.'
    return f'2, 3 and 5 were each tried on {s.candidate}, and none divides it.'
scene(264, 'brute', view=view, start='while count<n', gap=divide264,
      plan=['Take the next integer', 'Divide out every 2, 3 and 5', 'If 1 is left, count it'],
      intro=lambda s: f'An ugly number has no prime factors other than 2, 3 and 5. Test 1, 2, 3 and so on until {s._init.n} of them are found.',
      steps=[step('if remaining==1:count+=1', plan=2, tone=lambda s: 'good' if s.remaining == 1 else 'bad',
                  title=lambda s: f'{s.candidate} is ' + ('ugly' if s.remaining == 1 else 'not ugly'),
                  calc=lambda s: ' × '.join(map(str, factors264(s.candidate)[0] + ([s.remaining] if s.remaining > 1 else []))) or '1', say=test264)],
      facts=lambda s: [('n', s._init.n, 'info')],
      outro=lambda s: f'The answer is {s._result}. Numbers like 7 and 11 were factored for nothing, and the gaps between ugly numbers keep widening.')

PRIMES264 = (('i', 2), ('j', 3), ('k', 5))
def cands264(s):
    before = s._prev if s._phase == 'step' else s
    idx = [before.i or 0, before.j or 0, before.k or 0]
    vals = list(before.values or [1])
    return idx, [p * vals[i] for (_, p), i in zip(PRIMES264, idx)]
def view(s):
    n = s._init.n; vals = list(s.values or [1])
    idx, c = cands264(s)
    live = s._phase != 'end'
    now = [s.i or 0, s.j or 0, s.k or 0]
    new = len(vals) - 1
    win = vals[-1] if s._phase == 'step' else None
    rows = [[f'×{p}', f'{p} × {vals[i]}', v] for (_, p), i, v in zip(PRIMES264, idx, c)]
    return [array('Ugly numbers in increasing order', vals + [''] * (n - len(vals)),
                  ptr=[('×2', now[0], 'info'), ('×3', now[1], 'alt'), ('×5', now[2], 'pink')] if live else [],
                  mark={new: 'good'} if win else {}),
            table('The three smallest unused products', ['chain', 'product', 'value'], rows, mark={k: 'good' for k, v in enumerate(c) if v == win})]
def pick264(s):
    idx, c = cands264(s); v = s.values[-1]
    win = [p for (_, p), x in zip(PRIMES264, c) if x == v]
    if len(s.values) == 2: return 'Every later ugly number is 2, 3 or 5 times an earlier one. The smallest of those three products comes next, so ×2 moves on.'
    if len(win) > 1: return f'{v} is offered by both ×{win[0]} and ×{win[1]}. Move both pointers, otherwise {v} would be listed twice.'
    others = sorted(x for x in c if x != v)
    rest = f'both other offers ({others[0]})' if others[0] == others[1] else f'{others[0]} and {others[1]}'
    tail = 'Only that pointer moves on to the next ugly number.' if len(s.values) < 7 else f'Just the ×{win[0]} pointer advances.'
    return f'×{win[0]} offers {v}, smaller than {rest}. {tail}'
scene(264, 'fast', view=view, start='while len(values)<n',
      plan=['Offer the next ×2, ×3 and ×5 products', 'Append the smallest', 'Advance every pointer that offered it'],
      intro='Do not test integers. Build ugly numbers from earlier ones. The first one is 1 by definition, so it is already in the list. One pointer per prime marks the earliest number not yet multiplied by it.',
      steps=[step('if next_value==c', plan=lambda s: 2 if sum(x == s.values[-1] for x in cands264(s)[1]) > 1 else 1, tone='good',
                  title=lambda s: f'Add {s.values[-1]} as ugly number {len(s.values)}',
                  calc=lambda s: f'smallest of {", ".join(map(str, cands264(s)[1]))} is {s.values[-1]}', say=pick264)],
      facts=lambda s: [('n', s._init.n, 'info')],
      outro=lambda s: f'The answer is {s._result}. Each round produced exactly one ugly number, with no wasted candidates.')

# ---------------------------------------------------------------- 649 Dota2 Senate
def rounds649(senate):
    """Replay of the simple simulation: (alive seats, speaker seat, banned seat) per ban."""
    alive, i, out = list(range(len(senate))), 0, []
    while len({senate[a] for a in alive}) > 1:
        o = next((i + d) % len(alive) for d in range(1, len(alive)) if senate[alive[(i + d) % len(alive)]] != senate[alive[i]])
        out.append((list(alive), alive[i], alive[o]))
        alive.pop(o)
        if o < i: i -= 1
        i = (i + 1) % len(alive)
    return out, alive
def round649(s): return rounds649(s._init.senate)[0][len(s._init.senate) - len(s.active)]
party649 = {'R': 'Radiant', 'D': 'Dire'}
def view(s):
    sen = s._init.senate; rs, final = rounds649(sen); n = len(sen)
    sp = ban = None
    if s._phase == 'step':
        alive, sp, ban = rs[n - len(s.active)]
    else:
        alive = final if s._phase == 'end' else list(range(n))
    mark = {k: 'dim' for k in range(n) if k not in alive}
    if sp is not None: mark.update({sp: 'good', ban: 'bad'})
    return [array('Senate seats in speaking order (R Radiant, D Dire)', list(sen), ptr=[('acts', sp, 'good'), ('out', ban, 'bad')], mark=mark),
            chips('Already banned', [f'seat {b}' for _, _, b in rs[:n - len(alive)]], empty='nobody')]
def ban649(s):
    sen = s._init.senate; rs, _ = rounds649(sen); k = len(sen) - len(s.active)
    alive, sp, ban = rs[k]
    me, them = party649[sen[sp]], party649[sen[ban]]
    if k == 0: return f'A senator\'s best move is to ban the opponent who would speak soonest. Seat {sp} ({me}) bans seat {ban}.'
    if ban < sp: return f'No {them} senator is left later in this round, so seat {sp} bans the one who speaks first next round: seat {ban}.'
    if k == len(rs) - 1: return f'Seat {sp} removes the last {them} senator. Only one party remains, so it announces victory.'
    between = [a for a in alive if sp < a < ban]
    if between: return f'Seat {sp} passes over its own side and bans seat {ban}, the next {them} senator still in the room.'
    return f'Seat {sp} ({me}) has the turn. The next {them} senator is at seat {ban}, so ban that one before it can act.'
scene(649, 'brute', view=view, start='while len(set(active))>1',
      plan=['Go round the seats in order', 'The speaker bans the next opponent', 'Stop when one party remains'],
      intro='Each senator in turn may ban another. Simulate it directly: the speaker removes the next opponent from the circle, until only one party is left.',
      steps=[step('active.pop(opponent)', before=True, plan=1, tone='bad',
                  title=lambda s: f'Seat {rounds649(s._init.senate)[0][len(s._init.senate) - len(s.active)][1]} bans seat {rounds649(s._init.senate)[0][len(s._init.senate) - len(s.active)][2]}', say=ban649)],
      facts=lambda s: [('=active', f'{len(s.active) - 1} left', 'alt'), ('=index', f'{s.index} (seat {round649(s)[1]})', 'active'), ('=opponent', f'{s.opponent} (seat {round649(s)[2]})', 'bad')] if stepping(s) else [],
      outro=lambda s: f'{s._result} wins. Every ban searched along the circle and shifted the list, which can cost a full pass each time.')

def turn649(t, n): return f'seat {t % n}' + (f' · round {t // n + 1}' if t >= n else '')
def view(s):
    sen = s._init.senate; n = len(sen)
    step_ = s._phase == 'step'
    rad = list(s.radiant) if s.radiant is not None else [i for i, c in enumerate(sen) if c == 'R']
    dire = list(s.dire) if s.dire is not None else [i for i, c in enumerate(sen) if c == 'D']
    alive = {t % n for t in rad + dire}
    mark = {k: 'dim' for k in range(n) if k not in alive}
    if step_: mark.update({s.r % n: 'good' if s.r < s.d else 'bad', s.d % n: 'good' if s.d < s.r else 'bad'})
    won = (rad if s.r < s.d else dire) if step_ else None
    return [array('Senate seats (R Radiant, D Dire)', list(sen), mark=mark, ptr=[('R front', s.r % n if step_ else None, 'info'), ('D front', s.d % n if step_ else None, 'alt')]),
            queue('Radiant turn numbers waiting', [f'{t} (seat {t % n})' for t in rad], mark={len(rad) - 1: 'good'} if step_ and s.r < s.d else {}),
            queue('Dire turn numbers waiting', [f'{t} (seat {t % n})' for t in dire], mark={len(dire) - 1: 'good'} if step_ and s.d < s.r else {})]
def duel649(s):
    n = len(s._init.senate); r, d = s.r, s.d
    win, lose = (r, d) if r < d else (d, r)
    wp, lp = ('Radiant', 'Dire') if r < d else ('Dire', 'Radiant')
    if r == 0 and d == 1: return f'Compare the two front turns. The smaller one speaks first: it bans the other, then waits for the next round at turn {win} + {n}.'
    if not (s.radiant if r > d else s.dire): return f'That was the last {lp} senator. The {lp} queue is empty, so the duel is over.'
    if wp == 'Dire': return f'This time Dire is earlier: {turn649(d, n)} comes before {turn649(r, n)}. The Radiant senator is banned for good.'
    if win >= n or lose >= n: return f'{turn649(win, n).capitalize()} still comes before {turn649(lose, n)}, so it bans and re-queues.'
    return f'Seat {win % n} speaks before seat {lose % n}, so {wp} bans first and returns to the back of its queue.'
scene(649, 'fast', view=view, start='while radiant and dire',
      plan=['Queue each party\'s turn numbers', 'The earlier front turn bans the other', 'The winner re-queues one round later'],
      intro='The next ban is always decided by the two earliest waiting senators, one from each party. So keep one queue of turn numbers per party.',
      steps=[step('radiant.append(r+size)', plan=2, tone='good', title=lambda s: f'Seat {s.r % len(s._init.senate)} bans seat {s.d % len(s._init.senate)}',
                  calc=lambda s: f'turn {s.r} < turn {s.d}; re-queue at {s.r + len(s._init.senate)}', say=duel649),
             step('dire.append(d+size)', plan=2, tone='good', title=lambda s: f'Seat {s.d % len(s._init.senate)} bans seat {s.r % len(s._init.senate)}',
                  calc=lambda s: f'turn {s.d} < turn {s.r}; re-queue at {s.d + len(s._init.senate)}', say=duel649)],
      outro=lambda s: f'{s._result} wins. Each duel removes one senator, so there are fewer duels than seats.')

# ---------------------------------------------------------------- 720 Longest Word in Dictionary
example(720, {'words': ['a', 'bat', 'app', 'appl', 'ap', 'apply', 'apple']}, 'apple')

def prefixes720(words, w): return ' · '.join(f'{w[:k]} ' + ('✓' if w[:k] in words else '✗') for k in range(1, len(w) + 1))
def ok720(words, w): return all(w[:k] in words for k in range(1, len(w) + 1))
def view(s):
    words = s._init.words; n = len(words)
    cur = words.index(s.word) if s.word is not None and s._phase == 'step' else None
    upto = n if s._phase == 'end' else (cur + 1 if cur is not None else 0)
    rows = [[w, prefixes720(words, w) if k < upto else '?', ('buildable' if ok720(words, w) else 'no') if k < upto else '?'] for k, w in enumerate(words)]
    mark = {} if cur is None else {cur: 'good' if ok720(words, words[cur]) else 'bad'}
    if s._phase == 'end': mark = {words.index(s._result): 'good'}
    return [table('Each word and every prefix it needs', ['word', 'prefixes in the list?', 'verdict'], rows, mark=mark)]
def fail720(s):
    w = s.word; miss = next(w[:k] for k in range(1, len(w) + 1) if w[:k] not in s._init.words)
    return f'"{miss}" is not in the list, so "{w}" cannot be built one letter at a time. Its length does not matter.'
def best720(s):
    w, old = s.word, s._prev.best or ''
    if not old: return f'Every prefix of "{w}" is itself a word, so it can be built letter by letter. It becomes the best.'
    if len(w) > len(old): return f'"{w}" is buildable and longer than "{old}".'
    return f'"{w}" ties "{old}" on length. The smaller word in dictionary order wins: "{w}".'
def keep720(s):
    w, b = s.word, s.best
    if len(w) < len(b): return f'"{w}" is buildable, but shorter than "{b}".'
    return f'"{w}" is buildable and as long as "{b}", but it comes later in dictionary order, so "{b}" stays.'
scene(720, 'brute', view=view, start='best=""',
      plan=['Take a word', 'Check that every prefix is also a word', 'Keep the longest, then the smallest'],
      intro='A word counts only if it can grow one letter at a time, with every step also a word. Check all prefixes of every word.',
      steps=[step('if all(', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'"{s.word}" cannot be built', say=fail720),
             step('best=word', plan=2, tone='good', title=lambda s: f'"{s.word}" wins for now',
                  calc=lambda s: f'length {len(s.word)}', say=lambda s: best720(s)),
             step('if len(word)>len(best) or', plan=2, tone='info', where=lambda s: not s._branch, title=lambda s: f'"{s.word}" does not beat "{s.best}"', say=keep720)],
      outro=lambda s: f'The answer is "{s._result}". Shared prefixes such as "a" and "ap" were looked up again for every longer word.')

def tree720(s, state, cur):
    words = s._init.words
    order, seen = [], set()
    for w in sorted(words):
        for k in range(1, len(w) + 1):
            if w[:k] not in seen: seen.add(w[:k]); order.append(w[:k])
    nodes = [('start', None, '""', 'good')]
    for p in order:
        tok = state.get(p, 'plain' if p in words else 'dim')
        if p == cur: tok = 'active' if tok in ('plain', 'dim') else tok
        nodes.append((p, p[:-1] or 'start', p, tok))
    return nary('Prefix tree (faded nodes are not words in the list)', nodes)
def view(s):
    words = sorted(s._init.words)
    cur = s.word if s._phase == 'step' else None
    built = set(s.buildable or ()) - {''}
    k = words.index(s.word) if cur is not None else (len(words) if s._phase == 'end' else -1)
    state = {w: 'info' if s._phase == 'end' else 'good' for w in built}
    state.update({w: 'bad' for j, w in enumerate(words) if j <= k and w not in built})
    if s._phase == 'end': state[s._result] = 'good'
    return [chips('Words sorted in dictionary order', words, mark={**{j: 'done' for j in range(max(k, 0) if cur is not None else 0)}, **({k: 'active'} if cur is not None else {words.index(s._result): 'good'} if s._phase == 'end' else {})}),
            tree720(s, state, cur)]
def add720(s):
    w, old = s.word, s._prev.best or ''
    if len(w) == 1: return 'A one-letter word can always be built.'
    if len(w) == 2: return f'Its parent "{w[:-1]}" can be built, so this word can too.'
    if len(w) == 3: return f'"{w[:-1]}" can be built, so "{w}" can too: the longest so far.'
    if len(w) > len(old) and len(w) == 4: return f'The chain keeps growing by one letter: "{w}" now leads.'
    if len(w) > len(old): return f'"{w}" extends "{w[:-1]}", giving length {len(w)}: the new best.'
    return f'"{w}" is buildable too, but not longer than "{old}". Sorted order means the earlier word wins the tie.'
def miss720(s): return f'"{s.word[:-1]}" was never marked buildable, so "{s.word}" hangs on a missing step. No need to check anything shorter.'
scene(720, 'fast', view=view, start='for word in sorted',
      plan=['Sort the words', 'Buildable if the word minus its last letter is', 'Keep only a strictly longer word'],
      intro='Sort the words first. Then each word only asks about the word without its last letter: its parent in the tree.',
      steps=[step('if len(word)>len(best):best=word', plan=lambda s: 2 if s.best == s.word else 1, tone=lambda s: 'good',
                  title=lambda s: f'"{s.word}" is buildable', say=add720),
             step('if word[:-1] in buildable', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'"{s.word}" is cut off', say=miss720)],
      outro=lambda s: f'The answer is "{s._result}". Each word needed a single parent lookup after sorting.')

# ---------------------------------------------------------------- 1673 Find the Most Competitive Subsequence
example(1673, {'nums': [5, 4, 7, 3, 8, 2, 6], 'k': 4}, [3, 8, 2, 6])

def pos1673(nums, vals):
    out, j = [], 0
    for v in vals:
        j = nums.index(v, j); out.append(j); j += 1
    return out
def view(s):
    nums = s._init.nums
    cand = s.candidate if s._phase == 'step' else None
    best = s.best if s._phase != 'start' else None
    k = s._init.k
    idx = pos1673(nums, cand) if cand else (pos1673(nums, s._result) if s._phase == 'end' else [])
    tone = 'good' if s._phase == 'end' or (cand is not None and cand == best) else 'info'
    return [array('Numbers', nums, mark={i: tone for i in idx}),
            array('Best subsequence so far', list(best) if best else [''] * k, index=False, mark={j: 'good' for j in range(k)} if best else {})]
def seen1673(s):
    from itertools import combinations
    return list(combinations(s._init.nums, s._init.k)).index(s.candidate) + 1
def cmp1673(s):
    c, b = s.candidate, s.best
    if seen1673(s) == 1: return 'More competitive means smaller at the first place where two sequences differ. The first choice is the best by default.'
    all_ = ' '.join(map(str, c))
    if c == b:
        old = s._prev.best; j = next(i for i in range(len(c)) if c[i] != old[i])
        if j == 0: return f'It opens with {c[0]} instead of {old[0]}. A smaller first element beats everything that follows.'
        return f'Same start as before, then {c[j]} beats {old[j]} in place {j + 1}, so {all_} takes over.'
    j = next(i for i in range(len(c)) if c[i] != b[i])
    if j == 0: return f'{all_} opens with {c[0]}, above the {b[0]} of the best. Place 1 already loses.'
    return f'After the shared {" ".join(map(str, c[:j]))}, place {j + 1} has {c[j]} against {b[j]}: larger, so {all_} loses.'
def improved1673(s): return s.best == s.candidate
scene(1673, 'brute', view=view, start='best=None',
      plan=['Choose a set of positions, keeping order', 'Compare with the best, left to right', 'Keep the smaller one'],
      intro=lambda s: f'Pick {s._init.k} numbers without reordering them, as small as possible from the left. The direct way tries every such choice.',
      steps=[step('if best is None or candidate<best', plan=lambda s: 2 if improved1673(s) else 1, tone=lambda s: 'good' if improved1673(s) else 'bad',
                  title=lambda s: f'Choice {seen1673(s)}: ' + ('new best' if improved1673(s) else 'not better'),
                  calc=lambda s: ' '.join(map(str, s.candidate)) + ('' if improved1673(s) else '  loses to  ' + ' '.join(map(str, s.best))), say=cmp1673)],
      facts=lambda s: [('k', s._init.k, 'info'), ('best', joined(s.best), 'good'), ('candidate', joined(s.candidate), 'active')],
      outro='All 35 choices were built and compared one at a time. The count explodes as the list grows; a stack builds the winner directly.')

def read1673(s):
    st_ = s.stack or []
    return None if s.number is None else s._init.nums.index(s.number)
def view(s):
    nums = s._init.nums; st_ = list(s.stack or [])
    i = read1673(s) if s._phase == 'step' else None
    kept = pos1673(nums, st_)
    mark = {j: 'dim' for j in range((i + 1) if i is not None else (len(nums) if s._phase == 'end' else 0)) if j not in kept}
    mark.update({j: 'good' if s._phase == 'end' else 'info' for j in kept})
    if i is not None: mark[i] = 'active'
    return [array('Numbers', nums, ptr=[('now', i, 'active')], mark=mark),
            stack('Kept so far (the stack)', st_, side=False, mark={len(st_) - 1: 'active'} if st_ and s._phase == 'step' else {})]
def drop1673(s):
    num = s.number; old = s._prev.stack[-1]
    if s.remaining == len(s._init.nums) - s._init.k - 1: return f'{num} is smaller than {old} and can stand in its place. Dropping {old} is allowed because enough numbers remain to fill {s._init.k} places.'
    if not s.remaining: return f'Drop {old} for the smaller {num}. That was the last allowed removal: from now on every number stays.'
    return f'{old} is also larger than {num}, so it goes too. An earlier place matters more than anything after it.'
def keep1673(s):
    nums, num, st_ = s._init.nums, s.number, list(s.stack)
    if len(st_) == 1: return f'Nothing is kept yet. {num} takes the first place for now.' if num == nums[0] else f'The stack emptied, so {num} now holds the first place.'
    below = st_[-2]
    if not s.remaining and below > num: return f'{num} is smaller than {below}, but no removals are left. Dropping {below} would leave fewer than {s._init.k} numbers.'
    if below < num: return f'{below} is already smaller than {num}, so swapping them would make the result worse. Keep both.'
    return f'No removals remain, so {num} must be kept.'
scene(1673, 'fast', view=view, start='for number in nums',
      plan=['Count how many numbers may be dropped', 'Drop larger kept numbers while allowed', 'Keep the new number'],
      intro=lambda s: f'Keeping {s._init.k} of {len(s._init.nums)} means exactly {len(s._init.nums) - s._init.k} drops. Spend them on large numbers that sit early, when something smaller arrives.',
      steps=[step('remaining-=1', plan=1, tone='bad', title=lambda s: f'{s.number} pushes out {s._prev.stack[-1]}',
                  calc=lambda s: f'{s._prev.stack[-1]} > {s.number}; drops left {s.remaining}', say=drop1673),
             step('stack.append(number)', plan=2, tone='move', title=lambda s: f'Keep {s.number}', say=keep1673)],
      facts=lambda s: [('k', s._init.k, 'info')],
      outro=lambda s: f'The first {s._init.k} kept numbers are the answer. Each number entered the stack once and left at most once.')

# ---------------------------------------------------------------- 2289 Steps to Make Array Non-decreasing
def history2289(nums):
    rows = [list(range(len(nums)))]
    while True:
        a = rows[-1]; b = [x for k, x in enumerate(a) if k == 0 or nums[a[k - 1]] <= nums[x]]
        if len(a) == len(b): return rows
        rows.append(b)
def view(s):
    nums = s._init.nums; hist = history2289(nums); n = len(nums)
    r = 0 if s._phase == 'start' else (len(hist) - 1 if s._phase == 'end' else s.rounds)
    pick = s._sub
    shown = hist[:r + 1]
    rows = [[nums[i] if i in alive else '' for i in range(n)] for alive in shown] + [[None] * n for _ in range(len(hist) - len(shown))]
    mark = {}
    if pick == 'mark':
        a = hist[r]; b = hist[r + 1] if r + 1 < len(hist) else a
        removed = [(a[k - 1], x) for k, x in enumerate(a) if x not in b]
        mark.update({(r, left): 'info' for left, _ in removed})
        mark.update({(r, value): 'bad' for _, value in removed})
    if s._phase == 'end' or pick == 'final': mark = {(r, i): 'good' for i in hist[r]}
    return [grid('Array after each round (blank = already removed)', rows, mark=mark, rows_head=['start'] + [f'round {k}' for k in range(1, len(hist))])]
def gone2289(s):
    nums, r = s._init.nums, s.rounds; h = history2289(nums)
    a, b = h[r], h[r + 1]
    return [(nums[a[k - 1]], nums[x]) for k, x in enumerate(a) if x not in b]
def mark2289(s):
    g = gone2289(s)
    if s.rounds == 0: return f'A number is removed when its left neighbour is larger. All such numbers go at the same moment: {", ".join(str(b) for _, b in g)}.'
    pairs = ' and '.join(f'{b} now sits right of {a}' for a, b in g)
    if len(g) > 1: return f'The neighbours changed: {pairs}. Both are smaller than their new neighbour, so both go.'
    return f'One loser is left: {pairs}, so this round removes only that number.'
def after2289(s):
    if s.rounds == 1: return 'Removing a number gives the next one a new left neighbour, so another pass over the array is needed.'
    if s.rounds == len(history2289(s._init.nums)) - 1: return 'Every left neighbour is now no larger than the number after it, although one more pass is needed to notice.'
    return 'The same large number keeps meeting the next survivor, so it can keep removing for several rounds.'
scene(2289, 'brute', view=view, start='rounds=0',
      plan=['Find numbers smaller than their left neighbour', 'Remove them all together', 'Repeat until nothing is removed'],
      intro='Each round removes every number that is smaller than the one directly to its left. Count the rounds by simply performing them.',
      steps=[step('following=[', plan=0, tone='bad', where=lambda s: len(s.following) < len(s.work), expand=lambda s: ['mark'],
                  title=lambda s: f'Round {s.rounds + 1}: mark the losers', calc=lambda s: ', '.join(f'{a} > {b}' for a, b in gone2289(s)), say=mark2289),
             step('if len(following)==len(work)', where=lambda s: len(s.following) == len(s.work), expand=lambda s: ['final'], plan=2, tone='good',
                  title='A pass removes nothing', say=lambda s: f'In {", ".join(map(str, s.work))}, no number is smaller than its left neighbour. Stop: {s.rounds} rounds removed something.'),
             step('rounds+=1', plan=lambda s: 2 if s.rounds == len(history2289(s._init.nums)) - 1 else 1, tone='move', title=lambda s: f'Round {s.rounds} done', say=after2289)],
      outro=lambda s: f'The answer is {s._result}. Every round rescanned the whole array, up to once per element in the worst case.')

def view(s):
    nums = s._init.nums; n = len(nums)
    st_ = [tuple(x) for x in (s.stack or [])]
    cnt = (n, waits2289(nums)) if s._phase == 'end' else s._sub
    done = cnt[0] if cnt else 0
    return [array('Numbers', nums, ptr=[('now', done - 1 if s._phase == 'step' else None, 'active')], mark={done - 1: 'active'} if s._phase == 'step' else {}),
            array('Round in which each is removed (0 = never)', (cnt[1] if cnt else []) + [''] * (n - (len(cnt[1]) if cnt else 0)),
                  mark={done - 1: 'good'} if s._phase == 'step' and len(cnt[1]) == done else {}),
            stack('Blockers (value · round removed)', st_, show=lambda p: f'{p[0]} · {p[1]}')]
def waits2289(nums):
    st_, out = [], []
    for x in nums:
        w = 0
        while st_ and st_[-1][0] <= x: w = max(w, st_.pop()[1])
        w = w + 1 if st_ else 0; st_.append((x, w)); out.append(w)
    return out
def info_pop2289(s):
    n = len(s._prev._sub[1]) if s._prev is not None and s._prev._sub else 0
    return [(n + 1, waits2289(s._init.nums)[:n])]
def info_push2289(s):
    n = len(s._prev._sub[1]) if s._prev is not None and s._prev._sub else 0
    return [(n + 1, waits2289(s._init.nums)[:n + 1])]
def pop2289(s):
    old_v, old_w = s._prev.stack[-1]; x = s.number
    rounds = lambda k: f'{k} round' + ('s' if k != 1 else '')
    if old_w == 0:
        if old_v == x: return f'Equal counts too: the earlier {old_v} is no larger than this {x}, so it cannot remove anything from here on.'
        return f'{x} is at least as large as {old_v}, so {old_v} can no longer be the one that removes what follows. It leaves the stack.'
    if old_v == x: return f'Equal counts too: {x} is not larger than {x}. The earlier {x} goes in round {old_w}, and only after that can a larger number reach this one.'
    if s.wait > old_w: return f'{old_v} goes in round {old_w}, sooner than a number already popped. The longest wait stays {s.wait}.'
    if old_w == 1: return f'{old_v} stands in the way and vanishes in round 1, so {x} waits at least {rounds(s.wait)}.'
    return f'{old_v} takes {rounds(old_w)} to vanish. Until then it shields {x} from anything further left.'
def push2289(s):
    x, w, st_ = s.number, s.wait, [tuple(p) for p in s.stack]
    idx = s._sub[0] - 1
    if idx == 0: return 'The first number has nothing on its left, so it is never removed. It goes on the stack as a possible blocker.'
    if len(st_) == 1: return f'Nothing larger than {x} remains on its left, so nothing can ever remove it: round 0, whatever was popped.'
    big = st_[-2][0]
    if len(s._prev.stack) == len(st_) - 1 and w == 1: return f'{big} on top is larger than {x} and adjacent to it, so {x} is removed in the very first round.'
    return f'{big} is the nearest larger number on the left. The smaller ones in between must vanish first, so {x} goes in round {w}.'
scene(2289, 'fast', view=view, start='for number in nums',
      plan=['Read numbers left to right', 'Pop smaller blockers, keeping their longest wait', 'Add one if a larger number remains'],
      intro='Instead of simulating rounds, ask for each number: in which round does it disappear? The answer is the latest of those rounds.',
      steps=[step('wait=max(wait,stack.pop()[1])', plan=1, tone='bad', expand=info_pop2289, title=lambda s: f'{s.number} clears {s._prev.stack[-1][0]}',
                  calc=lambda s: f'longest wait among popped: {s.wait}', say=pop2289),
             step('best=max(best,wait)', plan=2, tone=lambda s: 'good' if s.wait else 'move', expand=info_push2289,
                  title=lambda s: f'{s.number}: round {s.wait}' if s.wait else f'{s.number} is never removed', say=push2289)],
      outro=lambda s: f'The answer is {s._result}: the latest removal round. Each number was pushed once and popped at most once.')

# ---------------------------------------------------------------- 2866 Beautiful Towers II
example(2866, {'maxHeights': [3, 5, 4, 6, 1]}, 18)

def mountain2866(h, p):
    out = list(h)
    for i in range(p - 1, -1, -1): out[i] = min(out[i + 1], h[i])
    for i in range(p + 1, len(h)): out[i] = min(out[i - 1], h[i])
    return out
def best_peak2866(h): return max(range(len(h)), key=lambda p: sum(mountain2866(h, p)))
def view(s):
    h = s._init.maxHeights; p = s.peak if s._phase == 'step' else None
    if s._sub == 'walk':
        i = s.index; m = mountain2866(h, p)
        built = set(range(i, p + 1)) if i < p else set(range(0, i + 1))
        return [bars('Height limits at first, then the towers each peak allows', [m[k] if k in built else h[k] for k in range(len(h))],
                     mark={**{k: 'dim' for k in range(len(h)) if k not in built}, i: 'active'}, ptr=[('peak', p, 'info'), ('now', i, 'active')])]
    if s._phase == 'end': p = best_peak2866(h)
    towers = mountain2866(h, p) if p is not None else list(h)
    return [bars('Height limits at first, then the towers each peak allows', towers, mark={} if p is not None else {k: 'dim' for k in range(len(h))}, ptr=[('peak', p, 'good' if s._phase == 'end' else 'active')])]
def peak2866(s):
    h = s._init.maxHeights; p = s.peak; m = mountain2866(h, p)
    if p == 0: return 'With the peak first, heights may only fall to the right, so each tower is capped by every limit before it.'
    if s.total > (s._prev.best or 0):
        return f'Peak at {p} keeps {", ".join(map(str, m))}. That is the tallest total so far.'
    cut = [i for i in range(len(h)) if m[i] < h[i]]
    if h[p] == 1: return f'A peak of height 1 forces every tower down to 1. The peak itself limits everything.'
    return f'Positions {", ".join(map(str, cut))} must be lowered to keep the slopes. The total does not beat {s.best}.'
def walk2866(s):
    h = s._init.maxHeights; i, p = s.index, s.peak; m = mountain2866(h, p)
    near = m[i + 1] if i < p else m[i - 1]
    if m[i] < h[i]: return f'Position {i} allows {h[i]}, but its neighbour toward the peak is only {near}. To keep the slope it is cut to {m[i]}.'
    return f'Position {i} can use its full limit {h[i]}: that is no taller than the {near} beside it on the peak side.'
scene(2866, 'brute', view=view, start='best=0',
      plan=['Choose the peak', 'Walk outwards, never rising', 'Keep the largest total'],
      intro='Heights must rise to one peak and then fall, within the limits. Try each position as the peak and build as tall as allowed.',
      steps=[step('total+=limit', plan=1, tone='move', expand=lambda s: ['walk'], title=lambda s: f'Peak {s.peak}: position {s.index} gets {s.limit}',
                  calc=lambda s: f'total so far: {s.total}', say=walk2866),
             step('best=max(best,total)', plan=lambda s: 2 if s.total > (s._prev.best or 0) else 1, tone=lambda s: 'good' if s.total > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Peak at position {s.peak}: total {s.total}', calc=lambda s: ' + '.join(map(str, mountain2866(s._init.maxHeights, s.peak))) + f' = {s.total}', say=peak2866)],
      facts=lambda s: [('maxHeights', ', '.join(map(str, s._init.maxHeights)), 'alt'), ('height', 'hidden')],
      outro=lambda s: f'The answer is {s._result}. Each peak walked the whole array again.')

def second2866(s): return s._call is not None and s._call.id == 2
def view(s):
    h = s._init.maxHeights; n = len(h)
    inside = s._call is not None and s._call.name == 'sums' and s._phase == 'step'
    combine = isinstance(s._sub, int); popping = s._sub == 'pop'
    lr = sums2866(h); rr = sums2866(h[::-1])[::-1]
    i = None; left_done = 0; right_from = n; both = []
    towers = [0] * n
    if inside:
        j = len(s.answer) - (0 if popping else 1)
        if second2866(s): i = n - 1 - j; left_done = n; right_from = i + 1 if popping else i
        else: i = j; left_done = j if popping else j + 1
        side = mountain2866(h, i)
        towers = [side[k] if (k >= i if second2866(s) else k <= i) else 0 for k in range(n)]
    elif combine:
        i = s._sub; left_done = n; right_from = 0; both = [lr[k] + rr[k] - h[k] for k in range(i + 1)]
        towers = mountain2866(h, i)
    elif s._phase == 'end':
        left_done = n; right_from = 0; both = [lr[k] + rr[k] - h[k] for k in range(n)]
        i = best_peak2866(h); towers = mountain2866(h, i)
    rows = [list(h), towers if i is not None else [None] * n, [lr[k] if k < left_done else None for k in range(n)], [rr[k] if k >= right_from else None for k in range(n)], both + [None] * (n - len(both))]
    mark = {}
    if inside: mark.update({(1, i): 'active', (3 if second2866(s) else 2, i): 'active'})
    if combine: mark.update({(2, i): 'info', (3, i): 'alt', (4, i): 'good' if both[i] == max(both) else 'active'})
    if s._phase == 'end': mark[4, i] = 'good'
    st_ = [tuple(x) for x in (s.stack or [])] if inside else []
    return [grid('Totals with the peak at each position (towers = shape now)', rows, mark=mark, rows_head=['limit', 'towers', 'left side', 'right side', 'whole']),
            stack('Flat runs (height × width)', st_, show=lambda p: f'{p[0]} × {p[1]}')]
def cards2866(s):
    h = s._init.maxHeights
    if not stepping(s): return []
    if isinstance(s._sub, int):
        return [('=a', sums2866(h)[s._sub], 'info'), ('=b', sums2866(h[::-1])[::-1][s._sub], 'info'), ('=h', h[s._sub], 'active'), ('=left', count_de(s.left), 'alt'), ('=right', count_de(s.right), 'alt')]
    return [('=stack', count_de(s.stack, 'run', 'runs'), 'alt'), ('=height', s.height, 'active'), ('=count', s.count, 'info'), ('=total', s.total, 'good')] + ([('=left', count_de(s.left), 'alt')] if s.left is not None else [])
def sums2866(v):
    return [sum(mountain2866(v[:i + 1], i)) for i in range(len(v))]
def side2866(s):
    h = s._init.maxHeights; j = len(s.answer) - 1; x = s.height
    values = h[::-1] if second2866(s) else h
    runs = []
    for v in values[:j]:
        width = 1
        while runs and runs[-1][0] > v: width += runs.pop()[1]
        runs.append((v, width))
    popped = [p for p in runs if p[0] > x]
    where = 'Now the same from the right. ' if second2866(s) and j == 0 else ''
    if j == 0: return where + 'A single tower takes its full limit and forms a run of width 1.'
    if popped:
        cut = ', '.join(f'{a} × {b}' for a, b in popped[::-1])
        if len(popped) == 1: return f'{x} is lower than the run {cut}, so it shrinks to {x}. Take its old total off and merge into one run of width {s.count}.'
        return f'{x} is lower than the runs {cut}. All of them shrink to {x} and merge into one run of width {s.count}.'
    return f'{x} is not lower than the run beside it, so nothing shrinks. Add {x} × 1 to the running total.'
def beats2866(s):
    h = s._init.maxHeights
    totals = [a + b - c for a, b, c in zip(sums2866(h), sums2866(h[::-1])[::-1], h)]
    return s._sub == 0 or totals[s._sub] > max(totals[:s._sub])
def join2866(s):
    h = s._init.maxHeights; i = s._sub; l, r = sums2866(h)[i], sums2866(h[::-1])[::-1][i]
    total = l + r - h[i]
    prior = [sums2866(h)[k] + sums2866(h[::-1])[::-1][k] - h[k] for k in range(i)]
    if i == 0: return f'Join both sides at a peak. The peak tower appears in both totals, so subtract its {h[i]} once.'
    if total > max(prior): return f'Peak at {i} gives {total}, better than any earlier peak.'
    return f'Peak at {i} gives {total}; the best stays {max(prior)}.'
def drop2866(s):
    w = 'towers' if s.width > 1 else 'tower'
    return f'{s.old} is taller than the new {s.height}, so take {s.old} × {s.width} = {s.old * s.width} off the total. Its {s.width} {w} will rejoin at height {s.height}.'
scene(2866, 'fast', view=view, start='left=sums',
      plan=['Total for the rising side, left to right', 'The same from the right', 'Join both at each peak'],
      intro='Extending the peak one step right only lowers the earlier towers taller than it. Keep equal heights as runs on a stack and update the total.',
      steps=[step('count+=width', plan=lambda s: 1 if second2866(s) else 0, tone='bad', expand=lambda s: ['pop'],
                  title=lambda s: f'Pop the run {s.old} × {s.width}', calc=lambda s: f'total left: {s.total}', say=drop2866),
             step('answer.append(total)', plan=lambda s: 1 if second2866(s) else 0, tone='info',
                  title=lambda s: f'{"Right" if second2866(s) else "Left"} total at position {len(s._init.maxHeights) - len(s.answer) if second2866(s) else len(s.answer) - 1}: {s.total}',
                  calc=lambda s: ' + '.join(f'{a}×{b}' for a, b in s.stack) + f' = {s.total}', say=side2866),
             step('return max(', before=True, plan=2, expand=lambda s: range(len(s._init.maxHeights)), tone=lambda s: 'good' if beats2866(s) else 'info', title=lambda s: f'Peak at position {s._sub}',
                  calc=lambda s: f'{sums2866(s._init.maxHeights)[s._sub]} + {sums2866(s._init.maxHeights[::-1])[::-1][s._sub]} − {s._init.maxHeights[s._sub]} = {sums2866(s._init.maxHeights)[s._sub] + sums2866(s._init.maxHeights[::-1])[::-1][s._sub] - s._init.maxHeights[s._sub]}', say=join2866)],
      facts=lambda s: cards2866(s),
      outro=lambda s: f'The answer is {s._result}. Two stack passes and one join replace rebuilding the mountain for every peak.')

# ---------------------------------------------------------------- 732 My Calendar III
def bk732(s): return s._init.operations
def done732(s): return len(s.answer or []) if s._phase != 'start' else 0
def busiest732(bs):
    return max(sorted(p for p, _ in bs), key=lambda p: sum(a <= p < b for a, b in bs))
def cal732(bs, new=None, label='Bookings so far (a booking ends just before its end time)', at=None):
    point = at if at is not None else busiest732(bs) if bs else None
    items = [(a, b, 'active' if k == new else 'good' if a <= point < b else 'info', f'{a}–{b}') for k, (a, b) in enumerate(bs)]
    n = sum(a <= point < b for a, b in bs) if bs else 0
    return intervals(label, [('', items)], marker=(point, f'{n} at {point}') if bs else None)
def view(s):
    n = done732(s); bs = bk732(s)[:n]
    if s._sub and s._sub[0] == 'check':
        n = len(s.booked); bs = bk732(s)[:n]
        cal = cal732(bs, new=s._sub[1], at=s.point)
    else: cal = cal732(bs, new=n - 1 if s._phase == 'step' else None)
    return [cal,
            ops('Bookings in order, with the answer after each', [f'{a}–{b}' for a, b in bk732(s)], current=n - 1 if s._phase == 'step' else (len(bk732(s)) if s._phase == 'end' else None), results=list(s.answer or []) + [None] * (len(bk732(s)) - len(s.answer or [])) if s._phase != 'start' else None)]
def index732(s):
    sub = s._prev._sub
    return ('check', sub[1] + 1 if sub and sub[0] == 'check' and len(s._prev.booked) == len(s.booked) else 0)
def point732(s):
    k = s._sub[1]; n = len(s.booked); names = ' and '.join(f'{a}–{b}' for a, b in s.booked if a <= s.point < b)
    again = f' Time {s.point} is visited once more: {s.booked[k][0]}–{s.booked[k][1]} starts there too.' if s.point in [a for a, _ in s.booked[:k]] else ''
    if n == 1: return f'Overlap can only rise where a booking starts, so only start times are checked. At {s.point} just {names} is running.'
    return f'With {n} bookings, time {s.point} (start of {s.booked[k][0]}–{s.booked[k][1]}) lies inside {names}.' + again
def check732(s):
    n = len(s.answer); a, b = bk732(s)[n - 1]; best = s.answer[-1]; old = s.answer[-2] if n > 1 else 0
    if n == 1: return 'The only start time has been checked, so the answer after one booking is 1.'
    if n == 2: return f'{a}–{b} touches no other booking, so the most that run at once is still 1.'
    if best > old: return f'{a}–{b} lands on top of the earlier bookings. At time {busiest732(bk732(s)[:n])}, {best} run at once.'
    return f'{a}–{b} adds overlap somewhere, but no moment exceeds {best}.'
scene(732, 'brute', view=view, start='booked=[]',
      plan=['Add the booking', 'Count active bookings at every start time', 'Report the largest count'],
      intro='After each new booking, report the largest number of bookings running at the same moment. Direct method: count again at every start time.',
      steps=[step('best=max(best,active)', plan=1, tone='info', expand=lambda s: [index732(s)],
                  title=lambda s: f'Time {s.point}: {s.active} active', calc=lambda s: f'most so far this round: {s.best}', say=point732),
             step('answer.append(best)', plan=2, tone=lambda s: 'good' if len(s.answer) == 1 or s.answer[-1] > s.answer[-2] else 'info',
                  title=lambda s: f'After {bk732(s)[len(s.answer) - 1][0]}–{bk732(s)[len(s.answer) - 1][1]}: {s.answer[-1]}',
                  calc=lambda s: f'most running at once: {s.answer[-1]}', say=check732)],
      facts=lambda s: [('start', 'hidden'), ('end', 'hidden'), ('point', s.point, 'active'), ('answer', count_de(s.answer), 'alt')],
      outro=lambda s: f'Answers: {", ".join(map(str, s._result))}. Each call compared every start with every booking, repeating nearly all earlier counting.')

def sweep732(s):
    changes = s.changes or {}; rows = []; a = 0
    for p in sorted(changes):
        a += changes[p]; rows.append((p, changes[p], a))
    return rows
last732 = lambda s: s._sub == 'sweep' and s.point == max(s.changes)
def view(s):
    swept = s._sub == 'sweep'
    n = 0 if s._phase == 'start' else (len(s.answer) + (0 if s._phase == 'end' else 1))
    bs = bk732(s)[:n]
    rows = sweep732(s) if s._phase != 'start' else []
    top = max((r[2] for r in rows), default=0)
    mark = {}
    if swept and not last732(s): mark = {k: 'active' for k, r in enumerate(rows) if r[0] == s.point}
    elif swept or s._phase == 'end': mark = {k: 'good' for k, r in enumerate(rows) if r[2] == top}
    elif rows: mark = {k: 'active' for k, r in enumerate(rows) if r[0] in (s.start, s.end)}
    done = swept or s._phase == 'end'
    cells = {(row, k): t for k, t in mark.items() for row in (0, 1)}
    return [cal732(bs, new=n - 1 if s._phase == 'step' else None),
            grid('Boundary changes, in time order', [[f'+{c}' if c > 0 else c for _, c, _ in rows], [a if done and (not swept or p <= s.point) else None for p, _, a in rows]] if rows else [],
                 mark=cells, rows_head=['+/−', 'now'], cols_head=[p for p, _, _ in rows], cell=28)]
def mark732(s):
    a, b = s.start, s.end; k = len(s.answer)
    if k == 0: return f'A booking changes the count only at its two ends: one more at {a}, one fewer at {b}. Nothing in between needs storing.'
    if s._prev.changes and a in s._prev.changes: return f'Time {a} already had a change, so the counts add together there. Then −1 at {b}.'
    return f'Record +1 at {a} and −1 at {b}. The earlier boundaries stay as they are.'
def total732(s):
    k = len(s.answer) + 1; c = s.changes[s.point]; now = s.active
    body = f'Sweep {k}, time {s.point}: {"+" if c >= 0 else "−"}{abs(c)} takes the count from {now - c} to {now}.'
    if last732(s): return body + f' That was the last boundary, so the answer is {s.best}.'
    if k == 1 and s.point == min(s.changes): return 'Walk the boundaries in time order, adding each change to a running count. Its highest value is the answer.'
    return body
scene(732, 'fast', view=view, start='answer=[]',
      plan=['Mark +1 at the start and −1 at the end', 'Walk the boundaries in time order', 'The highest running count is the answer'],
      intro='The number of active bookings only changes where one starts or ends. Store those changes and add them up from left to right.',
      steps=[step('changes[end]-=1', plan=0, tone='move', expand=lambda s: ['mark'], title=lambda s: f'Book {s.start}–{s.end}', calc=lambda s: f'+1 at {s.start}, −1 at {s.end}', say=mark732),
             step('best=max(best,active)', plan=lambda s: 2 if last732(s) else 1, expand=lambda s: ['sweep'], tone=lambda s: 'good' if last732(s) else 'info',
                  title=lambda s: f'Sweep done: answer {s.best}' if last732(s) else f'At {s.point}: {s.active} running', calc=lambda s: f'highest so far: {s.best}', say=total732)],
      facts=lambda s: [('start', 'hidden'), ('end', 'hidden'), ('point', s.point if s._sub == 'sweep' else 'hidden', 'active'), ('answer', count_de(s.answer), 'alt')] + ([('active', 'hidden'), ('best', 'hidden')] if s._sub == 'mark' else []),
      outro=lambda s: f'Answers: {", ".join(map(str, s._result))}. One walk over the boundaries per booking replaces comparing every pair.')

# ---------------------------------------------------------------- 330 Patching Array
def rows330(n): return [[v if v <= n else None for v in range(a, a + 10)] for a in range(1, n + 1, 10)]
def cell330(v): return ((v - 1) // 10, (v - 1) % 10)
def sums330(s, covered, new, gap=None):
    n = s._init.n
    mark = {cell330(v): 'good' for v in covered if 1 <= v <= n}
    mark.update({cell330(v): 'info' for v in new if 1 <= v <= n})
    if gap is not None and gap <= n: mark[cell330(gap)] = 'active'
    return grid(f'Totals 1 to {n} (green: can be made, blue: just gained)', rows330(n), mark=mark, axis=False)
def new330(s): return sorted(set(s.reachable or {0}) - set((s._prev.reachable if s._prev is not None else None) or {0}))
def view(s):
    nums = s._init.nums; step_ = s._phase == 'step'
    have = set(s.reachable or {0}) - {0}
    patching = step_ and s.missing is not None
    used = None if patching or not step_ else nums.index(s.number)
    return [array('Numbers given', nums, mark={used: 'active'} if used is not None else {}),
            sums330(s, have, new330(s) if step_ else [], gap=s.missing if patching else None)]
def add330(s):
    x, got = s.number, new330(s)
    if len(got) == 1 and s.number == s._init.nums[0]: return f'With only {x}, the only total is {x}. Each new number can be added on top of every total already possible.'
    return f'{x} on its own, or on top of an older total, gives {", ".join(map(str, got))}.'
def patch330(s):
    m, got = s.missing, new330(s)
    if s.patches == 1: return f'{m} is the smallest total that cannot be made. Only a number of {m} or less can help make it, and {m} itself reaches furthest.'
    return f'The next hole is {m}. Adding {m} fills it and every other total up to {s._init.n}.'
def parts330(s, m):
    from itertools import combinations
    pool = list(s._init.nums); made = {0}
    for x in pool: made |= {v + x for v in made}
    for x in range(1, m):
        if x not in made: pool.append(x); made |= {v + x for v in made}
    for size in range(1, len(pool) + 1):
        for group in combinations(pool, size):
            if sum(group) == m: return list(group)
def have330(s):
    g = parts330(s, s.missing)
    if len(g) == 1: return f'{s.missing} is itself one of the numbers in hand.'
    how = ' + '.join(map(str, g))
    if s.missing == 3: return f'3 is already possible as {how}, so no patch is needed.'
    return f'{how} = {s.missing}, so this total is already there.'
scene(330, 'brute', view=view, start='for number in nums',
      plan=['Record every total the numbers can make', 'Find the smallest total still missing', 'Add that number and update the totals'],
      intro=lambda s: f'Every total from 1 to {s._init.n} must be a sum of some of the numbers. Direct method: keep the full set of totals that can be made.',
      steps=[step('reachable.update(value+number', plan=0, tone='info', title=lambda s: f'Use the given {s.number}', calc=lambda s: 'new totals: ' + ', '.join(map(str, new330(s))), say=add330),
             step('if missing not in reachable', where=lambda s: not s._branch, plan=1, tone='good', title=lambda s: f'Total {s.missing} is covered', say=have330),
             step('reachable.update(value+missing', plan=2, tone='move', title=lambda s: f'Patch with {s.missing}', calc=lambda s: f'{len(new330(s))} new totals', say=patch330)],
      facts=lambda s: [('n', s._init.n, 'info')],
      outro=lambda s: f'{s._result} patches. The set of totals can grow as large as the target itself, although only its first hole ever mattered.')

def view(s):
    nums = s._init.nums; step_ = s._phase == 'step'
    m = s.missing or 1; before = (s._prev.missing if s._prev is not None else None) or 1
    i = s.index or 0
    used = i if step_ and s.title330 == 'take' else None
    took = took330(s)
    mark = {k: 'done' for k in range(i if not took else i + 1)}
    if took: mark[i] = 'active'
    elif s._phase != 'end' and i < len(nums): mark[i] = 'info'
    return [array('Numbers given (blue: next one waiting)', nums, mark=mark),
            sums330(s, range(1, m), range(before, m) if step_ else [], gap=m if s._phase != 'end' else None)]
def took330(s):
    i = s.index
    return s._phase == 'step' and i is not None and i < len(s._init.nums) and s.missing - s._prev.missing == s._init.nums[i] and s._init.nums[i] <= s._prev.missing
def take330(s):
    x, old, new = s._init.nums[s.index], s._prev.missing, s.missing
    if old == 1: return f'The first total needed is 1, and {x} is exactly that. Now every total below {new} can be made.'
    tail = f' That passes {s._init.n}, so everything is covered.' if new > s._init.n else ''
    return f'{x} is not beyond the hole at {old}. Added to the totals 0 to {old - 1}, it reaches {x} to {new - 1} with no gap.' + tail
def double330(s):
    old, new = s._prev.missing, s.missing; i = s.index
    nxt = f'the next number, {s._init.nums[i]}, is too big' if i < len(s._init.nums) else 'no numbers are left'
    if s.patches == 1: return f'{old} is missing and {nxt}. Patching with {old} itself is the best choice: it extends coverage furthest, to {new - 1}.'
    return f'{old} is missing and {nxt}. Patching {old} doubles the covered range to 1 to {new - 1}.'
scene(330, 'fast', view=view, start='while missing<=n',
      plan=['Track the first total that cannot be made', 'A small enough number extends the range', 'Otherwise patch with that total itself'],
      intro='If every total below some value m can be made, one more number x, no larger than m, extends this to every total below m + x. So only m needs tracking.',
      steps=[step('missing+=nums[index]', plan=1, tone='good', title=lambda s: f'Take the given {s._init.nums[s.index]}',
                  calc=lambda s: f'first hole: {s._prev.missing} + {s._init.nums[s.index]} = {s.missing}', say=take330),
             step('patches+=1', plan=2, tone='move', title=lambda s: f'Patch with {s._prev.missing}',
                  calc=lambda s: f'first hole: {s._prev.missing} + {s._prev.missing} = {s.missing}', say=double330)],
      facts=lambda s: [('n', s._init.n, 'info')],
      outro=lambda s: f'{s._result} patches. One number, the first hole, replaced the whole set of totals.')

# ---------------------------------------------------------------- 765 Couples Holding Hands
example(765, {'row': [0, 2, 1, 4, 3, 5, 6, 7]}, 2)
def seats765(label, row, active=()):
    mark = {}
    for k in range(0, len(row), 2):
        if row[k] ^ 1 == row[k + 1]: mark[k] = mark[k + 1] = 'done'
    for k in active: mark[k] = 'active'
    return array(label, row, mark=mark, index=True, heads=[f'seat {k}' for k in range(len(row))])
def moved765(a, b): return [k for k in range(len(a)) if a[k] != b[k]]
def name765(by, c):
    par = by.get(c.parent)
    if par is None or par.name != 'visit': return 'start'
    d = moved765(par.args['seats'], c.args['seats'])
    return f'swap {c.args["seats"][d[0]]},{c.args["seats"][d[1]]}' if d else 'pair ok'
def view(s):
    row = s._init.row; active = []
    cur = list(row)
    if s._call is not None and s._call.name == 'visit' and s._phase == 'step':
        cur = list(s.candidate if s.candidate is not None and s._ret is None and not leaf765(s) else s.seats)
        active = moved765(s.seats, cur)
    if s._phase == 'end': cur = solved765(row)
    by = {c.id: c for c in s._calls}
    return [seats765('Seats (faded green pairs sit together)', cur, active),
            calltree('Choices tried (number after the arrow: swaps still needed)', s, lambda c: name765(by, c), only='visit', result=lambda c: c.ret)]
def leaf765(s): return s._call.args['index'] == len(s._call.args['seats'])
def solved765(row):
    row = list(row)
    for k in range(0, len(row), 2):
        j = row.index(row[k] ^ 1); row[k + 1], row[j] = row[j], row[k + 1]
    return row
def try765(s):
    k = s.index; stay = s.seats[k] if s['position'] == k + 1 else s.seats[k + 1]
    side = 'left' if s['position'] == k + 1 else 'right'
    if side == 'right': return f'Go back: undo the swaps, so seats {k} and {k + 1} hold {s.seats[k]} and {s.seats[k + 1]} again. Now keep the right person, {stay}, and bring in partner {s.partner}.'
    return f'Seats {k} and {k + 1} hold {s.seats[k]} and {s.seats[k + 1]}, not a couple. Try keeping the {side} person, {stay}, and swapping partner {s.partner} in beside them.'
def used765(s): return sum(1 for c in chain765(s) if name765({x.id: x for x in s._calls}, c).startswith('swap'))
def chain765(s):
    by = {c.id: c for c in s._calls}; c = s._call
    while c is not None and c.name == 'visit': yield c; c = by.get(c.parent)
def done765(s):
    n = used765(s)
    kids = [c for c in s._calls if c.name == 'visit' and leaf765(s.clone(_call=c))]
    if len(kids) == 1: return f'Every couple sits together after {n} swaps. That is one complete way, but the other choices might need fewer.'
    return f'Another complete seating, also reached with {n} swaps. Way number {len(kids)} to the goal.'
def best765(s):
    k = s.index; kids = [c.ret for c in s._calls if c.parent == s._call.id]
    return f'At seats {k} and {k + 1}, the two repairs cost {1 + kids[0]} and {1 + kids[1]} swaps counted from here. Keep the smaller, {s._ret}.'
scene(765, 'brute', view=view, start='return visit(row,0)',
      plan=['Find the next pair of seats that is wrong', 'Try both ways of repairing it', 'Keep whichever needs fewer swaps'],
      intro='0 and 1 are a couple, 2 and 3, and so on. A wrong pair can be repaired in two ways: bring in the partner of the left person or of the right one. Try both.',
      steps=[step('candidate[position],candidate[other]=', plan=1, tone='move', title=lambda s: f'Bring {s.partner} to seat {s["position"]}',
                  calc=lambda s: f'swap {s.seats[s["position"]]} with {s.partner}', say=try765),
             step('if index==len(seats)', where=lambda s: bool(s._branch), plan=0, tone='good', title='All couples together', calc=lambda s: f'{used765(s)} swaps used', say=done765),
             step('return best', plan=2, tone='info', title=lambda s: f'Best from seat {s.index}: {s._ret}', calc=lambda s: f'fewest swaps = {s._ret}', say=best765)],
      facts=lambda s: [('seats', 'hidden')],
      outro=lambda s: f'{s._result} swaps. All branches cost the same here, so exploring them all was wasted work: any repair is as good as another.')

def view(s):
    row = list(s.row if s.row is not None else s._init.row); k = s.index if s._phase == 'step' else None
    act = []
    if k is not None:
        if s._sub == 'look': act = [k, s.other]
        else: act = [k, k + 1]
    pos = s.positions or {}
    return [seats765('Seats (faded green pairs sit together)', row, act),
            mapping('Where each person sits (person → seat)', dict(sorted(pos.items())), mark={s.partner: 'active'} if k is not None else {}, side=False)]
def look765(s):
    k = s.index; x = s.row[k]
    if k == 0: return f'Person {x} sits at seat {k}, so {s.partner} must join at seat {k + 1}. The map says where {s.partner} is without searching.'
    return f'Now {x} is on the left and needs {s.partner}, but {s.row[k + 1]} sits there. The map gives seat {s.other} straight away.'
def ok765(s):
    k = s.index
    if k == 4: return f'{s.row[k]} and {s.row[k + 1]} are already together: the previous swap fixed this pair for free. Nothing to do.'
    return f'{s.row[k]} and {s.row[k + 1]} already belong together. The last pair needs no work.'
scene(765, 'fast', view=view, start='for index',
      plan=['Look at one pair of seats', 'Find the missing partner with the map', 'Swap the partner in, once'],
      intro='A swap that seats one couple never breaks a seated one. So fix the pairs left to right, always bringing in the left person\'s partner.',
      steps=[step('other=positions[partner]', plan=1, tone='info', expand=lambda s: ['look'], title=lambda s: f'Find partner {s.partner}', calc=lambda s: f'{s.partner} is at seat {s.other}', say=look765),
             step('swaps+=1', plan=2, tone='good', title=lambda s: f'Swap {s.partner} into seat {s.index + 1}',
                  calc=lambda s: f'swaps = {s.swaps}', say=lambda s: f'{s.partner} takes seat {s.index + 1} and {s.displaced} moves to seat {s.other}. This pair is finished for good, and the map is updated.'),
             step('if row[index+1]!=partner', where=lambda s: not s._branch, plan=0, tone='good', title=lambda s: f'Seats {s.index} and {s.index + 1} are fine', say=ok765)],
      facts=lambda s: [('other', s.other if s.index is not None and s.row[s.index + 1] != s.partner or s._branch is None and s._prev is not None and s._prev.partner == s.partner else 'hidden', 'info'), ('displaced', 'hidden')] if stepping(s) else [],
      outro=lambda s: f'{s._result} swaps. Each pair was checked once and the map removed every search.')

# ---------------------------------------------------------------- 857 Minimum Cost to Hire K Workers
example(857, {'quality': [10, 20, 5, 4], 'wage': [30, 40, 20, 32], 'k': 2}, 60.0)
def view(s):
    q, w = s._init.quality, s._init.wage
    grp = list(s.group) if s.group is not None and s._phase == 'step' else []
    if s._phase == 'end': grp = [0, 2]
    rate = s.ratio if s._phase == 'step' else (4 if grp else None)
    rows = [[i, q[i], w[i], w[i] / q[i], (rate * q[i]) if i in grp else ''] for i in range(len(q))]
    mark = {i: 'good' if s._phase == 'end' else 'active' for i in grp}
    return [table('Workers (rate = minimum wage ÷ quality)', ['worker', 'quality', 'wage', 'rate', 'paid'], rows, mark=mark)]
def group857(s):
    q, w, g = s._init.quality, s._init.wage, s.group
    top = max(g, key=lambda i: w[i] / q[i])
    head = f'Worker {top} asks the most per unit of quality, {fmt(w[top] / q[top])}, so everyone in the group is paid at that rate.'
    if s.best == s.cost: return head + ' Cheapest group so far.'
    if top == 3: return f'Worker 3 forces a rate of {fmt(s.ratio)}. Even a partner of quality {q[[i for i in g if i != 3][0]]} cannot make this cheap.'
    return head + f' Not below {fmt(s.best)}.'
scene(857, 'brute', view=view, start='for group',
      plan=['Choose any group of the required size', 'Its highest wage per quality sets the rate', 'Keep the cheapest total'],
      intro=lambda s: f'Hire exactly {s._init.k} workers. Pay must be proportional to quality and reach every minimum wage. Direct method: price every possible group.',
      steps=[step('best=min(best,cost)', plan=lambda s: 2 if s.best == s.cost else 1, tone=lambda s: 'good' if s.best == s.cost else 'bad',
                  title=lambda s: f'Workers {s.group[0]} and {s.group[1]} cost {fmt(s.cost)}',
                  calc=lambda s: f'rate {fmt(s.ratio)} × total quality {sum(s._init.quality[i] for i in s.group)} = {fmt(s.cost)}', say=group857)],
      facts=lambda s: [('k', s._init.k, 'info')],
      outro=lambda s: f'The cheapest group costs {fmt(s._result)}. The number of groups explodes with more workers, yet only the highest rate and the quality sum matter.')

def view(s):
    srt = sorted((w / q, q, i) for i, (q, w) in enumerate(zip(s._init.quality, s._init.wage)))
    kept = [-v for v in (s.heap or [])]
    step_ = s._phase == 'step'
    cur = next((k for k, t in enumerate(srt) if step_ and t[0] == s.ratio), None)
    upto = cur if cur is not None else -1
    mark = {k: 'info' if t[1] in kept else 'dim' for k, t in enumerate(srt) if k <= upto}
    if cur is not None: mark[cur] = 'active'
    if s._phase == 'end': mark = {1: 'good', 2: 'good'}
    priced = s._sub == 'price'
    rows = [[t[0], t[1], t[2], s.ratio * t[1] if priced and k <= upto and t[1] in kept else ''] for k, t in enumerate(srt)]
    return [table('Workers, sorted by wage per quality', ['wage per quality', 'quality', 'worker', 'pay at current rate'], rows, mark=mark),
            heap('Qualities kept (largest on top)', [-10, -5] if s._phase == 'end' else sorted(s.heap or []), show=lambda v: -v, side=True)]
def drop857(s):
    out = s.q if False else dropped857(s)
    if out == s.q: return f'Quality {out} is the largest of the three, so the newcomer leaves at once. The same people would now cost more per unit.'
    return f'Too many for the group. Drop the largest quality, {out}: every unit of quality costs money at the current rate and at every later one.'
def dropped857(s):
    before = [-v for v in s._prev.heap] + [s.q]
    for v in (-x for x in s.heap): before.remove(v)
    return before[0]
def price857(s):
    k = s._init.k
    if s.best == s.total * s.ratio and (s._prev.best is None or s._prev.best == float('inf')): return f'Now there are {k} workers. The newest has the highest rate, so that rate satisfies both, and the price is rate × total quality.'
    if s.best == s.total * s.ratio: return f'Rate rose to {fmt(s.ratio)}, but total quality fell to {s.total}. The product, {fmt(s.best)}, is a new best.'
    return f'Rate {fmt(s.ratio)} is much higher and quality {s.total} cannot make up for it: {fmt(s.total * s.ratio)} loses to {fmt(s.best)}.'
scene(857, 'fast', view=view, start='for ratio,q in workers',
      plan=['Sort by wage per quality', 'Each worker in turn sets the group rate', 'Drop the largest quality when too many', 'Price the group and keep the cheapest'],
      intro=lambda s: f'If one worker sets the rate, anyone with a lower rate can join. Among them, the best are those with the smallest quality. So the table lists the workers sorted by rate, lowest first, and we keep {s._init.k}.',
      steps=[step('if len(heap)>k', before=True, where=lambda s: len(s.heap) < s._init.k, plan=1, tone='info', title=lambda s: f'Add quality {s.q}',
                  calc=lambda s: f'total quality {s.total}', say=lambda s: f'One worker is not yet a group of {s._init.k}. Keep quality {s.q} and move to the next rate.'),
             step('total+=heapq.heappop(heap)', plan=2, tone='bad', title=lambda s: f'Drop quality {dropped857(s)}', calc=lambda s: f'total quality {s.total}', say=drop857),
             step('best=min(best,total*ratio)', plan=3, expand=lambda s: ['price'], tone=lambda s: 'good' if s.best == s.total * s.ratio else 'bad',
                  title=lambda s: f'Price at rate {fmt(s.ratio)}', calc=lambda s: f'{fmt(s.ratio)} × {s.total} = {fmt(s.total * s.ratio)}', say=price857)],
      facts=lambda s: [('k', s._init.k, 'info'), ('workers', 'hidden')],
      outro=lambda s: f'The cheapest hire costs {fmt(s._result)}. One sorted pass with a heap replaced pricing every group.')

# ---------------------------------------------------------------- 745 Prefix and Suffix Search
example(745, {'words': ['bat', 'cab', 'bob', 'bat'], 'queries': [['b', 't'], ['b', 'b'], ['c', 't']]}, [3, 2, -1])
def query_ops745(s):
    qs = s._init.queries; res = list(s.answer or [])
    return ops('Questions (prefix … suffix) → answer', [f'{a}…{b}' for a, b in qs], current=len(res) - 1 if s._sub == 'done' else (len(res) if s._phase == 'step' and len(res) < len(qs) else None), results=res + [None] * (len(qs) - len(res)))
def view(s):
    words = s._init.words; step_ = s._phase == 'step'
    qs = s._init.queries; done = len(s.answer or [])
    qi = None if not step_ else (done - 1 if s._sub == 'done' else done)
    i = s.index if step_ else None
    rows = []; mark = {}
    for k, w in enumerate(words):
        a = b = ''
        if qi is not None and i is not None and k >= max(i, 0):
            pre, suf = qs[qi]; a = 'yes' if w.startswith(pre) else 'no'; b = 'yes' if w.endswith(suf) else 'no'
            mark[k] = 'good' if a == b == 'yes' else 'bad'
        rows.append([k, w, a, b])
    return [table('Words', ['position', 'word', 'right start?', 'right ending?'], rows, mark=mark), query_ops745(s)]
def rej745(s):
    pre, suf = s.prefix, s.suffix; w = s.words[s.index]
    a, b = w.startswith(pre), w.endswith(suf)
    if a: return f'"{w}" starts with "{pre}" but does not end with "{suf}". Both must hold, so step back.'
    if b: return f'"{w}" ends with "{suf}" but does not start with "{pre}". Step back to an earlier word.'
    return f'"{w}" has neither the start "{pre}" nor the ending "{suf}".'
def got745(s):
    i = s.index
    if i < 0: return f'Every word failed, so the answer is −1. All {len(s.words)} were read to learn that nothing fits.'
    if i == len(s.words) - 1: return f'The last word fits at once. Scanning from the back means the first fit has the highest position.'
    return f'"{s.words[i]}" satisfies both ends. It is the latest such word, so answer {i}.'
scene(745, 'brute', view=view, start='for prefix,suffix',
      plan=['Take a question', 'Scan the words from last to first', 'The first word matching both ends wins'],
      intro='Each question asks for the latest word with a given start and a given ending. Direct method: read the words from the back and test each one.',
      steps=[step('index-=1', before=True, plan=1, tone='bad', title=lambda s: f'"{s.words[s.index]}" does not fit {s.prefix}…{s.suffix}', say=rej745),
             step('answer.append(index)', plan=2, tone=lambda s: 'good' if s.index >= 0 else 'bad', expand=lambda s: ['done'],
                  title=lambda s: f'{s.prefix}…{s.suffix} → {fmt(s.index)}', say=got745)],
      facts=lambda s: [('answer', count_de(s.answer), 'alt')],
      outro='Every question scanned the words again and compared letters again. With many questions that repeats the same work.')

def view(s):
    words = s._init.words; qs = s._init.queries; step_ = s._phase == 'step'
    lk = s.lookup or {}; querying = s.answer is not None
    i = s.index if step_ and not querying else None
    done = len(s.answer or []); qi = done - 1 if step_ and querying else None
    rows = [[f'"{a}"', f'"{b}"', lk[a, b] if (a, b) in lk else '—'] for a, b in qs]
    mark = {}
    if i is not None: mark = {k: 'good' for k, (a, b) in enumerate(qs) if lk.get((a, b)) == i}
    if qi is not None: mark = {qi: 'good' if tuple(qs[qi]) in lk else 'bad'}
    res = list(s.answer or [])
    return [array('Words', words, ptr=[('storing', i, 'active')], mark={i: 'active'} if i is not None else {}),
            table('The stored pairs that the questions ask about', ['start', 'ending', 'latest position'], rows, mark=mark),
            ops('Answers', [f'{a}…{b}' for a, b in qs], current=qi, results=res + [None] * (len(qs) - len(res)))]
def put745(s):
    w, i = s.word, s.index
    hits = [f'{a}…{b}' for a, b in s._init.queries if w.startswith(a) and w.endswith(b)]
    if i == 0: return f'Pair every start of "{w}" with every ending, even empty ones, storing position {i}. This covers {" and ".join(hits)}.'
    if w in s._init.words[:i]: return f'"{w}" appeared before. Writing the same pairs again replaces the old position with {i}, so the latest wins by itself.'
    if hits: return f'"{w}" fits {" and ".join(hits)}, so that entry now holds {i}.'
    return f'"{w}" stores its own pairs. None of them matches a question asked here.'
def ask745(s):
    a, b = s.prefix, s.suffix; r = s.answer[-1]
    if r < 0: return f'No word ever stored the pair {a}…{b}, so one failed lookup gives −1.'
    return f'Look up {a}…{b} directly: the stored position is {r}. No word is read again.'
def pairs745(s):
    n = len(s.word) + 1
    return f'All {n * n} start and ending pairs of "{s.word}".'
scene(745, 'fast', view=view, start='for index,word', gap=pairs745,
      plan=['Store every start and ending pair of each word', 'Later words overwrite earlier ones', 'Answer each question with one lookup'],
      intro='Questions repeat, words do not change. So do the matching once in advance: map every (start, ending) pair to the latest word that has it.',
      steps=[step('lookup[(word[:p]', where=lambda s: s.p == len(s.word) and s['s'] == len(s.word), plan=lambda s: 1 if s.word in s._init.words[:s.index] else 0, tone='move',
                  title=lambda s: f'Store the pairs of "{s.word}" ({s.index})', calc=lambda s: f'{len(s.word) + 1} starts × {len(s.word) + 1} endings', say=put745),
             step('answer.append(lookup', plan=2, tone=lambda s: 'good' if s.answer[-1] >= 0 else 'bad', title=lambda s: f'{s.prefix}…{s.suffix} → {fmt(s.answer[-1])}', say=ask745)],
      facts=lambda s: [('p', 'hidden'), ('s', 'hidden'), ('answer', count_de(s.answer), 'alt')],
      outro='Each question cost one lookup. The price is paid in memory: many pairs stored for every word.')

# ---------------------------------------------------------------- 715 Range Module
example(715, {'operations': [['addRange', 1, 4], ['addRange', 6, 9], ['addRange', 3, 7], ['removeRange', 4, 6], ['queryRange', 1, 4], ['queryRange', 3, 7]]}, [None, None, None, None, True, False])
VERB715 = {'addRange': 'add', 'removeRange': 'remove', 'queryRange': 'ask'}
def ops715(s, cur):
    o = s._init.operations; res = list(s.answer or [])
    return ops('Requests (a range stops just before its end)', [f'{VERB715[a]} {l}–{r}' for a, l, r in o], current=cur,
               results=[None if k >= len(res) else ('ok' if res[k] is None else 'yes' if res[k] else 'no') for k in range(len(o))])
def view(s):
    o = s._init.operations; step_ = s._phase == 'step'
    cov = s.covered or set(); hi = max(r for _, _, r in o)
    mark = {x - 1: 'info' for x in cov}; cur = None
    if step_:
        cur = len(s.answer) - 1; a, l, r = o[cur]
        for x in range(l, r):
            mark[x - 1] = 'good' if x in cov else 'bad'
    return [array('One-unit pieces (green or red: in this request)', [f'{x}–{x + 1}' for x in range(1, hi)], mark=mark, index=False), ops715(s, cur)]
def unit715(s):
    a, l, r = s._init.operations[len(s.answer) - 1]
    n = r - l
    if a == 'addRange':
        old = len((s._prev.covered or set()) & set(range(l, r)))
        if old: return f'Mark all {n} pieces from {l} to {r}. {old} of them were covered already, but each is still visited.'
        return f'Mark the {n} pieces from {l} to {r} one by one.'
    if a == 'removeRange': return f'Erase the pieces from {l} to {r}. Neighbouring pieces stay covered.'
    gone = [f'{x}–{x + 1}' for x in range(l, r) if x not in s.covered]
    return f'Check all {n} pieces. ' + (f'{" and ".join(gone)} are missing, so the answer is no.' if gone else 'Every one is covered, so the answer is yes.')
scene(715, 'brute', view=view, start='for action',
      plan=['Cut the line into one-unit pieces', 'Add or erase the pieces one by one', 'A query checks every piece in its range'],
      intro='Track which parts of a number line are covered, while ranges are added, removed and queried. Direct method: remember every one-unit piece.',
      steps=[step('answer.append', plan=lambda s: 2 if s.answer[-1] is not None else 1, tone=lambda s: 'bad' if s.answer[-1] is False else 'good' if s.answer[-1] else 'info',
                  title=lambda s: (lambda o: f'{VERB715[o[0]].title()} {o[1]}–{o[2]}')(s._init.operations[len(s.answer) - 1]), say=unit715)],
      facts=lambda s: [('answer', count_de(s.answer), 'alt')],
      outro='The answers are right, but every unit is stored on its own. A range of a million units would need a million pieces.')

def view(s):
    o = s._init.operations; step_ = s._phase == 'step'
    k = None; stored = list(s.intervals or []); req = []; old = []
    if step_:
        k = len(s.answer) if s._sub == 'mid' else len(s.answer) - 1
        a, l, r = o[k]
        if s._sub == 'mid': req = [(s.left, s.right, 'active', f'{s.left}–{s.right}')]
        else: req = [(l, r, 'active' if a != 'queryRange' else ('good' if s.answer[-1] else 'bad'), f'{VERB715[a]} {l}–{r}')]
    absorbed = (s.a, s.b) if step_ and s._sub == 'mid' else None
    items = [(x, y, 'alt' if (x, y) == absorbed else 'info', f'{x}–{y}') for x, y in stored]
    return [intervals('Number line', [('stored', items), ('request', req)]), ops715(s, k)]
def absorb715(s):
    a, b = s.a, s.b; l, r = s._init.operations[len(s.answer)][1:]
    if (s.left, s.right) == (min(l, a), max(r, b)) and b <= r: return f'Stored {a}–{b} overlaps the new {l}–{r}. Swallow it: the new range grows to {s.left}–{s.right}.'
    return f'Stored {a}–{b} overlaps too. The range stretches again, to {s.left}–{s.right}, joining everything into one piece.'
def after715(s):
    a, l, r = s._init.operations[len(s.answer) - 1]; iv = s.intervals
    if a == 'addRange':
        if len(s.answer) == 1: return f'Store only the two ends, {l} and {r}. The length of the range no longer matters.'
        if len(iv) == len(s._prev.intervals or []) + 1: return f'{l}–{r} touches nothing stored, so it is kept as its own range, in sorted order.'
        return f'Three ranges have become one, {iv[0][0]}–{iv[0][1]}. Stored ranges never overlap.'
    if a == 'removeRange': return f'Cutting {l}–{r} out of the middle leaves a left remainder and a right remainder. Both are kept.'
    near = [p for p in iv if p[0] <= l][-1]
    if s.answer[-1]: return f'Only one stored range can contain {l}–{r}: the last one starting at or before {l}. {near[0]}–{near[1]} reaches {near[1]}, so yes.'
    return f'The last range starting at or before {l} is {near[0]}–{near[1]}. It stops at {near[1]}, short of {r}, and later ranges start too late.'
def gap715(s):
    spans = ', '.join(f'{v["a"]}–{v["b"]}' for _, v in s._gap)
    if s.action == 'removeRange': return f'Compare the removal with stored {spans}. The diagram shows the pieces retained after the cut.'
    return f'Compare against stored {spans}. It ends before the added range begins, so keep it separate.'
scene(715, 'fast', view=view, start='for action',
      plan=['Keep sorted ranges that never overlap', 'Add: merge every range that touches', 'Remove: keep the parts outside', 'Query: check one range found by search'],
      intro='Only the ends of covered stretches matter. Keep them as sorted ranges, merging on add and trimming on remove.',
      gap=gap715,
      steps=[step('left,right=min(left,a)', plan=1, tone='move', expand=lambda s: ['mid'], title=lambda s: f'Absorb {s.a}–{s.b}', calc=lambda s: f'new range {s.left}–{s.right}', say=absorb715),
             step('answer.append', plan=lambda s: {'addRange': 1, 'removeRange': 2, 'queryRange': 3}[s._init.operations[len(s.answer) - 1][0]] if len(s.answer) > 1 else 0,
                  tone=lambda s: 'bad' if s.answer[-1] is False else 'good',
                  title=lambda s: (lambda o: f'{VERB715[o[0]].title()} {o[1]}–{o[2]}' + ('' if s.answer[-1] is None else ': ' + ('yes' if s.answer[-1] else 'no')))(s._init.operations[len(s.answer) - 1]), say=after715)],
      facts=lambda s: [('action', 'hidden'), ('following', 'hidden' if s.action == 'queryRange' else count_de(s.following), 'alt'), ('answer', count_de(s.answer), 'alt')],
      outro='Work depends on the number of ranges, not their length, and each query is a single binary search.')

# ---------------------------------------------------------------- 1944 Number of Visible People in a Queue
def view(s):
    h = s._init.heights; n = len(h); step_ = s._phase == 'step'
    l, r = (s.left, s.right) if step_ else (None, None)
    if l == n - 1: r = None
    mark = {}
    if l is not None:
        mark = {k: 'dim' for k in range(l)}
        if r is not None:
            mark.update({k: 'info' for k in range(l + 1, r)})
            mark[r] = 'good' if sees1944(h, l, r) else 'bad'
        mark[l] = 'active'
    shown = [s.answer[k] if s._phase == 'end' or (l is not None and k <= l) else '' for k in range(n)]
    return [bars('Heights (each person looks to the right)', h, ptr=[('looker', l, 'active'), ('check', r, 'info')], mark=mark),
            array('People each one can see', shown, mark={l: 'active'} if l is not None else {})]
def sees1944(h, l, r): return h[r] > max(h[l + 1:r], default=0)
def brute1944(s):
    h = s._init.heights; l, r = s.left, s.right; a, b = h[l], h[r]
    if not sees1944(h, l, r): return f'{b} is hidden behind the {max(h[l + 1:r])} standing in front of it.'
    if b > a: return f'{b} is visible, and it is taller than the looker at {a}. Nothing behind it can be seen, so stop.'
    if r == l + 1: return f'The next person, {b}, is always visible: nobody stands in between.' + (' There is no one further.' if r == len(h) - 1 else '')
    return f'{b} is taller than everyone in between, so it shows over their heads.'
scene(1944, 'brute', view=view, start='for left,height',
      plan=['Stand at one person', 'Walk right, tracking the tallest passed', 'Stop behind someone taller than the looker'],
      intro='A person sees another when everyone between them is shorter than both. Direct method: from each person, walk right and remember the tallest passed.',
      steps=[step('if highest>height', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if sees1944(s._init.heights, s.left, s.right) else 'bad',
                  title=lambda s: f'{s.height} ' + ('sees ' if sees1944(s._init.heights, s.left, s.right) else 'cannot see ') + str(s._init.heights[s.right]),
                  calc=lambda s: f'{s.height} has now seen {s.answer[s.left]}', say=brute1944),
             step('highest=0', where=lambda s: s.left == len(s.answer) - 1, plan=0, tone='info', title=lambda s: f'{s._init.heights[-1]} sees nobody',
                  say=lambda s: f'The last person, {s._init.heights[-1]}, has no one to the right, so the count stays 0.')],
      facts=lambda s: [('answer', count_de(s.answer), 'alt')],
      outro='The counts are complete. Each looker walked past the same short people again, although they can never matter to anyone further left.')

def view(s):
    h = s._init.heights; n = len(h); step_ = s._phase == 'step'
    i = s.index if step_ else None
    kept = list(s.stack or []) if s._phase != 'start' else []
    mark = {h.index(v): 'info' for v in kept} if step_ else {}
    if i is not None: mark[i] = 'active'
    shown = [s.answer[k] if s._phase == 'end' or (i is not None and k >= i) else '' for k in range(n)]
    return [bars('Heights (read from right to left)', h, ptr=[('now', i, 'active')], mark=mark),
            array('People each one can see', shown, mark={i: 'active'} if i is not None else {}),
            stack('Heights still visible from the left', kept)]
def pop1944(s):
    gone = s._prev.stack[-1]
    if s.answer[s.index] > 1: return f'{gone} is also below {s.height}, so it is seen over the previous one and then removed as well.'
    return f'{gone} is shorter than {s.height}, so it is seen. From further left, {s.height} stands in front of it: nobody can see it again, so drop it.'
def block1944(s):
    top = s.stack[-1]
    if s.answer[s.index] == 1: return f'The nearest remaining person, {top}, is taller than {s.height}. It is visible, and it blocks everything behind.'
    return f'After the shorter ones, {top} is the first taller person. Count it too, then the view ends.'
def push1944(s):
    if len(s.stack) == 1 and s.index == len(s._init.heights) - 1: return f'The last person sees nobody. Put {s.height} on the stack for those further left.'
    if len(s.stack) == 1: return f'Everyone behind was shorter, so {s.height} now hides them all. It is the only one worth remembering.'
    return f'{s.height} joins the stack. It is shorter than the one below, so the stack stays ordered with the nearest on top.'
scene(1944, 'fast', view=view, start='for index',
      plan=['Read people from right to left', 'Pop every shorter person and count them', 'Count the first taller one too', 'Push the current height'],
      intro='Once a taller person stands in front, shorter people behind become invisible to everyone further left. So keep only those still visible.',
      steps=[step('answer[index]+=1', plan=1, tone='good', title=lambda s: f'{s.height} sees {s._prev.stack[-1]}', calc=lambda s: f'count for {s.height}: {s.answer[s.index]}', say=pop1944),
             step('if stack:answer', where=lambda s: bool(s._branch), plan=2, tone='good', title=lambda s: f'{s.height} also sees {s.stack[-1]}', calc=lambda s: f'count for {s.height}: {s.answer[s.index]}', say=block1944),
             step('stack.append(height)', plan=3, tone='move', title=lambda s: f'Remember {s.height}', say=push1944)],
      facts=lambda s: [('answer', count_de(s.answer), 'alt')],
      outro='Each person was pushed once and popped at most once, so one pass is enough.')

# ---------------------------------------------------------------- 2281 Sum of Total Strength of Wizards
def view(s):
    h = s._init.strength; step_ = s._phase == 'step'
    l, r = (s.left, s.right) if step_ else (None, None)
    mark = {}
    if l is not None:
        low = min(h[l:r + 1]); mark = {k: 'good' for k in range(l, r + 1) if h[k] == low}
    return [array('Strengths of the wizards', h, ptr=[('start', l, 'info'), ('end', r, 'active')], window=(l, r, 'info'), mark=mark)]
def brute2281(s):
    h = s._init.strength; l, r = s.left, s.right; part = h[l:r + 1]
    if r == l: return f'A group of one: its weakest and its total are both {h[l]}.'
    if part[-1] < min(part[:-1]): return f'{h[r]} is weaker than everyone before it, so the minimum drops to {s.minimum}.'
    if h[r] == s.minimum: return f'Another {h[r]} joins. The minimum stays {s.minimum} and the total rises to {s.running}.'
    return f'{h[r]} raises the total to {s.running}, while the weakest wizard is still {s.minimum}.'
scene(2281, 'brute', view=view, start='for left',
      plan=['Choose where a group starts', 'Extend it, updating minimum and total', 'Add minimum × total'],
      intro='Every contiguous group of wizards is worth its weakest strength times the sum of strengths. Direct method: visit every group.',
      steps=[step('total=(total+', plan=2, tone='info', title=lambda s: f'Positions {s.left} to {s.right}',
                  calc=lambda s: f'{s.minimum} × {s.running} = {s.minimum * s.running}', say=brute2281)],
      outro=lambda s: f'The total is {s._result}. Every group was added up and searched for its weakest member from the beginning.')

def sums2281(s):
    h = s._init.strength
    return [sum(h[a:b + 1]) for a in range(s.left + 1, s.index + 1) for b in range(s.index, s.right)]
def view(s):
    h = s._init.strength; n = len(h); step_ = s._phase == 'step'
    pop = step_ and s._sub == 'pop'
    pre, dbl = list(s.prefix or []), list(s.double or [])
    pre += [None] * (n + 2 - len(pre)); dbl = (dbl if s._sub != 'pre' else []); dbl += [None] * (n + 2 - len(dbl))
    mark, gm, win = {}, {}, None
    if pop:
        win = (s.left + 1, s.right - 1, 'info'); mark = {s.index: 'good'}
        gm = {(1, s.right + 1): 'active', (1, s.index + 1): 'alt', (1, s.left + 1): 'info'}
    elif s._sub in ('pre', 'dbl'): gm = {(0 if s._sub == 'pre' else 1, k): 'good' for k in range(n + 1 + (s._sub == 'dbl'))}
    elif step_: mark = {s.right: 'active'}
    return [array('Strengths (when settling: green is weakest inside the blue range)', h, ptr=[('next', s.right if step_ and s.right is not None and s.right < n else None, 'active')], window=win, mark=mark),
            grid('Running totals, then running totals of those', [pre, dbl], mark=gm, rows_head=['prefix', 'double'], cols_head=list(range(n + 2))),
            stack('Waiting for something weaker (position: strength)', [k for k in s.stack or [] if k < n] if s._phase != 'start' else [], show=lambda k: f'{k}: {h[k]}')]
def own2281(s):
    h = s._init.strength; i, l, r = s.index, s.left, s.right
    a, b = i - l, r - i
    if r < len(h) and h[r] == h[i]: return f'An equal {h[r]} ends the range. Groups holding both are left to the later one, so none is counted twice.'
    if a == 1 and b == 1 and i == 1: return f'Both neighbours are weaker, so only the group {h[i]} by itself counts. The marked entries of the "double" row give such sums at once, however many groups there are.'
    if a == 1 and b == 1 and r == len(h): return f'The left neighbour is weaker and nothing stands to the right, so only the group {h[i]} by itself counts.'
    if a == 1 and b == 1: return f'Neighbours on both sides are weaker, so it is the minimum of just one group: itself.'
    if r == len(h) and l == -1: return f'No weaker wizard on either side: {a} possible starts and {b} possible ends, {a * b} groups.'
    return f'It can start at {a} position and end at {b}, giving {a * b} groups with {h[i]} as minimum.' if a == 1 else f'{a} possible starts and {b} possible ends: {a * b} groups have {h[i]} as minimum.'
def push2281(s):
    h = s._init.strength; r = s.right
    if r == 0: return 'Its groups cannot be listed yet: that needs the first weaker wizard to its right. So let position 0 wait.'
    if len(s.stack) == 1: return f'Everything waiting has been settled. Position {r} now waits alone for something weaker.'
    return f'{h[r]} is stronger than the {h[s.stack[-2]]} below it, so nothing is settled yet. It waits for something weaker.'
def adds2281(values):
    out, t = [], 0
    for v in values: out.append(f'{t} + {v} = {t + v}'); t += v
    return ', '.join(out)
def entries2281(s):
    d, i, l, r = s.double, s.index, s.left, s.right
    return f'({d[r + 1]} − {d[i + 1]}) × {i - l} − ({d[i + 1]} − {d[l + 1]}) × {r - i} = {s.ranges}, then × {s.strength[i]} = {s.strength[i] * s.ranges}'
def sums_say2281(s):
    v = sums2281(s)
    return f' Their sums: {" + ".join(map(str, v))} = {s.ranges}.' if len(v) > 1 else ''
scene(2281, 'fast', view=view, start='prefix=[0]',
      routine={'for value in strength': 'the step shows every addition', 'for value in prefix': 'the step shows every addition'},
      plan=['Let each wizard wait for a weaker one', 'Then count the groups where it is weakest', 'Add their sums at once, times its strength'],
      intro='Turn it around: for each wizard, add up all groups in which it is the weakest. Totals of running totals give that sum without listing the groups.',
      steps=[step('double=[0]', before=True, expand=lambda s: ['pre'], plan=0, tone='info', title='Running totals of the strengths', calc=lambda s: adds2281(s.strength),
                  say='Add the strengths one by one and write down each total, starting from 0. Two of these totals subtracted give the sum of any group.'),
             step('stack=[]', before=True, expand=lambda s: ['dbl'], plan=0, tone='info', title='Running totals of the running totals', calc=lambda s: adds2281(s.prefix),
                  say='Do the same once more, on the row above. Now two of these entries subtracted give many group sums added together.'),
             step('total=(total+strength[index]*ranges)', plan=2, tone='good', expand=lambda s: ['pop'],
                  title=lambda s: f'Settle position {s.index} (strength {s.strength[s.index]})',
                  calc=entries2281, say=lambda s: own2281(s) + sums_say2281(s)),
             step('stack.append(right)', where=lambda s: s.right < len(s.strength), plan=0, tone='move', title=lambda s: f'Position {s.right} waits', say=push2281)],
      outro=lambda s: f'The total is {s._result}. Each position was settled once, using three table entries instead of walking through its groups.')

# ---------------------------------------------------------------- 2355 Maximum Number of Books You Can Take
def picks2355(b, l, r):
    lim, out = b[r], {}
    for j in range(r, l - 1, -1):
        lim = min(lim, b[j])
        if lim <= 0: break
        out[j] = lim; lim -= 1
    return out
def view(s):
    b = s._init.books; n = len(b); step_ = s._phase == 'step'
    l, r = (s.left, s.right) if step_ else (None, None)
    if s._phase == 'end': l, r = 0, n - 1
    got = picks2355(b, l, r) if r is not None else {}
    if s._sub == 'end': l = None; got = picks2355(b, 0, r)
    return [bars('Books on each shelf', b, ptr=[('last', r, 'active'), ('now', l if step_ else None, 'info')], mark={k: 'good' if s._phase == 'end' else 'info' for k in got}),
            array('Books taken from each shelf', [got.get(k, '') for k in range(n)], small=True, mark={k: 'good' if s._phase == 'end' or s._sub == 'end' else 'info' for k in got})]
def take2355(s):
    l, r, x = s.left, s.right, s.limit; have = s._init.books[l]
    if l == r: return f'Let shelf {r} be the last one. It is the largest pick, so take all {x}.' if x else 'This shelf is empty.'
    if x == have and x < s._prev.limit - 1: return f'Shelf {l} only holds {have}, less than the staircase would allow. Take all {x}.'
    return f'Picks must rise toward the right, so shelf {l} gets at most one fewer than shelf {l + 1}: take {x}.'
def stop2355(s): return f'The next pick would have to be {s.limit} or less. Every chosen shelf needs at least 1 book, so the run stops before shelf {s.left}.'
def end2355(s):
    if s.total == s.best and s.total > (s._prev.best or 0): return f'Ending at shelf {s.right} gives {s.total}, the best run so far.'
    return f'Ending at shelf {s.right} gives {s.total}, which does not beat {s.best}.'
scene(2355, 'brute', view=view, start='for right',
      plan=['Choose the last shelf of the run', 'Walk left, each pick at least one smaller', 'Keep the largest total'],
      intro='Pick from neighbouring shelves so that counts strictly increase to the right. Direct method: fix the last shelf and take greedily going left.',
      steps=[step('total+=limit', plan=1, tone='info', title=lambda s: f'Take {s.limit} from shelf {s.left}', calc=lambda s: f'run total: {s.total}', say=take2355),
             step('if limit<=0', where=lambda s: bool(s._branch), plan=1, tone='bad', title=lambda s: f'Nothing for shelf {s.left}', say=stop2355),
             step('best=max(best,total)', plan=2, expand=lambda s: ['end'], tone=lambda s: 'good' if s.total > (s._prev.best or 0) else 'info', title=lambda s: f'Run ending at {s.right}: {s.total}', say=end2355)],
      facts=lambda s: [('value', 'hidden')],
      outro=lambda s: f'At most {s._result} books. Every last shelf walked left again, redoing staircases that earlier shelves had already built.')

def view(s):
    b = s._init.books; n = len(b); step_ = s._phase == 'step'
    i = s.index if step_ else None
    dp = list(s.dp or [0] * n)
    done = n if s._phase == 'end' else (0 if i is None else (i + 1 if s._sub == 'set' else i))
    prev = s.previous if i is not None and s._sub == 'set' else None
    run = {}
    if i is not None and s._sub == 'set': run = picks2355(b, prev + 1, i)
    rows = [list(b), [b[k] - k for k in range(n)], [run.get(k, '') for k in range(n)], [dp[k] if k < done else None for k in range(n)]]
    mark = {}
    if i is not None:
        mark[0, i] = mark[1, i] = 'active'
        for k in run: mark[2, k] = 'info'
        if s._sub == 'set':
            mark[3, i] = 'good'
            if prev >= 0: mark[3, prev] = 'alt'; mark[1, prev] = 'alt'
    if s._phase == 'end': mark[3, dp.index(max(dp))] = 'good'
    return [grid('One column per shelf', rows, mark=mark, rows_head=['books', 'books − position', 'picked now', 'best ending here']),
            stack('Shelves that can still cap a run (shelf: books − position)', list(s.stack or []) if s._phase != 'start' else [], mark={len(s.stack) - 1: 'bad'} if i is not None and s._sub != 'set' and s.stack else {}, show=lambda k: f'{k}: {b[k] - k}')]
def pop2355(s):
    k = s.stack[-1]; i = s.index; b = s._init.books
    if i == 1: return f'Stepping down from {b[i]} would allow only {b[i] - 1} on shelf 0, which holds {b[k]}. Shelf 0 does not cap this run, so remove it.'
    return f'Shelf {k} has {b[k]}, more than the {b[i] - (i - k)} a staircase ending at {b[i]} asks of it. It will not restrict this run or later ones.'
def set2355(s):
    i, p, c = s.index, s.previous, s.count; b = s._init.books; v = b[i]
    if i == 0: return f'The first shelf alone: take all {v}.'
    if p < 0 and c == v: return f'The staircase {", ".join(map(str, range(1, v + 1)))} ends here: its {v} steps run out before the shelves do.'
    if p < 0: return f'Nothing caps the run, so it reaches shelf 0: take {", ".join(map(str, range(v - c + 1, v + 1)))}.'
    return f'Shelf {p} holds too few to keep descending, so the run starts just after it. Its own best, {s.dp[p]}, can be added: it stays below.'
scene(2355, 'fast', view=view, start='for index',
      plan=['Take as much as possible from each last shelf', 'Skip earlier shelves that never restrict', 'Add the best total at the shelf that does'],
      intro='A run ending here goes down by one per shelf, until a shelf is too small. Going down one per shelf keeps books − position the same, so a shelf where that number is smaller is too small to keep up.',
      steps=[step('stack.pop()', before=True, plan=1, tone='bad', title=lambda s: f'Shelf {s.stack[-1]} is no obstacle', calc=lambda s: f'{s._init.books[s.stack[-1]] - s.stack[-1]} ≥ {s.value - s.index}', say=pop2355),
             step('dp[index]=segment', plan=2, tone='good', expand=lambda s: ['set'], title=lambda s: f'Best ending at shelf {s.index}: {s.dp[s.index]}',
                  calc=lambda s: f'{s.segment} from this run' + (f' + {s.dp[s.previous]} before it' if s.previous >= 0 else '') + f' = {s.dp[s.index]}', say=set2355)],
      facts=lambda s: [('value', 'hidden')] + ([] if s._sub == 'set' else [('previous', 'hidden'), ('count', 'hidden'), ('segment', 'hidden')]),
      outro=lambda s: f'At most {s._result} books. Each shelf entered the stack once and left at most once, and earlier totals were reused.')

# ---------------------------------------------------------------- 1425 Constrained Subsequence Sum
example(1425, {'nums': [10, -2, -10, -5, 20], 'k': 2}, 23)
def view(s):
    a = s._init.nums; n = len(a); step_ = s._phase == 'step'
    i = s.index if step_ else None; p = s.previous if step_ else None
    dp = list(s.dp or a)
    shown = [dp[k] if s._phase == 'end' or k == 0 or (i is not None and (k < i or k == i and s._sub != 'expire')) else '' for k in range(n)]
    mark = {} if i is None else {i: 'active', p: 'info'}
    return [array('Numbers', a, ptr=[('here', i, 'active'), ('from', p, 'info')], mark=mark),
            array('Best sum of a choice ending at each position', shown, mark={dp.index(max(dp)): 'good'} if s._phase == 'end' else mark, arcs=[(p, i, 'info')] if p is not None else [])]
def brute1425(s):
    i, p = s.index, s.previous; dp = s.dp; x = s.number
    cand = x + dp[p]
    if cand < x: return f'Coming from position {p} gives {fmt(cand)}, worse than starting fresh with {fmt(x)}.'
    if cand < dp[i]: return f'Coming from position {p} gives {fmt(cand)}, below the {fmt(dp[i])} already found.'
    if cand == x: return f'Position {p} is worth {dp[p]}, so adding it changes nothing: {fmt(x)} stays.'
    return f'Position {p} is within {s._init.k} steps. Adding its best, {dp[p]}, gives {cand}.'
scene(1425, 'brute', view=view, start='for index,number',
      gap=lambda s: f'Position 0 has no earlier position, so its best sum stays {fmt(s._init.nums[0])}.',
      plan=['Take a position as the last one chosen', 'Try every earlier position within reach', 'Keep the best sum'],
      intro=lambda s: f'Choose numbers in order, with at most {s._init.k} steps between neighbours. For each last choice, try every possible previous one. Position 0 has nothing before it, so its best sum is just {fmt(s._init.nums[0])}.',
      steps=[step('dp[index]=max', plan=lambda s: 2 if s.dp[s.index] == s.number + s.dp[s.previous] else 1, tone='info',
                  title=lambda s: f'Position {s.index} from {s.previous}', calc=lambda s: f'{fmt(s.number)} + {fmt(s.dp[s.previous])} = {fmt(s.number + s.dp[s.previous])}', say=brute1425)],
      facts=lambda s: [('k', s._init.k, 'info')],
      outro=lambda s: f'The answer is {s._result}. Every position looked back over up to {s._init.k} others, even ones that could never be the best.')

def view(s):
    a = s._init.nums; n = len(a); step_ = s._phase == 'step'
    i = s.index if step_ else None
    dp = list(s.dp or a); q = list(s.queue or [])
    shown = [dp[k] if s._phase == 'end' or (i is not None and k <= i) else '' for k in range(n)]
    mark = {k: 'info' for k in q}
    if i is not None: mark[i] = 'active' if s._branch is None else ('good' if s._branch else 'bad')
    return [array('Numbers', a, ptr=[('here', i, 'active')], mark={i: 'active'} if i is not None else {}),
            array('Best sum of a choice ending at each position', shown, mark={dp.index(max(dp)): 'good'} if s._phase == 'end' else mark),
            queue('Worth coming from (position: best sum)', q if s._phase != 'start' else [], show=lambda k: f'{k}: {dp[k]}')]
def best1425(s):
    if s.index == 0: return 'Nothing comes before the first number, so its best sum is the number itself.'
    if not s.queue: return 'No positive earlier sum is in reach, so start a new subsequence here.'
    front = s.queue[0]
    return f'Position {front} is at the front with the best sum still in reach, {s.dp[front]}. Add the current number to it.'
def add1425(s):
    i = s.index; q = list(s.queue); d = s.dp[i]
    if not s._branch: return f'A sum of {d} helps nobody: starting fresh is just as good. Do not queue position {i}.'
    if len(q) == 1: return f'Position {i} is the only candidate for the numbers ahead.'
    return f'{d} is smaller than the sum in front, but it lasts longer. Keep it behind as a backup.'
scene(1425, 'fast', view=view, start='for index,number',
      plan=['Drop candidates that are out of reach', 'Extend the best remaining one', 'Queue this sum, removing weaker ones'],
      intro='Only the largest recent best sum matters. A queue ordered by value keeps it at the front, so no looking back is needed.',
      steps=[step('while queue and queue[0]<index-k', plan=0, tone='bad', expand=lambda s: ['expire'],
                  where=lambda s: list(s.queue) != list(s._prev.queue or []),
                  title=lambda s: f'Position {s._prev.queue[0]} is out of reach',
                  say=lambda s: f'It is more than {s._init.k} positions behind {s.index}, so remove it from the front.'),
             step('dp[index]=number', plan=1, tone='info', title=lambda s: f'Best sum ending at {s.index}: {s.dp[s.index]}',
                  calc=lambda s: f'{fmt(s.number)} + {max(0, s.dp[s.queue[0]] if s.queue else 0)} = {fmt(s.dp[s.index])}', say=best1425),
             step('while queue and dp[queue[-1]]<=dp[index]', plan=2, tone='bad',
                  where=lambda s: list(s.queue) != list(s._prev.queue or []),
                  title=lambda s: f'Drop the weaker candidate at {s._prev.queue[-1]}',
                  say=lambda s: f'The new sum {s.dp[s.index]} is at least {s.dp[s._prev.queue[-1]]} and stays in reach longer, so remove the older candidate from the back.'),
             step('if dp[index]>0', plan=2, tone=lambda s: 'good' if s._branch else 'bad', title=lambda s: f'Queue position {s.index}' if s._branch else f'Skip position {s.index}', say=add1425)],
      facts=lambda s: [('k', s._init.k, 'info')],
      outro=lambda s: f'The answer is {s._result}. Each position entered and left the queue at most once.')

# ---------------------------------------------------------------- 2454 Next Greater Element IV
def found2454(a, l, r): return [k for k in range(l + 1, r + 1) if a[k] > a[l]]
def view(s):
    a = s._init.nums; n = len(a); step_ = s._phase == 'step'
    l, r = (s.left, s.right) if step_ else (None, None)
    mark = {}; out = [''] * n
    if s._phase == 'end': out = list(s._result)
    if l == n - 1: r = None; mark = {l: 'active'}; out = list(s.answer)
    elif l is not None:
        got = found2454(a, l, r)
        mark = {l: 'active', r: 'bad'}
        for j, k in enumerate(got[:2]): mark[k] = 'good' if j else 'info'
        out = [s.answer[k] if k < l else '' for k in range(n)]
        if len(got) == 2: out[l] = a[got[1]]
        elif r == n - 1: out[l] = -1
    return [array('Numbers', a, ptr=[('from', l, 'active'), ('check', r, 'info')], mark=mark),
            array('Second greater number to the right', out, mark={l: 'good'} if l is not None and out[l] != '' else {})]
def brute2454(s):
    a = s._init.nums; l, r = s.left, s.right; got = found2454(a, l, r); end = r == len(a) - 1
    tail = f' The list is over, so {a[l]} gets −1.' if end and len(got) < 2 else ''
    if r not in got: return f'{a[r]} is not greater than {a[l]}, so it does not count.' + tail
    if len(got) == 1: return f'{a[r]} beats {a[l]}, but it is only the first. One more is needed.' + tail
    return f'{a[r]} is the second number greater than {a[l]}. That is the answer for position {l}.'
scene(2454, 'brute', view=view, start='for left,value',
      plan=['Take one number', 'Scan right and count greater numbers', 'The second one is its answer'],
      intro='For each number we want the second later number that is strictly greater. Direct method: scan right and count to two.',
      steps=[step('if nums[right]>value', plan=lambda s: 2 if len(found2454(s.nums, s.left, s.right)) == 2 else 1,
                  tone=lambda s: 'good' if s.right in found2454(s.nums, s.left, s.right) else 'bad',
                  title=lambda s: f'Is {s.nums[s.right]} greater than {s.value}?', say=brute2454),
             step('count=0', where=lambda s: s.left == len(s.answer) - 1, plan=0, tone='info', title=lambda s: f'{s.nums[-1]} is last',
                  say=lambda s: f'Nothing follows the last {s.nums[-1]}, so there is nothing to scan and its answer stays −1.')],
      facts=lambda s: [('=count', s.count + (1 if s._branch and s.right is not None and s.left < len(s.answer) - 1 else 0), 'good'), ('answer', count_de(s.answer), 'alt')] if stepping(s) else [],
      outro='All answers are found, but numbers without two larger ones force a scan to the very end.')

def view(s):
    a = s._init.nums; n = len(a); step_ = s._phase == 'step'
    i = s.index if step_ else None
    ans = list(s.answer or [-1] * n)
    shown = ans if s._phase == 'end' else [x if x != -1 else '' for x in ans]
    mark = {} if i is None else {(0, i): 'active', **{(0, k): 'info' for k in s.first or [] if k != i}, **{(0, k): 'alt' for k in s.second or []}}
    mark.update({(1, k): 'good' for k in range(n) if ans[k] != -1})
    show = lambda k: f'{k}: {a[k]}'
    return [grid('Numbers and their answers', [list(a), shown], mark=mark, rows_head=['number', 'answer'], cols_head=list(range(n))),
            stack('Seen no greater yet (position: number)', list(s.first or []), show=show),
            stack('Seen one greater (position: number)', list(s.second or []), show=show)]
def solve2454(s):
    k = s._prev.second[-1]; a = s._init.nums
    return f'Position {k} already had one greater number. {s.value} is the second one above {a[k]}, so it is the answer.'
def move2454(s):
    moved = [s.nums[k] for k in s.transfer]
    if len(moved) == 1: return f'{s.value} is the first greater number for {moved[0]}. It moves to the second stack and waits for one more.'
    return f'{s.value} is the first greater number for {" and ".join(map(str, moved))}. Move them together, keeping their order, so the smallest stays on top.'
def wait2454(s):
    if s.index == 0: return f'{s.value} has seen nothing greater yet, so it waits on the first stack.'
    if len(s.first) > 1: return f'{s.value} is not greater than the {s.nums[s.first[-2]]} on top, so it simply waits above it.'
    return f'No one else is waiting for a first greater number. {s.value} starts waiting.'
def lift2454(s):
    moved = [s.nums[k] for k in s.transfer]
    return f'{" and then ".join(map(str, moved))} came off the first stack one at a time, since {s.value} beats each.'
scene(2454, 'fast', view=view, start='for index,value', gap=lift2454,
      plan=['Answer those waiting for a second one', 'Move those meeting their first one', 'The new number starts waiting'],
      intro='A number is waiting for its first greater value, or for its second. Keep one stack for each, smallest on top.',
      steps=[step('answer[second.pop()]=value', plan=0, tone='good', title=lambda s: f'{s.value} answers position {s._prev.second[-1]}', say=solve2454),
             step('second.extend', where=lambda s: bool(s.transfer), plan=1, tone='info', title=lambda s: f'{s.value} is a first greater', say=move2454),
             step('first.append(index)', plan=2, tone='move', title=lambda s: f'{s.value} waits', say=wait2454)],
      facts=lambda s: [('transfer', 'hidden' if s._prev is not None and s._prev.second and len(s.second) < len(s._prev.second) else count_de(s.transfer), 'alt')] if stepping(s) else [],
      outro='Numbers still on a stack keep −1. Each position is moved at most twice. The second stack is served first, so no value counts twice.')
