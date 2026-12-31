"""A. Basics, Group A."""
from scene import *

# ---------------------------------------------------------------- 1 Two Sum
def view(s):
    if s._phase == 'end':
        a, b = s._result
        return [array('nums', s.nums, ptr=[(f'index {i}', i, 'good') for i in (a, b)],
                      mark={i: 'good' if i in (a, b) else 'dim' for i in range(len(s.nums))})]
    hit = s.has('left', 'right') and s.nums[s.left] + s.nums[s.right] == s.target
    return [array('nums', s.nums, ptr=[('first', s.left, 'good' if hit else 'info'), ('second', s.right, 'good' if hit else 'active')],
                  mark={i: 'good' for i in (s.left, s.right)} if hit else {i: 'dim' for i in range(s.left or 0)})]
pair = lambda s: s.nums[s.left] + s.nums[s.right]
def miss1(s):
    a, b, t = s.nums[s.left], s.nums[s.right], s.target
    gap, side = abs(pair(s) - t), 'short of' if pair(s) < t else 'over'
    if s.left == 0 and s.right == 1: return f'{fmt(pair(s))} is {gap} {side} {t}. Keep {fmt(a)} fixed and try it with the next partner.'
    if s.right == len(s.nums) - 1: return f'{fmt(a)} has now met every later value without reaching {t}, so no pair uses it.'
    return f'{gap} {side} {t}, so {fmt(a)} with {fmt(b)} is ruled out.'
scene(1, 'brute', view=view, start='for left',
      plan=['Fix the first number', 'Pair it with every number after it', 'Stop when a pair adds up to the target'],
      intro=lambda s: f'Find two different positions whose values add up to {s.target}. The direct way: try every pair, one at a time.',
      steps=[step('if nums[left] + nums[right] == target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: 'Match found' if s._branch else 'Not this pair',
                  calc=lambda s: f'{fmt(s.nums[s.left])} + {fmt(s.nums[s.right])} = {pair(s)}' + (' ✓' if s._branch else f'  ≠  {s.target}'),
                  say=lambda s: 'The two values reach the target, so these two positions are the answer.' if s._branch else miss1(s))],
      facts=lambda s: cards(s, 'target:alt left right'),
      outro=lambda s: f'Positions {s._result[0]} and {s._result[1]} work. Every earlier pair was added up one at a time: that repeated work is what the hash map removes.')

def view(s):
    i = s.index
    mate = (s.seen or {}).get(s.complement)
    found = mate is not None and mate != i
    ptr = [('now', i, 'good' if found else 'active'), ('partner', mate if found else None, 'good')]
    mark = {j: 'done' for j in (s.seen or {}).values()}
    if i is not None: mark[i] = 'good' if found else 'active'
    if found: mark[mate] = 'good'
    if s._phase == 'end':
        ptr = [(f'index {j}', j, 'good') for j in s._result]
        mark = {j: 'good' if j in s._result else 'dim' for j in range(len(s.nums))}
    return [array('nums', s.nums, ptr=ptr, mark=mark),
            mapping('Seen so far: value → position', s.seen, mark={s.complement: 'good'} if found else {s.number: 'info'})]
scene(1, 'fast', view=view, start='for index',
      plan=['Take the next number', 'Work out the partner it needs', 'Partner already seen? Done', 'Otherwise remember this number'],
      intro=lambda s: f'Instead of testing pairs, ask one question per number: have I already seen the partner that brings it to {s.target}?',
      steps=[step('if complement in seen', plan=2, tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'Need {fmt(s.complement)}: ' + ('already seen' if s._branch else 'not seen yet'),
                  calc=lambda s: f'{s.target} − {fmt(s.number)} = {fmt(s.complement)}',
                  say=lambda s: f'{fmt(s.complement)} is stored at position {s.seen[s.complement]}. One lookup finds the pair.' if s._branch else
                      f'Nothing is stored yet, so {fmt(s.number)} has no partner so far. A later {fmt(s.complement)} could still find it.' if s.index == 0 else
                      f'No {fmt(s.complement)} came before position {s.index}. If one comes later, it will find this {fmt(s.number)}.'),
             step('seen[number] = index', plan=3, tone='move', title=lambda s: f'Remember {fmt(s.number)}',
                  say=lambda s: f'Store {fmt(s.number)} with position {s.index}. Any later number can then find it in one lookup.' if s.index == 0 else
                      f'{fmt(s.number)} joins the map at position {s.index}, ready for a later {fmt(s.target - s.number)}.')],
      facts=lambda s: cards(s, 'target:alt seen index number complement'),
      outro=lambda s: f'Positions {s._result[0]} and {s._result[1]}. Each number was visited once; the map replaced the whole inner search.')

# ---------------------------------------------------------------- 11 Container With Most Water
def view(s):
    ok = s.has('left', 'right') and s.left < s.right
    l, r = (s.left, s.right) if ok else (None, None)
    if s._phase == 'end':
        l, r = max(((i, j) for i in range(len(s.height)) for j in range(i + 1, len(s.height))), key=lambda q: (q[1] - q[0]) * min(s.height[q[0]], s.height[q[1]]))
    level = min(s.height[l], s.height[r]) if l is not None else 0
    out = {} if l is None else {i: 'dim' for i in range(len(s.height)) if i < l or i > r}
    return [bars('Wall heights', s.height, thin=True, ptr=[('L', l, 'good'), ('R', r, 'active')], mark=out,
                 box=(l, r, level, 'info') if l is not None else None)]
def area_now(s):
    # After a pointer moves, the stored area still belongs to the old pair, so hide it.
    if not s.has('left', 'right') or s.left >= s.right: return None
    return s.area if s.area == (s.right - s.left) * min(s.height[s.left], s.height[s.right]) else None
area_facts = lambda s: [('L', s.left, 'good'), ('R', s.right, 'active'), ('area', area_now(s)), ('best so far', s.max_area, 'good')] if s._phase != 'end' else []
area_calc = lambda s: f'min({s.height[s.left]}, {s.height[s.right]}) × ({s.right} − {s.left}) = {s.area}'
better = lambda s: s.area > (s._prev.max_area or 0)
def pair11(s):
    a, b, w, area = s.height[s.left], s.height[s.right], s.right - s.left, s.area
    h, n = min(a, b), len(s.height)
    limit = 'Both walls are' if a == b else 'The left wall is' if a < b else 'The right wall is'
    if s.left == 0 and s.right == 1: return f'The shorter wall sets the level and the gap sets the width: level {h} over width {w} holds {area}.'
    if s.right == s.left + 1:
        return f'Left wall {s.left - 1} has met every partner. L moves to {s.left} and R starts again right next to it: {area}.' if s.right < n - 1 else f'The last pair, side by side: {area}. Nothing is left to try.'
    if better(s): return f'R moves to {s.right}. Level {h} over width {w} holds {area}, the most so far.'
    if area == s.max_area: return f'R moves to {s.right}. This only equals the best, so nothing changes.'
    return f'R moves to {s.right}. {limit} {h} high, so width {w} gives {area}, under {s.max_area}.'
scene(11, 'brute', view=view, start='for left',
      plan=['Fix a left wall', 'Try every right wall after it', 'Keep the largest area seen'],
      intro='Water between two walls rises only to the shorter one. The direct way is to measure every pair of walls.',
      steps=[step('max_area = max', plan=lambda s: 2 if better(s) else 0 if s.right == s.left + 1 else 1, tone=lambda s: 'good' if better(s) else 'bad', calc=area_calc,
                  title=lambda s: f'Walls {s.left} and {s.right}: ' + ('new best' if better(s) else 'not better'),
                  say=pair11)],
      gap=lambda s: 'L at the last wall. It has no wall to its right, so there is no pair to measure.',
      facts=lambda s: cards(s, 'left right width area max_area:good'),
      outro=lambda s: f'All {len(s.height) * (len(s.height) - 1) // 2} pairs were measured. The largest holds {s._result}. Much of it was wasted: narrower pairs with the same short wall could never win.')
def measure11(s):
    a, b, w = s.height[s.left], s.height[s.right], s.right - s.left
    side, h = ('left' if a < b else 'right'), min(a, b)
    if w == len(s.height) - 1: return f'The {side} wall is shorter, so it sets the water level: {h} over width {w} holds {s.area}.'
    if better(s): return f'The {side} wall, {h} high, now sets the level. Over width {w} that is {s.area}, a new best.'
    if a == b: return f'Both walls are {h} high, so the level is {h}. Over width {w} that is {s.area}, short of {s.max_area}.'
    return f'Level {h}, width {w}: {s.area}. Passing {s.max_area} at this width would need a level of {s.max_area // w + 1}.'
def drop11(s, side):
    old = s._prev.left if side == 'left' else s._prev.right
    new = s.left if side == 'left' else s.right
    h, nh, other = s.height[old], s.height[new], s.height[s.right if side == 'left' else s.left]
    if old == 0: return f'Wall 0 (height {h}) was the limit. Any narrower container that keeps it can only be smaller, so discard it.'
    if h == s.height[s._prev.left if side == 'right' else s._prev.right]:
        return f'Both walls tie at {h}. Neither can do better in a narrower container, so either may go. Here R moves.'
    if nh > h: return f'The wall of height {h} has had its widest chance. The next one is {nh}, taller, and may raise the level.'
    return f'The wall of height {h} is finished with. The next is only {nh}, but something taller may lie beyond it.'
scene(11, 'fast', view=view, start='while left < right',
      plan=['Start with the widest pair', 'Measure the area', 'Move the shorter wall inward'],
      intro='Start as wide as possible. Every move makes the container narrower, so a move is only useful if it can find a taller limiting wall.',
      steps=[step('max_area = max', plan=1, tone=lambda s: 'good' if better(s) else 'info', calc=area_calc,
                  title=lambda s: 'New best container' if better(s) else 'Measure this pair',
                  say=measure11),
             step('left += 1', plan=2, tone='move', title=lambda s: f'Move L to {s.left}', where=tag('moved', lambda s: s.left < s.right),
                  say=lambda s: drop11(s, 'left')),
             step('right -= 1', plan=2, tone='move', title=lambda s: f'Move R to {s.right}', where=tag('moved', lambda s: s.left < s.right),
                  say=lambda s: drop11(s, 'right'))],
      facts=lambda s: cards(s, 'left right width area max_area:good', **(dict(width=None, area=None) if s._tag == 'moved' else {})),
      outro=lambda s: f'The walls met after {len(s.height) - 1} measurements. Every discarded wall was proven useless, so {s._result} is the maximum.')

# ---------------------------------------------------------------- 42 Trapping Rain Water
def levels(h): return [min(max(h[:i + 1]), max(h[i:])) for i in range(len(h))]
def view(s):
    h, n = s.height, len(s.height); i = s.index
    done = n if s._phase == 'end' else (i + 1 if i is not None else 0)
    lv = levels(h)
    li = h.index(s.left_max) if i is not None and s._phase != 'end' else None
    ri = n - 1 - h[::-1].index(s.right_max) if i is not None and s._phase != 'end' else None
    return [bars('Ground height, with counted water', h, water={j: (lv[j], 'info') for j in range(done)},
                 ptr=[('tallest left', li if li != i else None, 'good'), ('here', i if s._phase != 'end' else None, 'active'), ('tallest right', ri if ri not in (i, li) else None, 'alt')])]
water_facts = lambda s: [('water here', s.water if s._phase == 'step' else None, 'info'), ('total', s.total_water, 'good')]
def why42b(s):
    i, g, l, r = s.index, s.height[s.index], s.left_max, s.right_max
    if s.water:
        if s.total_water == s.water: return f'Walls of {l} and {r} surround ground of height {g}. Water fills up to the lower wall, since anything higher spills over it.'
        return f'The lower wall is {min(l, r)} and the ground is {g}, so {s.water} sits on top of position {i}.'
    if i == 0: return 'Nothing higher stands to the left of position 0, so any water there would run off.'
    if i == 1: return f'The ground is as high as its lower wall, {g}, so nothing can collect.'
    side = 'either side' if l == g == r else 'the left' if l == g else 'the right'
    return f'Nothing on {side} of position {i} is higher than its ground, {g}, so water would spill away.'
scene(42, 'brute', view=view, start='for index',
      plan=['Stand on one position', 'Find the tallest wall on each side', 'The lower of the two sets the water level'],
      intro='Water above a position is held in by a wall on each side. For every position, search both sides for its tallest wall.',
      steps=[step('total_water += water', plan=2, tone=lambda s: 'good' if s.water else 'info', calc=lambda s: f'min({s.left_max}, {s.right_max}) − {s.height[s.index]} = {s.water}',
                  title=lambda s: f'Position {s.index} holds {s.water}' if s.water else f'Position {s.index} stays dry',
                  say=why42b)],
      gap=lambda s: f'To find these two, positions 0 to {s.index} and {s.index} to {len(s.height) - 1} were each scanned one wall at a time.',
      facts=lambda s: cards(s, 'index left_max right_max water total_water:good'),
      outro=lambda s: f'{s._result} units in total. Both side searches were repeated from scratch at every position, which is what the two-pointer version avoids.')
def view(s):
    h, n = s.height, len(s.height); l, r = s.left, s.right; lv = levels(h)
    if s._phase == 'start': l, r = 0, n - 1
    done, here = set(), None
    if s._phase == 'end': done = set(range(n)); l = r = None
    else:
        done = set(range(l)) | set(range(r + 1, n))
        if s._phase == 'step' and s._tag != 'moved': here = l if left_side42(s) else r
    return [bars('Ground height, with counted water', h, water={j: (lv[j], 'info') for j in done | ({here} if here is not None else set())},
                 ptr=[('L', l, 'good'), ('R', r, 'active')], mark={j: 'dim' for j in done} if s._phase != 'end' else {})]
left_side42 = lambda s: (s._prev.left_max or 0) <= (s._prev.right_max or 0)
here42 = lambda s: s.left if left_side42(s) else s.right
def next42(s):
    if s.left > s.right: return 'The pointers have crossed, so every position is settled.'
    a, b = s.left_max, s.right_max
    if a == b: return f'The tallest walls seen are equal, {a} on each side. A tie goes left, so the next position to settle is {s.left}.'
    return f'The tallest wall seen from the left is {a} and from the right {b}. The ' + (f'left one is lower, so settle position {s.left} next.' if a < b else f'right one is lower, so settle position {s.right} next.')
def why42(s):
    left = left_side42(s)
    side, other = ('left', 'right') if left else ('right', 'left')
    pm, po = (s._prev.left_max or 0, s._prev.right_max or 0) if left else (s._prev.right_max or 0, s._prev.left_max or 0)
    m, g = s.left_max if left else s.right_max, s.height[here42(s)]
    if here42(s) == 0: return 'Work on the side whose tallest wall is lower; a tie goes left. This ground is the first wall seen from the left, so nothing collects.'
    if s.water and s.total_water == s.water: return f'The {other} side already has a wall of {po}, no lower than the {side} wall of {m}. So the {side} wall alone sets the level here.'
    if s.water: return f'{side.title()} side ({pm} ≤ {po}): ground {g} under a wall of {m} holds {s.water}.'
    return f'{side.title()} side ({pm} ≤ {po}): ground {g} is now the tallest seen from the {side}, so it holds nothing.'
