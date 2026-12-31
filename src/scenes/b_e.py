"""B. Intermediate, Group E."""
from math import factorial
from scene import *

# ---------------------------------------------------------------- 1021 Remove Outermost Parentheses
def outer1021(text):
    """Positions of the brackets that open and close each top-level group."""
    out, depth = set(), 0
    for i, c in enumerate(text):
        if c == '(' and depth == 0: out.add(i)
        depth += 1 if c == '(' else -1
        if c == ')' and depth == 0: out.add(i)
    return out
def depths1021(text):
    out, depth = [], 0
    for c in text:
        depth += 1 if c == '(' else -1
        out.append(depth)
    return out
def view(s):
    text = s.s; end = s._phase == 'end'; i = None if end or s._phase == 'start' else s.index
    done = len(text) if end else 0 if i is None else i + 1
    cut = s.pieces or []
    # positions already cut out as whole groups
    closed = s.start or 0
    out = outer1021(text)
    mark = {j: ('bad' if j in out else 'good') for j in range(closed)}
    if i is not None and i >= closed: mark[i] = 'active'
    window = (closed, i, 'info') if i is not None and i >= closed else None
    d = depths1021(text)
    return [array('Brackets (red: outer pair, green: kept inside)', list(text), ptr=[('now', i, 'active')], mark=mark, window=window),
            array('Depth after each bracket', [d[j] if j < done else None for j in range(len(text))], index=False,
                  mark={j: 'alt' for j in range(done) if d[j] == 0}),
            chips('Inner parts collected', [p or 'empty' for p in cut], empty='none yet')]
scene(1021, 'brute', view=view, start='for index',
      plan=['Track how deep the nesting is', 'Depth back to 0: one whole group ended', 'Keep the group without its two ends'],
      intro='The string is a row of separate groups. Each group loses only its first and last bracket. So first find where each group ends: the moment the nesting depth returns to 0.',
      steps=[step('depth+=1 if', where=lambda s: s.depth != 0, plan=0, tone='info',
                  title=lambda s: f'"{s.char}" at position {s.index}: depth is {s.depth}',
                  calc=lambda s: f'{s.depth - 1 if s.char == "(" else s.depth + 1} {"+" if s.char == "(" else "−"} 1 = {s.depth}',
                  say=lambda s: ('A new group starts here. Its end is not known yet.' if s.depth == 1 and s.index == s.start else
                                 f'Depth {s.depth} is not 0, so the group that began at position {s.start} is still open.' if s.char == '(' else
                                 f'This closes an inner bracket only. {s.depth} level{"s are" if s.depth > 1 else " is"} still open.')),
             step('start=index+1', plan=2, tone='good',
                  title=lambda s: f'Depth 0: a group ends at position {s.index}',
                  calc=lambda s: f'"{s.s[s._prev.start or 0:s.index + 1]}" → "{s.pieces[-1]}"',
                  say=lambda s: f'The group runs from position {s._prev.start or 0} to {s.index}. Cut off its two ends and keep "{s.pieces[-1]}". The next group starts at position {s.start}.')],
      outro=lambda s: f'Joining the inner parts gives "{s._result}". It works, but each group is noted and then copied out again, although each bracket already tells us whether it is outer.')

def view(s):
    text = s.s; end = s._phase == 'end'; i = None if end or s._phase == 'start' else s.index
    done = len(text) if end else 0 if i is None else i + 1
    out = outer1021(text)
    return [array('Brackets (red: skipped, green: kept)', list(text), ptr=[('now', i, 'active')],
                  mark={j: ('bad' if j in out else 'good') for j in range(done)}),
            chips('Output so far', [text[j] for j in range(done) if j not in out], empty='nothing yet')]
def say1021(s):
    i, d = s.index, s.depth
    if s.char == '(':
        if d == 1: return f'No group was open, so this "(" is the outer opener of a new group. Skip it.'
        return f'{d - 1} bracket{"s were" if d > 2 else " was"} already open, so the "(" at position {i} sits inside a group. Keep it.'
    if d == 0: return f'This ")" closes the last open bracket, so it is the outer closer. Skip it.'
    return f'After closing, depth is still {d}. The ")" at position {i} is inside the group, so keep it.'
skip1021 = lambda s: s.index in outer1021(s.s)
scene(1021, 'fast', view=view, start='for index',
      plan=['Keep a count of open brackets', '"(": keep it if one is already open', '")": keep it if one stays open'],
      intro='A bracket is outer exactly when it opens from depth 0 or closes back to depth 0. So one counter can judge each bracket the moment it is read, with no cutting afterwards.',
      steps=[step('depth+=1', plan=1, tone=lambda s: 'bad' if skip1021(s) else 'good',
                  title=lambda s: f'"(" at position {s.index}: ' + ('outer, skip' if skip1021(s) else 'inner, keep'),
                  calc=lambda s: f'depth before: {s.depth - 1}, after: {s.depth}', say=say1021),
             step('depth-=1', plan=2, tone=lambda s: 'bad' if skip1021(s) else 'good',
                  title=lambda s: f'")" at position {s.index}: ' + ('outer, skip' if skip1021(s) else 'inner, keep'),
                  calc=lambda s: f'depth before: {s.depth + 1}, after: {s.depth}', say=say1021)],
      outro=lambda s: f'"{s._result}" in a single pass. The only memory needed beyond the output is one number, the depth.')

# ---------------------------------------------------------------- 1544 Make The String Great
def bad1544(a, b): return a != b and a.lower() == b.lower()
def view(s):
    cur = list(s.s or ''); end = s._phase == 'end'
    i = None
    if s._phase == 'step' and s.index is not None:
        i = next((k for k in range(len(cur) - 1) if bad1544(cur[k], cur[k + 1])), None)
    orig = s._args['s']; removed = []
    t = orig
    while len(t) > len(cur):
        k = next(k for k in range(len(t) - 1) if bad1544(t[k], t[k + 1]))
        removed.append(t[k:k + 2]); t = t[:k] + t[k + 2:]
    tok = 'bad'
    if s._sub == 'ok': i, tok = s.index, 'active'
    return [array('Current string', cur, ptr=[('left', i, tok), ('index + 1', None if i is None else i + 1, tok)],
                  mark={i: tok, i + 1: tok} if i is not None else ({j: 'good' for j in range(len(cur))} if end else {})),
            chips('Pairs removed, in order', removed, empty='none yet')]
scene(1544, 'brute', view=view, start='while True',
      plan=['Scan neighbours from the left', 'Delete the first bad pair, start over', 'A full scan with no bad pair: done'],
      intro='A bad pair is one letter in both cases side by side, like "bB" or "Ee". Deleting it can bring two new letters together, so the simplest method deletes one pair and scans again from the start.',
      steps=[step('if s[index]!=s[index+1]', plan=0, tone='info', expand=lambda s: ['ok'], where=lambda s: not s._branch,
                  title=lambda s: f'"{s.s[s.index]}" and "{s.s[s.index + 1]}": not a bad pair',
                  say=lambda s: f'They are different letters, so both stay for now and the scan moves one place right.'),
             step('s=s[:index]', before=True, plan=1, tone='bad',
                  title=lambda s: f'Bad pair "{s.s[s.index:s.index + 2]}" at positions {s.index} and {s.index + 1}',
                  calc=lambda s: f'"{s.s}" → "{s.s[:s.index] + s.s[s.index + 2:]}"',
                  say=lambda s: (f'The scan reached it after {s.index} good neighbour pair{"s" if s.index != 1 else ""}. Delete both letters, then scan again from position 0.' if s.index else
                                 f'The very first two letters are "{s.s[0]}" and "{s.s[1]}": one letter, two cases. Delete them and scan again.')),
             step('return s', before=True, plan=2, tone='good', title='No bad pair is left',
                  calc=lambda s: f'"{s.s}" has no neighbours to cancel',
                  say='A whole scan found nothing to delete, so the string is good. Only now can the method stop.')],
      facts=lambda s: [('s', s.s, 'info')],
      outro=lambda s: f'The result is "{s._result}". Every deletion restarted the scan and rechecked letters already known to be fine.')

def view(s):
    text = s._args['s']; end = s._phase == 'end'
    i = None if end or s._phase == 'start' else s.index
    done = len(text) if end else 0 if i is None else i + 1
    st_ = []
    for j in range(done):
        if st_ and bad1544(text[st_[-1]], text[j]): st_.pop()
        else: st_.append(j)
    mark = {j: ('good' if j in st_ else 'dim') for j in range(done)}
    if i is not None: mark[i] = 'active' if i in st_ else 'bad'
    return [array('Input, read once', list(text), ptr=[('now', i, 'active')], mark=mark),
            stack('Kept letters', s.stack or [], side=False, mark={len(s.stack) - 1: 'good'} if end and s.stack else {})]
scene(1544, 'fast', view=view, start='for index',
      plan=['Read the next letter', 'Opposite case of the top? Cancel both', 'Otherwise keep the letter'],
      intro='A new letter can only cancel the last letter still standing, its left neighbour after all deletions. A stack keeps exactly those survivors, with that neighbour on top.',
      steps=[step('stack.pop()', plan=1, tone='bad',
                  title=lambda s: f'"{s.char}" cancels "{s._prev.stack[-1]}"',
                  calc=lambda s: f'top "{s._prev.stack[-1]}" + next "{s.char}" = bad pair',
                  say=lambda s: f'Same letter, opposite case: remove the top, and do not keep "{s.char}". ' + (f'"{s.stack[-1]}" is the neighbour again.' if s.stack else 'Nothing is left standing.')),
             step('stack.append', plan=2, tone='info',
                  title=lambda s: f'Keep "{s.char}"',
                  say=lambda s: (f'The stack was empty, so "{s.char}" has no neighbour to cancel with.' if len(s.stack) == 1 else
                                 f'The top is "{s.stack[-2]}", a different letter from "{s.char}". They stay side by side.' if s.stack[-2].lower() != s.char.lower() else
                                 f'"{s.stack[-2]}" and "{s.char}" are the same case, so they are allowed to touch.'))],
      outro=lambda s: f'The stack reads "{s._result}". Each letter was pushed and popped at most once, so the chain of cancellations needed no second scan.')

# ---------------------------------------------------------------- 744 Find Smallest Letter Greater Than Target
def view(s):
    n = len(s.letters); end = s._phase == 'end'
    i = None if end or s._phase == 'start' else s.index
    mark = {j: 'dim' for j in range(i or 0)}
    hit = i is not None and s.letters[i] > s.target
    if i is not None: mark[i] = 'good' if hit else 'bad'
    if end: mark = {s.letters.index(s._result): 'good'}
    return [array('Sorted letters', s.letters, ptr=[('now', i, 'good' if hit else 'active')], mark=mark),
            chips('Target', [s.target], mark={0: 'alt'})]
scene(744, 'brute', view=view, start='for index',
      plan=['Read the letters from the left', 'First one after the target wins', 'None bigger: wrap to the first letter'],
      intro=lambda s: f'Find the smallest letter that comes strictly after "{s.target}" in the alphabet. The list is sorted, so reading left to right, the first bigger letter is the smallest bigger one.',
      steps=[step('if char>target', plan=lambda s: 1 if s._branch else 0, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'"{s.char}" ' + ('comes after ' if s._branch else 'is not after ') + f'"{s.target}"',
                  calc=lambda s: f'"{s.char}" {">" if s._branch else "≤"} "{s.target}"',
                  say=lambda s: (f'It is the first letter past the target, and everything to its right is larger still. "{s.char}" is the answer.' if s._branch else
                                 f'Too small. ' + ['One down, the rest to check.', 'Still before the target.', 'Keep reading to the right.', 'Not far enough along the alphabet yet.', 'This is close, but it must be strictly bigger.'][s.index % 5]))],
      facts=lambda s: [('target', s._args['target'], 'alt')],
      outro=lambda s: f'"{s._result}" is found after checking letters one by one. Sorted order says more: one look at a middle letter rules out a whole half.')

def view(s):
    n = len(s.letters); end = s._phase == 'end'
    l, r = (s.left, s.right) if s.has('left', 'right') else (0, n)
    mid = None if end or s._phase == 'start' or s.mid is None else s.mid
    mark = {j: 'dim' for j in range(n) if j < l or j > r}
    if mid is not None: mark[mid] = 'active'
    if end: mark = {l % n: 'good'}
    ptr = [] if end else [('left', l, 'info'), ('mid', mid, 'active'), ('right', r, 'alt')]
    if end: ptr = [('answer', l % n, 'good')]
    return [array('Sorted letters (position 8 means "past the end")', s.letters, ptr=ptr, mark=mark, ends=True,
                  window=None if end else (l, min(r, n - 1), 'info')),
            chips('Target', [s.target], mark={0: 'alt'})]
def moved744(s): return s.left == s.mid + 1
scene(744, 'fast', view=view, start='while left<right',
      plan=['Look at the middle of the open range', 'Not after the target: drop left half', 'After the target: keep it, drop the right'],
      intro=lambda s: f'Search for the boundary: the first position whose letter is after "{s.target}". It lies between position 0 and position {len(s.letters)}; the last one means no letter qualifies.',
      steps=[step('mid=', plan=0, tone='info',
                  title=lambda s: f'Middle: "{s.letters[s.mid]}" at position {s.mid}',
                  calc=lambda s: f'({s.left} + {s.right}) ÷ 2, rounded down = {s.mid}',
                  say=lambda s: f'The first letter after "{s.target}" is somewhere from position {s.left} to {s.right}. Test "{s.letters[s.mid]}" to halve that range.'),
             step('left=mid+1', plan=1, tone='bad', title=lambda s: f'"{s.letters[s.mid]}" is too small: left moves to {s.left}',
                  calc=lambda s: f'"{s.letters[s.mid]}" ≤ "{s.target}"',
                  say=lambda s: f'"{s.letters[s.mid]}" is not after "{s.target}", and every letter left of it is smaller. None of positions 0 to {s.mid} can be the boundary.'),
             step('right=mid', plan=2, tone='good', title=lambda s: f'"{s.letters[s.mid]}" qualifies: right moves to {s.right}',
                  calc=lambda s: f'"{s.letters[s.mid]}" > "{s.target}"',
                  say=lambda s: f'"{s.letters[s.mid]}" could be the answer, so position {s.mid} stays. Letters to its right are bigger, so they cannot be the smallest one past "{s.target}".')],
      facts=lambda s: [('target', s._args['target'], 'alt')],
      outro=lambda s: f'Left and right meet on "{s._result}" after 3 looks instead of 6. Had they met past the end, the answer would wrap to the first letter.')

