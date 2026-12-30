"""A. Basics, Group A."""
from scene import *

# ---------------------------------------------------------------- 1 Two Sum
def view(s):
    hit = s.has('left', 'right') and s.nums[s.left] + s.nums[s.right] == s.target
    return [array('nums', s.nums, ptr=[('first', s.left, 'good' if hit else 'info'), ('second', s.right, 'good' if hit else 'active')],
                  mark={i: 'good' for i in (s.left, s.right)} if hit else {i: 'dim' for i in range(s.left or 0)})]
pair = lambda s: s.nums[s.left] + s.nums[s.right]
scene(1, 'brute', view=view, start='for left',
      plan=['Fix the first number', 'Pair it with every number after it', 'Stop when a pair adds up to the target'],
      intro=lambda s: f'Find two different positions whose values add up to {s.target}. The direct way: try every pair, one at a time.',
      steps=[step('if nums[left] + nums[right] == target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: 'Match found' if s._branch else 'Not this pair',
                  calc=lambda s: f'{fmt(s.nums[s.left])} + {fmt(s.nums[s.right])} = {pair(s)}' + (' ✓' if s._branch else f'  ≠  {s.target}'),
                  say=lambda s: 'The two values reach the target, so these two positions are the answer.' if s._branch else
                      f'{"Too small" if pair(s) < s.target else "Too big"}. ' + ('Keep the first number and try the next partner.' if s.right < len(s.nums) - 1 else 'No partners are left for this first number, so move it forward.'))],
      facts=lambda s: [('target', s.target, 'alt'), ('pairs tried', 0 if s.right is None else s.left * len(s.nums) - s.left * (s.left + 1) // 2 + s.right - s.left)],
      outro=lambda s: f'Positions {s._result[0]} and {s._result[1]} work. Every earlier pair was tested by hand: that repeated work is what the hash map removes.')

def view(s):
    i, found = s.index, s._phase == 'end' or (s.complement is not None and s.complement in (s.seen or {}) and s.complement != s.number)
    mate = (s.seen or {}).get(s.complement) if found else None
    return [array('nums', s.nums, ptr=[('now', i, 'good' if found else 'active'), ('partner', mate, 'good')],
                  mark={**{j: 'done' for j in (s.seen or {}).values()}, **({i: 'good', mate: 'good'} if found else {i: 'active'})}),
            mapping('Seen so far: value → position', s.seen, mark={s.complement: 'good'} if found else {s.number: 'info'})]
scene(1, 'fast', view=view, start='for index',
      plan=['Take the next number', 'Work out the partner it needs', 'Partner already seen? Done', 'Otherwise remember this number'],
      intro=lambda s: f'Instead of testing pairs, ask one question per number: have I already seen the partner that brings it to {s.target}?',
      steps=[step('if complement in seen', plan=2, tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'Need {fmt(s.complement)}: ' + ('already seen' if s._branch else 'not seen yet'),
                  calc=lambda s: f'{s.target} − {fmt(s.number)} = {fmt(s.complement)}',
                  say=lambda s: f'{fmt(s.complement)} is stored at position {s.seen[s.complement]}. One lookup finds the pair.' if s._branch else
                      f'{fmt(s.number)} can only be completed by {fmt(s.complement)}, and the map does not contain it.'),
             step('seen[number] = index', plan=3, tone='move', title=lambda s: f'Remember {fmt(s.number)}',
                  say=lambda s: f'Store {fmt(s.number)} at position {s.index}. If a later number needs it, the lookup is instant.')],
      facts=lambda s: [('target', s.target, 'alt'), ('current', s.number, 'active'), ('needs', s.complement, 'info')],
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
area_facts = lambda s: [('L', s.left, 'good'), ('R', s.right, 'active'), ('area', s.area), ('best so far', s.max_area, 'good')] if s._phase != 'end' else []
area_calc = lambda s: f'min({s.height[s.left]}, {s.height[s.right]}) × ({s.right} − {s.left}) = {s.area}'
better = lambda s: s.area > (s._prev.max_area or 0)
scene(11, 'brute', view=view, start='for left', condense=(16, 3),
      plan=['Fix a left wall', 'Try every right wall after it', 'Keep the largest area seen'],
      intro='Water between two walls rises only to the shorter one. The direct way is to measure every pair of walls.',
      steps=[step('max_area = max', plan=lambda s: 2 if better(s) else 1, tone=lambda s: 'good' if better(s) else 'bad', calc=area_calc,
                  title=lambda s: 'New best container' if better(s) else 'Not better',
                  say=lambda s: f'This pair holds {s.area}, more than anything before it.' if better(s) else f'This pair holds {s.area}; the best stays {s.max_area}. Try the next right wall.' if s.right < len(s.height) - 1 else f'This pair holds {s.area}; the best stays {s.max_area}. Move the left wall and start again.')],
      facts=area_facts, outro=lambda s: f'All {len(s.height) * (len(s.height) - 1) // 2} pairs were measured. The largest holds {s._result}. Much of it was wasted: narrower pairs with the same short wall could never win.')
scene(11, 'fast', view=view, start='while left < right',
      plan=['Start with the widest pair', 'Measure the area', 'Move the shorter wall inward'],
      intro='Start as wide as possible. Every move makes the container narrower, so a move is only useful if it can find a taller limiting wall.',
      steps=[step('max_area = max', plan=1, tone=lambda s: 'good' if better(s) else 'info', calc=area_calc,
                  title=lambda s: 'New best container' if better(s) else 'Measure this pair',
                  say=lambda s: (f'The {"left" if s.height[s.left] < s.height[s.right] else "right"} wall is shorter, so it sets the water level' if s.height[s.left] != s.height[s.right] else 'Both walls are the same height, and that height is the water level') + (f'. Best is now {s.max_area}.' if better(s) else f'. {s.area} does not beat {s.max_area}.')),
             step('left += 1', plan=2, tone='move', title=lambda s: f'Move L to {s.left}', where=lambda s: s.left < s.right,
                  say=lambda s: f'Wall {s._prev.left} (height {s.height[s._prev.left]}) was the limit. Any narrower container that keeps it can only be smaller, so discard it.'),
             step('right -= 1', plan=2, tone='move', title=lambda s: f'Move R to {s.right}', where=lambda s: s.left < s.right,
                  say=lambda s: f'Wall {s._prev.right} (height {s.height[s._prev.right]}) was the limit. Any narrower container that keeps it can only be smaller, so discard it.')],
      facts=area_facts, outro=lambda s: f'The walls met after {len(s.height) - 1} measurements. Every discarded wall was proven useless, so {s._result} is the maximum.')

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
scene(42, 'brute', view=view, start='for index',
      plan=['Stand on one position', 'Find the tallest wall on each side', 'The lower of the two sets the water level'],
      intro='Water above a position is held in by a wall on each side. For every position, search both sides for its tallest wall.',
      steps=[step('total_water += water', plan=2, tone=lambda s: 'good' if s.water else 'info', calc=lambda s: f'min({s.left_max}, {s.right_max}) − {s.height[s.index]} = {s.water}',
                  title=lambda s: f'Position {s.index} holds {s.water}' if s.water else f'Position {s.index} stays dry',
                  say=lambda s: f'Walls of {s.left_max} and {s.right_max} surround ground of height {s.height[s.index]}. Water fills up to the lower wall.' if s.water else
                      f'The ground here is as high as the lower of its two walls ({min(s.left_max, s.right_max)}), so nothing can collect.')],
      facts=water_facts, outro=lambda s: f'{s._result} units in total. Both side searches were repeated from scratch at every position, which is what the two-pointer version avoids.')
def view(s):
    h, n = s.height, len(s.height); l, r = s.left, s.right; lv = levels(h)
    if s._phase == 'start': l, r = 0, n - 1
    done, here = set(), None
    if s._phase == 'end': done = set(range(n)); l = r = None
    else:
        done = set(range(l)) | set(range(r + 1, n))
        if s._phase == 'step': here = l if left_side42(s) else r
    return [bars('Ground height, with counted water', h, water={j: (lv[j], 'info') for j in done | ({here} if here is not None else set())},
                 ptr=[('L', l, 'good'), ('R', r, 'active')], mark={j: 'dim' for j in done} if s._phase != 'end' else {})]
left_side42 = lambda s: (s._prev.left_max or 0) <= (s._prev.right_max or 0)
here42 = lambda s: s.left if left_side42(s) else s.right
def why42(s):
    left = left_side42(s)
    side, other = ('left', 'right') if left else ('right', 'left')
    pm, po = (s._prev.left_max or 0, s._prev.right_max or 0) if left else (s._prev.right_max or 0, s._prev.left_max or 0)
    m = s.left_max if left else s.right_max
    picked = f'{side.title()} side chosen: its tallest ({pm}) ≤ the {other} ({po}). '
    if s.water: return picked + f'The tallest wall seen from the {side} is now {m}, so that is the water level here.'
    return picked + f'Ground {s.height[here42(s)]} is now the tallest seen there, so nothing collects. It is the wall for later positions.'
scene(42, 'fast', view=view, start='while left <= right',
      plan=['Compare the tallest wall seen from each end', 'Settle one position on the lower side', 'Then move that pointer inward'],
      intro='The water level depends only on the lower of the two walls. So always settle a position on the side whose tallest wall is lower: that side is already decided.',
      steps=[step('total_water += water', plan=1, tone=lambda s: 'good' if s.water else 'move',
                  calc=lambda s: f'{s.left_max if left_side42(s) else s.right_max} − {s.height[here42(s)]} = {s.water}',
                  title=lambda s: f'Position {here42(s)} holds {s.water}' if s.water else f'Position {here42(s)} stays dry', say=why42)],
      facts=lambda s: [('tallest from left', s.left_max, 'good'), ('tallest from right', s.right_max, 'active'), ('water here', s.water if s._phase == 'step' else None, 'info'), ('total', s.total_water)] if s._phase != 'end' else [],
      outro=lambda s: f'{s._result} units, with every position settled exactly once and no side searches.')

# ---------------------------------------------------------------- 424 Longest Repeating Character Replacement
def common(counts): return max(counts, key=counts.get) if counts and max(counts.values()) else None
def view(s):
    l, r = s.left, s.right; w = (l, r) if s.has('left', 'right') and s._phase != 'end' else (None, None)
    tone = None
    if w[0] is not None:
        tone = 'good' if true_need424(s) <= s.k else 'info' if r - l + 1 - s.max_frequency <= s.k else 'bad'
    c = common(s.counts)
    if s._phase == 'end': w, tone = win424(s), 'good'
    return [array('text', s.s, window=(*w, tone), ptr=[('start', w[0], 'info'), ('end', w[1], 'active')],
                  mark={i: 'pink' for i in range(l, r + 1) if s.s[i] != c} if w[0] is not None and s._phase != 'end' else {}),
            mapping('Letters in the window', s.counts if s._phase != 'end' else {}, mark={c: 'info'} if s._phase != 'end' else {})]
def win424(s):
    n, size = len(s.s), s._result
    return next((i, i + size - 1) for i in range(n - size + 1) if size - max(s.s[i:i + size].count(c) for c in set(s.s[i:i + size])) <= s.k)
def true_need424(s):
    part = s.s[s.left:s.right + 1]
    return len(part) - max((part.count(c) for c in set(part)), default=0)
need = lambda s: s.right - s.left + 1 - s.max_frequency
size424 = lambda s: f'{s.right - s.left + 1} letter' + ('s' if s.right > s.left else '')
win_facts = lambda s: [('window length', s.right - s.left + 1 if s.has('right') else None), ('replacements allowed', s.k, 'alt'), ('best', s.max_length, 'good')] if s._phase != 'end' else []
fit_calc = lambda s: f'{size424(s)} − {s.max_frequency} most common = {need(s)} to replace'
seen_calc424 = lambda s: f'{size424(s)} − {s.max_frequency} (highest count seen) = {need(s)}'
scene(424, 'brute', view=view, start='for left', condense=(16, 3),
      plan=['Fix where the window starts', 'Extend it one letter at a time', 'Keep it if few enough letters need replacing'],
      intro=lambda s: f'A window can become all one letter by replacing everything except its most common letter. Test every window against the limit of {s.k}.',
      steps=[step('if right - left + 1 - max_frequency <= k', plan=2, tone=lambda s: 'good' if s._branch else 'bad', calc=fit_calc,
                  title=lambda s: f'"{s.s[s.left:s.right + 1]}" from position {s.left} ' + ('works' if s._branch else 'needs too many'),
                  say=lambda s: f'Within the limit of {s.k}, so a window of length {s.right - s.left + 1} is possible.' if s._branch else f'Over the limit of {s.k}. Longer windows from this start are still tested, because this version never reasons about them.')],
      facts=win_facts, outro=lambda s: f'The longest window that fits is {s._result}. Counting restarted for every start position.')
def grow_say424(s):
    if need(s) > s.k: return f'Over the limit of {s.k}: the window must give up a letter on the left.'
    if true_need424(s) <= s.k: return f'Within the limit of {s.k}: the window can keep this new length.'
    return 'This window is not really valid, but it is no longer than one already proven, so the answer stays honest.'
scene(424, 'fast', view=view, start='for right',
      plan=['Extend the window to the right', 'Compare with the highest letter count seen', 'Too many? Drop the leftmost letter', 'Record a longer window'],
      intro=lambda s: f'Keep one window and slide it. A window works when everything except its most common letter can be replaced within {s.k}. Only a longer one is worth finding.',
      steps=[step('max_frequency = max', plan=1, tone=lambda s: 'info' if need(s) <= s.k else 'bad', calc=seen_calc424,
                  title=lambda s: f'Take in "{s.char}"', say=grow_say424),
             step('left += 1', plan=2, tone='move', calc=seen_calc424, title=lambda s: f'Drop "{s.s[s.left - 1]}" from the left',
                  say=lambda s: 'The window slides along at the same length. Only a longer valid window could improve the answer.' if true_need424(s) <= s.k else
                      f'This window really needs {true_need424(s)} replacements. Keeping the old highest count is safe: the window only grows again once a count beats it.'),
             step('max_length = max', plan=3, tone='good', where=lambda s: s.max_length > (s._prev.max_length or 0), title=lambda s: f'Best length is now {s.max_length}', say=lambda s: f'"{s.s[s.left:s.right + 1]}" is the longest window that fits so far.')],
      facts=win_facts, outro=lambda s: f'The longest window is {s._result}. Both ends only ever moved right, so each letter was added and removed at most once.')

# ---------------------------------------------------------------- 242 Valid Anagram
def view(s):
    mark = {s._sub: 'info'} if s._sub is not None else {}
    return [chips('first word, sorted', s.sorted_s, mark=mark, empty='not sorted yet'),
            chips('second word, sorted', s.sorted_t, mark=mark, empty='not sorted yet')]
scene(242, 'brute', view=view, start='sorted_s = sorted(s)',
      plan=['Sort the letters of the first word', 'Sort the letters of the second word', 'Compare the sorted lists position by position'],
      intro='Two words are anagrams when they use the same letters the same number of times. Sorting both words puts the letters in a fixed order, so the two lists can be compared directly.',
      steps=[step('sorted_s = sorted(s)', plan=0, tone='move', title='Sort the first word',
                  calc=lambda s: f'"{s.s}" → "{"".join(s.sorted_s)}"',
                  say='Arrange its letters alphabetically. Any rearrangement of the same letters gives the same sorted list.'),
             step('sorted_t = sorted(t)', plan=1, tone='move', title='Sort the second word',
                  calc=lambda s: f'"{s.t}" → "{"".join(s.sorted_t)}"',
                  say='Both words are now in the same form. If they are anagrams, the two lists must match letter for letter.'),
             step('return sorted_s == sorted_t', before=True, plan=2, expand=lambda s: range(len(s.sorted_s)),
                  tone=lambda s: 'good' if s.sorted_s[s._sub] == s.sorted_t[s._sub] else 'bad',
                  title=lambda s: f'Letter {s._sub + 1} of {len(s.sorted_s)}: ' + ('same' if s.sorted_s[s._sub] == s.sorted_t[s._sub] else 'different'),
                  calc=lambda s: f'"{s.sorted_s[s._sub]}" and "{s.sorted_t[s._sub]}"',
                  say=lambda s: 'The first position agrees. Equal lists need every position to match, so keep checking.' if s._sub == 0 else
                      'The last position agrees too, so no mismatch exists anywhere.' if s._sub == len(s.sorted_s) - 1 else
                      f'Still equal. Positions left to check: {len(s.sorted_s) - 1 - s._sub}.')],
      facts=lambda s: [('first word', s.s), ('second word', s.t)],
      outro=lambda s: f'Both lists read "{"".join(s.sorted_s)}", so the answer is {s._result}. Sorting costs about n log n work per word; the next version avoids sorting.')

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
scene(242, 'fast', view=view, start='if len(s) != len(t)',
      plan=['Tally the letters of the first word', 'Use up one tally for each letter of the second word', 'No tally left for a letter? Not an anagram'],
      intro='Instead of sorting, count letters. Build a tally from the first word, then use it up with the second word. A letter with no tally left means the words cannot match.',
      steps=[step('counts[char] = counts.get(char, 0) + 1', plan=0, tone='info', title=lambda s: f'Count "{s.char}" in the first word',
                  calc=lambda s: f'tally of "{s.char}" → {s.counts[s.char]}',
                  say=lambda s: f'Add one to the tally for "{s.char}". Each "{s.char}" in the second word will use one of these.'),
             step('if counts.get(char, 0) == 0', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'No "{s.char}" left to match',
                  say=lambda s: f'The second word needs a "{s.char}" the first word does not have, so the answer is False.'),
             step('counts[char] -= 1', plan=1, tone='move', title=lambda s: f'Use up one "{s.char}"',
                  calc=lambda s: f'tally of "{s.char}" → {s.counts[s.char]}',
                  say=lambda s: f'This "{s.char}" in the second word is matched with one from the first word.')],
      facts=lambda s: [('tally total', sum(s.counts.values()) if s.counts else None)],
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
scene(125, 'brute', view=view, start='cleaned = []',
      plan=['Skip anything that is not a letter or digit', 'Keep each letter in lowercase, in order', 'Compare mirror-image pairs'],
      intro='A palindrome reads the same forwards and backwards. The direct way: build a clean list of letters, then compare it with its reverse.',
      steps=[step('if char.isalnum()', where=lambda s: not s.char.isalnum(), plan=0, tone='move', title=lambda s: f'Skip {ch(s.char)}',
                  say='Spaces and punctuation do not count, so they are dropped before any comparison.'),
             step('cleaned.append(char.lower())', plan=1, tone='good', title=lambda s: f'Keep "{s.char.lower()}"',
                  calc=lambda s: f'kept so far: {"".join(s.cleaned)}',
                  say='Store the lowercase letter. Case does not change whether a word is a palindrome.'),
             step('return cleaned == cleaned[::-1]', before=True, plan=2, expand=lambda s: range(len(s.cleaned) // 2),
                  tone=lambda s: 'good' if s.cleaned[s._sub] == s.cleaned[len(s.cleaned) - 1 - s._sub] else 'bad',
                  title=lambda s: f'Pair {s._sub + 1}: "{s.cleaned[s._sub]}" with "{s.cleaned[len(s.cleaned) - 1 - s._sub]}"',
                  calc=lambda s: f'positions {s._sub} and {len(s.cleaned) - 1 - s._sub}',
                  say='Mirror-image letters must match. Any mismatch would make the answer False, so every pair is checked.')],
      facts=lambda s: [('letters kept', len(s.cleaned or []), 'info')],
      outro=lambda s: f'The letters read the same both ways, so the answer is {s._result}. The cleaned list cost extra space, and the reverse was made in full.')

def view(s):
    ended = s._phase == 'end'
    l, r = (None, None) if ended or s.left is None else (s.left, s.right)
    marks = {j: 'dim' for j in range(len(s.s)) if l is not None and (j < l or j > r)}
    if l is not None and s._branch is False and s.s[l].isalnum() and s.s[r].isalnum() and s.s[l].lower() == s.s[r].lower():
        marks.update({l: 'good', r: 'good'})
    return [array('sentence', list(s.s), ptr=[('L', l, 'good'), ('R', r, 'active')], mark=marks)]
skip_left = lambda s: not s.s[s.left - 1].isalnum()
skip_right = lambda s: not s.s[s.right + 1].isalnum()
scene(125, 'fast', view=view, start='while left < right',
      plan=['Skip anything that is not a letter or digit', 'Compare the two outer letters', 'They match: move both ends inward'],
      intro='Read from both ends at once, ignoring anything that is not a letter or digit. One mismatched pair settles the answer as False, so no cleaned copy is needed.',
      steps=[step('left += 1', plan=0, tone='move', where=skip_left, title=lambda s: f'Skip {ch(s.s[s.left - 1])} on the left',
                  say='It cannot be part of the palindrome, so only the left end moves.'),
             step('right -= 1', plan=0, tone='move', where=skip_right, title=lambda s: f'Skip {ch(s.s[s.right + 1])} on the right',
                  say='It cannot be part of the palindrome, so only the right end moves.'),
             step('elif s[left].lower() != s[right].lower()', plan=1, tone='good', where=lambda s: not s._branch,
                  title=lambda s: f'"{s.s[s.left]}" and "{s.s[s.right]}" match', calc=lambda s: f'"{s.s[s.left].lower()}" = "{s.s[s.right].lower()}" ignoring case',
                  say='A palindrome needs its outer letters to agree. These do, so the question moves to what lies between them.'),
             step('right -= 1', plan=2, tone='move', where=lambda s: not skip_right(s), title='Move both ends inward',
                  say='This pair is settled and never looked at again.')],
      outro=lambda s: f'The ends met with every outer pair matching, so the answer is {s._result}. Each end only moved inward, so each character was looked at once.')

# ---------------------------------------------------------------- 121 Best Time to Buy and Sell Stock
def best121(p): return max(((i, j) for i in range(len(p)) for j in range(i + 1, len(p))), key=lambda q: p[q[1]] - p[q[0]])
def view(s):
    if s._phase == 'end':
        i, j = best121(s.prices)
        return [bars('Price on each day', s.prices, ptr=[('buy', i, 'good'), ('sell', j, 'good')], mark={i: 'good', j: 'good'})]
    return [bars('Price on each day', s.prices, ptr=[('buy', s.buy, 'info'), ('sell', s.sell, 'active')])]
beats_best = lambda s: s.profit > (s._prev.max_profit or 0)
gain121 = lambda v: f'profit {v}' if v >= 0 else f'loses {-v}'
scene(121, 'brute', view=view, start='for buy',
      plan=['Pick a day to buy', 'Measure selling on every later day', 'Keep the best profit'],
      intro='You may buy on one day and sell on a later day. The direct way: try every buy day with every later sell day, and keep the best profit.',
      steps=[step('max_profit = max(max_profit, profit)', plan=lambda s: 2 if beats_best(s) else 1, tone=lambda s: 'good' if beats_best(s) else 'info',
                  title=lambda s: f'Buy at {s.prices[s.buy]}, sell at {s.prices[s.sell]}: {gain121(s.profit)}',
                  calc=lambda s: f'{fmt(s.prices[s.sell])} − {fmt(s.prices[s.buy])} = {fmt(s.profit)}',
                  say=lambda s: f'{fmt(s.profit)} beats the best so far, so it becomes the new best.' if beats_best(s) else f'{fmt(s.profit)} does not beat {fmt(s.max_profit)}. The best stays.')],
      facts=lambda s: [('best so far', s.max_profit, 'good')],
      outro=lambda s: f'The best profit is {s._result}. Every buy-and-sell pair was measured, even from buy days that were obviously too expensive.')

def view(s):
    p = s.prices
    if s._phase == 'end':
        i, j = best121(p)
        return [bars('Price on each day', p, ptr=[('buy', i, 'good'), ('sell', j, 'good')], mark={i: 'good', j: 'good'})]
    cheap = p.index(s.min_price) if s.min_price is not None else None
    return [bars('Price on each day', p, ptr=[('cheapest', cheap, 'info'), ('today', s.index, 'active')])]
scene(121, 'fast', view=view, start='for index',
      plan=['Track the cheapest price seen so far', 'Sell today: measure the profit', 'New low today? Remember it'],
      intro='Only one pass is needed. For any selling day, the best buy is the cheapest day before it, so carry that cheapest price forward as you go.',
      steps=[step('max_profit = max(max_profit, profit)', plan=1, tone=lambda s: 'good' if beats_best(s) else 'info',
                  title=lambda s: f'Sell today at {s.price}: {gain121(s.profit)}',
                  calc=lambda s: f'{fmt(s.price)} − {fmt(s.min_price)} = {fmt(s.profit)}',
                  say=lambda s: 'On the first day there is nothing earlier to buy from, so nothing can be earned yet.' if s.index == 0 else f'Buying at the cheapest price so far ({fmt(s.min_price)}) and selling today gives {fmt(s.profit)}, the new best.' if beats_best(s) else f'Even the cheapest earlier price gives only {fmt(s.profit)}, which does not beat {fmt(s.max_profit)}.'),
             step('min_price = min(min_price, price)', plan=2, tone='move', where=lambda s: s.price < s._prev.min_price,
                  title=lambda s: f'New low: {fmt(s.min_price)}',
                  say=lambda s: 'Cheaper than every earlier day, so later sales are measured from here.')],
      facts=lambda s: [('cheapest so far', s.min_price, 'info'), ('best so far', s.max_profit, 'good')],
      outro=lambda s: f'The best profit is {s._result}. Each day was seen once, and the cheapest price was carried forward instead of searched again.')

# ---------------------------------------------------------------- 49 Group Anagrams
def sig(k): return ''.join(chr(97 + i) * c for i, c in enumerate(k) if c)
def view(s):
    gs = s.groups or []
    rows = [[str(k + 1), ', '.join(g)] for k, g in enumerate(gs)]
    marks = {k: 'good' for k, g in enumerate(gs) if s._phase == 'end' or s.word in g}
    # The group being compared with this word: the same word's earlier frame had it as current group.
    cmp = s.group if s.group and s._prev is not None and s._prev.word == s.word and s.word not in s.group else None
    if cmp:
        marks.update({k: 'info' for k, g in enumerate(gs) if g and g[0] == cmp[0] and k not in marks})
    live = s.index is not None and s._phase != 'end'
    return [array('words', s.strs, ptr=[('now', s.index, 'active')] if live else [],
                  mark={j: 'done' for j in range(s.index)} if live else {}),
            table('Groups so far', ['group', 'words'], rows, mark=marks)]
scene(49, 'brute', view=view, start='groups = []', condense=(12, 4),
      plan=['Sort the letters to get a signature', 'Compare with each existing group', 'No match: start a new group'],
      intro='Words in one group are anagrams, so they share the same sorted letters. Each word is compared with the first word of each group until its signature matches.',
      steps=[step('key = sorted(word)', plan=0, tone='info', title=lambda s: f'Signature of "{s.word}": "{"".join(s.key)}"',
                  say='Sorting the letters gives a signature. Anagrams share it, so it decides which group a word belongs to.'),
             step('if sorted(group[0]) == key', plan=1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Matches group of "{s.group[0]}"' if s._branch else f'Not the group of "{s.group[0]}"',
                  calc=lambda s: f'"{"".join(sorted(s.group[0]))}" vs "{"".join(s.key)}"',
                  say=lambda s: 'The same letters, so this word joins the group.' if s._branch else 'Different letters. Try the next group, or start a new one if none match.'),
             step('group.append(word)', plan=1, tone='good', title=lambda s: f'"{s.word}" joins that group',
                  say='Same signature as the group, so it is an anagram of the words already there. Stop checking other groups.'),
             step('groups.append([word])', plan=2, tone='good', title=lambda s: f'"{s.word}" starts a new group',
                  say='No group has the same letters, so this word begins a new group for later anagrams to join.')],
      facts=lambda s: [('groups so far', len(s.groups or []), 'info')],
      outro=lambda s: f'{len(s._result)} groups. Each word was compared with the first word of every group, so the work grows with words × groups.')

def view(s):
    ended = s._phase == 'end'
    live = s.index is not None and not ended
    cur = tuple(s.counts) if s.counts is not None and live else None
    done = len(s.strs) if ended else (s.index or 0)
    return [array('words', s.strs, ptr=[('now', s.index, 'active')] if live else [], mark={j: 'done' for j in range(done)}),
            mapping('Groups by signature', s.groups, key=sig, value=lambda w: ', '.join(w), mark={cur: 'info'} if cur else {}, side=False)]
scene(49, 'fast', view=view, start='groups = {}',
      plan=['Count the letters of each word', 'Use the counts as the group key', 'Add the word to its key\'s list'],
      intro='Anagrams use each letter the same number of times. So the letter counts can be the group key, and each word goes straight into its group.',
      steps=[step('key = tuple(counts)', plan=1, tone='info', title=lambda s: f'"{s.word}" has the signature "{sig(s.key)}"',
                  calc=lambda s: ', '.join(f'{chr(97 + i)} × {c}' for i, c in enumerate(s.counts) if c),
                  say='Two anagrams end with exactly the same counts, so the counts are a reliable key. No word-to-word comparison is needed.'),
             step('groups.setdefault(key, []).append(word)', plan=2,
                  tone=lambda s: 'info' if s.key in (s._prev.groups or {}) else 'good',
                  title=lambda s: f'"{s.word}" joins the "{sig(s.key)}" group' if s.key in (s._prev.groups or {}) else f'New group for "{sig(s.key)}"',
                  say=lambda s: 'A word with these counts is already stored, so this one is added to the same list.' if s.key in (s._prev.groups or {}) else 'No word with these counts has appeared yet, so this key gets its own list.')],
      facts=lambda s: [('groups so far', len(s.groups or {}), 'info')],
      outro=lambda s: f'{len(s._result)} groups from one pass. Each word cost one count of its letters and one dictionary step, not a comparison with every other word.')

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
scene(238, 'brute', view=view, start='answer = []', condense=(12, 4),
      plan=['Pick one position to leave out', 'Multiply in every other value', 'Store the product for this position'],
      intro='For each position, multiply every other value together. This is simple and correct, but the same multiplications are repeated for each position.',
      steps=[step('product *= nums[other]', plan=1, tone='info', title=lambda s: f'Position {s.index}: multiply in {fmt(s.nums[s.other])}',
                  calc=lambda s: ' × '.join(['1'] + [fmt(s.nums[k]) for k in range(s.other + 1) if k != s.index]) + f' = {fmt(s.product)}',
                  say='Every value except this position is included, so the running product covers everything seen so far.'),
             step('answer.append(product)', plan=2, tone='good', title=lambda s: f'Position {s.index} gets {fmt(s.product)}',
                  say='All other values are in this product, so it is the answer for this position.')],
      facts=lambda s: [('product so far', s.product, 'info')] if s._phase != 'end' else [],
      outro=lambda s: f'The answer is {fmt(s._result)}. Each position multiplied its neighbours again, so the work grows with n × n.')

def view(s):
    i, ended = s.index, s._phase == 'end'
    ptr = [('now', i, 'active')] if i is not None and not ended else []
    done = {k: 'done' for k in range(len(s.nums))} if ended else {}
    return [array('nums', s.nums, ptr=ptr),
            array('answer', s.answer, ptr=ptr, mark=done)]
scene(238, 'fast', view=view, start='answer = [1] * len(nums)',
      plan=['Left pass: store the product of everything before each position', 'Right pass: multiply in the product of everything after', 'Each position is left × right'],
      intro='Dividing the total product by each value fails when a value is zero. Instead, build the answer in two passes: first the product on the left, then the product on the right.',
      steps=[step('answer[index] = prefix', plan=0, tone='move', title=lambda s: f'Position {s.index}: store the left product',
                  calc=lambda s: f'{" × ".join(["1"] + [fmt(x) for x in s.nums[:s.index]])} = {fmt(s.answer[s.index])}' if s.index else 'nothing on the left → 1',
                  say='The running left product holds every value before this position. Copy it in before this value is multiplied in.'),
             step('prefix *= nums[index]', plan=0, tone='info', title=lambda s: f'Multiply {fmt(s.nums[s.index])} into the left product',
                  calc=lambda s: f'left product → {fmt(s.prefix)}',
                  say='The next position will see this value on its left.'),
             step('answer[index] *= suffix', plan=2, tone='good', title=lambda s: f'Position {s.index}: left × right',
                  calc=lambda s: f'{fmt(prod(s.nums[:s.index]))} × {fmt(s.suffix)} = {fmt(s.answer[s.index])}',
                  say='The right product covers everything after this position, so this position now holds the product of all other values.'),
             step('suffix *= nums[index]', plan=1, tone='info', title=lambda s: f'Right product now includes {fmt(s.nums[s.index])}',
                  calc=lambda s: f'right product → {fmt(s.suffix)}',
                  say='Positions to the left will see this value on their right.')],
      facts=lambda s: [('left product', s.prefix if s.suffix is None else None, 'info'), ('right product', s.suffix, 'alt')] if s._phase != 'end' else [],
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
    return [array('nums', nums, ptr=[('start', nums.index(s.number), 'active')] if live else [], mark=mark, index=False),
            chips('Run built so far', run, empty='no run yet')]
scene(128, 'brute', view=view, start='for index',
      plan=['Start a run at each number', 'Search the list for the next value up', 'Keep the longest run'],
      intro='A run is a set of values like 1, 2, 3 in any order in the list. The direct way: from every number, keep searching the whole list for the next value.',
      steps=[step('length += 1', plan=1, tone='info', where=lambda s: s.current + 1 in s.nums, title=lambda s: f'Found {s.current}: run from {s.number} grows', calc=lambda s: f'length {s.length}',
                  say=lambda s: f'Scanning the list turned up {s.current}. Now search for {s.current + 1}.'),
             step('max_length = max', plan=2, tone=lambda s: 'good' if s.length > (s._prev.max_length or 0) else 'bad',
                  title=lambda s: f'Run from {s.number} ends at length {s.length}', calc=lambda s: f'{s.current + 1} is not in the list',
                  say=lambda s: 'This is the longest run so far.' if s.length > (s._prev.max_length or 0) else
                      (f'{s.number - 1} is in the list, so this run was only the tail of a longer one. That work is repeated.' if s.number - 1 in s.nums else f'It does not beat the best of {s.max_length}.'))],
      facts=lambda s: [('looking for', s.current + 1 if s._phase == 'step' else None, 'info'), ('best so far', s.max_length or 0, 'good')],
      outro=lambda s: f'The longest run has {s._result} values. Every step searched the whole list, and runs were re-walked from their middles.')
def view(s):
    nums = list(s._init.nums); live = s._phase == 'step' and s.number is not None
    asking = live and s._branch is not None
    run = ([s.number] if s._branch else []) if asking else run128(s)
    mark = {nums.index(x): 'good' if s._phase == 'end' else 'info' for x in run}
    if live:
        mark[nums.index(s.number)] = 'active'
        if asking and s.number - 1 in nums: mark[nums.index(s.number - 1)] = 'alt'
    return [array('The numbers, stored as a set for instant lookup', nums, ptr=[('now', nums.index(s.number), 'active')] if live else [], mark=mark, index=False),
            chips('Run built so far', run, empty='no run yet')]
scene(128, 'fast', view=view, start='for number',
      plan=['Put every number in a set', 'Only start where the value below is missing', 'Walk upward, one lookup per value', 'Keep the longest run'],
      intro='A set has no fixed order, so it may be visited in any order. Each run has one smallest value, whose value minus 1 is absent. Count only from there.',
      steps=[step('if number - 1 not in numbers', plan=1, tone=lambda s: 'info' if s._branch else 'bad',
                  title=lambda s: f'{s.number} starts a run' if s._branch else f'Skip {s.number}: not a start',
                  calc=lambda s: f'{s.number - 1} is ' + ('missing' if s._branch else 'in the set'),
                  say=lambda s: ('Nothing sits just below it, so this is the smallest value of its run. ' + ('Count upward from here.' if s.number + 1 in s.numbers else f'{s.number + 1} is missing too, so the run is just 1 long.')) if s._branch else
                      f'{s.number} belongs to a run that starts lower, and it is counted from there.'),
             step('length += 1', plan=2, tone='info', where=lambda s: s.current + 1 in s.numbers, title=lambda s: f'{s.current} is there: length {s.length}',
                  say=lambda s: 'One set lookup, no scanning.'),
             step('max_length = max', plan=3, tone=lambda s: 'good' if s.length > (s._prev.max_length or 0) else 'bad', where=lambda s: s.length > 1 or s.length > (s._prev.max_length or 0),
                  title=lambda s: f'Run from {s.number} has length {s.length}', calc=lambda s: f'{s.current + 1} is missing',
                  say=lambda s: 'The run stops here and is the longest so far.' if s.length > (s._prev.max_length or 0) else f'It does not beat the best of {s.max_length}.')],
      facts=lambda s: [('best so far', s.max_length or 0, 'good')],
      outro=lambda s: f'Length {s._result}. Each value was walked inside exactly one run, so the total work grows with n, not n × n.')

# ---------------------------------------------------------------- 560 Subarray Sum Equals K
def view(s):
    live = s._phase == 'step' and s.has('left', 'right')
    hit = live and s.current_sum == s.k
    return [array('nums', s.nums, window=(s.left, s.right, 'good' if hit else 'info') if live else None,
                  ptr=[('start', s.left, 'info'), ('end', s.right, 'good' if hit else 'active')] if live else [])]
piece560 = lambda s: ' + '.join(fmt(x) if x >= 0 else f'({fmt(x)})' for x in s.nums[s.left:s.right + 1])
scene(560, 'brute', view=view, start='for left',
      plan=['Fix where the subarray starts', 'Extend it, adding one value', 'Count it if the sum equals k'],
      intro=lambda s: f'Count the unbroken stretches whose sum is {s.k}. The direct way: add up every stretch. Negative values mean a sum can rise and fall, so never stop early.',
      steps=[step('if current_sum == k', plan=1, tone='info', where=lambda s: not s._branch, title=lambda s: f'Sum is {fmt(s.current_sum)}, not {s.k}',
                  calc=lambda s: f'{piece560(s)} = {fmt(s.current_sum)}' if s.right > s.left else f'only {fmt(s.current_sum)} so far',
                  say=lambda s: ('Keep extending: a later positive value could still raise the sum to k.' if s.current_sum < s.k else 'Keep extending: a later negative value could still lower the sum to k.') if s.right < len(s.nums) - 1 else 'The array ends here, so move the start forward.'),
             step('total += 1', plan=2, tone='good', title=lambda s: f'Found one: {s.total} so far', calc=lambda s: f'{piece560(s)} = {s.k}' if s.right > s.left else f'the single value {s.k}',
                  say=lambda s: 'This stretch counts. Longer ones from the same start may count too.' if s.right < len(s.nums) - 1 else 'This stretch counts.')],
      facts=lambda s: [('k', s.k, 'alt'), ('running sum', s.current_sum if s._phase == 'step' else None, 'info'), ('found', s.total or 0, 'good')],
      outro=lambda s: f'{s._result} stretches add up to {s.k}. Every start and end pair was summed, so the work grows with n × n.')
def pre560(s): return [sum(s.nums[:i]) for i in range(len(s.nums) + 1)]
def view(s):
    live = s._phase == 'step' and s.index is not None
    pre = pre560(s); i = s.index
    done = i + 1 if live else len(s.nums) if s._phase == 'end' else 0
    j = None
    if live:
        js = [x for x in range(i + 1) if pre[x] == s.required_sum]
        j = js[-1] if js else None
    shown = [pre[x] if x <= done else None for x in range(len(pre))]
    marks = {} if not live else {i + 1: 'active', **({j: 'alt'} if j is not None else {})}
    return [array('nums', s.nums, window=(j, i, 'good') if j is not None else None, ptr=[('now', i, 'active')] if live else []),
            array('Running sum (first box: before anything)', shown, mark=marks, index=False),
            mapping('Earlier sums → how often', s.prefix_counts, mark={s.required_sum: 'alt'} if live and j is not None else {})]
new560 = lambda s: s.total - (s._prev.total or 0)
scene(560, 'fast', view=view, start='for index',
      plan=['Extend the running sum', 'Ask how often sum minus k appeared before', 'Remember the running sum'],
      intro=lambda s: f'A stretch ending here sums to {s.k} exactly when an earlier running sum equals the current one minus {s.k}. Before starting, the sum 0 has been seen once.',
      steps=[step('total += prefix_counts.get', plan=1, tone=lambda s: 'good' if new560(s) else 'info',
                  title=lambda s: f'Need {fmt(s.required_sum)}: ' + (f'seen, total {s.total}' if new560(s) else 'never seen'),
                  calc=lambda s: f'{fmt(s.prefix_sum)} − {s.k} = {fmt(s.required_sum)}',
                  say=lambda s: f'Cutting off the part that summed to {fmt(s.required_sum)} leaves a stretch summing to {s.k}: the shaded one.' if new560(s) else f'No earlier cut leaves exactly {s.k}, so no stretch ending here counts.'),
             step('prefix_counts[prefix_sum] =', plan=2, tone='move', title=lambda s: f'Remember the sum {fmt(s.prefix_sum)}',
                  say=lambda s: f'It has now appeared {s.prefix_counts[s.prefix_sum]} times. Each one is a separate place to cut later.' if s.prefix_counts[s.prefix_sum] > 1 else 'A later position may need exactly this sum as its cut.')],
      facts=lambda s: [('k', s.k, 'alt'), ('running sum', s.prefix_sum if s._phase != 'end' else None, 'active'), ('found', s.total or 0, 'good')],
      outro=lambda s: f'{s._result} stretches, found in one pass. The map answers "how many earlier cuts work" instantly, even with negative values.')

# ---------------------------------------------------------------- 15 3Sum
trip15 = lambda items: ['(' + ', '.join(fmt(x) for x in t) + ')' for t in items]
def view(s):
    live = s._phase == 'step' and s.has('first', 'left', 'right')
    zero = live and s.nums[s.first] + s.nums[s.left] + s.nums[s.right] == 0
    return [array('nums', s.nums, ptr=[('a', s.first, 'alt'), ('b', s.left, 'good' if zero else 'info'), ('c', s.right, 'good' if zero else 'active')] if live else [],
                  mark={i: 'good' for i in (s.first, s.left, s.right)} if zero else {}),
            chips('Triplets found', trip15(sorted(s._result and [tuple(x) for x in s._result] or [])) if s._phase == 'end' else trip15(sorted(s.triplets or [])))]
sum15 = lambda s: ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in (s.nums[s.first], s.nums[s.left], s.nums[s.right]))
fresh15 = lambda s: len(s.triplets) > len(s._prev.triplets or [])
scene(15, 'brute', view=view, start='for first', condense=(18, 4),
      plan=['Choose any three positions', 'Check whether they add to zero', 'Store sorted values so repeats merge'],
      intro='Find every different set of three values that adds to zero. The direct way: test every choice of three positions, and let a set throw away repeats.',
      steps=[step('if nums[first] + nums[left] + nums[right] == 0', plan=1, tone='bad', where=lambda s: not s._branch, title='Not zero',
                  calc=lambda s: f'{sum15(s)} = {fmt(s.nums[s.first] + s.nums[s.left] + s.nums[s.right])}',
                  say=lambda s: 'These three are rejected. Move the last position along.' if s.right < len(s.nums) - 1 else 'These three are rejected, and no last position remains, so an earlier position moves.' if s.first < len(s.nums) - 3 else 'These three are rejected. That was the final choice of positions.'),
             step('triplets.add', plan=2, tone=lambda s: 'good' if fresh15(s) else 'bad', title=lambda s: 'A new triplet' if fresh15(s) else 'Zero, but already stored',
                  calc=lambda s: f'{sum15(s)} = 0', say=lambda s: 'Store its values in sorted order, so the same three values always look identical.' if fresh15(s) else 'Different positions, same values. The set keeps only one copy.')],
      facts=lambda s: [('found', len(s.triplets or []), 'good')],
      outro=lambda s: f'{len(s._result)} distinct triplets. Testing every group of three grows with n × n × n.')
def view(s):
    live = s._phase == 'step' and s.first is not None
    two = live and s.left is not None and not (s.first > 0 and s.nums[s.first] == s.nums[s.first - 1])
    zero = two and s.total == 0
    skip = live and not two
    ptr = [('a', s.first, 'bad' if skip else 'alt')] if live else []
    if two: ptr += [('L', s.left, 'good' if zero else 'info'), ('R', s.right, 'good' if zero else 'active')]
    mark = {i: 'dim' for i in range(s.first)} if live else {}
    return [array('nums', s.nums, ptr=ptr, mark=mark),
            chips('Triplets found', trip15(s.triplets or []))]
def got15(s):
    return s.triplets[-1]
def sumv15(t): return ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in t)
scene(15, 'fast', view=view, start='nums = sorted(nums)',
      plan=['Sort the values', 'Fix the smallest value of the triplet', 'Move L up if too small, R down if too big', 'Skip values that would repeat a triplet'],
      intro='Three values must add to zero. Fix one, then the other two must add to its negative. If the values are sorted, two pointers can find those pairs.',
      steps=[step('nums = sorted(nums)', plan=0, tone='move', title='Sort the values', say='Now moving L right makes the sum larger, and moving R left makes it smaller. Equal values also sit together.'),
             step('if first > 0 and nums[first] == nums[first - 1]', plan=3, tone='bad', where=lambda s: s._branch, title=lambda s: f'Skip the second {fmt(s.nums[s.first])}',
                  say=lambda s: f'Every triplet starting with {fmt(s.nums[s.first])} was already found using the earlier copy.'),
             step('total = nums[first]', plan=2, tone='info', where=lambda s: s.total != 0, title=lambda s: 'Too small: move L right' if s.total < 0 else 'Too big: move R left',
                  calc=lambda s: f'{sum15(s)} = {fmt(s.total)}',
                  say=lambda s: f'This is another {fmt(s.nums[s.left])}, so the sum is the same as before. Rule it out too.' if s.total < 0 and s.left - 1 > s.first and s.nums[s.left] == s.nums[s.left - 1] else f'Even the largest remaining partner cannot rescue {fmt(s.nums[s.left])}, so it is ruled out.' if s.total < 0 else f'Even the smallest remaining partner is too big for {fmt(s.nums[s.right])}, so it is ruled out.'),
             step('triplets.append', plan=2, tone='good', title=lambda s: 'The sum is zero: record it', calc=lambda s: f'{sumv15(got15(s))} = 0',
                  say='Both L and R now move: with the same a, keeping either value would only allow the same triplet again.')],
      facts=lambda s: [('a', s.nums[s.first] if s._phase == 'step' and s.first is not None else None, 'alt'), ('found', len(s.triplets or []), 'good')],
      outro=lambda s: f'{len(s._result)} triplets. For each a, the two pointers cross the rest once, so the work grows with n × n instead of n × n × n.')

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
scene(3, 'brute', view=view, start='for left',
      plan=['Fix where the substring starts', 'Add letters while they are new', 'A repeat ends this start', 'Keep the longest length'],
      intro='Find the longest unbroken piece with no repeated letter. The direct way: from every start, keep adding letters until one repeats.',
      steps=[step('if s[right] in seen', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'"{s.s[s.right]}" repeats: stop this start',
                  say='Any longer piece from this start would contain both copies, so start again one position later.'),
             step('max_length = max', plan=1, tone=lambda s: 'good' if s.max_length > (s._prev.max_length or 0) else 'info',
                  title=lambda s: f'"{s.s[s.left:s.right + 1]}" has no repeat', calc=lambda s: f'length {s.right - s.left + 1}',
                  say=lambda s: 'A new longest length.' if s.max_length > (s._prev.max_length or 0) else f'Valid, but not longer than {s.max_length}.')],
      facts=lambda s: [('best so far', s.max_length or 0, 'good')],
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
scene(3, 'fast', view=view, start='for right',
      plan=['Take the next letter', 'Seen inside the window? Jump the start past it', 'Record the window length'],
      intro='Keep one window with no repeats. When a repeat arrives, the start can jump straight past the earlier copy. A map of last positions says where that is.',
      steps=[step('left = max', plan=1, tone=lambda s: 'bad' if moved3(s) else 'info',
                  title=lambda s: f'"{s.char}" repeats: start jumps to {s.left}' if moved3(s) else f'Old "{s.char}" is already outside',
                  calc=lambda s: f'larger of {s._prev.left} and {s.last_seen[s.char]} + 1 = {s.left}',
                  say=lambda s: f'Everything up to the earlier "{s.char}" is dropped in one jump, with no rechecking.' if moved3(s) else
                      f'That "{s.char}" is left of the window, so it causes no repeat. The start must never move backwards.'),
             step('max_length = max', plan=2, tone=lambda s: 'good' if s.max_length > (s._prev.max_length or 0) else 'info',
                  title=lambda s: f'Window "{s.s[s.left:s.right + 1]}"', calc=lambda s: f'length {s.right - s.left + 1}',
                  say=lambda s: 'No letter repeats inside it, and it is the longest so far.' if s.max_length > (s._prev.max_length or 0) else f'No letter repeats inside it. The best stays {s.max_length}.')],
      facts=lambda s: [('best so far', s.max_length or 0, 'good')],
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
scene(209, 'brute', view=view, start='for left',
      plan=['Fix where the window starts', 'Add values until the sum reaches the target', 'Keep the shortest length'],
      intro=lambda s: f'Find the shortest unbroken stretch with a sum of at least {s.target}. All values are positive. Try every start and extend until the sum is enough.',
      steps=[step('current_sum += nums[right]', plan=1, tone='info', where=lambda s: s.current_sum < s.target, title=lambda s: f'Sum {s.current_sum}: not enough yet',
                  calc=lambda s: f'{s.current_sum} < {s.target}', say=lambda s: 'Add the next value.' if s.right < len(s.nums) - 1 else 'No values are left, so this start never reaches the target.'),
             step('min_length = min', plan=2, tone='good', title=lambda s: f'Sum {s.current_sum} reaches it: length {s.right - s.left + 1}',
                  calc=lambda s: f'{s.current_sum} ≥ {s.target}', say=lambda s: 'Extending further would only make it longer, so move to the next start.')],
      facts=lambda s: [('target', s.target, 'alt'), ('shortest', shown209(s), 'good')],
      outro=lambda s: f'The shortest length is {s._result}. Each start added up values the previous start had already summed.')
def view(s):
    live = s._phase == 'step' and s.has('left', 'right') and s.left <= s.right
    hit = live and s.current_sum >= s.target
    return [array('nums', s.nums, window=(s.left, s.right, 'good' if hit else 'info') if live else (*win209(s), 'good') if s._phase == 'end' else None,
                  ptr=[('start', s.left, 'info'), ('end', s.right, 'good' if hit else 'active')] if live else [],
                  mark={i: 'dim' for i in range(s.left or 0)} if s._phase == 'step' else {})]
scene(209, 'fast', view=view, start='for right',
      plan=['Grow the window to the right', 'Sum is enough? Record the length', 'Shrink from the left while still enough'],
      intro=lambda s: f'Keep one window. Values are positive, so growing raises the sum and shrinking lowers it. Grow until it reaches {s.target}, then shrink to find a shorter one.',
      steps=[step('current_sum += number', plan=0, tone=lambda s: 'good' if s.current_sum >= s.target else 'info', title=lambda s: f'Take in {s.number}: sum {s.current_sum}',
                  calc=lambda s: f'{s.current_sum} ' + ('≥' if s.current_sum >= s.target else '<') + f' {s.target}',
                  say=lambda s: 'Enough. Now see how much can be removed from the left.' if s.current_sum >= s.target else 'Not enough yet, so keep growing.'),
             step('left += 1', plan=2, tone='move', title=lambda s: f'Length {s.right - s.left + 2} works; drop {s.nums[s.left - 1]}',
                  calc=lambda s: f'{s.current_sum + s.nums[s.left - 1]} − {s.nums[s.left - 1]} = {s.current_sum}',
                  say=lambda s: f'The sum is still at least {s.target}, so drop again.' if s.current_sum >= s.target else f'Now too small. The dropped start is finished: its shortest window was just recorded. Keep growing.')],
      facts=lambda s: [('target', s.target, 'alt'), ('sum', s.current_sum if s._phase == 'step' else None, 'info'), ('shortest', shown209(s), 'good')],
      outro=lambda s: f'The shortest length is {s._result}. Each value entered the window once and left it at most once.')

# ---------------------------------------------------------------- 53 Maximum Subarray
example(53, {'nums': [-2, 3, -1, 4, -7, 2]}, 6)
def best53(nums):
    return max(((i, j) for i in range(len(nums)) for j in range(i, len(nums))), key=lambda q: sum(nums[q[0]:q[1] + 1]))
def add53(vals): return ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in vals)
def view(s):
    live = s._phase == 'step' and s.has('left', 'right')
    w = (s.left, s.right, 'info') if live else (*best53(s.nums), 'good') if s._phase == 'end' else None
    return [array('nums', s.nums, window=w, ptr=[('start', s.left, 'info'), ('end', s.right, 'active')] if live else [])]
up53 = lambda s: s._prev.max_sum is not None and s.max_sum > s._prev.max_sum
scene(53, 'brute', view=view, start='for left',
      plan=['Fix where the stretch starts', 'Extend it, adding one value', 'Keep the largest sum seen'],
      intro='Find the unbroken stretch with the largest sum. The direct way: add up every stretch from every start. The best starts as the first value alone.',
      steps=[step('max_sum = max(max_sum', plan=lambda s: 2 if up53(s) else 1, tone=lambda s: 'good' if up53(s) else 'info',
                  title=lambda s: f'Sum {fmt(s.current_sum)}: ' + ('new best' if up53(s) else f'best stays {fmt(s.max_sum)}'),
                  calc=lambda s: f'{add53(s.nums[s.left:s.right + 1])} = {fmt(s.current_sum)}' if s.right > s.left else f'just {fmt(s.current_sum)}',
                  say=lambda s: ('The largest total seen so far.' if up53(s) else 'Not an improvement.') + (' A later value could still raise this stretch.' if s.right < len(s.nums) - 1 else ' The array ends, so move the start forward.'))],
      facts=lambda s: [('best sum', s.max_sum, 'good')],
      outro=lambda s: f'The largest sum is {s._result}. Every start and end pair was summed, so the work grows with n × n.')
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
      intro='For each position ask: what is the best stretch that ends here? Either it extends the best stretch ending just before, or it starts fresh. Only one number needs carrying.',
      steps=[step('current_sum = max', plan=1, tone=lambda s: 'bad' if restart53(s) else 'info',
                  title=lambda s: f'Restart at {fmt(s.number)}' if restart53(s) else f'Extend with {fmt(s.number)}',
                  calc=lambda s: f'larger of {fmt(s.number)} and {add53([s._prev.current_sum, s.number])} is {fmt(s.current_sum)}',
                  say=lambda s: f'The carried sum {fmt(s._prev.current_sum)} is negative and would only drag this value down. Drop everything before.' if restart53(s) else
                      f'The carried sum {fmt(s._prev.current_sum)} is not negative, so keeping it helps.' if s._prev.current_sum >= 0 else
                      f'The carried sum {fmt(s._prev.current_sum)} is negative.'),
             step('max_sum = max(max_sum', plan=2, tone='good', where=up53, title=lambda s: f'New best: {fmt(s.max_sum)}',
                  say=lambda s: 'The stretch ending here beats every earlier one.')],
      facts=lambda s: [('sum ending here', s.current_sum if s._phase != 'end' else None, 'info'), ('best sum', s.max_sum, 'good')],
      outro=lambda s: f'The largest sum is {s._result}, found in one pass: each value was either added to the run or started a new one.')

# ---------------------------------------------------------------- 48 Rotate Image
def view(s):
    n = len(s.matrix)
    live = s._phase == 'step' and s.has('row', 'col')
    src = (s.row, s.col) if live else None
    dst = (s.col, n - 1 - s.row) if live else None
    done = {} if s.row is None else {(c, n - 1 - r): 'done' for r in range(n) for c in range(n) if (r, c) <= (s.row or 0, s.col or 0)} if live else {}
    if s._phase == 'end': done = {(r, c): 'good' for r in range(n) for c in range(n)}
    return [grid('Saved copy of the start', s.original or [[None] * n for _ in range(n)], mark={src: 'active'} if live else {}),
            grid('The matrix being rewritten', s.matrix, mark={**done, **({dst: 'active'} if live else {})})]
scene(48, 'brute', view=view, start='n = len',
      plan=['Save a copy of the matrix', 'Send each value to its rotated cell', 'Row r becomes column n − 1 − r'],
      intro='Turn the square a quarter turn clockwise, changing the matrix itself. Writing straight into it would destroy values not yet moved, so the direct way reads from a copy.',
      steps=[step('original = [', plan=0, tone='move', title='Copy the whole matrix', say='Every value can now be read safely from the copy, at the cost of a second n × n grid.'),
             step('matrix[col][n - 1 - row]', plan=2, tone='info', title=lambda s: f'Move {s.original[s.row][s.col]} to its new place',
                  calc=lambda s: f'row {s.row}, column {s.col} → row {s.col}, column {len(s.matrix) - 1 - s.row}',
                  say=lambda s: f'The old row {s.row} is being written down column {len(s.matrix) - 1 - s.row}, top to bottom.')],
      outro='Every value sits a quarter turn clockwise from where it began. It was simple, but needed a full second copy.')
def view(s):
    n = len(s.matrix); live = s._phase == 'step'
    mark, arrows = {}, []
    if live and s.col is not None and s._kind48 != 'flip':
        a, b = (s.row, s.col), (s.col, s.row)
        mark = {a: 'active', b: 'alt'}; arrows = [(a, b, 'info'), (b, a, 'info')]
    if live: mark.update({(i, i): 'dim' for i in range(n) if (i, i) not in mark})
    if live and s._kind48 == 'flip': mark = {(s.row, c): 'active' for c in range(n)}
    if s._phase == 'end': mark = {(r, c): 'good' for r in range(n) for c in range(n)}
    return [grid('The matrix, changed in place', s.matrix, mark=mark, arrows=arrows)]
def flipping48(s):
    s.__dict__['_kind48'] = 'flip'
    return True
scene(48, 'fast', view=view, start='n = len',
      plan=['Swap across the main diagonal', 'Then reverse every row', 'Together that is a quarter turn'],
      intro='A quarter turn clockwise equals two simple moves: mirror across the diagonal from top left to bottom right, then mirror left to right. Both only swap pairs.',
      steps=[step('matrix[row][col], matrix[col][row]', plan=0, tone='move', title=lambda s: f'Swap {s.matrix[s.col][s.row]} and {s.matrix[s.row][s.col]}',
                  calc=lambda s: f'row {s.row}, column {s.col} ↔ row {s.col}, column {s.row}',
                  say='Cells on opposite sides of the diagonal trade places. Only cells above it are visited, so no pair is swapped back.'),
             step('matrix[row].reverse()', plan=1, tone='move', where=flipping48, title=lambda s: f'Reverse row {s.row}', calc=lambda s: f'{fmt(s._prev.matrix[s.row])} → {fmt(s.matrix[s.row])}',
                  say=lambda s: 'The ends of the row trade places. Columns are now in their rotated order.' if s.row == len(s.matrix) - 1 else 'The ends of the row trade places.')],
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
scene(5, 'brute', view=view, start='for left',
      plan=['Take every substring', 'Does it read the same reversed?', 'Keep it if it is longer'],
      intro='A palindrome reads the same in both directions. The direct way: cut out every substring, reverse it, and compare.',
      steps=[step('if candidate == candidate', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'"{s.candidate}" ' + ('is not a palindrome' if s.candidate != s.candidate[::-1] else 'is too short'),
                  calc=lambda s: f'reversed: "{s.candidate[::-1]}"',
                  say=lambda s: 'The two directions differ.' if s.candidate != s.candidate[::-1] else f'It is a palindrome, but not longer than "{s.best}".'),
             step('best = candidate', plan=2, tone='good', title=lambda s: f'"{s.best}" is the new longest', calc=lambda s: f'length {len(s.best)}',
                  say='It reads the same both ways and beats the previous record.')],
      facts=lambda s: [('best length', len(s.best or ''), 'good')],
      outro=lambda s: f'The answer is "{s._result}". Each substring was reversed from scratch, so the work grows with n × n × n.')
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
scene(5, 'fast', view=view, start='for center',
      plan=['Pick a middle: a letter or a gap', 'Widen while the two ends match', 'Keep the longest found'],
      intro='A palindrome mirrors around its middle. So stand on each middle, a single letter or the gap between two, and widen while the letters on both sides match.',
      steps=[step('while left >= 0 and right', plan=1, tone=lambda s: 'info' if s._branch else 'bad', where=lambda s: not (s._branch and s.left == s.right),
                  title=lambda s: f'"{s.s[s.left]}" and "{s.s[s.right]}" match' if s._branch else 'Stop widening',
                  calc=lambda s: f'middle: {middle5(s)}',
                  say=lambda s: f'So "{s.s[s.left:s.right + 1]}" is a palindrome. Try one step wider.' if s._branch else
                      'One side has run off the text, so this middle is finished.' if s.left < 0 or s.right >= len(s.s) else
                      f'"{s.s[s.left]}" differs from "{s.s[s.right]}". Anything wider would contain this mismatch too.'),
             step('best_start, best_length = left', plan=2, tone='good', title=lambda s: f'"{s.s[s.left:s.right + 1]}" is the new longest', calc=lambda s: f'length {s.best_length}',
                  say='Longer than every palindrome found so far, so remember where it starts.')],
      facts=lambda s: [('best length', s.best_length if s._phase != 'start' else None, 'good')],
      outro=lambda s: f'The answer is "{s._result}". There are about 2n middles and each widens at most n times: n × n work, with no copying.')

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
                               say=lambda s: 'First sighting of this value.' if s.counts[s.number] == 1 else 'Add one to its tally.')
scene(347, 'brute', view=view, start='for index',
      plan=['Count every value', 'Sort the values by their count', 'Take the first k'],
      intro=lambda s: f'Return the {s.k} values that appear most often. The direct way: count each value, sort them all by count, and take the front.',
      steps=[count_step(0),
             step('ranked = sorted', plan=1, tone='move', title='Sort all values by count', say='The most frequent value moves to the front. This orders every value, even those that cannot be in the answer.'),
             step('return ranked', before=True, plan=2, expand=lambda s: range(s.k), tone='good', title=lambda s: f'Take {s.ranked[s._sub]}',
                  say=lambda s: f'It is number {s._sub + 1} by count, so it belongs to the answer.')],
      facts=lambda s: [('k', s.k, 'alt')],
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
                  say='Its count is the address. Buckets further right hold more frequent values.'),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Take {s.number} from bucket {s.frequency}',
                  say=lambda s: f'Reading from the right, this is found next. Collected: {len(s.answer)} of {s.k}.')],
      facts=lambda s: [('k', s.k, 'alt'), ('collected', fmt(s.answer) if s.answer else None, 'good')],
      outro=lambda s: f'The answer is {fmt(s._result)}. Counting, filling and reading the buckets each grow with n: no sort at all.')

# ---------------------------------------------------------------- 380 Insert Delete GetRandom O(1)
example(380, {'operations': [['insert', 4], ['insert', 7], ['insert', 9], ['remove', 4], ['insert', 7], ['remove', 9], ['getRandom', None]]}, [True, True, True, True, False, True, 7])
def opname380(o): return 'getRandom' if o[0] == 'getRandom' else f'{o[0]} {o[1]}'
def calls380(s, current):
    res = list(s.results or [])
    return ops('Calls, with what each returned', [opname380(o) for o in s.operations], current=current,
               results=res + [None] * (len(s.operations) - len(res)))
def done380(s): return len(s.results or []) - 1 if s._phase == 'step' else None
def view(s):
    cur = done380(s)
    mark = {}
    if s._phase == 'step' and s.operation == 'insert' and s.value in (s.values or []): mark = {s.values.index(s.value): 'good' if s.results[-1] else 'bad'}
    if s._phase == 'step' and s.operation == 'getRandom': mark = {s.values.index(s.results[-1]): 'good'}
    if s._phase == 'step' and s.operation == 'remove' and s.results[-1]:
        gap = s._prev.values.index(s.value) if s._prev and s.value in (s._prev.values or []) else len(s.values)
        mark = {j: 'info' for j in range(gap, len(s.values))}
    return [calls380(s, cur), array('The stored values, in a plain list', s.values or [], mark=mark)]
def brute_say380(s):
    ok = s.results[-1]
    if s.operation == 'insert':
        return f'Searched the list, did not find {s.value}, and added it at the end.' if ok else f'The search found {s.value} already there, so nothing changes.'
    if s.operation == 'remove':
        if not ok: return f'{s.value} is not in the list.'
        last = s._prev.values[-1] == s.value
        return f'Found {s.value} by searching. It was at the end, so cutting it out moved nothing this time.' if last else f'Found {s.value} by searching, then cut it out. Every later value slid one place left.'
    return 'Pick any position at random. With a gap-free list every value is equally likely.'
title380 = lambda s: f'getRandom returns {s.results[-1]}' if s.operation == 'getRandom' else f'{s.operation} {s.value}: {s.results[-1]}'
every380 = dict(title=title380, tone=lambda s: 'bad' if s.results[-1] is False else 'good')
scene(380, 'brute', view=view, start='for operation',
      plan=['Insert: search, then append', 'Remove: search, then shift the rest left', 'Random: pick any position'],
      intro='Support insert, remove and get-random without duplicates. A plain list can do all three, but it has to search for values.',
      steps=[step(at, plan=lambda s: {'insert': 0, 'remove': 1, 'getRandom': 2}[s.operation], say=brute_say380, **every380)
             for at in ('results.append(False)', 'results.append(True)', 'results.append(random')],
      facts=lambda s: [('size', len(s.values or []), 'info')],
      outro='Every answer is correct, but each insert and remove scanned the list, and removal shifted values. Both grow with n.')
def view(s):
    step_ = s._phase == 'step'
    moving = step_ and s.operation == 'remove' and s._prev is not None and s.value in (s.positions or {}) and s.index is not None and s.values[s.index] == s.last_value and len(s.results) < s.number380
    cur = None
    mark, mm = {}, {}
    if step_:
        cur = len(s.results) if moving else len(s.results) - 1
        if moving:
            mark = {len(s.values) - 1: 'alt', s.index: 'active'}; mm = {s.value: 'bad', s.last_value: 'alt'}
        elif s.operation == 'insert': mm = {s.value: 'good' if s.results[-1] else 'bad'}; mark = {s.positions[s.value]: 'good' if s.results[-1] else 'bad'}
        elif s.operation == 'getRandom': mark = {s.values.index(s.results[-1]): 'good'}; mm = {s.results[-1]: 'good'}
        elif s.results[-1] and s.last_value in s.positions: mm = {s.last_value: 'alt'}; mark = {s.positions[s.last_value]: 'alt'}
    return [calls380(s, cur), array('The stored values, in a list with no gaps', s.values or [], mark=mark),
            mapping('Value → its position', s.positions, mark=mm, side=False)]
def swap_where380(s):
    s.__dict__['number380'] = len(s.results) + 1
    return True
def fast_say380(s):
    ok = s.results[-1]
    if s.operation == 'insert':
        return f'The map says {s.value} is new. Append it and note its position.' if ok else f'The map already has {s.value}: answered without scanning.'
    if s.operation == 'remove':
        if not ok: return f'{s.value} is not in the map.'
        moved = s.last_value
        if moved != s.value: return f'{moved} now lives at position {s.index}, so its map entry changes too. The last slot is then dropped and {s.value} forgotten.'
        return f'Drop the last slot and forget {s.value}. Nothing else had to move.'
    return 'The list has no gaps, so a random position gives a fair pick in one step.'
def fast_plan380(s): return {'insert': 0, 'remove': 2, 'getRandom': 3}[s.operation]
def plain380(s):
    s.__dict__['number380'] = 0
    return True
scene(380, 'fast', view=view, start='for operation',
      plan=['Insert: append and record the position', 'Remove: copy the last value into the hole', 'Then drop the last slot', 'Random: pick any position'],
      intro='A list gives instant random picks, a map gives instant search. Keep both. The one problem is removal from the middle: fill the hole with the last value.',
      steps=[step('values[index] = last_value', plan=1, tone='move', where=swap_where380, title=lambda s: f'Remove {s.value}: copy {s.last_value} over it',
                  calc=lambda s: f'position {s.index} now holds {s.last_value}',
                  say=lambda s: 'Order does not matter here, so the last value can fill the hole. No shifting.'),
             step('results.append(False)', plan=fast_plan380, say=fast_say380, where=plain380, **every380),
             step('results.append(True)', plan=fast_plan380, say=fast_say380, where=plain380, **every380),
             step('results.append(random', plan=fast_plan380, say=fast_say380, where=plain380, **every380)],
      facts=lambda s: [('size', len(s.values or []), 'info')],
      outro='Same answers, and every call took a fixed number of steps: no searching and no shifting.')

# ---------------------------------------------------------------- 76 Minimum Window Substring
example(76, {'s': 'AXBCCABX', 't': 'ABC'}, 'CAB')
def best76(s):
    if s._phase == 'end': return list(s._result)
    if s.best is not None: return list(s.best)
    if s.best_length is None or s.best_length > len(s.s): return []
    return list(s.s[s.best_start:s.best_start + s.best_length])
def covers76(s):
    part = s.s[s.left:s.right + 1]
    return all(part.count(c) >= n for c, n in s.required.items())
def view(s):
    live = s._phase == 'step' and s.has('left', 'right') and s.left <= s.right
    ok = live and covers76(s)
    w = (s.left, s.right, 'good' if ok else 'info') if live else None
    if s._phase == 'end': w = (s.s.find(s._result), s.s.find(s._result) + len(s._result) - 1, 'good')
    shown = s._result if s._phase == 'end' else s.s[s.left:s.right + 1] if live else ''
    counts = {c: shown.count(c) for c in (s.required or {})}
    req = s.required or {}
    return [array('text', list(s.s), window=w, ptr=[('start', s.left, 'info'), ('end', s.right, 'good' if ok else 'active')] if live else []),
            table('Letters needed', ['letter', 'in window', 'required'], [[c, counts.get(c, 0), n] for c, n in req.items()],
                  mark={i: 'good' if counts[c] >= n else 'bad' for i, (c, n) in enumerate(req.items())} if live or s._phase == 'end' else {}),
            chips('Shortest window so far', best76(s), empty='none yet')]
miss76 = lambda s: ', '.join(f'"{c}"' for c, n in s.required.items() if s.s[s.left:s.right + 1].count(c) < n)
scene(76, 'brute', view=view, start='for left',
      plan=['Fix where the window starts', 'Extend until every needed letter is in', 'Keep it if it is the shortest'],
      intro=lambda s: f'Find the shortest piece of the text holding every letter of "{s.t}". The direct way: from each start, extend until all are present.',
      steps=[step('best = candidate', plan=2, tone='good', title=lambda s: f'"{s.candidate}" is the new shortest', calc=lambda s: f'length {len(s.candidate)}',
                  say='All letters are present for the first time from this start, so a longer end cannot be better.'),
             step('if not best or len', plan=2, tone='info', where=lambda s: not s._branch, title=lambda s: f'"{s.candidate}" works but is no shorter',
                  calc=lambda s: f'length {len(s.candidate)}, best {len(s.best)}', say='Move the start forward and build the window again from nothing.'),
             step('if all(', plan=1, tone='bad', where=lambda s: not s._branch and s.right == len(s.s) - 1, title=lambda s: f'Start {s.left} never gets every letter',
                  calc=lambda s: f'missing {miss76(s)}', say='The text ran out. This start cannot produce an answer.')],
      outro=lambda s: f'The shortest window is "{s._result}". Every new start counted the same letters again.')
grew76 = lambda s: s._prev.right != s.right
scene(76, 'fast', view=view, start='for right',
      plan=['Grow the window to the right', 'All letters in? Record if shortest', 'Shrink from the left while still covered'],
      intro=lambda s: f'Grow one window until it holds every letter of "{s.t}", then shrink it from the left until it stops doing so. Neither end ever moves back.',
      steps=[step('while satisfied', plan=0, tone=lambda s: 'good' if s._branch else 'info', where=grew76,
                  title=lambda s: f'Take "{s.char}": ' + ('all letters in' if s._branch else 'still missing some'),
                  calc=lambda s: f'{s.satisfied} of {len(s.required)} letters covered',
                  say=lambda s: 'The window works. Now try to make it shorter.' if s._branch else f'Still missing {miss76(s)}, so keep growing.'),
             step('best_start, best_length = left', plan=1, tone='good', title=lambda s: f'"{s.s[s.left:s.right + 1]}" is the new shortest', calc=lambda s: f'length {s.best_length}',
                  say='It covers every letter and beats the record.'),
             step('left += 1', plan=2, tone='move', title=lambda s: f'Drop "{s.outgoing}" from the left',
                  calc=lambda s: f'{s.satisfied} of {len(s.required)} letters covered',
                  say=lambda s: 'Every letter is still covered, so keep shrinking.' if s.satisfied == len(s.required) else f'Now {miss76(s)} is missing. Go back to growing.')],
      facts=lambda s: [('covered', f'{s.satisfied} of {len(s.required)}' if s._phase == 'step' else None, 'info')],
      outro=lambda s: f'The shortest window is "{s._result}". Each letter entered once and left at most once.')