scene(42, 'fast', view=view, start='while left <= right',
      plan=['Compare the tallest wall seen from each end', 'Settle one position on the lower side', 'Then move that pointer inward'],
      intro='The water level depends only on the lower of the two walls. So always settle a position on the side whose tallest wall is lower: that side is already decided.',
      steps=[step('total_water += water', plan=1, tone=lambda s: 'good' if s.water else 'move',
                  calc=lambda s: f'{s.left_max if left_side42(s) else s.right_max} − {s.height[here42(s)]} = {s.water}',
                  title=lambda s: f'Position {here42(s)} holds {s.water}' if s.water else f'Position {here42(s)} stays dry', say=why42),
             step('left += 1', plan=2, tone='move', where=tag('moved'), title=lambda s: f'Position {s.left - 1} is settled: move L to {s.left}', say=lambda s: next42(s)),
             step('right -= 1', plan=2, tone='move', where=tag('moved'), title=lambda s: f'Position {s.right + 1} is settled: move R to {s.right}', say=lambda s: next42(s))],
      facts=lambda s: cards(s, 'left_max:good right_max:active water total_water:good', **(dict(water=None) if s._tag == 'moved' else {})),
      outro=lambda s: f'{s._result} units, with every position settled exactly once and no side searches.')

# ---------------------------------------------------------------- 424 Longest Repeating Character Replacement
def common(counts): return max(counts, key=counts.get) if counts and max(counts.values()) else None
def view(s):
    l, r = s.left, s.right; w = (l, r) if s.has('left', 'right') and s._phase != 'end' else (None, None)
    tone = None
    if w[0] is not None:
        tone = 'good' if true_need424(s) <= s.k else 'info' if r - l + 1 - s.max_frequency <= s.k else 'bad'
    counts = s.counts
    if s._phase == 'end':
        w, tone = win424(s), 'good'
        part = s.s[w[0]:w[1] + 1]
        counts = {c: part.count(c) for c in dict.fromkeys(part)}
    c = common(counts)
    return [array('text', s.s, window=(*w, tone), ptr=[('start', w[0], 'info'), ('end', w[1], 'active')],
                  mark={i: 'pink' for i in range(w[0], w[1] + 1) if s.s[i] != c} if w[0] is not None else {}),
            mapping('Letters in the highlighted window', counts, mark={c: 'info'} if c is not None else {})]
def win424(s):
    n, size = len(s.s), s._result
    return next((i, i + size - 1) for i in range(n - size + 1) if size - max(s.s[i:i + size].count(c) for c in set(s.s[i:i + size])) <= s.k)
def true_need424(s):
    part = s.s[s.left:s.right + 1]
    return len(part) - max((part.count(c) for c in set(part)), default=0)
need = lambda s: s.right - s.left + 1 - s.max_frequency
size424 = lambda s: f'{s.right - s.left + 1} letter' + ('s' if s.right > s.left else '')
win_facts = lambda s: [('Count-map entries', len(s.counts or {}), 'info'), ('Best length', s.max_length, 'good')] if s._phase != 'end' else []
fit_calc = lambda s: f'{size424(s)} − {s.max_frequency} most common = {need(s)} to replace'
seen_calc424 = lambda s: f'{size424(s)} − {s.max_frequency} (highest count seen) = {need(s)}'
def need_of424(text): return len(text) - max(text.count(c) for c in set(text))
def first_break424(s): return s.right > s.left and need_of424(s.s[s.left:s.right]) <= s.k
def pass424(s):
    part, size, n, m = s.s[s.left:s.right + 1], s.right - s.left + 1, need(s), s.max_length
    if not up424(s): return f'"{part}" is within the limit at length {size}, ' + (f'which only ties the best of {m}.' if size == m else f'shorter than the best of {m}.')
    if size == 1: return f'One letter needs no changes. A window works when it needs at most {s.k} replacement.'
    if not n: return f'"{part}" is already one letter, so length {size} is reachable for free.'
    return f'{n} replacement turns "{part}" into all one letter, so length {size} is reachable.'
def fail424(s):
    part, n = s.s[s.left:s.right + 1], need(s)
    if not first_break424(s): return f'"{part}" needs {n}. A longer window never needs fewer, so start {s.left} stays over the limit.'
    if s.left == 0: return f'Needing {n} changes is over the limit of {s.k}. A longer window never needs fewer, though this way still tries every end.'
    return f'Start {s.left} first breaks at "{part}", which needs {n}. The best so far is {s.max_length}.'
up424 = lambda s: s.max_length > (s._prev.max_length or 0)
scene(424, 'brute', view=view, start='for left',
      plan=['Fix where the window starts', 'Extend it one letter at a time', 'Keep it if few enough letters need replacing'],
      intro=lambda s: f'A window can become all one letter by replacing everything except its most common letter. Test every window against the limit of {s.k}.',
      steps=[step('if right - left + 1 - max_frequency <= k', plan=2, tone='bad', calc=fit_calc, where=lambda s: not s._branch,
                  title=lambda s: f'"{s.s[s.left:s.right + 1]}" needs too many', say=fail424),
             step('max_length = max', plan=2, tone=lambda s: 'good' if up424(s) else 'info', calc=fit_calc,
                  title=lambda s: f'"{s.s[s.left:s.right + 1]}" from position {s.left} works', say=pass424)],
      facts=lambda s: cards(s, 'k:alt left right max_frequency max_length:good'),
      outro=lambda s: f'The longest window that fits is {s._result}. Counting restarted for every start position.')
def grow_say424(s):
    part, size, n = s.s[s.left:s.right + 1], s.right - s.left + 1, need(s)
    if n > s.k:
        if s.right == s.k + s.max_frequency and s.left == 0: return f'Over the limit of {s.k}: the window must give up a letter on the left.'
        return f'Taking in "{s.char}" needs {n} changes again, so the left end has to move.'
    if true_need424(s) > s.k: return 'This window is not really valid, but it is no longer than one already proven, so the answer stays honest.'
    if not n: return f'"{part}" is all one letter, so nothing needs replacing.'
    return f'"{part}" needs only {n} change, within the limit of {s.k}, so length {size} stands.'
def drop_say424(s):
    part, t = s.s[s.left:s.right + 1], true_need424(s)
    if t <= s.k: return f'"{part}" is valid at length {len(part)}. Only a longer valid window could improve the answer.'
    if s.left == 1: return f'"{part}" really needs {t} changes. The saved count of {s.max_frequency} came from an earlier window. It still caps the length at {s.max_frequency + s.k}, already reached by "{s.s[:s.max_length]}".'
    return f'"{part}" needs {t} changes. It ties the proven best of {s.max_length}. Going longer would require beating the saved frequency of {s.max_frequency}.'
scene(424, 'fast', view=view, start='for right',
      plan=['Extend the window to the right', 'Compare with the highest letter count seen', 'Too many? Drop the leftmost letter', 'Record a longer window'],
      intro=lambda s: f'Slide one window along the text. It fits when its length minus its most common letter count is at most {s.k}. Never lower the saved count: only a higher one can give a longer answer.',
      steps=[step('max_frequency = max', plan=1, tone=lambda s: 'info' if need(s) <= s.k else 'bad', calc=seen_calc424,
                  title=lambda s: f'Take in "{s.char}"', say=grow_say424),
             step('left += 1', plan=2, tone='move', calc=seen_calc424, title=lambda s: f'Drop "{s.s[s.left - 1]}" from the left',
                  say=drop_say424),
             step('max_length = max', plan=3, tone='good', where=lambda s: s.max_length > (s._prev.max_length or 0), title=lambda s: f'Best length is now {s.max_length}', say=lambda s: 'A single letter always fits, so the best starts at 1.' if s.max_length == 1 else f'"{s.s[s.left:s.right + 1]}" is the longest window that fits so far.')],
      facts=lambda s: cards(s, 'k:alt left right max_frequency max_length:good'),
      outro=lambda s: f'The highlighted window has length {s._result} and needs at most {s.k} replacement. One window slid along the text once, with no restart for each start position.')

# ---------------------------------------------------------------- 242 Valid Anagram
def runs242(s):
    w, out, i = s.sorted_s, [], 0
    while i < len(w):
        j = i
        while j < len(w) and w[j] == w[i]: j += 1
        out.append((i, j)); i = j
    return out
same242 = lambda s: s.sorted_s[slice(*s._sub)] == s.sorted_t[slice(*s._sub)]
def block242(s):
    a, b = s._sub; c, k = s.sorted_s[a], b - a
    if not same242(s): return 'The two lists differ here, so the words are not anagrams.'
    many = f'{k} copies of "{c}"' if k > 1 else f'one "{c}"'
    if a == 0: return f'Both lists open with {many}. Equal lists must agree at every position, so walk along them together.'
    if b == len(s.sorted_s): return f'The last position holds "{c}" in both lists, so there is no mismatch anywhere.'
    return f'Position {a} holds "{c}" in both lists.' if k == 1 else f'Positions {a} to {b - 1} hold "{c}" in both lists.'
def view(s):
    mark = {i: 'info' for i in range(*s._sub)} if s._sub is not None else {}
    # Before a word is sorted, its own letters stand in the same place, so sorting is seen as a change of order.
    return [array('first word (letters move when sorted)', s.sorted_s or list(s.s), index=False, mark=mark),
            array('second word (letters move when sorted)', s.sorted_t or list(s.t), index=False, mark=mark)]
scene(242, 'brute', view=view, start='sorted_s = sorted(s)',
      plan=['Sort the letters of the first word', 'Sort the letters of the second word', 'Compare the sorted lists position by position'],
      intro='Two words are anagrams when they use the same letters the same number of times. Sorting both words puts the letters in a fixed order, so the two lists can be compared directly.',
      steps=[step('sorted_s = sorted(s)', plan=0, tone='move', title='Sort the first word',
                  calc=lambda s: f'"{s.s}" → "{"".join(s.sorted_s)}"',
                  say='Arrange its letters alphabetically. Any rearrangement of the same letters gives the same sorted list.'),
             step('sorted_t = sorted(t)', plan=1, tone='move', title='Sort the second word',
                  calc=lambda s: f'"{s.t}" → "{"".join(s.sorted_t)}"',
                  say='Both words are now in the same form. If they are anagrams, the two lists must match letter for letter.'),
             step('return sorted_s == sorted_t', before=True, plan=2, expand=runs242,
                  tone=lambda s: 'good' if same242(s) else 'bad',
                  title=lambda s: f'The "{s.sorted_s[s._sub[0]]}" block: ' + ('same' if same242(s) else 'different'),
                  calc=lambda s: f'"{"".join(s.sorted_s[slice(*s._sub)])}" and "{"".join(s.sorted_t[slice(*s._sub)])}"',
                  say=block242)],
      facts=lambda s: cards(s, 's:plain t:plain sorted_s sorted_t', sorted_s=s.sorted_s and ''.join(s.sorted_s), sorted_t=s.sorted_t and ''.join(s.sorted_t)),
      outro=lambda s: f'Both lists read "{"".join(s.sorted_s)}", so the answer is {s._result}. Putting letters in order is more than the question needs; the next version only counts them.')

def view(s):
    i = s.index
    ended = s._phase == 'end'
    # The first loop leaves the tally at i + 1 letters; the second loop removes one per step.
    # For the odd-length example this is unambiguous.
    second = i is not None and s.counts is not None and sum(s.counts.values()) != i + 1
    live = i is not None and not ended
    return [array('first word', list(s.s), ptr=[('now', i, 'active')] if live and not second else [],
                  mark={j: 'done' for j in range(i + 1)} if live and not second else {}),
            array('second word', list(s.t), ptr=[('now', i, 'active')] if live and second else [],
                  mark={j: 'done' for j in range(i + 1)} if live and second else {}),
            mapping('tally of letters', s.counts, side=True)]
def count242(s):
    c, n = s.char, s.counts[s.char]
    if s.index == 0: return f'Start the tally with "{c}". Each letter counted here is one the second word may use once.'
    return f'"{c}" has not appeared before, so it gets its own entry.' if n == 1 else f'A repeat: the second word may now use "{c}" {n} times.'
def spend242(s):
    c, n = s.char, s.counts[s.char]
    if s.index == 0: return f'Now spend the tally on the second word, starting with "{c}". Finding nothing left to spend would mean False.'
    if not sum(s.counts.values()): return f'The last "{c}" is spent and the whole tally is empty.'
    if n == 0: return f'No "{c}" remains. Meeting one more would end the check with False.'
    return f'That leaves {n} of "{c}" still unused.'
scene(242, 'fast', view=view, start='if len(s) != len(t)',
      plan=['Tally the letters of the first word', 'Use up one tally for each letter of the second word', 'No tally left for a letter? Not an anagram'],
      intro='Instead of sorting, count letters. Build a tally from the first word, then use it up with the second word. A letter with no tally left means the words cannot match.',
      steps=[step('counts[char] = counts.get(char, 0) + 1', plan=0, tone='info', title=lambda s: f'Count "{s.char}" in the first word',
                  calc=lambda s: f'tally of "{s.char}" → {s.counts[s.char]}',
                  say=count242),
             step('if counts.get(char, 0) == 0', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'No "{s.char}" left to match',
                  say=lambda s: f'The second word needs a "{s.char}" the first word does not have, so the answer is False.'),
             step('counts[char] -= 1', plan=1, tone='move', title=lambda s: f'Use up one "{s.char}"',
                  calc=lambda s: f'tally of "{s.char}" → {s.counts[s.char]}',
                  say=spend242)],
      facts=lambda s: cards(s, 's:plain t:plain index char counts'),
      outro=lambda s: f'Every letter of the second word found a tally, and the lengths match, so the answer is {s._result}. Each letter was read once.')

# ---------------------------------------------------------------- 125 Valid Palindrome
def ch(c): return {' ': 'the space', "'": 'the apostrophe', ',': 'the comma', ':': 'the colon'}.get(c, f'"{c}"')
def view(s):
    comparing = s._sub is not None
    m = {}
    if comparing:
        n = len(s.cleaned)
        m = {s._sub: 'info', n - 1 - s._sub: 'alt'}
    live = s.index is not None and s._phase != 'end' and not comparing
    return [array('sentence', list(s.s), ptr=[('now', s.index, 'active')] if live else []),
            chips('letters kept, in order', s.cleaned or [], mark=m, empty='none yet')]
def skipped125(s):
    i, c = s.index, s.char
    if c == ' ' and c not in s.s[:i]: return 'A space is not a letter or digit, so it never enters the clean list.'
    if c != ' ' and all(x.isalnum() or x == ' ' for x in s.s[:i]): return 'Punctuation is dropped too. Only letters and digits decide the answer.'
    name = ch(c)
    return f'{name[0].upper() + name[1:]} at position {i} is not a letter or digit, so the clean list stays as it is.'
def keep125(s):
    i, c, n = s.index, s.char, len(s.cleaned)
    if n == 1: return f'Letters and digits are copied in lowercase, so case never matters. "{c}" goes in as "{c.lower()}".'
    if n == sum(x.isalnum() for x in s.s): return f'"{c}" is the last one. All {n} letters are in, with spaces and marks gone.'
    if not s.s[i - 1].isalnum(): return f'"{c}" follows directly after "{s.cleaned[-2]}": the clean list does not remember what sat between them.'
    return f'"{c}" at position {i} is a letter, so it is added as "{c.lower()}".'
def pair125(s):
    i, n = s._sub, len(s.cleaned); j = n - 1 - i
    a, b = s.cleaned[i], s.cleaned[j]
    if a != b: return f'"{a}" and "{b}" differ, so the text is not a palindrome.'
    if i == 0: return 'Compare the first letter with the last, then work inward. A single mismatch would make the answer False.'
    if i == n // 2 - 1: return f'The innermost pair, "{a}" and "{b}", agrees too. No pair is left that could differ.'
    return f'"{a}" at position {i} agrees with its mirror at position {j}. Pairs left: {n // 2 - 1 - i}.'