# ---------------------------------------------------------------- 1760 Minimum Limit of Balls in a Bag
example(1760, {'nums': [9, 5, 12], 'maxOperations': 4}, 5)
ops1760 = lambda s, lim: sum((x - 1) // lim for x in s.nums)
def view1760(s, lim, window, tested, ptr):
    nums = s.nums; hi = max(nums)
    per = [(x - 1) // lim if lim else 0 for x in nums]
    return [bars('Balls in each bag (dashed line: the limit being tried)', nums, level=(lim, f'limit {lim}') if lim else None,
                 ptr=[(f'{k} split{"" if k == 1 else "s"}', i, 'active' if k else 'good') for i, k in enumerate(per)] if lim else [],
                 mark={i: ('bad' if x > lim else 'good') for i, x in enumerate(nums)} if lim else {}),
            numline('Possible limits', 1, hi, window=window, mark=tested, ptr=ptr)]
def view(s):
    end = s._phase == 'end'
    lim = None if s._phase == 'start' else s._result if end else s.limit
    tested = {} if lim is None else {v: ('bad' if ops1760(s, v) > s.maxOperations else 'good') for v in range(1, lim + 1)}
    return view1760(s, lim, None, tested, [('try', None if end else lim, 'active'), ('answer', lim if end else None, 'good')])
scene(1760, 'brute', view=view, start='for limit',
      plan=['Try limit 1, then 2, then 3, …', 'Count the splits that limit needs', 'First limit within budget wins'],
      intro=lambda s: f'Each operation splits one bag in two, at most {s.maxOperations} times. The goal is the smallest possible "largest bag". Guess that limit, and counting the splits it needs is easy.',
      steps=[step('if operations<=maxOperations', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Limit {s.limit} needs {s.operations} splits: ' + ('affordable' if s._branch else 'too many'),
                  calc=lambda s: ' + '.join(str((x - 1) // s.limit) for x in s.nums) + f' = {s.operations}  {"≤" if s._branch else ">"}  {s.maxOperations}',
                  say=lambda s: (f'This is the first limit that fits the budget of {s.maxOperations}, and every smaller one failed. So {s.limit} is the minimum.' if s._branch else
                                 ['A bag of b balls needs (b − 1) ÷ limit splits, rounded down. With limit 1 that is far over budget.',
                                  f'Pairs are still too small: {s.operations} splits, and only {s.maxOperations} are allowed.',
                                  f'Much cheaper, yet still over the budget of {s.maxOperations}. Raise the limit by one.',
                                  f'Only {s.operations - s.maxOperations} split over budget now. The next limit is checked.'][min(s.limit, 4) - 1]))],
      facts=lambda s: [('maxOperations', s._args['maxOperations'], 'alt')],
      outro=lambda s: f'The answer is {s._result}. Trying limits one by one can take as many tries as the biggest bag, yet the split count only falls as the limit grows.')

def view(s):
    end = s._phase == 'end'; hi = max(s.nums)
    l = s.left if s.left is not None else 1
    r = s.right if s.right is not None else hi
    lim = None if s._phase == 'start' else s._result if end else s.limit
    tested = {}
    a, b, ok = 1, hi, []
    n = 0
    seen = 0 if s._phase == 'start' else 99
    while a < b and seen:
        m = (a + b) // 2
        tested[m] = 'good' if ops1760(s, m) <= s.maxOperations else 'bad'
        if m == lim and not end: break
        if ops1760(s, m) <= s.maxOperations: b = m
        else: a = m + 1
    if end: tested[s._result] = 'good'
    return view1760(s, lim, (l, r), tested, [('left', None if end else l, 'info'), ('right', None if end else r, 'alt'), ('answer', s._result if end else None, 'good')])
scene(1760, 'fast', view=view, start='while left<right',
      plan=['Try the middle limit', 'Affordable: the answer is this or lower', 'Too costly: the answer is higher'],
      intro=lambda s: f'A bigger limit never needs more splits. So the limits read "too costly, too costly, …, affordable, affordable", and binary search can find where that flips, between 1 and {max(s.nums)}.',
      steps=[step('operations=sum', plan=0, tone='info', title=lambda s: f'Try limit {s.limit}: {s.operations} splits',
                  calc=lambda s: ' + '.join(str((x - 1) // s.limit) for x in s.nums) + f' = {s.operations}',
                  say=lambda s: f'{s.limit} is halfway between {s.left} and {s.right}. Count how many splits are needed so that no bag holds more than {s.limit}.'),
             step('right=limit', plan=1, tone='good', title=lambda s: f'{s.operations} splits fit: keep {s.limit} and below',
                  calc=lambda s: f'{s.operations} ≤ {s.maxOperations}, so right = {s.right}',
                  say=lambda s: f'Limit {s.limit} is affordable. Any larger limit is also affordable but worse, so everything above {s.limit} is dropped.'),
             step('left=limit+1', plan=2, tone='bad', title=lambda s: f'{s.operations} splits is too many: drop {s.limit} and below',
                  calc=lambda s: f'{s.operations} > {s.maxOperations}, so left = {s.left}',
                  say=lambda s: f'Smaller limits need at least as many splits as {s.limit} does, so none of them fit the budget either.')],
      facts=lambda s: [('maxOperations', s._args['maxOperations'], 'alt')],
      outro=lambda s: f'Left and right meet at {s._result}, the first affordable limit. Four limits were counted instead of five, and the gap widens fast with large bags.')

# ---------------------------------------------------------------- 1942 The Number of the Smallest Unoccupied Chair
def order1942(s): return sorted((a, b, i) for i, (a, b) in enumerate(s.times))
def pos1942(s):
    if s._phase == 'start' or s.arrivals is None or s.friend is None: return None
    return s.arrivals.index((s.arrival, s.leave, s.friend))
def friends1942(s, p, seated):
    arr = order1942(s)
    mark = {j: 'done' for j in range(0 if p is None else p)}
    if p is not None: mark[p] = 'good' if seated else 'active'
    return array('Friends in arrival order: arrive → leave (★ asked about)', [f'{a}→{b}' for a, b, _ in arr],
                 heads=[f'friend {f}' + (' ★' if f == s.targetFriend else '') for _, _, f in arr], ptr=[('now', p, 'good' if seated else 'active')], mark=mark)
def view(s):
    p = pos1942(s); end = s._phase == 'end'
    dep = list(s.departures or [])
    sat = p is not None and s.chair < len(dep) and dep[s.chair] == s.leave
    mark, ptr = {}, []
    if p is not None:
        mark = {i: ('info' if t > s.arrival else None) for i, t in enumerate(dep)}
        if sat: mark[s.chair] = 'good'; ptr = [('friend sits', s.chair, 'good')]
        elif s.chair:
            mark[s.chair - 1] = 'bad'; ptr = [('busy', s.chair - 1, 'bad')]
    return [friends1942(s, p, sat),
            array('Chairs: the time each one is free again', [f'at {t}' for t in dep], heads=[f'chair {i}' for i in range(len(dep))], mark=mark, ptr=ptr)]
scene(1942, 'brute', view=view, start='for arrival',
      plan=['Handle friends in arrival order', 'Test chair 0, 1, 2 … until one is free', 'Sit, and note when that chair frees up'],
      intro=lambda s: f'Each friend takes the lowest numbered free chair and returns it on leaving. Which chair does friend {s.targetFriend} get? Seat friends in the order they arrive.',
      steps=[step('chair+=1', plan=1, tone='bad', title=lambda s: f'Chair {s.chair - 1} is busy for friend {s.friend}',
                  calc=lambda s: f'busy until {s.departures[s.chair - 1]}, now it is {s.arrival}',
                  say=lambda s: f'Its owner leaves at {s.departures[s.chair - 1]}, after time {s.arrival}. ' + ('Try the next chair.' if s.chair < len(s.departures) else 'No other chair exists yet.')),
             step('departures.append', plan=2, tone='good', title=lambda s: f'Friend {s.friend} takes new chair {s.chair}',
                  calc=lambda s: f'chair {s.chair} busy until {s.leave}',
                  say=lambda s: f'Nobody has arrived before, so the party starts at chair 0.' if s.chair == 0 else (f'The only chair so far is taken at time {s.arrival}' if s.chair == 1 else f'All {s.chair} chairs used so far are taken at time {s.arrival}') + ', so a new one is brought in.'),
             step('departures[chair]=leave', plan=2, tone='good', title=lambda s: f'Friend {s.friend} reuses chair {s.chair}',
                  calc=lambda s: f'{s._prev.departures[s.chair]} ≤ {s.arrival}, so it is free',
                  say=lambda s: f'Chair {s.chair} was returned at time {s._prev.departures[s.chair]}. It is the lowest free number, so friend {s.friend} sits there until {s.leave}.')],
      facts=lambda s: [('arrivals', 'hidden'), ('leave', 'hidden')],
      outro=lambda s: f'Friend {s.targetFriend} gets chair {s._result}. Every arrival walked the chairs from number 0, which gets slow when many are occupied.')

def view(s):
    p = pos1942(s)
    occ = sorted(s.occupied or []); free = sorted(s.available or [])
    sat = p is not None and s.chair is not None and (s.leave, s.chair) in (s.occupied or [])
    mine = next((i for i, (_, c) in enumerate(occ) if c == s.chair), None) if sat else None
    return [friends1942(s, p, sat),
            chips('Busy chairs, earliest to leave first', [f'chair {c} until {t}' for t, c in occ], mark={mine: 'good'} if sat else {0: 'info'} if occ else {}, empty='none'),
            chips('Returned chairs, smallest first', [f'chair {c}' for c in free], mark={0: 'good'} if free else {}, empty='none')]
scene(1942, 'fast', view=view, start='for arrival',
      plan=['First return chairs whose owners left', 'Take the smallest returned chair', 'None returned: open a new chair number'],
      intro='Two questions come up at every arrival: who has left by now, and which free chair is smallest? Keep busy chairs ordered by leaving time and returned chairs ordered by number, so both answers sit on top.',
      steps=[step('heapq.heappush(available,freed)', plan=0, tone='move', title=lambda s: f'Chair {s.freed} is returned',
                  calc=lambda s: f'left at {s._prev.occupied[0][0]} ≤ now {s.arrival}',
                  say=lambda s: f'Before friend {s.friend} sits, the earliest leaver is checked. That owner is gone by time {s.arrival}, so chair {s.freed} moves to the returned pile.'),
             step('heapq.heappush(occupied', plan=lambda s: 1 if s._prev.available else 2, tone='good',
                  title=lambda s: f'Friend {s.friend} takes chair {s.chair}',
                  calc=lambda s: f'busy until {s.leave}',
                  say=lambda s: (f'Chair {s.chair} is the smallest returned chair, so it is reused before any new number is opened.' if s._prev.available else
                                 'No chair exists yet, so this is chair 0.' if s.chair == 0 else
                                 f'No chair has been returned, and the earliest leaver is still here. Open chair {s.chair}.'))],
      facts=lambda s: [('arrivals', 'hidden'), ('leave', 'hidden')],
      outro=lambda s: f'Friend {s.targetFriend} gets chair {s._result}. No chair was ever searched for: the heap always had the smallest free chair on top.')

# ---------------------------------------------------------------- 237 Delete Node in a Linked List
example(237, {'head': [4, 5, 1, 9, 7, 3], 'index': 2}, [4, 5, 9, 7, 3])
def view(s):
    row = [s._nodes[f'n{i}'] for i in range(len(s._args['head']))]
    target = s._args['index']; cur = s.current
    at = row.index(cur) if cur is not None else None
    end = s._phase == 'end'
    mark = {n: 'dim' for n in row[:target]}
    if cur is not None and not end: mark[cur] = 'active'
    if at is not None:
        for n in row[target:at]: mark[n] = 'done'
    ptr = [('given node', row[target], 'good' if end else 'alt')]
    if cur is not None and cur.next is None: cur = None
    if cur is not None and at != target and not end: ptr.append(('current', row[at], 'active'))
    if end: mark[row[-1]] = 'dim'
    return [linked('Faded nodes on the left cannot be reached', s, rows=[row], ptr=ptr, mark=mark)]
val237 = lambda s, i: s._nodes[f'n{i}'].val
at237 = lambda s: int(s.current.id[1:])
scene(237, 'brute', view=view, start='current=node',
      plan=['Copy each later value one node back', 'Repeat up to the second last node', 'Cut off the last node'],
      intro=lambda s: f'Remove the value {s.node.val}, but only that node is given, not the head. The node before it cannot be reached. One way out: slide every later value back by one and drop the last node.',
      steps=[step('current.val=current.next.val', plan=0, tone='move',
                  title=lambda s: f'Copy {s.current.val} into the current node',
                  calc=lambda s: f'{s._args["head"][at237(s)]} is replaced by {s.current.val}',
                  say=lambda s: (f'The unwanted {s._args["head"][s._args["index"]]} is overwritten. Now {s.current.val} appears twice, so the second copy must be handled next.' if at237(s) == s._args['index'] else
                                 f'The {s._args["head"][at237(s)]} here was already copied back one step, so it can safely be replaced by {s.current.val}.')),
             step('current=current.next', plan=1, tone='info', title=lambda s: f'Move on to the node holding {s.current.val}',
                  say=lambda s: (f'There is still a node with a next node after it, so {s.current.val} has to be replaced too.' if s.current.next.next is not None else
                                 'This is the second last node. One more copy, then the tail can go.')),
             step('current.next=None', plan=2, tone='bad', title=lambda s: f'Drop the last node, {val237(s, len(s._args["head"]) - 1)}',
                  calc=lambda s: f'the node before it now points to nothing',
                  say='Its value now lives one node earlier, so nothing is lost by cutting it off.')],
      outro=lambda s: f'The list reads {", ".join(map(str, s._result))}. It works, but it rewrote every node after the given one, although only one value had to disappear.')

def view(s):
    row = [s._nodes[f'n{i}'] for i in range(len(s._args['head']))]
    target = s._args['index']; end = s._phase == 'end'
    mark = {n: 'dim' for n in row[:target]}
    ptr = [('given', row[target], 'good' if end else 'alt')]
    ahead = row[target + 1]
    if s._phase != 'start':
        unlinked = row[target].next != ahead
        mark[ahead] = 'bad' if not unlinked else 'dim'
        mark[row[target]] = 'good' if unlinked or row[target].val == ahead.val else 'active'
        if not unlinked: ptr.append(('next', ahead, 'bad'))
    if s._sub == 'blocked':
        mark = {n: 'bad' for n in row[:target]}; mark[row[target]] = 'active'; ptr = [('given', row[target], 'alt')]
    return [linked('Faded nodes cannot be reached or are bypassed', s, rows=[row], ptr=ptr, mark=mark)]
scene(237, 'fast', view=view,
      plan=['Accept that the previous node is out of reach', 'Take over the next node\'s value', 'Skip over the next node instead'],
      intro=lambda s: f'Deleting a node normally means changing the arrow that points at it. That arrow belongs to an earlier node, which is not available. So what else could make {s._args["head"][s._args["index"]]} disappear?',
      steps=[step('node.val=node.next.val', before=True, expand=lambda s: ['blocked'], plan=0, tone='bad',
                  title='The arrow into this node is out of reach',
                  say=lambda s: f'Only this node and those after it can be changed. The node itself must stay, but it is free to hold a different value: the one from its neighbour, {s.node.next.val}.'),
             step('node.val=node.next.val', plan=1, tone='move', title=lambda s: f'Copy {s.node.val} into the given node',
                  calc=lambda s: f'{s._args["head"][s._args["index"]]} becomes {s.node.val}',
                  say=lambda s: f'The unwanted value is gone. But {s.node.val} is now in the list twice, and the second copy sits where its arrow can be changed.'),
             step('node.next=node.next.next', plan=2, tone='good', title=lambda s: f'Point past the old {s.node.val} node',
                  calc=lambda s: f'{s.node.val} → {s.node.next.val}',
                  say='This node owns the arrow to the duplicate, so it can bypass it. The list now looks exactly as if the given node had been deleted.')],
      outro='Two changes, whatever the length. It only works because a next node exists, which the problem guarantees: the given node is never the tail.')

# ---------------------------------------------------------------- 385 Mini Parser
example(385, {'s': '[12,[-3,6],4]'}, [12, [-3, 6], 4])
def show385(v): return fmt(v) if isinstance(v, int) else '[' + ','.join(show385(x) for x in v) + ']'
def view(s):
    c = s._call; end = s._phase == 'end'
    text = s._args['s'] if end or s._phase == 'start' or c is None else c.s
    inside = text.startswith('[') and not end and s._phase != 'start'
    i = s.index if inside and s._sub is None else None
    start = s.start if inside else None
    mark = {i: 'active'} if i is not None else {}
    win = (start, i - 1 if s.char == ',' else i, 'info') if i is not None and start is not None and i >= start else None
    return [array('Text handled by this call', list(text), ptr=[('now', i, 'active')], mark=mark, window=win),
            calltree('Calls: text → value built', s, name=lambda c: c.s, only='deserialize', result=lambda c: (show385(c.ret), 'done'), skip_root=False)]
def say385(s):
    text, c = s._call.s, s.char
    if s.depth:
        if c == '-': return 'This minus sign sits inside the inner list. This call only passes over it, and the inner call will read it again.'
        if text[s.index - 1] == '-': return f'"{c}" completes a negative number inside the inner list. Here only the depth matters, not the value.'
        return f'"{c}" comes after the inner comma but still inside the brackets, so it is left for the inner call too.'
    inner = text != s._args['s']
    if s.index == s.start and s.index == 1 and inner: return f'A new call now works on "{text}" only, so positions start again from 0 in this shorter text. Its first item starts at "{c}".'
    if s.index == s.start and s.index > 1 and text[s.index - 2] == ']': return f'Back in the call for the outer list, which goes on after its comma. The next item starts at "{c}".'
    if s.index == s.start:
        if c == '-': return 'The next item starts with a minus sign, which will be part of its number.'
        return f'A new item of this list starts at "{c}". It runs until the next comma at depth 0, or the closing bracket.'
    return f'The item grows to "{text[s.start:s.index + 1]}". No comma has ended it yet.'
scene(385, 'brute', view=view, start='if not s.startswith("[")',
      plan=['Not a list? It is one number', 'Cut the list at its own commas', 'Parse each piece with the same method'],
      intro='A list is its items separated by commas, and each item is again a number or a list. So cut the text into items and parse each one the same way. The catch: commas inside an inner list do not separate outer items.',
      steps=[step('depth+=1', plan=1, tone='info', title=lambda s: f'"[" at position {s.index}: one level deeper',
                  calc=lambda s: f'depth {s.depth}', say='An inner list opens. Until it closes, commas belong to it and are not cut here.'),
             step('depth-=1', plan=1, tone='info', title=lambda s: f'"]" at position {s.index}: back one level',
                  calc=lambda s: f'depth {s.depth}', say='The inner list is closed. The next comma at depth 0 separates items of this list again.'),
             step('elif char=="]"', plan=1, tone='info', where=lambda s: s.char not in '[],',
                  title=lambda s: f'Read "{s.char}" at position {s.index}',
                  say=lambda s: say385(s)),
             step('return int(s)', before=True, plan=0, tone='good', title=lambda s: f'"{s._call.s}" is a number',
                  calc=lambda s: f'value {int(s._call.s)}', say=lambda s: f'It does not start with "[", so there is nothing to cut. ' + ('The minus sign belongs to the number.' if s._call.s.startswith('-') else 'Convert it and hand it back.')),
             step('elif char=="," and depth==0', where=lambda s: s.char == ',' and s.depth > 0, plan=1, tone='info',
                  title=lambda s: f'Comma at position {s.index} is inside an inner list',
                  calc=lambda s: f'depth {s.depth}, not 0', say='Cutting here would split the inner list in half. It is left for the inner call to handle.'),
             step('answer.append(deserialize(s[start:index]))', before=True, plan=1, tone='move',
                  title=lambda s: f'Own comma: cut off "{s._call.s[s.start:s.index]}"',
                  calc=lambda s: f'characters {s.start} to {s.index - 1}', say=lambda s: f'This comma is at depth 0, so it really ends an item of this list. Parse "{s._call.s[s.start:s.index]}" before reading on.'),
             step('answer.append(deserialize(s[start:-1]))', before=True, expand=lambda s: ['last'], plan=2, tone='move',
                  title=lambda s: f'Last item: "{s._call.s[s.start:-1]}"',
                  say='No comma follows the final item. Whatever lies between the last cut and the closing bracket is parsed too.'),
             step('return answer', before=True, plan=2, tone='good', expand=lambda s: ['done'], title=lambda s: f'List finished: {show385(s.answer)}',
                  say=lambda s: f'Every item of "{s._call.s}" is parsed, so this call returns its list.')],
      facts=lambda s: [('depth', s.depth if s._phase == 'step' and s._call.s.startswith('[') and s._sub is None else None, 'info')],
      outro='Correct, but inner text is scanned once by every list around it and copied into new strings each time. Deeply nested input repeats that many times.')

def tree385(s):
    nodes, depth = [], len(s.stack or [])
    open_ids = []
    node = s.root
    def walk(v, parent, key, on):
        i = len(nodes)
        if isinstance(v, list):
            nodes.append([i, parent, 'list', 'plain'])
            if on is not None and on < depth:
                nodes[i][3] = 'active' if on == depth - 1 else 'info'
            for j, x in enumerate(v):
                walk(x, i, j, on + 1 if on is not None and j == len(v) - 1 and isinstance(x, list) else None)
        else:
            nodes.append([i, parent, fmt(v), 'good'])
    if node is not None: walk(node, None, 0, 0)
    return nary('Nested list built so far (orange: the open list on top)', nodes)
def view(s):
    text = s._args['s']; end = s._phase == 'end'; i = None if end or s._phase == 'start' else s.index
    return [array('Text, read once', list(text), ptr=[('now', i, 'active')], mark={j: 'done' for j in range(len(text) if end else i or 0)}),
            tree385(s)]
kind385 = lambda s: len(s.stack or [])
scene(385, 'fast', view=view, start='for index',
      plan=['"[": open a new list inside the top one', 'Digits and minus: grow the number', '"," or "]": store the number', '"]": close the top list'],
      intro='Read the text once. A "[" starts a list that stays open until its "]". The innermost open list is always the one receiving items, so keep the open lists on a stack.',
      steps=[step('stack.append(current)', plan=0, tone='info', title=lambda s: f'"[" opens a list, {len(s.stack)} now open',
                  say=lambda s: 'This is the outermost list, the one to return at the end.' if len(s.stack) == 1 else 'It is added to the list that was on top, then becomes the top itself. Items now go here.'),
             step('number+=char', plan=1, tone='move', title=lambda s: f'Read "{s.char}": number is "{s.number}"',
                  say=lambda s: ('A minus sign can only start a number. Keep it with the digits that follow.' if s.char == '-' else
                                 f'"{s.number}" may not be complete: the next character could be another digit.' if len(s.number) == 1 else
                                 f'"{s.char}" extends what was read before, giving "{s.number}" rather than two numbers.')),
             step('elif char in ",]"', plan=2, tone='info', where=lambda s: s.char == ',' and not s.number,
                  title='"," after a closed list: nothing to store',
                  say='No number is being built, because the item before this comma was a list. It was already placed when it opened.'),
             step('stack[-1].append(int(number))', plan=2, tone='good', title=lambda s: f'"{s.char}" ends the number {int(s.number)}',
                  calc=lambda s: f'store {int(s.number)} in the list on top',
                  say=lambda s: f'Only now is the number known to be complete. It belongs to the list opened {"first" if len(s.stack) == 1 else "most recently"}.'),
             step('stack.pop()', plan=3, tone='bad', title=lambda s: f'"]" closes a list, {len(s.stack)} still open',
                  say=lambda s: 'The outer list is closed too. Nothing more can be added anywhere.' if not s.stack else 'This inner list is complete. The one below it on the stack receives the following items again.')],
      facts=lambda s: [('stack', f'{len((s.stack or []))} entr' + ('y' if len((s.stack or [])) == 1 else 'ies'), 'info')] + ([('current', 'hidden')] if s._phase == 'step' else []),
      outro=lambda s: f'One pass built {show385(s._result)}. The stack remembers where to continue, so no text is ever copied or rescanned.')

# ---------------------------------------------------------------- 2187 Minimum Time to Complete Trips
def trips2187(s, t): return [t // p for p in s.time]
def panels2187(s, t, ptr, window=None, mark=None):
    done = None if t is None else trips2187(s, t)
    return [array('Trips each bus has finished by then', done or ['?'] * len(s.time), heads=[f'every {p}' for p in s.time], index=False,
                  mark={} if done is None else {i: 'good' if sum(done) >= s.totalTrips else 'info' for i in range(len(done))}),
            numline('Time (the answer is a moment in here)', 1, min(s.time) * s.totalTrips, ptr=ptr, window=window, mark=mark)]
def view(s):
    end = s._phase == 'end'
    t = None if s._phase == 'start' else s._result if end else s.candidate
    mark = {} if t is None else {v: 'good' if sum(trips2187(s, v)) >= s.totalTrips else 'bad' for v in range(1, t + 1)}
    return panels2187(s, t, [('answer' if end else 'candidate', t, 'good' if end else 'active')], mark=mark)
def say2187(s):
    t = s.candidate
    who = [p for p in s.time if t % p == 0]
    if s.trips >= s.totalTrips: return f'{s.trips} trips reaches the {s.totalTrips} needed, and every earlier moment fell short. This is the first such time.'
    if not who: return f'No bus returns at exactly time {t}, so the total cannot have moved since time {t - 1}.' if t > 1 else 'No bus has had time to finish a trip yet.'
    return f'At time {t} the bus{"es" if len(who) > 1 else ""} taking {" and ".join(map(str, who))} finish{"" if len(who) > 1 else "es"} a trip. Still {s.totalTrips - s.trips} short.'
scene(2187, 'brute', view=view, start='for candidate',
      plan=['Try time 1, 2, 3, …', 'Add up the trips finished by then', 'First time with enough trips wins'],
      intro=lambda s: f'Buses run side by side, and a bus taking p time units has finished "time ÷ p, rounded down" trips. Find the earliest time when all buses together reach {s.totalTrips} trips.',
      steps=[step('if trips>=totalTrips', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Time {s.candidate}: {s.trips} trip{"" if s.trips == 1 else "s"}',
                  calc=lambda s: ' + '.join(map(str, trips2187(s, s.candidate))) + f' = {s.trips}', say=say2187)],
      facts=lambda s: [('totalTrips', s._args['totalTrips'], 'alt')],
      outro=lambda s: f'The answer is {s._result}, reached after {s._result} separate checks. The total never goes down as time passes, so most of those checks were avoidable.')

def view(s):
    end = s._phase == 'end'; hi = min(s.time) * s.totalTrips
    t = None if s._phase == 'start' else s._result if end else s.candidate
    l = s.left if s.left is not None else 1; r = s.right if s.right is not None else hi
    mark, a, b = {}, 1, hi
    while a < b and t is not None:
        m = (a + b) // 2; ok = sum(trips2187(s, m)) >= s.totalTrips; mark[m] = 'good' if ok else 'bad'
        if m == t and not end: break
        a, b = (a, m) if ok else (m + 1, b)
    return panels2187(s, t, [('answer', t, 'good')] if end else [('left', l, 'info'), ('right', r, 'alt')], None if end else (l, r), mark)
trip_calc = lambda s: ' + '.join(map(str, trips2187(s, s.candidate))) + f' = {s.trips}'
scene(2187, 'fast', view=view, start='while left<right',
      plan=['Check the middle time', 'Enough trips: answer is this or earlier', 'Too few: answer is strictly later'],
      intro=lambda s: f'More time never means fewer trips, so there is one moment where "not enough" turns into "enough". The fastest bus alone reaches {s.totalTrips} trips by time {min(s.time) * s.totalTrips}, so search from 1 to there.',
      steps=[step('trips=sum', plan=0, tone='info', title=lambda s: f'Time {s.candidate}: {s.trips} trips', calc=trip_calc,
                  say=lambda s: f'{s.candidate} is the middle of {s.left} to {s.right}. One division per bus gives the total, without simulating the moments before it.'),
             step('right=candidate', plan=1, tone='good', title=lambda s: f'Enough by {s.candidate}: right moves to {s.right}',
                  calc=lambda s: f'{s.trips} ≥ {s.totalTrips}',
                  say=lambda s: f'{s.candidate} works but may not be the earliest. Every later time also works and cannot be the minimum, so drop all after {s.candidate}.'),
             step('left=candidate+1', plan=2, tone='bad', title=lambda s: f'Short at {s.candidate}: left moves to {s.left}',
                  calc=lambda s: f'{s.trips} < {s.totalTrips}',
                  say=lambda s: f'Even by time {s.candidate} only {s.trips} trips are done. Earlier times can only have fewer, so all of them are out.')],
      facts=lambda s: [('totalTrips', s._args['totalTrips'], 'alt')],
      outro=lambda s: f'Left and right meet at {s._result}. Five checks covered {min(s.time) * s.totalTrips} possible times.')

# ---------------------------------------------------------------- 47 Permutations II
def view(s):
    n = len(s.nums); end = s._phase == 'end'
    order = None
    if s._phase == 'step':
        from itertools import permutations
        order = list(permutations(range(n)))[s._n - 1]
    letters = []
    for i, x in enumerate(s.nums): letters.append('ABCDEF'[list(s.nums[:i]).count(x)] if list(s.nums).count(x) > 1 else '')
    kept = [' '.join(map(str, p)) for p in sorted(s.unique or [])]
    cur = ' '.join(str(s.nums[i]) for i in order) if order else None
    return [array('This ordering (A and B tell the equal numbers apart)', [f'{s.nums[i]}{letters[i]}' for i in order or range(n)], index=False,
                  mark={j: 'active' for j in range(n)} if order else {}),
            chips('Different orderings kept', kept, mark={i: 'good' for i in range(len(kept))} if end else {kept.index(cur): 'good' if len(s.unique) > len((s._prev.unique if s._prev else None) or []) else 'bad'} if cur in kept else {}, empty='none yet')]
new47 = lambda s: len(s.unique) > len((s._prev.unique or []) if s._prev else [])
scene(47, 'brute', view=view, start='for choices',
      plan=['Generate every ordering of the positions', 'Put each one in a set', 'The set silently drops repeats'],
      intro='The list has two equal numbers. The direct way: order the positions in every possible way, as if all numbers were different, and let a set remove the orderings that look the same.',
      steps=[step('unique.add(choices)', plan=lambda s: 1 if new47(s) else 2, tone=lambda s: 'good' if new47(s) else 'bad',
                  title=lambda s: f'{" ".join(map(str, s.choices))}: ' + ('new' if new47(s) else 'seen before'),
                  calc=lambda s: f'{s._n} generated, {len(s.unique)} different',
                  say=lambda s: (f'No earlier ordering reads {" ".join(map(str, s.choices))}, so the set keeps it.' if new47(s) else
                                 f'It differs from an earlier one only in which copy of 1 came first. The work to build it is wasted.'))],
      outro=lambda s: f'{len(s._result)} different orderings out of 6 generated. With many repeated numbers almost everything generated is thrown away.')

text47 = lambda p: ' '.join(map(str, p))
def view(s):
    counts = s.counts or {}
    return [calltree('Partial orderings tried (each box is the path so far)', s, name=lambda c: text47(c.path) or 'empty', only='backtrack'),
            mapping('Copies still unused', counts, mark={s.number: 'bad' if s._branch and counts[s.number] == 0 else 'active'} if s.number in counts and s._phase == 'step' else {}),
            chips('Orderings saved', [text47(p) for p in s.answer or []], mark={i: 'good' for i in range(len(s.answer or []))} if s._phase == 'end' else {}, side=True, empty='none yet')]
def undo47(s): return f'Take {s.number} back'
scene(47, 'fast', view=view, start='backtrack()',
      routine={'for number in sorted': 'counts the copies once before the search; the table of unused copies shows the result'},
      plan=['Offer each different value once per slot', 'Use up one copy and go deeper', 'Full length: save the ordering', 'Give the copy back, try the next value'],
      intro='Count the copies of each value instead of treating positions as different. Each slot then offers every value at most once, so the same ordering can never be built twice.',
      steps=[step('if len(path)==len(nums)', where=lambda s: bool(s._call.path), plan=1, tone='move',
                  title=lambda s: f'Put {s.path[-1]} in slot {len(s.path)}',
                  calc=lambda s: f'path: {text47(s.path)}',
                  say=lambda s: (f'One copy of {s.path[-1]} is used. {s.counts[s.path[-1]]} remain{"s" if s.counts[s.path[-1]] == 1 else ""} for later slots.')),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Save {text47(s.path)}',
                  say=lambda s: f'All {len(s.nums)} slots are filled. This is saved ordering number {len(s.answer)}, and no other branch can produce it.'),
             step('if counts[number]==0', where=lambda s: s._branch, plan=0, tone='bad',
                  title=lambda s: f'No {s.number} left for slot {len(s.path) + 1}',
                  calc=lambda s: f'copies of {s.number}: 0',
                  say=lambda s: f'After {text47(s.path)}, every {s.number} is already used, so this choice does not exist here.'),
             step('counts[number]+=1', plan=3, tone='info', title=undo47,
                  calc=lambda s: f'path: {text47(s.path) or "empty"}',
                  say=lambda s: f'Everything starting with {text47(list(s.path) + [s.number])} has been explored. Undo it so slot {len(s.path) + 1} can offer the next value.')],
      facts=lambda s: [('answer', f'{len((s.answer or []))} entr' + ('y' if len((s.answer or [])) == 1 else 'ies'), 'info')],
      outro=lambda s: f'Exactly {len(s._result)} orderings were built, one per answer, with no set and no filtering.')

# ---------------------------------------------------------------- 93 Restore IP Addresses
def saved_count(s):
    n = len(s.answer or []) + int(s._phase == 'step' and bool(s._branch))
    return ('answer', f'{n} entr' + ('y' if n == 1 else 'ies'), 'good')
example(93, {'s': '256010'}, ['2.5.60.10', '2.56.0.10', '25.6.0.10', '25.60.1.0'])
def why93(p):
    if len(p) > 3: return 'has more than 3 digits'
    if len(p) > 1 and p[0] == '0': return 'starts with a zero'
    if int(p) > 255: return 'is over 255'
    return None
def parts93(text, parts):
    mark, i = {}, 0
    for k, p in enumerate(parts):
        for _ in p: mark[i] = ['info', 'alt', 'pink', 'active'][k]; i += 1
    return mark
def view(s):
    text = s._args['s']; live = s._phase == 'step'
    parts = list(s.pieces) if live else []
    mark = parts93(text, parts)
    bad = next((p for p in parts if why93(p)), None)
    if bad:
        start = sum(map(len, parts[:parts.index(bad)]))
        for j in range(start, start + len(bad)): mark[j] = 'bad'
    found = list(s.answer or [])
    if live and s._branch: found.append('.'.join(parts))
    return [array('Digits, one colour per part', list(text), mark=mark),
            chips('The four parts', parts, mark={i: 'bad' if why93(p) else 'good' for i, p in enumerate(parts)}, empty='all 10 splits tried' if s._phase == 'end' else 'no split yet'),
            chips('Valid addresses', found, empty='none yet')]
def say93(s):
    bad = next((p for p in s.pieces if why93(p)), None)
    if s._branch: return f'All four parts lie in 0 to 255 with no leading zero, so {".".join(s.pieces)} is kept.'
    extra = sum(1 for p in s.pieces if why93(p)) - 1
    return f'"{bad}" {why93(bad)}, so the whole split is rejected' + (f' ({extra} more bad part{"s" if extra > 1 else ""}).' if extra else '.')
def gap93(s):
    if any(src.startswith('for a ') for src, _ in s._gap):
        return 'A second dot after digit 5, or a first dot after digit 4 or 5, leaves no room for the rest, so there is no split to test.'
    return 'A second dot after digit 5 leaves no place for the third dot, so there is no split to test there.'
scene(93, 'brute', view=view, start='for a', gap=gap93,
      plan=['Choose where the three dots go', 'Check all four parts', 'Keep the split if every part is valid'],
      intro=lambda s: f'An address is 4 numbers from 0 to 255, written without extra leading zeros. Place 3 dots into "{s.s}" in every possible way and test each result.',
      steps=[step('if all(', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: '.'.join(s.pieces) + (' is valid' if s._branch else ' is not valid'),
                  calc=lambda s: f'dots after digits {s.a}, {s.b}, {s.c}', say=say93)],
      facts=lambda s: [saved_count(s)],
      outro=lambda s: f'{len(s._result)} addresses from 10 splits. Each split is built in full before testing, so the same bad part, such as "01", is rejected in more than one split.')

def view(s):
    text = s._args['s']; live = s._phase == 'step'
    path = list(s.path or []) if live else []
    mark = parts93(text, path)
    start = sum(map(len, path))
    if live and s._sub is None and s.piece is not None and s._branch and why93(s.piece) and s._call and start == s._call.start:
        for j in range(start, start + len(s.piece)): mark[j] = 'bad'
    return [array('Digits, one colour per chosen part', list(text), mark=mark),
            calltree('Parts chosen, level by level (✓ = saved address)', s, name=lambda c: c.path[-1] if c.path else 'start', only='backtrack',
                     result=lambda c: ('✓', 'good') if len(c.path) == 4 and sum(map(len, c.path)) == len(s._args['s']) else None)]
left93 = lambda s: len(s.s) - sum(map(len, s.path))
def dead93(s):
    slots, left = 4 - len(s.path), left93(s)
    return left != 0 if not slots else not slots <= left <= 3 * slots
def say93f(s):
    slots, left, sofar = 4 - len(s.path), left93(s), '.'.join(s.path)
    if not slots:
        return f'Four valid parts use every digit, so this address is kept.' if not left else f'{sofar} leaves {left} digit{"s" if left > 1 else ""} unused. Back up.'
    if left > 3 * slots: return f'{slots} more part{"s" if slots > 1 else ""} hold at most {3 * slots} digits, but {left} remain.'
    if left < slots: return f'{slots} more part{"s need" if slots > 1 else " needs"} at least {slots} digit{"s" if slots > 1 else ""}, but {left} remain{"s" if left == 1 else ""}.'
    if len(s.path) == 1: return f'"{sofar}" is valid, and {left} digits can still fill 3 parts.'
    return f'So far {sofar}. The rest can still fill {"the last part" if slots == 1 else f"{slots} parts"}.'
scene(93, 'fast', view=view, start='backtrack(0)',
      plan=['Choose the next part, 1 to 3 digits', 'Stop if it has a bad value', 'Stop if the digits cannot fit', 'Four full parts: save'],
      intro='Build the address part by part. A bad part, or an impossible number of digits left, ends the branch before any split behind it is built.',
      steps=[step('if not slots', where=lambda s: bool(s._call.path), plan=lambda s: 3 if len(s.path) == 4 else 2 if dead93(s) else 0,
                  tone=lambda s: 'bad' if dead93(s) else 'good' if len(s.path) == 4 else 'move',
                  title=lambda s: f'Save {".".join(s.path)}' if len(s.path) == 4 and not dead93(s) else f'Part {len(s.path)} is "{s.path[-1]}"' + (': dead end' if dead93(s) else ''),
                  calc=lambda s: f'{left93(s)} digit{"" if left93(s) == 1 else "s"} left, {4 - len(s.path)} part{"" if 4 - len(s.path) == 1 else "s"} to go',
                  say=say93f),
             step('if len(piece)!=length', where=lambda s: s._branch, plan=2, tone='bad',
                  title=lambda s: f'No {s.length}-digit part after {".".join(s.path)}',
                  calc=lambda s: f'{len(s.s) - s.start} digit{"" if len(s.s) - s.start == 1 else "s"} remain{"s" if len(s.s) - s.start == 1 else ""}, {s.length} needed',
                  say=lambda s: f'After {".".join(s.path)}, only "{s.s[s.start:]}" is left to cut from, too short for {s.length} digits.' + (' A longer part cannot fit either.' if s.length < 3 else ' This level is finished.')),
             step('if (length>1 and piece[0]=="0")', where=lambda s: s._branch, plan=1, tone='bad',
                  title=lambda s: f'"{s.piece}" {why93(s.piece)}',
                  calc=lambda s: f'after {".".join(s.path)}' if s.path else 'as the first part',
                  say=lambda s: ('Only a lone "0" may start with zero. Longer parts here would start with it too.' if s.piece[0] == '0' and len(s.piece) > 1 else
                                 f'Over 255, and already 3 digits, the longest allowed. This level is finished.'))],
      outro=lambda s: f'{len(s._result)} addresses. A bad part or an impossible remainder stops a branch before the rest is built. Those branches were never explored.')

# ---------------------------------------------------------------- 216 Combination Sum III
example(216, {'k': 3, 'n': 8}, [[1, 2, 5], [1, 3, 4]])
plus216 = lambda xs: ' + '.join(map(str, xs))
def view(s):
    live = s._phase == 'step'
    sub = list(s.subset or []) if live else []
    ok = live and sum(sub) == s.n
    found = list(s.answer or []) + ([sub] if ok else [])  # this frame is taken just before the set is stored
    return [array('Numbers 1 to 9: the highlighted ones are in this set', list(range(1, 10)), index=False, mark={x - 1: 'good' if ok else 'active' for x in sub}),
            chips('Sets with the right sum', [plus216(a) for a in found], empty='none yet')]
def gap216(s):
    return f'The patterns in between do not switch on exactly {s.k} numbers, so no sum was taken.'
scene(216, 'brute', view=view, start='for mask', condense=(9, 3), gap=gap216,
      plan=['Walk every on/off pattern of 1 to 9', 'Keep only patterns with k numbers', 'Keep those whose sum is right'],
      intro=lambda s: f'Choose {s.k} different numbers from 1 to 9 that add to {s.n}. The direct way: look at all 512 subsets and filter them by size, then by sum.',
      steps=[step('if sum(subset)==n', plan=2, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{plus216(s.subset)} = {sum(s.subset)}',
                  say=lambda s: (f'Right size and right sum, so this set is saved.' if s._branch else
                                 f'Three numbers, but the sum is {abs(sum(s.subset) - s.n)} {"above" if sum(s.subset) > s.n else "below"} {s.n}.'))],
      facts=lambda s: [('k', s._args['k'], 'alt'), ('n', s._args['n'], 'alt'), ('mask', picks(s.mask or 0, 1), 'info'), saved_count(s)],
      outro=lambda s: f'{len(s._result)} sets. All 84 triples were summed, including ones like 7 + 8 + 9 that were hopeless from their first two numbers.')

def view(s):
    mark = {x - 1: 'active' for x in (s.path or [])} if s._phase == 'step' else {}
    if s._phase == 'step' and s._branch and s.number is not None and s.number > (s.remaining or 0) and s.number > max(s.path or [0]):
        mark.update({x - 1: 'bad' for x in range(s.number, 10)})
    return [array('Numbers 1 to 9 (red: too large to pick)', list(range(1, 10)), index=False, mark=mark),
            calltree('Choices made, level by level (✓ = saved)', s, name=lambda c: c.path[-1] if c.path else 'start', only='backtrack',
                     result=lambda c: ('✓', 'good') if len(c.path) == s.k and c.remaining == 0 else None)]
def say216(s):
    r, left = s.remaining, s.k - len(s.path)
    if not left:
        return f'{s.k} numbers add exactly to the target.' if r == 0 else f'No slot is left but {r} is still missing. Back up.'
    if r <= s.path[-1]: return f'The next number must be bigger than {s.path[-1]}, yet only {r} is missing. This branch cannot succeed.'
    return f'{left} more number{"s" if left > 1 else ""} must add to {r}, all bigger than {s.path[-1]}.'
scene(216, 'fast', view=view, start='backtrack(1,n)',
      gap=lambda s: f'In one branch, {s._gap[0][1]["number"]} was already more than what was missing, so that loop stopped without adding it.',
      plan=['Pick numbers in increasing order', 'A number above what is left: stop', 'Full size and nothing left: save'],
      intro=lambda s: f'Build the set one number at a time, always larger than the last, so each set appears once. Track how much of {s.n} is still missing and give up as soon as it cannot be met.',
      steps=[step('if len(path)==k', where=lambda s: bool(s._call.path), plan=lambda s: 2 if len(s.path) == s.k else 0,
                  tone=lambda s: 'bad' if len(s.path) == s.k and s.remaining else 'move',
                  title=lambda s: f'Choose {s.path[-1]}: {s.remaining} still missing',
                  calc=lambda s: f'{s.n} − {"(" + plus216(s.path) + ")" if len(s.path) > 1 else s.path[0]} = {s.remaining}', say=say216),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Save {plus216(s.path)}',
                  calc=lambda s: f'{plus216(s.path)} = {s.n}', say=lambda s: f'Set number {len(s.answer)}. Its numbers were picked in rising order, so no reordering of it will ever be built.'),
             step('if number>remaining', where=lambda s: s._branch and s.number > max(s.path or [0]) and list(s.path) != [2, 6], plan=1, tone='bad',
                  title=lambda s: f'{s.number} is more than the {s.remaining} missing',
                  calc=lambda s: f'after {plus216(s.path)}' if s.path else 'at the first slot',
                  say=lambda s: (f'After {plus216(s.path)}, ' if s.path else 'At the first slot, ') + f'every number past {s.number} is bigger still, so none of them is tried either.')],
      facts=lambda s: [('start', 'hidden'), ('answer', f'{len(s.answer or [])} entr' + ('y' if len(s.answer or []) == 1 else 'ies'), 'good')],
      outro=lambda s: f'{len(s._result)} sets. Branches died as soon as the next number was too large, long before reaching all 84 triples.')

# ---------------------------------------------------------------- 1353 Maximum Number of Events That Can Be Attended
names1353 = 'ABCDEF'
def brute1353(events):
    """Every moment of the brute method: (row, kind, day, days taken so far)."""
    order = sorted(events, key=lambda e: e[1]); taken, out = {}, []
    for i, (a, b) in enumerate(order):
        d = a
        while d in taken.values() and d <= b:
            d += 1; out.append((i, 'skip', d - 1, dict(taken)))
        if d <= b: taken[i] = d; out.append((i, 'take', d, dict(taken)))
        else: out.append((i, 'miss', d, dict(taken)))
    return order, out
def fast1353(events):
    import heapq
    order = sorted(events); heap, out, taken, lost = [], [], {}, set()
    i = day = 0
    while i < len(order) or heap:
        if not heap: day = max(day, order[i][0])
        while i < len(order) and order[i][0] <= day:
            heapq.heappush(heap, (order[i][1], i)); out.append((i, 'open', day, dict(taken), set(lost), sorted(heap))); i += 1
        while heap and heap[0][0] < day:
            _, j = heapq.heappop(heap); lost.add(j); out.append((j, 'lost', day, dict(taken), set(lost), sorted(heap)))
        if heap:
            _, j = heapq.heappop(heap); taken[j] = day; out.append((j, 'take', day, dict(taken), set(lost), sorted(heap))); day += 1
    return order, out
def grid1353(label, order, taken, lost=(), now=None, day=None, tried=None, shown=None):
    last = max(e for _, e in order)
    rows, mark = [], {}
    for r, (a, b) in enumerate(order):
        row = []
        for d in range(1, last + 1):
            inside = a <= d <= b
            row.append('✓' if taken.get(r) == d else '·' if inside else '')
            if inside: mark[r, d - 1] = 'bad' if r in lost else 'done' if r in taken else 'info' if shown is None or r in shown else None
        rows.append(row)
    for r, d in taken.items(): mark[r, d - 1] = 'good'
    if now is not None and day is not None and 1 <= day <= last and taken.get(now) != day: mark[now, day - 1] = 'bad' if tried == 'bad' else 'active'
    return grid(label, rows, mark=mark, rows_head=[f'{names1353[r]}: days {a}–{b}' for r, (a, b) in enumerate(order)], cols_head=[f'day {d}' for d in range(1, last + 1)])
def view(s):
    order, moments = brute1353(s.events)
    now, kind, day, taken, lost = None, None, None, {}, set()
    if s._phase == 'end': now, kind, day, taken = moments[-1]; now = None
    elif s._phase == 'step': now, kind, day, taken = moments[s._n - 1]
    lost = {i for i, k, *_ in moments[:len(moments) if s._phase == 'end' else s._n] if k == 'miss'}
    return [grid1353('Events, earliest last day first (✓ = day attended)', order, taken, lost, now, day, 'bad' if kind == 'skip' else None, shown=set(taken))]
m1353 = lambda s: brute1353(s.events)[1][s._n - 1]
scene(1353, 'brute', view=view, start='for start,end',
      plan=['Handle events by earliest last day', 'Try its days from the first one', 'Take the first free day, if any'],
      intro='One event per day, and an event can be attended on any single day inside its range. Serve the event that expires soonest first, and give it the earliest day still free.',
      steps=[step('day+=1', plan=1, tone='bad', title=lambda s: f'Day {s.day - 1} is taken' + (f', try day {s.day}' if s.day <= s.end else f': no day left for {names1353[m1353(s)[0]]}'),
                  calc=lambda s: f'event {names1353[m1353(s)[0]]}',
                  say=lambda s: f'Another event already uses day {s.day - 1}. Event {names1353[m1353(s)[0]]} lasts until day {s.end}, so ' + ('a later day may still work.' if s.day <= s.end else 'no day is left to try.')),
             step('attended.add(day)', plan=2, tone='good', title=lambda s: f'Attend {names1353[m1353(s)[0]]} on day {s.day}',
                  calc=lambda s: f'{len(s.attended)} attended',
                  say=lambda s: f'Day {s.day} is the earliest free day in {s.start}–{s.end}. Using the earliest one leaves later days for events that run longer.'),
             step('if day<=end', where=lambda s: not s._branch, plan=2, tone='bad', title=lambda s: f'Event {names1353[m1353(s)[0]]} has to be missed',
                  say=lambda s: (f'Its only day, {s.start}, is' if s.start == s.end else f'Every day from {s.start} to {s.end} is') + ' already used by events that had to be served no later than this one.')],
      outro=lambda s: f'{s._result} events. Stepping through taken days one by one repeats the same walk for every later event, which gets slow with long ranges.')

def view(s):
    order, moments = fast1353(s.events)
    taken, lost, heap, now, kind, day, seen = {}, set(), [], None, None, None, set()
    if s._phase != 'start':
        n = len(moments) if s._phase == 'end' else s._n
        now, kind, day, taken, lost, heap = moments[n - 1]
        seen = {m[0] for m in moments[:n] if m[1] == 'open'}
    if s._phase == 'end': now = None
    return [grid1353('Events, earliest first day first (✓ = day attended)', order, taken, lost, now if kind != 'lost' else None, day, shown=seen),
            chips('Heap of last days, soonest first (letter = whose day it is)', [f'day {e} ({names1353[i]})' for e, i in heap], mark={0: 'info'} if heap else {}, empty='none')]
m1353f = lambda s: fast1353(s.events)[1][s._n - 1]
def say1353t(s):
    me, heap, day = m1353f(s)[0], m1353f(s)[5], s.day - 1
    head = f'{names1353[me]} ends on day {s.end}, the soonest of the open events. '
    if not heap: return head + 'Nothing else is waiting today.'
    due = [names1353[i] for e, i in heap if e == day]
    if due: return head + f'{" and ".join(due)} also end{"s" if len(due) == 1 else ""} today, so {"it" if len(due) == 1 else "they"} will be lost: only one event fits in a day.'
    return head + 'Every event still waiting ends later than today, so it keeps a chance.'
def say1353(s):
    me, heap = m1353f(s)[0], m1353f(s)[5]
    front = heap[0][1]
    if len(heap) == 1: return f'Its first day has arrived and nothing else is waiting, so {names1353[me]} is alone among the open events.'
    if front == me: return f'{names1353[me]} ends soonest of the {len(heap)} open events, so it goes to the front of the line.'
    if heap[0][0] < s.day: return f'{names1353[me]} joins the open events. {names1353[front]} is still at the front although its last day, {heap[0][0]}, has passed, so it has to be cleared out next.'
    return f'{names1353[me]} joins the open events behind {names1353[front]}, which ends on day {heap[0][0]} and so is more urgent or equal.'
scene(1353, 'fast', view=view, start='while index<len(events)',
      plan=['Open every event that has started', 'Discard open events that expired', 'Attend the one ending soonest', 'Go to the next day'],
      intro='Walk through the days instead of the events. On each day, the events already started and not yet expired compete, and the one that ends soonest has the fewest chances left, so take it.',
      steps=[step('heapq.heappush', plan=0, tone='info', title=lambda s: f'Day {s.day}: event {names1353[m1353f(s)[0]]} opens',
                  calc=lambda s: f'it lasts until day {s.events[s.index][1]}',
                  say=lambda s: say1353(s)),
             step('heapq.heappop(heap)', before=True, where=lambda s: s.heap[0] < s.day, plan=1, tone='bad', title=lambda s: f'Day {s.day}: one open event has expired',
                  calc=lambda s: f'last day {s.heap[0]} is before day {s.day}',
                  say='It waited behind events that ended no later, and its range is now over. It can never be attended.'),
             step('day+=1', plan=2, tone='good', title=lambda s: f'Day {s.day - 1}: attend {names1353[m1353f(s)[0]]}',
                  calc=lambda s: f'{s.answer} attended',
                  say=say1353t)],
      facts=lambda s: [('heap', f'{len(m1353f(s)[5])} entr' + ('y' if len(m1353f(s)[5]) == 1 else 'ies'), 'info'), ('day', s.day - 1 if m1353f(s)[1] == 'take' else s.day, 'active'), ('end', s.end if m1353f(s)[1] == 'take' else '–', 'info')] if s._phase == 'step' else [],
      outro=lambda s: f'{s._result} events. Each was opened once and removed once from a heap, so no day was ever searched again and again.')

# ---------------------------------------------------------------- 1642 Furthest Building You Can Reach
example(1642, {'heights': [4, 2, 5, 3, 9, 14, 12], 'bricks': 5, 'ladders': 1}, 4)
def city1642(s, at, reach, ladder, brick, blocked=None):
    mark = {i: 'done' for i in range(reach + 1)} if reach is not None else {}
    for i in ladder: mark[i] = 'good'
    for i in brick: mark[i] = 'alt'
    if blocked is not None: mark[blocked] = 'bad'
    ptr = [(n, i, t) for n, i, t in at]
    return bars('Building heights (green: ladder climb, purple: brick climb)', s.heights, ptr=ptr, mark=mark)
def climbs1642(s, upto):
    return [(i, s.heights[i] - s.heights[i - 1]) for i in range(1, upto + 1) if s.heights[i] > s.heights[i - 1]]
def view(s):
    end = s._phase == 'end'; i = None if s._phase == 'start' else s.index
    if i is None: return [city1642(s, [('start', 0, 'info')], None, [], [], None), chips('Climbs so far, largest first', [], empty='none yet')]
    ranked = sorted(climbs1642(s, i), key=lambda c: -c[1])
    fail = sum(d for _, d in ranked[s.ladders:]) > s.bricks
    lad = [j for j, _ in ranked[:s.ladders]]; br = [j for j, _ in ranked[s.ladders:]]
    return [city1642(s, [('answer', s._result, 'good')] if end else [('here', i, 'bad' if fail else 'active')], i - 1 if fail else i, lad, br if not fail else br, i if fail else None),
            chips('Climbs so far, largest first', [f'+{d} ladder' if k < s.ladders else f'+{d} bricks' for k, (_, d) in enumerate(ranked)],
                  mark={k: 'good' if k < s.ladders else 'alt' for k in range(len(ranked))}, empty='none yet')]
scene(1642, 'brute', view=view, start='for index',
      plan=['Step to the next building', 'Give ladders to the largest climbs', 'Bricks must pay for all the rest'],
      intro=lambda s: f'Climbing needs bricks equal to the height gained, or one ladder for any height. With {s.bricks} bricks and {s.ladders} ladder, how far can we get? For each new building, re-plan from scratch.',
      steps=[step('needed=sum', plan=lambda s: 0 if s.difference <= 0 else 2, tone=lambda s: 'bad' if s.needed > s.bricks else 'good',
                  title=lambda s: f'Building {s.index}: ' + (f'climb {s.difference}' if s.difference > 0 else 'no climb'),
                  calc=lambda s: f'bricks needed {s.needed} {">" if s.needed > s.bricks else "≤"} {s.bricks}',
                  say=lambda s: (('Going down or level is free. There is no climb to plan for yet.' if not s.climbs else f'Going down or level is free. The plan for the {len(s.climbs)} earlier climb{"s" if len(s.climbs) != 1 else ""} is unchanged.') if s.difference <= 0 else
                                 f'Even with the ladder on the largest climb, the others cost {s.needed}. Building {s.index} is out of reach.' if s.needed > s.bricks else
                                 f'The single climb takes the ladder, so no bricks are spent.' if len(s.climbs) <= s.ladders else
                                 f'The ladder goes to the climb of {s.ranked[0]}; bricks pay {s.needed} for the rest.'))],
      facts=lambda s: [('bricks', s.bricks, 'alt'), ('ladders', s.ladders, 'good'), ('ranked', 'hidden'), ('index', 'hidden')],
      outro=lambda s: f'The furthest building is {s._result}. All earlier climbs were sorted again at every building, although only one new climb was added each time.')

def view(s):
    end = s._phase == 'end'; i = None if s._phase == 'start' else s.index
    if i is None: return [city1642(s, [('start', 0, 'info')], None, [], [], None), chips('Climbs holding a ladder', [], empty='none yet')]
    cl = climbs1642(s, i)
    held = list(s.heap or [])
    need = sum(sorted((d for _, d in cl), reverse=True)[s.ladders:])
    fail = need > s._args['bricks']
    pool = list(held); lad = []
    for j, d in cl:
        if d in pool: pool.remove(d); lad.append(j)
    br = [j for j, _ in cl if j not in lad]
    return [city1642(s, [('answer', s._result, 'good')] if end else [('here', i, 'bad' if fail else 'active')], i - 1 if fail else i, lad, br, i if fail else None),
            chips('Climbs holding a ladder', [f'+{d}' for d in sorted(held)], mark={k: 'good' for k in range(len(held))}, empty='none')]
scene(1642, 'fast', view=view, start='for index',
      plan=['Give each new climb a ladder', 'Too many: smallest ladder climb pays bricks', 'Bricks below zero: stop'],
      intro='Ladders belong on the largest climbs, but later climbs are unknown. So lend a ladder to every climb, and when ladders run out, take back the one on the smallest climb and pay that one in bricks.',
      steps=[step('if difference<=0', where=lambda s: s._branch, plan=0, tone='move', title=lambda s: f'Building {s.index}: no climb',
                  calc=lambda s: f'{s.heights[s.index - 1]} → {s.heights[s.index]}',
                  say='Stepping down costs nothing, so neither ladders nor bricks change.'),
             step('heapq.heappush', plan=0, tone='info', title=lambda s: f'Building {s.index}: climb {s.difference}, try a ladder',
                  calc=lambda s: f'{len(s.heap)} climb{"s want" if len(s.heap) > 1 else " wants"} {s.ladders} ladder',
                  say=lambda s: 'A ladder is free, so use it for now.' if len(s.heap) <= s.ladders else f'There is now one more climb than ladders. The cheapest of them should be paid in bricks.'),
             step('bricks-=', plan=lambda s: 1, tone=lambda s: 'bad' if s.bricks < 0 else 'move',
                  title=lambda s: f'Pay the climb of {s._prev.bricks - s.bricks if s._prev and s._prev.bricks is not None else s._args["bricks"] - s.bricks} in bricks',
                  calc=lambda s: f'bricks left: {fmt(s.bricks)}',
                  say=lambda s: (f'It was the smallest climb holding a ladder, so bricks lose the least. The ladder stays on the climb of {s.heap[0]}.' if s.bricks >= 0 else
                                 f'Even the cheapest choice overdraws the bricks. Building {s.index} cannot be reached, so the answer is {s.index - 1}.'))],
      facts=lambda s: [('bricks', s.bricks, 'alt'), ('ladders', s.ladders, 'good')],
      outro=lambda s: f'The answer is {s._result}. Each climb entered the heap once and the choice was repaired in place, never re-sorted.')

# ---------------------------------------------------------------- 1801 Number of Orders in the Backlog
example(1801, {'orders': [[10, 5, 0], [15, 2, 1], [25, 1, 1], [30, 4, 0], [10, 3, 1]]}, 3)
side1801 = ['buy', 'sell']
def view1801(s, order):
    live = s._phase == 'step'
    cur = next((i for i, o in enumerate(s.orders) if o[0] == s.price and o[2] == s.kind), None) if live else None
    buys = [list(x) for x in s.buys or []]; sells = [list(x) for x in s.sells or []]
    if buys and buys[0][0] < 0:  # the heap stores buy prices negated, to keep the highest on top
        buys = sorted(([-k, a] for k, a in buys), reverse=True); sells = sorted(sells)
    best_b = max(range(len(buys)), key=lambda i: buys[i][0]) if buys else None
    best_s = min(range(len(sells)), key=lambda i: sells[i][0]) if sells else None
    return [ops('Orders, one at a time (amount @ price)', [f'{side1801[k]} {a} @ {p}' for p, a, k in s.orders], current=cur if live else (len(s.orders) if s._phase == 'end' else None)),
            chips(f'Waiting buys, {order} (best: highest price)', [f'{a} @ {p}' for p, a in buys], mark={best_b: 'info'} if buys else {}, empty='none'),
            chips(f'Waiting sells, {order} (best: lowest price)', [f'{a} @ {p}' for p, a in sells], mark={best_s: 'alt'} if sells else {}, empty='none')]
other1801 = lambda s: side1801[1 - s.kind]
fill_title = lambda s: f'Trade {s.filled} at price {s.other_price}'
def looked1801(s, heap, gone=0):
    """How this method found the best waiting order: a search for one, the top of a heap for the other."""
    if heap: return f'It sat on top of the {other1801(s)} heap. '
    n = len(s.sells if s.kind == 0 else s.buys) + gone
    return f'Found by reading through all {n} waiting {other1801(s)}s. ' if n > 1 else f'Only one {other1801(s)} is waiting, so it is the best. '
def nocross(s): return (f'The best sell asks {s.other_price}, more than this buyer pays.' if s.kind == 0 else f'The best buyer offers {s.other_price}, less than this seller asks.') + ' No other one can be better.'
rest_say = lambda s: (f'There is no {other1801(s)} waiting to match, so ' if not (s.sells if s.kind == 0 else s.buys) else 'No price agrees, so ') + f'{s.amount} unit{"s" if s.amount > 1 else ""} {"wait" if s.amount > 1 else "waits"} in the {side1801[s.kind]} backlog.'
total1801 = lambda s: ('units waiting', sum(x[1] for x in (s.buys or [])) + sum(x[1] for x in (s.sells or [])), 'good')
def steps1801(used_up, partial, rest, heap):
    return [step('if (kind==0 and other_price>price)', where=lambda s: s._branch, plan=1, tone='bad',
                 title=lambda s: f'{side1801[s.kind].title()} at {s.price}: no deal', calc=lambda s: f'{side1801[s.kind]} {s.price} against {other1801(s)} {s.other_price}', say=lambda s: looked1801(s, heap) + nocross(s)),
            step(used_up, where=lambda s: s.other_amount == 0, plan=2, tone='good', title=fill_title,
                 calc=lambda s: f'{s.amount} of the incoming order left',
                 say=lambda s: looked1801(s, heap, 1) + f'The waiting {other1801(s)} at {s.other_price} is used up and removed.' + (' The incoming order still has units, so look at the next best.' if s.amount else ' The incoming order is filled too.')),
            step(partial, plan=2, tone='good', title=fill_title, calc=lambda s: f'{s.other_amount} left waiting at {s.other_price}',
                 say=lambda s: looked1801(s, heap) + f'The incoming {side1801[s.kind]} is completely filled. The waiting {other1801(s)} keeps the {s.other_amount} unit{"s" if s.other_amount > 1 else ""} not traded.'),
            step(rest, plan=3, tone='move', title=lambda s: f'{side1801[s.kind].title()} {s.amount} @ {s.price} waits', say=rest_say)]
plan1801 = ['Look at the best order on the other side', 'Prices must cross, else stop', 'Trade as much as both allow', 'Leftover units join the backlog']
intro1801 = 'A buy takes the cheapest waiting sell priced at or below it. A sell takes the highest waiting buy priced at or above it. The rest waits.'
scene(1801, 'brute', view=lambda s: view1801(s, 'in arrival order'), start='for price', plan=plan1801, intro=intro1801 + ' Find the best one by searching the whole list.',
      steps=steps1801('opposite.pop(index)', 'opposite[index][1]=other_amount', 'own.append', False),
      facts=lambda s: [('buys', f'{len((s.buys or []))} entr' + ('y' if len((s.buys or [])) == 1 else 'ies'), 'info'), ('sells', f'{len((s.sells or []))} entr' + ('y' if len((s.sells or [])) == 1 else 'ies'), 'info'), ('own', 'hidden'), ('opposite', 'hidden')],
      outro=lambda s: f'{s._result} unit{"s" if s._result != 1 else ""} remain. Finding the best price meant scanning the whole backlog before every single trade.')
scene(1801, 'fast', view=lambda s: view1801(s, 'as a heap'), start='for price', plan=plan1801, intro=intro1801 + ' Keep each backlog in a heap so the best order is always on top.',
      steps=steps1801('if other_amount:', 'heapq.heappush(opposite', 'heapq.heappush(own', True),
      facts=lambda s: [('own', 'hidden'), ('opposite', 'hidden')],
      outro=lambda s: f'{s._result} units remain. The best price was always on top, so no trade needed a full scan.')

# ---------------------------------------------------------------- 1834 Single-Threaded CPU
example(1834, {'tasks': [[1, 2], [2, 4], [3, 2], [3, 2], [12, 1]]}, [0, 2, 3, 1, 4])
def tasks1834(s, running=None, waiting=(), done=()):
    rows = [[f'task {i}', a, d, 'running' if i == running else 'done' if i in done else 'waiting' if i in waiting else 'not yet here'] for i, (a, d) in enumerate(s.tasks)]
    mark = {i: 'good' if i == running else 'done' if i in done else 'info' if i in waiting else None for i in range(len(s.tasks))}
    return table('Tasks', ['task', 'arrives', 'takes', 'state'], rows, mark=mark)
def view(s):
    ans = list(s.answer or []); live = s._phase == 'step'
    ran = live and s.index is not None and ans and ans[-1] == s.index
    jumped = live and not ran
    waiting = [i for i, (a, d) in enumerate(s.tasks) if s._phase == 'step' and a <= s.time and i not in ans]
    if ran:
        start = s.time - s.tasks[s.index][1]
        waiting = [i for i, (a, d) in enumerate(s.tasks) if a <= start and i not in ans]
    return [tasks1834(s, s.index if ran else None, waiting, ans),
            chips('Run order', ans, mark={len(ans) - 1: 'good'} if ran else {}, empty='nothing has run')]
def why1834(s, i, others):
    d = s.tasks[i][1]
    if not others: return f'It is the only task waiting, so it runs no matter how long it takes.'
    ties = [j for j in others if s.tasks[j][1] == d]
    if ties: return f'Task {", ".join(map(str, ties))} also needs {d}. A tie is broken by the smaller task number, so {i} goes first.'
    return f'It needs {d}, the shortest among the waiting tasks {", ".join(map(str, sorted([i] + list(others))))}.'
def others1834(s):
    start = s.time - s.tasks[s.index][1]
    return [j for j, (a, _) in enumerate(s.tasks) if a <= start and j not in s.answer]
scene(1834, 'brute', view=view, start='while remaining',
      plan=['Nothing waiting: jump to the next arrival', 'Scan the tasks that have arrived', 'Run the shortest, smallest number on ties'],
      intro='The processor runs one task at a time without stopping it. When free, it picks the shortest task that has already arrived. The direct way searches every unfinished task each time.',
      steps=[step('time=min(', plan=0, tone='move', title=lambda s: f'Idle: jump to time {s.time}',
                  say=lambda s: 'No task has arrived at time 0, so there is nothing to choose from yet.' if not s.answer else f'The queue is empty after {len(s.answer)} tasks. Skip straight to the next arrival instead of counting idle time.'),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Run task {s.index} until time {s.time}',
                  calc=lambda s: f'{s.time - s.tasks[s.index][1]} + {s.tasks[s.index][1]} = {s.time}',
                  say=lambda s: why1834(s, s.index, others1834(s)))],
      facts=lambda s: [] if s.available else [('index', '–', 'info')],
      outro=lambda s: f'Order {", ".join(map(str, s._result))}. Each choice scanned all unfinished tasks, even those far from arriving.')

def view(s):
    ans = list(s.answer or []); live = s._phase == 'step'
    heap = sorted(s.heap or [])
    ran = live and s._sub == 'run'
    waiting = [i for _, i in heap]
    return [tasks1834(s, ans[-1] if ran else None, waiting, ans),
            chips('Waiting, shortest first', [f'task {i}: takes {d}' for d, i in heap], mark={0: 'info'} if heap else {}, empty='none'),
            chips('Run order', ans, mark={len(ans) - 1: 'good'} if ran else {}, empty='nothing has run')]
scene(1834, 'fast', view=view, start='while cursor',
      plan=['Nothing waiting: jump to the next arrival', 'Add every task that has arrived', 'Run the top of the heap'],
      intro='Sort tasks by arrival, so new ones are found just by moving a pointer. Keep the arrived tasks in a heap ordered by duration, then number: the one to run is always on top.',
      steps=[step('time=max', where=lambda s: s.time > (s._prev.time or 0), plan=0, tone='move', title=lambda s: f'Idle: jump to time {s.time}',
                  say=lambda s: 'Nothing is waiting and nothing has arrived yet, so time moves to the first arrival.' if not s.answer else 'The heap ran dry. The next task in arrival order says when work resumes.'),
             step('heapq.heappush', plan=1, tone='info', title=lambda s: f'Task {s.index} has arrived by time {s.time}',
                  calc=lambda s: f'arrived {s.tasks[s.index][0]} ≤ {s.time}',
                  say=lambda s: f'It joins the heap with duration {s.duration}. ' + (f'Task {min(s.heap)[1]} is on top.' if len(s.heap) > 1 else 'It is alone there for now.')),
             step('answer.append', expand=lambda s: ['run'], plan=2, tone='good', title=lambda s: f'Run task {s.index} until time {s.time}',
                  calc=lambda s: f'{s.time - s.duration} + {s.duration} = {s.time}',
                  say=lambda s: why1834(s, s.index, [j for _, j in s.heap]))],
      facts=lambda s: [('arrivals', 'hidden')] + ([] if s.heap or s._sub == 'run' else [(n, '–', 'info') for n in ('index', 'duration')]),
      outro=lambda s: f'Order {", ".join(map(str, s._result))}. Arrivals were consumed once and the shortest waiting task was always on top.')

# ---------------------------------------------------------------- 2208 Minimum Operations to Halve Array Sum
example(2208, {'nums': [20, 12, 9, 8, 3]}, 5)
need2208 = lambda s: sum(s._args['nums']) / 2
facts2208 = lambda s: [('removed so far', float(s.removed or 0), 'good'), ('must remove', need2208(s), 'alt'), ('halvings', s.operations or 0, 'info')]
def done2208(s):
    left = need2208(s) - s.removed
    return 'That reaches half of the original total, so no more halvings are needed.' if left <= 0 else f'{fmt(float(left))} more must still be removed.'
def view(s):
    vals = [float(v) for v in (s.values if s.values is not None else s._args['nums'])]
    i = s.index if s._phase == 'step' else None
    return [bars('Current values (a halving removes half of one bar)', [int(v) if v == int(v) else v for v in vals], ptr=[('halved', i, 'good')], mark={i: 'good'} if i is not None else {})]
scene(2208, 'brute', view=view, start='while removed<target',
      plan=['Search for the largest value', 'Halve it and add up what was removed', 'Stop once half the total is gone'],
      intro=lambda s: f'Halving a number removes half of it, so the biggest number always gives the biggest gain. The total is {sum(s.nums)}: at least {fmt(need2208(s))} must go. Find the largest by scanning, every time.',
      steps=[step('operations+=1', plan=1, tone='good',
                  title=lambda s: f'Halve the largest, {fmt(float(s.values[s.index] * 2))}',
                  calc=lambda s: f'{fmt(float(s.values[s.index] * 2))} → {fmt(float(s.values[s.index]))}, removed {fmt(float(s.removed))}',
                  say=lambda s: f'Halving it removes {fmt(float(s.values[s.index]))}, more than any other number could give. ' + done2208(s))],
      outro=lambda s: f'{s._result} halvings. Every one of them needed a full pass over the list to find the maximum again.')

def view(s):
    vals = [float(-v) for v in s.heap] if s.heap is not None else []
    half = s.half if s._phase == 'step' else None
    mark = {i: 'plain' for i in range(len(vals))}
    mark[0] = 'active'
    if half is not None: mark[next(i for i, v in enumerate(vals) if v == half)] = 'good'
    return [heap('Max-heap: every parent is at least as large as its children', vals, mark=mark)]
def say2208(s):
    top = -min(s.heap)
    tail = done2208(s)
    if need2208(s) - s.removed <= 0: return tail
    if top == s.half: return f'{fmt(float(s.half))} is still the largest, so it will be halved again. ' + tail
    return f'The half, {fmt(float(s.half))}, sinks into the heap and {fmt(float(top))} rises to the top. ' + tail
scene(2208, 'fast', view=view, start='while removed<target',
      plan=['Take the largest from the top of the heap', 'Halve it and count what was removed', 'Push the half back'],
      intro='Only the current maximum is ever needed, and it changes by one value at a time. A heap hands over the largest and takes the half back in a few moves, without rescanning.',
      steps=[step('operations+=1', plan=2, tone='good',
                  title=lambda s: f'Pop {fmt(float(s.half * 2))}, push back {fmt(float(s.half))}',
                  calc=lambda s: f'removed {fmt(float(s.removed - s.half))} + {fmt(float(s.half))} = {fmt(float(s.removed))}', say=say2208)],
      outro=lambda s: f'{s._result} halvings. Halving anything smaller than the maximum could never remove more, so this is the minimum.')

# ---------------------------------------------------------------- 154 Find Minimum in Rotated Sorted Array II
example(154, {'nums': [5, 5, 5, 5, 1, 2, 5]}, 1)
def view(s):
    end = s._phase == 'end'; i = None if end or s._phase == 'start' else s.index
    best = s.best
    at = s.nums.index(best) if best is not None else None
    mark = {j: 'done' for j in range(i or 0)}
    if at is not None: mark[at] = 'good'
    if i is not None and i != at: mark[i] = 'active'
    return [bars('Rotated sorted numbers, with repeats', s.nums, ptr=[('now', i, 'active')], mark=mark)]
scene(154, 'brute', view=view,
      plan=['Start with the first number', 'Compare every number with the best', 'The smallest seen is the answer'],
      intro='This list was sorted, then rotated, and it contains repeats. The plain approach ignores all of that: read every number and remember the smallest.',
      steps=[step('best=min(', plan=1, tone=lambda s: 'good' if s.best < (s._prev.best if s._prev and s._prev.best is not None else s.nums[0]) else 'info',
                  title=lambda s: f'Read {s.number}, smallest is {s.best}',
                  say=lambda s: (f'{s.number} beats the previous best. Because nothing is ruled out, reading continues anyway.' if s.number < (s._prev.best if s._prev and s._prev.best is not None else s.nums[0]) else
                                 'The first number sets the starting best.' if s.index == 0 else
                                 f'{s.number} at position {s.index} does not lower the best of {s.best}.'))],
      outro=lambda s: f'The minimum is {s._result}, after reading all {len(s._args["nums"])} numbers. The sorted order was never used.')

def view(s):
    end = s._phase == 'end'; n = len(s.nums)
    l = s.left if s.left is not None else 0; r = s.right if s.right is not None else n - 1
    mid = None if end or s._phase == 'start' else s.mid
    mark = {j: 'dim' for j in range(n) if j < l or j > r}
    if mid is not None and l <= mid <= r: mark[mid] = 'active'
    if not end: mark.setdefault(r, 'alt')
    if end: mark[l] = 'good'
    ptr = [('min', l, 'good')] if end else [('left', l, 'info'), ('mid', mid, 'active'), ('right', r, 'alt')]
    return [bars('Rotated sorted numbers: faded ones are ruled out', s.nums, ptr=ptr, mark=mark)]
scene(154, 'fast', view=view, start='while left<right',
      plan=['Compare the middle with the right end', 'Middle larger: minimum is to its right', 'Middle smaller: minimum is at or left of it', 'Equal: only drop the right end'],
      intro='A rotated list is two rising runs, and the minimum starts the second one. The right end belongs to the last run, so comparing the middle with it shows which side the drop is on, except when they are equal.',
      steps=[step('mid=', plan=0, tone='info', title=lambda s: f'Compare middle {s.nums[s.mid]} with right end {s.nums[s.right]}',
                  calc=lambda s: f'positions {s.mid} and {s.right}',
                  say=lambda s: f'The minimum is somewhere from position {s.left} to {s.right}. ' + ('The two values are equal, which says nothing about the side.' if s.nums[s.mid] == s.nums[s.right] else 'The two values differ, so one side can be discarded.')),
             step('left=mid+1', plan=1, tone='bad', title=lambda s: f'{s.nums[s.mid]} > {s.nums[s.right]}: move left to {s.left}',
                  say=lambda s: f'A rising run never ends lower than it began, so the drop lies after position {s.mid}. Positions up to {s.mid} are out.'),
             step('right=mid', plan=2, tone='good', title=lambda s: f'{s.nums[s.mid]} < {s.nums[s._prev.right]}: move right to {s.right}',
                  say=lambda s: f'From position {s.mid} to the old right end the values only rise, so nothing there beats position {s.mid}. It stays as a candidate.'),
             step('right-=1', plan=3, tone='move', title=lambda s: f'Equal values: move right to {s.right}',
                  calc=lambda s: f'{s.nums[s.mid]} = {s.nums[s.right + 1]}',
                  say=lambda s: f'The drop could be on either side of the middle. But the right end has a twin at position {s.mid}, so removing it cannot lose the minimum value.')],
      outro=lambda s: f'The minimum is {s._result}. Most looks cut the range in half. Only ties shrink it by one, so a list full of equal values is the slow case.')

# ---------------------------------------------------------------- 37 Sudoku Solver
SOLVED37 = ['534678912', '672195348', '198342567', '859761423', '426853791', '713924856', '961537284', '287419635', '345286179']
BLANKS37 = [(1, 1), (1, 2), (4, 1), (5, 0), (7, 0), (7, 2)]
board37 = lambda: [['.' if (r, c) in BLANKS37 else SOLVED37[r][c] for c in range(9)] for r in range(9)]
example(37, {'board': board37()}, [list(row) for row in SOLVED37])
def can37(b, r, c):
    return [d for d in '123456789' if d not in b[r] and all(b[i][c] != d for i in range(9)) and all(b[r // 3 * 3 + a][c // 3 * 3 + e] != d for a in range(3) for e in range(3))]
cell37 = lambda r, c: f'row {r}, column {c}'
def grid37(s, at=None, tone='active', options=False):
    mark = {p: 'info' for p in BLANKS37}
    for p in BLANKS37:
        if s.board[p[0]][p[1]] != '.': mark[p] = 'good'
    if at: mark[at] = tone
    label = 'Board: blue cells list the digits still possible' if options else 'Board (blue: still empty, green: filled in by us)'
    empty = lambda r, c: '/'.join(can37(s.board, r, c)) if options else ''
    return grid(label, [[empty(r, c) if x == '.' else x for c, x in enumerate(row)] for r, row in enumerate(s.board)], mark=mark, blocks=3)
def view(s):
    at, tone = None, 'active' 
    if s._phase == 'step' and s.row is not None and s.col is not None:
        at = (s.row, s.col)
        if s._sub == 'dead' or s.board[s.row][s.col] == '.': tone = 'bad'
    return [grid37(s, at, tone)]
filled37 = lambda s: sum(s.board[r][c] != '.' for r, c in BLANKS37)
def facts37(s):
    if s._phase == 'end': s.__dict__['_result'] = 'board completed'
    return []
def legal37(s):
    b = [list(row) for row in s.board]; b[s.row][s.col] = '.'
    return can37(b, s.row, s.col)
def gap37(s):
    digits = [v['digit'] for src, v in s._gap if src.startswith('for digit')]
    if s._phase == 'end': return 'The last call read the whole board, found no empty cell and reported success.'
    parts = []
    if len(digits) < len(s._gap): parts.append('Filled cells were passed over while looking for an empty one.')
    if digits: parts.append(f'Digit{"s" if len(digits) > 1 else ""} {", ".join(digits)} broke a rule.')
    return ' '.join(parts)
scene(37, 'brute', view=view, start='solve()', gap=gap37,
      plan=['Take the first empty cell, row by row', 'Try a digit its row, column and box allow', 'No digit fits: go back and change'],
      intro='Fill the empty cells one at a time with any digit that breaks no rule. A digit that is legal now can still be wrong later, so be ready to undo it.',
      steps=[step('board[row][col]=digit', plan=1, tone='move', title=lambda s: f'Try {s.digit} in {cell37(s.row, s.col)}',
                  calc=lambda s: f'legal here: {", ".join(legal37(s))}',
                  say=lambda s: (f'Only {s.digit} is allowed by the row, column and box, so this is forced.' if len(legal37(s)) == 1 else
                                 f'More than one digit is legal. {s.digit} is tried first, as a guess that may need to be undone.' if s.digit == legal37(s)[0] else
                                 f'{legal37(s)[0]} failed, so the next legal digit, {s.digit}, gets its turn.')),
             step('return False', before=True, plan=2, tone='bad', expand=lambda s: ['dead'],
                  where=lambda s: not (s._prev and s._prev.row == s.row and s._prev.col == s.col and s._prev.board[s.row][s.col] == '.'),
                  title=lambda s: f'Dead end at {cell37(s.row, s.col)}',
                  say=lambda s: 'Every digit already appears in this row, column or box, or has just failed here. One of the earlier choices must be wrong.'),
             step('board[row][col]="."', plan=2, tone='bad', title=lambda s: f'Erase {s.digit} from {cell37(s.row, s.col)}',
                  say=lambda s: f'{s.digit} led to a dead end further on. ' + ('No larger digit is legal in this cell, so an even earlier choice must change.' if s.digit == legal37(s)[-1] else 'Empty the cell and try its next legal digit.'))],
      facts=facts37,
      outro='Solved. The fixed reading order forced a guess at a cell with two options while other cells had only one, and the wrong guess had to be undone.')

def view(s):
    at, tone = None, 'active'
    if s._phase == 'step' and s.row is not None and s.col is not None:
        at = (s.row, s.col)
        if s.board[s.row][s.col] != '.': tone = 'good'
    return [grid37(s, at, tone, options=True)]
def choose37(s):
    d, here = s.candidates[0], cell37(s.row, s.col)
    if len(s.candidates) > 1: return f'No empty cell has fewer options than {here}.'
    if filled37(s) == 0: return f'Its row, column and box hold the other eight digits, so only {d} fits {here}. A cell with one option is filled without guessing.'
    if len(can37(board37(), s.row, s.col)) > 1: return f'{here.capitalize()} began with two options. An earlier placement removed one, so {d} is now certain.'
    return f'{here.capitalize()} could only ever take {d}, so it is just as safe to fill now.'
def effect37(s):
    before = [list(row) for row in s.board]; before[s.row][s.col] = '.'
    changed = [p for p in BLANKS37 if p != (s.row, s.col) and s.board[p[0]][p[1]] == '.' and can37(before, *p) != can37(s.board, *p)]
    if not changed:
        left = len(BLANKS37) - filled37(s)
        if not left: return f'That {s.digit} fills the last empty cell, and every row, column and box is complete.'
        return f'No other empty cell was counting on {s.digit} here, so their options stay the same. {left} still to fill.'
    parts = [f'{cell37(*p)} is left with {"/".join(can37(s.board, *p))}' for p in changed]
    return f'This removes {s.digit} from the cells that share a row, column or box: ' + ' and '.join(parts) + '.'
scene(37, 'fast', view=view, start='solve()',
      gap=lambda s: f'First all 81 cells were read once, to record the used digits and list the {len(BLANKS37)} empty cells.',
      plan=['Track digits used per row, column, box', 'Pick the empty cell with fewest options', 'Place a digit, undo it only if stuck'],
      intro='Guessing is what costs time, so choose where to guess. Keep the used digits of every row, column and box, and always fill the empty cell that has the fewest digits left.',
      steps=[step('candidates=sorted', plan=1, tone='info', title=lambda s: f'Choose {cell37(s.row, s.col)}',
                  calc=lambda s: f'options: {", ".join(s.candidates)}',
                  say=choose37),
             step('board[row][col]=digit', plan=2, tone='good', title=lambda s: f'Place {s.digit}',
                  calc=lambda s: f'{cell37(s.row, s.col)} = {s.digit}',
                  say=effect37)],
      facts=lambda s: facts37(s) + [(n, 'hidden') for n in ('boxes', 'cols', 'digits')],
      outro='Solved with no digit ever erased on this board, because each choice had only one option when it was made. On harder boards it still backtracks, just far less often.')

# ---------------------------------------------------------------- 52 N-Queens II
def queens52(label, n, cols, mark=None):
    rows = [['♛' if r < len(cols) and cols[r] == c else '' for c in range(n)] for r in range(n)]
    return grid(label, rows, mark=mark or {})
def clash52(cols):
    return [(a, b) for b in range(len(cols)) for a in range(b) if abs(a - b) == abs(cols[a] - cols[b])]
def view(s):
    cols = list(s.cols or []) if s._phase == 'step' else [1, 3, 0, 2] if s._phase == 'end' else []  # end: show one solution
    bad = clash52(cols)
    mark = {(r, c): 'bad' if any(r in p for p in bad) else 'good' for r, c in enumerate(cols)}
    return [queens52('Board: one queen in each row and column (at the end: one solution)', s.n, cols, mark),
            chips('Solutions found (column of the queen in each row)', solved52(s), empty='none yet')]
def solved52(s):
    from itertools import permutations
    upto = None if s._phase == 'end' else (s._n if s._phase == 'step' else 0)
    return [' '.join(str(c) for c in p) for p in list(permutations(range(s.n)))[:upto] if not clash52(p)]
def say52(s):
    bad = clash52(s.cols)
    if not bad: return f'No two queens share a diagonal. This is solution number {len(solved52(s))}.'
    a, b = bad[0]
    more = f' There {"are" if len(bad) > 2 else "is"} {len(bad) - 1} more clashing pair{"s" if len(bad) > 2 else ""} too.' if len(bad) > 1 else ''
    return f'Rows {a} and {b}, columns {s.cols[a]} and {s.cols[b]}: {b - a} apart both down and across, so they attack.' + more
def pairs52(s):
    cols = list(s.cols); n = len(cols)
    hit = [f'{a}–{b}' for a, b in clash52(cols)]
    return f'All {n * (n - 1) // 2} pairs of rows were compared. ' + (f'Pairs sharing a diagonal: {", ".join(hit)}.' if hit else 'None share a diagonal.')
scene(52, 'brute', view=view, start='for cols', gap=pairs52,
      plan=['Give every row a different column', 'Check every pair of rows for a diagonal clash', 'Count the boards with no clash'],
      intro=lambda s: f'Place {s.n} queens so none attack each other. Using a different column in each row rules out row and column attacks. So try all {factorial(s.n)} column orders and check diagonals.',
      steps=[step('if valid', plan=lambda s: 2 if s.valid else 1, tone=lambda s: 'good' if s.valid else 'bad',
                  title=lambda s: f'Columns {" ".join(str(c) for c in s.cols)}: ' + ('works' if s.valid else 'clash'),
                  calc=lambda s: f'board {s._n} of {factorial(s.n)}', say=say52)],
      facts=lambda s: [('answer', len(solved52(s)), 'good')],
      outro=lambda s: f'{s._result} solutions. Boards that clash in the first two rows were still completed and checked, again and again.')

found52 = lambda s: [' '.join(str(c) for c in x.path) for x in s._calls if x.name == 'search' and len(x.path) == s.n]
def view(s):
    n = s.n; live = s._phase == 'step'
    path = list(s.path or []) if live else [1, 3, 0, 2] if s._phase == 'end' else []  # end: show one solution
    k = len(path)
    mark = {(r, c): 'good' for r, c in enumerate(path)}
    if live and k < n:
        for c in range(n):
            hit = any(q == c or abs(k - r) == abs(c - q) for r, q in enumerate(path))
            mark[k, c] = 'bad' if hit else 'info'
    return [queens52('Board: next row red = attacked, blue = safe', n, path, mark),
            chips('Solutions found (column of the queen in each row)', found52(s), empty='none yet')]
free52 = lambda s: [c for c in range(s.n) if s.available >> c & 1]
def title52(s): return f'Row {len(s.path)}: ' + (f'free column{"s" if len(free52(s)) > 1 else ""} {", ".join(map(str, free52(s)))}' if free52(s) else 'no free column')
def say52f(s):
    k, f = len(s.path), free52(s)
    last = list((s._prev.path if s._prev else None) or [])
    back = f'Back up: row {k - 1}\'s queen is now in column {s.path[-1]}. ' if k and s._prev and len(last) >= k else ''
    if k and not back: back = f'Put a queen in row {k - 1}, column {s.path[-1]}. '
    if not k: return 'The board is empty, so every column is open. Each is tried in turn, one branch per column.'
    where = ', '.join(str(c) for c in s.path)
    if not f: return back + f'Queens at columns {where} attack all of row {k}. Nothing below can fix that, so give this branch up.'
    return back + f'With {"a queen at column" if k == 1 else "queens at columns"} {where}, only {"column" if len(f) == 1 else "columns"} {" and ".join(map(str, f))} {"is" if len(f) == 1 else "are"} safe in row {k}.'
scene(52, 'fast', view=view, start='return search(0,0,0)',
      plan=['Work out which columns are safe in this row', 'Place a queen on one of them, go down', 'No safe column: lift a queen and back up', 'All rows filled: count one solution'],
      intro='Fill the board one row at a time and check before placing, not after. The cards list the columns that are taken, straight down or along a diagonal, so the safe squares of the next row are found at once.',
      steps=[step('available=', plan=lambda s: 0 if free52(s) else 2, tone=lambda s: 'info' if free52(s) else 'bad', title=title52, say=say52f),
             step('if columns==full', where=lambda s: s._branch, plan=3, tone='good', title=lambda s: f'All {s.n} rows filled',
                  calc=lambda s: f'columns {" ".join(str(c) for c in s.path)}', say=lambda s: f'Put the last queen in column {s.path[-1]}. Every queen was safe when placed, so this board counts.')],
      facts=lambda s: [(n, ', '.join(str(c) for c in range(s._args['n']) if s[n] >> c & 1) or 'none', 'info') for n in ('columns', 'descending', 'ascending', 'available') if s.has(n)],
      outro=lambda s: f'{s._result} solutions. A clash in an early row cuts off every board beneath it.')

# ---------------------------------------------------------------- 2402 Meeting Rooms III
example(2402, {'n': 2, 'meetings': [[0, 10], [1, 5], [2, 7], [3, 4], [12, 15]]}, 0)
def meetings2402(s, at):
    order = sorted(map(tuple, s._args['meetings']))
    return array('Meetings in start order: start → end', [f'{a}→{b}' for a, b in order], index=False,
                 ptr=[('now', at, 'active')], mark={**{j: 'done' for j in range(len(order) if s._phase == 'end' else at or 0)}, **({at: 'active'} if at is not None else {})})
def pos2402(s):
    if s._phase != 'step' or s.start is None: return None
    return next(i for i, m in enumerate(sorted(map(tuple, s._args['meetings']))) if m[0] == s.start)
def rooms2402(s, finish, counts, mark):
    n = s._args['n']
    return table('Rooms', ['room', 'busy until', 'meetings held'], [[f'room {r}', finish.get(r, 'free'), counts[r]] for r in range(n)], mark=mark)
def view(s):
    n = s._args['n']; fin = list(s.finish or [0] * n); counts = list(s.counts or [0] * n)
    room = s.room if s._phase == 'step' and s._sub != 'look' else None
    mark = {room: 'good'} if room is not None else {}
    if s._sub == 'look': mark = {r: 'info' if fin[r] <= s.start else 'bad' for r in range(n)}
    if s._phase == 'end': mark = {s._result: 'good'}
    return [meetings2402(s, pos2402(s)), rooms2402(s, {r: f for r, f in enumerate(fin) if f}, counts, mark)]
def length2402(s): return s.end - s.start
def say2402b(s):
    before = list((s._prev.finish if s._prev else None) or [])
    if s.actual_start != s.start and len(set(before)) == 1:
        return f'All rooms free at time {s.actual_start}, so the lowest number, room {s.room}, wins the tie. The meeting waits and keeps its length of {length2402(s)}.'
    if s.actual_start == s.start: return f'Room {s.room} is the lowest numbered room that is free at time {s.start}, so the meeting starts on time.'
    return f'All rooms were busy. Room {s.room} frees first, at time {s.actual_start}, so the meeting waits and keeps its length of {length2402(s)}.'
scene(2402, 'brute', view=view, start='for start,end',
      plan=['Handle meetings in start order', 'Look through all rooms for a free one', 'None free: wait for the earliest to finish', 'Count it, then report the busiest room'],
      intro='A meeting takes the lowest numbered free room. If none is free it is delayed until one frees, keeping its length. Which room holds the most meetings? Check every room for each meeting.',
      steps=[step('available=', plan=1, tone='info', expand=lambda s: ['look'],
                  title=lambda s: f'Time {s.start}: ' + (f'free room{"s" if len(s.available) > 1 else ""} {", ".join(map(str, s.available))}' if s.available else 'no room is free'),
                  calc=lambda s: f'meeting {s.start}→{s.end}',
                  say=lambda s: ((f'Rooms {" and ".join(map(str, s.available))} are both free at time {s.start}, so the lower number is used.' if len(s.available) > 1 else f'Only room {s.available[0]} is free at time {s.start}, so there is nothing to choose between.') if s.available else
                                 f'Every room is busy past time {s.start}: they free at {" and ".join(map(str, s.finish))}.')),
             step('counts[room]+=1', plan=lambda s: 2 if s.actual_start != s.start else 3, tone=lambda s: 'move' if s.actual_start != s.start else 'good',
                  title=lambda s: f'Room {s.room} takes it, {s.actual_start}→{s.finish[s.room]}',
                  calc=lambda s: f'{s.actual_start} + {length2402(s)} = {s.finish[s.room]}',
                  say=say2402b)],
      outro=lambda s: f'Room {s._result} held the most meetings, with the lower number winning any tie. Each meeting looked at every room, sometimes twice.')

def view(s):
    n = s._args['n']; counts = list(s.counts or [0] * n)
    busy = sorted(s.busy or []); free = sorted(s.free if s.free is not None else range(n))
    room = s.room if s._phase == 'step' and s._sub == 'sit' else None
    fin = {r: f for f, r in busy}
    mine = next((i for i, (_, r) in enumerate(busy) if r == room), None)
    return [meetings2402(s, pos2402(s)),
            chips('Busy rooms, earliest to finish first', [f'room {r} until {f}' for f, r in busy], mark={mine: 'good'} if mine is not None else {0: 'info'} if busy else {}, empty='none'),
            chips('Free rooms, lowest number first', [f'room {r}' for r in free], mark={0: 'info'} if free else {}, empty='none'),
            chips('Meetings held by each room', [f'room {r}: {c}' for r, c in enumerate(counts)], mark={room: 'good'} if room is not None else {s._result: 'good'} if s._phase == 'end' else {})]
def say2402f(s):
    if s.actual_start != s.start:
        return f'No room is free, so take the top of the busy heap: it finishes first, with ties going to the lower number. The meeting waits until {s.actual_start}.'
    return f'Room {s.room} is on top of the free rooms, the lowest number available. The meeting starts on time.'
scene(2402, 'fast', view=view, start='for start,end',
      plan=['Return rooms that have finished', 'Take the lowest free room', 'None free: take the earliest to finish', 'Count it for that room'],
      intro='Two heaps answer the two questions directly: free rooms ordered by number, and busy rooms ordered by finishing time and then number. No room list is ever scanned.',
      steps=[step('heapq.heappush(free,room)', plan=0, tone='move', title=lambda s: f'Room {s.room} is free again',
                  calc=lambda s: f'finished by time {s.start}',
                  say=lambda s: f'Before placing the meeting that starts at {s.start}, rooms done by then move back to the free heap.'),
             step('counts[room]+=1', expand=lambda s: ['sit'], plan=lambda s: 1 if s.actual_start == s.start else 2, tone=lambda s: 'good' if s.actual_start == s.start else 'move',
                  title=lambda s: f'Room {s.room} takes it, {s.actual_start}→{s.finish}',
                  calc=lambda s: f'room {s.room} now has {s.counts[s.room]}', say=say2402f)],
      outro=lambda s: f'Room {s._result} held the most meetings. The two heaps always had the lowest free room and the earliest ending meeting ready.')
