"""Sheet D, Group D."""
from scene import *

def count_dd(values, one='entry', many='entries'):
    """A size card for a list, set or map, or nothing before it exists."""
    return None if values is None else f'{len(values)} {one if len(values) == 1 else many}'
def stepping(s): return s._phase == 'step'
def tree_dd(root, skip):
    """Number of boxes in a letter tree, the top one included."""
    return None if root is None else 1 + sum(tree_dd(child, skip) for key, child in root.items() if key != skip)

# ---------------------------------------------------------------- 648 Replace Words
example(648, {'dictionary': ['catt', 'cat', 'bat', 'rat'], 'sentence': 'the cattle rattled a cab battery'}, 'the cat rat a cab bat')
words648 = lambda s: s._args['sentence'].split()
def now648(s):
    n = len(s.answer or [])
    return n - 1 if s._phase == 'step' and n else None
def rows648(s):
    n, i = len(s.answer or []), now648(s)
    ws = words648(s)
    mark = {j: 'done' for j in range(n)}
    if i is not None: mark[i] = 'good' if s.answer[i] != ws[i] else 'active'
    return mark
def view(s):
    i = now648(s); roots = s._args['dictionary']
    mark = {}
    if i is not None: mark = {j: 'good' if r == s.answer[i] else 'info' if words648(s)[i].startswith(r) else 'dim' for j, r in enumerate(roots)}
    return [array('Sentence words', words648(s), ptr=[('now', i, 'active')], mark=rows648(s), index=False),
            chips('Dictionary roots (green: chosen)', roots, mark=mark),
            chips('Rewritten sentence', s.answer or [], mark={i: 'good'} if i is not None else {}, empty='nothing yet')]
def brute648(s):
    w, m = s.word, s.matches
    if len(m) > 1: return f'"{w}" starts with both "{m[0]}" and "{m[1]}". The rule asks for the shortest, so write "{s.answer[-1]}".'
    if m: return f'All {len(s.dictionary)} roots were compared with "{w}". Only "{m[0]}" is a prefix, so it replaces the word.'
    if w[:2] in {r[:2] for r in s.dictionary}: return f'"{w}" starts like "cat" and "catt", but no whole root is its beginning. It stays.'
    return f'None of the {len(s.dictionary)} roots begins "{w}", so it stays as it is.'
scene(648, 'brute', view=view,
      plan=['Take the next word', 'Test every root as its beginning', 'Keep the shortest match, or the word itself'],
      intro='Each word must shrink to the shortest dictionary root that starts it. The direct way: for every word, try every root.',
      steps=[step('answer.append', plan=2, tone=lambda s: 'good' if s.matches else 'info',
                  title=lambda s: f'"{s.word}" becomes "{s.answer[-1]}"' if s.matches else f'"{s.word}" stays',
                  calc=lambda s: 'roots that fit: ' + (', '.join(s.matches) if s.matches else 'none'), say=brute648)],
      facts=lambda s: [('matches', (', '.join(s.matches) or 'none') if s.matches is not None else None, 'good'), ('answer', count_dd(s.answer, 'word', 'words'), 'alt')],
      outro=lambda s: f'Result: "{s._result}". Every word was checked against every root, even roots with a different first letter. A letter tree only follows the letters the word really has.')

building648 = lambda s: s.answer is None
def view(s):
    b = building648(s); i = None
    path = ''
    if s._phase == 'step':
        if b: path = s.word
        else:
            path = s.prefix or ''
            i = len(s.answer) - 1 if s._sub == 'out' else len(s.answer)
    mark = {j: 'done' for j in range(len(s.answer or []))}
    if i is not None: mark[i] = 'active' if s._sub != 'out' else 'good' if s.answer[i] != words648(s)[i] else 'info'
    return [trie('Letter tree of roots (green ends a root)', s.root, path=path),
            array('Sentence (finished words are rewritten)', list(s.answer or []) + words648(s)[len(s.answer or []):], ptr=[('now', i, 'active')], mark=mark, index=False)]
def built648(s):
    w = s.word
    if w == s.dictionary[0]: return f'Spell "{w}" letter by letter from the top and mark its last node as the end of a root.'
    if any(r.startswith(w) for r in s.dictionary[:s.dictionary.index(w)]): return f'"{w}" is already a path inside "catt". No new nodes: only mark its last letter as an end.'
    return f'"{w}" shares no first letter with earlier roots, so it gets its own branch.'
def walk648(s):
    if '#' in s.node: return f'A root ends at "{s.prefix}". It is the first end met, so it is the shortest. Stop without reading the rest of "{s.word}".'
    if len(s.prefix) == 1: return f'"{s.word}" begins with "{s.char}" and the tree has that branch. No root ends here yet, so go deeper.'
    return f'"{s.prefix}" is still a path, but not yet a whole root. Read the next letter.'
def out648(s):
    w, got = s.word, s.answer[-1]
    if got != w: return f'Only {len(got)} letters of "{w}" were read, and no other root was looked at. Write "{got}".'
    if not s.prefix: return f'No root starts with "{w[0]}", so one look at the top of the tree is enough. "{w}" stays.'
    return f'The path stops after "{s.prefix}": there is no "{w[len(s.prefix)]}" below it and no root ended on the way. "{w}" stays.'
def gap648(s):
    if s.answer is not None and s._sub == 'out' and not s.prefix: return f'The first letter, "{s.word[0]}", is not in the top row.'
    return f'The letters of "{s.word}" were added or followed one box at a time.'
scene(648, 'fast', view=view,
      plan=['Put every root into a letter tree', 'Follow the word down the tree', 'Stop at the first root end', 'If the path breaks, keep the word'],
      intro='Roots that start alike can share a path. Then a word only needs to walk down its own letters to find the shortest root.',
      steps=[step('node["#"]=True', plan=0, tone='move', title=lambda s: f'Add root "{s.word}"', say=built648),
             step('node=node[char]', where=lambda s: s.answer is not None, expand=lambda s: ['walk'], plan=lambda s: 2 if '#' in s.node else 1,
                  tone=lambda s: 'good' if '#' in s.node else 'move',
                  title=lambda s: f'Root "{s.prefix}" found' if '#' in s.node else f'Follow "{s.char}"', say=walk648),
             step('answer.append', expand=lambda s: ['out'], plan=lambda s: 2 if s.answer[-1] != s.word else 3,
                  tone=lambda s: 'good' if s.answer[-1] != s.word else 'info',
                  title=lambda s: f'Write "{s.answer[-1]}"' if s.answer[-1] != s.word else f'Keep "{s.word}"', say=out648)],
      gap=gap648,
      facts=lambda s: [('root', f'{tree_dd(s.root, "#")} nodes' if s.root else None, 'alt'), ('node', 'hidden'), ('prefix', (s.prefix or 'empty') if s.prefix is not None else None, 'info'), ('answer', count_dd(s.answer, 'word', 'words'), 'alt')],
      outro=lambda s: f'Result: "{s._result}". After the tree is built, each word costs at most its own length, however many roots there are.')

# ---------------------------------------------------------------- 731 My Calendar II
ops731 = lambda s: s._args['operations']
rng731 = lambda p: f'[{p[0]}, {p[1]})'
def done731(s):
    """Number of requests fully decided, and the index of the one on screen."""
    n = len(s.results or [])
    if s._phase == 'end': return n, None
    if s.start is None: return 0, None
    return n, [list(o) for o in ops731(s)].index([s.start, s.end])
def rows731(s, lit=()):
    n, cur = done731(s); rows = []
    res = s._result if s._phase == 'end' else (s.results or [])
    for i, (a, b) in enumerate(ops731(s)):
        items = []
        if i == cur:
            tok = 'active'
            if s._sub == 'no': tok = 'bad'
            if s._sub == 'yes': tok = 'good'
            items = [(a, b, tok, f'{a}–{b}')]
        elif i >= n: items = [(a, b, 'dim', f'{a}–{b}')]
        else:
            items = [(a, b, 'alt' if (a, b) in lit else 'info' if res[i] else 'bad', f'{a}–{b}' if res[i] else f'{a}–{b} ✗')]
        rows.append((f'request {i + 1}', items))
    return rows
def clash731(s):
    """The first pair of accepted bookings that already overlaps inside the request."""
    old = [b for b in s.booked if b != (s.start, s.end)]
    for i, (a, b) in enumerate(old):
        for c, d in old[i + 1:]:
            if max(s.start, a, c) < min(s.end, b, d): return (a, b), (c, d)
def view(s):
    lit = ()
    if s._sub == 'pair': lit = ((s.a, s.b), (s.c, s.d))
    if s._sub == 'no': lit = clash731(s)
    return [intervals('Requests in arrival order (faded: not seen yet)', rows731(s, lit))]
hit731 = lambda s: (max(s.start, s.a, s.c), min(s.end, s.b, s.d))
def pair731(s):
    lo, hi = hit731(s)
    if lo < hi: return f'Both purple bookings and the request all cover {lo} to {hi}. That would be three at once.'
    if max(s.a, s.c) >= min(s.b, s.d): return f'{rng731((s.a, s.b))} and {rng731((s.c, s.d))} do not even meet each other, so no third booking can stack on them.'
    return f'These two share {max(s.a, s.c)} to {min(s.b, s.d)}, but the request {rng731((s.start, s.end))} stays outside that part.'
def decide731(s):
    req = rng731((s.start, s.end))
    if not s.allowed:
        (a, b), (c, d) = clash731(s)
        return f'{req} touches time shared by {rng731((a, b))} and {rng731((c, d))}. Reject it and keep the calendar unchanged.'
    k = len(s.booked) - 1
    if k == 0: return f'The calendar is empty, so there is nothing to clash with. Book {req}.'
    if k == 1: return f'Only one booking exists, so at most two could ever overlap. Book {req}.'
    if k == 2: return f'The one pair of earlier bookings shares no time with {req}. Book it.'
    return f'None of the {k * (k - 1) // 2} pairs of earlier bookings has shared time inside {req}. Book it.'
scene(731, 'brute', view=view, start='for start,end',
      plan=['Take the next request', 'Test it against every pair of bookings', 'Book it only if no pair clashes'],
      intro='Two bookings may overlap, three may not. A request is rejected when it shares time with a pair that already overlaps. The direct way checks every pair.',
      gap=lambda s: f'The scan reaches {rng731((s._gap[-1][1]["a"], s._gap[-1][1]["b"]))} last. No booking follows it, so there is no new pair to test.',
      steps=[step('if max(start,a,c)<min(end,b,d)', expand=lambda s: ['pair'], plan=1, tone=lambda s: 'bad' if hit731(s)[0] < hit731(s)[1] else 'info',
                  title=lambda s: f'{rng731((s.start, s.end))}: ' + ('this pair clashes' if hit731(s)[0] < hit731(s)[1] else 'this pair is fine'),
                  calc=lambda s: f'latest start {hit731(s)[0]}, earliest end {hit731(s)[1]}', say=pair731),
             step('results.append', expand=lambda s: ['yes' if s.allowed else 'no'], plan=2, tone=lambda s: 'good' if s.allowed else 'bad',
                  title=lambda s: f'Book {rng731((s.start, s.end))}' if s.allowed else f'Reject {rng731((s.start, s.end))}', say=decide731)],
      outro='Every new request re-examines every pair, and most pairs never overlap at all. Saving the doubly booked stretches once removes that repeated work.')

def view(s):
    lit = ()
    if s._sub == 'no': lit = tuple(o for o in s.booked)[:0]
    twice = []
    for a, b in sorted(s.doubles or []):
        bad = s._sub == 'no' and max(s.start, a) < min(s.end, b)
        new = s._sub == 'yes' and s._prev is not None and max(a, s.start) == a and min(b, s.end) == b
        twice.append((a, b, 'bad' if bad else 'pink' if new else 'alt', f'{a}–{b}'))
    return [intervals('Bookings, and below them the time booked twice', rows731(s) + [('booked twice', twice)])]
def zone731(s): return next(((a, b) for a, b in s.doubles if max(s.start, a) < min(s.end, b)), None)
def test731(s):
    req = rng731((s.start, s.end))
    if s._branch:
        a, b = zone731(s)
        return f'{a} to {b} is already booked twice, and {req} reaches into it. A third booking there is not allowed.'
    if not s.doubles: return f'Nothing is booked twice yet, so {req} cannot create a triple. It is safe.'
    zones = ', '.join(f'{a}–{b}' for a, b in s.doubles)
    return f'{req} misses the doubled time ({zones}). Ordinary bookings may be overlapped once.'
def add731(s):
    new = [(max(s.start, a), min(s.end, b)) for a, b in s.booked[:-1] if max(s.start, a) < min(s.end, b)]
    if not new: return f'It meets no earlier booking, so no time is doubled. Just book it.'
    parts = ' and '.join(f'{a} to {b}' for a, b in new)
    return f'The time from {parts} is now booked twice. Save it, so later requests can be refused there.'
scene(731, 'fast', view=view, start='for start,end',
      plan=['Does the request touch doubled time?', 'If so, reject it', 'Otherwise record its new overlaps', 'Then book it'],
      intro='A triple booking can only happen on time that is already booked twice. So keep those doubled stretches and test a request against them alone.',
      steps=[step('if any(', expand=lambda s: ['no' if s._branch else 'test'], plan=lambda s: 1 if s._branch else 0, tone=lambda s: 'bad' if s._branch else 'info',
                  title=lambda s: f'Reject {rng731((s.start, s.end))}' if s._branch else f'{rng731((s.start, s.end))} is allowed', say=test731),
             step('booked.append', expand=lambda s: ['yes'], plan=lambda s: 2 if len(s.doubles) > len(s._prev.doubles) else 3, tone='good',
                  title=lambda s: f'Book {rng731((s.start, s.end))}', say=add731)],
      gap=lambda s: 'It was compared with ' + ('the one earlier booking.' if len(s.booked) == 2 else f'all {len(s.booked) - 1} earlier bookings.'),
      facts=lambda s: [('results', 'hidden')],
      outro='Each request is compared only with the doubled stretches and then with the bookings once, not with every pair.')

# ---------------------------------------------------------------- 343 Integer Break
example(343, {'n': 6}, 9)
def memo343(v): return 0 if v < 2 else max(a * max(v - a, memo343(v - a)) for a in range(1, v))
def view(s):
    n = s._args['n']
    split = []
    if s._phase == 'step' and s._sub:
        value = s._call.args['value']
        best = s.best
        split = [a for a in range(1, value) if a * max(value - a, memo343(value - a)) == best][:1]
    text = []
    if split:
        a = split[0]; rest = value - a
        text = [a] + ([rest] if rest >= memo343(rest) else [next(b for b in range(1, rest) if b * max(rest - b, memo343(rest - b)) == memo343(rest)), 'split again'])
    if s._phase == 'start': return [nary('Each box: the best product for one total', [(0, None, str(n))])]
    return [calltree('Each box: the best product for one total', s, name=lambda c: str(c.args['value']), only='visit', skip_root=False,
                     result=lambda c: (c.ret, 'good') if c.args['value'] > 1 else (c.ret, 'dim'))]
def seen343(s, v): return sum(1 for c in s._calls if c.name == 'visit' and c.done and c.args['value'] == v)
def brute343(s):
    v, a, best = s._call.args['value'], s.first, s.best
    rest = v - a; sub = memo343(rest); use = max(rest, sub)
    if v == 2: return f'A total of 2 can only be 1 + 1, worth 1. This is solve number {seen343(s, 2) + 1} of that same total.'
    how = f'{rest} split again gives {sub}, more than {rest}' if sub > rest else f'{rest} is used whole'
    before = max((b * max(v - b, memo343(v - b)) for b in range(1, a)), default=0)
    tail = f'The best for {v} rises to {best}.' if a * use > before else f'The best for {v} stays {best}.'
    return f'For total {v}, first piece {a}: {how}, so {a} × {use} = {a * use}. {tail}'
