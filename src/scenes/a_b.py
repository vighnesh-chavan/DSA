"""A. Basics, Group B."""
from scene import *
import math


def times(k):
    return 'once' if k == 1 else 'twice' if k == 2 else f'{k} times'


def plural(k, word):
    return f'{k} {word}' + ('' if k == 1 else 's')


def spans(nums):
    """[0, 1, 2, 5] -> '0 to 2 and 5'."""
    runs = []
    for x in nums:
        if runs and x == runs[-1][1] + 1:
            runs[-1][1] = x
        else:
            runs.append([x, x])
    out = [str(a) if a == b else f'{a} and {b}' if b == a + 1 else f'{a} to {b}' for a, b in runs]
    return ', '.join(out[:-1]) + ' and ' + out[-1] if len(out) > 1 else ''.join(out)


def cells_text(cells):
    """[(0, 2), (0, 3), (1, 1)] -> 'row 0, columns 2 and 3; row 1, column 1'."""
    rows = {}
    for r, c in cells:
        rows.setdefault(r, []).append(c)
    return '; '.join(f'row {r}, column{"s" if len(cs) > 1 else ""} {spans(cs)}' for r, cs in rows.items())


# ---------------------------------------------------------------- 387 First Unique Character in a String
example(387, {'s': 'abacbdc'}, 5)

def view(s):
    text = s.s
    i = s.index
    if s._phase == 'end':
        return [array('text', list(text), mark={**{j: 'dim' for j in range(s._ret)}, s._ret: 'good'}, ptr=[('answer', s._ret, 'good')])]
    if i is None:
        return [array('text', list(text))]
    mark = {j: 'dim' for j in range(i)}
    mark.update({j: 'info' for j, c in enumerate(text) if c == s.char})
    mark[i] = 'good' if text.count(s.char) == 1 else 'active'
    return [array('text', list(text), ptr=[('check', i, 'active')], mark=mark)]
def check387(s):
    text, i, c = s.s, s.index, s.char
    k = text.count(c)
    others = [j for j, x in enumerate(text) if x == c and j != i]
    if k == 1:
        return f'No other "{c}" exists anywhere. Every earlier position repeated, so this is the first unique one.'
    if others[0] < i:
        return f'"{c}" was already counted from position {others[0]}. The method has no memory, so it reads all {len(text)} letters for "{c}" again.'
    if i == 0:
        return f'Read the whole text to count "{c}". A second one sits at position {others[0]}, so position 0 is out.'
    return f'A full pass finds "{c}" again at position {others[0]}. Position {i} cannot be the answer.'