scene(125, 'brute', view=view, start='cleaned = []',
      plan=['Skip anything that is not a letter or digit', 'Keep each letter in lowercase, in order', 'Compare mirror-image pairs'],
      intro='A palindrome reads the same forwards and backwards. The direct way: build a clean list of letters, then compare it with its reverse.',
      steps=[step('if char.isalnum()', where=lambda s: not s.char.isalnum(), plan=0, tone='move', title=lambda s: f'Skip {ch(s.char)}',
                  say=skipped125),
             step('cleaned.append(char.lower())', plan=1, tone='good', title=lambda s: f'Keep "{s.char.lower()}"',
                  calc=lambda s: f'kept so far: {"".join(s.cleaned)}',
                  say=keep125),
             step('return cleaned == cleaned[::-1]', before=True, plan=2, expand=lambda s: range(len(s.cleaned) // 2),
                  tone=lambda s: 'good' if s.cleaned[s._sub] == s.cleaned[len(s.cleaned) - 1 - s._sub] else 'bad',
                  title=lambda s: f'Pair {s._sub + 1}: "{s.cleaned[s._sub]}" with "{s.cleaned[len(s.cleaned) - 1 - s._sub]}"',
                  calc=lambda s: f'positions {s._sub} and {len(s.cleaned) - 1 - s._sub}',
                  say=pair125)],
      facts=lambda s: cards(s, 'index char cleaned', char={' ': 'space'}.get(s.char, s.char) if s._sub is None else None, index=s.index if s._sub is None else None),
      outro=lambda s: f'The letters read the same both ways, so the answer is {s._result}. The cleaned list cost extra space, and the reverse was made in full.')

def view(s):
    ended = s._phase == 'end'
    l, r = (None, None) if ended or s.left is None else (s.left, s.right)
    marks = {j: 'dim' for j in range(len(s.s)) if l is not None and (j < l or j > r)}
    if l is not None and s._branch is False and s.s[l].isalnum() and s.s[r].isalnum() and s.s[l].lower() == s.s[r].lower():
        marks.update({l: 'good', r: 'good'})
    return [array('sentence', list(s.s), ptr=[('L', l, 'info'), ('R', r, 'active')], mark=marks)]
skip_left = lambda s: not s.s[s.left - 1].isalnum()
skip_right = lambda s: not s.s[s.right + 1].isalnum()
def skip125(s, p, mover, waiter, at):
    name = ch(s.s[p]); name = name[0].upper() + name[1:]
    if all(c.isalnum() for c in s.s[:p]): return f'{name} is not a letter or digit, so it has no mirror partner. Only {mover} moves past it.'
    return f'{name} at position {p} is skipped too, while {waiter} waits on "{s.s[at]}".'
def match125(s):
    a, b = s.s[s.left], s.s[s.right]
    inside = sum(c.isalnum() for c in s.s[s.left + 1:s.right])
    if not any(c.isalnum() for c in s.s[:s.left]): return 'A palindrome needs its outer letters to agree, ignoring case. These do, so both ends can step inward.'
    if not inside: return f'The innermost pair, "{a}" and "{b}", agrees. No letters lie between them, so every pair is checked.'
    return f'"{a}" mirrors "{b}", so step inward again. Letters still between them: {inside}.'
scene(125, 'fast', view=view, start='while left < right',
      plan=['Skip anything that is not a letter or digit', 'Compare the outer letters; on a match, move both inward'],
      intro='Read from both ends at once, ignoring anything that is not a letter or digit. One mismatched pair settles the answer as False, so no cleaned copy is needed.',
      steps=[step('left += 1', plan=0, tone='move', where=skip_left, title=lambda s: f'Skip {ch(s.s[s.left - 1])} on the left',
                  say=lambda s: skip125(s, s.left - 1, 'L', 'R', s.right)),
             step('right -= 1', plan=0, tone='move', where=skip_right, title=lambda s: f'Skip {ch(s.s[s.right + 1])} on the right',
                  say=lambda s: skip125(s, s.right + 1, 'R', 'L', s.left)),
             step('elif s[left].lower() != s[right].lower()', plan=1, tone='good', where=lambda s: not s._branch,
                  title=lambda s: f'"{s.s[s.left]}" and "{s.s[s.right]}" match', calc=lambda s: f'"{s.s[s.left].lower()}" = "{s.s[s.right].lower()}" ignoring case',
                  say=match125)],
      facts=lambda s: cards(s, 'left right'),
      outro=lambda s: f'The ends met with every outer pair matching, so the answer is {s._result}. The ends only moved inward, so no character needed a second look.')

# ---------------------------------------------------------------- 121 Best Time to Buy and Sell Stock
def best121(p): return max(((i, j) for i in range(len(p)) for j in range(i + 1, len(p))), key=lambda q: p[q[1]] - p[q[0]])
def view(s):
    if s._phase == 'end':
        i, j = best121(s.prices)
        return [bars('Price on each day', s.prices, ptr=[('buy', i, 'good'), ('sell', j, 'good')], mark={i: 'good', j: 'good'})]
    return [bars('Price on each day', s.prices, ptr=[('buy', s.buy, 'info'), ('sell', s.sell, 'active')])]
beats_best = lambda s: s.profit > (s._prev.max_profit or 0)
gain121 = lambda v: f'profit {v}' if v >= 0 else f'loses {-v}'
def done121(s): return s.sell == len(s.prices) - 1
def brute121(s):
    paid, price = s.prices[s.buy], s.prices[s.sell]; before = s._prev.max_profit or 0
    gains = [p - paid for p in s.prices[s.buy + 1:]]
    if beats_best(s):
        return f'The first trade that makes money: {s.profit} is the new best.' if not before else f'{s.profit} beats {before}, so it becomes the new best.'
    if done121(s):
        if max(gains) <= 0: return f'No later price rises above {paid}, so buying on this day can never make money.'
        return f'Buying at {paid}, the later days give {", ".join(map(fmt, gains))}. The best stays {s.max_profit}.'
    if s.profit < 0: return f'Paying {paid} and selling at {price} would lose money, so the record of {s.max_profit} is untouched.'
    return f'A gain of {s.profit} from buying at {paid} does not beat {s.max_profit}.'
def fast121(s):
    before = s._prev.max_profit or 0
    if s.index == 0: return 'On the first day there is nothing earlier to buy from, so nothing can be earned yet.'
    if beats_best(s):
        if not before: return f'Buying at {s.min_price}, the cheapest price so far, and selling today gives {s.profit}: the first gain.'
        return f'Same cheap purchase, a higher sale: {s.profit} replaces {before}.'
    if s.profit < 0: return f'{s.price} is below the cheapest earlier price, {s.min_price}, so selling today cannot pay.'
    return f'Even bought at {s.min_price}, selling at {s.price} earns {s.profit}. The earlier {s.max_profit} still stands.'
scene(121, 'brute', view=view, start='for buy',
      plan=['Pick a day to buy', 'Measure selling on every later day', 'Keep the best profit'],
      intro='You may buy on one day and sell on a later day. The direct way: try every buy day with every later sell day, and keep the best profit.',
      steps=[step('max_profit = max(max_profit, profit)', plan=lambda s: 2 if beats_best(s) else 1, tone=lambda s: 'good' if beats_best(s) else 'info',
                  title=lambda s: f'Every sale after buying at {s.prices[s.buy]} is checked' if done121(s) and not beats_best(s) else f'Buy at {s.prices[s.buy]}, sell at {s.prices[s.sell]}: {gain121(s.profit)}',
                  calc=lambda s: f'{fmt(s.prices[s.sell])} − {fmt(s.prices[s.buy])} = {fmt(s.profit)}',
                  say=brute121)],
      gap=lambda s: 'Buying on the last day leaves no later day to sell on, so there is no trade to measure.',
      facts=lambda s: cards(s, 'buy sell profit max_profit:good'),
      outro=lambda s: f'The best profit is {s._result}. Every buy day was still tried against every later day, even days too expensive to ever pay off.')

def view(s):
    p = s.prices
    if s._phase == 'end':
        i, j = best121(p)
        return [bars('Price on each day', p, ptr=[('buy', i, 'good'), ('sell', j, 'good')], mark={i: 'good', j: 'good'})]
    cheap = p.index(s.min_price) if s.min_price is not None else None
    return [bars('Price on each day', p, ptr=[('cheapest', cheap, 'info'), ('today', s.index, 'active')], level=(s.min_price, ''))]
scene(121, 'fast', view=view, start='for index',
      plan=['Track the cheapest price seen so far', 'Sell today: measure the profit', 'New low today? Remember it'],
      intro='Only one pass is needed. For any selling day, the best buy is the cheapest day before it, so carry that cheapest price forward as you go.',
      steps=[step('max_profit = max(max_profit, profit)', plan=1, tone=lambda s: 'good' if beats_best(s) else 'info',
                  title=lambda s: f'Sell today at {s.price}: {gain121(s.profit)}',
                  calc=lambda s: f'{fmt(s.price)} − {fmt(s.min_price)} = {fmt(s.profit)}',
                  say=fast121),
             step('min_price = min(min_price, price)', plan=2, tone='move', where=lambda s: s.price < s._prev.min_price,
                  title=lambda s: f'New low: {fmt(s.min_price)}',
                  say=lambda s: 'Cheaper than every earlier day, so later sales are measured from here.')],
      facts=lambda s: cards(s, 'index price min_price profit max_profit:good'),
      outro=lambda s: f'The best profit is {s._result}. Each day was seen once, and the cheapest price was carried forward instead of searched again.')

# ---------------------------------------------------------------- 49 Group Anagrams
def sig(k): return ' '.join(f'{chr(97 + i)}{c}' for i, c in enumerate(k) if c)
def view(s):
    gs = s.groups or []
    rows = [[str(k + 1), sorted49(g[0]), ', '.join(g)] for k, g in enumerate(gs)]
    marks = {k: 'good' for k, g in enumerate(gs) if s._phase == 'end' or s.word in g}
    # The group being compared with this word: the same word's earlier frame had it as current group.
    cmp = s.group if s.group and s._prev is not None and s._prev.word == s.word and s.word not in s.group else None
    if cmp:
        marks.update({k: 'info' for k, g in enumerate(gs) if g and g[0] == cmp[0] and k not in marks})
    live = s.index is not None and s._phase != 'end'
    return [array('words', s.strs, ptr=[('now', s.index, 'active')] if live else [],
                  mark={j: 'done' for j in range(s.index)} if live else {}),
            table('Groups so far', ['group', 'sorted letters', 'words'], rows, mark=marks)]
sorted49 = lambda w: ''.join(sorted(w))
def miss49(s):
    mine, theirs, at = ''.join(s.key), sorted49(s.group[0]), s.groups.index(s.group)
    if len(s.groups) == 1: return f'"{s.word}" sorts to "{mine}", but the only group so far has "{theirs}".'
    if at == len(s.groups) - 1: return f'"{theirs}" differs from "{mine}" as well, and no group is left to try.'
    return f'"{theirs}" is not "{mine}", so "{s.word}" does not belong with "{s.group[0]}". Try the next group.'
scene(49, 'brute', view=view, start='groups = []',
      plan=['Sort the letters to get a signature', 'Compare with each existing group', 'No match: start a new group'],
      intro='Words in one group are anagrams, so they share the same sorted letters. Each word is compared with the first word of each group until its signature matches.',
      steps=[step('key = sorted(word)', plan=0, tone='info', where=tag('new'), title=lambda s: f'Signature of "{s.word}": "{"".join(s.key)}"',
                  say=lambda s: 'Sort the letters to get a signature. Anagrams share it, so it decides which group a word belongs to.' if s.index == 0 else
                      f'Sort the letters of "{s.word}", then compare them with each group in turn, starting with the group of "{s.groups[0][0]}".'),
             step('if sorted(group[0]) == key', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Not the group of "{s.group[0]}"',
                  calc=lambda s: f'"{sorted49(s.group[0])}" vs "{"".join(s.key)}"', say=miss49),
             step('group.append(word)', plan=1, tone='good', title=lambda s: f'"{s.word}" joins the group of "{s.group[0]}"',
                  calc=lambda s: f'"{sorted49(s.group[0])}" = "{"".join(s.key)}"',
                  say=lambda s: f'"{s.word}" sorts to "{"".join(s.key)}", just like "{s.group[0]}". It joins that group, and the search stops.'),
             step('groups.append([word])', plan=2, tone='good', where=tag('new'), title=lambda s: f'"{s.word}" starts a new group',
                  say=lambda s: f'There are no groups yet, so "{s.word}" starts the first one.' if s.index == 0 else
                      f'Nothing matched, so "{s.word}" opens a group that its later anagrams can join.')],
      facts=lambda s: cards(s, 'index word key group groups', key=s.key and ''.join(s.key), groups=None if s.groups is None else f'{len(s.groups)} entr' + ('y' if len(s.groups) == 1 else 'ies'), group=None if s._tag == 'new' or not s.group else ', '.join(s.group)),
      outro=lambda s: f'{len(s._result)} groups. Group order and word order within each group can vary. Every word was tried against existing groups until one matched.')

def view(s):
    ended = s._phase == 'end'
    live = s.index is not None and not ended
    cur = tuple(s.counts) if s.counts is not None and live else None
    done = len(s.strs) if ended else (s.index or 0)
    return [array('words', s.strs, ptr=[('now', s.index, 'active')] if live else [], mark={j: 'done' for j in range(done)}),
            mapping('groups: letter counts → words (a1 e1 t1 = one a, one e, one t)', s.groups, key=sig, value=lambda w: ', '.join(w), mark={cur: 'info'} if cur else {}, side=False)]
def key49(s):
    if s.index == 0: return 'Count how often each letter occurs. Anagrams give identical counts, so the counts themselves are the key. The letters are not sorted.'
    if s.key in s.groups: return f'"{s.word}" counts exactly like "{s.groups[s.key][0]}", so it produces the same key.'
    return f'No stored key has these counts, so "{s.word}" is not an anagram of any earlier word.'
def add49(s):
    if s.key in (s._prev.groups or {}): return f'The list under {sig(s.key)} grows to {", ".join(s.groups[s.key])}. No other group was looked at.'
    if s.index == 0: return f'The map is empty, so the key {sig(s.key)} gets a new list holding "{s.word}".'
    return f'The key {sig(s.key)} gets its own list, starting with "{s.word}".'
scene(49, 'fast', view=view, start='groups = {}',
      plan=['Count the letters of each word', 'Use the counts as the group key', 'Add the word to its key\'s list'],
      intro='Anagrams use each letter the same number of times. So the letter counts can be the group key, and each word goes straight into its group.',
      steps=[step('key = tuple(counts)', plan=1, tone='info', title=lambda s: f'"{s.word}" has the counts {sig(s.key)}',
                  calc=lambda s: ', '.join(f'{chr(97 + i)} × {c}' for i, c in enumerate(s.counts) if c),
                  say=key49),
             step('groups.setdefault(key, []).append(word)', plan=2,
                  tone=lambda s: 'info' if s.key in (s._prev.groups or {}) else 'good',
                  title=lambda s: f'"{s.word}" joins the group {sig(s.key)}' if s.key in (s._prev.groups or {}) else f'New group for {sig(s.key)}',
                  say=add49)],
      gap=lambda s: f'The letters of "{s.word}" were counted one at a time. The key shows the finished counts.',
      facts=lambda s: cards(s, 'index word key groups', groups=None if s.groups is None else f'{len(s.groups)} entr' + ('y' if len(s.groups) == 1 else 'ies'), key=s.key and ' '.join(f'{chr(97 + i)}{n}' for i, n in enumerate(s.key) if n)),
      outro=lambda s: f'{len(s._result)} groups from one pass. The display follows first encounters, and any group order or word order within a group is valid.')

# ---------------------------------------------------------------- 238 Product of Array Except Self
def prod(xs):
    p = 1
    for x in xs: p *= x
    return p
def view(s):
    i, ended = s.index, s._phase == 'end'
    appended = i is not None and len(s.answer or []) > i
    ptr, mark = [], {}
    if i is not None and not ended:
        if appended:
            ptr, mark = [('position', i, 'good')], {i: 'good'}
        else:
            ptr = [('position', i, 'active')] + ([('other', s.other, 'info')] if s.other is not None else [])
            mark = {i: 'dim', **{k: 'done' for k in range(s.other + 1) if k != i}}
    return [array('nums', s.nums, ptr=ptr, mark=mark),
            chips('answers so far', s.answer or [], empty='none yet')]
def mul238(s):
    i, o = s.index, s.other; x, out = fmt(s.nums[o]), fmt(s.nums[i])
    if o == (1 if i == 0 else 0):
        return f'Position 0 leaves out its own value, {out}. Multiply all the others, starting from 1.' if i == 0 else f'A fresh product for position {i}: start again from 1 and leave out {out}.'
    if o == i + 1: return f'Step over {out}, the value being left out, and continue with {x}.'
    if all(k == i for k in range(o + 1, len(s.nums))): return f'{x} is the last one, so every value except {out} is now in.'
    return f'{x} brings the product to {fmt(s.product)}.'
scene(238, 'brute', view=view, start='answer = []',
      plan=['Pick one position to leave out', 'Multiply in every other value', 'Store the product for this position'],
      intro='For each position, multiply every other value together. This is simple and correct, but the same multiplications are repeated for each position.',
      steps=[step('product *= nums[other]', plan=1, tone='info', title=lambda s: f'Position {s.index}: multiply in {fmt(s.nums[s.other])}',
                  calc=lambda s: ' × '.join(['1'] + [fmt(s.nums[k]) for k in range(s.other + 1) if k != s.index]) + f' = {fmt(s.product)}',
                  say=mul238),
             step('answer.append(product)', plan=2, tone='good', title=lambda s: f'Position {s.index} gets {fmt(s.product)}',
                  say=lambda s: f'{", ".join(fmt(x) for k, x in enumerate(s.nums) if k != s.index)} multiply to {fmt(s.product)}. The {fmt(s.nums[s.index])} sitting here played no part.')],
      gap=lambda s: f'Position {s.index} itself is the one left out, so its {fmt(s.nums[s.index])} is not multiplied in.',
      facts=lambda s: cards(s, 'index other product answer'),
      outro=lambda s: f'The answer is {fmt(s._result)}. Each position multiplied all the other values again, although neighbouring positions share almost all of them.')

def view(s):
    i, ended = s.index, s._phase == 'end'
    ptr = [('now', i, 'active')] if i is not None and not ended else []
    done = {k: 'done' for k in range(len(s.nums))} if ended else {}
    t = s._tag if not ended else None; mark = {}
    if i is not None and t:
        # Colour exactly the values whose product is being used, so "everything to the left" can be seen.
        if t in ('left', 'grow', 'both'): mark.update({k: 'info' for k in range(i + (t == 'grow'))})
        if t in ('both', 'fold'): mark.update({k: 'alt' for k in range(i + (t == 'both'), len(s.nums))})
    return [array('nums (blue: product on the left, purple: product on the right)', s.nums, ptr=ptr, mark=mark),
            array('answer', s.answer, ptr=ptr, mark=done)]
def left238(s):
    i = s.index
    if i == 0: return 'Nothing sits left of position 0, so its left product is 1. The running product starts there.'
    before = ', '.join(fmt(x) for x in s.nums[:i])
    return f'Left of position {i}: {before}. Their product, {fmt(s.answer[i])}, is written here before {fmt(s.nums[i])} joins it.'
def grow238(s):
    i = s.index
    if i == len(s.nums) - 1: return f'The left pass ends here. No position follows, so {fmt(s.prefix)} is not needed again.'
    if i == 0: return f'Only now multiply {fmt(s.nums[i])} in, so the next position sees it on its left.'
    return f'Position {i + 1} will find {fmt(s.prefix)} waiting: everything up to and including {fmt(s.nums[i])}.'
def both238(s):
    i = s.index
    if i == len(s.nums) - 1: return f'Nothing lies right of position {i}, so the right product is 1 and the left product is already the answer.'
    after = ', '.join(fmt(x) for x in s.nums[i + 1:])
    return f'Right of position {i}: {after}. Multiplying their product, {fmt(s.suffix)}, into the left product completes it.'
def fold238(s):
    i = s.index
    if i == 0: return f'The right pass ends here. No position is left to use {fmt(s.suffix)}, and every answer is complete.'
    if i == len(s.nums) - 1: return f'Fold {fmt(s.nums[i])} in only after using the position, so position {i - 1} sees it on its right.'
    return f'Position {i - 1} needs every value after it, and that is now {fmt(s.suffix)}.'
scene(238, 'fast', view=view, start='answer = [1] * len(nums)',
      plan=['Left pass: store the product of everything before each position', 'Right pass: multiply in the product of everything after', 'Each position is left × right'],
      intro='Dividing the total product by each value fails when a value is zero. Instead, build the answer in two passes: first the product on the left, then the product on the right.',
      steps=[step('answer[index] = prefix', where=tag('left'), plan=0, tone='move', title=lambda s: f'Position {s.index}: store the left product',
                  calc=lambda s: f'{" × ".join(["1"] + [fmt(x) for x in s.nums[:s.index]])} = {fmt(s.answer[s.index])}' if s.index else 'nothing on the left → 1',
                  say=left238),
             step('prefix *= nums[index]', where=tag('grow'), plan=0, tone='info', title=lambda s: f'Multiply {fmt(s.nums[s.index])} into the left product',
                  calc=lambda s: f'left product → {fmt(s.prefix)}',
                  say=grow238),
             step('answer[index] *= suffix', where=tag('both'), plan=2, tone='good', title=lambda s: f'Position {s.index}: left × right',
                  calc=lambda s: f'{fmt(prod(s.nums[:s.index]))} × {fmt(s.suffix)} = {fmt(s.answer[s.index])}',
                  say=both238),
             step('suffix *= nums[index]', where=tag('fold'), plan=1, tone='info', title=lambda s: f'Right product now includes {fmt(s.nums[s.index])}',
                  calc=lambda s: f'right product → {fmt(s.suffix)}',
                  say=fold238)],
      facts=lambda s: cards(s, 'index prefix suffix answer', **(dict(prefix=None) if s._tag in ('both', 'fold') else {})),
      outro=lambda s: f'The answer is {fmt(s._result)}. Two passes and no division, so zeros in the input are handled. Extra space is only the output list.')

# Shorter palindrome with punctuation and spaces, so each skip is visible in a small number of frames.
example(125, {'s': "No 'x' in Nixon"}, True)

# First value is not 1, so every left-product step visibly changes the running product.
example(238, {'nums': [2, 3, 4, 5]}, [60, 40, 30, 24])

# ---------------------------------------------------------------- 128 Longest Consecutive Sequence
def run128(s):
    if s._phase == 'end':
        have = set(s._init.nums)
        return next(list(range(x, x + s._result)) for x in sorted(have) if all(v in have for v in range(x, x + s._result)))
    if s.number is None or s.current is None or s.current < s.number: return []
    return list(range(s.number, s.current + 1))
def view(s):
    nums = list(s._init.nums); run = run128(s); live = s._phase == 'step'
    mark = {nums.index(x): 'good' if s._phase == 'end' else 'info' for x in run}
    if live: mark[nums.index(s.number)] = 'active'
    if live and s._sub == 'complete': mark.update({nums.index(x): 'good' if s.length > (s._prev.max_length or 0) else 'bad' for x in run})
    return [array('nums', nums, ptr=[('start', nums.index(s.number), 'active')] if live else [], mark=mark, index=False),
            chips('Run built so far', run, empty='no run yet')]
def walked128(s):
    have = set(s.nums)
    return any(x < s.current and all(v in have for v in range(x, s.current + 1)) for x in s.nums[:s.index])
def found128(s):
    if walked128(s): return f'An earlier walk already passed {s.current}, yet the list is searched for it all over again.'
    if s.length == 2: return f'{s.current} is in the list, so the run from {s.number} has two values. Next, search for {s.current + 1}.'
    return f'{s.current} turns up elsewhere in the list. Start another search, this time for {s.current + 1}.'
def end128(s):
    c, n = s.current, s.number
    found = f'{c} is found but {c + 1} is not' if c > n else f'{c + 1} is missing'
    if s.length > (s._prev.max_length or 0): return f'{found}, so this run stops at length {s.length}: the longest so far.'
    if n - 1 in s.nums: return f'{found}. And {n - 1} is in the list, so this was only the tail of a longer run: walking it is repeated work.'
    return f'{found}, and a run of {s.length} from {n} cannot beat the best of {s.max_length}.'
scene(128, 'brute', view=view, start='for index',
      plan=['Start a run at each number', 'Search the list for the next value up', 'Keep the longest run'],
      intro='A run is a set of values like 1, 2, 3 in any order in the list. The direct way: from every number, keep searching the whole list for the next value.',
      steps=[step('length = 1', plan=0, tone='info', where=tag('begin'), title=lambda s: f'Start a run at {s.number}: length 1',
                  say=lambda s: f'{s.number} on its own is a run of one. Search the list for {s.current + 1}.'),
             step('length += 1', plan=1, tone='info', title=lambda s: f'Found {s.current}: run from {s.number} grows', calc=lambda s: f'length {s.length}',
                  say=found128),
             step('max_length = max', plan=2, tone=lambda s: 'good' if s.length > (s._prev.max_length or 0) else 'bad',
                  expand=lambda s: ['complete'],
                  title=lambda s: f'Run from {s.number} ends at length {s.length}', calc=lambda s: f'{s.current + 1} is not in the list',
                  say=end128)],
      facts=lambda s: cards(s, 'index number current length max_length:good'),
      outro=lambda s: f'The longest run has {s._result} values. Every step searched the whole list, and runs were re-walked from their middles.')
def view(s):
    nums = list(s._init.nums); live = s._phase == 'step' and s.number is not None
    asking = live and s._branch is not None
    run = [] if asking else run128(s)
    mark = {nums.index(x): 'good' if s._phase == 'end' else 'info' for x in run}
    if live:
        mark[nums.index(s.number)] = 'active'
        if s._tag == 'record': mark.update({nums.index(x): 'good' if s.length > (s._prev.max_length or 0) else 'bad' for x in run})
        if asking and s.number - 1 in nums: mark[nums.index(s.number - 1)] = 'alt'
    return [array('The numbers, stored as a set (purple: the value just below)', nums, ptr=[('now', nums.index(s.number), 'active')] if live else [], mark=mark, index=False),
            chips('Run built so far', run, empty='no run yet')]
scene(128, 'fast', view=view, start='for number',
      plan=['Put every number in a set', 'Only start where the value below is missing', 'Walk upward, one lookup per value', 'Keep the longest run'],
      intro='A set has no fixed order, so it may be visited in any order. Each run has one smallest value, whose value minus 1 is absent. Count only from there.',
      steps=[step('if number - 1 not in numbers', plan=1, where=tag('ask'), tone=lambda s: 'info' if s._branch else 'bad',
                  title=lambda s: f'{s.number} starts a run' if s._branch else f'Skip {s.number}: not a start',
                  calc=lambda s: f'{s.number - 1} is ' + ('missing' if s._branch else 'in the set'),
                  say=lambda s: ('Nothing sits just below it, so this is the smallest value of its run. Count upward from here.' if s.number + 1 in s.numbers else
                      f'{s.number - 1} is absent, so {s.number} is the smallest value of its run. Count upward from here.') if s._branch else
                      f'{s.number} belongs to a run that starts lower, and it is counted from there.' if s.number - 1 == min(s.numbers) else
                      f'{s.number - 1} is present, so {s.number} is inside a run and gets no walk of its own.'),
             step('length = 1', plan=2, tone='info', where=tag('begin'), title=lambda s: f'Start a run at {s.number}: length 1',
                  say=lambda s: f'{s.number} on its own is a run of one. Ask the set for {s.current + 1}.'),
             step('length += 1', plan=2, tone='info', title=lambda s: f'{s.current} is there: length {s.length}',
                  say=lambda s: f'One set lookup finds {s.current}, with no scanning. Ask for {s.current + 1} next.' if s.length == 2 else f'{s.current} is there as well. The next question is {s.current + 1}.'),
             step('max_length = max', plan=3, where=tag('record'), tone=lambda s: 'good' if s.length > (s._prev.max_length or 0) else 'bad', 
                  title=lambda s: f'Run from {s.number} has length {s.length}', calc=lambda s: f'{s.current + 1} is missing',
                  say=lambda s: 'The run stops here and is the longest so far.' if s.length > (s._prev.max_length or 0) else f'It does not beat the best of {s.max_length}.')],
      facts=lambda s: cards(s, 'numbers number current length max_length:good', **(dict(current=None, length=None) if s._tag == 'ask' else {})),
      outro=lambda s: f'Length {s._result}. Each value was walked inside exactly one run, so nothing was counted twice.')

# ---------------------------------------------------------------- 560 Subarray Sum Equals K
def view(s):
    live = s._phase == 'step' and s.has('left', 'right')
    hit = live and s.current_sum == s.k
    return [array('nums', s.nums, window=(s.left, s.right, 'good' if hit else 'info') if live else None,
                  ptr=[('start', s.left, 'info'), ('end', s.right, 'good' if hit else 'active')] if live else [])]
piece560 = lambda s: ' + '.join(fmt(x) if x >= 0 else f'({fmt(x)})' for x in s.nums[s.left:s.right + 1])
def miss560(s):
    c, k = s.current_sum, s.k
    if s.right == len(s.nums) - 1: return f'The array ends with a sum of {fmt(c)}, so start {s.left} is finished.'
    if s.left == 0 and s.right == 0: return f'{fmt(c)} is not {k}. Keep extending: with negative values allowed, a sum can move either way.'
    if c < k: return f'{fmt(c)} is {k - c} short of {k}, so take in the next value.'
    return f'{fmt(c)} is above {k} by {c - k}, but a negative value further on could bring it back.'
def hit560(s):
    if s.total == 1: return 'This stretch counts. Longer ones from the same start may count too, so carry on.'
    if s.left == s.right: return f'The single value at position {s.left} counts on its own.'
    return f'Positions {s.left} to {s.right} add to {s.k} as well, so the count rises to {s.total}.'
scene(560, 'brute', view=view, start='for left',
      plan=['Fix where the subarray starts', 'Extend it, adding one value', 'Count it if the sum equals k'],
      intro=lambda s: f'Count the unbroken stretches whose sum is {s.k}. The direct way: add up every stretch. Negative values mean a sum can rise and fall, so never stop early.',
      steps=[step('if current_sum == k', plan=1, tone='info', where=lambda s: not s._branch, title=lambda s: f'Sum is {fmt(s.current_sum)}, not {s.k}',
                  calc=lambda s: f'{piece560(s)} = {fmt(s.current_sum)}' if s.right > s.left else f'only {fmt(s.current_sum)} so far',
                  say=miss560),
             step('total += 1', plan=2, tone='good', title=lambda s: f'Found one: {s.total} so far', calc=lambda s: f'{piece560(s)} = {s.k}' if s.right > s.left else f'the single value {s.k}',
                  say=hit560)],
      facts=lambda s: cards(s, 'k:alt left right current_sum total:good'),
      outro=lambda s: f'{s._result} stretches add up to {s.k}. Every start added up values that the start before it had already summed.')
def pre560(s): return [sum(s.nums[:i]) for i in range(len(s.nums) + 1)]
def view(s):
    live = s._phase == 'step' and s.index is not None
    pre = pre560(s); i = s.index
    done = i + 1 if live else len(s.nums) if s._phase == 'end' else 0
    j = None
    if live and s._tag != 'add':
        js = [x for x in range(i + 1) if pre[x] == s.required_sum]
        j = js[-1] if js else None
    shown = [pre[x] if x <= done else None for x in range(len(pre))]
    marks = {} if not live else {i + 1: 'active', **({j: 'alt'} if j is not None else {})}
    return [array('nums', s.nums, window=(j, i, 'good') if j is not None else None, ptr=[('now', i, 'active')] if live else []),
            array('Running sum (first box: before anything)', shown, mark=marks, index=False),
            mapping('Earlier sums → how often', s.prefix_counts, mark={s.required_sum: 'alt'} if live and j is not None else {})]
new560 = lambda s: s.total - (s._prev.total or 0)
def cut560(s):
    need, k = fmt(s.required_sum), s.k
    if not new560(s): return f'No earlier running sum equals {need}, so no stretch ending at position {s.index} sums to {k}.'
    if s.required_sum == 0 and 0 not in pre560(s)[1:s.index + 1]: return f'The 0 recorded before anything matches, so the whole stretch from the start sums to {k}: it is shaded.'
    if s.total == 2: return f'The sum was {need} earlier. Cutting there leaves a stretch summing to {k}: the shaded one.'
    return f'Cut where the running sum was {need}, and the shaded rest adds to {k}.'
scene(560, 'fast', view=view, start='for index',
      plan=['Extend the running sum', 'Ask how often sum minus k appeared before', 'Remember the running sum'],
      intro=lambda s: f'A stretch ending here sums to {s.k} exactly when an earlier running sum equals the current one minus {s.k}. Before starting, the sum 0 has been seen once.',
      steps=[step('prefix_sum += number', plan=0, tone='move', where=tag('add'), title=lambda s: f'Add {fmt(s.number)}: running sum {fmt(s.prefix_sum)}',
                  calc=lambda s: f'{fmt(s.prefix_sum - s.number)} + ' + (f'({fmt(s.number)})' if s.number < 0 else fmt(s.number)) + f' = {fmt(s.prefix_sum)}',
                  say=lambda s: f'Everything from the start up to position {s.index} sums to {fmt(s.prefix_sum)}.'),
             step('total += prefix_counts.get', plan=1, tone=lambda s: 'good' if new560(s) else 'info',
                  title=lambda s: f'Need {fmt(s.required_sum)}: ' + (f'seen, total {s.total}' if new560(s) else 'never seen'),
                  calc=lambda s: f'{fmt(s.prefix_sum)} − {s.k} = {fmt(s.required_sum)}',
                  say=cut560),
             step('prefix_counts[prefix_sum] =', plan=2, tone='move', title=lambda s: f'Remember the sum {fmt(s.prefix_sum)}',
                  say=lambda s: f'It has now appeared {s.prefix_counts[s.prefix_sum]} times. Each one is a separate place to cut later.' if s.prefix_counts[s.prefix_sum] > 1 else f'If a later running sum reaches {fmt(s.prefix_sum + s.k)}, it can cut here.')],
      facts=lambda s: cards(s, 'k:alt prefix_sum required_sum prefix_counts total:good', **(dict(required_sum=None) if s._tag == 'add' else {})),
      outro=lambda s: f'{s._result} stretches, found in one pass. The map answers "how many earlier cuts work" instantly, even with negative values.')

# ---------------------------------------------------------------- 15 3Sum
example(15, {'nums': [-1, 0, 1, 2, -1, -4, -1]}, [[-1, -1, 2], [-1, 0, 1]])
trip15 = lambda items: ['(' + ', '.join(fmt(x) for x in t) + ')' for t in items]
def view(s):
    live = s._phase == 'step' and s.has('first', 'left', 'right')
    zero = live and s.nums[s.first] + s.nums[s.left] + s.nums[s.right] == 0
    return [array('nums', s.nums, ptr=[('a', s.first, 'alt'), ('b', s.left, 'good' if zero else 'info'), ('c', s.right, 'good' if zero else 'active')] if live else [],
                  mark={i: 'good' for i in (s.first, s.left, s.right)} if zero else {}),
            chips('Triplets found', trip15(sorted(s._result and [tuple(x) for x in s._result] or [])) if s._phase == 'end' else trip15(sorted(s.triplets or [])))]
sum15 = lambda s: ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in (s.nums[s.first], s.nums[s.left], s.nums[s.right]))
fresh15 = lambda s: len(s.triplets) > len(s._prev.triplets or [])
last15 = lambda s: s.right == len(s.nums) - 1
def row15(s):
    a, b = s.nums[s.first], s.nums[s.left]; n = len(s.nums)
    sums = ', '.join(fmt(a + b + x) for x in s.nums[s.left + 1:])
    head = f'With {fmt(a)} and {fmt(b)} fixed, the ' + ('third values gave sums ' if s.left < n - 2 else 'only third value gives ') + sums + '.'
    if s.left < n - 2: return head
    return head + (' Move the first value on.' if s.first < n - 3 else ' That was the final choice.')