scene(343, 'brute', view=view,
      plan=['Choose the first piece', 'Keep the rest whole or split it again', 'Return the largest product'],
      intro='Break 6 into at least two whole numbers with the largest product. Try every first piece; the rest is either used whole or broken again by the same question.',
      steps=[step('best=max', expand=lambda s: ['ret'], plan=lambda s: 2 if s.first == s._call.args['value'] - 1 else 1,
                  tone=lambda s: 'good' if s.first * max(s._call.args['value'] - s.first, memo343(s._call.args['value'] - s.first)) == s.best else 'info',
                  title=lambda s: f'Total {s._call.args["value"]}: first piece {s.first}',
                  calc=lambda s: f'{s.first} × {max(s._call.args["value"] - s.first, memo343(s._call.args["value"] - s.first))} = {s.first * max(s._call.args["value"] - s.first, memo343(s._call.args["value"] - s.first))}', say=brute343)],
      gap=lambda s: 'Stepping down first: cut off ' + ', then '.join(str(v['first']) for _, v in s._gap) + '. Each leftover total is solved before its sum is shown.',
      facts=lambda s: [('n', s._args['n'], 'info')],
      outro=lambda s: f'Answer {s._result}. The same small totals were solved again and again. Saving each total\'s best once removes that repetition.')

cand343 = lambda s, a: a * max(s.value - a, s.dp[s.value - a])
def view(s):
    n = s._args['n']; step_ = s._phase == 'step'
    dp = list(s.dp) if s.dp else [0] * (n + 1)
    v = s.value if step_ else None
    shown = [None if i < 2 else dp[i] or None for i in range(n + 1)]
    if s._phase == 'end': shown = [None, None] + dp[2:]
    rest = v - s.first if v else None
    return [array('Best product for each total (filled left to right)', shown, ptr=[('total', v, 'active'), ('rest', rest if rest and rest > 0 else None, 'info')],
                  mark={**({i: 'done' for i in range(2, v)} if v else {}), **({v: 'active', rest: 'info'} if v else {}), **({n: 'good'} if s._phase == 'end' else {})},
                  arcs=[(rest, v, 'info', f'+{s.first}')] if v else []),
            array('The split being tried', [s.first, rest] if v else ['', ''], heads=['first piece', 'the rest'], mark={0: 'active', 1: 'info'} if v else {})]
def dp343(s):
    a, v = s.first, s.value; r = v - a; whole, split = r, s.dp[r]
    c = cand343(s, a); before = max([cand343(s, b) for b in range(1, a)], default=0)
    use = f'Splitting {r} again gives {split}, more than {r} itself' if split > whole else f'Splitting {r} again only gives {split}, so keep it whole' if split and split < whole else f'Splitting {r} gives {split}, the same as keeping it' if split else f'{r} cannot be broken, so use it whole'
    end = 'the best so far.' if c > before else f'no better than {before}.'
    return f'{use}. That makes {c}, {end}'
scene(343, 'fast', view=view, start='for value',
      plan=['Solve totals from small to large', 'Try every first piece', 'Rest: whole, or its saved best', 'Keep the largest product'],
      intro='The best product of a total only needs the best products of smaller totals. Solve each total once, smallest first, and reuse it.',
      steps=[step('dp[value]=max', plan=lambda s: 2 if s.dp[s.value - s.first] > s.value - s.first else 3 if cand343(s, s.first) > max([cand343(s, b) for b in range(1, s.first)], default=0) else 1,
                  tone=lambda s: 'good' if cand343(s, s.first) > max([cand343(s, b) for b in range(1, s.first)], default=0) else 'info',
                  title=lambda s: f'Total {s.value}: cut off {s.first}',
                  calc=lambda s: f'{s.first} × max({s.value - s.first}, {s.dp[s.value - s.first]}) = {cand343(s, s.first)}; best {s.dp[s.value]}', say=dp343)],
      facts=lambda s: [('n', s._args['n'], 'info')],
      outro=lambda s: f'Best product for {s._args["n"]} is {s._result}. Each total was solved exactly once.')

# ---------------------------------------------------------------- 368 Largest Divisible Subset
example(368, {'nums': [3, 4, 6, 8, 16]}, [4, 8, 16])
def view(s):
    nums = sorted(s._args['nums']); mark = {}
    if s._phase == 'step':
        idx = [nums.index(x) for x in s.candidate]
        mark = {i: 'good' if s._branch else 'info' for i in idx}
        if not s._branch:
            a, b = bad368(s); mark[nums.index(a)] = 'bad'; mark[nums.index(b)] = 'bad'
    if s._phase == 'end': mark = {nums.index(x): 'good' for x in s._result}
    best = s._result if s._phase == 'end' else list(s.best or [])
    if s._phase == 'step' and s._branch: best = list(s.candidate)
    return [array('Sorted numbers (highlighted: the group being tested)', nums, mark=mark),
            chips('Largest valid group so far', best, mark={i: 'good' for i in range(len(best))}, empty='none yet')]
def bad368(s): return next(((a, b) for a, b in zip(s.candidate, s.candidate[1:]) if b % a), None)
def brute368(s):
    c = list(s.candidate)
    if s._branch:
        if len(c) == 1: return f'A single number is always valid. Now look for a group of 2.'
        if len(c) == 2: return f'{c[1]} is a multiple of {c[0]}, so this pair works. Stop at size 2 and try size 3.'
        chain = ' divides '.join(map(str, c))
        return f'{chain}. In sorted order, checking neighbours is enough, because divisibility carries along the chain.'
    a, b = bad368(s)
    if len(c) == 2: return f'{b} divided by {a} leaves {b % a}, so this pair fails.'
    again = s._prev is not None and s._prev.candidate is not None and list(s._prev.candidate)[:c.index(b) + 1] == c[:c.index(b) + 1]
    if again: return f'Only the end changed. The same break, {a} then {b}, is still inside, so {fmt(c)} fails too.'
    return f'{b} is not a multiple of {a}: it leaves {b % a}. One broken link rules out all of {fmt(c)}.'