scene(387, 'brute', view=view, start='for index, char',
      plan=['Take each position from the left', 'Count its letter across the whole text', 'Stop at the first count of one'],
      intro='The answer is the earliest letter that appears only once. The direct way: for each position, scan the whole text and count that letter.',
      steps=[step('if s.count(char) == 1', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Position {s.index}: "{s.char}" appears {times(s.s.count(s.char))}', say=check387)],
      outro=lambda s: f'Position {s._ret} is the answer. It took {s._ret + 1} full passes over {len(s.s)} letters, two of them counting a letter that had already been counted.')

counting387 = lambda s: s.index is not None and sum((s.counts or {}).values()) == s.index + 1 and s._phase != 'end'
def view(s):
    text, counts, i = s.s, s.counts or {}, s.index
    if s._phase == 'end':
        return [array('text', list(text), mark={**{j: 'dim' for j in range(s._ret)}, s._ret: 'good'}, ptr=[('answer', s._ret, 'good')]),
                mapping('count of each letter', counts, mark={text[s._ret]: 'good'})]
    if i is None:
        return [array('text', list(text)), mapping('count of each letter', counts)]
    if counting387(s):
        return [array('text', list(text), ptr=[('count', i, 'info')], mark={i: 'info'}),
                mapping('count of each letter', counts, mark={s.char: 'info'})]
    tone = 'good' if counts[s.char] == 1 else 'active'
    return [array('text', list(text), ptr=[('ask', i, 'active')], mark={**{j: 'dim' for j in range(i)}, i: tone}),
            mapping('count of each letter', counts, mark={s.char: tone})]
def tally387(s):
    c, k, i = s.char, s.counts[s.char], s.index
    if i == 0:
        return f'Before judging any position, count every letter in one pass. "{c}" gets its first tally.'
    if i == len(s.s) - 1:
        return f'The last letter brings "{c}" to {k}. Every total is now final, so uniqueness can be looked up instead of recounted.'
    if k == 1:
        return f'"{c}" is new. It looks unique for now, but a later copy could still change that.'
    return f'A second "{c}" turns up, so position {s.s.index(c)}, which looked unique a moment ago, is not.'
def ask387(s):
    c, i = s.char, s.index
    if s.counts[c] == 1:
        return f'"{c}" has total 1. The positions before it all had higher totals, so this is the earliest unique letter.'
    if i == 0:
        return f'Now walk the text again in order, because the earliest position wins. "{c}" has total {s.counts[c]}, so move on.'
    if c in s.s[:i]:
        return f'This "{c}" is the copy of position {s.s.index(c)}. The stored total answers at once, with no rescan.'
    return f'"{c}" also occurs later, as its total of {s.counts[c]} shows. Keep walking.'
scene(387, 'fast', view=view, start='for index, char',
      plan=['Count every letter in one pass', 'Walk the text again from the left', 'The first letter with total one wins'],
      intro='The brute force recounts letters it has already counted. Counting each letter once and storing the totals removes that repeated work.',
      steps=[step('counts[char] = counts.get', plan=0, tone='info', title=lambda s: f'Count "{s.char}": total {s.counts[s.char]}', say=tally387),
             step('if counts[char] == 1', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Position {s.index}: "{s.char}" ' + ('is unique' if s._branch else 'repeats'), say=ask387)],
      outro=lambda s: f'Position {s._ret} is the answer. Two passes did it: one to count, one to look, with each count stored once.')

# ---------------------------------------------------------------- 217 Contains Duplicate
def view(s):
    nums = s.nums
    if s.left is None or s.right is None:
        return [array('numbers', nums)]
    l, r = s.left, s.right
    mark = {j: 'dim' for j in range(l)}
    hit = nums[l] == nums[r]
    mark.update({l: 'good' if hit else 'active', r: 'good' if hit else 'alt'})
    return [array('numbers', nums, ptr=[('first', l, 'good' if hit else 'active'), ('second', r, 'good' if hit else 'alt')], mark=mark)]
def pair217(s):
    nums, l, r = s.nums, s.left, s.right
    a, b = nums[l], nums[r]
    left_after = len(nums) - 1 - r
    if a == b:
        return f'A second {a}. The same value sits at positions {l} and {r}, so the list does contain a duplicate.'
    if l == 0 and r == 1:
        return f'Compare every pair. Hold {a} and try each later value against it, starting with {b}.'
    if left_after == 0:
        return f'{a} has now met every later value without a match, so it cannot be a duplicate. It drops out.'
    if r == l + 1:
        return f'Now hold {a}. Only later values need testing: earlier ones were already compared with it.'
    if left_after == 1:
        return f'{b} is not {a} either. Just one value remains that could match {a}.'
    return f'{b} differs from {a}. {left_after} later values could still equal {a}.'
scene(217, 'brute', view=view, start='for left',
      plan=['Hold one value', 'Compare it with every later value', 'A matching pair means True'],
      intro='A duplicate is two positions holding the same value. The direct way to find one is to compare every pair of positions.',
      steps=[step('if nums[left] == nums[right]', plan=lambda s: 2 if s._branch else 0 if s.right == s.left + 1 else 1, tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'Is {s.nums[s.left]} equal to {s.nums[s.right]}? ' + ('Yes' if s._branch else 'No'), say=pair217)],
      outro=lambda s: 'True: a repeat exists. But each value was compared against the others one by one, because nothing remembers what was already seen.')

def view(s):
    nums, i = s.nums, s.index
    if i is None:
        return [array('numbers', nums), chips('values seen', [], side=True)]
    seen = s.seen or set()
    order = []
    for v in nums[:i + 1]:
        if v in seen and v not in order:
            order.append(v)
    hit = s._phase == 'end' and s._result or bool(s._branch)
    mark = {j: 'done' for j in range(i)}
    mark[i] = 'active'
    if hit:
        mark[i] = mark[nums.index(nums[i])] = 'good'
    return [array('numbers', nums, ptr=[('now', i, 'good' if hit else 'active')], mark=mark),
            chips('values seen', order, mark={order.index(nums[i]): 'good'} if hit else {len(order) - 1: 'info'}, side=True)]
def add217(s):
    i, v = s.index, s.number
    if i == 0:
        return f'The set is empty, so {v} cannot be a repeat. Remember it, and every later value can ask about it in one lookup.'
    if i == 1:
        return f'{v} is not in the set. Add it. No scan back through the list is needed.'
    if i == len(s.nums) - 2:
        return f'Still no repeat: {v} is new. The set now stands for all {i + 1} values read so far.'
    if i == 2:
        return f'Looking up {v} finds nothing, so it is the first {v}. Keep it for later.'
    return f'{v} has not turned up before either. The set holds {i + 1} different values.'
scene(217, 'fast', view=view, start='for index',
      plan=['Read the next value', 'Already in the set? That is a duplicate', 'Otherwise add it to the set'],
      intro='Comparing pairs asks the same question again and again: has this value appeared before? A set of seen values answers it in a single lookup.',
      steps=[step('if number in seen', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'{s.number} is already in the set',
                  say=lambda s: f'This {s.number} was stored when position {s.nums.index(s.number)} was read. One lookup finds it, so return True.'),
             step('seen.add', plan=2, tone='info', title=lambda s: f'{s.number} is new: remember it', say=add217)],
      outro=lambda s: f'True after reading {s.index + 1} values once each. The price is the memory for the set.')

# ---------------------------------------------------------------- 283 Move Zeroes
def view(s):
    nums, i = s.nums, s.index
    kept = s.nonzero or []
    if s._phase == 'end':
        return [array('nums', nums, mark={j: 'good' if x else 'done' for j, x in enumerate(nums)}), chips('non-zero values, in order', kept)]
    if i is None:
        return [array('nums', nums), chips('non-zero values, in order', kept, empty='none yet')]
    mark = {j: 'done' for j in range(i)}
    mark[i] = 'active' if s.number else 'bad'
    return [array('nums', nums, ptr=[('now', i, mark[i])], mark=mark),
            chips('non-zero values, in order', kept, mark={len(kept) - 1: 'good'} if s.number else {}, empty='none yet')]
scene(283, 'brute', view=view, start='for index',
      plan=['Collect the non-zero values in order', 'Leave every zero out', 'Write them back, then fill with zeros'],
      intro='Every zero must end up at the back while the other values keep their order. The direct way: gather the non-zero values in a new list, then rebuild nums.',
      steps=[step('if number != 0', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Leave out the 0 at position {s.index}',
                  say=lambda s: 'Zeros are not collected. How many there were can be worked out later from the lengths.' if s.index == 0 else
                      'Another zero is passed over. The values already collected keep their order.'),
             step('nonzero.append', plan=0, tone='good', title=lambda s: f'Collect {s.number}',
                  say=lambda s: f'{s.number} is not zero, so it goes to the new list. It is the first one, so it will end up at the front.' if len(s.nonzero) == 1 else
                      f'{s.number} goes after {s.nonzero[-2]}, matching their order in nums.'),
             step('nums[:] =', plan=2, tone='move', title='Write the result back',
                  calc=lambda s: f'{len(s.nonzero)} values + {len(s.nums) - len(s.nonzero)} zeros',
                  say=lambda s: f'The {len(s.nonzero)} collected values go first. The {len(s.nums) - len(s.nonzero)} positions left over are filled with zeros.')],
      outro='The order is right, but a second list as long as the input was needed. The task asks for the change to happen inside nums.')

def view(s):
    nums = s.nums
    if s._phase == 'end':
        return [array('nums', nums, mark={j: 'good' if x else 'done' for j, x in enumerate(nums)})]
    if s.write is None or s.read is None:
        return [array('nums', nums, ptr=[('write', 0, 'good')] if s.write is not None else [])]
    w, r = s.write, s.read
    if r == len(nums) - 1 and nums[w] == 0:        # filling the tail with zeros
        mark = {j: 'good' for j in range(w)}
        mark.update({j: 'done' for j in range(w, len(nums)) if nums[j] == 0})
        mark[w] = 'active'
        mark.update({j: 'dim' for j in range(w + 1, len(nums)) if nums[j] != 0})
        return [array('nums', nums, ptr=[('write', w, 'active')], mark=mark)]
    mark = {j: 'good' for j in range(w)}
    if nums[r] != 0:
        mark[w] = 'good'
        mark.update({j: 'dim' for j in range(w + 1, r + 1)})
        if r != w:
            mark[r] = 'alt'
    else:
        mark.update({j: 'dim' for j in range(w, r)})
        mark[r] = 'bad'
    return [array('nums', nums, ptr=[('read', r, 'alt' if nums[r] else 'bad'), ('write', w, 'good')], mark=mark)]
def skip283(s):
    if s.read == 0:
        return 'write marks where the next non-zero value belongs. A zero does not earn that slot, so only read moves on.'
    return f'Another zero. write stays at {s.write}, so the gap between the two pointers grows.'
def copy283(s):
    w, r, v = s.write, s.read, s.nums[s.write]
    if w == 0:
        return f'{v} is the first non-zero value, so it belongs at position 0. The old {v} stays behind for now; it is a leftover to be overwritten.'
    if r == len(s.nums) - 1:
        return f'{v} lands in position {w}. All the non-zero values are now in front, in their original order.'
    return f'{v} goes right after {s.nums[w - 1]}. Position {w} held nothing still needed: read has already passed it.'
def zero283(s):
    if s.write == len(s.nums) - 1:
        return f'The last slot also gets 0. Now exactly the {s.nums.count(0)} zeros that were skipped are at the back.'
    return f'Everything from position {s.write} on is leftover: its values were copied forward or were zero. Overwrite it with 0.'
scene(283, 'fast', view=view, start='for read',
      plan=['Read each position in turn', 'Copy a non-zero value to the write slot', 'Fill the rest with zeros'],
      intro='No second list is needed. Keep a write slot at the front, and copy each non-zero value into it as soon as it is read.',
      steps=[step('if nums[read] != 0', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Read a 0 at position {s.read}: skip it', say=skip283),
             step('nums[write] = nums[read]', plan=1, tone='good', title=lambda s: f'Copy {s.nums[s.write]} into position {s.write}',
                  calc=lambda s: f'position {s.read} → position {s.write}', say=copy283),
             step('nums[write] = 0', plan=2, tone='move', title=lambda s: f'Put 0 in position {s.write}', say=zero283)],
      outro='All zeros are at the back and the order is kept. One pass over the list and two pointers did it, with no extra list.')

# ---------------------------------------------------------------- 88 Merge Sorted Array
def view(s):
    a0, m, b = s._init.nums1, s._init.m, s._init.nums2
    k = s._sub
    order = sorted([(x, 0, i) for i, x in enumerate(a0[:m])] + [(x, 1, i) for i, x in enumerate(b)])
    done = len(order) if s._phase == 'end' else 0 if k is None else k + 1
    am = {i: 'dim' for i in range(m, len(a0))}
    bm = {}
    for j, (x, src, i) in enumerate(order[:done]):
        (bm if src else am)[i] = 'active' if j == k else 'done'
    out = [x for x, _, _ in order[:done]] + [None] * (len(order) - done)
    first = array('nums1 (empty slots at the end)', s.nums1, mark={i: 'good' for i in range(len(a0))}) if s._phase == 'end' else array('nums1 (empty slots at the end)', a0, mark=am)
    return [first, array('nums2', b, mark=bm),
            array('sorted result', out, mark={**{j: 'good' for j in range(done)}, **({k: 'active'} if k is not None else {})})]
def take88(s):
    a0, m, b, k = s._init.nums1, s._init.m, s._init.nums2, s._sub
    order = sorted([(x, 0) for x in a0[:m]] + [(x, 1) for x in b])
    x, src = order[k]
    name = 'nums2' if src else 'nums1'
    if k == 0:
        return f'All {len(order)} real values are poured together and sorted. Read the result smallest first: {x}, from {name}.'
    if k == len(order) - 1:
        return f'{x} is the largest, so it fills the last slot. The sorted result then replaces the contents of nums1.'
    if order[k - 1][1] == src:
        if src:
            return f'{x} is also from {name}, directly after {order[k - 1][0]}. It already sat in that order, yet the sort works it out again.'
        return f'{order[k - 1][0]} and {x} were neighbours in {name} before sorting. That known order is not used.'
    return f'Next comes {x} from {name}. The result switches lists here, after {order[k - 1][0]}.'
scene(88, 'brute', view=view,
      plan=['Join the real values of both lists', 'Sort them', 'Copy the result into nums1'],
      intro='nums1 has 4 real values and 4 empty slots for the 4 values of nums2. The direct way: join all the real values and sort them.',
      steps=[step('nums1[:] =', before=True, plan=lambda s: 0 if s._sub == 0 else 2 if s._sub == s.m + s.n - 1 else 1, tone='move', expand=lambda s: range(s.m + s.n),
                  title=lambda s: f'Sorted slot {s._sub}: {sorted(s.nums1[:s.m] + s.nums2)[s._sub]}', say=take88)],
      facts=lambda s: cards(s, 'm n'),
      outro='Correct, but sorting ignores that both lists were already in order, and it builds a temporary list to do it.')

def view(s):
    a, b = s.nums1, s.nums2
    m = s._init.m
    l, r, w = s.left, s.right, s.write
    if s._phase == 'end':
        return [array('nums1', a, mark={i: 'good' for i in range(len(a))}), array('nums2', b, mark={i: 'done' for i in range(len(b))})]
    if w is None:
        return [array('nums1', a, mark={i: 'dim' for i in range(m, len(a))}), array('nums2', b)]
    if s._branch is None and s._n == 0:
        return [array('nums1', a, mark={i: 'dim' for i in range(m, len(a))}, ptr=[('left', l, 'info'), ('write', w, 'good')]), array('nums2', b, ptr=[('right', r, 'alt')])]
    from_left = l >= 0 and a[w] == a[l] and a[w] != b[r]
    am = {i: 'good' for i in range(w, len(a))}
    am.update({i: 'dim' for i in range(l if from_left else l + 1, w)})
    bm = {i: 'done' for i in range(r if not from_left else r + 1, len(b))}
    if not from_left:
        bm[r] = 'active'
    return [array('nums1', a, mark=am, ptr=[('left', l if l >= 0 else None, 'info'), ('write', w, 'good')]),
            array('nums2', b, mark=bm, ptr=[('right', r, 'alt')])]
def left88(s):
    a, b, l, r, w = s.nums1, s.nums2, s.left, s.right, s.write
    v = a[w]
    if v == 10:
        return f'{v} beats {b[r]}, so {v} moves to slot {w}. Its old slot becomes free: nothing there is needed any more.'
    if l == 1:
        return f'{v} is larger than {b[r]}, so it takes slot {w}. Only 1 is left to the left of it in nums1.'
    return f'This time nums1 wins: {v} against {b[r]}. Move it right, into the free slot {w}.'
def right88(s):
    a, b, l, r, w = s.nums1, s.nums2, s.left, s.right, s.write
    v = b[r]
    if w == len(a) - 1:
        return f'The largest value left is at the end of one of the lists: {a[l]} or {v}. {v} wins and fills the very last slot, which is empty.'
    if r == 0:
        return f'{v} beats {a[l]}. That was the last value of nums2, and {a[l]} is already in the right place, so the merge is over.'
    if a[l] == 1:
        return f'Only 1 is left in nums1, and {v} beats it. {v} takes slot {w}, next to the values already placed.'
    return f'{v} is larger than {a[l]}, so {v} is the biggest value not yet placed. It goes to slot {w}.'
scene(88, 'fast', view=view, start='while right >= 0',
      plan=['Compare the two largest unplaced values', 'nums1 is larger: move it back', 'Otherwise copy in the nums2 value'],
      intro='The empty slots are at the back, so fill nums1 from the back. Each list is sorted, so the largest remaining value is always at one of two places.',
      steps=[step('nums1[write] = nums1[left]', plan=1, tone='move', title=lambda s: f'Place {s.nums1[s.write]} from nums1 in slot {s.write}',
                  calc=lambda s: f'{s.nums1[s.write]} > {s.nums2[s.right]}', say=left88),
             step('nums1[write] = nums2[right]', plan=2, tone='good', title=lambda s: f'Place {s.nums2[s.right]} from nums2 in slot {s.write}',
                  calc=lambda s: f'{s.nums2[s.right]} ≥ {s.nums1[s.left]}', say=right88)],
      outro='nums1 is fully sorted. Writing from the back never overwrote an unread value, so no extra list was needed.')

# ---------------------------------------------------------------- 169 Majority Element
example(169, {'nums': [1, 3, 3, 2, 2, 2, 2]}, 2)

def view(s):
    nums, i = s.nums, s.index
    if i is None:
        return [array('votes', nums)]
    v = s.number
    won = s._phase == 'end' or nums.count(v) > len(nums) // 2
    mark = {j: 'good' if won else 'info' for j, x in enumerate(nums) if x == v}
    if not won:
        mark[i] = 'active'
    return [array('votes', nums, ptr=[('count', i, 'good' if won else 'active')], mark=mark)]
def count169(s):
    nums, i, v = s.nums, s.index, s.number
    k, half = nums.count(v), len(nums) // 2
    if k > half:
        return f'{k} of the {len(nums)} votes are {v}, which is more than half. Only one value can do that, so it is the answer.'
    if i == 0:
        return f'A majority needs more than {half} of {len(nums)} votes. Counting {v} across the list finds only {k}.'
    if v in nums[:i]:
        return f'This {v} was already counted at position {nums.index(v)}, but nothing was remembered, so the whole list is read again.'
    return f'{v} gets {plural(k, "vote")}. That is not above {half}, so try the value at the next position.'
scene(169, 'brute', view=view, start='for index',
      plan=['Take a value from the list', 'Count it across the whole list', 'Stop when the count passes half'],
      intro='The majority value fills more than half of the positions. The direct way: take each value in turn and count how often it appears.',
      steps=[step('count = nums.count', plan=1, tone=lambda s: 'good' if s.nums.count(s.number) > len(s.nums) // 2 else 'bad',
                  title=lambda s: f'{s.number} appears {times(s.count)}', calc=lambda s: f'{s.count} {">" if s.count > len(s.nums) // 2 else "≤"} {len(s.nums) // 2}', say=count169)],
      outro=lambda s: f'The answer is {s._result}. Each try read all {len(s.nums)} positions, and the same value could be counted more than once.')

def pairs169(nums, upto):
    """Positions still unmatched and positions cancelled in pairs, after reading 0..upto."""
    open_, gone = [], []
    for j in range(upto + 1):
        if open_ and nums[open_[-1]] != nums[j]:
            gone += [open_.pop(), j]
        else:
            open_.append(j)
    return open_, gone
def view(s):
    nums, i = s.nums, s.index
    if i is None:
        return [array('votes', nums)]
    open_, gone = pairs169(nums, i)
    mark = {j: 'dim' for j in gone}
    mark.update({j: 'good' if s._phase == 'end' else 'info' for j in open_})
    return [array('votes', nums, ptr=[('now', i, 'active')] if s._phase != 'end' else [], mark=mark)]
def back169(s):
    nums, i = s.nums, s.index
    open_, gone = pairs169(nums, i)
    if s.count == 1:
        if i == 0:
            return f'With nothing to compare against, {s.number} becomes the candidate with one vote in hand.'
        if nums[i] == 2:
            return f'The count was 0 again, so {s.number} takes over as candidate. Everything before it has cancelled out.'
        return f'All earlier votes cancelled each other, so start fresh: {s.number} is the new candidate.'
    if i == len(nums) - 1:
        return f'One last {s.number}. The candidate ends with {s.count} votes that nothing could cancel.'
    return f'{s.number} supports the candidate. It would now take {s.count} different votes to remove it.'
def against169(s):
    j = pairs169(s.nums, s.index)[1][-2]
    if s.index == 1:
        return f'{s.number} differs from {s.candidate}, so strike out one of each. Dropping two different votes cannot take away a real majority.'
    return f'This {s.number} cancels the {s.candidate} at position {j}. Neither can be counted again.'
scene(169, 'fast', view=view, start='for index',
      plan=['Read the next vote', 'No votes in hand? Take a new candidate', 'Same value adds one, different removes one'],
      intro='Pair up two different values and throw both away. The majority has more copies than all the others combined, so it cannot be wiped out.',
      steps=[step('count += 1', plan=lambda s: 1 if s.count == 1 else 2, tone='good', title=lambda s: f'{s.number} is the candidate, count 1' if s.count == 1 else f'Another {s.number}: count {s.count}', say=back169),
             step('count -= 1', plan=2, tone='bad', title=lambda s: f'{s.number} cancels one {s.candidate}', calc=lambda s: f'count {s.count + 1} → {s.count}', say=against169)],
      outro=lambda s: f'The survivor {s._result} is the majority. One pass and two variables were enough. A majority is promised here; otherwise the survivor would need one more count.')

# ---------------------------------------------------------------- 14 Longest Common Prefix
def table14(s, mark, label='words, one column per position'):
    words = s.strs
    width = max(map(len, words))
    return grid(label, [list(w) + [''] * (width - len(w)) for w in words], mark=mark, rows_head=words, cols_head=range(width))
def view(s):
    words = s.strs
    if s._phase == 'end':
        return [table14(s, {(r, c): 'good' for r in range(len(words)) for c in range(len(s._result))}), chips('shared start', list(s._result))]
    i = s.index
    if i is None:
        return [table14(s, {}), chips('shared start', [], empty='nothing yet')]
    mark = {(r, c): 'good' for r in range(len(words)) for c in range(len(s.prefix))}
    if len(s.prefix) <= i:
        row = words.index(s.word)
        for r in range(row):
            mark[r, i] = 'info'
        mark[0, i] = 'info'
        mark[row, i] = 'bad' if s._branch else 'info'
    return [table14(s, mark), chips('shared start', s.prefix, empty='nothing yet')]
def check14(s):
    i, w, c, first = s.index, s.word, s.char, s.strs[0]
    if s._branch:
        return f'Column {i} must read "{c}" in every word, but "{w}" has "{w[i]}". The shared start ends just before this column.'
    if i == 0 and w == s.strs[1]:
        return f'Take the letters of "{first}" one at a time and check that every other word has the same letter in the same column.'
    if i == 1:
        return f'"{w}" also reads "{c}" here, so the second column holds up.' if w == s.strs[-1] else f'Next column. "{first}" offers "{c}", and "{w}" has it too.'
    if w == s.strs[-1]:
        return f'"{w}" has "{c}" as well. It was the last word to ask, so the whole column agrees.'
    return f'"{w}" agrees on "{c}" at column {i}, but one word is not enough: the others must agree too.'
scene(14, 'brute', view=view, start='for index, char',
      plan=['Take the next letter of the first word', 'Check that column in every other word', 'Stop at the first disagreement'],
      intro='A shared prefix is a run of columns, from the left, where every word has the same letter. The direct way: check one column after another.',
      steps=[step('if index >= len(word)', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'bad' if s._branch else 'info', where=lambda s: s._branch or s.word != s.strs[0],
                  title=lambda s: f'"{s.word}" at column {s.index}: ' + ('differs' if s._branch else f'has "{s.char}"'), say=check14),
             step('prefix.append', plan=0, tone='good', title=lambda s: f'Column {s.index} is shared: keep "{s.char}"',
                  say=lambda s: f'Every word starts with "{s.char}". One letter is now certain.' if len(s.prefix) == 1 else f'The shared start grows to "{"".join(s.prefix)}". Each extra column had to be confirmed word by word.')],
      gap=lambda s: f'"{s.strs[0]}" is also checked against itself first. A word always agrees with its own letter.',
      outro=lambda s: f'The longest shared start is "{s._result}". Every word was consulted for every column.')

def view(s):
    words = s.strs
    lo, hi, i = s.smallest, s.largest, s.index
    mark = {}
    if lo is not None:
        for r, w in enumerate(words):
            if w == lo or w == hi:
                mark.update({(r, c): 'info' if w == lo else 'alt' for c in range(len(w))} if i is None else {})
            elif hi is not None:
                mark.update({(r, c): 'dim' for c in range(len(w))})
    if i is not None:
        rows = [r for r, w in enumerate(words) if w in (lo, hi)]
        shared = len(s._result) if s._phase == 'end' else i
        for r in rows:
            mark.update({(r, c): 'good' for c in range(shared)})
        if s._n and s._branch is None and s._phase != 'end' and s._checked:
            for r in rows:
                mark[r, i] = 'bad'
    return [table14(s, mark), chips('shared start', list((lo or '')[:len(s._result) if s._phase == 'end' else i or 0]), empty='nothing yet')]
def stop14(s):
    s.__dict__['_checked'] = True
    return True
def extend14(s):
    k = s.index
    c = s.smallest[k - 1]
    if k == 1:
        return f'Compare just these two words, letter by letter. Both begin with "{c}". Move index to column {k}.'
    return f'Both continue with "{c}". Whatever these two share so far, every word between them shares too. Move index to column {k}.'
scene(14, 'fast', view=view, start='smallest = min',
      plan=['Find the first word in dictionary order', 'Find the last word in dictionary order', 'Compare only those two, letter by letter'],
      intro='Checking every word on every column is more work than needed. In dictionary order, words with the same start sit together, so the two extremes are enough.',
      steps=[step('smallest = min', plan=0, tone='info', title=lambda s: f'First in dictionary order: "{s.smallest}"',
                  say=lambda s: f'No word comes before "{s.smallest}" alphabetically. It is one boundary of the whole group.'),
             step('largest = max', plan=1, tone='info', title=lambda s: f'Last in dictionary order: "{s.largest}"',
                  say=lambda s: f'Every other word sorts between "{s.smallest}" and "{s.largest}". If both ends start the same way, so does everything in between.'),
             step('index += 1', plan=2, tone='good', title=lambda s: f'Column {s.index - 1} matches: "{s.smallest[s.index - 1]}"', say=extend14),
             step('return smallest[:index]', before=True, plan=2, tone='bad', where=stop14,
                  title=lambda s: f'Column {s.index}: "{s.smallest[s.index]}" against "{s.largest[s.index]}"',
                  say=lambda s: f'The two boundary words part here, so the shared start stops at "{s.smallest[:s.index]}". "{s.strs[1]}" never had to be compared column by column.')],
      outro=lambda s: f'The answer is "{s._result}". Only two words were compared, though finding them still looked at every word once.')

# ---------------------------------------------------------------- 28 Find the Index of the First Occurrence
def slid28(s, offset, mark=None, ptr=None):
    width = len(s.haystack)
    row = [''] * width
    for j, c in enumerate(s.needle):
        if 0 <= offset + j < width:
            row[offset + j] = c
    return array('needle, lined up under the text', row, mark=mark, ptr=ptr)
def agree28(s):
    part = s.haystack[s.index:s.index + len(s.needle)]
    k = 0
    while k < len(part) and part[k] == s.needle[k]:
        k += 1
    return k
def view(s):
    i, k = s.index, s._sub
    if s._phase == 'end':
        at, m = s._result, len(s.needle)
        return [array('text', list(s.haystack), mark={j: 'good' for j in range(at, at + m)}),
                slid28(s, at, mark={j: 'good' for j in range(at, at + m)})]
    if i is None or k is None:
        return [array('text', list(s.haystack)), slid28(s, 0)]
    mark = {i + j: 'good' for j in range(k)}
    mark[i + k] = 'good' if s.haystack[i + k] == s.needle[k] else 'bad'
    return [array('text', list(s.haystack), mark=mark, ptr=[('start', i, 'info')]), slid28(s, i, mark=mark)]
def try28(s):
    i, k = s.index, s._sub
    a, b = s.haystack[i + k], s.needle[k]
    if a != b:
        if k == 0:
            return f'The very first letters differ, "{a}" against "{b}", so start {i} is finished after one look.'
        return f'"{a}" is not "{b}". All {k} matched letters are thrown away, and the next try begins again at the needle\'s first letter.'
    if k == len(s.needle) - 1:
        return f'All {len(s.needle)} letters agree, so the needle occurs starting at position {i}.'
    if i == 0 and k == 0:
        return f'Line the needle up with position 0 and compare letter by letter. Both sides show "{a}".'
    if i == 0:
        return f'"{a}" matches too: {k + 1} letters in a row.'
    if k == 0:
        return f'Start again from position {i}. The first "{a}" fits.'
    if k == 1:
        return f'"{a}" agrees too. Positions {i} and {i + 1} were already examined from start 0, but nothing was remembered.'
    if i + k == 4:
        return f'Position 4 is where start 0 failed. From this start it agrees: {k + 1} letters.'
    if k == 3:
        return f'Now past everything seen before: position {i + k} holds "{b}" as needed. {len(s.needle) - k - 1} letters to go.'
    return f'"{b}" is exactly what start 0 wanted and did not get. Only one more letter is needed.'
scene(28, 'brute', view=view, start='for index',
      plan=['Line the needle up at a start position', 'Compare letter by letter', 'On a mismatch, slide one place and restart'],
      intro='The task: find where the needle first appears in the text. The direct way: try every start position and compare from the needle\'s first letter each time.',
      steps=[step('if haystack[index:index + len(needle)]', before=True, expand=lambda s: range(min(agree28(s) + 1, len(s.needle))),
                  plan=lambda s: 0 if s._sub == 0 else 2 if s.haystack[s.index + s._sub] != s.needle[s._sub] else 1,
                  tone=lambda s: 'good' if s.haystack[s.index + s._sub] == s.needle[s._sub] else 'bad',
                  title=lambda s: f'Start {s.index}: "{s.haystack[s.index + s._sub]}" ' + ('matches' if s.haystack[s.index + s._sub] == s.needle[s._sub] else f'is not "{s.needle[s._sub]}"'),
                  say=try28)],
      outro=lambda s: f'The needle starts at position {s._result}. Letters matched on a failed try were compared all over again.')

def fallback28(s, known):
    lps = s.lps or [0] * len(s.needle)
    cells = [lps[j] if j < known else None for j in range(len(s.needle))]
    return grid('fallback table: how much to keep', [list(s.needle), cells], rows_head=['letter', 'keep'], cols_head=range(len(s.needle)))
def view(s):
    n, h = s.needle, s.haystack
    if s.matched is None:            # building the table
        i, k = s.index, s.length or 0
        stored = i is not None and i < len(n) and bool(s.lps[i])    # entry i was just written
        known = 0 if i is None else i + stored
        mark = {j: 'good' for j in range(k)}
        mark.update({j: 'alt' for j in range(known - k, known)})
        ptr = [('next', i, 'active')] if i is not None and i < len(n) else []
        return [array('text', list(h)), slid28(s, 0, mark=mark, ptr=ptr), fallback28(s, known)]
    if s._phase == 'end':
        at = s._result
        hit = {j: 'good' for j in range(at, at + len(n))}
        return [array('text', list(h), mark=hit), slid28(s, at, mark=hit), fallback28(s, len(n))]
    i, m = s.index, s.matched
    if i is None:
        return [array('text', list(h)), slid28(s, 0), fallback28(s, len(n))]
    fell = s._fell
    offset = i - m if fell else i - m + 1
    hit = {offset + j: 'good' for j in range(m)}
    return [array('text', list(h), mark=hit, ptr=[('read', i, 'active')]), slid28(s, offset, mark=hit), fallback28(s, len(n))]
def grow28(s):
    k, i = s.length, s.index
    part = s.needle[:i + 1]
    if k == 1 and i == 2:
        return f'In "{part}" the last letter repeats the first, so after a mismatch here 1 letter could be reused.'
    if k == 1:
        return f'The final "a" matches the needle\'s first letter again, so "{part}" keeps 1. The table is complete.'
    return f'In "{part}", the start "{s.needle[:k]}" appears again at the end. That overlap of {k} never needs to be compared twice.'
def none28(s):
    part = s.needle[:s.index]
    if s.index == 2:
        return f'First study the needle alone. "{part}" does not end the way it begins, so a mismatch after it keeps nothing.'
    return f'Nothing at the end of "{part}" matches the beginning of the needle, so its entry is 0.'
def fell28(s):
    s.__dict__['_fell'] = True
    return s.matched is not None
def read28(s):
    i, m = s.index, s.matched
    if m == len(s.needle):
        return f'All {m} letters of the needle are matched, so it began at position {i - m + 1}.'
    if i == 0:
        return f'Now read the text once, left to right. "{s.char}" matches the first needle letter.'
    if i == 4:
        return f'After sliding, "{s.char}" does fit. The match carries on from {m} letters, without going back in the text.'
    if i == 1:
        return f'"{s.char}" matches the next needle letter.'
    if i == 2:
        return f'"{s.char}" fits as well. The needle now covers positions 0 to 2.'
    if i == 3:
        return f'{m} in a row. Just {len(s.needle) - m} letters of the needle are still unmatched.'
    if i == 5:
        return f'"{s.char}" fits again, rebuilding the match to {m}.'
    return f'This "{s.char}" is what failed to appear on the first attempt. One letter remains.'
scene(28, 'fast', view=view, start='lps = ',
      plan=['Learn where the needle repeats its own start', 'Read the text once, extending the match', 'On a mismatch, slide the needle using the table'],
      intro='When a match breaks, the letters already matched are known: they are the start of the needle. A small table says how many of them can be kept.',
      steps=[step('lps[index] = length', plan=0, tone='info', where=lambda s: s.matched is None,
                  title=lambda s: f'Entry {s.index}: keep {s.length}', say=grow28),
             step('length = lps[length - 1]', plan=0, tone='bad', title=lambda s: f'"{s.needle[s.index]}" breaks the overlap',
                  say=lambda s: f'"{s.needle[s.index]}" cannot extend the overlap "{s.needle[:s._prev.length]}". Try a shorter one of length {s.length}.'),
             step('index += 1', plan=0, tone='info', where=lambda s: s.matched is None and s.length == 0 and s.lps[s.index - 1] == 0,
                  title=lambda s: f'Entry {s.index - 1}: keep 0', say=none28),
             step('matched = lps[matched - 1]', plan=2, tone='bad', where=fell28,
                  title=lambda s: f'"{s.char}" breaks the match: keep {s.matched}',
                  say=lambda s: f'{s._prev.matched} letters had matched, then "{s.char}" did not fit. They end with "{s.needle[:s.matched]}", which is also how the needle begins, so slide to line those up.'),
             step('matched += 1', plan=1, tone='good', title=lambda s: f'Read "{s.char}": matched {s.matched}', say=read28)],
      outro=lambda s: f'The needle starts at position {s._result}. The text pointer never moved backward.')

# ---------------------------------------------------------------- 167 Two Sum II
def view(s):
    nums = s.numbers
    l, r = s.left, s.right
    if l is None or r is None:
        return [array('sorted numbers', nums)]
    a, b = nums[l], nums[r]
    hit = a + b == s.target
    mark = {j: 'dim' for j in range(l)}
    mark.update({l: 'good' if hit else 'active', r: 'good' if hit else 'alt'})
    return [array('sorted numbers', nums, mark=mark, ptr=[('first', l, 'good' if hit else 'active'), ('second', r, 'good' if hit else 'alt')])]
def pair167(s):
    a, b, t = s.numbers[s.left], s.numbers[s.right], s.target
    last = s.right == len(s.numbers) - 1
    if a + b == t:
        return f'{a} + {b} is exactly {t}. Positions are counted from 1 here, so report {s.left + 1} and {s.right + 1}.'
    if s.left == 0 and s.right == 1:
        return f'Try every pair. Hold {a} and add each later value to it, looking for {t}.'
    if s.right == s.left + 1:
        return f'Every partner for {s.numbers[s.left - 1]} failed. Start over with {a}.'
    if last:
        return f'{a} is finished too: even with {b}, the largest value, the sum is {a + b}.'
    if a + b > t:
        return f'{a + b} overshoots {t}. The list is sorted, so later partners are larger still, yet this method tries them anyway.'
    gap = t - a - b
    if gap == 1:
        return f'{a + b} misses by only 1. A slightly larger partner might do it.'
    if a == 1 and b == 6:
        return f'Still {gap} short. Move on to the next, larger partner.'
    if a == 1:
        return f'{a + b} is closer, {gap} below {t}. Keep walking right.'
    if s.right == s.left + 2:
        return f'{a} + {b} gives {a + b}, {gap} under the target.'
    return f'{a + b} is short of {t}.'
scene(167, 'brute', view=view, start='for left',
      plan=['Hold one number', 'Add each later number to it', 'Stop when the sum equals the target'],
      intro='Two of these sorted numbers add up to 14. The direct way: try every pair until one has the right sum.',
      steps=[step('if numbers[left] + numbers[right] == target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'{s.numbers[s.left]} + {s.numbers[s.right]} = {s.numbers[s.left] + s.numbers[s.right]}', say=pair167)],
      facts=lambda s: [('target', s.target, 'info')],
      outro='Found it, but the sorted order was never used: each sum was tried blindly.')

def view(s):
    nums = s.numbers
    l, r = s.left, s.right
    if l is None:
        return [array('sorted numbers', nums)]
    hit = nums[l] + nums[r] == s.target and (s._phase == 'end' or bool(s._branch))
    mark = {j: 'dim' for j in range(len(nums)) if j < l or j > r}
    mark.update({l: 'good' if hit else 'active', r: 'good' if hit else 'alt'})
    return [array('sorted numbers', nums, mark=mark, ptr=[('left', l, 'good' if hit else 'active'), ('right', r, 'good' if hit else 'alt')])]
def down167(s):
    n, t = s.numbers, s.target
    big = n[s.right + 1]
    if s.right == len(n) - 2:
        return f'Start with the ends. {n[s.left]} + {big} is {s.total}, over {t}. Even the smallest partner is too much for {big}, so {big} is in no pair.'
    return f'{n[s.left]} + {big} is {s.total}, over {t}. The other candidates for {big} are all at least {n[s.left]}, so drop {big}.'
def up167(s):
    n, t = s.numbers, s.target
    small = n[s.left - 1]
    if s.left == 1:
        return f'{small} + {n[s.right]} is {s.total}, under {t}. {n[s.right]} is the largest partner left, so {small} can never reach {t}. Drop it.'
    return f'{s.total} is still short. {small} already has the biggest partner available, so it is ruled out as well.'
scene(167, 'fast', view=view, start='while left < right',
      plan=['Start with the smallest and largest', 'Sum too big: move the right end in', 'Sum too small: move the left end in'],
      intro='Because the list is sorted, one sum tells which end is useless. Moving that end throws away a whole row of pairs at once.',
      steps=[step('right -= 1', plan=1, tone='bad', title=lambda s: f'{s.total} is too big: drop {s.numbers[s.right + 1]}', say=down167),
             step('left += 1', plan=2, tone='bad', title=lambda s: f'{s.total} is too small: drop {s.numbers[s.left - 1]}', say=up167),
             step('if total == target', plan=0, tone='good', where=lambda s: s._branch, title=lambda s: f'{s.numbers[s.left]} + {s.numbers[s.right]} = {s.total}',
                  say=lambda s: f'Exactly the target. Nothing that was dropped could have been part of an answer. Report positions {s.left + 1} and {s.right + 1}, counted from 1.')],
      facts=lambda s: [('target', s.target, 'info')],
      outro='Five sums were enough, because each miss removed one number for good.')

# ---------------------------------------------------------------- 189 Rotate Array
def view(s):
    nums = s.nums
    if s._phase == 'end':
        k = s._init.k
        return [array('nums', nums, mark={j: 'good' for j in range(k)}), chips('value in hand', [], empty='nothing')]
    if s.step is None:
        return [array('nums', nums), chips('value in hand', [], empty='nothing')]
    held = len(nums) < len(s._init.nums)
    mark = {} if held else {j: 'good' for j in range(s.step + 1)}
    return [array('nums', nums, mark=mark), chips('value in hand', [s.last] if held else [], mark={0: 'active'} if held else {}, empty='nothing')]
def lift189(s):
    if s.step == 0:
        return f'A rotation by one moves the last value to the front. Take {s.last} off the end first.'
    if s.step == 1:
        return f'Second turn: {s.last} is now at the end, so lift it off.'
    return f'Final turn. {s.last} is the last of the {s._init.k} values that belong in front.'
def drop189(s):
    if s.step == 0:
        return f'Inserting {s.last} at the front pushes all {len(s.nums) - 1} other values one place to the right.'
    if s.step == 1:
        return f'{s.last} goes ahead of {s.nums[1]}. Once again every other value shifts.'
    return f'All {s._init.k} tail values are in front in their original order, after {s._init.k} full shifts of the list.'
scene(189, 'brute', view=view, start='for step',
      plan=['Take the last value off', 'Insert it at the front', 'Repeat k times'],
      intro='Rotate right by 3: the last 3 values should wrap around to the front. The direct way: rotate by one place, three times.',
      steps=[step('last = nums.pop()', plan=0, tone='move', title=lambda s: f'Turn {s.step + 1}: lift {s.last}', say=lift189),
             step('nums.insert', plan=1, tone='good', title=lambda s: f'Turn {s.step + 1}: {s.last} goes in front', say=drop189)],
      outro=lambda s: 'Correct, but every turn shifted nearly the whole list, just to move everything by one place.')

def whole189(s):
    old, k = list(s._init.nums), s._sub
    for j in range(k + 1):
        old[j], old[-1 - j] = old[-1 - j], old[j]
    return old
def view(s):
    n, k = len(s.nums), s._init.k
    front = {j: 'info' for j in range(k)}
    back = {j: 'alt' for j in range(k, n)}
    if s._phase == 'end':
        return [array('nums', s.nums, mark={**front, **back})]
    if s._sub is not None:
        j = s._sub
        return [array('nums', whole189(s), mark={**{i: 'done' for i in range(j)}, **{n - 1 - i: 'done' for i in range(j)}, j: 'active', n - 1 - j: 'active'},
                      ptr=[('swap', j, 'active'), ('swap', n - 1 - j, 'active')])]
    if s.left is None:
        return [array('nums', s.nums)]
    a, b = s.left, s.right
    return [array('nums', s.nums, mark={**front, **back, a: 'good', b: 'good'}, ptr=[('left', a, 'good'), ('right', b, 'good')])]
def flip189(s):
    j, n, k = s._sub, len(s.nums), s._init.k
    v = whole189(s)
    if j == 0:
        return f'Reverse the whole list by swapping ends inward. {v[0]} comes to the front and {v[-1]} goes to the back.'
    if j == n // 2 - 1:
        return f'Now the {k} values that belong in front are in the first {k} places, and {v[n // 2]} stays in the middle. Both blocks read backwards.'
    return f'Next pair inward: {v[j]} and {v[n - 1 - j]} trade places.'
def block189(s):
    k, a, b = s._init.k, s.left, s.right
    x, y = s.nums[a], s.nums[b]
    if a == 0:
        return f'Turn the first {k} values back into order. Swapping the ends gives {x} then {y}, and the middle one is already right.'
    if a == k:
        return f'The same repair for the remaining {len(s.nums) - k} values: swap {y} and {x}.'
    return f'One more swap, {x} with {y}, and the back block reads in order too.'
scene(189, 'fast', view=view, start='k %= len(nums)',
      plan=['Reverse the whole list', 'Reverse the first k values', 'Reverse the remaining values'],
      intro='A rotation just swaps two blocks: the last 3 values and the rest. Reversing everything swaps the blocks at once, but flips the order inside each one.',
      steps=[step('nums.reverse()', plan=0, tone='move', expand=lambda s: range(len(s.nums) // 2),
                  title=lambda s: f'Swap {whole189(s)[len(s.nums) - 1 - s._sub]} and {whole189(s)[s._sub]}', say=flip189),
             step('nums[left], nums[right] = nums[right], nums[left]', plan=lambda s: 1 if s.left < s._init.k else 2, tone='good',
                  title=lambda s: f'Swap back {s.nums[s.right]} and {s.nums[s.left]}', say=lambda s: block189(s)),
             ],
      outro='Three reversals, a few swaps each, and no extra list. Every value moved at most twice.')

# ---------------------------------------------------------------- 36 Valid Sudoku
BOARD36 = [['5', '3', '.', '.', '7', '.', '.', '.', '.'], ['6', '.', '.', '1', '9', '5', '.', '.', '.'], ['.', '9', '8', '.', '.', '.', '.', '6', '.'],
           ['8', '.', '.', '.', '6', '.', '.', '.', '3'], ['4', '.', '.', '8', '.', '3', '.', '.', '1'], ['7', '.', '4', '.', '2', '.', '.', '.', '6'],
           ['.', '6', '.', '.', '.', '.', '2', '8', '.'], ['.', '.', '.', '4', '1', '9', '.', '.', '5'], ['.', '.', '.', '.', '8', '.', '.', '7', '9']]
example(36, {'board': BOARD36}, False)

def board36(s, mark):
    return grid('board', [['' if v == '.' else v for v in row] for row in s.board], mark=mark, blocks=3)
def unit36(s):
    """(kind, number, cells) of the row, column or box being checked."""
    if s.box_row is not None:
        b = s.box_row + s.box_col // 3
        return 'box', b, [(s.box_row + r, s.box_col + c) for r in range(3) for c in range(3)]
    if s.col is not None:
        return 'column', s.col, [(r, s.col) for r in range(9)]
    return 'row', s.row, [(s.row, c) for c in range(9)]
def view(s):
    if s.row is None:
        return [board36(s, {}), chips('digits in this group', [], empty='none yet')]
    kind, num, cells = unit36(s)
    vals = s.values
    twice = {v for v in vals if vals.count(v) > 1}
    mark = {(r, c): 'bad' if s.board[r][c] in twice else 'info' for r, c in cells}
    return [board36(s, mark), chips('digits in this group', vals, mark={i: 'bad' for i, v in enumerate(vals) if v in twice}, empty='none yet')]
def group36(s):
    kind, num, _ = unit36(s)
    vals = ', '.join(s.values)
    k = len(s.values)
    if s._branch:
        return f'This box holds 4 twice. The two copies sit in different rows and different columns, so only the box check could catch them.'
    if kind == 'row':
        if num == 0:
            return f'Collect the filled digits of the top row: {vals}. No digit repeats, so this row is fine.'
        if num == 8:
            return f'The bottom row, {vals}, passes. All nine rows are clean.'
        return f'Row {num} holds {vals}: {k} filled cells, {k} different digits.'
    if kind == 'column':
        if num == 0:
            return f'Now the columns, read top to bottom. The first gives {vals}: no repeat.'
        if num == 8:
            return f'The last column, {vals}, passes too. Rows and columns are all legal.'
        return f'Column {num} reads {vals} from the top. None of them appears twice.'
    if num == 0:
        return f'Rules also cover each 3 by 3 box. The top left box has {vals}.'
    return f'Box {num} holds {vals}: still no repeat.'
scene(36, 'brute', view=view, start='for row',
      plan=['Check every row for repeats', 'Check every column', 'Check every 3 by 3 box'],
      intro='A board is valid when no row, column or box repeats a filled digit. Empty cells are ignored. The direct way: check the 27 groups one by one, stopping at the first repeat.',
      steps=[step('if len(values) != len(set(values))', plan=lambda s: {'row': 0, 'column': 1, 'box': 2}[unit36(s)[0]], tone=lambda s: 'bad' if s._branch else 'good',
                  title=lambda s: f'{unit36(s)[0].capitalize()} {unit36(s)[1]}: ' + ('4 appears twice' if s._branch else 'no repeat'), say=group36)],
      outro='The board is invalid. All rows and then all columns were read in full, and boxes 0 to 2 as well, before box 3 showed the repeat.')

def sets36(s, mark=None):
    if s.digit is None or s.box is None or s.rows is None:
        return mapping('digits already seen', {}, side=True)
    r, c, b = s.row, s.col, s.box
    show = lambda group: ' '.join(sorted(group)) or 'none'
    return mapping('digits already seen', {f'row {r}': show(s.rows[r]), f'column {c}': show(s.cols[c]), f'box {b}': show(s.boxes[b])},
                   mark={f'box {b}': mark} if mark else None, side=True)
def view(s):
    if s.digit is None or s.box is None or s.rows is None:
        return [board36(s, {}), sets36(s)]
    r, c, d = s.row, s.col, s.digit
    done = {(y, x): 'done' for y in range(9) for x in range(9) if s.board[y][x] != '.' and (y, x) < (r, c)}
    done[r, c] = 'active'
    if s._phase == 'end' or s._bad:
        done[r, c] = 'bad'
        for y in range(9):
            for x in range(9):
                if (y, x) < (r, c) and s.board[y][x] == d and (y // 3, x // 3) == (r // 3, c // 3):
                    done[y, x] = 'bad'
    return [board36(s, done), sets36(s, 'bad' if s._bad or s._phase == 'end' else None)]
SHOWN36 = {
    (0, 0): 'Read the filled cells once, left to right, top to bottom. Each digit is noted in three places: its row, its column and its box.',
    (0, 1): 'None of this cell\'s three sets holds a 3, so it is noted. Row 0 and box 0 now share the digits 3 and 5.',
    (0, 4): 'Column 4 lies in the next box, so this 7 starts the set for box 1.',
    (1, 0): 'A new row starts its own empty set. Box 0 has 5 and 3, but no 6.',
    (1, 5): 'A 5 sits at row 0, column 0, but in another row, column and box. No rule links the two, so it is legal.',
    (3, 0): 'Row 3 opens a new band of boxes: box 3 starts here. The 8 at row 2 belongs to box 0.',
    (4, 0): 'This 4 is new to row 4, column 0 and box 3. Box 3 now remembers 8 and 4, whichever rows they came from.',
    (5, 0): '7 joins box 3 and column 0. The 7 in row 0 is far away, in a different box.',
}
def record36(s):
    if (s.row, s.col) in SHOWN36:
        return SHOWN36[s.row, s.col]
    r, c, b, d = s.row, s.col, s.box, s.digit
    had = lambda group: ', '.join(sorted(group - {d})) or 'empty'
    return f'No {d} yet in row {r} ({had(s.rows[r])}), column {c} ({had(s.cols[c])}) or box {b} ({had(s.boxes[b])}).'
def empty36(s):
    """Empty cells passed since the previous drawn cell."""
    last = (s._prev.row, s._prev.col) if s._prev and s._prev.col is not None else (-1, 8)
    cells = [(r, c) for r in range(9) for c in range(9) if last < (r, c) < (s.row, s.col)]
    return f'Empty: {cells_text(cells)}.' if cells else ''
def bad36(s):
    s.__dict__['_bad'] = True
    return True
scene(36, 'fast', view=view, start='for row',
      plan=['Read each filled cell once', 'Look in its row, column and box sets', 'Already there: invalid. Otherwise record it'],
      intro='Read the board once, keeping a set of digits for every row, column and box.',
      steps=[step('boxes[box].add(digit)', plan=2, tone='info',
                  title=lambda s: f'Row {s.row}, column {s.col}: record {s.digit}', say=record36),
             step('return False', plan=2, tone='bad', where=bad36, title=lambda s: f'{s.digit} is already in box {s.box}',
                  say=lambda s: f'Row {s.row} and column {s.col} have no {s.digit}, but box {s.box} does, from row 4, column 0. That breaks the box rule, so stop here.')],
      gap=empty36,
      facts=lambda s: [(k, f'{(n := sum(map(len, s[k])))} digit' + 's' * (n != 1), 'alt') for k in ('rows', 'cols', 'boxes')] if s.digit is not None else [],
      outro='Invalid, found in one pass as soon as the second 4 was read. The rest of the board did not matter.')

# ---------------------------------------------------------------- 438 Find All Anagrams in a String
def have438(s, lo, hi):
    part = s.s[lo:hi + 1]
    return {c: part.count(c) for c in part}
def odd438(s, lo, hi):
    """Letters the window has too many of, and letters it is missing."""
    have = have438(s, lo, hi)
    need = {c: s.p.count(c) for c in s.p}
    extra = [c for c in have if have[c] > need.get(c, 0)]
    missing = [c for c in need if have.get(c, 0) < need[c]]
    return extra, missing
quoted = lambda letters: ' and '.join(f'"{c}"' for c in letters)

def view(s):
    text, m = s.s, len(s.p)
    l = s.left
    found = list(s.answer or [])
    if s._phase == 'end':
        return [array('text', list(text), mark={i + j: 'good' for i in found for j in range(m)}), chips('window, sorted', [], empty='–'), chips('start positions found', found, side=True)]
    if l is None:
        return [array('text', list(text)), chips('window, sorted', [], empty='–'), chips('start positions found', [], side=True)]
    if s._branch and l not in found:
        found.append(l)
    tone = 'good' if s._branch else 'info'
    return [array('text', list(text), window=(l, s.right, tone), mark={j: tone for j in range(l, s.right + 1)}, ptr=[('left', l, 'info'), ('right', s.right, 'active')]),
            chips('window, sorted', sorted(text[l:s.right + 1])), chips('start positions found', found, side=True)]
def window438(s):
    l, r, part = s.left, s.right, s.s[s.left:s.right + 1]
    extra, missing = odd438(s, l, r)
    if not extra:
        if l == 0:
            return f'"{part}" sorts to "abc", the same as the pattern, so an anagram starts at position 0.'
        return f'"{part}" uses a, b and c once each. Start {l} is recorded.'
    if l == 1:
        return f'Sort the next window from scratch, although it shares "{part[:-1]}" with the last one. It has {quoted(extra)} and lacks {quoted(missing)}.'
    if l == 3:
        return f'The "e" is still here, now at the front. It takes one more slide to get rid of it.'
    if l == 7:
        return f'The last window brings in "d", another letter the pattern does not contain. No start is missed.'
    if 'e' in part:
        return f'"e" is not in the pattern, so no window containing position 3 can match. This method still sorts it to find out.'
    if len(set(part)) < len(part):
        return f'This window has a second {quoted(extra)} in place of {quoted(missing)}. The counts are wrong: no match.'
    return f'"{part}" does not sort to "abc".'
scene(438, 'brute', view=view, start='for left',
      plan=['Take each window as long as the pattern', 'Sort its letters', 'Equal to the sorted pattern: record the start'],
      intro='An anagram has the same letters in any order, so it has the same length as the pattern "abc". The direct way: sort every window of that length and compare.',
      steps=[step('if sorted(s[left:right + 1]) == target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Start {s.left}: "{s.s[s.left:s.right + 1]}" ' + ('is an anagram' if s._branch else 'is not'), say=window438)],
      outro=lambda s: f'Anagrams start at {" and ".join(map(str, s._result))}. Neighbouring windows share all but one letter, yet each was sorted anew.')

def counts438(s, lo, hi, mark=True):
    have = have438(s, lo, hi) if hi >= lo else {}
    rows, marks = [], {}
    letters = sorted(set(s.p) | set(have))
    for i, c in enumerate(letters):
        need, got = s.p.count(c), have.get(c, 0)
        rows.append([c, need, got])
        if mark:
            marks[i] = 'good' if need == got else 'bad'
    return table('letter counts', ['letter', 'need', 'window'], rows, mark=marks, side=True)
def view(s):
    text, m = s.s, len(s.p)
    found = list(s.answer or [])
    r, l = s.right, s.left
    if s._phase == 'end':
        return [array('text', list(text), mark={i + j: 'good' for i in found for j in range(m)}), counts438(s, len(text) - m, len(text) - 1, mark=False), chips('start positions found', found)]
    if r is None:
        return [array('text', list(text)), counts438(s, 0, -1, mark=False), chips('start positions found', [])]
    if s._branch and l not in found:
        found.append(l)
    tone = 'good' if s._branch else 'info'
    return [array('text', list(text), window=(l, r, tone), mark={j: tone for j in range(l, r + 1)}, ptr=[('left', l, 'info'), ('right', r, 'active')]),
            counts438(s, l, r), chips('start positions found', found)]
def slide438(s):
    l, r, text = s.left, s.right, s.s
    new = text[r]
    extra, missing = odd438(s, l, r)
    if r == 0:
        return f'Grow the window one letter at a time, keeping a count of what is inside. "{new}" is one of the three letters needed.'
    if r == 1:
        return f'"{new}" goes in. The window is still shorter than the pattern, so it cannot match yet.'
    if r == 2:
        return f'The window reaches length 3, and every count agrees with the need. An anagram starts at position 0.'
    old = text[l - 1]
    move = f'"{new}" comes in and "{old}" goes out'
    if new == old:
        if l == 2:
            return f'{move}. The counts do not change at all, so it still does not match.'
        return f'Again the entering and leaving letter are the same, "{new}". The "e" remains, so this cannot match.'
    if s._branch:
        return f'{move}. Every count is exact again: start {l} is an answer.'
    if new == 'e':
        return f'{move}. No "e" is needed, so nothing can match until it has left the window.'
    if old == 'e':
        return f'{move}. The stray letter is finally gone, but there is now one "{extra[0]}" too many.'
    if 'e' in text[l:r + 1]:
        return f'{move}. "e" is still inside, so only two counts had to be updated to see this fails.'
    return f'{move}. Too many {quoted(extra)}, not enough {quoted(missing)}.'
scene(438, 'fast', view=view, start='left = 0',
      plan=['Let one new letter in on the right', 'Too long? Let one letter out on the left', 'Counts equal the need: record the start'],
      intro='Sorting repeats work, because the next window swaps just one letter out and one in. Keep a count of the letters inside, and update just the one entering and the one leaving.',
      steps=[step('if right - left + 1 == len(p) and counts == required', plan=lambda s: 2 if s._branch else 0 if s.right < len(s.p) else 1,
                  tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'Window "{s.s[s.left:s.right + 1]}"' + (': match' if s._branch else ''), say=slide438)],
      gap=lambda s: f'First the pattern "{s.p}" is counted, one letter at a time. Those counts are the need.',
      outro=lambda s: f'The answer is {s._result}. Each letter entered once and left at most once, however long the pattern is.')

# ---------------------------------------------------------------- 525 Contiguous Array
def view(s):
    nums = s.nums
    best = s.max_length or 0
    if s._phase == 'end' or s.right is None:
        mark = {}
        if s._phase == 'end':
            mark = {j: 'good' for j in range(len(nums)) if best525(nums)[0] <= j <= best525(nums)[1]}
        return [array('bits', nums, mark=mark)]
    l, r = s.left, s.right
    return [array('bits', nums, window=(l, r, 'good' if s.balance == 0 else 'info'), mark={j: 'info' if nums[j] else 'alt' for j in range(l, r + 1)}, ptr=[('from', l, 'info'), ('to', r, 'active')])]
def best525(nums):
    spans_ = [(j - i + 1, -i, i, j) for i in range(len(nums)) for j in range(i, len(nums)) if 2 * sum(nums[i:j + 1]) == j - i + 1]
    top = max(spans_)
    return top[2], top[3]
def found525(s):
    l, r, bal = s.left, s.right, s.balance
    n = r - l + 1
    bit = s.nums[r]
    before = s._prev.max_length or 0
    if bal != 0:
        if l == r:
            return f'Start {l} with a fresh balance. The {bit} at position {r} makes it {fmt(bal)}.'
        old = bal - (1 if bit else -1)
        return f'Take in the {bit} at position {r}: balance {fmt(old)} → {fmt(bal)}. Positions {l} to {r} do not balance.'
    if before == 0:
        return f'Every start is stretched rightward, counting ones minus zeros. Here they cancel for the first time: length {n}.'
    if n > before:
        return f'{n // 2} zeros and {n // 2} ones: longer than {before}, so {n} is the new longest.'
    if n == before:
        return f'Positions {l} to {r} balance too, but length {n} only ties the longest.'
    return f'Positions {l} to {r} balance, yet length {n} is shorter than {before}.'
scene(525, 'brute', view=view, start='for left',
      plan=['Start a stretch at every position', 'Extend it, adding +1 for a 1 and −1 for a 0', 'Balance zero: equal zeros and ones'],
      intro='Find the longest stretch with as many zeros as ones. The direct way: try every stretch and keep a running balance for each start.',
      steps=[step('if balance == 0', plan=lambda s: 0 if s.left == s.right else 1, tone='info', where=lambda s: not s._branch,
                  title=lambda s: f'Positions {s.left} to {s.right}: balance {fmt(s.balance)}', say=found525),
             step('max_length = max', plan=2, tone=lambda s: 'good' if s.max_length > (s._prev.max_length or 0) else 'info',
                  title=lambda s: f'Positions {s.left} to {s.right}: balance 0', say=found525)],
      outro=lambda s: f'The longest balanced stretch has length {s._result}. All 28 stretches were added up, including several balanced ones that never beat the longest.')

def history525(nums, upto):
    out, b = [0], 0
    for x in nums[:upto + 1]:
        b += 1 if x else -1
        out.append(b)
    return out
def view(s):
    nums, i = s.nums, s.index
    n = len(nums)
    first = s.first_index if s.first_index is not None else {}
    shown = -1 if i is None else i
    hist = history525(nums, shown) + [''] * (n - 1 - shown)
    heads = ['start'] + list(range(n))
    mark, hm = {}, {}
    if s._phase == 'end':
        a, b = best525(nums)
        mark = {j: 'good' for j in range(a, b + 1)}
    elif i is not None:
        j = first[s.balance]
        if j < i:
            mark = {k: 'good' for k in range(j + 1, i + 1)}
            hm = {j + 1: 'good', i + 1: 'good'}
        else:
            mark = {i: 'active'}
            hm = {i + 1: 'active'}
    return [array('bits', nums, mark=mark, ptr=[('now', i, 'active')] if i is not None and s._phase != 'end' else []),
            array('balance after each position', hist, mark=hm, index=True, heads=heads),
            mapping('Where each balance was first seen', first, key=lambda b: b if isinstance(b, str) else f'balance {fmt(b)}', value=lambda j: 'start' if j == -1 else f'position {j}', mark={s.balance: 'good' if i is not None and first.get(s.balance) != i else 'active'} if i is not None and s._phase != 'end' else {})]
def place525(j):
    return 'the start' if j == -1 else f'position {j}'
def new525(s):
    b, i = s.balance, s.index
    if i == 0:
        return f'A 0 takes the balance from 0 to {fmt(b)}. That value is new, so note where it first appeared. Balance 0 is already noted as "before position 0".'
    return f'Balance {fmt(b)} has never occurred before, so nothing to pair it with. Remember position {i} for it.'
def seen525(s):
    b, i = s.balance, s.index
    j = s.first_index[b]
    n = i - j
    before = s._prev.max_length or 0
    if j == -1 and before == 0:
        return f'The balance is 0, as it was at the start. So everything since then cancels out: {n} values with equal zeros and ones.'
    if b == 0:
        return f'Back to balance 0 once more. From the very start through position {i} is balanced, length {n}.'
    if n > before:
        return f'Balance {fmt(b)} first stood at {place525(j)}. The values after it add up to zero: length {n} beats {before}.'
    return f'Balance {fmt(b)} again. Measure from its first place, {place525(j)}, not a later one: that gives the longest stretch, here {n}.'
scene(525, 'fast', view=view, start='for index',
      plan=['Add +1 for a 1 and −1 for a 0', 'New balance: remember where it first appeared', 'Seen balance: the stretch between is balanced'],
      intro='Keep one running balance. If it has the same value at two places, the values between added nothing in total: equal zeros and ones.',
      steps=[step('first_index[balance] = index', plan=1, tone='info', title=lambda s: f'New balance {fmt(s.balance)}', say=new525),
             step('max_length = max', plan=2, tone='good', title=lambda s: f'Balance {fmt(s.balance)} seen before: length {s.index - s.first_index[s.balance]}', say=seen525)],
      outro=lambda s: f'The answer is {s._result}. One pass, and only the first position of each balance had to be stored.')

# ---------------------------------------------------------------- 713 Subarray Product Less Than K
example(713, {'nums': [10, 5, 2, 6, 30], 'k': 100}, 9)

def view(s):
    nums = s.nums
    if s.right is None or s._phase == 'end':
        return [array('nums', nums)]
    l, r = s.left, s.right
    ok = s.product < s.k
    tone = 'good' if ok else 'bad'
    return [array('nums', nums, window=(l, r, tone), mark={j: tone for j in range(l, r + 1)}, ptr=[('from', l, 'info'), ('to', r, 'active')])]
def grow713(s):
    l, r, p = s.left, s.right, s.product
    v = s.nums[r]
    if s._branch:
        if l == 0:
            return f'The product reaches {p}, which is not below {s.k}. Longer stretches from here only grow, so stop for this start.'
        if r == len(s.nums) - 1 and l == 1:
            return f'Adding {v} gives {p}, far past {s.k}. Start {l} is finished.'
        return f'{p} is too big. Nothing longer from position {l} can work.'
    if l == r:
        return f'{v} alone is below {s.k}: one more stretch.' if l else f'Count every stretch with a product below {s.k}. {v} alone qualifies.'
    if r == l + 1:
        return f'{s.nums[l]} × {v} = {p}, still below {s.k}, so it counts.'
    return f'Times {v} makes {p}. All {r - l + 1} values together still qualify.'
scene(713, 'brute', view=view, start='for left',
      plan=['Start at each position', 'Multiply rightward, counting each product below k', 'Stop once the product reaches k'],
      intro='Count the stretches whose product is below 100. The direct way: from every start, keep multiplying to the right while the product stays small.',
      steps=[step('total += 1', plan=1, tone='good', title=lambda s: f'Positions {s.left} to {s.right}: product {s.product}', say=grow713),
             step('if product >= k', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Positions {s.left} to {s.right}: product {s.product}', say=grow713)],
      facts=lambda s: [('k', s.k, 'info')],
      outro=lambda s: f'There are {s._result} such stretches. Each start multiplied the same numbers again from 1.')

def view(s):
    nums = s.nums
    if s.right is None or s._phase == 'end':
        return [array('nums', nums)]
    l, r = s.left, s.right
    tone = 'good' if s.product < s.k else 'bad'
    return [array('nums', nums, window=(l, r, tone), mark={**{j: 'dim' for j in range(l)}, **{j: tone for j in range(l, r + 1)}}, ptr=[('left', l, 'info'), ('right', r, 'active')])]
def enter713(s):
    r, v, p = s.right, s.number, s.product
    if r == 0:
        return f'Keep one window whose product stays below {s.k}. It starts by taking in {v}.'
    if p >= s.k:
        return f'With {v} the product is {p}, not below {s.k}. Values must leave from the left until it fits again.'
    return f'{v} fits: the product becomes {p}.'
def drop713(s):
    gone = s.nums[s.left - 1]
    if s.product >= s.k:
        return f'Dividing out {gone} leaves {s.product}, still too big. Drop another.'
    if s.left == s.right:
        return f'Even {gone} had to go. Only {s.nums[s.right]} remains, and {s.product} is below {s.k}.'
    return f'Without {gone} the product is {s.product}. That is below {s.k}, so the window is valid again.'
def count713(s):
    l, r = s.left, s.right
    n = r - l + 1
    ends = s.nums[r]
    if r == 0:
        return f'One stretch ends here: {ends} by itself.'
    if n == 1:
        return f'Only {ends} by itself can end at position {r}.'
    if r == 1:
        return f'Every stretch ending at {ends} inside the window is small enough. There are {n}, one per possible start.'
    if l == 0:
        return f'No start was lost by taking in {ends}, so {n} more stretches qualify, ending here.'
    if r == 2:
        return f'Only starts from position {l} on still work: {n} stretches. Anything starting earlier would include the dropped 10.'
    return f'The window holds {n} values, so {n} new stretches end at {ends}.'
scene(713, 'fast', view=view, start='for right',
      plan=['Multiply in the next value', 'Too big? Divide out values from the left', 'Count one stretch per start in the window'],
      intro='All values are positive, so dropping one from the left only lowers the product. A single window can therefore slide forward without ever going back.',
      steps=[step('product *= number', plan=0, tone=lambda s: 'bad' if s.product >= s.k else 'info', title=lambda s: f'Take in {s.number}: product {s.product}', say=enter713),
             step('left += 1', plan=1, tone='move', title=lambda s: f'Drop {s.nums[s.left - 1]}', calc=lambda s: f'{s.product * s.nums[s.left - 1]} ÷ {s.nums[s.left - 1]} = {s.product}', say=drop713),
             step('total += right - left + 1', plan=2, tone='good', title=lambda s: f'Count {s.right - s.left + 1} ending at position {s.right}', say=count713)],
      outro=lambda s: f'The answer is {s._result}. Each value entered once and left at most once.')

# ---------------------------------------------------------------- 567 Permutation in String
def view(s):
    text, l = s.s2, s.left
    if l is None:
        return [array('text to search', list(text)), chips('pattern, sorted', sorted(s.s1)), chips('window, sorted', [], empty='–')]
    hit = s._phase == 'end' or bool(s._branch)
    tone = 'good' if hit else 'info'
    return [array('text to search', list(text), window=(l, s.right, tone), mark={j: tone for j in range(l, s.right + 1)}, ptr=[('left', l, 'info'), ('right', s.right, 'active')]),
            chips('pattern, sorted', sorted(s.s1)), chips('window, sorted', sorted(text[l:s.right + 1]), mark={0: 'good', 1: 'good'} if hit else {})]
def look567(s):
    part = s.s2[s.left:s.right + 1]
    if s._branch:
        return f'"{part}" is "{s.s1}" in another order. One hit is enough, so stop here with True.'
    if s.left == 0:
        return f'A permutation of "{s.s1}" is 2 letters long. Sort the first 2 letters of the text: neither is "a" or "b".'
    if set(part) & set(s.s1):
        return f'One letter of "{part}" now belongs to the pattern, but "{[c for c in part if c not in s.s1][0]}" does not.'
    return f'Slide one place. "{part}" again holds no "a" or "b".'
scene(567, 'brute', view=view, start='for left',
      plan=['Cut a piece as long as the pattern', 'Sort it', 'Same as the sorted pattern: answer True'],
      intro='Does the text contain "ab" or "ba" anywhere? In general: any rearrangement of the pattern. The direct way: sort each piece of that length and compare.',
      steps=[step('if sorted(s2[left:right + 1]) == target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Piece "{s.s2[s.left:s.right + 1]}"', say=look567)],
      outro='True. But every piece was copied and sorted, even though neighbouring pieces differ by only two letters.')

def word567(n): return 'ok' if n == 0 else f'{n} missing' if n > 0 else f'{-n} extra'
def owed567(s, lo, hi):
    part = s.s2[lo:hi + 1]
    letters = sorted(set(s.s1)) + [c for c in dict.fromkeys(part) if c not in s.s1]
    return {c: s.s1.count(c) - part.count(c) for c in letters}
def view(s):
    text, l, r = s.s2, s.left, s.right
    if r is None:
        return [array('text to search', list(text)), mapping('What the window still needs', {c: word567(v) for c, v in owed567(s, 0, -1).items()}, side=False)]
    owed = owed567(s, l, r)
    hit = s._phase == 'end' or bool(s._branch)
    tone = 'good' if hit else 'info'
    return [array('text to search', list(text), window=(l, r, tone), mark={j: tone for j in range(l, r + 1)}, ptr=[('left', l, 'info'), ('right', r, 'active')]),
            mapping('What the window still needs', {c: word567(v) for c, v in owed.items()}, mark={c: 'good' if v == 0 else 'bad' if v < 0 else 'active' for c, v in owed.items()}, side=False)]
def step567(s):
    l, r, text = s.left, s.right, s.s2
    new = text[r]
    if r == 0:
        return f'The window needs one "a" and one "b". "{new}" is neither of them, so it is one letter too many.'
    if r == 1:
        return f'"{new}" is extra too. The window now has full length, but "a" and "b" are both missing.'
    old = text[l - 1]
    if s._branch:
        return f'"{new}" comes in as "{old}" leaves. Nothing is missing and nothing is extra, so the window uses exactly the pattern\'s letters.'
    if new in s.s1:
        return f'"{new}" enters, and it is a letter we need. "{old}" leaves, so it is no longer extra.'
    return f'"{old}" leaves and "{new}" enters. Still no "a" or "b", so both are missing.'
scene(567, 'fast', view=view, start='left = 0',
      plan=['Take in the next letter', 'Window too long? Release the oldest', 'Nothing missing or extra: True'],
      intro='Slide a window as long as the pattern and note which letters it still misses and which are extra. It matches when nothing is missing and nothing is extra.',
      steps=[step('if right - left + 1 == len(s1) and counts == required', plan=lambda s: 2 if s._branch else 0 if s.right < len(s.s1) else 1,
                  tone=lambda s: 'good' if s._branch else 'info', title=lambda s: f'Window "{s.s2[s.left:s.right + 1]}"' + (': it matches' if s._branch else ''), say=step567)],
      gap=lambda s: f'First the pattern "{s.s1}" is counted, one letter at a time. Those counts are what the window needs.',
      outro=lambda s: f'True, found after reading {s.right + 1} of {len(s.s2)} letters. Each slide changed just two counts.')

# ---------------------------------------------------------------- 152 Maximum Product Subarray
example(152, {'nums': [2, -5, 0, 3, -2, -4]}, 24)

def view(s):
    nums, l, r = s.nums, s.left, s.right
    if s._phase == 'end':
        return [array('nums', nums, mark={j: 'good' for j in range(3, 6)}), chips('products from this start', [], empty='–')]
    if l is None or r is None:
        return [array('nums', nums), chips('products from this start', [], empty='–')]
    prods, p = [], 1
    for x in nums[l:r + 1]:
        p *= x
        prods.append(p)
    best = max(prods)
    return [array('nums', nums, window=(l, r, 'info'), mark={j: 'info' for j in range(l, r + 1)}, ptr=[('left', l, 'info'), ('right', r, 'active')]),
            chips('products from this start', [fmt(x) for x in prods], mark={prods.index(best): 'good'} if best == s.max_product else {})]
def note152(s):
    return s.max_product > s._prev.max_product if s._prev and s._prev.max_product is not None else s.max_product > s.nums[0]
def brute152(s):
    l, r, p, best = s.left, s.right, s.product, s.max_product
    x = s.nums[r]
    tail = f' A new best: {best}.' if note152(s) else f' The best stays {best}.'
    if l == r:
        if l == 0:
            return f'Multiply rightward from position 0 and check every product. The first one is just {x}.'
        return f'Start {l}: the product begins again, holding only {fmt(x)}.' + tail
    old = math.prod(s.nums[l:r])
    if x == 0:
        return f'The 0 at position {r} wipes the product out, and it stays 0 for every later end from start {l}.' + tail
    if old == 0:
        if r == len(s.nums) - 1:
            return f'Start {l} runs out here. Every end from the zero onward gave 0.' + tail
        if x < 0:
            return f'Even a negative like {fmt(x)} cannot revive it, since 0 times anything is 0.' + tail
        return f'Times {fmt(x)} is still 0: once a zero is inside, nothing can lift the product.' + tail
    if old < 0 and x < 0:
        return f'Two negatives make a positive: {fmt(old)} × {fmt(x)} = {p}.' + tail
    return f'One more value, {fmt(x)}, turns the product from {fmt(old)} into {fmt(p)}.' + tail
scene(152, 'brute', view=view, start='for left',
      plan=['Start at each position', 'Multiply rightward one value at a time', 'Keep the largest product seen'],
      intro='Find the largest product of a contiguous stretch. Negatives and zeros mean a small product can later become large. The direct way: try every stretch.',
      steps=[step('max_product = max(max_product, product)', plan=lambda s: 2 if note152(s) else 0 if s.left == s.right else 1, tone=lambda s: 'good' if note152(s) else 'info',
                  title=lambda s: f'Positions {s.left} to {s.right}: product {fmt(s.product)}', say=brute152)],
      outro=lambda s: f'The largest product is {s._result}. All 21 stretches were multiplied, restarting from 1 for each start.')

def rows152(nums, upto):
    hi = lo = nums[0]
    his, los, src = [hi], [lo], [(None, None)]
    for i in range(1, upto + 1):
        x = nums[i]
        cands = [(x, None), (hi * x, (1, i - 1)), (lo * x, (2, i - 1))]
        a = max(cands, key=lambda c: c[0])
        b = min(cands, key=lambda c: c[0])
        hi, lo = a[0], b[0]
        his.append(hi)
        los.append(lo)
        src.append((a[1], b[1]))
    return his, los, src
def view(s):
    nums, i = s.nums, s.index
    n = len(nums)
    upto = 0 if i is None else i
    his, los, src = rows152(nums, upto)
    pad = [None] * (n - len(his))
    mark, arrows = {(0, upto): 'active'}, []
    if s._phase == 'end':
        mark = {(1, his.index(max(his))): 'good'}
    elif i is not None:
        a, b = src[i]
        mark.update({(1, i): 'good', (2, i): 'alt'})
        if a:
            arrows.append((a, (1, i), 'good'))
        if b:
            arrows.append((b, (2, i), 'alt'))
    return [grid('best and worst product ending at each position', [nums, his + pad, los + pad], mark=mark, arrows=arrows, rows_head=['value', 'largest', 'smallest'], cols_head=range(n))]
def pick152(s):
    i, x = s.index, s.number
    pm, pn = s.previous_max, s.previous_min
    hi, lo = s.current_max, s.current_min
    if i == 1:
        return 'Either start fresh at −5, or extend: 2 × −5 = −10. The largest is −5. Keep −10 too, since another negative could turn it into a big positive.'
    if x == 0:
        return 'Anything times 0 is 0, so both become 0. No stretch across this position can ever be positive.'
    if i == 3:
        return f'After the zero, extending gives only 0. Starting fresh at {x} is better: the run restarts here.'
    if i == 4:
        return f'The choices are −2 alone, 3 × −2 = −6, and 0 × −2 = 0. Largest is 0; smallest is −6, a bad-looking value worth keeping.'
    return f'The turn: the smallest, {fmt(pn)}, times {fmt(x)} is {hi}. The worst product ending before has just become the best.'
scene(152, 'fast', view=view, start='for index',
      plan=['Either start fresh or extend the previous run', 'Keep both the largest and the smallest', 'Track the best largest value'],
      intro='For each position keep two products of stretches ending there: the largest and the smallest. A negative value swaps their roles, so both are needed. At position 0 both are just the first value.',
      steps=[step('max_product = max(max_product, current_max)', plan=lambda s: 2 if s.index == len(s.nums) - 1 else 1 if s.number < 0 else 0,
                  tone=lambda s: 'good' if s.number != 0 else 'bad', title=lambda s: f'Position {s.index}: largest {fmt(s.current_max)}, smallest {fmt(s.current_min)}', say=pick152)],
      outro=lambda s: f'The answer is {s._result}. One pass with two numbers carried along replaced all the restarts.')

# ---------------------------------------------------------------- 73 Set Matrix Zeroes
M73 = [[1, 2, 3, 0, 5], [6, 7, 8, 9, 1], [2, 0, 3, 4, 0], [6, 7, 8, 9, 2]]
example(73, {'matrix': M73}, [[0, 0, 0, 0, 0], [6, 0, 8, 0, 0], [0, 0, 0, 0, 0], [6, 0, 8, 0, 0]])

def view(s):
    mx = s.matrix
    orig = s._init.matrix
    mark = {(r, c): 'bad' if orig[r][c] == 0 else 'done' for r in range(len(mx)) for c in range(len(mx[0])) if mx[r][c] == 0}
    if s._phase == 'step' and s.row is not None and len(mx) > s.row and s._branch is None:
        mark.update({(s.row, c): 'active' for c in range(len(mx[0])) if mx[s.row][c] == 0 and orig[s.row][c] != 0})
    return [grid('matrix', mx, mark=mark), chips('rows that had a zero', sorted(s.zero_rows or []), side=True), chips('columns that had a zero', sorted(s.zero_cols or []), side=True)]
def last73(s):
    """True on the final cell written in a row."""
    n = len(s.matrix[0])
    return s.col == (n - 1 if s.row in s.zero_rows else max(s.zero_cols))
def note73(s):
    r, c = s.row, s.col
    k = len(s.zero_cols)
    if k == 1:
        return f'First find every original zero, before changing anything. Otherwise new zeros would spread and clear far too much.'
    if k == 2:
        return f'Another zero. Row {r} and column {c} must be cleared too, so both numbers are noted.'
    return f'Row {r} is already listed, so only column {c} is new.'
def scan73(s):
    """Note for the passes between drawn frames of the two-list version."""
    orig = s._init.matrix
    every = [(r, c) for r in range(len(orig)) for c in range(len(orig[0]))]
    if s.matrix == orig:
        p = s._prev
        last = (p.row, p.col) if p and p.col is not None else (-1, 0)
        cells = [x for x in every if last < x < (s.row, s.col)]
        return f'Checked and not zero: {cells_text(cells)}.' if cells else ''
    if s.row == 0:
        return 'Row 3 is scanned too and holds no zero. Then clearing starts, one cell at a time.'
    return f'Row {s.row} is walked one cell at a time; this step shows it finished.'
def wipe73(s):
    r = s.row
    if r == 0:
        return 'Now rewrite the matrix. Row 0 had a zero, so the whole row becomes zeros.'
    if r in s.zero_rows:
        return f'Row {r} is listed, so every cell in it is cleared.'
    if r == 1:
        return f'Row {r} had no zero of its own. Only the cells in the listed columns are cleared; the others keep their values.'
    return f'The last row follows the same columns as row 1: 6 and 8 survive.'
scene(73, 'brute', view=view, start='for row',
      plan=['Record which rows and columns hold a zero', 'Then clear every cell in those rows or columns'],
      intro='Every row and column that contains a 0 must become all zeros. The direct way: first write down which ones, then clear them.',
      steps=[step('zero_cols.add(col)', plan=0, tone='info', title=lambda s: f'Zero at row {s.row}, column {s.col}', say=note73),
             step('matrix[row][col] = 0', plan=1, tone='move', where=last73, title=lambda s: f'Clear row {s.row}' if s.row in s.zero_rows else f'Row {s.row}: clear listed columns', say=wipe73)],
      gap=scan73,
      outro='Done. The two lists needed extra memory for up to every row and column. The matrix itself can hold those notes.')

def flags73(s):
    out = {}
    if s.first_row_zero is not None:
        out['row 0 had a zero'] = 'yes' if s.first_row_zero else 'no'
    if s.first_col_zero is not None:
        out['column 0 had a zero'] = 'yes' if s.first_col_zero else 'no'
    return mapping('remembered apart', out, side=True, arrow=':')
def view(s):
    mx, orig = s.matrix, s._init.matrix
    R, C = len(mx), len(mx[0])
    mark = {}
    for r in range(R):
        for c in range(C):
            if mx[r][c] == 0:
                if orig[r][c] == 0:
                    mark[r, c] = 'bad'
                elif (r == 0 or c == 0) and s._phase != 'end':
                    mark[r, c] = 'alt'
                else:
                    mark[r, c] = 'done'
    if s._phase == 'step' and s.row is not None and s.col is not None and s._marking:
        mark[s.row, s.col] = 'active'
    return [grid('matrix (top row and left column hold the notes)', mx, mark=mark), flags73(s)]
def marking73(s):
    # The final top-row loop runs the same statement: keep only real inner zeros.
    if s._init.matrix[s.row][s.col] != 0: return False
    s.__dict__['_marking'] = True
    return True
def mark73(s):
    r, c = s.row, s.col
    if c == 1:
        return f'Instead of a list, write the note in the matrix: clear the first cell of row {r} and the top cell of column {c}.'
    return f'Row {r} is already flagged at its left edge. The new note is the 0 at the top of column {c}.'
def inner73(s):
    r = s.row
    if r == 1:
        return f'Now read the notes. Row {r} is not flagged, but columns 1, 3 and 4 are, so those three cells become 0.'
    if r == 2:
        return f'Row {r} is flagged at its left edge, so every inner cell in it becomes 0.'
    return f'Row {r} is not flagged. Only the flagged columns are cleared, leaving 8 in column 2.'
def last_inner73(s):
    mx = s.matrix
    cols = [c for c in range(1, len(mx[0])) if mx[s.row][0] == 0 or mx[0][c] == 0]
    return s.col == cols[-1]
def notes73(s):
    orig = s._init.matrix
    inner = [(r, c) for r in range(1, len(orig)) for c in range(1, len(orig[0]))]
    if s._marking:
        last = (s._prev.row, s._prev.col) if s._prev and s._prev.col is not None else (0, 0)
        cells = [x for x in inner if last < x < (s.row, s.col)]
        return f'Checked, no zero: {cells_text(cells)}.' if cells else ''
    if any(src.startswith('for col in range(n):') for src, _ in s._gap):
        return 'Row 0 is cleared one cell at a time, columns 0 to 4.'
    if s.row == 1:
        return 'Row 3 has no zero to note. Clearing then visits the inner cells one by one.'
    return f'Row {s.row} is walked from column 1 to 4; this step shows it finished.'
scene(73, 'fast', view=view, start='m, n =',
      plan=['Remember if row 0 or column 0 had a zero', 'Note inner zeros in row 0 and column 0', 'Clear inner cells using those notes', 'Clear row 0 and column 0 last'],
      intro='The first row and first column can serve as the two note lists. Their own zeros must be remembered first, because the notes will overwrite them.',
      steps=[step('first_row_zero =', plan=0, tone='info', title='Check the top row first', say='It already has a zero. Remember that now, since notes written there later would look exactly the same.'),
             step('first_col_zero =', plan=0, tone='info', title='Check the left column', say='No zero there, so column 0 will only change where a row note asks for it.'),
             step('matrix[0][col] = 0', plan=1, tone='move', where=marking73, title=lambda s: f'Zero at row {s.row}, column {s.col}: leave notes', say=mark73),
             step('matrix[row][col] = 0', plan=2, tone='move', where=last_inner73, title=lambda s: f'Apply the notes to row {s.row}', say=inner73),
             step('if first_col_zero', plan=3, tone='good', before=True, title='Finally the top row',
                  say='The notes have all been read, so the top row can be cleared. Column 0 had no zero of its own and stays as it is.')],
      gap=notes73,
      facts=lambda s: [(k, s[k], 'info') for k in ('first_row_zero', 'first_col_zero')],
      outro='Same result with only two yes or no values of extra memory. Order mattered: notes first, the inner cells next, the edges last.')

# ---------------------------------------------------------------- 54 Spiral Matrix
example(54, {'matrix': [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]}, [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7])

def taken54(s, new, ahead=None, label='matrix · green = taken'):
    got = list(s.answer or [])
    where = {v: (r, c) for r, row in enumerate(s.matrix) for c, v in enumerate(row)}
    old = len(got) - new
    mark = {where[v]: 'done' if i < old else 'good' for i, v in enumerate(got)}
    if ahead: mark[ahead] = 'active'
    return [grid(label, s.matrix, mark=mark), chips('collected, in order', got, mark={i: 'good' for i in range(old, len(got))}, empty='nothing yet')]
def fresh54(s):
    before = len(s._prev.answer or []) if s._prev else 0
    return list(s.answer or [])[before:]
def view(s):
    left = s._phase == 'step' and len(s.answer) < len(s.matrix) * len(s.matrix[0])
    return taken54(s, 0 if s._phase != 'step' else len(fresh54(s)), (s.row, s.col) if left else None, 'matrix · green = taken, orange = next cell')
HEADING = ['right', 'down', 'left', 'up']
MOVES = [(0, 1), (1, 0), (0, -1), (-1, 0)]
def turned54(s):
    return s.direction != ((s._prev.direction or 0) if s._prev else 0)
def cell54(s):
    v = fresh54(s)[0]
    before = (s._prev.direction or 0) if s._prev else 0
    r, c = next((r, c) for r, row in enumerate(s.matrix) for c, x in enumerate(row) if x == v)
    ahead = (r + MOVES[before][0], c + MOVES[before][1])
    inside = 0 <= ahead[0] < len(s.matrix) and 0 <= ahead[1] < len(s.matrix[0])
    old, new = HEADING[before], HEADING[s.direction]
    if len(s.answer) == len(s.matrix) * len(s.matrix[0]):
        return f'{v} is cell {len(s.answer)} of {len(s.answer)}. Every cell has been taken, so the walk stops.'
    if turned54(s):
        if inside:
            return f'Take {v}. Ahead is {s.matrix[ahead[0]][ahead[1]]}, already taken, so turn clockwise and head {new}.'
        return f'Take {v}. One more step {old} would leave the matrix, so turn clockwise and head {new}.'
    return f'Take {v}. The next cell {old}, holding {s.matrix[ahead[0]][ahead[1]]}, is free, so keep going.'
scene(54, 'brute', view=view, start='for step',
      plan=['Walk one cell at a time, noting visited cells', 'Turn right at an edge or a visited cell', 'Stop after every cell is taken'],
      intro='Read the matrix in a clockwise spiral. The direct way: walk like a robot, and turn whenever the next cell is outside or already visited.',
      steps=[step('col += delta_col', plan=lambda s: 2 if len(s.answer) == 12 else 1 if turned54(s) else 0, tone=lambda s: 'move' if turned54(s) else 'info',
                  title=lambda s: f'Take {fresh54(s)[0]}', say=cell54)],
      outro='The order is right, but it needed a visited set as big as the matrix.')

def view(s):
    return taken54(s, 0 if s._phase != 'step' else len(fresh54(s)))
def box54(top, bottom, left, right):
    rows = f'row {top}' if top == bottom else f'rows {top} to {bottom}'
    return f'{rows}, columns {left} to {right}'
def top54(s):
    v = fresh54(s)[0]
    if s.col < s.right:
        if s.top:
            return f'Second lap, on the inner rectangle: its top side starts with {v}.'
        return f'Read the top side of the rectangle from left to right: {v}.' if s.col == s.left else f'Still along the top row: {v} comes next.'
    if s.top + 1 > s.bottom:
        return f'{v} ends this top side. Dropping the row puts the top edge below the bottom edge.'
    return f'{v} ends the top side, so drop that row. Left to read: {box54(s.top + 1, s.bottom, s.left, s.right)}.'
def right54(s):
    v = fresh54(s)[0]
    if s.row < s.bottom:
        return f'Now go down the right column, starting with {v}.'
    return f'{v} ends the right column. Pull the right edge in: {box54(s.top, s.bottom, s.left, s.right - 1)}.'
def bottom54(s):
    v = fresh54(s)[0]
    if s.col == s.right:
        return f'A row is still left, so read the bottom side backwards, from {v}.'
    if s.col > s.left:
        return f'Carry on leftward along the bottom: {v}.'
    return f'{v} ends the bottom side. Remaining: {box54(s.top, s.bottom - 1, s.left, s.right)}.'
def left54(s):
    return f'Climb the left column for {fresh54(s)[0]}. That closes the first lap, leaving {box54(s.top, s.bottom, s.left + 1, s.right)}.'
side54 = lambda name: (lambda s: f'{name} side: {fresh54(s)[0]}')
scene(54, 'fast', view=view, start='while top',
      plan=['Read the top side, then pull the top in', 'Read the right side, then pull it in', 'Bottom side, only if a row remains', 'Left side, only if a column remains'],
      intro='The unread part is always a rectangle. Keep its four edges, peel off one side at a time and shrink that edge. No visited set is needed.',
      steps=[step('answer.append(matrix[top][col])', plan=0, tone='move', title=side54('Top'), say=top54),
             step('answer.append(matrix[row][right])', plan=1, tone='move', title=side54('Right'), say=right54),
             step('answer.append(matrix[bottom][col])', plan=2, tone='move', title=side54('Bottom'), say=bottom54),
             step('answer.append(matrix[row][left])', plan=3, tone='move', title=side54('Left'), say=left54),
             step('if top <= bottom', plan=2, tone='bad', where=lambda s: not s._branch, title='No bottom side left',
                  say='No cells were left for the right side, yet its edge still moved in. The top is now below the bottom; without this check, 6 would be read again.')],
      outro='All 12 values in spiral order, using only four edge numbers besides the output.')

# ---------------------------------------------------------------- 74 Search a 2D Matrix
def view(s):
    mx = s.matrix
    n = len(mx[0])
    mark = {}
    if s.row is not None:
        for r in range(s.row + 1):
            for c in range(n if r < s.row else s.col):
                mark[r, c] = 'dim'
        mark[s.row, s.col] = 'good' if mx[s.row][s.col] == s.target else 'active'
    return [grid('matrix', mx, mark=mark)]
scene(74, 'brute', view=view, start='for row',
      plan=['Read cells row by row', 'Stop when the value is the target'],
      intro='Each row is sorted, and every row starts above where the last one ended. The direct way ignores that and reads cell after cell.',
      steps=[step('if matrix[row][col] == target', plan=lambda s: 1 if s._branch else 0, tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'Read {s.matrix[s.row][s.col]}',
                  say=lambda s: f'Found {s.target} at row {s.row}, column {s.col}.' if s._branch else
                  [f'Start at the corner. {s.matrix[0][0]} is not {s.target}.', f'{s.matrix[0][1]} is below {s.target}, yet the next cell is all this method learns from that.', f'Still smaller: {s.matrix[0][2 % len(s.matrix[0])]}.',
                   f'Row 0 ends at {s.matrix[0][-1]}, so the whole row was below the target. It was still read cell by cell.', f'Row 1 begins with {s.matrix[1][0]}.', f'{s.matrix[1][1]} is closer, but not {s.target}.'][s.row * len(s.matrix[0]) + s.col])],
      facts=lambda s: [('target', s.target, 'info')],
      outro='Found after 7 reads. In the worst case every cell is read.')

def view(s):
    mx = s.matrix
    n = len(mx[0])
    flat = [v for row in mx for v in row]
    l, r = s.left, s.right
    mid = s.mid
    mark = {}
    if l is not None:
        mark = {i: 'dim' for i in range(len(flat)) if i < l or i > r}
    if mid is not None:
        mark[mid] = 'good' if flat[mid] == s.target and (s._phase == 'end' or s._branch) else 'active'
    ptr = [] if l is None or s._phase == 'end' else [('left', l, 'info'), ('mid', mid, 'active'), ('right', r, 'alt')]
    return [grid('matrix', mx, mark={(i // n, i % n): t for i, t in mark.items()}), array('the same cells read as one sorted list', flat, mark=mark, ptr=ptr, small=True)]
def probe74(s):
    n = len(s.matrix[0])
    base = f'Position {s.mid} is row {s.row}, column {s.col}, because each row holds {n} cells.'
    if s._prev.mid is None:
        return f'Treat the grid as one list of 12 and halve it. {base}'
    if s.value == s.target:
        return f'The middle of positions {s.left} to {s.right} is {s.mid}: row {s.row}, column {s.col}.'
    return f'Only positions {s.left} to {s.right} remain. Their middle, {s.mid}, sits at row {s.row}, column {s.col}.'
scene(74, 'fast', view=view, start='while left <= right',
      plan=['Look at the middle of what remains', 'Turn its position into row and column', 'Discard the half that cannot hold the target'],
      intro='Reading row after row gives one long sorted list. So one binary search covers the whole matrix, without building that list.',
      steps=[step('value = matrix[row][col]', plan=1, tone='info', title=lambda s: f'Probe position {s.mid}: value {s.value}', say=probe74),
             step('left = mid + 1', plan=2, tone='bad', title=lambda s: f'{s.value} is too small: go right',
                  say=lambda s: f'Everything up to position {s.mid} is at most {s.value}, so none of it can be {s.target}.'),
             step('right = mid - 1', plan=2, tone='bad', title=lambda s: f'{s.value} is too big: go left',
                  say=lambda s: f'From position {s.mid} onward every value is {s.value} or more. That rules out the whole bottom row.'),
             step('if value == target', plan=2, tone='good', where=lambda s: s._branch, title=lambda s: f'Found {s.target}',
                  say=lambda s: f'The probe equals the target, so the answer is True.')],
      facts=lambda s: [('target', s.target, 'info')],
      outro='Three probes instead of seven reads. Each one halved what was left.')

# ---------------------------------------------------------------- 151 Reverse Words in a String
example(151, {'s': ' sky  is blue '}, 'blue is sky')

shown151 = lambda text: list(text.replace(' ', '␣'))
def view(s):
    k = s._sub
    words = s.s.split()
    if s._phase == 'end':
        got = list(reversed(words))
    elif k is not None:
        got = words[:k + 1]
    else:
        got = list(s.words or [])
    mark = {}
    if k is not None:
        start = 0
        for j in range(k + 1):
            start = s.s.index(words[j], start)
            mark.update({i: 'active' if j == k else 'done' for i in range(start, start + len(words[j]))})
            start += len(words[j])
    result = ' '.join(got) if s._phase == 'end' or s._joined else ''
    return [array('text (␣ is a space)', shown151(s.s), mark=mark, small=True), chips('words', got, mark={k: 'active'} if k is not None else {}, empty='none yet'),
            array('result', shown151(result), small=True, index=False)]
def joined151(s):
    s.__dict__['_joined'] = True
    return True
scene(151, 'brute', view=view,
      plan=['Split the text into words', 'Reverse the list of words', 'Join them with single spaces'],
      intro='Put the words in the opposite order, with exactly one space between them and none at the ends. The direct way uses the built-in string tools.',
      steps=[step('words = s.split()', plan=0, tone='info', expand=lambda s: range(len(s.words)), title=lambda s: f'Word found: "{s.words[s._sub]}"',
                  say=lambda s: ['Splitting cuts at spaces. The space at the very start produces no word.', 'The double space counts as one gap, so no empty word appears.', 'The last word. The trailing space is dropped too.'][s._sub]),
             step('words.reverse()', plan=1, tone='move', title='Reverse the list', say=lambda s: f'Only the order of the words changes: "{s.words[0]}" moves to the front. The letters inside each word stay put.'),
             step('return " ".join(words)', plan=2, tone='good', before=True, where=joined151, title='Join with one space', say='Exactly one space goes between neighbours, so the messy spacing of the input is gone.')],
      facts=lambda s: [('words', f'{s._sub + 1} ' + ('entry' if s._sub == 0 else 'entries'), 'alt')] if s._sub is not None else [],
      outro='Short and clear. An interviewer may then ask for the same thing without split and reverse.')

def view(s):
    text = s.s
    words = list(s.words or [])
    l, r = s.left, s.right
    mark = {}
    ptr = []
    if s._phase != 'end' and r is not None and r >= 0:
        if s._found:
            mark = {i: 'good' for i in range(l + 1, l + 1 + len(words[-1]))}
            ptr = [('left', l if l >= 0 else None, 'info')]
        elif r < len(text) - 1 or s._branch is None:
            ptr = [('right', r, 'active')]
    done = len(text) if s._phase == 'end' else (r + 1 if r is not None else len(text))
    if not s._found:
        mark.update({i: 'done' for i in range(max(done, 0), len(text)) if i >= 0})
    else:
        mark.update({i: 'done' for i in range(l + 1 + len(words[-1]), len(text))})
    result = s._result if s._phase == 'end' else ''
    return [array('text (␣ is a space)', shown151(text), mark=mark, ptr=ptr, small=True), chips('words collected', words, mark={len(words) - 1: 'good'} if s._found else {}, empty='none yet'),
            array('result', shown151(result), small=True, index=False)]
def found151(s):
    s.__dict__['_found'] = True
    return True
def skip151(s):
    r = s.right
    if not s.words:
        return f'Begin at the end and move left. First step over the trailing space; position {r} is the last letter of a word.'
    if len(s.words) == 1:
        return f'One space separates the words. After it, position {r} ends the next word.'
    return f'Two spaces in a row are both skipped, so they cannot create an empty word. A word ends at position {r}.'
def word151(s):
    w = s.words[-1]
    if len(s.words) == 1:
        return f'Scan left until a space, then copy the slice as one piece: "{w}". Its letters are already in the right order.'
    if len(s.words) == 2:
        return f'"{w}" is met second, so it goes second. Reading from the back delivers words already reversed.'
    return f'The scan runs off the front of the text while reading "{w}". That also ends a word.'
def scan151(s):
    if any(src.startswith('while left') for src, _ in s._gap):
        return f'The left pointer steps back one letter at a time across "{s.words[-1]}".'
    return 'The right pointer steps over spaces one at a time until it meets a letter.'
scene(151, 'fast', view=view, start='while right >= 0',
      plan=['From the back, skip spaces', 'Scan left across one word', 'Append it, then join at the end'],
      intro='Read the text from right to left. The words are then met in exactly the order the answer needs, so nothing has to be reversed.',
      steps=[step('left = right', plan=0, tone='move', title=lambda s: f'Skip spaces to position {s.right}', say=skip151),
             step('words.append', plan=2, tone='good', where=found151, title=lambda s: f'Take the word "{s.words[-1]}"', say=word151),
             step('break', plan=0, tone='move', before=True, title='Only a space was left', say='Skipping it runs past the front of the text, so there is no further word to collect.')],
      gap=scan151,
      outro=lambda s: f'Joined with single spaces: "{s._result}". One backward pass, without split or reverse.')

# ---------------------------------------------------------------- 1004 Max Consecutive Ones III
example(1004, {'nums': [1, 1, 0, 0, 0, 1, 1, 1, 0], 'k': 2}, 5)

def window1004(s, tone):
    l, r = s.left, s.right
    return array('nums', s.nums, window=(l, r, tone), mark={j: 'alt' if s.nums[j] == 0 else tone for j in range(l, r + 1)}, ptr=[('left', l, 'info'), ('right', r, 'active')])
def view(s):
    if s._phase == 'end':
        return [array('nums', s.nums, window=(3, 7, 'good'), mark={j: 'alt' if s.nums[j] == 0 else 'good' for j in range(3, 8)})]
    if s.right is None:
        return [array('nums', s.nums)]
    return [window1004(s, 'bad' if s.zeros > s.k else 'good')]
def stop1004(s):
    l = s.left
    n = s.right - l
    if l == 0:
        return f'From position 0, a third zero appears. It cannot be included, so the best from here is {n} values.'
    if l == 1:
        return f'The same third zero stops start 1, after {n} values.'
    if l == 2:
        return f'Starting on a zero leaves room for only one more. Length {n}.'
    return f'A third zero at position {s.right}, so start {l} ends with {n} values.'
def grow1004(s):
    l, r = s.left, s.right
    n = r - l + 1
    best, before = s.max_length, s._prev.max_length or 0
    bit = s.nums[r]
    if r == len(s.nums) - 1:
        if l == 4:
            return f'From position 4 the end arrives with only 2 zeros used: {n} values, tying the best.'
        if l == 5:
            return f'Position 5 runs to the end too, but {n} is under {best}.'
        return f'Start {l} can reach at most {n}, which cannot beat {best}.'
    if l == r == 0:
        return f'The first start: no zeros counted yet. The first value is a {bit}, so length 1.'
    if l == r:
        return f'Start {l}, counting zeros from nothing again. The first value is a {bit}: length 1.'
    tail = ', a new best.' if n > before else f'. The best stays {best}.'
    return f'Position {r} holds a {bit}. With {plural(s.zeros, "zero")} inside, length {n} is allowed' + tail
scene(1004, 'brute', view=view, start='for left',
      plan=['Start at each position', 'Extend while at most k zeros are inside', 'Keep the longest'],
      intro='Up to 2 zeros may be flipped to 1. So the question is: what is the longest stretch with at most 2 zeros? Try every start.',
      steps=[step('if zeros > k', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'Start {s.left}: third zero at {s.right}', say=stop1004),
             step('max_length = max', plan=2, tone=lambda s: 'good' if s.max_length > (s._prev.max_length or 0) else 'info',
                  title=lambda s: f'Start {s.left}: reached the end' if s.right == len(s.nums) - 1 else f'Positions {s.left} to {s.right}: length {s.right - s.left + 1}', say=grow1004)],
      outro=lambda s: f'The answer is {s._result}. Every start recounted zeros that the previous start had already counted.')

def view(s):
    if s._phase == 'end':
        return [array('nums', s.nums, window=(3, 7, 'good'), mark={j: 'alt' if s.nums[j] == 0 else 'good' for j in range(3, 8)})]
    if s.right is None:
        return [array('nums', s.nums)]
    return [window1004(s, 'bad' if s.zeros > s.k else 'good')]
def fit1004(s):
    l, r = s.left, s.right
    n = r - l + 1
    best, before = s.max_length, s._prev.max_length or 0
    if r == 0:
        return 'Keep a window with at most 2 zeros. Grow it on the right; the first value is a 1.'
    if r == 2:
        return f'The first zero is spent as a flip. The window now counts as {n} ones.'
    if r == 3:
        return f'A second zero still fits. Length {n}, but no flips are left.'
    if n > before:
        return f'A 1 costs nothing. The window reaches {n}, a new best.'
    if n == best:
        return f'Another free 1. Length {n} only ties the best.'
    return f'Another free 1. Length {n}, still short of {best}.'
def shrink1004(s):
    gone = s.nums[s.left - 1]
    n = s.right - s.left + 1
    if s.right == 8:
        return f'The left end is a zero, so one move repairs the window: {n} values, level with the best.'
    if gone == 0:
        return f'A zero has left, giving its flip back. The window is legal again, but its {n} values do not beat {s.max_length}.'
    if s.left == 1:
        return 'Move the left end forward. Dropping a 1 does not remove a zero: three are still inside, so keep going.'
    return 'Another 1 leaves. The extra zero is still inside, so the left end must move further.'
scene(1004, 'fast', view=view, start='for right',
      plan=['Take in the next value and count zeros', 'More than k zeros: shrink from the left', 'Record the window length'],
      intro='Do not restart. Keep one window, let it grow to the right, and when it holds a third zero move only its left end until one zero is gone.',
      steps=[step('zeros += 1', plan=0, tone='bad', where=lambda s: s.zeros > s.k, title=lambda s: f'Right end {s.right}: a third zero',
                  say=lambda s: 'This zero makes three, but only two can be flipped. The window is not allowed, so its left end must move.' if s.right == 4 else 'Another zero comes in and makes three again. One of them has to leave on the left.'),
             step('left += 1', plan=1, tone='move', title=lambda s: f'Drop the {s.nums[s.left - 1]} at position {s.left - 1}', say=shrink1004),
             step('max_length = max', plan=2, tone=lambda s: 'good' if s.max_length > (s._prev.max_length or 0) else 'info',
                  # Right after a shrink the window is already on screen, with its length in that step.
                  where=lambda s: (s._prev.left, s._prev.right) != (s.left, s.right),
                  title=lambda s: f'Right end {s.right}: length {s.right - s.left + 1}', say=fit1004)],
      outro=lambda s: f'The answer is {s._result}. Each end only moved forward, so the whole array was handled in one pass.')