def miss15(s):
    v = s.nums[s.first] + s.nums[s.left] + s.nums[s.right]
    if last15(s): return row15(s)
    if (s.first, s.left, s.right) == (0, 1, 2): return f'{fmt(v)} is not zero. The list is unsorted, so this says nothing about which value to try next.'
    return f'Positions {s.first}, {s.left} and {s.right} total {fmt(v)}, ' + ('above' if v > 0 else 'below') + ' zero.'
scene(15, 'brute', view=view, start='for first',
      plan=['Choose any three positions', 'Check whether they add to zero', 'Store sorted values so repeats merge'],
      intro='Find every different set of three values that adds to zero. The direct way: test every choice of three positions, and let a set throw away repeats.',
      steps=[step('if nums[first] + nums[left] + nums[right] == 0', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Pair {fmt(s.nums[s.first])}, {fmt(s.nums[s.left])} finished' if last15(s) else f'Sum {fmt(s.nums[s.first] + s.nums[s.left] + s.nums[s.right])}: not zero',
                  calc=lambda s: f'{sum15(s)} = {fmt(s.nums[s.first] + s.nums[s.left] + s.nums[s.right])}',
                  say=miss15),
             step('triplets.add', plan=2, tone=lambda s: 'good' if fresh15(s) else 'bad', title=lambda s: 'A new triplet' if fresh15(s) else 'Zero, but already stored',
                  calc=lambda s: f'{sum15(s)} = 0', say=lambda s: ('Store its values in sorted order, so the same three values always look identical.' if len(s.triplets) == 1 else f'No stored set has these three values, so there are now {len(s.triplets)}.') if fresh15(s) else 'Different positions, same values. The set keeps only one copy.')],
      gap=lambda s: 'Choices with no room left for the later values were passed over: there is no third position to add.',
      facts=lambda s: cards(s, 'first left right triplets'),
      outro=lambda s: f'{len(s._result)} distinct triplets. Most groups of three were nowhere near zero, yet each one was tested.')