scene(368, 'brute', view=view, start='for length',
      plan=['Choose a group size', 'Test each group of that size', 'Neighbours must divide each other', 'Remember the first group that works'],
      intro='Find the largest group where, in every pair, one number divides the other. The direct way: test every group, size by size.',
      steps=[step('if all(', plan=lambda s: 3 if s._branch else 2, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{fmt(list(s.candidate))} ' + ('works' if s._branch else 'fails'), say=brute368)],
      facts=lambda s: [('candidate', ', '.join(map(str, s.candidate)) if s.candidate else None, 'active'), ('best', count_dd(s.candidate if stepping(s) and s._branch else s.best, 'number', 'numbers'), 'good')],
      outro=lambda s: f'Largest group: {fmt(s._result)}. Every possible group was built and tested. Extending the best smaller chain avoids testing them all.')

def view(s):
    nums = sorted(s._args['nums']); n = len(nums)
    dp = list(s.dp) if s.dp else [1] * n; par = list(s.parent) if s.parent else [-1] * n
    back = s._sub == 'back'; l = r = None; mark = {}
    if s._sub == 'try': l, r = s.left, s.right; mark = {l: 'info', r: 'active'}
    if s._sub in ('pick', 'back') or s._phase == 'end':
        ans = s._result if s._phase == 'end' else list(s.answer or [])
        mark = {nums.index(x): 'good' for x in ans}
        if s._sub == 'pick': mark = {s.index: 'good'}
    reach = n if s._sub in ('pick', 'back') or s._phase == 'end' else (s.right + 1 if s._sub == 'try' else 0)
    links, i = set(), max(range(n), key=lambda k: dp[k])
    while (back or s._phase == 'end') and par[i] >= 0: links.add(i); i = par[i]
    arcs = [(par[i], i, 'good' if i in links else 'alt') for i in range(n) if par[i] >= 0]
    ans = s._result if s._phase == 'end' else (list(s.answer or []) if back else [])
    return [array('Sorted numbers (arcs: the chain each one extends)', nums, ptr=[('earlier', l, 'info'), ('now', r, 'active'), ('here', s.index if s._sub == 'back' and s.index >= 0 else None, 'good')], mark=mark, arcs=arcs),
            array('Longest chain ending at each number', [dp[i] if i < reach else 1 for i in range(n)], mark=mark),
            chips('Chain traced back from its end', ans, empty='not traced yet')]
def try368(s):
    nums = sorted(s._args['nums']); a, b = nums[s.left], nums[s.right]
    if b % a: return f'{b} is not a multiple of {a}, so {b} cannot follow it in a chain.'
    return f'{a} divides {b}, but its chain gives only {s.dp[s.left] + 1}, which does not beat {s.dp[s.right]}.'
scene(368, 'fast', view=view, start='for right',
      plan=['Sort the numbers', 'Extend the best chain that divides it', 'Remember which number it extended', 'Trace the longest chain back'],
      intro='After sorting, a chain only needs each number to divide the next. So each number asks: which earlier chain can I extend?',
      steps=[step('if nums[right]%nums[left]==0', where=lambda s: not s._branch, expand=lambda s: ['try'], plan=1,
                  tone=lambda s: 'bad' if s.nums[s.right] % s.nums[s.left] else 'info',
                  title=lambda s: f'{s.nums[s.right]} after {s.nums[s.left]}: no gain' if s.nums[s.right] % s.nums[s.left] == 0 else f'{s.nums[s.right]} cannot follow {s.nums[s.left]}', say=try368,
                  calc=lambda s: f'{s.nums[s.right]} ÷ {s.nums[s.left]} leaves {s.nums[s.right] % s.nums[s.left]}'),
             step('parent[right]=left', expand=lambda s: ['try'], plan=2, tone='good',
                  title=lambda s: f'{s.nums[s.right]} extends the chain at {s.nums[s.left]}',
                  calc=lambda s: f'{s.dp[s.left]} + 1 = {s.dp[s.right]}',
                  say=lambda s: f'{s.nums[s.right]} is a multiple of {s.nums[s.left]}, so it joins that chain. Its length becomes {s.dp[s.right]}; remember the link.'),
             step('index=max', expand=lambda s: ['pick'], plan=3, tone='good', title=lambda s: f'Longest chain ends at {s.nums[s.index]}',
                  say=lambda s: f'Its length is {s.dp[s.index]}, the largest in the table. Follow the stored links from here.'),
             step('index=parent[index]', expand=lambda s: ['back'], plan=3, tone='move', title=lambda s: f'Collect {s.answer[-1]}',
                  say=lambda s: f'{s.answer[-1]} extended {s.nums[s.index]}, so step back to {s.nums[s.index]}.' if s.index >= 0 else f'{s.answer[-1]} extended nothing, so the chain starts here. Reverse the list to finish.')],
      gap=lambda s: 'The first number has no earlier number to extend, so its chain is just itself, length 1.',
      facts=lambda s: [('answer', count_dd(s.answer, 'number', 'numbers'), 'good')] + ([('right', 'hidden'), ('left', 'hidden'), ('index', '−1 (chain ends)' if s.index == -1 else s.index, 'active')] if s._sub in ('pick', 'back') else []),
      outro=lambda s: f'{fmt(s._result)}. Each pair of numbers was compared once, instead of testing every possible group.')

# ---------------------------------------------------------------- 738 Monotone Increasing Digits
example(738, {'n': 1332}, 1299)
def drop738(d): return next((i for i in range(1, len(d)) if d[i - 1] > d[i]), None)
def view(s):
    d = list(str(s._args['n'] if s._phase == 'start' else s._result if s._phase == 'end' else s.candidate))
    i = drop738(d) if s._phase != 'start' else None
    mark = {i - 1: 'bad', i: 'bad'} if i else {j: 'good' for j in range(len(d))} if s._phase != 'start' else {}
    return [array('Digits of the number being tested', d, mark=mark, index=False)]
def brute738(s):
    d = str(s.candidate); i = drop738(d)
    if i is None: return f'Every digit is at least the one before it. Counting downward, this is the first such number, so it is the largest.'
    a, b = d[i - 1], d[i]
    if s.candidate == s.n: return f'{a} is followed by the smaller {b}, so the digits go down. Try the next number below.'
    if s.candidate % 10 == 9: return f'{s.candidate} ends in 9, but the earlier {a} before {b} still goes down.'
    return f'The pair {a} then {b} goes down, so {s.candidate} is rejected.'
scene(738, 'brute', view=view,
      plan=['Start at n and count downward', 'Check the digits never decrease', 'Return the first number that passes'],
      intro=lambda s: f'Find the largest number up to {s._args["n"]} whose digits never go down from left to right. The direct way: test n, then n − 1, and so on.',
      steps=[step('if all(', plan=lambda s: 1 if drop738(str(s.candidate)) else 2, tone=lambda s: 'bad' if drop738(str(s.candidate)) else 'good',
                  title=lambda s: f'{s.candidate} ' + ('fails' if drop738(str(s.candidate)) else 'passes'), say=brute738)],
      facts=lambda s: [('n', s._args['n'], 'info'), ('digits', 'hidden')],
      outro=lambda s: f'{s._result}, after testing {s._args["n"] - s._result + 1} numbers one by one. The digits themselves show where to jump.')
def view(s):
    n = str(s._args['n'])
    d = list(s.digits) if s.digits else list(n)
    size = len(d); step_ = s._phase == 'step'
    mark, ptr = {}, []
    b = s.boundary if s.boundary is not None else size
    if step_ and s._sub != 'nine':
        i = s.index; ptr = [('left', i - 1, 'info'), ('index', i, 'active')]
        mark = {j: 'alt' for j in range(b, size)}
        mark.update({i - 1: 'good', i: 'good'} if s._sub == 'ok' else {i - 1: 'active', i: 'alt'})
    if step_ and s._sub == 'nine':
        mark = {j: 'alt' for j in range(b, size)}; mark.update({j: 'good' for j in range(b, s.index + 1)}); ptr = [('index', s.index, 'good')]
    if s._phase == 'end': mark = {j: 'good' for j in range(size)}
    return [array('Digits (purple: will become 9)', d, ptr=ptr, mark=mark)]
def cut738(s):
    i = s.index; new = s.digits[i - 1]; old = int(new) + 1
    if i == len(s.digits) - 1: return f'{old} before {s.digits[i]} goes down. Lower the {old} to {new}; then everything after it can be as large as possible.'
    return f'The lowering made a new drop: {old} now sits before {new}. Lower this {old} too, and the 9s will start earlier.'
scene(738, 'fast', view=view, start='for index in range(len(digits)-1',
      plan=['Scan digit pairs from the right', 'A drop: lower the left digit', 'Everything right of it becomes 9'],
      intro=lambda s: f'Where {s._args["n"]} goes down, the left digit must be lowered. Once it is smaller, every later digit can safely be 9. Scan from the right so new drops are caught.',
      steps=[step('boundary=index', expand=lambda s: ['cut'], plan=1, tone='bad', title=lambda s: f'Drop found: lower to {s.digits[s.index - 1]}',
                  calc=lambda s: f'{int(s.digits[s.index - 1]) + 1} > {s.digits[s.index] if s.index == len(s.digits) - 1 else s._prev.digits[s.index]}', say=cut738),
             step('if digits[index-1]>digits[index]', where=lambda s: not s._branch, expand=lambda s: ['ok'], plan=0, tone='good',
                  title=lambda s: f'{s.digits[s.index - 1]} then {s.digits[s.index]} is fine',
                  say=lambda s: f'{s.digits[s.index - 1]} is not bigger than {s.digits[s.index]}, so this pair already rises. No digit changes.'),
             step('digits[index]="9"', expand=lambda s: ['nine'], plan=2, tone='move', title=lambda s: f'Set position {s.index} to 9',
                  say=lambda s: 'The digit to the left was lowered, so the number is already below the limit. Use the biggest digit here.' if s.index == s.boundary else 'A 9 here keeps the digits rising and makes the number as large as possible.')],
      facts=lambda s: [('n', s._args['n'], 'info'), ('digits', count_dd(s.digits, 'digit', 'digits'), 'alt')],
      outro=lambda s: f'{s._result}, found in one pass over the digits instead of counting down.')

# ---------------------------------------------------------------- 870 Advantage Shuffle
example(870, {'nums1': [12, 24, 8, 32], 'nums2': [13, 25, 32, 11]}, [24, 32, 8, 12])
wins870 = lambda a, b: sum(x > y for x, y in zip(a, b))
def view(s):
    b = s._args['nums2']
    top = s._result if s._phase == 'end' else (list(s.candidate) if s.candidate else None)
    mark = {}
    if top: mark = {(r, c): 'good' if top[c] > b[c] else 'bad' for r in (0,) for c in range(len(b))}
    best = s._result if s._phase == 'end' else list(s.answer or [])
    return [grid('Ordering being tested, against nums2 (green wins)', [top or [None] * len(b), b], rows_head=['try', 'nums2'], mark=mark, axis=False),
            array('Best ordering so far', best or [''] * len(b), mark={i: 'good' if best[i] > b[i] else 'bad' for i in range(len(best))}, index=False)]
def brute870(s):
    w = wins870(s.candidate, s.nums2)
    if w == s.best and list(s.candidate) == list(s.answer):
        if s._prev.best is None or s._prev.best < 0: return f'The first ordering wins {w} place{"s" if w != 1 else ""}. It is the best for now.'
        return f'{w} wins beats the previous best, so save this ordering.'
    lost = [f'{a} ≤ {b}' for a, b in zip(s.candidate, s.nums2) if a <= b]
    return f'Losing places: {", ".join(lost)}. Only {w} win{"s" if w != 1 else ""}, not more than {s.best}.'
scene(870, 'brute', view=view, start='for candidate',
      plan=['Try the next ordering of nums1', 'Count places where it is larger', 'Keep the ordering with most wins'],
      intro='Reorder nums1 so that as many positions as possible beat nums2. The direct way: try all 24 orderings and count wins.',
      steps=[step('answer=list(candidate)', plan=2, tone='good',
                  title=lambda s: f'New best: {s.best} win' + ('s' if s.best != 1 else ''), say=lambda s: brute870(s)),
             step('if wins>best', where=lambda s: not s._branch, plan=1, tone='info',
                  title=lambda s: f'{fmt(list(s.candidate))} is no better', say=lambda s: brute870(s))],
      facts=lambda s: [('candidate', count_dd(s.candidate, 'number', 'numbers'), 'alt'), ('answer', count_dd(s.answer or None, 'number', 'numbers'), 'alt')],
      outro=lambda s: f'{fmt(s._result)} wins {wins870(s._result, s._args["nums2"])} places. The number of orderings grows factorially, but only the sorted order of values matters.')

def view(s):
    b = s._args['nums2']; values = sorted(s._args['nums1']); n = len(b)
    done = s._phase == 'end'
    used = {}
    ans = s._result if done else list(s.answer) if s.answer else [0] * n
    order = s.order or sorted(range(n), key=lambda i: -b[i])
    live = s._phase == 'step' and s.index is not None
    k = order.index(s.index) if live else (n if done else 0)
    lo = s.left if s.left is not None else 0; hi = s.right if s.right is not None else n - 1
    shown = ['' if not done and i not in order[:k + (1 if live else 0)] else ans[i] for i in range(n)]
    pick = values.index(ans[s.index]) if live else None
    vmark = {i: 'dim' for i in range(n) if i < lo or i > hi}
    if pick is not None: vmark[pick] = 'good' if ans[s.index] > b[s.index] else 'bad'
    if done: vmark = {i: 'dim' for i in range(n)}
    bm = {(1, i): 'done' for i in order[:k]}
    if live: bm[1, s.index] = 'active'; bm[0, s.index] = 'good' if ans[s.index] > b[s.index] else 'bad'
    if done: bm = {(0, i): 'good' if ans[i] > b[i] else 'bad' for i in range(n)}
    if s._phase == 'start': values = list(s._args['nums1']); lo = None
    return [array('Our values (faded: already used)', values, ptr=[('smallest', lo if not done and lo is not None and lo <= hi else None, 'info'), ('largest', hi if not done and lo is not None and hi >= lo else None, 'alt')], mark=vmark),
            grid('Each nums2 position and the value given to it', [[x if x != '' else None for x in shown], b], rows_head=['ours', 'nums2'], mark=bm)]
def fast870(s):
    b = s.nums2[s.index]; v = s.answer[s.index]
    best = max(sorted(s.nums1)[s._prev.left or 0:(s._prev.right if s._prev.right is not None else len(s.nums1) - 1) + 1])
    if v > b:
        if s.right < 0 or s.index == s.order[-1]: return f'The last value, {v}, meets the last target, {b}, and wins.'
        return f'Our largest, {v}, beats {b}. {b} is the toughest target left, so spend the largest on it.'
    return f'Even our largest, {best}, cannot beat {b}. This place is lost anyway, so give away the smallest value, {v}.'
scene(870, 'fast', view=view, start='values=sorted',
      plan=['Sort our values', 'Take their targets from hardest down', 'Beat it with our largest if possible', 'Otherwise throw away our smallest'],
      intro='Handle the hardest target first. If our best value cannot beat it, nothing can, so use that place to get rid of our weakest value.',
      steps=[step('order=sorted', plan=0, tone='move', title='Sort our values, rank the targets',
                  say=lambda s: f'Our values in order: {", ".join(map(str, s["values"]))}. The targets from hardest to easiest: {", ".join(str(s.nums2[i]) for i in s.order)}. They are handled in that order.'),
             step('left+=1', plan=3, tone='bad', title=lambda s: f'Sacrifice {s.answer[s.index]} on {s.nums2[s.index]}', say=fast870,
                  calc=lambda s: f'largest left ≤ {s.nums2[s.index]}'),
             step('right-=1', plan=2, tone='good', title=lambda s: f'Use {s.answer[s.index]} to beat {s.nums2[s.index]}', say=fast870,
                  calc=lambda s: f'{s.answer[s.index]} > {s.nums2[s.index]}')],
      facts=lambda s: [('values', 'hidden'), ('order', count_dd(s.order, 'position', 'positions'), 'alt'), ('answer', count_dd(s.answer, 'number', 'numbers'), 'alt')],
      outro=lambda s: f'{fmt(s._result)} wins {wins870(s._result, s._args["nums2"])} of {len(s._result)} places, using one sort and one pass.')

# ---------------------------------------------------------------- 677 Map Sum Pairs
ops677 = [['insert', 'apex', 3], ['sum', 'ap'], ['insert', 'ape', 2], ['insert', 'ant', 4], ['sum', 'ap'], ['insert', 'apex', 1], ['sum', 'ap'], ['sum', 'a']]
example(677, {'operations': ops677}, [None, 3, None, None, 5, None, 3, 7])
call677 = lambda o: f'set {o[1]}={o[2]}' if o[0] == 'insert' else f'sum {o[1]}'
def done677(s): return len(s._result if s._phase == 'end' else s.results or [])
def panel677(s, cur):
    res = s._result if s._phase == 'end' else list(s.results or [])
    calls = s._args['operations']
    return ops('Calls so far', [call677(o) for o in calls], current=cur, results=['ok' if r is None and i < len(res) else r for i, r in enumerate(res)] + [None] * (len(calls) - len(res)))
def cur677(s): return done677(s) - 1 if s._phase == 'step' and done677(s) else None
def view(s):
    mark = {}
    if s._phase == 'step':
        if s.action == 'sum': mark = {k: 'good' if k.startswith(s.key) else 'dim' for k in s['values']}
        else: mark = {s.key: 'active'}
    return [mapping('Stored keys and values', s['values'], mark=mark, side=False), panel677(s, cur677(s))]
def brute677(s):
    v = s['values']
    if s.action == 'insert':
        if s.key == 'apex' and s.rest[0] == 1: return 'The key exists, so its value is simply replaced. Nothing else is stored.'
        return f'Store "{s.key}" with value {s.rest[0]}. Writing is cheap here.'
    hit = [k for k in v if k.startswith(s.key)]; miss = [k for k in v if k not in hit]
    text = f'Read all {len(v)} stored keys. ' if len(v) > 1 else 'Read the only stored key. '
    text += f'{" and ".join(chr(34) + k + chr(34) for k in hit)} start{"s" if len(hit) == 1 else ""} with "{s.key}".'
    return text + (f' {" and ".join(chr(34) + k + chr(34) for k in miss)} was read for nothing.' if miss else '')
scene(677, 'brute', view=view, start='for action',
      plan=['Insert stores or replaces the value', 'Sum reads every stored key', 'Add values whose key has the prefix'],
      intro='Support two calls: set a key\'s value, and total the values of all keys with a given beginning. The direct way keeps a plain map.',
      steps=[step('else:results.append', plan=2, tone='good', title=lambda s: f'Sum "{s.key}" is {s.results[-1]}',
                  calc=lambda s: ' + '.join(str(x) for k, x in s['values'].items() if k.startswith(s.key)) + f' = {s.results[-1]}', say=lambda s: brute677(s)),
             step('results.append', plan=lambda s: 0 if s.action == 'insert' else 2, tone=lambda s: 'move' if s.action == 'insert' else 'good',
                  title=lambda s: f'Set "{s.key}" to {s.rest[0]}' if s.action == 'insert' else f'Sum "{s.key}" is {s.results[-1]}',
                  calc=lambda s: None if s.action == 'insert' else ' + '.join(str(x) for k, x in s['values'].items() if k.startswith(s.key)) + f' = {s.results[-1]}', say=brute677)],
      facts=lambda s: [('values', count_dd(s['values'], 'key', 'keys'), 'alt'), ('rest', 'hidden')],
      outro=lambda s: 'Each sum scans every key, even ones that start differently. Keeping a running total at every prefix answers it directly.')

def nodes677(root, path, tok):
    out = []
    def walk(node, parent, ch, pre):
        on = path is not None and path.startswith(pre)
        out.append((pre or '*', parent, f'{ch}: {node["total"]}', tok if on else 'plain'))
        for c, k in node.items():
            if c != 'total': walk(k, pre or '*', c, pre + c)
    walk(root, None, 'all', '')
    return out
def view(s):
    root = s.root or {'total': 0}
    path = None; tok = 'active'
    if s._phase == 'step' and s._sub != 'delta': path = s.key; tok = 'good' if s.action == 'sum' else 'active'
    if s._sub == 'delta': path = s.key; tok = 'info'
    cur = None
    if s._phase == 'step': cur = done677(s) - (0 if s._sub == 'delta' else 1)
    nodes = nodes677(root, path, tok)
    if s._sub == 'sum': nodes = [(i, p, t, 'good' if i == s.key else 'info' if t_ != 'plain' else 'plain') for i, p, t, t_ in nodes]
    return [nary('Prefix tree: each box holds the total under it', nodes), panel677(s, cur)]
def delta677(s):
    k, new = s.key, s.rest[0]; old = s._prev and (s._prev['values'] or {}).get(k)
    old = old if s._prev and s._prev['values'] and k in s._prev['values'] else 0
    if old: return f'"{k}" already holds {old}. Totals must change by the difference, {new} − {old}, not by {new} again.'
    return f'"{k}" is new, so every prefix of it must grow by the full value {new}.'
def paint677(s):
    d = s.delta
    if d < 0: return f'Add {fmt(d)} to the root and every letter of "{s.key}". Each of these totals shrinks; other branches are untouched.'
    if s.key == 'apex': return 'Walk the letters of "apex", creating boxes, and add 3 to each. Every prefix now knows its total.'
    if s.key == 'ape': return '"ape" lies along the path of "apex". Its three letters and the root each gain 2.'
    return f'"{s.key}" leaves the shared path after "a", so only the root and "a" mix it with the other keys.'
def read677(s):
    if s.key == 'a': return 'Step to "a" and read 7. All three keys start with it, and no key was visited.'
    if len(s.results) == 2: return 'Walk "a" then "p" and read the number stored there. No keys are scanned.'
    if len(s.results) == 5: return 'Now "ape" is included in the 5. "ant" sits on another branch, so it never entered this total.'
    return 'The same two steps give the updated total, because the change was already applied on the way down.'
def gap677(s):
    if s.action == 'insert': return f'The change was added box by box, one letter of "{s.key}" at a time.'
    return f'The boxes for "{s.key}" were walked one letter at a time.'
scene(677, 'fast', view=view, start='for action',
      plan=['On insert, find how much the value changed', 'Add that change along the key\'s path', 'On sum, walk the prefix', 'Read the total stored there'],
      intro='A sum asks about one prefix. So give every prefix its own box in a tree and keep that box\'s total up to date during inserts.',
      steps=[step('values[key]=rest[0]', expand=lambda s: ['delta'], plan=0, tone='info', title=lambda s: f'"{s.key}" changes by {fmt(s.delta)}',
                  calc=lambda s: f'change = {s.rest[0]} − {s.rest[0] - s.delta} = {fmt(s.delta)}', say=delta677),
             step('results.append(None)', expand=lambda s: ['paint'], plan=1, tone='move', title=lambda s: f'Update the path of "{s.key}"', say=paint677),
             step('results.append(node', expand=lambda s: ['sum'], plan=3, tone='good', title=lambda s: f'Sum "{s.key}" is {s.results[-1]}', say=read677)],
      gap=gap677,
      facts=lambda s: [('values', count_dd(s['values'], 'key', 'keys'), 'alt'), ('results', 'hidden'), ('rest', 'hidden'), ('node', 'hidden'), ('root', f'{tree_dd(s.root, "total")} box' + ('' if tree_dd(s.root, 'total') == 1 else 'es') if s.root else None, 'alt')] + ([('=delta', fmt(s.delta), 'active')] if stepping(s) and s.action == 'insert' else [('delta', 'hidden')]),
      outro=lambda s: 'Insert and sum now cost only the length of the key or prefix, no matter how many keys are stored.')

# ---------------------------------------------------------------- 962 Maximum Width Ramp
example(962, {'nums': [7, 4, 6, 2, 8, 3, 5, 1]}, 5)
def best962(s): return max([j - i for i in range(len(s.nums)) for j in range(i + 1, len(s.nums)) if s.nums[i] <= s.nums[j] and (i, j) <= (s.left, s.right)], default=0)
def widest962(a): return max((j - i, i, j) for i in range(len(a)) for j in range(i, len(a)) if a[i] <= a[j])
def view(s):
    a = s._args['nums']; step_ = s._phase == 'step'
    l, r = (s.left, s.right) if step_ else (widest962(a)[1:] if s._phase == 'end' else (None, None))
    tok = 'good' if l is not None and a[l] <= a[r] else 'bad'
    return [bars('Values', a, ptr=[('left', l, 'info'), ('right', r, 'active')], mark={} if l is None else {l: tok, r: tok})]
def brute962(s):
    a, b, w = s.nums[s.left], s.nums[s.right], s.right - s.left
    prev = max([j - i for i in range(len(s.nums)) for j in range(i + 1, len(s.nums)) if s.nums[i] <= s.nums[j] and (i, j) < (s.left, s.right)], default=0)
    if a > b: return f'The right value {b} is below the left value {a}, so these two ends do not form a ramp.'
    if w > prev: return f'{a} ≤ {b}, so it is a ramp of width {w}. It beats the previous widest, {prev}.'
    return f'{a} ≤ {b} is a ramp, but width {w} does not beat {prev}.'
scene(962, 'brute', view=view, start='for left',
      plan=['Fix the left end', 'Try each right end after it', 'Keep the widest pair that does not go down'],
      intro='A ramp is a pair of positions where the left value is not larger than the right one. Find the widest. The direct way: test every pair.',
      steps=[step('if nums[left]<=nums[right]', plan=lambda s: 2 if s.nums[s.left] <= s.nums[s.right] else 1, tone=lambda s: 'good' if s.nums[s.left] <= s.nums[s.right] else 'bad',
                  title=lambda s: f'Positions {s.left} and {s.right}', calc=lambda s: f'{s.nums[s.left]} {"≤" if s.nums[s.left] <= s.nums[s.right] else ">"} {s.nums[s.right]}', say=brute962)],
      gap=lambda s: f'Position {len(s.nums) - 1} is the last value, so there is no right end to try after it.',
      outro=lambda s: f'Widest ramp: {s._result}. All 28 pairs were tried, although most left positions can never be the best start.')

def view(s):
    a = s._args['nums']; step_ = s._phase == 'step'
    scanning = s.right is not None
    st_ = list(s.stack or [])
    l = r = None; mark = {}
    mark = {i: 'alt' for i in st_}
    ptr = []
    if step_ and not scanning: ptr = [('now', s.index, 'active')]; mark[s.index] = 'alt' if s.index in st_ else 'bad'
    if step_ and scanning:
        ptr = [('right end', s.right, 'active')]; mark[s.right] = 'active'
        if s._sub == 'pop': ptr.append(('start', s.left, 'good')); mark[s.left] = 'good'
    if s._phase == 'end': _, i, j = widest962(a); mark = {i: 'good', j: 'good'}; ptr = [('start', i, 'good'), ('right end', j, 'good')]
    return [bars('Values', a, ptr=ptr, mark=mark),
            stack('Possible starts', st_ if s._phase != 'end' else [], show=lambda i: f'{a[i]} at {i}', side=False)]
def pop962(s):
    a, b, w = s.nums[s.left], s.nums[s.right], s.right - s.left
    if w == 0: return f'{a} pairs only with itself here, width 0. No right end further left can do better with this start, so remove it.'
    if w >= s.best and w > s._prev.best: return f'{a} ≤ {b} gives width {w}, the widest yet. Ends further left are narrower, so this start is finished.'
    return f'{a} ≤ {b} gives width {w}, not above {s.best}. This start can do no better further left, so drop it.'
scene(962, 'fast', view=view,
      plan=['Keep only values smaller than all before them', 'Scan right ends from the far end', 'Pop every start the right end can reach', 'Record the widest ramp'],
      intro='A start is useless if something to its left is as small: that one is smaller or equal and farther away. Collect the useful starts, then match them from the right.',
      steps=[step('if not stack or value<nums', where=lambda s: s.index is not None, expand=lambda s: ['scan'], plan=0, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{s.value} is a new smallest' if s._branch else f'{s.value} is not a useful start',
                  say=lambda s: push962_scan(s)),
             step('best=max', expand=lambda s: ['pop'], plan=3, tone='good', title=lambda s: f'Width {s.right - s.left}: values {s.nums[s.left]} and {s.nums[s.right]}',
                  calc=lambda s: f'{s.right} − {s.left} = {s.right - s.left}', say=pop962),
             step('while stack', where=lambda s: not s._branch and s.stack and s._prev.right != s.right, plan=1, tone='info',
                  title=lambda s: f'Right end {s.nums[s.right]} reaches no start',
                  say=lambda s: f'The easiest remaining start is {s.nums[s.stack[-1]]}, still larger than {s.nums[s.right]}. Move the right end left.')],
      gap=lambda s: 'No start is left on the stack, so right ends at positions ' + ', '.join(str(v['right']) for _, v in s._gap) + ' have nothing to match.',
      outro=lambda s: f'Widest ramp: {s._result}. Each position was pushed and popped at most once.')
def push962_scan(s):
    v = s.value
    if s._branch:
        if s.index == 0: return f'The first value, {v}, is a possible start. A later start only helps if its value is smaller.'
        old = s.nums[s.stack[-2]]
        return f'{v} is below {old}. A right end too small for {old} may still accept {v}, so keep it too.'
    return f'{s.nums[s.stack[-1]]} at position {s.stack[-1]} is no larger than {v} and further left. Any ramp from {v} is wider from there.'

# ---------------------------------------------------------------- 1019 Next Greater Node
def ans1019(s): return s._result if s._phase == 'end' else list(s.answer or [])
def pad1019(s):
    a = ans1019(s); n = len(s._args['head'])
    return list(a) + [''] * (n - len(a))
def view(s):
    row = chain(s._init.head); step_ = s._phase == 'step'
    ptr, mark = [], {}
    if step_:
        ptr = [('current', s.current, 'active'), ('ahead', s.future, 'good' if s.future and s.future.val > s.current.val else 'info')]
        mark = {s.current: 'active'}
    n = len(ans1019(s))
    return [linked('Linked list', s, rows=[row], ptr=ptr, mark=mark),
            array('Answer for each node', pad1019(s), mark={i: 'done' for i in range(n)})]
def move1019(s):
    row, c = chain(s._init.head), s.current.val
    f = row[-1] if s.future is None else row[row.index(s.future) - 1]
    if s.future is None: return f'{f.val} is not larger than {c}, and it was the last node. Nothing greater lies ahead.'
    if s.future.val > c: return f'{f.val} did not beat {c}. The next node, {s.future.val}, does.'
    return f'{f.val} did not beat {c}, so step on to {s.future.val} and compare again.'
def store1019(s):
    c, f = s.current.val, s.future
    if f is None: return f'No node after {c} is larger, so it gets 0.'
    if f == s.current.next: return f'The very next node, {f.val}, is already larger than {c}.'
    return f'{f.val} is the first value past {c} that is larger.'
scene(1019, 'brute', view=view, start='while current',
      plan=['Stand on one node', 'Walk ahead until a larger value', 'Write it down, or 0 if none'],
      intro='For each node, find the first later value that is strictly larger. The direct way: from every node, walk forward and look.',
      steps=[step('future=future.next', plan=1, tone='move', title=lambda s: 'Keep looking' if s.future else 'Reached the end', say=move1019),
             step('answer.append', before=False, plan=2, tone=lambda s: 'good' if s.future else 'info',
                  title=lambda s: f'{s.current.val} gets {s.answer[-1]}', say=store1019)],
      facts=lambda s: [('answer', count_dd(s.answer, 'entry', 'entries'), 'alt')],
      outro=lambda s: f'{fmt(s._result)}. Different nodes walked over the same stretch again and again.')

def view(s):
    row = chain(s._init.head); step_ = s._phase == 'step'
    waiting = [p for p in (s.stack or [])] if s._phase != 'end' else []
    mark = {row[i]: 'alt' for i, _ in waiting}
    ptr = []
    if step_: ptr = [('current', s.current, 'active')]; mark[s.current] = 'active'
    open_ = [j for j, _ in waiting] + [len(s.answer or []) - 1]
    done = {i: 'done' for i in range(len(s.answer or [])) if i not in open_} if step_ else {}
    if s._sub == 'pop': done[s.previous] = 'good'
    if s._phase == 'end': done = {i: 'done' for i in range(len(row))}
    final = ans1019(s); shown = [final[i] if i < len(final) and (s._phase == 'end' or i in done) else '' for i in range(len(row))]
    return [linked('Linked list', s, rows=[row], ptr=ptr, mark=mark),
            array('Answer for each node', shown, mark=done),
            stack('Waiting for a larger value', waiting, show=lambda p: f'{p[1]} at {p[0]}', side=False)]
def pop1019(s):
    v = s.current.val; old = fmt(chain(s._init.head)[s.previous].val)
    if s.stack and s.stack[-1][1] < v: return f'{v} is the first larger value after {old}. The next one waiting is also smaller.'
    if s.stack: return f'{v} answers {old}. The next one waiting, {s.stack[-1][1]}, is not smaller than {v}, so it stays.'
    return f'{v} is the first larger value after {old}, and nobody else is waiting.'
def push1019(s):
    v = s.current.val
    if len(s.stack) == 1 and not s.index: return f'{v} has no larger value yet. Let it wait.'
    if len(s.stack) == 1: return f'Every earlier node is answered. Now {v} waits for something larger.'
    below = s.stack[-2][1]
    return f'{v} is not larger than {below}, so {below} keeps waiting. {v} waits on top: waiting values never increase upward.'
scene(1019, 'fast', view=view, start='while current',
      plan=['Read the next node', 'Answer every smaller waiting node', 'This node now waits'],
      intro='Instead of looking forward from each node, let nodes wait. One new value can answer several of them at once.',
      steps=[step('answer[previous]=current.val', expand=lambda s: ['pop'], plan=1, tone='good',
                  title=lambda s: f'{s.current.val} answers {chain(s._init.head)[s.previous].val}', say=pop1019),
             step('stack.append', expand=lambda s: ['push'], plan=2, tone='info', title=lambda s: f'{s.current.val} waits', say=push1019)],
      facts=lambda s: [('answer', count_dd(s.answer, 'entry', 'entries'), 'alt')],
      outro=lambda s: f'{fmt(s._result)}. Nodes still waiting keep 0. Each node was added and removed at most once.')

# ---------------------------------------------------------------- 2104 Sum of Subarray Ranges
example(2104, {'nums': [4, 2, 2, 5]}, 13)
def view(s):
    a = s._args['nums']; step_ = s._phase == 'step'
    w = (s.left, s.right, 'info') if step_ else None
    mark = {}
    if step_:
        cut = a[s.left:s.right + 1]
        mark = {s.left + cut.index(min(cut)): 'alt', s.left + cut.index(max(cut)): 'pink'}
    return [array('Numbers (purple: smallest, pink: largest)', a, window=w, mark=mark, ptr=[('left', s.left if step_ else None, 'info'), ('right', s.right if step_ else None, 'active')])]
def brute2104(s):
    hi, lo = s.high, s.low; cut = s.nums[s.left:s.right + 1]
    if len(cut) == 1: return f'A single number is both the smallest and the largest, so {fmt(list(cut))} adds 0.'
    p = s.nums[s.left:s.right]
    if max(p) != hi: return f'The new value {s.nums[s.right]} raises the largest, so the range grows to {hi - lo}.'
    if min(p) != lo: return f'The new value {s.nums[s.right]} lowers the smallest, so the range grows to {hi - lo}.'
    return f'{s.nums[s.right]} lies within the old limits {lo} and {hi}, so the range stays {hi - lo}.'
scene(2104, 'brute', view=view, start='for left',
      plan=['Start a piece at each position', 'Extend it one number at a time', 'Add largest minus smallest'],
      intro='The range of a piece is its largest value minus its smallest. Add the ranges of all contiguous pieces. Directly: visit every piece.',
      steps=[step('total+=high-low', plan=lambda s: 0 if s.left == s.right else 2, tone='info', title=lambda s: f'Piece {fmt(list(s.nums[s.left:s.right + 1]))}',
                  calc=lambda s: f'{s.high} − {s.low} = {s.high - s.low}', say=brute2104)],
      outro=lambda s: f'Total {s._result}, from all {len(s._args["nums"]) * (len(s._args["nums"]) + 1) // 2} pieces one by one. The next idea asks instead how many pieces each number rules.')

big2104 = lambda s: s.sign == -1
def sum2104(a, pick): return sum(pick(a[i:j + 1]) for i in range(len(a)) for j in range(i, len(a)))
def view(s):
    a = s._args['nums']; step_ = s._phase == 'step'
    w, mark, ptr = None, {}, []
    st_ = list(s.stack or []) if step_ else []
    mark = {i: 'alt' for i in st_ if i < len(a)}
    if step_ and s._sub == 'pop':
        w = (s.left + 1, s.right - 1, 'info'); mark[s.index] = 'pink'
        ptr = [('wall', s.left if s.left >= 0 else None, 'bad'), ('ruler', s.index, 'pink'), ('stop', s.right, 'bad')]
    if step_ and s._sub == 'push': ptr = [('now', s.right, 'active')]
    return [array('Numbers (band: where the ruler wins)', a, window=w, mark=mark, ptr=ptr, ends=True),
            stack('Positions still waiting', [i for i in st_ if i < len(a)], show=lambda i: f'{a[i]} at {i}', side=False)]
def pop2104(s):
    big = big2104(s); word = 'largest' if big else 'smallest'
    i, l, r, v = s.index, s.left, s.right, s.nums[s.index]
    n1, n2 = i - l, r - i
    why = 'the array ends' if r == len(s.nums) else f'{s.nums[r]} at position {r} is {"larger" if big else "smaller"}'
    tie = f' Pieces shared with the equal {v} are credited to that one.' if l >= 0 and s.nums[l] == v else ''
    if n1 * n2 == 1: return f'{why[0].upper() + why[1:]}, closing {v}. It is credited with just the piece holding itself.' + tie
    return f'{why[0].upper() + why[1:]}, closing {v}. Pieces can start at {n1} place{"s" if n1 > 1 else ""} and end at {n2}, so it is the {word} in {n1 * n2} pieces.' + tie
def push2104(s):
    i = s.right; v = s.nums[i]; big = big2104(s)
    if len(s.stack) == 1: return f'{v} waits until a {"larger" if big else "smaller"} value arrives to close its stretch.'
    u = s.nums[s.stack[-2]]
    if u == v: return f'An equal {v} is not {"larger" if big else "smaller"}, so both wait. Its left edge stops at the equal twin, so shared pieces count once.'
    return f'{v} does not close {u}, so it waits on top of it.'
scene(2104, 'fast', view=view, start='def contribution',
      plan=['Total every piece\'s largest value', 'A value closes the ones it beats', 'Count the pieces each one rules', 'Do the same for smallest, subtract'],
      intro='Add the largest value of every piece, then subtract the smallest of every piece. A number is the largest until a larger one stands on its left or right. So count the pieces between those two walls.',
      steps=[step('total+=nums[index]', expand=lambda s: ['pop'], plan=2, tone='good', title=lambda s: f'{s.nums[s.index]} is {"largest" if big2104(s) else "smallest"} in {(s.index - s.left) * (s.right - s.index)} piece' + ('s' if (s.index - s.left) * (s.right - s.index) > 1 else ''),
                  calc=lambda s: f'{s.nums[s.index]} × {s.index - s.left} × {s.right - s.index} = {s.nums[s.index] * (s.index - s.left) * (s.right - s.index)}', say=pop2104),
             step('stack.append', where=lambda s: s.right < len(s.nums), expand=lambda s: ['push'], plan=lambda s: 1 if big2104(s) else 3, tone='info',
                  title=lambda s: f'{"Largest" if big2104(s) else "Smallest"} pass: {s.nums[s.right]} waits', say=push2104)],
      facts=lambda s: [('sign', '−1 (largest)' if big2104(s) else '1 (smallest)', 'pink'), ('index', 'hidden')],
      outro=lambda s: f'{sum2104(s._args["nums"], max)} − {sum2104(s._args["nums"], min)} = {s._result}. Two passes, and each position was handled once per pass.')

# ---------------------------------------------------------------- 630 Course Schedule III
example(630, {'courses': [[5, 5], [4, 6], [2, 6], [5, 11], [3, 12]]}, 3)
def sorted630(s): return sorted(s._args['courses'], key=lambda c: c[1])
def table630(s, mark): return table('Courses, earliest deadline first', ['course', 'days', 'deadline'], [[i + 1, d, e] for i, (d, e) in enumerate(sorted630(s))], mark=mark, side=True)
def plan630(s):
    cs = sorted630(s); t = 0; items = []
    for c in list(s.candidate):
        i = cs.index(list(c))
        items.append((t, t + c[0], 'good' if t + c[0] <= c[1] else 'bad', f'C{i + 1}')); t += c[0]
    return items
def fail630(s):
    t = 0
    for d, e in s.candidate:
        t += d
        if t > e: return d, e, t
def fits630(cs):
    from itertools import combinations
    for k in range(len(cs), 0, -1):
        for group in combinations(cs, k):
            if all(sum(d for d, _ in group[:i + 1]) <= e for i, (_, e) in enumerate(group)): return group
def view(s):
    step_ = s._phase == 'step'; cs = sorted630(s)
    mark = {cs.index(list(c)): 'good' if s.valid else 'info' for c in s.candidate} if step_ else {}
    win, at, t_ = [], fits630(cs) if s._phase == 'end' else (), 0
    for c in at: win.append((t_, t_ + c[0], 'good', f'C{cs.index(c) + 1}')); t_ += c[0]
    if s._phase == 'end': mark = {cs.index(c): 'good' for c in at}
    bad = fail630(s) if step_ else None
    return [table630(s, mark),
            intervals('Studying the chosen courses back to back (days)', [('study order', plan630(s) if step_ else win)], marker=(bad[1], f'deadline {bad[1]}') if bad else None)]
def brute630(s):
    bad = fail630(s); tags = [f'C{sorted630(s).index(list(c)) + 1}' for c in s.candidate]
    names = ', '.join(tags[:-1]) + ' and ' + tags[-1] if len(tags) > 1 else tags[0]
    if not bad:
        if s.size == 1: return 'One course fits its deadline. Now try to fit two.'
        return f'{names} all finish in time, so {s.size} courses are possible. Try {s.size + 1}.'
    d, e, t = bad
    return f'With {names}, the {d} day course would finish on day {t}, after its deadline {e}.'
scene(630, 'brute', view=view, start='for size',
      plan=['Choose how many courses to take', 'Try every group of that size', 'Study by deadline and check each', 'A group that fits raises the answer'],
      intro='Courses are studied one at a time, and each must finish by its deadline. Take as many as possible. Directly: test groups of growing size.',
      steps=[step('if valid', plan=lambda s: 3 if s.valid else 2, tone=lambda s: 'good' if s.valid else 'bad',
                  title=lambda s: (f'{s.size} courses fit' if s.size > 1 else '1 course fits') if s.valid else f'{s.size} courses: this group fails', say=brute630)],
      routine={'for duration,deadline in candidate': 'adds the days of one group in order; the timeline shows the whole group and the text states the result'},
      facts=lambda s: [('candidate', ', '.join(f'C{sorted630(s).index(list(c)) + 1}' for c in s.candidate) if s.candidate else None, 'active')],
      outro=lambda s: f'At most {s._result} courses. Every possible group of courses was scheduled to be sure.')

def view(s):
    cs = sorted630(s); step_ = s._phase == 'step'
    n = None
    if step_: n = cs.index([s.duration, s.deadline])
    last = n if step_ else (len(cs) - 1 if s._phase == 'end' else -1)
    kept_rows, total = [], 0
    for i, (d, e) in enumerate(cs[:last + 1]):
        kept_rows.append(i); total += d
        if total > e and not (step_ and i == n and s.time == total):
            out = max(kept_rows, key=lambda k: cs[k][0]); kept_rows.remove(out); total -= cs[out][0]
    mark = {i: 'done' if i in kept_rows else 'dim' for i in range(last + 1)}
    if step_ and n in kept_rows: mark[n] = 'bad' if s.time > s.deadline else 'active'
    kept = [-x for x in (s.heap or [])]
    return [table630(s, mark), heap('Days of each kept course (longest on top)', kept)]
def take630(s):
    d, e, t = s.duration, s.deadline, s.time
    if t > e: return f'Adding it brings the total to {t} days, past its deadline {e}. One course has to be given up.'
    if len(s.heap) == 1: return f'It finishes on day {t}, within its deadline {e}. Keep it.'
    if t == e: return f'The total reaches exactly day {e}, which is still allowed.'
    return f'All kept courses now need {t} days, within the deadline {e}.'
def drop630(s):
    gone = s._prev.time - s.time; saved = gone - s.duration
    if not saved: return f'The newest course is itself the longest, so drop it and return to {s.time} days.'
    last = [s.duration, s.deadline] == sorted630(s)[-1]
    tail = 'This was the last course.' if last else 'Later courses get that room.'
    return f'Drop the longest, {gone} days. Still {len(s.heap)} kept, using {saved} day{"s" if saved > 1 else ""} less. {tail}'
scene(630, 'fast', view=view, start='for duration',
      plan=['Take courses by earliest deadline', 'Add the course and its days', 'Over the deadline? Drop the longest', 'The number kept is the answer'],
      intro='Go through deadlines in order and take every course. When time runs over, giving up the longest one keeps the same count and frees the most days.',
      steps=[step('time+=duration', plan=1, tone=lambda s: 'bad' if s.time > s.deadline else 'good',
                  title=lambda s: f'Take the {s.duration} day course', calc=lambda s: f'day {s.time} {"≤" if s.time <= s.deadline else ">"} deadline {s.deadline}', say=take630),
             step('time+=heapq.heappop', plan=2, tone='move', title=lambda s: f'Give up {s._prev.time - s.time} days', calc=lambda s: f'{s._prev.time} − {s._prev.time - s.time} = {s.time}', say=drop630)],
      facts=lambda s: [('heap', count_dd(s.heap, 'course', 'courses'), 'alt')],
      outro=lambda s: f'{s._result} courses. One sort, then each course is added once and dropped at most once.')

# ---------------------------------------------------------------- 140 Word Break II
example(140, {'s': 'catsanddog', 'wordDict': ['cat', 'cats', 'and', 'sand', 'dog', 'an']}, ['cat sand dog', 'cats and dog'])
def letters140(s):
    text = s._args['s']; step_ = s._phase == 'step'
    start = s._call.args['start'] if step_ else None
    mark = {i: 'done' for i in range(start or 0)}
    return array('String to split (words: cat, cats, and, sand, dog, an)', list(text), mark=mark, ptr=[('start', start if step_ and start < len(text) else None, 'active')], ends=True, small=True)
def view(s):
    if s._phase == 'start': return [letters140(s), nary('Splits tried: each box adds one word', [(0, None, 'start')])]
    return [letters140(s),
            calltree('Splits tried: each box adds one word', s, name=lambda c: c.args['path'][-1] if c.args['path'] else 'start', only='visit', skip_root=False,
                     result=lambda c: ('✓', 'good') if c.args['start'] == len(s._args['s']) else ('✗', 'bad') if c.args['start'] == 6 else None)]
def starts140(s, i): return [w for w in s._args['wordDict'] if s._args['s'].startswith(w, i)]
def brute_say140(s):
    text = s._args['s']; i = s.start; used = ' '.join(s.path)
    if i == len(text): return f'No letters are left, so "{used}" is a complete sentence. Save it.' 
    fits = starts140(s, i); rest = text[i:]
    if not fits: return f'No word begins "{rest}". This split is a dead end, so back up.'
    if not s.path: return f'Both "cat" and "cats" begin the string. Each choice leads to its own branch.'
    if len(fits) > 1: return f'After "{used}", the rest "{rest}" can begin with {" or ".join(chr(34) + w + chr(34) for w in fits)}. Try them in turn.'
    seen = sum(1 for c in s._calls if c.name == 'visit' and c.args['start'] == i)
    if seen > 1: return f'"{rest}" was already solved on another branch, yet it is searched again.'
    return f'After "{used}", only "{fits[0]}" can start "{rest}".'
def spans140(ends):
    """[1, 2, 3, 5] as '1–3, 5'."""
    runs = []
    for e in sorted(set(ends)):
        if runs and runs[-1][1] == e - 1: runs[-1][1] = e
        else: runs.append([e, e])
    return ', '.join(str(a) if a == b else f'{a}–{b}' for a, b in runs)
def gap_cuts(s, what='dictionary word'):
    ends = {v['end'] for loop, v in s._gap if loop.startswith('for end')}
    joins = sum(loop.startswith('for suffix') for loop, _ in s._gap)
    notes = []
    if ends: notes.append(f'The cut after letter {min(ends)} gives no {what}.' if len(ends) == 1 else f'Cuts after letters {spans140(ends)} give no {what}.')
    if joins: notes.append(f'Joined to {joins} ending' + ('s.' if joins > 1 else '.'))
    return ' '.join(notes)
scene(140, 'brute', view=view, start='visit(0,[])',
      plan=['Choose the next word at this position', 'Recurse on what is left', 'Nothing left: save the sentence'],
      intro='Cut the string into dictionary words in every possible way. Directly: pick a first word, then solve the rest the same way.',
      steps=[step('if start==len(s)', plan=lambda s: 2 if s._branch else 0, expand=lambda s: ['enter'], tone=lambda s: 'good' if s._branch else 'move' if starts140(s, s.start) else 'bad',
                  title=lambda s: 'A full sentence' if s._branch else f'Add "{s.path[-1]}"' if s.path else 'Start at position 0', say=brute_say140)],
      gap=gap_cuts,
      facts=lambda s: [('words', 'hidden'), ('path', count_dd(s.path, 'word', 'words'), 'alt'), ('answer', count_dd(list(s.answer or []) + ([s.path] if stepping(s) and s._branch else []), 'sentence', 'sentences'), 'alt')],
      outro=lambda s: f'Sentences: {", ".join(chr(34) + x + chr(34) for x in s._result)}. The ending "dog" was solved twice; saving each position\'s result avoids that.')

key140 = lambda s, i: f"{i}: {s._args['s'][i:] or 'end'}"
rest140 = lambda s, i: s._args['s'][i:] or 'end'
def view(s):
    memo = dict(s.memo or {})
    if s._phase == 'start':
        return [nary('Position: rest to split (cat, cats, and, sand, dog, an)', [(0, None, key140(s, 0))]), mapping('Saved (position → sentences)', {len(s._args['s']): ['']}, side=False, value=lambda v: '""')]
    return [calltree('Position: rest to split (cat, cats, and, sand, dog, an)', s, name=lambda c: key140(s, c.args['start']), only='visit', skip_root=False,
                     result=lambda c: (f'{len(c.ret)} way' + ('' if len(c.ret) == 1 else 's'), 'good' if c.ret else 'bad')),
            mapping('Saved (position → sentences)', {k: v for k, v in memo.items()}, side=False, key=fmt,
                    value=lambda v: 'none' if not v else ' / '.join(x or '""' for x in v))]
def ask140(s):
    i = s.start; rest = s._args['s'][i:]
    if s._branch:
        if i == len(s._args['s']): return 'The end has one way to finish: add nothing.'
        return f'"{rest}" was already solved. Reuse the saved list without searching again.'
    fits = starts140(s, i)
    if not fits: return f'"{rest}" is new, but no word begins it.'
    if len(fits) == 1: return f'"{rest}" is new. Only "{fits[0]}" fits here.'
    return f'"{rest}" is new. Words that fit here: {", ".join(chr(34) + w + chr(34) for w in fits)}. Solve what follows each one.'
def ret140(s):
    i = s.start; got = s.sentences; rest = s._args['s'][i:]
    if not got: return f'No word starts "{rest}". Save an empty list.'
    if got == [rest]: return f'"{rest}" is itself a word that reaches the end, so it is the one sentence from here.'
    if i == 0: return 'Put each first word before its endings.'
    return f'Word first, then its ending: {" and ".join(chr(34) + x + chr(34) for x in got)}.'
scene(140, 'fast', view=view, start='return visit(0)',
      plan=['Ask: how can the rest be split?', 'Already saved? Reuse it', 'Otherwise join words with later endings', 'Save the list for this rest'],
      intro='Splitting the rest does not depend on earlier words. So solve each rest once and save it.',
      steps=[step('if start in memo', plan=lambda s: 1 if s._branch else 0, tone=lambda s: 'good' if s._branch else 'move',
                  title=lambda s: ('Saved already: ' if s._branch else 'Solve ') + f'"{rest140(s, s.start)}"', say=ask140),
             step('memo[start]=sentences', plan=3, tone=lambda s: 'good' if s.sentences else 'bad',
                  title=lambda s: f'"{rest140(s, s.start)}" has {len(s.sentences)} split' + ('' if len(s.sentences) == 1 else 's'), say=ret140)],
      gap=gap_cuts,
      facts=lambda s: [('words', 'hidden'), ('memo', count_dd(s.memo, 'saved rest', 'saved rests'), 'alt'), ('sentences', count_dd(s.sentences, 'sentence', 'sentences'), 'alt')],
      outro=lambda s: f'Sentences: {", ".join(chr(34) + x + chr(34) for x in s._result)}. The rest "dog" was asked for twice and searched once.')

# ---------------------------------------------------------------- 174 Dungeon Game
def path174(s):
    by = {c.id: c for c in s._calls}; c, out = s._call, []
    while c is not None and c.name == 'visit': out.append((c.args['row'], c.args['col'])); c = by.get(c.parent)
    return out[::-1]
def paths174(s):
    """Every finished route: (moves, lowest running total, health needed)."""
    d = s._args['dungeon']; out = []
    def walk(r, c, moves, total, low):
        total += d[r][c]; low = min(low, total)
        if r == len(d) - 1 and c == len(d[0]) - 1: out.append((moves or 'start', low, 1 - low)); return
        if r + 1 < len(d): walk(r + 1, c, moves + '↓', total, low)
        if c + 1 < len(d[0]): walk(r, c + 1, moves + '→', total, low)
    walk(0, 0, '', 0, 0)
    return out
def route174(moves):
    """Cells of a finished route written as arrows."""
    r = c = 0; out = [(0, 0)]
    for m in moves:
        if m == '↓': r += 1
        elif m == '→': c += 1
        out.append((r, c))
    return out
def best174(s): return route174(min(paths174(s), key=lambda x: x[2])[0])
def count174(s):
    if s._phase == 'end': return len(paths174(s))
    return sum(1 for c in s._calls if c.name == 'visit' and c.args['row'] == 2 and c.args['col'] == 2)
def view(s):
    step_ = s._phase == 'step'; cells = path174(s) if step_ else []
    done = paths174(s)[:count174(s)] if s._phase != 'start' else []
    best = min((h for *_, h in done), default=None)
    shown = done
    if len(done) > 4:
        top = min(done, key=lambda r: r[2])
        shown = [top] + [r for r in done if r != top][-3:]
    return [grid('Dungeon (top-left to bottom-right)', s._args['dungeon'], mark={c: 'good' for c in best174(s)} if s._phase == 'end' else {c: 'info' for c in cells}),
            table('Cheapest and latest routes', ['moves', 'lowest total', 'health needed'], shown, mark={i: 'good' for i, r in enumerate(shown) if r[2] == best}, side=True)]
def brute174(s):
    d = s._args['dungeon']; total, lows = 0, []
    for r, c in path174(s): total += d[r][c]; lows.append(total)
    low = min(0, *lows); need = 1 - low; prev = paths174(s)[:count174(s) - 1]
    best = min((h for *_, h in prev), default=None)
    head = f'Totals {", ".join(fmt(x) for x in lows)}. Lowest is {fmt(low)}, so it needs {need}.'
    if best is None: return head
    return head + (f' Better than {best}.' if need < best else f' No better than {best}.')
scene(174, 'brute', view=view,
      plan=['Walk one route to the end', 'Track the lowest running total', 'Start health must keep it above zero', 'Keep the cheapest route'],
      intro='Health must stay above zero. A route needs just enough to survive its worst moment. Walk every route.',
      steps=[step('if row==rows-1 and col==cols-1', where=lambda s: s._branch, plan=2, tone=lambda s: 'good' if brute174(s).count('Better') or count174(s) == 1 else 'info',
                  title=lambda s: f'Route {count174(s)} needs ' + str(paths174(s)[count174(s) - 1][2]), say=brute174)],
      facts=lambda s: [('rows', 'hidden'), ('cols', 'hidden')] + ([('=row', s.row, 'info'), ('=col', s.col, 'info')] if stepping(s) else []),
      outro=lambda s: f'The cheapest route needs {s._result}. The number of routes explodes as the grid grows, and many share the same tails.')

def shown174(s):
    d = s._args['dungeon']
    return [[s.dp[r][c] if s.dp and s.dp[r][c] != float('inf') else None for c in range(len(d[0]))] for r in range(len(d))]
def view(s):
    step_ = s._phase == 'step'; r, c = (s.row, s.col) if step_ else (None, None)
    mark, arrows = {}, []
    if step_:
        mark = {(r, c): 'active'}
        for a, b in ((r + 1, c), (r, c + 1)):
            if a < 3 and b < 3:
                best = s.dp[a][b] == min(s.dp[r + 1][c], s.dp[r][c + 1])
                mark[a, b] = 'good' if best else 'info'; arrows.append(((r, c), (a, b), 'good' if best else 'info'))
    if s._phase == 'end': mark = {(0, 0): 'good'}
    return [grid('Dungeon', s._args['dungeon'], mark={(r, c): 'active'} if step_ else {p: 'good' for p in best174(s)} if s._phase == 'end' else {}),
            grid('Health needed on entering each room', shown174(s), mark=mark, arrows=arrows, side=True)]
def fast174(s):
    r, c, v = s.row, s.col, s.dungeon[s.row][s.col]
    nxt = min(s.dp[r + 1][c], s.dp[r][c + 1]); got = s.dp[r][c]
    change = f'loses {-v}' if v < 0 else f'gains {v}'
    if r == 2 and c == 2: return f'The last room {change}, and at least 1 health must remain after it. So enter with {got}.'
    if nxt - v < 1: return f'The room {change}, more than the {nxt} needed next. Health still cannot be below 1 on entering, so it is 1.'
    if r == 2 or c == 2: return f'Only one exit here, needing {nxt}. The room {change}, so enter with {nxt} − {"(" + fmt(v) + ")" if v < 0 else v} = {got}.'
    return f'Leave by the cheaper exit, which needs {nxt}. The room {change}, so enter with {got}.'
scene(174, 'fast', view=view, start='for row',
      plan=['Start from the exit room', 'Take the cheaper next room', 'Undo this room\'s gain or loss', 'Never below 1 health'],
      intro='Looking forward, both the current health and the worst dip matter. Looking backward, one number is enough: the health needed to finish from a room.',
      steps=[step('dp[row][col]=max', plan=lambda s: 0 if (s.row, s.col) == (2, 2) else 3 if min(s.dp[s.row + 1][s.col], s.dp[s.row][s.col + 1]) - s.dungeon[s.row][s.col] < 1 else 1,
                  tone='good', title=lambda s: ('Centre' if s.row == s.col == 1 else f'{["Top", "Middle", "Bottom"][s.row]} {["left", "middle", "right"][s.col]}') + f' room: {s.dp[s.row][s.col]}',
                  calc=lambda s: f'max(1, {min(s.dp[s.row + 1][s.col], s.dp[s.row][s.col + 1])} − {"(" + fmt(s.dungeon[s.row][s.col]) + ")" if s.dungeon[s.row][s.col] < 0 else s.dungeon[s.row][s.col]}) = {s.dp[s.row][s.col]}', say=fast174)],
      facts=lambda s: [('rows', 'hidden'), ('cols', 'hidden'), ('dp', f'{len(s.dp)} × {len(s.dp[0])} values' if s.dp else None, 'alt')],
      outro=lambda s: f'Start with {s._result} health and take the green route. Each room was solved once from the rooms after it.')

# ---------------------------------------------------------------- 188 Stock IV
example(188, {'k': 2, 'prices': [2, 6, 1, 3]}, 6)
live188 = lambda c, n: c.args['day'] < n and c.args['left'] > 0
def best188(p, day, left, held):
    if day == len(p) or left == 0: return 0
    wait = best188(p, day + 1, left, held)
    return max(wait, p[day] + best188(p, day + 1, left - 1, False) if held else -p[day] + best188(p, day + 1, left, True))
def view(s):
    p = s._args['prices']; n = len(p); step_ = s._phase == 'step'
    calls = [c for c in s._calls if c.name == 'visit' and live188(c, n)]
    ids = {c.id for c in calls}; by = {c.id: c for c in s._calls}
    nodes = []
    for c in calls:
        a = c.args; par = c.parent if c.parent in ids else None
        edge = ''
        if par is not None:
            pa = by[par].args
            edge = 'wait' if a['holding'] == pa['holding'] else 'buy' if a['holding'] else 'sell'
        text = f'd{a["day"]} {"own" if a["holding"] else "free"}'
        if c.done: text += f' → {fmt(c.ret)}'
        cur = s._call and c.id == s._call.id and step_
        nodes.append((c.id, par, text, 'active' if cur else 'good' if c.done else 'info', edge))
    day = s._call.args['day'] if step_ else None
    if s._phase == 'start': nodes = [(0, None, 'd0 free')]
    return [array('Price per day', p, ptr=[('today', day, 'active')], mark={day: 'active'} if step_ else {}, heads=[f'd{i}' for i in range(n)]),
            nary('Choices: each box is a day and whether a share is owned', nodes)]
def brute188(s):
    a = s._call.args; d, left, held = a['day'], a['left'], a['holding']; p = s._args['prices']
    wait = best188(p, d + 1, left, held); price = p[d]
    act = price + best188(p, d + 1, left - 1, False) if held else -price + best188(p, d + 1, left, True)
    verb = 'Selling' if held else 'Buying'
    if s._prev._phase == 'start': return f'Waiting is tried first, day after day, and that leads straight to the last day. A share bought now can never be sold, so stay out: 0.'
    if d == len(p) - 1:
        return f'Last day with a share: selling earns {price}, waiting earns 0.' if held else f'A share bought on the last day can never be sold, so it is best to stay out: 0.'
    if act > wait: return f'{verb} at {price} leads to {fmt(act)}, waiting gives {fmt(wait)}. {verb} wins.'
    if act == wait: return f'{verb} at {price} and waiting both lead to {fmt(wait)}.'
    return f'{verb} at {price} leads to {fmt(act)}, but waiting gives {fmt(wait)}. Wait.'
def title188(s):
    a = s._call.args
    return f'Day {a["day"]}, {"owning" if a["holding"] else "free"}, {a["left"]} trade{"s" if a["left"] > 1 else ""} left: {fmt(s._ret)}'
scene(188, 'brute', view=view,
      plan=['Each day: wait, or trade', 'Buying starts a trade, selling ends it', 'Return the better choice'],
      intro='At most 2 trades, one share at a time. Every day there are two choices: do nothing, or buy (when free) or sell (when owning). Try both.',
      steps=[step('if holding:return max', where=lambda s: s.holding, plan=2, tone='good', title=title188, say=brute188),
             step('return max(best,-', plan=2, tone='good', title=title188, say=brute188)],
      facts=lambda s: [('k', s._args['k'], 'info'), ('day', s.day, 'active'), ('best', f'{fmt(s.best)} by waiting' if s.best is not None else None, 'good')],
      outro=lambda s: f'Best profit {s._result}. Only the day, the trades left and ownership matter, yet the same combinations were solved on several branches.')

def hist188(p, k=2):
    buy, sell = [-10**9] * (k + 1), [0] * (k + 1); cols = []
    for price in p:
        col = []
        for t in range(1, k + 1):
            buy[t] = max(buy[t], sell[t - 1] - price); sell[t] = max(sell[t], buy[t] + price)
            col += [buy[t], sell[t]]
        cols.append(col)
    return cols
def view(s):
    p = s._args['prices']; n = len(p); cols = hist188(p); step_ = s._phase == 'step'
    day = None; row = None
    if step_:
        day = s._n and (s._n - 1) // 4
        row = (s.transaction - 1) * 2 + (1 if s._sub == 'sell' else 0)
    cells = [[None] * n for _ in range(4)]
    for d in range(n):
        for r in range(4):
            if s._phase == 'end' or (day is not None and (d < day or d == day and r <= row)): cells[r][d] = cols[d][r]
    mark, arrows = {}, []
    if step_:
        mark[row, day] = 'active'
        if day: mark[row, day - 1] = 'alt'; arrows.append(((row, day), (row, day - 1), 'alt'))
        if row: src = (row - 1, day); mark[src] = 'info'; arrows.append(((row, day), src, 'info'))
    if s._phase == 'end': mark = {(3, n - 1): 'good'}
    return [array('Price per day', p, ptr=[('today', day, 'active')], heads=[f'd{i}' for i in range(n)]),
            grid('Best money in each stage. Only the newest value of each is stored', cells, rows_head=['buy 1', 'sell 1', 'buy 2', 'sell 2'], cols_head=[f'd{i}' for i in range(n)], mark=mark, arrows=arrows)]
def buy188(s):
    t = s.transaction; price = s.price; now = s.buy[t]; new = s.sell[t - 1] - price
    ord_ = ['', 'first', 'second'][t]
    if s._n <= 2: return f'Buying the {ord_} share today costs {price}, leaving {fmt(now)}. It is the only option so far.'
    if now == new and (s._prev.buy[t] != now): 
        if s._prev.buy[t] < -10**6: return f'A {ord_} purchase becomes possible: money after sale one, {s.sell[t - 1]}, minus {price} gives {fmt(now)}.'
        return f'Buying at {price} leaves {fmt(now)}, better than the old {fmt(s._prev.buy[t])}. Switch the {ord_} purchase to today.'
    if now == new: return f'Buying today gives {fmt(new)}, the same as before. Nothing gained by switching.'
    return f'Buying at {price} would leave {fmt(new)}. The earlier {ord_} purchase, {fmt(now)}, is better, so keep it.'
def sell188(s):
    t = s.transaction; price = s.price; got = s.buy[t] + price; now = s.sell[t]; old = s._prev.sell[t]
    ord_ = ['', 'first', 'second'][t]
    if got > old: return f'Selling today: {fmt(s.buy[t])} + {price} = {got}. That beats {old}, the best after {ord_} sales so far.'
    if got == old: return f'Selling today gives {fmt(got)}, no more than the {old} already recorded. Keep {old}.'
    return f'Selling today would give only {fmt(got)}. An earlier choice already reached {old}.'
scene(188, 'fast', view=view, start='for price',
      plan=['Each day, update four running bests', 'Bought: keep, or buy today', 'Sold: keep, or sell today', 'The second trade starts from the first'],
      intro='Only the best money in each stage matters, not the exact days chosen. Four stages: bought 1st, sold 1st, bought 2nd, sold 2nd.',
      steps=[step('buy[transaction]=max', expand=lambda s: ['buy'], plan=lambda s: 3 if s.transaction > 1 else 1, tone='move',
                  title=lambda s: f'Price {s.price}: {["", "1st", "2nd"][s.transaction]} purchase is {fmt(s.buy[s.transaction])}',
                  calc=lambda s: f'max(old, {s.sell[s.transaction - 1]} − {s.price}) = {fmt(s.buy[s.transaction])}', say=buy188),
             step('sell[transaction]=max', expand=lambda s: ['sell'], plan=2, tone='good',
                  title=lambda s: f'Price {s.price}: {["", "1st", "2nd"][s.transaction]} sale is {s.sell[s.transaction]}',
                  calc=lambda s: f'max(old, {fmt(s.buy[s.transaction])} + {s.price}) = {s.sell[s.transaction]}', say=sell188)],
      facts=lambda s: [('k', s._args['k'], 'info'), ('buy', count_dd(s.buy), 'alt'), ('sell', count_dd(s.sell), 'alt')],
      outro=lambda s: f'Best profit {s._result}: buy 2, sell 6, buy 1, sell 3. One pass over the prices with four numbers.')

# ---------------------------------------------------------------- 312 Burst Balloons
def best312(a):
    return max(((a[i - 1] if i else 1) * v * (a[i + 1] if i + 1 < len(a) else 1) + best312(a[:i] + a[i + 1:]) for i, v in enumerate(a)), default=0)
def burst_tree312(s):
    label = 'Burst orders: balloons left → best remaining coins'
    if s._phase == 'start':
        return nary(label, [(0, None, ' '.join(map(str, s._args['nums'])))])
    calls = {c.id: c for c in s._calls if c.name == 'visit' and c.args['remaining']}
    current = s._call if s._phase == 'step' else next(iter(calls.values()))
    path = set()
    it = current
    while it is not None:
        path.add(it.id)
        it = calls.get(it.parent)
    return nary(label, [(c.id, c.parent if c.parent in calls else None,
                         ' '.join(map(str, c.args['remaining'])) + (f' → {c.ret}' if c.done else ''),
                         'active' if c.id == current.id else 'info' if c.id in path else 'done')
                        for c in calls.values() if c.id in path or c.parent == current.id])
def view(s):
    step_ = s._phase == 'step'
    rem = list(s._call.args['remaining']) if step_ else list(s._args['nums'])
    i = s.index if step_ else None
    return [array('Balloons left at this point (red: burst now)', rem, ptr=[('burst', i, 'bad')], mark={i: 'bad'} if step_ else {}, index=False),
            burst_tree312(s)]
def coins312(s):
    r = s._call.args['remaining']; i = s.index
    return s.left * s.value * s.right, best312(r[:i] + r[i + 1:])
def brute312(s):
    now, rest = coins312(s); total = now + rest
    r = list(s._call.args['remaining'])
    if len(r) == 1: return f'To judge bursting {s._args["nums"][0]} first, the row after it must be solved, and so on. That leads down to one balloon, {s.value}. It has no neighbours, so both sides count as 1.'
    lead = f'Bursting {s.value} first pays {now}, and the rest can earn {rest}: {total}.'
    if s.index == 0: return lead + ' It is the first option here.'
    before = max((r[j - 1] if j else 1) * r[j] * (r[j + 1] if j + 1 < len(r) else 1) + best312(r[:j] + r[j + 1:]) for j in range(s.index))
    return lead + (f' That beats {before}.' if total > before else f' Not more than {before}.')
def keep312(s):
    remaining = s._call.args['remaining']
    return len(remaining) > 1 or s._prev._phase == 'start'
def gap312(s):
    values = [v['value'] for _, v in s._gap]
    if len(values) == 1: return f'The remaining balloon, {values[0]}, bursts with 1 at both ends. It contributes {values[0]} coin{'' if values[0] == 1 else 's'} to this total.'
    return f'The forced final bursts paid {", ".join(map(str, values))} coins respectively, with 1 at both ends each time.'


scene(312, 'brute', view=view,
      plan=['Choose which balloon bursts next', 'Coins: left × this × right', 'Solve the remaining row', 'Keep the best order'],
      intro='Bursting a balloon pays the product of it and its two current neighbours. Neighbours change after every burst. Directly: try every order.',
      steps=[step('best=max', where=keep312, plan=lambda s: 3 if len(s._call.args['remaining']) > 1 else 1, tone=lambda s: 'good' if sum(coins312(s)) >= s.best else 'info',
                  title=lambda s: f'Row {" ".join(map(str, s._call.args["remaining"]))}: burst {s.value} now',
                  calc=lambda s: f'{s.left} × {s.value} × {s.right} + {coins312(s)[1]} = {sum(coins312(s))}', say=brute312)],
      gap=gap312,
      facts=lambda s: [('remaining', count_dd(s.remaining, 'balloon', 'balloons'), 'alt'), ('index', 'hidden')] + ([('=right', s.right, 'info')] if stepping(s) else []),
      outro=lambda s: f'Best total {s._result}. The number of orders grows factorially, and bursting first leaves two sides that still affect each other.')

def cells312(s):
    size = len(s._args['nums']) + 2
    step_ = s._phase == 'step'
    out = [[None] * size for _ in range(size)]
    order = [(l, l + w) for w in range(1, size) for l in range(size - w)]
    for l, r in order:
        ready = r - l == 1 or s._phase == 'end' or (step_ and (r - l < s.width or r - l == s.width and l <= s.left))
        if ready and s.dp is not None: out[l][r] = s.dp[l][r]
        elif r - l == 1: out[l][r] = 0
    return out
def view(s):
    nums = s._args['nums']; vals = [1] + nums + [1]; step_ = s._phase == 'step'
    l, r, m = (s.left, s.right, s.last) if step_ else (None, None, None)
    amark = {i: 'done' for i in (0, len(vals) - 1)}
    gm, arrows = {}, []
    at = lambda i, j: (i, j - 2)
    if step_:
        amark.update({l: 'info', r: 'info', m: 'active'})
        gm = {at(l, r): 'active'}
        for i, j in ((l, m), (m, r)):
            if j - i > 1: gm[at(i, j)] = 'alt'; arrows.append((at(i, j), at(l, r), 'alt'))
    if s._phase == 'end': gm = {at(0, len(vals) - 1): 'good'}
    full = cells312(s)
    return [array('Balloons, with a fixed 1 at each end', vals, ptr=[('left wall', l, 'info'), ('last', m, 'active'), ('right wall', r, 'info')], mark=amark,
                  window=(l + 1, r - 1) if step_ else None),
            grid('Best coins between a left and a right wall',
                 [[full[i][j] if j - i > 1 else None for j in range(2, len(vals))] for i in range(len(nums))],
                 mark=gm, arrows=arrows, rows_head=[f'left {i}' for i in range(len(nums))],
                 cols_head=[f'right {j}' for j in range(2, len(vals))])]
def fast312(s):
    l, r, m, v = s.left, s.right, s.last, s.values
    pay = v[l] * v[m] * v[r]; total = s.dp[l][m] + s.dp[m][r] + pay
    if r - l == 2: return f'Only one balloon sits between the walls, so it pays {v[l]} × {v[m]} × {v[r]} = {pay}.'
    before = max((s.dp[l][j] + s.dp[j][r] + v[l] * v[j] * v[r] for j in range(l + 1, m)), default=None)
    lead = f'If {v[m]} goes last, its sides are independent: {s.dp[l][m]} and {s.dp[m][r]}. Then it touches only the walls, for {pay}.'
    if m == l + 1 or m == r - 1: lead = f'With {v[m]} last, the sides earn {s.dp[l][m]} and {s.dp[m][r]} (an empty side is 0). Its own burst pays {pay}.'
    if before is None: return lead
    return lead + (f' {total} beats {before}.' if total > before else f' {total} does not beat {before}.')
scene(312, 'fast', view=view, start='for width',
      plan=['Take a gap between two walls', 'Pick the balloon that bursts last', 'Add both sides and its own pay', 'Solve narrow gaps before wide ones'],
      intro='Choosing the first balloon tangles both sides. Choose the last one instead: it stays as a wall, so the left and right parts can be solved separately.',
      steps=[step('dp[left][right]=max', plan=lambda s: 1 if s.right - s.left == 2 else 2, tone=lambda s: 'good' if s.dp[s.left][s.last] + s.dp[s.last][s.right] + s.values[s.left] * s.values[s.last] * s.values[s.right] == s.dp[s.left][s.right] else 'info',
                  title=lambda s: f'Walls {s.left} and {s.right}: {s.values[s.last]} goes last',
                  calc=lambda s: f'{s.dp[s.left][s.last]} + {s.dp[s.last][s.right]} + {s.values[s.left]}×{s.values[s.last]}×{s.values[s.right]} = {s.dp[s.left][s.last] + s.dp[s.last][s.right] + s.values[s.left] * s.values[s.last] * s.values[s.right]}', say=fast312)],
      facts=lambda s: [('values', 'hidden'), ('dp', f'{len(s.dp)} × {len(s.dp)} values' if s.dp else None, 'alt')] + ([('=last', s.last, 'active')] if stepping(s) else []),
      outro=lambda s: f'{s._result} coins for the whole row. Each gap was solved once from smaller gaps.')

# ---------------------------------------------------------------- 354 Russian Doll Envelopes
example(354, {'envelopes': [[2, 3], [3, 8], [5, 4], [6, 7], [6, 5]]}, 3)
env354 = lambda e: f'{e[0]}×{e[1]}'
def view(s):
    es = sorted(s._args['envelopes']); n = len(es); step_ = s._phase == 'step'
    dp = list(s.dp) if s.dp else [1] * n
    l, r = None, None
    if step_:
        r = s.right; l = s.left
    mark = {l: 'info', r: 'active'} if step_ else {}
    reach = (r + 1) if step_ else (n if s._phase == 'end' else 0)
    if s._phase == 'end': mark = {dp.index(max(dp)): 'good'}
    return [array('Envelopes (width × height), sorted by width', [env354(e) for e in es], ptr=[('inner', l, 'info'), ('outer', r, 'active')], mark=mark),
            array('Most dolls ending with this envelope outside', [dp[i] if i < reach else '' for i in range(n)], mark=mark)]
def brute354(s):
    a, b = s.a, s.b; w, h = s.w, s.h
    if a >= w: return f'Both widths are {w}. An envelope cannot hold one of equal width.' if a == w else 'It is not narrower.'
    if b >= h: return f'{a}×{b} is narrower but not shorter than {w}×{h}, so it does not fit inside.'
    if s._prev.dp and s._prev.right == s.right and s.dp[s.right] == s._prev.dp[s.right]: return f'{a}×{b} fits, but a stack at least this tall was already found.'
    return f'{a}×{b} is smaller both ways, so {w}×{h} can go around its stack of {s.dp[s.left]}.'
scene(354, 'brute', view=view, start='for right',
      plan=['Sort envelopes by width', 'For each, look at every earlier one', 'Both sides smaller? Extend its stack', 'Answer is the tallest stack'],
      intro='One envelope fits inside another only if both width and height are strictly smaller. After sorting, check every earlier envelope for each one.',
      steps=[step('if a<w and b<h', plan=lambda s: 2 if s.a < s.w and s.b < s.h else 1, tone=lambda s: 'good' if s.a < s.w and s.b < s.h else 'bad',
                  title=lambda s: f'Can {s.a}×{s.b} go inside {s.w}×{s.h}?', say=brute354)],
      gap=lambda s: 'The first envelope in sorted order has none before it, so its stack is just itself.',
      outro=lambda s: f'Deepest nesting: {s._result}. Every pair was compared, which is too slow for many envelopes.')

order354 = lambda s: sorted(s._args['envelopes'], key=lambda e: (e[0], -e[1]))
def view(s):
    es = order354(s); step_ = s._phase == 'step'
    k = es.index([s.width, s.height]) if step_ else None
    tails = list(s.tails or [])
    idx = s.index if step_ else None
    return [array('By width; equal widths tallest first', [env354(e) for e in es], ptr=[('now', k, 'active')], mark={**{i: 'done' for i in range(k or 0)}, **({k: 'active'} if step_ else {})}, index=False),
            array('Smallest ending height for each stack size', tails + [''] * (3 - len(tails)), ptr=[('placed', idx, 'good')], mark={idx: 'good'} if step_ else {}, heads=['size 1', 'size 2', 'size 3'])]
def fast354(s):
    h, i, t = s.height, s.index, list(s.tails); old = list(s._prev.tails or [])
    if i >= len(old):
        if not old: return f'The first height, {h}, starts a stack of size 1.'
        return f'{h} is taller than every ending height, so it extends the longest stack to size {i + 1}.'
    if s.width == 6 and h == 5: return f'5 replaces 7. It is also width 6, so it replaces rather than stacks: the reverse height order prevents equal widths nesting.'
    return f'A stack of size {i + 1} can now end at height {h} instead of {old[i]}. A shorter top is easier to wrap.'
scene(354, 'fast', view=view, start='for width,height',
      plan=['Sort by width, ties by height reversed', 'Read heights in that order', 'Taller than all ends: grow', 'Otherwise lower one ending height'],
      intro='Once widths are sorted, only heights matter: find the longest rising run of heights. For each size, remember only the smallest height it can end with.',
      steps=[step('if index==len(tails)', where=lambda s: s._branch, plan=2, tone='good', title=lambda s: f'{s.width}×{s.height}: new size {s.index + 1}', say=fast354),
             step('else:tails[index]=height', plan=3, tone='move', title=lambda s: f'{s.width}×{s.height}: lower size {s.index + 1}', say=fast354)],
      outro=lambda s: f'Answer {s._result}, the number of sizes filled. The list only records best endings. It need not be a real chain, though here 3, 4, 5 happens to be one.')

# ---------------------------------------------------------------- 403 Frog Jump
example(403, {'stones': [0, 1, 3, 5, 6, 8, 12]}, True)
def trail403(s):
    by = {c.id: c for c in s._calls}; c, out = s._call, []
    while c is not None and c.name == 'visit': out.append(c.args['position']); c = by.get(c.parent)
    return out[::-1]
def view(s):
    st_ = s._args['stones']; step_ = s._phase == 'step'
    trail = [st_.index(p) for p in trail403(s)] if step_ else []
    if s._phase == 'end':
        c = next(c for c in s._calls if c.name == 'visit' and c.args['position'] == st_[-1]); by = {x.id: x for x in s._calls}; out = []
        while c is not None and c.name == 'visit': out.append(st_.index(c.args['position'])); c = by.get(c.parent)
        trail = out[::-1]
    mark = {i: 'good' if s._phase == 'end' else 'info' for i in trail}
    if s._sub == 'dead': mark[trail[-1]] = 'bad'
    if s._phase == 'start':
        return [array('Stone positions (highlighted: current route)', st_, index=False, small=True), nary('Routes tried: stone (+jump)', [(0, None, '0 (+0)')], side=True)]
    return [array('Stone positions (highlighted: current route)', st_, ptr=[('stuck' if s._sub == 'dead' else 'frog', trail[-1] if trail else None, 'bad' if s._sub == 'dead' else 'active')], mark=mark, index=False, small=True),
            calltree('Routes tried: stone (+jump)', s, name=lambda c: f'{c.args["position"]} (+{c.args["jump"]})', only='visit', skip_root=False,
                     result=lambda c: ('✓', 'good') if c.ret else ('✗', 'bad'), side=True)]
def options403(s, p, j):
    return [p + d for d in (j - 1, j, j + 1) if d > 0 and p + d in s._args['stones']]
def enter403(s):
    p, j = s.position, s.jump; goals = options403(s, p, j)
    if s._branch: return f'Position {p} is the last stone. Success travels back up the route.'
    if not p: return 'The first jump must be exactly 1.'
    opts = [str(d) for d in (j - 1, j, j + 1) if d > 0]; sizes = ', '.join(opts[:-1]) + ' or ' + opts[-1]
    if not goals: return f'Arrived by {j}, so try {sizes}. No stone is at those distances.'
    return f'Arrived by {j}, so try {sizes}. Can reach {" or ".join(map(str, goals))}.'
def gap403(s):
    sizes = sorted({v['step'] for _, v in s._gap})
    return f'Jump{"s" if len(sizes) > 1 else ""} of {", ".join(map(fmt, sizes))} also checked: not forward, or no stone there.'
scene(403, 'brute', view=view,
      plan=['Try a jump one shorter, same, or longer', 'Land only on a stone', 'No jump works? Go back', 'Reaching the last stone wins'],
      intro='The first jump is 1. Each later jump is one shorter, equal, or one longer than the last. Try routes one by one.',
      steps=[step('if position==stones[-1]', plan=lambda s: 3 if s._branch else 1 if not s.position else 0, tone=lambda s: 'good' if s._branch else 'move',
                  title=lambda s: 'Last stone reached' if s._branch else f'Land on {s.position}', say=enter403),
             step('return False', expand=lambda s: ['dead'], plan=2, tone='bad', title=lambda s: f'Dead end at {s.position}',
                  say=lambda s: f'No jump works from {s.position} after arriving by {s.jump}. Go back and try another jump.')],
      gap=gap403,
      outro=lambda s: 'The frog can cross. Another route could explore the same stone and jump again; memory prevents that.')

def jumps403(s, i): return ', '.join(map(str, sorted(s.jumps[s._args['stones'][i]]))) if s.jumps else ''
def view(s):
    st_ = s._args['stones']; step_ = s._phase == 'step'
    a = st_.index(s.position) if step_ else None; b = st_.index(s.destination) if step_ else None
    vals = [jumps403(s, i) or '–' for i in range(len(st_))] if s.jumps else ['–'] * len(st_)
    known = step_ and s._prev.jumps is not None and s.step in s._prev.jumps[s.destination]
    tok = 'alt' if known else 'good'
    return [array('Stone positions', st_, arcs=[(a, b, tok, f'+{s.step}')] if step_ else [], ptr=[('from', a, 'info'), ('already known' if known else 'to', b, tok)], mark={a: 'info', b: tok} if step_ else {}, index=False),
            array('Jump sizes that can arrive on each stone', vals, mark={a: 'info', b: tok} if step_ else {len(st_) - 1: 'good'} if s._phase == 'end' else {}, index=False)]
def fast403(s):
    p, j, d, step_ = s.position, s.jump, s.destination, s.step
    have = s._prev.jumps and step_ in s._prev.jumps[d]
    rel = 'the same length' if step_ == j else 'one longer' if step_ > j else 'one shorter'
    if have: return f'From {p}, another way reaches {d} with a jump of {step_}. It is already listed, so this state is not explored twice.'
    if not p: return 'The only first move is a jump of 1, onto position 1.'
    if d == s.stones[-1]: return f'Arrived with {j}, a jump of {step_} ({rel}) lands on the last stone, {d}.'
    return f'Arrived at {p} with a jump of {j}, so {step_} ({rel}) is allowed and {d} is a stone. Note {step_} under {d}.'
def gap403f(s):
    if not any('step' in v for _, v in s._gap): return ''
    first = s._prev.position or 0
    last = s._args['stones'][-1] if s._phase == 'end' else s.position
    where = f'stone {first}' if first == last else f'stones {first} to {last}'
    return f'Other jumps from {where} were tried too. Each was not forward or landed on no stone, so nothing was noted.'
scene(403, 'fast', view=view, start='for position',
      plan=['Visit stones from left to right', 'Try each arriving jump: −1, same, +1', 'Note the jump on the landing stone', 'Last stone has a jump: success'],
      intro='What a frog can do next depends only on its stone and its last jump. So keep, for every stone, the set of jump sizes that can land there.',
      steps=[step('jumps[destination].add', plan=2, tone=lambda s: 'info' if s._prev.jumps and s.step in s._prev.jumps[s.destination] else 'good',
                  title=lambda s: f'{s.position} → {s.destination} with jump {s.step}', say=fast403)],
      gap=gap403f,
      facts=lambda s: [('jumps', f'{sum(map(len, s.jumps.values()))} sizes noted' if s.jumps else None, 'alt')],
      outro=lambda s: f'The last stone, {s._args["stones"][-1]}, has an arriving jump, so the answer is yes. Each stone and jump pair was handled once.')

# ---------------------------------------------------------------- 472 Concatenated Words
def starts472(s):
    by = {c.id: c for c in s._calls}; c, out = s._call, []
    while c is not None and c.name == 'visit': out.append(c.args['start']); c = by.get(c.parent)
    return out[::-1]
def pieces472(word, cuts): return [word[a:b] for a, b in zip(cuts, cuts[1:])]
def view(s):
    ws = s._args['words']; step_ = s._phase == 'step'
    word = s.word if step_ else None
    cuts = starts472(s) if step_ and s._sub == 'piece' else []
    if step_ and s._sub == 'done' and word in s.answer: cuts = split472(word, ws)
    if s._phase == 'end': word = s._result[0]; cuts = split472(word, ws)
    end = cuts[-1] if cuts else 0
    k = ws.index(word) if word and step_ else None
    found = s._result if s._phase == 'end' else list(s.answer or [])
    return [array('Words (green: built from others)', ws, ptr=[('testing', k, 'active')], mark={**{i: 'good' for i, w in enumerate(ws) if w in found}, **({k: 'active'} if step_ and word not in found else {})}, index=False),
            array('Letters of the word (green: covered by pieces)', list(word or ''), mark={i: 'good' for i in range(end)}, index=False),
            chips('Pieces chosen', pieces472(word, cuts) if cuts else [], empty='none yet')]
def split472(word, words, start=0):
    if start == len(word): return [start]
    for end in range(start + 1, len(word) + 1):
        part = word[start:end]
        if part != word and part in words:
            tail = split472(word, words, end)
            if tail: return [start] + tail
def cut472(s):
    w = s.word; cuts = starts472(s); piece = w[cuts[-2]:cuts[-1]]
    if s._branch: return f'"{piece}" ends exactly at the last letter, so "{w}" is made of {len(cuts) - 1} other words.'
    before = s._prev
    if before is not None and before.word == w and before.start is not None and before.start < len(w) and before.start >= cuts[-2] and before.start != cuts[-2]:
        return f'Nothing completes "{w[before.start:]}", so back up. Try "{piece}" instead and build "{w[cuts[-1]:]}".'
    return f'"{piece}" is another word in the list and starts here. Cut after it and try to build "{w[cuts[-1]:]}".'
def whole472(s):
    w = s.word
    if w in s.answer: return f'A full split exists, so "{w}" joins the answer.'
    if any(w.startswith(x) and x != w for x in s.words): return f'Only a shorter word fits at the start, and what follows cannot be built. "{w}" is out.'
    return f'No other word can start "{w}". A word may not count as its own piece.'
scene(472, 'brute', view=view, start='for word',
      plan=['Take one word', 'Cut off another word from its front', 'Build the rest the same way', 'All letters covered: it counts'],
      intro='Find the words made of two or more other words from the list. Directly: for each word, try every possible first piece, then solve what is left.',
      steps=[step('if start==len(word)', where=lambda s: s.start > 0, expand=lambda s: ['piece'], plan=lambda s: 3 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'move',
                  title=lambda s: f'Cut "{s.word[starts472(s)[-2]:s.start]}" from "{s.word}"', say=cut472),
             step('if word and visit(0)', expand=lambda s: ['done'], plan=lambda s: 3 if s.word in s.answer else 2, tone=lambda s: 'good' if s.word in s.answer else 'bad',
                  title=lambda s: f'"{s.word}" ' + ('counts' if s.word in s.answer else 'does not count'), say=whole472)],
      gap=lambda s: gap_cuts(s, 'other listed word'),
      facts=lambda s: [('start', '–' if stepping(s) and s._sub == 'done' else s.start, 'info'), ('answer', count_dd(s.answer, 'word', 'words'), 'alt')],
      outro=lambda s: f'Answer: {", ".join(s._result)}. The same leftover text can be searched repeatedly for one word.')

def view(s):
    step_ = s._phase == 'step'; word = (s.word or '') if s._phase != 'start' else ''
    dp = list(s.dp) if s._phase != 'start' and s.dp else []
    end = s.end if s._sub == 'reach' else None
    start = s.start if s._sub == 'reach' else None
    mark = {i: 'good' for i in range(len(dp)) if dp[i]}
    lm = {}
    if start is not None: lm = {i: 'active' for i in range(start, end)}; mark[end] = 'active'; mark[start] = 'info'
    found = s._result if s._phase == 'end' else (s.found or ())
    stored = [w for w in sorted(s._args['words'], key=len) if w in (s.dictionary or ())]
    return [array('Current word (orange: piece just matched)', list(word), mark=lm, index=False),
            array('Can the first n letters be built? (n below)', ['yes' if x else '·' for x in dp], mark=mark, ptr=[('from', start, 'info'), ('reach', end, 'active')]),
            chips('Words stored so far (green: built from others)', stored, mark={i: 'good' for i, w in enumerate(stored) if w in found}, empty='none yet')]
def reach472(s):
    w = s.word; piece = w[s.start:s.end]
    if s.end == len(w): return f'{s.start} letters were already buildable and "{piece}" is a shorter word, so all {s.end} letters are covered.'
    if s.start == 0: return f'"{piece}" is a shorter word at the very front, so the first {s.end} letters are buildable.'
    return f'After the first {s.start} letters comes "{piece}", a known word. So {s.end} letters are buildable.'
def close472(s):
    w = s.word
    if s.dp[-1]: return f'The last position is reachable, so "{w}" counts. It is then stored for longer words.'
    if not any(s.dp[1:]): return f'No shorter word fits anywhere from the front of "{w}". It does not count, but longer words may use it.'
    n = max(i for i, x in enumerate(s.dp) if x)
    return f'Pieces reach only {n} of {len(w)} letters: "{w[n:]}" is not a word. "{w}" does not count, but it can still be a piece.'
def gap472(s):
    if not any(a.startswith('for start') for a, _ in s._gap): return ''
    return f'Other cuts of "{s.word}" were tried: the front was not buildable, or the rest was not a stored word.'
scene(472, 'fast', view=view, start='for word',
      plan=['Process words from short to long', 'Mark which front parts can be built', 'Extend a built part by a stored word', 'Store the word for longer ones'],
      intro='A word can only be made from shorter words. So go by length: when a word is checked, every possible piece is already stored.',
      steps=[step('dp[end]=True', expand=lambda s: ['reach'], plan=2, tone='good', title=lambda s: f'First {s.end} letters of "{s.word}" work', say=reach472,
                  calc=lambda s: f'{s.start} letters + "{s.word[s.start:s.end]}" → {s.end}'),
             step('dictionary.add', expand=lambda s: ['close'], plan=3, tone=lambda s: 'good' if s.dp[-1] else 'info',
                  title=lambda s: f'"{s.word}" ' + ('counts' if s.dp[-1] else 'is stored'), say=close472)],
      gap=gap472,
      outro=lambda s: f'Answer: {", ".join(s._result)}. Each word was checked once against stored pieces, with no repeated searching.')

# ---------------------------------------------------------------- 327 and 493: merge-sort counting
def halves(s):
    """Range of the original list that each recursive call works on."""
    span_, kids = {}, {}
    for c in s._calls:
        if c.name != 'visit': continue
        p = c.parent
        if p not in span_: span_[c.id] = (0, len(c.args['values'])); continue
        a, b = span_[p]; mid = a + (b - a) // 2
        k = kids.get(p, 0); kids[p] = k + 1
        span_[c.id] = (a, mid) if k == 0 else (mid, b)
    return span_
listing = lambda v: '[' + ', '.join(fmt(x) for x in v) + ']'

# ---------------------------------------------------------------- 327 Count of Range Sum
example(327, {'nums': [-2, 5, -1, 2], 'lower': -2, 'upper': 2}, 5)
def view(s):
    a = s._args['nums']; step_ = s._phase == 'step'
    w = (s.left, s.right, 'info') if step_ else None
    good = step_ and s._args['lower'] <= s.total <= s._args['upper']
    return [array(f'Numbers (band: the piece being summed, wanted sum {fmt(s._args["lower"])} to {fmt(s._args["upper"])})', a, window=w, mark={i: 'good' if good else 'bad' for i in (range(s.left, s.right + 1) if step_ else [])}, ptr=[('left', s.left if step_ else None, 'info'), ('right', s.right if step_ else None, 'active')])]
def brute327(s):
    t, lo, hi = s.total, s.lower, s.upper; cut = s.nums[s.left:s.right + 1]
    how = f'{fmt(cut[0])} alone' if len(cut) == 1 else f'Adding {fmt(cut[-1])} to the running sum'
    if t < lo: return f'{how} gives {fmt(t)}, below {fmt(lo)}. Not counted.'
    if t > hi:
        if s.right == len(s.nums) - 1: return f'{how} gives {fmt(t)}, above {hi}, with nothing left to add. Move the start.'
        if len(cut) == 1: return f'{how} is already above {hi}. Keep extending: a negative number could bring the sum back.'
        return f'{how} gives {fmt(t)}, above {hi}. Not counted, so try one number longer.'
    return f'{how} gives {fmt(t)}, inside {fmt(lo)} to {hi}. Count it.'
scene(327, 'brute', view=view, start='for left',
      plan=['Choose where the piece starts', 'Extend it and keep a running sum', 'Count sums inside the bounds'],
      intro=lambda s: f'Count the contiguous pieces whose sum is from {fmt(s._args["lower"])} to {s._args["upper"]}. Directly: add up every piece.',
      steps=[step('if lower<=total<=upper', plan=2, tone=lambda s: 'good' if s.lower <= s.total <= s.upper else 'bad',
                  title=lambda s: f'Sum of {listing(s.nums[s.left:s.right + 1])}', calc=lambda s: f'sum = {fmt(s.total)}', say=brute327)],
      outro=lambda s: f'{s._result} pieces. Every piece was added up, even though many of them overlap.')

def view(s):
    step_ = s._phase == 'step'
    prefix = list(s.prefix or [0])
    if len(prefix) == 1:
        for x in s._args['nums']: prefix.append(prefix[-1] + x)
    rng = halves(s).get(s._call.id) if step_ and s._call else None
    L, R = (list(s.left or []), list(s.right or [])) if step_ else ([], [])
    lm, rm = {}, {}
    ptr = []
    if s._sub == 'count':
        lm = {L.index(s.value): 'active'}
        rm = {i: 'good' for i in range(s.low, s.high)}
        ptr = [('low', s.low, 'good'), ('high', s.high, 'bad')]
    if s._sub == 'merge': lm = {i: 'done' for i in range(len(L))}; rm = {i: 'done' for i in range(len(R))}
    return [array('Running sums, starting with 0 (band: this half)', prefix, window=(rng[0], rng[1] - 1, 'info') if rng else None),
            array('Earlier sums (left half, sorted)', L, mark=lm, index=False),
            array('Later sums (right half, sorted; high = first one too large)', R, mark=rm, ptr=ptr, ends=True)]
def count327(s):
    x, lo, hi = s.value, s.lower, s.upper; got = s.right[s.low:s.high]
    want = f'{fmt(x + lo)} to {fmt(x + hi)}'
    if not got: return f'From the earlier sum {fmt(x)}, a later sum must be {want}. None is, so nothing is added.'
    return f'From the earlier sum {fmt(x)}, a later sum must be {want}. {listing(got)} qualif{"ies" if len(got) == 1 else "y"}: {len(got)} piece{"s" if len(got) > 1 else ""}.'
def merge327(s):
    m = sorted(list(s.left) + list(s.right))
    if len(m) == len(s._args['nums']) + 1: return f'All pairs across the last split are counted. The total is {s.count}.'
    return f'All crossing pairs are counted. Merge into {listing(m)}, sorted, ready for the level above.'
def gap_merge(s):
    if s._gap[0][0].startswith('for number'): return 'The running sums were first built one number at a time. They are the top row.'
    if any('high' in v or 'low' in v for _, v in s._gap): return 'The borders moved right past later sums until the first one that is too large.'
    return 'The two halves were merged one value at a time, always taking the smaller front value.'
def split_step(first, noun):
    """One step per split into halves; `first` is the lead-in of the first split."""
    half = lambda s: (s._call.args['values'][:s.mid], s._call.args['values'][s.mid:])
    whole = lambda s: s._prev._phase == 'start'
    return step('mid=len(values)//2', plan=lambda s: 1 if noun == 'sums' else 0, tone='info', title=lambda s: f'Split {listing(s._call.args["values"])}',
                calc=lambda s: f'{listing(half(s)[0])} and {listing(half(s)[1])}',
                say=lambda s: (first(s) if whole(s) else '') + ('A half with one value needs no work, so go straight to the pairs across the middle.' if len(s._call.args['values']) == 2 else f'Solve the left half, then the right half, then count the pairs across the middle.'))
scene(327, 'fast', view=view, start='return visit(prefix)',
      plan=['Turn pieces into differences of sums', 'Split in halves and solve each', 'Count pairs that cross the middle', 'Merge so the half is sorted'],
      intro='A piece\'s sum is a later running sum minus an earlier one. So count pairs of running sums whose difference is in bounds, using sorted halves.',
      steps=[split_step(lambda s: 'The running sums of the numbers, starting with 0, are in the top row. ', 'sums'),
             step('count+=high-low', expand=lambda s: ['count'], plan=2, tone=lambda s: 'good' if s.high > s.low else 'info',
                  title=lambda s: f'Start at sum {fmt(s.value)}: {s.high - s.low} found',
                  calc=lambda s: f'{fmt(s.lower)} ≤ later − {"(" + fmt(s.value) + ")" if s.value < 0 else s.value} ≤ {s.upper}', say=count327),
             step('return count,merged', expand=lambda s: ['merge'], plan=3, tone='move', title=lambda s: f'Merge: {s.count} counted in this half', say=merge327)],
      gap=gap_merge,
      facts=lambda s: [('left', count_dd(s.left), 'alt'), ('right', count_dd(s.right), 'alt'), ('values', 'hidden'), ('mid', 'hidden'), ('a', 'hidden'), ('b', 'hidden')] + ([('=count', s.count, 'good')] if stepping(s) else []) + ([('=low', s.low, 'info'), ('=high', s.high, 'active')] if s._sub == 'count' else [('low', 'hidden'), ('high', 'hidden')]),
      outro=lambda s: f'{s._result} pieces. Within each sorted right half the two borders only move forward, so each half is read once.')

# ---------------------------------------------------------------- 493 Reverse Pairs
def view(s):
    a = s._args['nums']; step_ = s._phase == 'step'
    mark, shown = {}, a
    if step_:
        hit = a[s.left] > 2 * a[s.right]
        mark = {s.left: 'good' if hit else 'bad', s.right: 'good' if hit else 'bad'}
    return [array('Numbers', shown, ptr=[('earlier', s.left if step_ else None, 'info'), ('later', s.right if step_ else None, 'active')], mark=mark)]
def brute493(s):
    a, b = s.nums[s.left], s.nums[s.right]
    if a > 2 * b: return f'{a} is more than twice {b}, which is {2 * b}. This is a reverse pair.'
    if a > b: return f'{a} is bigger than {b}, but not bigger than {2 * b}. Being larger is not enough.'
    return f'{a} is not even above {b}, so it cannot exceed {2 * b}.'
scene(493, 'brute', view=view, start='for left',
      plan=['Fix the earlier number', 'Compare with every later number', 'Count if more than twice as large'],
      intro='A reverse pair is an earlier number more than twice a later one. Directly: check every pair.',
      steps=[step('if nums[left]>2*nums[right]', plan=lambda s: 2 if s.nums[s.left] > 2 * s.nums[s.right] else 1, tone=lambda s: 'good' if s.nums[s.left] > 2 * s.nums[s.right] else 'bad',
                  title=lambda s: f'Positions {s.left} and {s.right}', calc=lambda s: f'{s.nums[s.left]} {">" if s.nums[s.left] > 2 * s.nums[s.right] else "≤"} 2 × {s.nums[s.right]}', say=brute493)],
      gap=lambda s: f'Position {len(s.nums) - 1} holds the last number, so there is no later number to compare.',
      outro=lambda s: f'{s._result} reverse pairs after checking all 10. Every number was compared with all the later ones.')

def view(s):
    a = s._args['nums']; step_ = s._phase == 'step'
    rng = halves(s).get(s._call.id) if step_ and s._call else None
    L, R = (list(s.left or []), list(s.right or [])) if step_ else ([], [])
    lm, rm, ptr = {}, {}, []
    if s._sub == 'count':
        i = [j for j, v in enumerate(L) if v == s.value][-1]
        lm = {i: 'active'}; rm = {j: 'good' for j in range(s.j)}
        ptr = [('j', s.j, 'bad')]
    if s._sub == 'merge': lm = {i: 'done' for i in range(len(L))}; rm = {i: 'done' for i in range(len(R))}
    return [array('Numbers in original order (band: this half)', a, window=(rng[0], rng[1] - 1, 'info') if rng else None),
            array('Earlier numbers (left half, sorted)', L, mark=lm, index=False),
            array('Later numbers (right half, sorted; j = first one that does not pair)', R, mark=rm, ptr=ptr, ends=True)]
def count493(s):
    v, j, R = s.value, s.j, s.right
    if not j: return f'{v} is not more than twice the smallest later value, {R[0]}. Nothing to count.'
    if j == len(R) == 1: return f'{v} is more than twice {R[0]}, the only later value in this split, so they pair.'
    if j == len(R): return f'{v} beats twice every later value here, so all {j} are pairs.'
    tail = 'Those are all its partners.' if v == s.left[-1] else 'The border stays there for the next, larger number.'
    return f'{v} exceeds twice {", ".join(map(str, R[:j]))}, but not twice {R[j]}. {tail}'
def merge493(s):
    m = sorted(list(s.left) + list(s.right))
    if len(m) == len(s._args['nums']): return f'The last split is counted, giving {s.count} reverse pairs in all.'
    return f'Every pair across this split is counted. Sort the half as {listing(m)}; order inside it no longer matters.'
scene(493, 'fast', view=view,
      plan=['Split in halves and solve each', 'For each left value, move a border', 'Everything before the border pairs', 'Merge so the half is sorted'],
      intro='Pairs lie inside the left half, inside the right half, or across. Sorting a half keeps every across pair, and lets one border count them.',
      steps=[split_step(lambda s: '', 'numbers'),
             step('count+=j', expand=lambda s: ['count'], plan=lambda s: 2 if s.j else 1, tone=lambda s: 'good' if s.j else 'info',
                  title=lambda s: f'Value {s.value}: {s.j} later partner' + ('' if s.j == 1 else 's'), calc=lambda s: f'count + {s.j} = {s.count}', say=count493),
             step('return count,merged', expand=lambda s: ['merge'], plan=3, tone='move', title=lambda s: f'Merge: {s.count} found in this half', say=merge493)],
      gap=lambda s: 'The border j moved right past every later number that pairs.' if any('value' in v for _, v in s._gap) else 'The two halves were merged one value at a time, always taking the smaller front value.',
      facts=lambda s: [('left', count_dd(s.left), 'alt'), ('right', count_dd(s.right), 'alt'), ('values', 'hidden'), ('mid', 'hidden'), ('a', 'hidden'), ('b', 'hidden')] + ([('=count', s.count, 'good')] if stepping(s) else []) + ([('=value', s.value, 'active'), ('=j', s.j, 'info')] if s._sub == 'count' else [('value', 'hidden'), ('j', 'hidden')]),
      outro=lambda s: f'{s._result} reverse pairs. The border never moves back, so each half is read once.')