def view(s):
    kind = s._sub if s._phase == 'step' else None
    live = s.first is not None and kind is not None
    zero = kind == 'save'
    ptr = [(f'a {s.first}', s.first, 'bad' if kind == 'anchor' else 'alt')] if live else []
    if live and kind != 'anchor':
        ptr += [(f'L {s.left}', s.left, 'good' if zero else 'info'),
                (f'R {s.right}', s.right, 'good' if zero else 'active')]
    mark = {i: 'dim' for i in range(s.first)} if live else {}
    if kind == 'anchor': mark.update({s.first - 1: 'info', s.first: 'bad'})
    if kind == 'skipL': mark[s.left - 1] = 'bad'
    if kind == 'skipR': mark[s.right + 1] = 'bad'
    return [array('nums', s.nums, ptr=ptr, mark=mark),
            chips('Triplets found', trip15(s.triplets or []))]
def move15(s):
    x, y = s.nums[s.left], s.nums[s.right]
    if s.total > 0: return f'Even the smallest remaining partner is too big for R at {s.right} ({fmt(y)}), so move R left.'
    return f'Even with R at {s.right} ({fmt(y)}), L at {s.left} ({fmt(x)}) leaves {fmt(abs(s.total))} short of zero. Move L right.'
def moved15(s):
    if s.right <= s.left:
        return f'L is at {s.left} and R at {s.right}, so no distinct pair remains for first at {s.first}.'
    return 'With this first value, each saved value has only the other as its partner. Move past the matched positions, then skip any repeated values.'
scene(15, 'fast', view=view, start='nums = sorted(nums)',
      plan=['Sort the values', 'Fix the smallest value of the triplet', 'Move L up if too small, R down if too big', 'Skip values that would repeat a triplet'],
      intro='Three values must add to zero. Fix one, then the other two must add to its negative. If the values are sorted, two pointers can find those pairs.',
      steps=[step('nums = sorted(nums)', plan=0, tone='move', title='Sort the values', say='Now moving L right makes the sum larger, and moving R left makes it smaller. Equal values also sit together.'),
             step('if first > 0 and nums[first] == nums[first - 1]', plan=3, tone='bad', where=lambda s: s._branch,
                  expand=lambda s: ['anchor'], title=lambda s: f'Skip the repeated first value at position {s.first}',
                  say=lambda s: f'Positions {s.first - 1} and {s.first} both hold {fmt(s.nums[s.first])}. Starting here would repeat triplets covered by the first copy.'),
             step('total = nums[first]', plan=2, tone='info', where=lambda s: s.total != 0, expand=lambda s: ['compare'],
                  title=lambda s: 'Too small: move L right' if s.total < 0 else 'Too big: move R left',
                  calc=lambda s: f'{sum15(s)} = {fmt(s.total)}',
                  say=move15),
             step('triplets.append', plan=2, tone='good', expand=lambda s: ['save'], title='The sum is zero: record it',
                  calc=lambda s: f'{sum15(s)} = 0',
                  say=lambda s: f'Positions {s.first}, {s.left}, and {s.right} contribute the saved triplet. The three pointers are still at those positions.'),
             step('right -= 1', plan=2, tone='move', where=lambda s: s._prev._sub == 'save',
                  expand=lambda s: ['advance'], title='Advance both pointers after the match', say=moved15),
             step('left += 1', plan=3, tone='bad', expand=lambda s: ['skipL'],
                  where=lambda s: s._prev._sub in ('advance', 'skipL') and s.total == 0,
                  title=lambda s: f'Skip the duplicate at L {s.left - 1}',
                  say=lambda s: f'Position {s.left - 1} repeats {fmt(s.nums[s.left - 1])} from position {s.left - 2}. Advance L to {s.left}; the discarded value could only repeat the saved triplet.'),
             step('right -= 1', plan=3, tone='bad', expand=lambda s: ['skipR'],
                  where=lambda s: s._prev._sub in ('advance', 'skipL', 'skipR') and s.total == 0 and s.right < s._prev.right,
                  title=lambda s: f'Skip the duplicate at R {s.right + 1}',
                  say=lambda s: f'Position {s.right + 1} repeats {fmt(s.nums[s.right + 1])} from position {s.right + 2}. Move R to {s.right} to avoid the same triplet.')],
      facts=lambda s: cards(s, 'first left right total triplets', triplets=None if s.triplets is None else f'{len(s.triplets)} entr' + ('y' if len(s.triplets) == 1 else 'ies'), **(dict(left=None, right=None, total=None) if s._sub == 'anchor' else dict(total=None) if s._sub in ('advance', 'skipL', 'skipR') else {})),
      outro=lambda s: f'{len(s._result)} triplets. Once the first value is fixed, the two pointers cross the rest just once, instead of trying every pair.')

# ---------------------------------------------------------------- 3 Longest Substring Without Repeating Characters
def win3(s):
    return next((i, i + s._result - 1) for i in range(len(s.s)) if len(set(s.s[i:i + s._result])) == s._result and i + s._result <= len(s.s))
example(3, {'s': 'abcbade'}, 5)
def view(s):
    live = s._phase == 'step' and s.has('left', 'right')
    dup = live and s._branch is True
    w = (s.left, s.right - 1 if dup else s.right) if live else (None, None)
    shade = (*win3(s), 'good') if s._phase == 'end' else (*w, 'info')
    return [array('text', list(s.s), window=shade, ptr=[('start', s.left, 'info'), ('end', s.right, 'bad' if dup else 'active')] if live else [],
                  mark={s.right: 'bad', s.s.index(s.s[s.right], s.left): 'bad'} if dup else {}),
            chips('Letters in this window', list(s.s[w[0]:w[1] + 1]) if live else [])]
up3 = lambda s: s.max_length > (s._prev.max_length or 0)
def fits3(s):
    c, size, l, m = s.s[s.right], s.right - s.left + 1, s.left, s.max_length
    if up3(s):
        if size == 1: return f'One letter can never repeat, so "{c}" is valid. Add the next letter.'
        if s.right == len(s.s) - 1: return f'"{c}" is new too and the text ends here, so {size} is the longest yet.'
        return f'"{c}" is not in the piece yet, so the best rises to {size}.'
    how = 'ties' if size == m else 'is short of'
    if s.right == len(s.s) - 1: return f'The text ends, so start {l} stops at length {size}, which {how} the best of {m}.'
    if size == 1: return f'A new start at position {l}: "{c}" alone is clean. The set of letters starts empty again.'
    return f'"{s.s[l:s.right + 1]}" is still clean, but its length {size} {how} the best of {m}.'
def stop3(s):
    c = s.s[s.right]
    if s.left == 0: return f'Any longer piece from this start would hold both copies of "{c}", so start again one position later.'
    return f'Start {s.left} gets only as far as "{s.s[s.left:s.right]}" before meeting a second "{c}".'
scene(3, 'brute', view=view, start='for left',
      plan=['Fix where the substring starts', 'Add letters while they are new', 'A repeat ends this start', 'Keep the longest length'],
      intro='Find the longest unbroken piece with no repeated letter. The direct way: from every start, keep adding letters until one repeats.',
      steps=[step('if s[right] in seen', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'"{s.s[s.right]}" repeats: stop this start',
                  say=stop3),
             step('max_length = max', plan=1, tone=lambda s: 'good' if up3(s) else 'info',
                  title=lambda s: f'"{s.s[s.left:s.right + 1]}" has no repeat', calc=lambda s: f'length {s.right - s.left + 1}', say=fits3)],
      facts=lambda s: cards(s, 'left right seen max_length:good'),
      outro=lambda s: f'The longest length is {s._result}. Each new start threw away everything learned and re-read the same letters.')
def view(s):
    live = s._phase == 'step' and s.right is not None
    l = s.left if live else None
    seen = live and s.char in (s.last_seen or {}) and s.last_seen[s.char] != s.right
    old = s.last_seen[s.char] if seen else None
    return [array('text', list(s.s), window=(l, s.right, 'info') if live else (*win3(s), 'good') if s._phase == 'end' else None, ptr=[('start', l, 'info'), ('end', s.right, 'active')] if live else [],
                  mark={old: 'alt'} if old is not None else {}),
            mapping('Letter → last position seen', s.last_seen, mark={s.char: 'alt' if seen else 'active'} if live else {})]
moved3 = lambda s: s.left > s._prev.left
def window3(s):
    c, sub_, size = s.char, s.s[s.left:s.right + 1], s.right - s.left + 1
    if s.right == 0: return 'A single letter cannot repeat. Record it, then keep taking letters.'
    if s.max_length > (s._prev.max_length or 0): return f'"{c}" is new to the window, which grows to {size}: the longest so far.'
    if c in s.s[:s.right] and s.s.rfind(c, 0, s.right) + 1 == s.left: return f'With the start past the old "{c}", "{sub_}" is clean again. Its length, {size}, is below {s.max_length}.'
    return f'"{sub_}" holds no repeat, but length {size} does not beat {s.max_length}.'
scene(3, 'fast', view=view, start='for right',
      plan=['Take the next letter', 'Seen inside the window? Jump the start past it', 'Record the window length'],
      intro='Keep one window with no repeats. When a repeat arrives, the start can jump straight past the earlier copy. A map of last positions says where that is.',
      steps=[step('left = max', plan=1, tone=lambda s: 'bad' if moved3(s) else 'info',
                  title=lambda s: f'"{s.char}" repeats: left jumps to {s.left}' if moved3(s) else f'Old "{s.char}" is already outside',
                  calc=lambda s: f'larger of {s._prev.left} and {s.last_seen[s.char]} + 1 = {s.left}',
                  say=lambda s: f'Everything up to the earlier "{s.char}" is dropped in one jump, with no rechecking.' if moved3(s) else
                      f'That "{s.char}" is left of the window, so it causes no repeat. The start must never move backwards.'),
             step('max_length = max', plan=2, tone=lambda s: 'good' if s.max_length > (s._prev.max_length or 0) else 'info',
                  title=lambda s: f'Window "{s.s[s.left:s.right + 1]}"', calc=lambda s: f'length {s.right - s.left + 1}',
                  say=window3)],
      facts=lambda s: cards(s, 'right char left last_seen max_length:good'),
      outro=lambda s: f'The longest length is {s._result}. Both ends only moved forward, so each letter was read once.')

# ---------------------------------------------------------------- 209 Minimum Size Subarray Sum
def shown209(s, key='min_length'):
    v = s[key]
    return 'none yet' if v is None or v > len(s.nums) else v
def win209(s):
    n, k = len(s.nums), s._result
    return next(((i, i + k - 1) for i in range(n - k + 1) if k and sum(s.nums[i:i + k]) >= s.target), (None, None))
def view(s):
    live = s._phase == 'step' and s.has('left', 'right')
    hit = live and s.current_sum >= s.target
    return [array('nums', s.nums, window=(s.left, s.right, 'good' if hit else 'info') if live else (*win209(s), 'good') if s._phase == 'end' else None,
                  ptr=[('start', s.left, 'info'), ('end', s.right, 'good' if hit else 'active')] if live else [])]
def short209(s):
    if s.right == len(s.nums) - 1: return f'No values are left, so start {s.left} never reaches {s.target}.'
    return f'Still {s.target - s.current_sum} short. The next value, {s.nums[s.right + 1]}, joins the window.'
def reach209(s):
    size, old = s.right - s.left + 1, s._prev.min_length
    if old is None or old > len(s.nums): return f'The first stretch that is enough has {size} values. Going further only makes it longer, so move to the next start.'
    if size < old: return f'{size} values are enough from position {s.left}, beating {old}. On to the next start.'
    return f'From position {s.left} it takes {size} values, no shorter than {old}. On to the next start.'
scene(209, 'brute', view=view, start='for left',
      plan=['Fix where the window starts', 'Add values until the sum reaches the target', 'Keep the shortest length'],
      intro=lambda s: f'Find the shortest unbroken stretch with a sum of at least {s.target}. All values are positive. Try every start and extend until the sum is enough.',
      steps=[step('current_sum += nums[right]', plan=1, tone='info', where=lambda s: s.current_sum < s.target, title=lambda s: f'Sum {s.current_sum}: not enough yet',
                  calc=lambda s: f'{s.current_sum} < {s.target}', say=short209),
             step('min_length = min', plan=2, tone='good', title=lambda s: f'Sum {s.current_sum} reaches it: length {s.right - s.left + 1}',
                  calc=lambda s: f'{" + ".join(map(str, s.nums[s.left:s.right + 1]))} = {s.current_sum} ≥ {s.target}', say=reach209)],
      facts=lambda s: cards(s, 'target:alt left right current_sum min_length:good', min_length=None if s.min_length is None else 'none yet' if s.min_length > len(s.nums) else s.min_length),
      outro=lambda s: f'The shortest length is {s._result}. Each start added up values the previous start had already summed.')
def view(s):
    live = s._phase == 'step' and s.has('left', 'right') and s.left <= s.right
    hit = live and s.current_sum >= s.target
    return [array('nums', s.nums, window=(s.left, s.right, 'good' if hit else 'info') if live else (*win209(s), 'good') if s._phase == 'end' else None,
                  ptr=[('start', s.left, 'info'), ('end', s.right, 'good' if hit else 'active')] if live else [],
                  mark={**{i: 'dim' for i in range(s.left or 0)}, **({i: 'good' for i in range(s.left, s.right + 1)} if s._tag == 'keep' else {})} if s._phase == 'step' else {})]
def take209(s):
    c, t = s.current_sum, s.target
    if c < t: return 'Not enough yet, so keep growing.' if s.right == 0 else f'Still {t - c} short after taking in {s.number}.'
    if s.min_length > len(s.nums): return 'Enough. Now see how much can be removed from the left.'
    return f'Adding {s.number} lifts the sum to {c}, enough again. Try trimming the left.'
def keep209(s):
    size, old = s.right - s.left + 1, s._prev.min_length
    if old > len(s.nums): return f'The first window that is enough. Record its length, {size}, before removing anything.'
    return f'{size} is shorter than {old}, so it replaces the record.' if size < old else f'{size} does not beat the record of {old}. Still try removing the leftmost value.'
def trim209(s):
    c, t, gone = s.current_sum, s.target, s.nums[s.left - 1]
    if c >= t: return f'Without that {gone}, the sum {c} still reaches {t}, so shrink again.'
    if s.right == len(s.nums) - 1: return f'{c} is too small, and no values remain to add, so the scan is over.'
    if s.left == 1: return 'Now too small. The shortest window from the dropped start is already recorded, so grow again.'
    return f'{c} falls short of {t}, so the right end has to bring in more.'
scene(209, 'fast', view=view, start='for right',
      plan=['Grow the window to the right', 'Sum is enough? Record the length', 'Shrink from the left while still enough'],
      intro=lambda s: f'Keep one window. Values are positive, so growing raises the sum and shrinking lowers it. Grow until it reaches {s.target}, then shrink to find a shorter one.',
      steps=[step('current_sum += number', plan=0, tone=lambda s: 'good' if s.current_sum >= s.target else 'info', title=lambda s: f'Take in {s.number}: sum {s.current_sum}',
                  calc=lambda s: f'{s.current_sum} ' + ('≥' if s.current_sum >= s.target else '<') + f' {s.target}',
                  say=take209),
             step('min_length = min', plan=1, where=tag('keep'), tone=lambda s: 'good' if s.min_length < s._prev.min_length else 'info',
                  title=lambda s: f'Length {s.right - s.left + 1} works: ' + ('new shortest' if s.min_length < s._prev.min_length else f'shortest stays {s.min_length}'),
                  calc=lambda s: f'positions {s.left} to {s.right}: {s.right - s.left + 1} values',
                  say=lambda s: keep209(s)),
             step('left += 1', plan=2, tone='move', title=lambda s: f'Drop {s.nums[s.left - 1]} from the left',
                  calc=lambda s: f'{s.current_sum + s.nums[s.left - 1]} − {s.nums[s.left - 1]} = {s.current_sum}',
                  say=trim209)],
      facts=lambda s: cards(s, 'target:alt left right current_sum min_length:good', min_length=None if s.min_length is None else 'none yet' if s.min_length > len(s.nums) else s.min_length),
      outro=lambda s: f'The shortest length is {s._result}. Each value entered the window once and left it at most once.')

# ---------------------------------------------------------------- 53 Maximum Subarray
def best53(nums):
    return max(((i, j) for i in range(len(nums)) for j in range(i, len(nums))), key=lambda q: sum(nums[q[0]:q[1] + 1]))
def add53(vals): return ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in vals)
def view(s):
    live = s._phase == 'step' and s.has('left', 'right')
    w = (s.left, s.right, 'info') if live else (*best53(s.nums), 'good') if s._phase == 'end' else None
    return [array('nums', s.nums, window=w, ptr=[('start', s.left, 'info'), ('end', s.right, 'active')] if live else [])]
up53 = lambda s: s._prev.max_sum is not None and s.max_sum > s._prev.max_sum
last53 = lambda s: s.right == len(s.nums) - 1
done53 = lambda s: not up53(s) and last53(s) and s.left > 0
def sum53(s):
    c, m = s.current_sum, s.max_sum
    if up53(s): return f'{fmt(c)} beats the old best of {fmt(s._prev.max_sum)}.' if s.left == 0 else f'Starting from {fmt(s.nums[s.left])} instead pays off: {fmt(c)} beats {fmt(s._prev.max_sum)}.'
    if last53(s):
        totals = [sum(s.nums[s.left:j + 1]) for j in range(s.left, len(s.nums))]
        if len(totals) == 1: return f'Only {fmt(c)} itself is left to start from, below the best of {fmt(m)}. Every start has now been tried.'
        return f'Running totals from position {s.left}: {", ".join(map(fmt, totals))}. Nothing here is above the best of {fmt(m)}.'
    if s.right == 0: return 'The first value alone is the starting best. Now keep adding values to it.'
    if s.right == s.left: return f'A new start at position {s.left}: the sum begins again with {fmt(c)} alone.'
    if c < 0: return f'{fmt(c)} is below zero and would drag down whatever follows position {s.right}. This way carries it anyway.'
    if c == m: return f'{fmt(c)} only ties the best, so nothing changes.'
    return f'{fmt(c)} is below the best of {fmt(m)}, though a later value could still lift it.'
scene(53, 'brute', view=view, start='for left',
      plan=['Fix where the stretch starts', 'Extend it, adding one value', 'Keep the largest sum seen'],
      intro='Find the unbroken stretch with the largest sum. The direct way: add up every stretch from every start. The best starts as the first value alone.',
      steps=[step('max_sum = max(max_sum', plan=lambda s: 2 if up53(s) else 1, tone=lambda s: 'good' if up53(s) else 'info',
                  title=lambda s: f'Start {s.left} finished' if done53(s) else f'Sum {fmt(s.current_sum)}: ' + ('new best' if up53(s) else f'best stays {fmt(s.max_sum)}'),
                  calc=lambda s: f'{add53(s.nums[s.left:s.right + 1])} = {fmt(s.current_sum)}' if s.right > s.left else f'just {fmt(s.current_sum)}', say=sum53)],
      facts=lambda s: cards(s, 'left right current_sum max_sum:good'),
      outro=lambda s: f'The largest sum is {s._result}. Every start and end pair was tried, even from starts that were already losing.')
def start53(nums, i):
    start, cur = 0, nums[0]
    for j in range(1, i + 1):
        if nums[j] > cur + nums[j]: start, cur = j, nums[j]
        else: cur += nums[j]
    return start
def view(s):
    i = 0 if s._phase == 'start' else s.index
    if s._phase == 'end': return [array('nums', s.nums, window=(*best53(s.nums), 'good'))]
    a = start53(s.nums, i)
    return [array('nums', s.nums, window=(a, i, 'info'), ptr=[('run', a, 'info'), ('now', i, 'active')],
                  mark={j: 'dim' for j in range(a)})]
restart53 = lambda s: start53(s.nums, s.index) == s.index
scene(53, 'fast', view=view, start='for index',
      plan=['Look at the next value', 'Carried sum helps? Extend, else restart here', 'Keep the largest sum seen'],
      intro=lambda s: 'For each position ask: what is the best stretch that ends here? Either it extends the stretch ending just before, or it starts fresh. The first value, ' + fmt(s.nums[0]) + ', has nothing before it, so it is the first sum and the best so far.',
      steps=[step('current_sum = max', plan=1, tone=lambda s: 'bad' if restart53(s) else 'info',
                  title=lambda s: f'Restart at {fmt(s.number)}' if restart53(s) else f'Extend with {fmt(s.number)}',
                  calc=lambda s: f'larger of {fmt(s.number)} and {add53([s._prev.current_sum, s.number])} is {fmt(s.current_sum)}',
                  say=lambda s: (f'The carried sum {fmt(s._prev.current_sum)} is negative and would only drag this value down. Drop everything before.' if s.index == 1 else
                      f'Carrying {fmt(s._prev.current_sum)} into {fmt(s.number)} would only shrink it, so start over here.') if restart53(s) else
                      f'Carrying {fmt(s._prev.current_sum)} into {fmt(s.number)} gives {fmt(s.current_sum)}, no worse than {fmt(s.number)} alone.'),
             step('max_sum = max(max_sum', plan=2, tone='good', where=up53, title=lambda s: f'New best: {fmt(s.max_sum)}',
                  say=lambda s: f'The stretch ending here sums to {fmt(s.max_sum)}, beating the previous best of {fmt(s._prev.max_sum)}.')],
      facts=lambda s: cards(s, 'index number current_sum max_sum:good'),
      outro=lambda s: f'The largest sum is {s._result}, found in one pass: each value was either added to the run or started a new one.')

# ---------------------------------------------------------------- 48 Rotate Image
def view(s):
    n = len(s.matrix)
    live = s._phase == 'step' and s.has('row', 'col')
    src = (s.row, s.col) if live else None
    dst = (s.col, n - 1 - s.row) if live else None
    done = {} if s.row is None else {(c, n - 1 - r): 'done' for r in range(n) for c in range(n) if (r, c) <= (s.row or 0, s.col or 0)} if live else {}
    if s._phase == 'end': done = {(r, c): 'good' for r in range(n) for c in range(n)}
    saved = {src: 'active'} if live else {(r, c): 'info' for r in range(n) for c in range(n)} if s.original and s._phase == 'step' else {}
    return [grid('Read source (copied before writes)', s.original if s.original is not None else s.matrix, mark=saved),
            grid('The matrix being rewritten', s.matrix, mark={**done, **({dst: 'active'} if live else {})})]
def move48(s):
    n, r, c = len(s.matrix), s.row, s.col; v, to = s.original[r][c], n - 1 - r
    if (c, to) == (r, c): return f'The centre stays put: {v} is written back where it was.'
    if c == 0: return f'Old row {r} becomes column {to}. Its first value, {v}, goes to the top.'
    if c == n - 1: return f'{v} completes column {to}: old row {r} is now in its new place.'
    return f'{v} goes just below {s.original[r][c - 1]} in column {to}.'
scene(48, 'brute', view=view, start='n = len',
      plan=['Save a copy of the matrix', 'Send each value to its rotated cell', 'Row r becomes column n − 1 − r'],
      intro='Turn the square a quarter turn clockwise, changing the matrix itself. Writing straight into it would destroy values not yet moved, so the direct way reads from a copy.',
      steps=[step('original = [', plan=0, tone='move', title='Copy the whole matrix', say='Every value can now be read safely from the copy, at the cost of a second grid of the same size.'),
             step('matrix[col][n - 1 - row]', plan=2, tone='info', title=lambda s: f'Move {s.original[s.row][s.col]} to its new place',
                  calc=lambda s: f'row {s.row}, column {s.col} → row {s.col}, column {len(s.matrix) - 1 - s.row}',
                  say=move48)],
      facts=lambda s: cards(s, 'n:alt row col original'),
      outro='Every value sits a quarter turn clockwise from where it began. The read source still holds the full second copy.')
def view(s):
    n = len(s.matrix); live = s._phase == 'step'
    mark, arrows = {}, []
    if live and s.col is not None and s._kind48 not in ('flip', 'diagonal'):
        a, b = (s.row, s.col), (s.col, s.row)
        mark = {a: 'active', b: 'alt'}; arrows = [(a, b, 'info'), (b, a, 'info')]
    if live: mark.update({(i, i): 'dim' for i in range(n) if (i, i) not in mark})
    if live and s._kind48 == 'flip': mark = {(s.row, c): 'active' for c in range(n)}
    if live and s._kind48 == 'diagonal': mark[n - 1, n - 1] = 'info'
    if s._phase == 'end': mark = {(r, c): 'good' for r in range(n) for c in range(n)}
    return [grid('The matrix, changed in place', s.matrix, mark=mark, arrows=arrows)]
def flipping48(s):
    s.__dict__['_kind48'] = 'flip'
    return True
def swap48(s):
    n = len(s.matrix)
    if (s.row, s.col) == (0, 1): return 'Cells on opposite sides of the diagonal trade places. Only cells above it are visited, so no pair is swapped back.'
    if (s.row, s.col) == (n - 2, n - 1): return 'That was the last pair above the diagonal. Each row now holds what used to be a column.'
    return f'{s.matrix[s.row][s.col]} moves up and {s.matrix[s.col][s.row]} moves down: mirror cells of the diagonal again.'
def flip48(s):
    if s.row == 0: return 'Row 0 holds the old first column, read from top to bottom. Clockwise needs it bottom up, so reverse it.'
    if s.row == len(s.matrix) - 1: return 'The last row is flipped, and every value is now in its rotated cell.'
    return f'Row {s.row} is flipped the same way. Its middle value does not move.'
scene(48, 'fast', view=view, start='n = len',
      plan=['Swap across the main diagonal', 'Then reverse every row', 'Together that is a quarter turn'],
      intro='A quarter turn clockwise equals two simple moves: mirror across the diagonal from top left to bottom right, then mirror left to right. Both only swap pairs.',
      steps=[step('matrix[row][col], matrix[col][row]', plan=0, tone='move', title=lambda s: f'Swap {s.matrix[s.col][s.row]} and {s.matrix[s.row][s.col]}',
                  calc=lambda s: f'row {s.row}, column {s.col} ↔ row {s.col}, column {s.row}',
                  say=swap48),
             step('matrix[row].reverse()', plan=1, tone='move', where=flipping48, title=lambda s: f'Reverse row {s.row}', calc=lambda s: f'{fmt(s._prev.matrix[s.row])} → {fmt(s.matrix[s.row])}',
                  say=flip48),
             step('for col in range(row + 1', plan=0, tone='info', before=True,
                  where=lambda s: s.row == len(s.matrix) - 1 and (s.__dict__.update(_kind48='diagonal') or True),
                  title='Last row: no pair to mirror',
                  say='No cell in this row lies above the diagonal. All mirror pairs are now done, so reverse the rows next.')],
      facts=lambda s: cards(s, 'n:alt row col', **(dict(col=None) if s._kind48 in ('flip', 'diagonal') else {})),
      outro='Mirror, then mirror again: the matrix is rotated clockwise using no second grid.')

# ---------------------------------------------------------------- 5 Longest Palindromic Substring
example(5, {'s': 'babccb'}, 'bccb')
def view(s):
    live = s._phase == 'step' and s.has('left', 'right')
    pal = live and s.s[s.left:s.right + 1] == s.s[s.left:s.right + 1][::-1]
    w = (s.left, s.right, 'good' if pal else 'bad') if live else None
    if s._phase == 'end': w = (s.s.find(s._result), s.s.find(s._result) + len(s._result) - 1, 'good')
    return [array('text', list(s.s), window=w, ptr=[('start', s.left, 'info'), ('end', s.right, 'active')] if live else []),
            chips('Longest palindrome so far', list(s.best or ''), empty='none yet')]
def skim5(s):
    c, best = s.candidate, s.best
    if c == c[::-1]: return f'"{c}" reads the same reversed, but length {len(c)} does not beat "{best}".'
    i = next(i for i in range(len(c)) if c[i] != c[-1 - i])
    if i == 0: return f'"{c}" starts with "{c[0]}" but ends with "{c[-1]}", so it cannot mirror.'
    return f'The outer letters of "{c}" agree, but further in "{c[i]}" faces "{c[-1 - i]}".'
def record5(s):
    if len(s.best) == 1: return 'A single letter always reads the same both ways, so it is the first record.'
    return f'"{s.best}" reads the same both ways and is longer than the old record of {len(s._prev.best)}.'
scene(5, 'brute', view=view, start='for left',
      plan=['Take every substring', 'Does it read the same reversed?', 'Keep it if it is longer'],
      intro='A palindrome reads the same in both directions. The direct way: cut out every substring, reverse it, and compare.',
      steps=[step('if candidate == candidate', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'"{s.candidate}" ' + ('is not a palindrome' if s.candidate != s.candidate[::-1] else 'is no longer'),
                  calc=lambda s: f'reversed: "{s.candidate[::-1]}"',
                  say=skim5),
             step('best = candidate', plan=2, tone='good', title=lambda s: f'"{s.best}" is the new longest', calc=lambda s: f'length {len(s.best)}',
                  say=record5)],
      facts=lambda s: cards(s, 'left right candidate best:good'),
      outro=lambda s: f'The answer is "{s._result}". Each substring was reversed from scratch, even when its middle had already been checked.')
def view(s):
    n = len(s.s); live = s._phase == 'step' and s.has('left', 'right')
    ptr, w, mark = [], None, {}
    if live:
        l, r = s.left, s.right
        ok = l >= 0 and r < n and s.s[l] == s.s[r]
        ptr = [('L', l, 'good' if ok else 'bad'), ('R', r, 'good' if ok else 'bad')]
        w = (l, r, 'good') if ok else (l + 1, r - 1, 'info')
        if not ok and l >= 0 and r < n: mark = {l: 'bad', r: 'bad'}
    best = s.s[s.best_start:s.best_start + s.best_length] if s.best_start is not None else ''
    if s._phase == 'start': best = ''
    if s._phase == 'end': w = (s.best_start, s.best_start + s.best_length - 1, 'good'); best = s._result
    return [array('text', list(s.s), window=w, ptr=ptr, mark=mark, ends=True),
            chips('Longest palindrome so far', list(best), empty='none yet')]
def middle5(s):
    return f'the letter at position {s.center}' if not s.offset else f'the gap after position {s.center}'
off5 = lambda s: s.left < 0 or s.right >= len(s.s)
def widen5(s):
    if s._branch and s.left == s.right: return f'One letter mirrors itself. Now try adding both neighbours of "{s.s[s.left]}".'
    if s._branch: return f'So "{s.s[s.left:s.right + 1]}" is a palindrome. Try one step wider.'
    inner = s.s[s.left + 1:s.right]
    if off5(s):
        if s.offset and s.center == len(s.s) - 1: return f'No letter follows position {s.center}, so this last gap has nothing to compare.'
        if s.center == 0 and not s.offset: return f'Left of position 0 there is nothing to compare, so this middle stays at "{s.s[0]}".'
        if s.center == len(s.s) - 1: return f'The last letter has nothing to its right, so its middle stops at "{s.s[-1]}".'
        return f'The edge of the text is reached, so this middle tops out at "{inner}".'
    a, b = s.s[s.left], s.s[s.right]
    if s.center == 0 and inner: return f'"{a}" differs from "{b}". Anything wider would contain this mismatch, so this middle is done.'
    if inner: return f'"{a}" differs from "{b}", so this middle tops out at "{inner}".'
    return f'"{a}" and "{b}" differ, so no palindrome grows from the gap after position {s.center}.'
scene(5, 'fast', view=view, start='for center',
      plan=['Pick a middle: a letter or a gap', 'Widen while the two ends match', 'Keep the longest found'],
      intro='A palindrome mirrors around its middle. So stand on each middle, a single letter or the gap between two, and widen while the letters on both sides match.',
      steps=[step('while left >= 0 and right', plan=lambda s: 0 if s._branch and s.left == s.right else 1, tone=lambda s: 'info' if s._branch else 'bad',
                  title=lambda s: f'Centre at "{s.s[s.left]}"' if s._branch and s.left == s.right else
                      f'"{s.s[s.left]}" and "{s.s[s.right]}" match' if s._branch else 'Stop widening',
                  calc=lambda s: f'middle: {middle5(s)}',
                  say=widen5),
             step('best_start, best_length = left', plan=2, tone='good', title=lambda s: f'"{s.s[s.left:s.right + 1]}" is the new longest', calc=lambda s: f'length {s.best_length}',
                  say=lambda s: 'Longer than every palindrome found so far, so remember where it starts.' if s.best_length < 4 else f'Length {s.best_length} beats {s._prev.best_length}, so this one becomes the answer to beat.')],
      facts=lambda s: cards(s, 'center offset left right best_length:good'),
      outro=lambda s: f'The answer is "{s._result}". Every palindrome has a middle, so trying each middle finds them all, with nothing copied or reversed.')

# ---------------------------------------------------------------- 347 Top K Frequent Elements
example(347, {'nums': [5, 3, 5, 8, 3, 5], 'k': 2}, [5, 3])
def counted347(s):
    return sum((s.counts or {}).values())
def scan347(s):
    live = s._phase == 'step' and s.counts is not None and s.ranked is None and s.answer is None and s.frequency is None
    i = counted347(s) - 1 if live else None
    return array('nums', s.nums, ptr=[('now', i, 'active')] if live else [], mark={j: 'done' for j in range(counted347(s))})
def view(s):
    r = s.ranked
    took = s._sub + 1 if s._sub is not None else s.k if s._phase == 'end' else 0
    return [scan347(s), mapping('Value → times seen', s.counts),
            array('Values ranked by count (count shown below)', r if r else [None] * 3, heads=[f'{s.counts[x]}×' for x in r] if r else ['', '', ''],
                  mark={j: 'good' for j in range(took)})]
count_step = lambda plan: step('counts[number] = counts.get', plan=plan, tone='info', title=lambda s: f'Count {s.number}: seen {s.counts[s.number]} time' + ('s' if s.counts[s.number] > 1 else ''),
                               say=lambda s: f'First sighting of {s.number}, so it gets its own tally.' if s.counts[s.number] == 1 else f'{s.number} again: its tally rises to {s.counts[s.number]}.')
scene(347, 'brute', view=view, start='for index',
      plan=['Count every value', 'Sort the values by their count', 'Take the first k'],
      intro=lambda s: f'Return the {s.k} values that appear most often. The direct way: count each value, sort them all by count, and take the front.',
      steps=[count_step(0),
             step('ranked = sorted', plan=1, tone='move', title='Sort all values by count', say='The most frequent value moves to the front. This orders every value, even those that cannot be in the answer.'),
             step('return ranked', before=True, plan=2, expand=lambda s: range(s.k), tone='good', title=lambda s: f'Take {s.ranked[s._sub]}',
                  say=lambda s: f'{s.ranked[s._sub]} appeared {s.counts[s.ranked[s._sub]]} times, the most of any value.' if s._sub == 0 else
                      f'{s.ranked[s._sub]}, seen {s.counts[s.ranked[s._sub]]} times, is next in line. That makes {s._sub + 1} values, so stop.' if s._sub == s.k - 1 else
                      f'{s.ranked[s._sub]} is number {s._sub + 1} by count.')],
      facts=lambda s: cards(s, 'k:alt index number counts ranked', **(dict(index=None, number=None) if s.ranked is not None else {})),
      outro=lambda s: f'The answer is {fmt(s._result)}. Sorting costs about m log m for m different values.')
def view(s):
    n = len(s.nums)
    b = s.buckets
    cells = [', '.join(map(str, b[i])) if b else None for i in range(1, n + 1)]
    mark = {}
    if b and s.answer is not None and s.frequency is not None and s._phase == 'step':
        mark = {f - 1: 'dim' for f in range(s.frequency + 1, n + 1)}
        mark[s.frequency - 1] = 'active'
    elif b and s._phase == 'step' and s.frequency is not None: mark = {s.frequency - 1: 'active'}
    if s._phase == 'end': mark = {f - 1: 'good' for f in range(1, n + 1) if b[f] and b[f][0] in s._result}
    return [scan347(s), mapping('Value → times seen', s.counts),
            array('Buckets: the label is how many times seen', cells, heads=[f'{i}×' for i in range(1, n + 1)], mark=mark)]
scene(347, 'fast', view=view, start='for index',
      plan=['Count every value', 'Drop each value into the bucket for its count', 'Read buckets from the highest count'],
      intro=lambda s: f'No count can exceed the list length, {len(s.nums)}. So make one bucket per possible count and place values directly, with no sorting.',
      steps=[count_step(0),
             step('buckets[frequency].append', plan=1, tone='move', title=lambda s: f'{s.number} goes to bucket {s.frequency}', calc=lambda s: f'{s.number} was seen {s.frequency} time' + ('s' if s.frequency > 1 else ''),
                  say=lambda s: 'The count is the address: this bucket holds values seen that many times. No values are compared with each other.' if s.frequency == max(s.counts.values()) else
                      f'Seen only once, {s.number} goes in the leftmost bucket.' if s.frequency == 1 else
                      f'{s.number} was seen less often than {max(s.counts, key=s.counts.get)}, so its bucket sits further left.'),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Take {s.number} from bucket {s.frequency}',
                  say=lambda s: f'Scanning from the right, this is the first bucket that is not empty, so {s.number} is the most frequent.' if len(s.answer) == 1 else
                      f'Next comes {s.number}. That makes {s.k} values, so stop without reading further.' if len(s.answer) == s.k else f'Next comes {s.number}.')],
      gap=lambda s: 'No value was seen ' + ', '.join(str(v['frequency']) for _, v in s._gap) + ' times: those buckets are empty, so the scan passes them.',
      facts=lambda s: cards(s, 'k:alt index number frequency counts buckets answer:good', **(dict(index=None, counts=None if s.answer is not None else size_of(s.counts)) if s.buckets is not None else {}), answer=None if s.answer is None else fmt(s.answer)),
      outro=lambda s: f'The answer is {fmt(s._result)}. Count, fill the buckets, read from the top: nothing was ever sorted.')

# ---------------------------------------------------------------- 380 Insert Delete GetRandom O(1)
example(380, {'operations': [['insert', 4], ['insert', 7], ['insert', 9], ['remove', 4], ['insert', 7], ['remove', 9], ['getRandom', None]]}, [True, True, True, True, False, True, 7])
def opname380(o): return 'getRandom' if o[0] == 'getRandom' else f'{o[0]} {o[1]}'
def calls380(s, current):
    res = list(s.results or [])
    return ops('Calls, with what each returned', [opname380(o) for o in s.operations], current=current,
               results=res + [None] * (len(s.operations) - len(res)))
def cur380(s):
    if s._phase != 'step': return None
    return len(s.results) - (1 if s._tag == 'answer' else 0)
said380 = lambda s: opname380((s.operation, s.value))
def result380(where_):
    """The steps that record what a call returned, shared by both versions."""
    plan = lambda s: {'insert': 0, 'remove': 1, 'getRandom': 2}[s.operation]
    return [step('results.append(False)', plan=plan, tone='bad', where=tag('answer'), title=lambda s: f'{said380(s)} returns False', say=lambda s: f'{s.value} was already {where_}, so nothing was changed.' if s.operation == 'insert' else f'{s.value} is not stored, so there was nothing to remove.'),
            step('results.append(True)', plan=plan, tone='good', where=tag('answer'), title=lambda s: f'{said380(s)} returns True', say=lambda s: f'{s.value} is stored now. ' + left380(s) if s.operation == 'insert' else f'{s.value} is gone. ' + left380(s)),
            step('results.append(random', plan=plan, tone='good', where=tag('answer'), title=lambda s: f'getRandom returns {s.results[-1]}',
                 say=lambda s: f'Any stored value is a valid result. Only {s.values[0]} remains here, so every draw gives it.' if len(s.values) == 1 else f'This draw picked {s.results[-1]}. Each stored value is equally likely.')]
def left380(s): return f'The list holds {fmt(s.values)}.' if s.values else 'The list is empty.'
def view(s):
    mark, v = {}, s.values or []
    if s._tag == 'find' and s.value in v: mark = {v.index(s.value): 'bad' if s.operation == 'insert' else 'active'}
    elif s._tag == 'find': mark = {i: 'dim' for i in range(len(v))}
    elif s._tag == 'append': mark = {len(v) - 1: 'good'}
    elif s._tag == 'cut': mark = {i: 'info' for i in range(s._prev.values.index(s.value), len(v))}
    elif s._phase == 'step' and s.operation == 'getRandom': mark = {v.index(s.results[-1]): 'good'}
    return [calls380(s, cur380(s)), array('The stored values, in a plain list', v, mark=mark)]
def find380(s):
    v, n = s.value, len(s.values)
    if not n: return f'The list is empty, so {v} cannot be in it.'
    if v in s.values: return f'Read the list from the front until {v} turns up at position {s.values.index(v)}.'
    return f'{v} matches none of the {n} stored values, and every one had to be read.' if n > 1 else f'{v} is not {s.values[0]}, the only stored value.'
def cut380(s):
    at, n = s._prev.values.index(s.value), len(s.values)
    if at == n: return f'{s.value} was at the end, so nothing had to move this time.'
    return f'Position {at} is now empty, so every later value slides one place left.'
scene(380, 'brute', view=view, start='for operation',
      plan=['Insert: search, then append', 'Remove: search, then shift the rest left', 'Random: pick any position'],
      intro='Support insert, remove and get-random without duplicates. A plain list can do all three, but it has to search for values.',
      steps=[step(at, plan=lambda s: 0 if s.operation == 'insert' else 1, tone='info', where=tag('find'), title=lambda s: f'{said380(s)}: search for {s.value}', say=find380)
             for at in ('if value in values', 'if value not in values')] + [
             step('values.append(value)', plan=0, tone='move', where=tag('append'), title=lambda s: f'Append {s.value} at position {len(s.values) - 1}', say='It is new, so it goes at the end of the list.'),
             step('values.remove(value)', plan=1, tone='move', where=tag('cut'), title=lambda s: f'Cut {s.value} out of the list', say=cut380)] + result380('in the list'),
      facts=lambda s: cards(s, 'operation:plain value values results'),
      outro='Every answer is correct, but each insert and remove searched the list, and removing from the middle shifts the values after it.')
def view(s):
    mark, mm, v, p = {}, {}, s.values or [], s.positions or {}
    if s._phase == 'step':
        if s._tag == 'find' and s.value in p: mm = {s.value: 'bad' if s.operation == 'insert' else 'active'}; mark = {p[s.value]: 'bad' if s.operation == 'insert' else 'active'}
        elif s._tag == 'note': mm = {s.value: 'good'}
        elif s._tag == 'append': mm = {s.value: 'good'}; mark = {len(v) - 1: 'good'}
        elif s._tag == 'copy': mark = {len(v) - 1: 'alt', s.index: 'active'}; mm = {s.value: 'bad', s.last_value: 'alt'}
        elif s._tag == 'point': mark = {s.index: 'good'}; mm = {s.value: 'bad', s.last_value: 'good'}
        elif s._tag == 'pop': mm = {s.value: 'bad'}
        elif s._tag == 'answer' and s.operation == 'getRandom': mark = {v.index(s.results[-1]): 'good'}; mm = {s.results[-1]: 'good'}
    return [calls380(s, cur380(s)), array('The stored values, in a list with no gaps', v, mark=mark),
            mapping('Value → its position', p, mark=mm, side=False)]
def look380(s):
    v = s.value
    if v in s.positions: return f'The map says {v} is at position {s.positions[v]}. One lookup, with no scanning.'
    return f'The map has no entry for {v}, so it is not stored. One lookup, with no scanning.'
def copy380(s):
    if s.last_value == s.value: return f'{s.value} is itself the last value, so this copy changes nothing.'
    return f'The last value, {s.last_value}, is written over {s.value}. Order does not matter here, so nothing needs to shift.'
scene(380, 'fast', view=view, start='for operation',
      plan=['Insert: record the position and append', 'Remove: fill the hole with the last value, drop the last slot', 'Random: pick any position'],
      intro='A list gives instant random picks, a map gives instant search. Keep both. The one problem is removal from the middle: fill the hole with the last value.',
      steps=[step(at, plan=lambda s: 0 if s.operation == 'insert' else 1, tone='info', where=tag('find'), title=lambda s: f'{said380(s)}: look up {s.value}', say=look380)
             for at in ('if value in positions', 'if value not in positions')] + [
             step('positions[value] = len(values)', plan=0, tone='move', where=tag('note'), title=lambda s: f'Record position {s.positions[s.value]} for {s.value}', say=lambda s: f'The list holds {len(s.values)} now, so the next free position is {len(s.values)}.'),
             step('values.append(value)', plan=0, tone='move', where=tag('append'), title=lambda s: f'Append {s.value} at position {len(s.values) - 1}', say='The list and the map now agree about where it is.'),
             step('values[index] = last_value', plan=1, tone='move', where=tag('copy'), title=lambda s: f'Copy {s.last_value} over {s.value}', calc=lambda s: f'position {s.index} now holds {s.last_value}', say=copy380),
             step('positions[last_value] = index', plan=1, tone='move', where=tag('point'), title=lambda s: f'Update the map: {s.last_value} is at position {s.index}', say=lambda s: f'{s.last_value} has moved, so its old position in the map would be wrong.'),
             step('values.pop()', plan=1, tone='move', where=tag('pop'), title='Drop the last slot', say=lambda s: f'{s.last_value} was in the list twice. Removing the last slot leaves one copy of it.'),
             step('del positions[value]', plan=1, tone='move', where=tag('forget'), title=lambda s: f'Delete {s.value} from the map', say=lambda s: f'{s.value} is no longer in the list, so its entry goes too.')] + result380('in the map'),
      facts=lambda s: cards(s, 'value values positions index last_value', **({} if s._tag in ('copy', 'point', 'pop', 'forget') else dict(index=None, last_value=None))),
      outro='Same answers, and every call took a fixed number of steps on average: no searching and no shifting.')

# ---------------------------------------------------------------- 76 Minimum Window Substring
def best76(s):
    if s._phase == 'end': return s._result
    if s.best is not None: return s.best
    if s.best_length is None or s.best_length > len(s.s): return ''
    return s.s[s.best_start:s.best_start + s.best_length]
def covers76(s):
    part = s.s[s.left:s.right + 1]
    return all(part.count(c) >= n for c, n in s.required.items())
def view(s):
    live = s._phase == 'step' and s.has('left', 'right') and s.left <= s.right
    ok = live and covers76(s)
    w = (s.left, s.right, 'alt' if s._sub == 'keep' else 'good' if ok else 'info') if live else (s.s.index(s._result), s.s.index(s._result) + len(s._result) - 1, 'good') if s._phase == 'end' and s._result else None
    counts = s.counts or {}
    req = s.required or {}
    best = best76(s)
    return [array('text', list(s.s), window=w, ptr=[('start', s.left, 'info'), ('end', s.right, 'good' if ok else 'active')] if live else []),
            mapping('Letter counts (current / required)', {c: f'{counts.get(c, 0)} / {n}' for c, n in req.items() if s._phase != 'end'},
                    arrow=':', mark={c: 'good' if counts.get(c, 0) >= n else 'bad' for c, n in req.items()} if live else {},
                    side=False),
            chips('Saved shortest window', [best] if best else [], mark={0: 'good'} if s._phase == 'end' and best else {}, empty='none yet')]
miss76 = lambda s: ', '.join(f'"{c}"' for c, n in s.required.items() if s.s[s.left:s.right + 1].count(c) < n)
def best76_say(s):
    old = s._prev.best
    if not old: return 'All letters are present for the first time from this start, so a longer end cannot be better.'
    return f'Complete after {len(s.candidate)} letters from this start, beating "{old}". A longer end could only be worse.'
def short76(s):
    c = s.s[s.right]
    if s.right == len(s.s) - 1: return f'The text ran out, so start {s.left} never finds {miss76(s)} and gives no answer.'
    kind = 'is needed and now counted' if c in s.required else 'is not one of the needed letters'
    return f'"{c}" at position {s.right} {kind}. Start {s.left} still misses {miss76(s)}.'
def draw76(s):
    if s._branch: return False
    if s.right in (s.left, len(s.s) - 1):
        return True
    c = s.s[s.right]
    return c in s.required and s.s[s.left:s.right].count(c) < s.required[c]
def gap76(s):
    ends = [v['right'] for _, v in s._gap if 'right' in v]
    if not ends: return ''
    letters = s.s[min(ends):max(ends) + 1]
    at = f'position {ends[0]}' if len(ends) == 1 else f'positions {min(ends)}–{max(ends)}'
    still_missing = ', '.join(
        f'"{c}"' for c, n in s.required.items()
        if s.s[s.left:max(ends) + 1].count(c) < n
    )
    return f'From start {s.left}, taking "{letters}" at {at} still leaves {still_missing} missing.'
scene(76, 'brute', view=view, start='for left',
      plan=['Fix where the window starts', 'Extend until every needed letter is in', 'Keep it if it is the shortest'],
      intro=lambda s: f'Find the shortest piece of the text holding every letter of "{s.t}". The direct way: from each start, extend until all are present.',
      steps=[step('best = candidate', plan=2, tone='good', where=tag('full'), title=lambda s: f'"{s.candidate}" is the new shortest', calc=lambda s: f'length {len(s.candidate)}',
                  say=best76_say),
             step('if not best or len', plan=2, tone='info', where=tag('full', lambda s: not s._branch), title=lambda s: f'"{s.candidate}" works but is no shorter',
                  calc=lambda s: f'length {len(s.candidate)}, best {len(s.best)}',
                  say=lambda s: f'Start {s.left} only ties "{s.best}", so the record stays.' if len(s.candidate) == len(s.best) else
                      f'Start {s.left} needs {len(s.candidate)} letters, more than "{s.best}". The next start counts again from nothing.'),
             step('if all(', plan=1, tone=lambda s: 'bad' if s.right == len(s.s) - 1 else 'info', where=draw76,
                  title=lambda s: f'Start {s.left} never gets every letter' if s.right == len(s.s) - 1 else f'Start {s.left}: take "{s.s[s.right]}" at position {s.right}',
                  calc=lambda s: f'missing {miss76(s)}',
                  say=short76)],
      gap=gap76,
      routine={'for char in t': 'counts the letters of t once before the search; the diagram shows the finished counts'},
      facts=lambda s: cards(s, 'left right counts candidate best:good', candidate=s.candidate if s._tag == 'full' else None),
      outro=lambda s: f'The shortest window is "{s._result}". Every new start counted the same letters again.')
grew76 = lambda s: s._prev.right != s.right
def grown76(s):
    if s._branch:
        if s.best_length > len(s.s): return 'The window now holds every needed letter. Try to make it shorter.'
        return f'"{s.s[s.left:s.right + 1]}" covers every letter again. Try trimming it.'
    if s.char not in s.required: return f'"{s.char}" is not a needed letter. Still missing {miss76(s)}.'
    return f'Still missing {miss76(s)}, so keep growing.'
def dropped76(s):
    out = s.outgoing
    if out not in s.required: return f'"{out}" was never needed, so dropping it costs nothing.'
    if s.satisfied == len(s.required): return f'The window had a spare "{out}", so every letter is still covered.'
    return f'Now {miss76(s)} is missing. Go back to growing.'
scene(76, 'fast', view=view, start='for right',
      plan=['Grow the window to the right', 'All letters in? Record if shortest', 'Shrink from the left while still covered'],
      intro=lambda s: f'Grow one window until it holds every letter of "{s.t}", then shrink it from the left until it stops doing so. Neither end ever moves back.',
      steps=[step('while satisfied', plan=0, tone=lambda s: 'good' if s._branch else 'info', where=grew76,
                  title=lambda s: f'Take "{s.char}": ' + ('all letters in' if s._branch else 'still missing some'),
                  calc=lambda s: f'{s.satisfied} of {len(s.required)} letters covered',
                  say=grown76),
             step('best_start, best_length = left', plan=1, tone='good', title=lambda s: f'"{s.s[s.left:s.right + 1]}" is the new shortest', calc=lambda s: f'length {s.best_length}',
                  say=lambda s: 'The first window holding every letter, so it is the record to beat.' if s._prev.best_length > len(s.s) else
                      f'{s.best_length} letters beats the old record of {s._prev.best_length}.'),
             step('if right - left + 1 < best_length', plan=1, tone='info', where=lambda s: not s._branch,
                  expand=lambda s: ['keep'], title=lambda s: f'"{s.s[s.left:s.right + 1]}" is no shorter',
                  calc=lambda s: f'length {s.right - s.left + 1}, record {s.best_length}',
                  say=lambda s: f'This covered window only ties length {s.best_length}. Keep the saved one and try trimming.' if s.right - s.left + 1 == s.best_length else
                      f'All letters fit, but this window is longer than "{best76(s)}". Keep the record and try dropping "{s.s[s.left]}".'),
             step('left += 1', plan=2, tone='move', title=lambda s: f'Drop "{s.outgoing}" from the left',
                  calc=lambda s: f'{s.satisfied} of {len(s.required)} letters covered',
                  say=dropped76)],
      routine={'for char in t': 'counts the letters of t once before the window moves; the diagram shows the finished counts'},
      facts=lambda s: cards(s, 'left right counts satisfied best_length:good', best_length=None if s.best_length is None else 'none yet' if s.best_length > len(s.s) else s.best_length),
      outro=lambda s: f'The answer is the saved "{s._result}". The counts belong to the last window tried, which no longer holds every needed letter.')
