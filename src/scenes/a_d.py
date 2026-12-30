"""A. Basics, Group D."""
from scene import *

# ---------------------------------------------------------------- 290 Word Pattern
example(290, {'pattern': 'abac', 's': 'dog cat dog cat'}, False)
def words290(s): return (s._init.s if s.words is None else ' '.join(s.words)).split()
def view290b(s):
    i, j = s.index, s.other
    if s._phase == 'end': i, j = 3, 1
    tone = 'bad' if (s._branch or s._phase == 'end') else 'info'
    mk = {} if i is None or j is None else {i: 'bad' if tone == 'bad' else 'active', j: tone}
    ptr = [('later', i, 'active'), ('earlier', j, 'info')] if j is not None else []
    return [array('Pattern letters', list(s._init.pattern), ptr=ptr, mark=mk),
            array('Words', words290(s), ptr=ptr, mark=mk)]
def pair290(s):
    p, w, i, j = s.pattern, s.words, s.index, s.other
    a, b, x, y = p[j], p[i], w[j], w[i]
    if s._branch: return f'The letters "{a}" and "{b}" differ, but both positions hold "{y}". Two letters would share one word, so the pattern is broken.'
    if a == b: return f'The letter "{b}" repeats, and so does the word "{y}". A repeated letter must always bring back the same word.'
    if i == 1: return f'The rule: two positions share a letter exactly when they share a word. Here "{a}" ≠ "{b}" and "{x}" ≠ "{y}", which agrees.'
    if b in p[:i] : return f'Position {i} also has to differ from the "{a}" earlier on: its word "{y}" is not "{x}".'
    return f'"{b}" is a new letter. Its word "{y}" must not already belong to "{a}", which stands with "{x}".'
scene(290, 'brute', view=view290b, start='for index',
      plan=['Take each position', 'Compare it with every earlier one', 'Letters match exactly when words match'],
      intro='Every letter must stand for one word, and every word for one letter. Check it the direct way: compare each pair of positions.',
      gap=lambda s: 'Position 0 is taken first, but nothing comes before it, so there is no pair to compare yet.',
      steps=[step('if (pattern[index]==pattern[other])', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'bad' if s._branch else 'info',
                  title=lambda s: f'Positions {s.other} and {s.index}: ' + ('they disagree' if s._branch else 'consistent'),
                  calc=lambda s: f'letters {"match" if s.pattern[s.index] == s.pattern[s.other] else "differ"}, words {"match" if s.words[s.index] == s.words[s.other] else "differ"}',
                  say=pair290)],
      outro='The answer is False. The pairwise check redoes the work for every new position: with many words the number of pairs grows with the square of the length.')

def view290f(s):
    i = s.index if s._phase != 'end' else 3
    bad = s._phase == 'end' or (s._branch is True)
    mk = {} if i is None else {**{k: 'done' for k in range(i)}, i: 'bad' if bad else 'active'}
    hit = {}
    back = {}
    if i is not None and s.char:
        ch, wd = s._init.pattern[i], words290(s)[i]
        hit = {ch: 'info'} if ch in (s.forward or {}) else {}
        back = {wd: 'bad' if bad else 'info'} if wd in (s.backward or {}) else {}
    cells = {(r, k): tok for k, tok in mk.items() for r in (0, 1)}
    return [grid('Each position: a letter and its word', [list(s._init.pattern), words290(s)], mark=cells, rows_head=['letter', 'word'], cols_head=[0, 1, 2, 3], axis=False),
            mapping('Letter → word', s.forward, mark=hit),
            mapping('Word → letter', s.backward, mark=back)]
def store290(s):
    p, i, c, w = s.pattern, s.index, s.char, s.word
    if i == 0: return f'Nothing is known yet, so link "{c}" and "{w}" in both directions. Each map answers one of the two questions.'
    if c in p[:i]: return f'"{c}" already means "{w}", and "{w}" already means "{c}". Both maps agree with this position, so nothing new is learned.'
    return f'"{c}" is new and "{w}" has no letter yet, so the pair is free to be linked, again in both directions.'
scene(290, 'fast', view=view290f, start='for index',
      plan=['Read a letter and its word', 'Does the letter mean another word?', 'Does the word belong to another letter?', 'Record the link both ways'],
      intro='Remember each link instead of re-checking pairs. One map answers "which word is this letter?", the other "which letter is this word?".',
      steps=[step('if char in forward and', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'"{s.char}" already means another word',
                  say=lambda s: f'"{s.char}" was linked to "{s.forward[s.char]}", not "{s.word}".'),
             step('if word in backward and', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'"{s.word}" is already taken',
                  calc=lambda s: f'"{s.word}" → "{s.backward[s.word]}", not "{s.char}"',
                  say=lambda s: f'The letter "{s.char}" is new, so the first map has no objection. The second map does: "{s.word}" belongs to "{s.backward[s.word]}". Without it this would slip through.'),
             step('backward[word]=char', plan=3, tone=lambda s: 'info' if s.char in s.pattern[:s.index] else 'good',
                  title=lambda s: f'"{s.char}" and "{s.word}" ' + ('confirmed' if s.char in s.pattern[:s.index] else 'are linked'), say=store290)],
      outro='The answer is False. One pass with two lookups per position replaced all the pairwise comparisons.')

# ---------------------------------------------------------------- 844 Backspace String Compare
example(844, {'s': 'bxj##tw', 't': 'bxo#j##tw'}, True)
def view844b(s):
    end = s._phase == 'end'
    second = len(s.texts or []) >= 1 and s.text == s.t
    i = None if end or s.index is None or s.text is None else s.index
    here = 'bad' if i is not None and s.text[i] == '#' else 'active'
    def row(name, text, on, done):
        mk = {k: 'done' for k in range(len(text) if done else (i or 0))} if (done or on) else {}
        if on and i is not None: mk[i] = here
        return array(name, list(text), ptr=[('key', i, here)] if on and i is not None else [], mark=mk)
    built = s.stack if s.stack is not None else []
    if end: built = s.texts[1]
    return [row('First input, s', s._init.s, not second and not end, second or end),
            row('Second input, t', s._init.t, second and not end, end),
            stack('Screen text (newest on top)', built, mark={len(built) - 1: 'info'} if built else {})]
text844 = lambda xs: '"' + ''.join(xs) + '"'
def type844(s):
    c, before = s.char, s.stack[:-1]
    if s.index == 0 and not s.texts: return f'Act like the editor. Typed letters go on a stack, because a backspace only ever removes the newest one. "{c}" goes on first.'
    if s.index == 0: return f'Now replay t on an empty screen. It starts by typing "{c}".'
    if s.text[s.index - 1] == '#': return f'After the backspace{"s" if s.index > 1 and s.text[s.index - 2] == "#" else ""}, "{c}" is typed on top of what survived, {text844(before)}.'
    return f'"{c}" is an ordinary letter, so it goes on top of {text844(before)}.'
def erase844(s):
    gone = s._prev.stack[-1]
    if not s.stack: return f'The backspace removes "{gone}". The screen is empty.'
    if s.index and s.text[s.index - 1] == '#': return f'Two backspaces in a row reach further back: "{gone}" goes too, leaving {text844(s.stack)}.'
    return f'The backspace removes "{gone}", the newest letter, leaving {text844(s.stack)}.'
scene(844, 'brute', view=view844b, start='for text',
      plan=['Replay one input on a stack', 'A # pops the newest letter', 'Compare the two finished texts'],
      intro='Each # erases the letter typed just before it. The direct way is to build what each input leaves on screen, then compare the results.',
      steps=[step('stack.append(char)', plan=0, tone='move', title=lambda s: f'Type "{s.char}": screen reads {text844(s.stack)}', say=type844),
             step('stack.pop()', plan=1, tone='bad', title=lambda s: f'Backspace erases "{s._prev.stack[-1]}"', say=erase844),
             step('texts.append(stack)', plan=2, tone='info', title=lambda s: f'{"s" if len(s.texts) == 1 else "t"} leaves {text844(s.stack)}',
                  say=lambda s: f'That finishes s. Keep {text844(s.stack)} and start t from an empty screen.' if len(s.texts) == 1 else f'Both are built: {text844(s.texts[0])} and {text844(s.texts[1])}. Only now can they be compared.')],
      facts=lambda s: [(f'{n} became', text844(x), 'info') for n, x in zip('st', s.texts or [])],
      outro=lambda s: f'Both screens read {text844(s.texts[0])}, so the answer is True. It worked, but two extra texts had to be built and stored.')

def kept844(text):
    out = []
    for k, c in enumerate(text):
        if c != '#': out.append(k)
        elif out: out.pop()
    return set(out)
def view844f(s):
    end = s._phase == 'end'
    out = []
    for name, text, i, tag in (('First input, s', s._init.s, s.left, 'left'), ('Second input, t', s._init.t, s.right, 'right')):
        if s._phase == 'start': i = len(text) - 1
        if end: i = -1
        kept = kept844(text)
        mk = {k: 'good' if k in kept else 'dim' for k in range((i if i is not None else -1) + 1, len(text))}
        ptr = []
        if i is not None and i >= 0:
            look = 'good' if s._sub in ('match', f'{tag} kept') else 'active' if text[i] == '#' or i in kept else 'bad'
            mine = s._sub in (tag, f'{tag} kept', 'match') or s._phase == 'start'
            mk[i] = look if mine else 'info'
            label = 'kept' if s._sub == f'{tag} kept' else 'reads'
            ptr = [(f'{name[-1]} {label}', i, look if mine else 'info')]
        out.append(array(name, list(text), ptr=ptr, mark=mk))
    return out
def hash844(s, i, skip, name):
    text = s._init.s if name == 's' else s._init.t
    n = s[skip]
    if i == len(text) - 3 and n == 1: return f'Reading {name} backwards, this # arrives before the letter it erases. So just count it: one letter further left must go.'
    if n > 1: return f'Another # in {name} before the debt is paid: now {n} letters to the left are doomed.'
    return f'A # in {name} again. One letter further left will have to be skipped.'
def skip844(s, i, skip, name):
    c = s._init.s[i] if name == 's' else s._init.t[i]
    n = s[skip]
    return f'"{c}" is the letter a backspace removed. It never reaches the screen' + (f'; {n} more still to skip.' if n else ', and the count is back to 0.')
def match844(s):
    c = s.s[s.left]
    if s.left == len(s.s) - 1: return f'No backspace is pending, so both "{c}" survive. They are the last letters on each screen, and they agree.'
    if s.left == 0: return f'Both readers skipped everything that was erased and reached "{c}". The first letters agree too.'
    return f'"{c}" survives on both sides and matches. Step both readers left.'
def mk844(at, side, kind):
    ptr, skip, name = ('left', 'skip_s', 's') if side == 'left' else ('right', 'skip_t', 't')
    if kind == 'hash':
        return step(at, plan=0, tone='info', expand=lambda s: [side], title=lambda s: f'{name}: found a backspace', calc=lambda s: f'letters to skip in {name}: {s[skip]}', say=lambda s: hash844(s, s[ptr], skip, name))
    return step(at, plan=1, tone='bad', expand=lambda s: [side], title=lambda s: f'{name}: skip the erased "{(s._init.s if name == "s" else s._init.t)[s[ptr]]}"',
                calc=lambda s: f'letters to skip in {name}: {s[skip]}', say=lambda s: skip844(s, s[ptr], skip, name))
def keep844(at, side, name, skip):
    return step(at, plan=2, tone='good', where=lambda s: not s._branch and not s[skip],
                expand=lambda s: [f'{side} kept'], title=lambda s: f'{name}: keep "{s[name][s[side]]}"',
                say=lambda s: f'No backspace is waiting to erase "{s[name][s[side]]}". It is the next surviving letter in {name}.')
scene(844, 'fast', view=view844f, start='while left>=0 or right>=0',
      plan=['A # adds one letter to skip', 'Skip letters while some are owed', 'Compare the two surviving letters'],
      intro='A backspace only affects letters to its left. Read both inputs from the end, and each # is known before the letter it erases.',
      steps=[mk844('skip_s+=1', 'left', 'hash'), mk844('skip_s-=1', 'left', 'skip'), mk844('skip_t+=1', 'right', 'hash'), mk844('skip_t-=1', 'right', 'skip'),
             keep844('if s[left]=="#"', 'left', 's', 'skip_s'),
             keep844('if t[right]=="#"', 'right', 't', 'skip_t'),
             step('if s[left]!=t[right]', plan=2, tone='good', expand=lambda s: ['match'], title=lambda s: f'"{s.s[s.left]}" matches "{s.t[s.right]}"',
                  calc=lambda s: f'"{s.s[s.left]}" = "{s.t[s.right]}"', say=match844)],
      facts=lambda s: [('skip in s', s.skip_s, 'bad'), ('skip in t', s.skip_t, 'bad')] if s._phase == 'step' else [],
      outro='Both inputs ran out together with every surviving letter equal, so the answer is True. Only two counters and two positions were stored.')

# ---------------------------------------------------------------- 349 Intersection of Two Arrays
def view349b(s):
    end = s._phase == 'end'
    i, r = (None, None) if end else (s.left, s.right)
    found = not end and s._branch and s._sub == 'found'
    dup = s._sub == 'dup'
    if dup: r = None
    mk2 = {k: 'dim' for k in range(r if r is not None else 0)}
    if r is not None: mk2[r] = 'good' if found else 'bad'
    ans = s.answer or []
    return [array('nums1', s._init.nums1, ptr=[('number', i, 'good' if found else 'active')] if i is not None else [],
                  mark={**{k: 'done' for k in range(i or 0)}, **({i: 'good' if found else 'info' if dup else 'bad' if s._sub == 'miss' else 'active'} if i is not None else {})}),
            array('nums2, searched left to right', s._init.nums2, ptr=[('here', r, 'good' if found else 'bad')] if r is not None else [], mark=mk2),
            chips('Answer', ans, mark={len(ans) - 1: 'good'} if found else {ans.index(s.number): 'info'} if dup else {})]
def found349(s):
    v, r = s.number, s.right
    if s.left == 0: return f'{v} is in both arrays. One hit is enough, so stop searching and record it once.'
    return f'{v} turns up in nums2 at position {r}, so it belongs to the intersection too.'
def miss349(s):
    if s.left == 1: return f'All of nums2 was read without meeting {s.number}. It is not shared.'
    return f'Another full scan of nums2, {len(s.nums2)} comparisons, only to learn that {s.number} is missing.'
scene(349, 'brute', view=view349b, start='for left',
      plan=['Take a value from nums1', 'Skip it if already answered', 'Search all of nums2 for it'],
      intro='The answer holds each shared value once. The direct way: for every value of nums1, search nums2 from the start.',
      steps=[step('answer.append', plan=2, tone='good', expand=lambda s: ['found'], title=lambda s: f'{s.number} is shared',
                  calc=lambda s: f'found after {s.right + 1} comparison' + ('s' if s.right else ''), say=found349),
             step('if number not in answer', plan=1, tone='info', where=lambda s: not s._branch, expand=lambda s: ['dup'], title=lambda s: f'{s.number} is already in the answer',
                  say=lambda s: f'This is a second {s.number} in nums1. An intersection lists a value once, so do not even search.'),
             step('if number==nums2[right]', plan=2, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['miss' if s.right == len(s.nums2) - 1 else 'cmp'],
                  title=lambda s: f'{s.number} is not in nums2' if s._sub == 'miss' else f'{s.number} against {s.nums2[s.right]}: no match',
                  calc=lambda s: f'{s.number} ≠ {s.nums2[s.right]}',
                  say=lambda s: miss349(s) if s._sub == 'miss' else f'nums2 holds {s.nums2[s.right]} at position {s.right}, not {s.number}. Try position {s.right + 1}.')],
      outro=lambda s: f'The answer is {fmt(s._result)}. nums2 was rescanned from the start again and again; a set can answer "is it there?" in one step.')

def view349f(s):
    end = s._phase == 'end'
    i = None if end else s.index
    have = sorted(s.available) if s.available is not None else []
    took = s._sub == 'take'
    ans = s.answer or []
    seen = i is not None and s._sub is not None
    return [array('nums1', s._init.nums1),
            chips('Set: nums1 values still unclaimed', have, mark={have.index(s.number): 'info'} if seen and s.number in have else {}),
            array('nums2', s._init.nums2, ptr=[('number', i, 'good' if took else 'bad')] if seen else [],
                  mark={**{k: 'done' for k in range(i or 0)}, **({i: 'good' if took else 'bad'} if seen else {})})]
def no349(s):
    v = s.number
    if v in (s.answer or []): return f'{v} was taken out of the set when it was first claimed, so this repeat finds nothing. No duplicate can enter.'
    return f'{v} is not in the set, so nums1 never had it. One lookup settles that, with no scan.'
scene(349, 'fast', view=view349f, start='available=set',
      plan=['Put nums1 into a set', 'Look up each value of nums2', 'Found? Take it and remove it'],
      intro='The slow part was searching. A set answers "do you contain this?" directly, and it drops repeated values by itself.',
      steps=[step('available=set', plan=0, tone='info', title='Build the set from nums1',
                  say=lambda s: f'nums1 has {len(s.nums1)} values but only {len(s.available)} different ones. The second 4 adds nothing.'),
             step('available.remove', plan=2, tone='good', expand=lambda s: ['take'], title=lambda s: f'{s.number} is in the set: take it',
                  say=lambda s: f'{s.number} is shared. Record it and delete it from the set, so it cannot be claimed twice.' if len(s.answer) == 1 else f'{s.number} is still waiting in the set, so it joins the answer and leaves the set.'),
             step('if number in available', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['no'], title=lambda s: f'{s.number} is not in the set', say=no349)],
      facts=lambda s: [('answer so far', fmt(s.answer or []), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'The answer is {fmt(s._result)}. Each array was read once.')

# ---------------------------------------------------------------- 350 Intersection of Two Arrays II
def used350(nums2, available):
    used, left = set(), {v: nums2.count(v) - available.count(v) for v in nums2}
    for k, v in enumerate(nums2):
        if left[v]: left[v] -= 1; used.add(k)
    return used
def view350b(s):
    end = s._phase == 'end'
    i = None if end else s.index
    took = s._sub == 'take'
    nums2 = s._init.nums2
    avail = s.available if s.available is not None else nums2
    used = used350(nums2, avail)
    new = used - used350(nums2, s._prev.available) if took and s._prev.available is not None else (used if took else set())
    ans = s.answer or []
    return [array('nums1', s._init.nums1, ptr=[('number', i, 'good' if took else 'bad')] if i is not None else [],
                  mark={**{k: 'done' for k in range(i or 0)}, **({i: 'good' if took else 'bad'} if i is not None else {})}),
            array('Copy of nums2 (used copies faded)', nums2, ptr=[('claimed', min(new), 'good')] if new else [],
                  mark={k: 'good' if k in new else 'dim' for k in used}),
            chips('Answer', ans, mark={len(ans) - 1: 'good'} if took else {})]
def take350(s):
    v = s.number
    if s.answer.count(v) > 1: return f'A second {v}. nums2 still had an unused {v}, so this pair counts as well. Cross that copy off.'
    if len(s.answer) == 1: return f'nums2 has a {v}. Each element may be matched once, so record it and remove that copy from the list.'
    return f'An unused {v} is still in the list, so claim it.'
def no350(s):
    v = s.number
    if s.index == 1: return f'The whole remaining list is searched and holds no {v}. It cannot be matched.'
    return f'No {v} anywhere in the list. That took another look through all {len(s.available)} values left.'
scene(350, 'brute', view=view350b, start='for index',
      plan=['Take a value from nums1', 'Search the unused part of nums2', 'Found? Record it and use that copy up'],
      intro='Now repeats count: a value appears as often as both arrays can supply it. Keep a copy of nums2 and cross off each matched element.',
      steps=[step('answer.append', plan=2, tone='good', expand=lambda s: ['take'], title=lambda s: f'Match a {s.number}', say=take350),
             step('if number in available', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['no'], title=lambda s: f'No {s.number} left in nums2', say=no350)],
      outro=lambda s: f'The answer is {fmt(s._result)}. Every value meant searching a list, and every match also shifted it to remove an element. Counting avoids both.')

def view350f(s):
    end = s._phase == 'end'
    took = s._sub == 'take'
    looking = s._sub in ('take', 'no')
    i = s.index if looking else None
    ans = s.answer or []
    n1 = s._init.nums1
    counting = s._sub == 'count'
    return [array('nums1', n1, mark={k: 'info' for k in range(len(n1))} if counting else {}),
            mapping('Unmatched copies: value → count', s.counts, side=False, mark={s.number: 'good' if took else 'bad'} if looking and s.number in (s.counts or {}) else {}),
            array('nums2', s._init.nums2, ptr=[('number', i, 'good' if took else 'bad')] if i is not None else [],
                  mark={**{k: 'done' for k in range(i or 0)}, **({i: 'good' if took else 'bad'} if i is not None else {})})]
def take350f(s):
    v, c = s.number, s.counts[s.number]
    if len(s.answer) == 1: return f'nums1 has an unmatched {v} to pair with this one. Record {v} and lower its count, here to {c}.'
    if s.answer.count(v) > 1: return f'The count of {v} was still above 0, so this repeat is matched too. Now it reads {c}.'
    return f'{v} has a copy available. It joins the answer and its count drops to {c}.'
scene(350, 'fast', view=view350f, start='for number',
      plan=['Count the values of nums1', 'Look up each value of nums2', 'Count above 0? Take one copy'],
      intro='All that matters about nums1 is how many copies of each value it offers. Count them once, then let nums2 spend those counts.',
      routine={'for number in nums1': 'building the count map; the counting step shows the finished map and describes it'},
      steps=[step('answer=[]', plan=0, tone='info', expand=lambda s: ['count'], title='Count every value in nums1',
                  say=lambda s: f'Six values collapse into {len(s.counts)} counters. For example, 4 has a count of {s.counts[4]}: it can be matched twice and no more.'),
             step('answer.append', plan=2, tone='good', expand=lambda s: ['take'], title=lambda s: f'Spend one {s.number}', say=take350f),
             step('if counts.get', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['no'], title=lambda s: f'No {s.number} to match',
                  say=lambda s: f'{s.number} has no counter at all, so nums1 cannot supply it.' if s.number not in s.counts else f'The count of {s.number} is used up.')],
      facts=lambda s: [('answer so far', fmt(s.answer or []), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'The answer is {fmt(s._result)}. One pass to count, one pass to spend, with a single lookup per value.')

# ---------------------------------------------------------------- 448 Find All Numbers Disappeared in an Array
def view448b(s):
    end = s._phase == 'end'
    nums = s._init.nums
    n = None if end or s._sub is None else s.number
    ans = list(s.answer or [])
    if s._sub == 'miss' and n not in ans: ans.append(n)
    at = nums.index(n) if n in nums else None
    seen = len(nums) if end else (n or 0)
    status = {v - 1: 'bad' if v not in nums else 'done' for v in range(1, seen + 1)}
    if n: status[n - 1] = 'good' if at is not None else 'bad'
    look = {} if n is None else ({**{k: 'dim' for k in range(at)}, at: 'good'} if at is not None else {k: 'bad' for k in range(len(nums))})
    return [array('nums, searched left to right', nums, ptr=[('found', at, 'good')] if at is not None else [], mark=look),
            array('Values that should appear', list(range(1, len(nums) + 1)), index=False, ptr=[('want', n - 1 if n else None, 'active')], mark=status),
            chips('Missing', ans, mark={len(ans) - 1: 'bad'} if s._sub == 'miss' else {})]
def have448(s):
    n, at = s.number, s.nums.index(s.number)
    if n == 1: return f'Is 1 anywhere? Reading from the left, it is the very last item, at position {at}. So 1 is not missing.'
    if at == 0: return f'{n} is the first item, so this search ends at once.'
    if n == 2: return f'2 is at position {at}. It also occurs a second time, so it takes two slots and some other value must go without.'
    if s.nums.count(n) > 1: return f'3 is at position {at}, and it too has a second copy. Two doubled values means two are missing.'
    return f'{n} is found at position {at}, after {at + 1} comparisons.'
scene(448, 'brute', view=view448b, start='for number',
      plan=['Take each value from 1 to n', 'Search the whole array for it', 'Not found? It is missing'],
      intro=lambda s: f'The array has {len(s.nums)} slots, so the values 1 to {len(s.nums)} are expected. Ask about each one by searching the array.',
      steps=[step('if number not in nums', plan=1, tone='good', where=lambda s: not s._branch, expand=lambda s: ['have'], title=lambda s: f'{s.number} is present', say=have448),
             step('answer.append', plan=2, tone='bad', expand=lambda s: ['miss'], title=lambda s: f'{s.number} is missing',
                  say=lambda s: f'All {len(s.nums)} slots were read and none holds {s.number}. Record it.' if len(s.answer) == 1 else f'Again a complete scan without a hit: {s.number} is absent too.')],
      outro=lambda s: f'The answer is {fmt(s._result)}. Each value triggered a new scan of the same array. The array itself can remember what has been seen.')

def view448f(s):
    end = s._phase == 'end'
    nums = s.nums if s.nums is not None else s._init.nums
    if end: nums = s._init.nums
    present = {v - 1 for v in s._init.nums}
    mk, ptr = {k: 'info' for k, v in enumerate(nums) if v < 0}, []
    if s._sub == 'flag':
        mk[s.marker] = 'good'; ptr = [('read', s.index, 'active'), ('flag', s.marker, 'good')]
    elif s._sub in ('seen', 'miss'):
        mk.update({k: 'done' if k in present else 'bad' for k in range(s.index + 1)})
        ptr = [('check', s.index, 'bad' if s._sub == 'miss' else 'active')]
    elif s._sub == 'check' or end:
        mk = {k: 'done' if k in present else 'bad' for k in range(len(nums))}
    ans = list(s.answer or [])
    if s._sub == 'miss' and s.index + 1 not in ans: ans.append(s.index + 1)
    if end: ans = s._result
    return [array('nums', nums, ptr=ptr, mark=mk, heads=[k + 1 for k in range(len(nums))]),
            chips('Missing', ans, mark={len(ans) - 1: 'bad'} if s._sub == 'miss' else {})]
def flag448(s):
    v, m = s.number, s.marker
    if s.index == 0: return f'The value {v} has its own slot, the one labelled {v} underneath. Making that slot negative records "{v} exists" without extra memory.'
    if s._prev.nums[m] < 0: return f'The slot labelled {v} is already negative, so {v} appeared before. Leave it negative; flipping again would erase the record.'
    if s._prev.nums[s.index] < 0: return f'This slot is negative from an earlier flag, but its size is still {v}. So flag the slot labelled {v}.'
    return f'{v} is present, so the slot labelled {v} turns negative.'
scene(448, 'fast', view=view448f, start='for index',
      plan=['Read a value, ignoring its sign', 'Make the slot for that value negative', 'A slot still positive was never named'],
      intro=lambda s: f'Every value lies between 1 and {len(s.nums)}, so each has a matching position. The sign of that position can act as a "seen" mark.',
      steps=[step('nums[marker]=-abs', plan=1, tone='move', expand=lambda s: ['flag'], title=lambda s: f'Read {s.number}: flag slot {s.number}',
                  calc=lambda s: f'value {s.number} → slot labelled {s.number}', say=flag448),
             step('answer=[]', plan=2, tone='info', expand=lambda s: ['check'], title='All values read: check the signs',
                  say=lambda s: f'Negative means "that value was seen". The slots labelled {" and ".join(str(k + 1) for k, v in enumerate(s.nums) if v > 0)} stayed positive.'),
             step('if number>0', plan=2, tone='info', where=lambda s: not s._branch, expand=lambda s: ['seen'], title=lambda s: f'Slot {s.index + 1} is negative: {s.index + 1} was seen',
                  say=lambda s: f'The slot labelled {s.index + 1} holds {fmt(s.number)}. The minus sign records that {s.index + 1} was read, so it is not missing. Flip it back to {abs(s.number)}.'),
             step('answer.append', plan=2, tone='bad', expand=lambda s: ['miss'], title=lambda s: f'{s.index + 1} was never seen',
                  say=lambda s: f'The slot labelled {s.index + 1} is still positive, so no value ever pointed here: {s.index + 1} is missing. Earlier slots already have their signs restored.' if len(s.answer) == 1 else f'The next slot is positive as well, so {s.index + 1} is also missing.')],
      outro=lambda s: f'The answer is {fmt(s._result)}. The check also flips every negative back, so the array ends as it began.')

# ---------------------------------------------------------------- 27 Remove Element
example(27, {'nums': [3, 5, 2, 3, 6, 3, 4], 'val': 3}, [4, [5, 2, 6, 4]])
def view27b(s):
    end = s._phase == 'end'
    copied = s._sub == 'copy' or end
    i = None if copied else s.index
    nums = s._init.nums
    kept = s.kept or []
    mk = {k: 'done' for k in range(i or 0)}
    if i is not None: mk[i] = 'good' if s._sub == 'keep' else 'bad'
    if copied:
        nums = list(kept) + list(s._init.nums[len(kept):])
        mk = {k: 'good' if k < len(kept) else 'dim' for k in range(len(nums))}
    return [array('nums', nums, ptr=[('number', i, 'good' if s._sub == 'keep' else 'bad')] if i is not None else [], mark=mk),
            chips('Extra list: kept', kept, mark={len(kept) - 1: 'good'} if s._sub == 'keep' else {})]
def keep27(s):
    n, k = s.number, len(s.kept)
    if k == 1: return f'{n} is not {s.val}, so it survives. Collect the survivors in a second list.'
    if s.index == len(s.nums) - 1: return f'{n} is the last value and survives too: {k} values are kept.'
    return f'{n} survives and becomes survivor number {k}.'
scene(27, 'brute', view=view27b, start='for index',
      plan=['Read each value', 'Not the unwanted one? Copy it aside', 'Write the copies back to the front'],
      intro=lambda s: f'Remove every {s.val} and report how many values remain, at the front of the same array. Easiest idea: gather the survivors elsewhere first.',
      steps=[step('kept.append', plan=1, tone='good', expand=lambda s: ['keep'], title=lambda s: f'Keep {s.number}', say=keep27),
             step('if number!=val', plan=0, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['drop'], title=lambda s: f'Leave out the {s.number}',
                  say=lambda s: f'The very first value is the unwanted {s.val}. Simply do not collect it.' if s.index == 0 else f'Position {s.index} holds {s.val}, so it is not copied.' if s.index < 4 else f'One more {s.val} to leave behind.'),
             step('nums[:len(kept)]=kept', plan=2, tone='move', expand=lambda s: ['copy'], title='Copy the survivors back',
                  say=lambda s: f'The {len(s.kept)} survivors overwrite the first {len(s.kept)} positions. Whatever is left beyond them does not matter.')],
      outro=lambda s: f'{s._result[0]} values remain. It is correct, but the extra list can grow as large as the array itself.')

def view27f(s):
    end = s._phase == 'end'
    nums = s.nums if s.nums is not None else s._init.nums
    r = None if end else s.read
    w = s._result[0] if end else s.write
    if s._phase == 'start': w = 0
    mk = {k: 'good' for k in range(w or 0)}
    if r is not None:
        mk.update({k: 'dim' for k in range(w or 0, r + 1)})
        mk[r] = 'bad' if s._sub == 'drop' else 'active'
        if s._sub == 'keep': mk[w - 1] = 'good'
    if end: mk.update({k: 'dim' for k in range(w, len(nums))})
    ptr = [('write', w, 'info')]
    if r is not None: ptr.append(('read', r, 'bad' if s._sub == 'drop' else 'active'))
    return [array('nums, edited in place', nums, ptr=ptr, mark=mk, ends=True)]
def keep27f(s):
    r, w, v = s.read, s.write - 1, s.nums[s.read]
    if w == 0: return f'{v} survives. Put it at position 0, where an unwanted {s.val} sat. Nothing is lost: everything before the reader is already dealt with.'
    if r == len(s.nums) - 1: return f'The last value, {v}, moves down to position {w}. Position {r} keeps a leftover that no longer counts.'
    if r - w > 1: return f'The gap has widened to {r - w}: {v} jumps down from position {r} to position {w}.'
    return f'{v} is kept, so copy it from position {r} down to position {w}.'
scene(27, 'fast', view=view27f, start='for read',
      plan=['Read every value once', 'Unwanted? Skip it', 'Otherwise write it at the next free spot'],
      intro='No second list is needed. A reader visits each value, and a writer marks where the next survivor belongs. The writer can never overtake the reader.',
      steps=[step('write+=1', plan=2, tone='good', expand=lambda s: ['keep'], title=lambda s: f'Keep {s.nums[s.read]}: write it at {s.write - 1}', say=keep27f),
             step('if nums[read]!=val', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['drop'], title=lambda s: f'Skip the {s.val} at position {s.read}',
                  say=lambda s: 'The writer stays put, so this spot is still free for the next survivor.' if s.read == 0 else f'Only the reader moves on. The writer waits at {s.write}, and the gap between them grows.')],
      facts=lambda s: [('unwanted', s.val, 'bad'), ('kept so far', s.write if s._phase == 'step' else None, 'good')],
      outro=lambda s: f'The first {s._result[0]} positions hold the survivors, in their original order. One pass and no extra list.')

# ---------------------------------------------------------------- 66 Plus One
def view66b(s):
    end = s._phase == 'end'
    d = s._init.digits
    i = s.index if s._sub == 'read' else None
    ans = list(s.answer or [])
    if s._sub == 'peel': ans = ans[::-1]
    if end: ans = s._result
    number = s.number if s.number is not None else 0
    return [array('digits', d, ptr=[('digit', i, 'active')] if i is not None else [], mark={**{k: 'done' for k in range(i or 0)}, **({i: 'active'} if i is not None else {})}),
            array('One whole number', [number], index=False, mark={0: 'info'} if s._sub in ('read', 'add') else {}),
            chips('Result digits', ans, mark={0: 'good'} if s._sub == 'peel' else {})]
def build66(s):
    if s.index == 0: return f'Addition is easy on a number, so first turn the digits into one. Start with {s.number}.'
    return f'Shift what we have one decimal place left and add {s.digit}: that gives {s.number}.'
def peel66(s):
    d, rest = s.answer[-1], s.number
    if len(s.answer) == 1: return f'The last digit is the remainder after dividing by 10, here {d}. Peeling gives the digits from the right.'
    if rest == 0: return f'The final digit is {d}, and nothing remains. The digits were collected backwards.'
    return f'Next digit from the right is {d}; {rest} is still to be taken apart.'
scene(66, 'brute', view=view66b, start='for index',
      plan=['Rebuild the number from its digits', 'Add one to it', 'Split it back into digits'],
      intro='The digits spell one large number. The direct way: rebuild that number, add one, and take it apart again.',
      steps=[step('number=number*10+digit', plan=0, tone='info', expand=lambda s: ['read'], title=lambda s: f'Take in the digit {s.digit}', say=build66),
             step('number+=1', plan=1, tone='move', expand=lambda s: ['add'], title='Add one', calc=lambda s: f'{s.number - 1} + 1 = {s.number}',
                  say='All the carrying happens inside this single addition.'),
             step('number//=10', plan=2, tone='move', expand=lambda s: ['peel'], title=lambda s: f'Peel off the digit {s.answer[-1]}', say=peel66),
             step('answer.reverse()', plan=2, tone='good', expand=lambda s: ['done'], title='Put the digits in reading order',
                  say=lambda s: f'Reversing gives {", ".join(map(str, s.answer))}.')],
      outro='It works here, but a long digit list becomes a number too big for fixed-size integers in many languages. Schoolbook carrying never needs it.')

def view66f(s):
    end = s._phase == 'end'
    d = s.digits if s.digits is not None else s._init.digits
    if end: d = s._result
    i = None if end or s._phase == 'start' else s.index
    if s._phase == 'start': i = len(d) - 1
    mk = {}
    if i is not None:
        mk = {k: 'done' for k in range(i + 1, len(d))}
        mk[i] = 'good' if s._sub == 'stop' else 'active'
    if end: mk = {k: 'good' for k in range(len(d))}
    return [array('digits', d, ptr=[('here', i, 'good' if s._sub == 'stop' else 'active')] if i is not None else [], mark=mk)]
def nine66(s):
    n = len(s.digits) - s.index
    if n == 1: return 'Adding one to a 9 makes 10. Write 0 here and carry 1 to the digit on the left.'
    if s.index == 1: return f'Position {s.index} is another 9, so the carry ripples on again. {n} digits are now zero.'
    return 'The carry arrives at a second 9, which rolls over to 0 just like the first.'
scene(66, 'fast', view=view66f, start='for index',
      plan=['Start at the last digit', 'A 9 becomes 0 and the carry moves left', 'Below 9: add one and stop'],
      intro='Adding one only disturbs the digits at the end. Work from the right, exactly as on paper, and stop as soon as nothing is carried.',
      steps=[step('digits[index]=0', plan=1, tone='move', expand=lambda s: ['nine'], title=lambda s: f'Position {s.index}: 9 rolls over to 0', say=nine66),
             step('digits[index]+=1', plan=2, tone='good', expand=lambda s: ['stop'], title=lambda s: f'Position {s.index} absorbs the carry',
                  calc=lambda s: f'{s.digits[s.index] - 1} + 1 = {s.digits[s.index]}',
                  say=lambda s: f'{s.digits[s.index] - 1} is below 9, so it can take the extra one without overflowing. Everything further left stays as it was.')],
      facts=lambda s: [('carry', 1 if s._sub == 'nine' or s._phase == 'start' else 0, 'info')] if s._phase != 'end' else [],
      outro='Only the digits that change were touched. If every digit were 9, the loop would finish and one extra 1 would go in front.')

# ---------------------------------------------------------------- 67 Add Binary
example(67, {'a': '1111', 'b': '110'}, '10101')
PLACES67 = [16, 8, 4, 2, 1]
def grid67(s, result, carry, mark):
    a, b = s._init.a, s._init.b
    pad = lambda x: [''] * (5 - len(x)) + list(x)
    rows, head = [pad(a), pad(b), result], ['a', 'b', 'sum']
    if carry is not None: rows, head = [carry] + rows, ['carry'] + head
    return grid('Columns are labelled with their place values', rows, mark=mark, rows_head=head, cols_head=PLACES67, axis=False)
def view67b(s):
    a, b, kind = s._init.a, s._init.b, s._sub[0] if s._sub else None
    k = s._sub[1] if s._sub else None
    result = [''] * 5
    mk = {}
    if kind in ('a', 'b'):
        text, row = (a, 0) if kind == 'a' else (b, 1)
        col = 5 - len(text) + k
        mk = {(row, c): 'info' for c in range(5 - len(text), col)}
        mk[row, col] = 'active'
    if kind == 'out':
        result = [''] * (4 - k) + list('10101')[4 - k:]
        mk = {(2, 4 - k): 'good'}
    if s._phase == 'end': result = list(s._result); mk = {(2, c): 'good' for c in range(5)}
    return [grid67(s, result, None, mk)]
def read67(s):
    kind, k = s._sub
    text = s.a if kind == 'a' else s.b
    bit, now = text[k], int(text[:k + 1], 2)
    if kind == 'a' and k == 0: return 'Reading left to right, every new bit doubles what came before and adds itself. The leading 1 gives 1.'
    if k == 0: return f'Now turn b into a number the same way, starting at {now}.'
    return f'Double {int(text[:k], 2)} and add the bit {bit}: {kind} is now {now}.'
def out67(s):
    k = s._sub[1]; rest = s.total >> k
    if k == 0: return f'{rest} is odd, so the rightmost bit is 1. Halving then exposes the next bit.'
    if rest == 1: return 'Only 1 is left, which is the leftmost bit. The conversion is complete.'
    return f'Halved to {rest}, which is {"odd" if rest % 2 else "even"}: the next bit is {rest % 2}.'
scene(67, 'brute', view=view67b,
      plan=['Turn each string into a number', 'Add the two numbers', 'Turn the sum back into bits'],
      intro='The strings are numbers written in base 2. The shortcut is to convert both, add them as ordinary numbers, and convert the result back.',
      steps=[step('first=int', plan=0, tone='info', expand=lambda s: [('a', k) for k in range(len(s.a))], title=lambda s: f'a: take in bit {s.a[s._sub[1]]}', say=read67),
             step('second=int', plan=0, tone='info', expand=lambda s: [('b', k) for k in range(len(s.b))], title=lambda s: f'b: take in bit {s.b[s._sub[1]]}', say=read67),
             step('total=first+second', plan=1, tone='move', expand=lambda s: [('add', 0)], title='Add the two numbers', calc=lambda s: f'{s.first} + {s.second} = {s.total}',
                  say='One machine addition does all the carrying.'),
             step('return bin', plan=2, tone='good', expand=lambda s: [('out', k) for k in range(5)], title=lambda s: f'Bit for place {2 ** s._sub[1]}: {(s.total >> s._sub[1]) & 1}', say=out67)],
      facts=lambda s: ([('a', int(s.a[:s._sub[1] + 1], 2) if s._sub[0] == 'a' else s.first, 'info'), ('b', int(s.b[:s._sub[1] + 1], 2) if s._sub[0] == 'b' else s.second if s._sub[0] != 'a' else None, 'info'),
                       ('sum', s.total if s._sub[0] in ('add', 'out') else None, 'good')] if s._sub else []),
      outro=lambda s: f'The answer is "{s._result}". But real inputs can have thousands of bits, far past what a fixed-size integer holds.')

def cols67(s): return len(s.answer or [])
def view67f(s):
    n = cols67(s)
    bits_ = list(s.answer or [])[::-1]
    result = [''] * (5 - n) + bits_
    carry = [''] * 5
    a, b = s._init.a, s._init.b
    c = 0
    for k in range(min(n + 1, 5)):
        carry[4 - k] = str(c)
        total = c + (int(a[-1 - k]) if k < len(a) else 0) + (int(b[-1 - k]) if k < len(b) else 0)
        c = total // 2
    if s._phase == 'start': carry[4] = '0'
    mk = {}
    if s._phase == 'step':
        col = 5 - n
        mk = {(r, col): 'active' for r in (0, 1, 2)}
        mk[3, col] = 'good'
        if col: mk[0, col - 1] = 'alt'
    if s._phase == 'end': mk = {(3, c_): 'good' for c_ in range(5)}; carry = [str(x) for x in (1, 1, 1, 0, 0)]
    return [grid67(s, result, carry, mk)]
def total67(s):
    k = cols67(s) - 1; a, b = s.a, s.b
    parts = ([a[-1 - k]] if k < len(a) else []) + ([b[-1 - k]] if k < len(b) else [])
    prev = 0
    for j in range(k):
        prev = (prev + (int(a[-1 - j]) if j < len(a) else 0) + (int(b[-1 - j]) if j < len(b) else 0)) // 2
    return parts, prev, sum(map(int, parts)) + prev
def calc67(s):
    parts, c, total = total67(s)
    return ' + '.join(parts + [f'carry {c}']) + f' = {total}'
def col67(s):
    k = cols67(s) - 1; parts, c, total = total67(s)
    if k == 0: return 'Start at the rightmost column, as on paper. A total of 1 is written down as is, and nothing is carried.'
    if total == 2 and len(parts) == 2: return 'Two 1s make 2, which in binary is "10": write 0 and carry 1 to the column on the left.'
    if total == 3: return 'Both bits and the carry are 1. 3 is "11" in binary: write 1, and carry 1 again.'
    if len(parts) == 1: return 'b has run out of bits, but the carry has not. 1 + 1 gives 2 again: write 0, carry 1.'
    return 'Both strings are used up and only the carry remains. It becomes a new leading 1.'
scene(67, 'fast', view=view67f, start='while left',
      plan=['Start at the rightmost column', 'Add both bits and the carry', 'Write total mod 2, carry the rest'],
      intro='Add column by column, right to left, keeping only a carry. The loop runs while either string has bits left, or a carry is waiting.',
      steps=[step('carry=total//2', plan=2, tone='move', title=lambda s: f'Place {PLACES67[5 - cols67(s)]}: write {s.answer[-1]}, carry {s.carry}', calc=calc67, say=col67)],
      outro=lambda s: f'Reading the sum row gives "{s._result}". It works for strings of any length, since no big number is ever formed.')

# ---------------------------------------------------------------- 2461 Maximum Sum of Distinct Subarrays With Length K
def view2461b(s):
    end = s._phase == 'end'
    nums = s._init.nums
    l, r = (None, None) if end or s._sub is None else (s.left, s.right)
    ok = s._sub == 'ok'
    mk = {}
    if l is not None:
        for k in range(l, r + 1): mk[k] = 'good' if ok else 'bad' if nums[l:r + 1].count(nums[k]) > 1 else 'info'
    if end: mk = {2: 'good', 3: 'good', 4: 'good'}
    return [array('nums', nums, ptr=[('left', l, 'info'), ('right', r, 'info')] if l is not None else [], mark=mk, window=(l, r, 'good' if ok else 'bad') if l is not None else None)]
def ok2461(s):
    total = sum(s.window)
    if s.left == 0: return f'All three values differ, so this window counts. Its sum, {total}, is the first best.'
    if total == s.best and total > (s._prev.best or 0): return f'Again all different, and {total} beats {s._prev.best}.'
    return f'All different, but {total} does not beat {s.best}.'
def bad2461(s):
    d = max(s.window, key=s.window.count)
    if s.window.count(d) == 3: return f'The window is three copies of {d}. Not allowed, however large the sum.'
    return f'{d} appears twice, so this window is disqualified even though its sum is {sum(s.window)}.'
scene(2461, 'brute', view=view2461b, start='for left',
      plan=['Take each window of size k', 'Are all its values different?', 'If so, compare its sum with the best'],
      intro=lambda s: f'Look for the largest sum among windows of {s.k} neighbours with no repeated value. The direct way: check every window from scratch.',
      steps=[step('best=max', plan=2, tone='good', expand=lambda s: ['ok'], title=lambda s: f'Window from {s.left}: allowed', calc=lambda s: f'{" + ".join(map(str, s.window))} = {sum(s.window)}', say=ok2461),
             step('if len(set(window))==k', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['bad'], title=lambda s: f'Window from {s.left}: repeated value', say=bad2461)],
      facts=lambda s: [('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. Neighbouring windows share all but one value at each end, yet every sum and distinctness check started over.')

def view2461f(s):
    end = s._phase == 'end'
    nums = s._init.nums
    r = None if end or s._sub is None else s.right
    l = None if r is None else s.left
    ok = s._sub == 'ok'
    counts = {4: 1, 2: 1, 9: 1} if end else s.counts or {}
    mk = {}
    if r is not None:
        for k in range(l, r + 1): mk[k] = 'good' if ok else 'bad' if counts.get(nums[k], 0) > 1 else 'info'
        for k in range(l): mk[k] = 'dim'
    if end: mk = {2: 'good', 3: 'good', 4: 'good'}
    return [array('nums', nums, ptr=[('left', l, 'info'), ('right', r, 'active')] if r is not None else [], mark=mk, window=(l, r, 'good' if ok else 'info') if r is not None else None),
            mapping('Window: value → copies', counts, side=False, mark={v: 'bad' for v, c in counts.items() if c > 1})]
def slid2461(s):
    out = s._init.nums[s.left - 1] if s.left else None
    return out
def ok2461f(s):
    n, total = s.number, s.current_sum
    if s.left == 0: return f'The window is full and holds {len(s.counts)} different values, so its sum {total} is the first best.'
    if total > (s._prev.best or 0): return f'{n} comes in and {slid2461(s)} leaves. Three counters means three different values, and {total} is a new best.'
    return f'Still all different, but {total} is below {s.best}.'
def no2461(s):
    n = s.number
    if s.right < s.k - 1: return f'The window is still filling: {s.right + 1} of {s.k} values. Add {n} to the sum and to its counter.' if s.right else f'Grow the window to the right, keeping its sum and a count of each value. {n} goes in.'
    if len(s.counts) == 1: return f'Now all three slots are 9: one counter, three copies. The repeat rules the window out.'
    return f'{n} enters and {slid2461(s)} leaves. Only {len(s.counts)} counters for {s.k} values reveals a repeat at a glance.'
scene(2461, 'fast', view=view2461f, start='for right',
      plan=['Add the value entering on the right', 'Too wide? Remove the value on the left', 'k counters means all different'],
      intro='Slide one window along. Only two values change per move, so update the sum and a count of each value instead of starting over.',
      steps=[step('best=max', plan=2, tone='good', expand=lambda s: ['ok'], title=lambda s: f'All different: sum {s.current_sum}', say=ok2461f),
             step('if right-left+1==k and', plan=lambda s: 0 if s.right < s.k - 1 else 2, tone=lambda s: 'info' if s.right < s.k - 1 else 'bad', where=lambda s: not s._branch, expand=lambda s: ['no'],
                  title=lambda s: f'Take in {s.number}' if s.right < s.k - 1 else 'A value repeats: not allowed', say=no2461)],
      facts=lambda s: [('sum', s.current_sum if s._phase == 'step' else None, 'info'), ('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. Each value entered once and left at most once.')

# ---------------------------------------------------------------- 1438 Longest Subarray With Absolute Diff <= Limit
def view1438b(s):
    end = s._phase == 'end'
    nums = s._init.nums
    l, r = (None, None) if end or s._sub is None else (s.left, s.right)
    bad = s._sub == 'bad'
    mk = {}
    if l is not None:
        mk = {k: 'info' for k in range(l, r + 1)}
        for k in range(l, r + 1):
            if nums[k] in (s.minimum, s.maximum): mk[k] = 'bad' if bad else 'alt'
    if end: mk = {k: 'good' for k in range(2, 6)}
    return [array('nums (lowest and highest in the window stand out)', nums, ptr=[('left', l, 'info'), ('right', r, 'active')] if l is not None else [], mark=mk,
                  window=(l, r, 'bad' if bad else 'info') if l is not None else None)]
diff1438 = lambda s: f'{s.maximum} − {s.minimum} = {s.maximum - s.minimum}'
def ok1438(s):
    n, v = s.right - s.left + 1, s.nums[s.right]
    if s.right == 0: return f'A single value differs from itself by 0, so length 1 is a safe start. The limit is {s.limit}.'
    if s.right == len(s.nums) - 1:
        if s.left == 2: return f'The {v} fits between the values already there. Length {n} reaches the end and is the best so far.'
        return f'This start reaches the end with length {n}, short of {s.best}.'
    if s.right == s.left: return f'A new start at position {s.left}: {v} alone is valid, with a gap of 0. Extend from here.'
    if n > s._prev.best: return f'The spread stays within {s.limit}, so length {n} is a new best.'
    return f'Adding {v} keeps the gap within {s.limit}, but length {n} does not beat {s.best}.'
scene(1438, 'brute', view=view1438b, start='for left',
      plan=['Fix a left end', 'Extend right, tracking lowest and highest', 'Stop once their gap exceeds the limit'],
      intro=lambda s: f'No two values in the subarray may differ by more than {s.limit}. Only the highest and lowest matter. Try every start and extend it.',
      steps=[step('if maximum-minimum>limit', plan=2, tone='bad', where=lambda s: s._branch, expand=lambda s: ['bad'], title=lambda s: f'Start {s.left}: {s.nums[s.right]} breaks it', calc=diff1438,
                  say=lambda s: f'Adding {s.nums[s.right]} stretches the gap past {s.limit}. Any longer subarray from position {s.left} keeps both offenders, so stop.'),
             step('best=max', plan=1, tone='good', expand=lambda s: ['ok'],
                  title=lambda s: f'Start {s.left}: length {s.right - s.left + 1} works', calc=diff1438, say=ok1438)],
      facts=lambda s: [('limit', s.limit, 'alt'), ('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. Every start rebuilt its lowest and highest from nothing, repeating most of the previous work.')

def view1438f(s):
    end = s._phase == 'end'
    nums = s._init.nums
    r = None if end or s._sub is None else s.right
    l = None if r is None else s.left
    hi, lo = list(s.max_indices or []), list(s.min_indices or [])
    bad = r is not None and nums[hi[0]] - nums[lo[0]] > s.limit
    mk = {}
    if r is not None:
        mk = {k: 'dim' for k in range(l)}
        mk.update({k: 'info' for k in range(l, r + 1)})
        mk[hi[0]] = mk[lo[0]] = 'bad' if bad else 'alt'
    if end: mk = {k: 'good' for k in range(2, 6)}
    return [array('nums', nums, ptr=[('left', l, 'info'), ('right', r, 'active')] if r is not None else [], mark=mk, window=(l, r, 'bad' if bad else 'info') if r is not None else None),
            queue('Candidates for highest (front is the highest)', [nums[i] for i in hi], mark={0: 'alt'}),
            queue('Candidates for lowest (front is the lowest)', [nums[i] for i in lo], mark={0: 'alt'})]
gap1438 = lambda s: s.nums[s.max_indices[0]] - s.nums[s.min_indices[0]]
calc1438 = lambda s: f'{s.nums[s.max_indices[0]]} − {s.nums[s.min_indices[0]]} = {gap1438(s)}' + (f' > {s.limit}' if gap1438(s) > s.limit else f' ≤ {s.limit}')
def enter1438(s):
    n = s.number
    if s.right == 0: return f'{n} is both the highest and the lowest candidate. Each queue keeps only values that could still become the extreme.'
    if gap1438(s) > s.limit: return f'{n} joins. The front values now differ by more than {s.limit}, so the window must shrink from the left.'
    if len(s.max_indices) == 1: return f'{n} beats every earlier high candidate. They are older and smaller, so they can never be the highest again: drop them.'
    if len(s.min_indices) == 1: return f'{n} is lower than everything waiting in the low queue, which is therefore cleared down to {n}.'
    return f'{n} removes candidates it dominates and lines up behind the rest, ready for when the fronts leave.'
def gap1438f(s):
    out = [s.nums[i] for i in reversed(s._prev.min_indices) if i not in s.min_indices]
    return f'{" then ".join(map(str, out))} left the low queue one at a time: each is older and larger than {s.number}.'
def left1438(s):
    out = s.nums[s.left - 1]
    return f'{out} leaves the window. It was a front candidate, so it leaves that queue too, and the next one is already waiting.'
scene(1438, 'fast', view=view1438f, start='for right',
      plan=['Add the new value to both queues', 'Drop values it makes useless', 'Gap too big? Move left forward', 'Record the window length'],
      intro='Keep one window and two queues: one remembers who could be its highest, the other who could be its lowest. Both answers are then at the fronts.',
      gap=gap1438f,
      steps=[step('min_indices.append', plan=1, tone=lambda s: 'bad' if gap1438(s) > s.limit else 'info', expand=lambda s: ['in'], title=lambda s: f'{s.number} enters the window', calc=calc1438, say=enter1438),
             step('left+=1', plan=2, tone='move', expand=lambda s: ['out'], title=lambda s: f'Move left to {s.left}', calc=calc1438, say=left1438),
             step('best=max', plan=3, tone='good', expand=lambda s: ['best'], where=lambda s: s.best > (s._prev.best or 0), title=lambda s: f'New best length: {s.best}',
                  say=lambda s: 'One value is trivially within the limit.' if s.best == 1 else f'The window from {s.left} to {s.right} is valid and longer than any before it.')],
      facts=lambda s: [('limit', s.limit, 'alt'), ('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. Each position entered and left each queue at most once, so the whole run is one pass.')

# ---------------------------------------------------------------- 1423 Maximum Points You Can Obtain from Cards
example(1423, {'cardPoints': [6, 2, 1, 3, 1, 4, 5], 'k': 3}, 15)
def taken1423(cards, a, b):
    return {**{i: 'info' for i in range(a)}, **{i: 'alt' for i in range(len(cards) - b, len(cards))}}
def view1423b(s):
    end = s._phase == 'end'
    c = s._init.cardPoints
    mk = {}
    if end: mk = taken1423(c, 1, 2)
    elif s._sub: mk = taken1423(c, s.left_count, s.right_count)
    return [array('Cards (blue: from the left, purple: from the right)', c, mark=mk)]
def split1423(s):
    a, b = s.left_count, s.right_count
    if a == 0: return 'Start by taking all three cards from the right end. That sets the first score to beat.'
    if b == 0: return f'All three from the left score {s.score}. No other split exists.'
    if s.score > (s._prev.best or 0): return f'One card from the left and two from the right gives {s.score}, better than {s._prev.best}.'
    return f'Two from the left and one from the right gives {s.score}, below {s.best}.'
def sum1423(s):
    c = s.cardPoints
    return ' + '.join(map(str, c[:s.left_count] + c[len(c) - s.right_count:])) + f' = {s.score}'
scene(1423, 'brute', view=view1423b, start='for left_count',
      plan=['Choose how many come from the left', 'The rest come from the right', 'Add them up, keep the best'],
      intro=lambda s: f'Take exactly {s.k} cards, one at a time from either end. The order does not matter: only how many come from each side. Try every split.',
      steps=[step('best=max', plan=2, tone=lambda s: 'good' if s.score > (s._prev.best or 0) else 'info', expand=lambda s: ['split'],
                  title=lambda s: f'{s.left_count} from the left, {s.right_count} from the right', calc=sum1423, say=split1423)],
      facts=lambda s: [('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. Each split added its cards from scratch, though neighbouring splits share all but one swap.')

def view1423f(s):
    c, k = s._init.cardPoints, s._init.k
    mk, ptr = {}, []
    if s._phase == 'end': mk = taken1423(c, 1, 2)
    elif s._sub == 'fill': mk = taken1423(c, s.index + 1, 0)
    elif s._sub == 'first': mk = taken1423(c, k, 0)
    elif s._sub == 'swap':
        mk = taken1423(c, k - s.index, s.index)
        mk[s.left] = 'bad'
        ptr = [('out', s.left, 'bad'), ('in', s.right, 'alt')]
    return [array('Cards (blue: from the left, purple: from the right)', c, ptr=ptr, mark=mk)]
def swap1423(s):
    out, inn, v = s.cardPoints[s.left], s.cardPoints[s.right], s.current_sum
    if v > (s._prev.best or 0): return f'Give up the {out} and take the {inn} from the far end instead. The score becomes {v}, a new best.'
    if inn > out: return f'Trading {out} for {inn} helps: {v}.'
    return f'Trading the {out} for only a {inn} drops the score to {v}. The best stays {s.best}.'
scene(1423, 'fast', view=view1423f, start='for index',
      plan=['Start with all k cards from the left', 'Swap one left card for a right card', 'Keep the best score seen'],
      intro='Splits next to each other differ by one card. So compute one score, then turn it into the next with a single swap.',
      steps=[step('current_sum+=cardPoints[index]', plan=0, tone='info', expand=lambda s: ['fill'], title=lambda s: f'Take the left card worth {s.cardPoints[s.index]}',
                  say=lambda s: 'First build the score of one extreme split: everything from the left.' if s.index == 0 else f'The left hand now totals {s.current_sum}.' if s.index < s.k - 1 else f'That is {s.k} cards, the most allowed.'),
             step('best=current_sum', plan=2, tone='good', expand=lambda s: ['first'], title=lambda s: f'First score: {s.best}', say='With all cards from the left as the starting point, every other split is one or more swaps away.'),
             step('best=max', plan=1, tone=lambda s: 'good' if s.current_sum > (s._prev.best or 0) else 'info', expand=lambda s: ['swap'],
                  title=lambda s: f'Swap a {s.cardPoints[s.left]} for a {s.cardPoints[s.right]}',
                  calc=lambda s: f'{s.current_sum - s.cardPoints[s.right] + s.cardPoints[s.left]} − {s.cardPoints[s.left]} + {s.cardPoints[s.right]} = {s.current_sum}', say=swap1423)],
      facts=lambda s: [('score', s.current_sum if s._phase == 'step' else None, 'info'), ('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. After the first sum, each of the {s._init.k} swaps cost one subtraction and one addition.')

# ---------------------------------------------------------------- 1358 Number of Substrings Containing All Three Characters
example(1358, {'s': 'abbcab'}, 8)
def view1358b(s):
    end = s._phase == 'end'
    text = s._init.s
    l, r = (None, None) if end or not s._sub else (s.left, s.right)
    tone = 'good' if s._sub == 'hit' else 'info'
    mk = {} if l is None else {k: tone for k in range(l, r + 1)}
    ptr = [('start', l, 'info'), ('end', r, 'good' if s._sub == 'hit' else 'active')] if l is not None else []
    return [array('s (green: a substring that is counted)', list(text), ptr=ptr, mark=mk, window=(l, r, tone) if l is not None else None)]
part1358 = lambda s: s.s[s.left:s.right + 1]
def hit1358(s):
    part, c = part1358(s), s.s[s.right]
    if len(set(s.s[s.left:s.right])) == 3: return f'"{part}" still holds a, b and c: adding "{c}" loses nothing. One more for start {s.left}.'
    if s.right == len(s.s) - 1: return f'Only at the very last letter does start {s.left} collect all three, giving a single substring, "{part}".'
    return f'"{part}" is the first from start {s.left} with a, b and c. Longer ones keep all three, so keep extending and counting.'
def miss1358(s):
    have = ' and '.join(sorted(s.seen))
    if s.right < len(s.s) - 1: return f'From position {s.left}, "{part1358(s)}" holds only {have}. Extend by one more letter.'
    if len(s.seen) > 1: return f'The text runs out with only {have} collected, so no substring from position {s.left} qualifies.'
    return f'The last letter alone holds only {have}.'
scene(1358, 'brute', view=view1358b, start='for left',
      plan=['Fix a start', 'Extend until a, b and c are all inside', 'Count every substring that has all three'],
      intro='Count the substrings holding at least one a, one b and one c. The direct way: from every start, extend letter by letter and test each one.',
      steps=[step('total+=1', plan=2, tone='good', expand=lambda s: ['hit'], title=lambda s: f'Count "{part1358(s)}"', calc=lambda s: f'total = {s.total}', say=hit1358),
             step('if len(seen)==3', plan=1, tone='bad', expand=lambda s: ['miss'], where=lambda s: not s._branch,
                  title=lambda s: f'"{part1358(s)}": ' + ('nothing to count' if s.right == len(s.s) - 1 else 'a letter is missing'), say=miss1358)],
      facts=lambda s: [('total', s.total, 'good')],
      outro=lambda s: f'The answer is {s._result}. Each start walked forward again, although the next start needs almost the same letters.')

def view1358f(s):
    end = s._phase == 'end'
    text = s._init.s
    r = None if end or s._phase == 'start' else s.right
    seen = s.last_seen or {'a': -1, 'b': -1, 'c': -1}
    mk = {}
    if r is not None:
        mk = {k: 'good' for k in range(s.earliest + 1)}
        mk.update({v: 'alt' for v in seen.values() if v >= 0 and v > s.earliest})
        if s.earliest >= 0: mk[s.earliest] = 'pink'
    ptr = [('end', r, 'active')] if r is not None else []
    low = min(seen, key=seen.get)
    return [array('s (green and pink: starts that work for this end)', list(text), ptr=ptr, mark=mk),
            mapping('Latest position of each letter (−1: not yet)', seen, side=False, mark={low: 'pink'} if r is not None else {})]
def count1358(s):
    e, r = s.earliest, s.right
    if r == 0: return 'Ask a different question: how many valid substrings END here? With b and c not yet seen, none.'
    if e < 0: return f'Still no c, so no substring ending at position {r} can qualify.' if r == 2 else f'c has not appeared yet. Position {r} contributes nothing.'
    if e == 0: return 'All three have appeared. The one seen longest ago is at position 0, so only a start at 0 includes it.'
    if r == 4: return f'The new a moves a forward, leaving b at position {e} as the oldest. Starts 0 to {e} include all three: {e + 1} substrings.'
    return f'Now the c at position {e} is the oldest. Any start at or before it works, giving {e + 1} substrings.'
scene(1358, 'fast', view=view1358f, start='for right',
      plan=['Read the next letter', 'Note where each letter last appeared', 'Starts up to the oldest of them all work'],
      intro='For each end position, a substring is valid when it starts early enough to include the latest a, the latest b and the latest c.',
      steps=[step('total+=earliest+1', plan=2, tone=lambda s: 'good' if s.earliest >= 0 else 'info', title=lambda s: f'End at {s.right}: add {s.earliest + 1}', calc=lambda s: 'a letter is still missing: 0 starts' if s.earliest < 0 else f'oldest of the three is at {s.earliest}: {s.earliest + 1} valid start' + ('s' if s.earliest else ''), say=count1358)],
      facts=lambda s: [('total', s.total, 'good')],
      outro=lambda s: f'The answer is {s._result}. One pass, remembering just three positions.')

# ---------------------------------------------------------------- 1456 Maximum Number of Vowels in a Substring of Given Length
def vmarks1456(text, l, r):
    return {k: 'good' if text[k] in 'aeiou' else 'info' for k in range(l, r + 1)}
def view1456(s):
    end = s._phase == 'end'
    text = s._init.s
    l = r = None
    if not end and s._sub:
        r = s.right
        l = s.left
    if end: l, r = 3, 5
    out = [('left', l, 'info'), ('right', r, 'active')] if l is not None else []
    mk = vmarks1456(text, l, r) if l is not None else {}
    return [array('s (green: vowels inside the window)', list(text), ptr=out, mark=mk, window=(l, r, 'info') if l is not None else None)]
def win1456b(s):
    part = s.s[s.left:s.right + 1]; n = s.count
    if s.left == 0: return f'Look at all {s.k} letters of "{part}" and count the vowels: {n}. That is the first best.'
    if n == s.k: return f'Every letter of "{part}" is a vowel. No window of {s.k} can do better, though this method carries on.'
    if n > (s._prev.best or 0): return f'"{part}" is checked letter by letter: {n} vowels, a new best.'
    if s.right == len(s.s) - 1: return f'The last window, "{part}", has only {n}.'
    return f'"{part}" has {n}, no improvement on {s.best}.'
scene(1456, 'brute', view=view1456, start='for left',
      plan=['Take each window of length k', 'Count its vowels from scratch', 'Keep the largest count'],
      intro=lambda s: f'Find the most vowels in any {s.k} neighbouring letters. The direct way: count each window separately.',
      steps=[step('best=max', plan=1, tone=lambda s: 'good' if s.count > (s._prev.best or 0) else 'info', expand=lambda s: ['win'],
                  title=lambda s: f'"{s.s[s.left:s.right + 1]}": {s.count} vowel' + ('' if s.count == 1 else 's'), say=win1456b)],
      facts=lambda s: [('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. Two neighbouring windows share {s._init.k - 1} letters, and those were counted again every time.')

def slide1456(s):
    new = s.char; old = s.s[s.left - 1] if s.left else None
    nv, ov = new in s.vowels, old is not None and old in s.vowels
    if old is None: return f'The window reaches length {s.k} for the first time, with {s.count} vowel. Now it can start sliding.'
    if nv and ov: return f'Vowel "{new}" in, vowel "{old}" out: they cancel and the count stays {s.count}.'
    if nv: return f'"{new}" enters as a vowel and "{old}" leaves as a consonant, so the count rises to {s.count}.'
    if ov: return f'A consonant, "{new}", replaces the vowel "{old}": the count falls to {s.count}.'
    return f'Neither "{new}" nor "{old}" is a vowel, so nothing changes.'
scene(1456, 'fast', view=view1456, start='for right',
      plan=['Let the new letter in', 'Let the oldest letter out', 'Keep the largest count'],
      intro='Sliding the window by one changes only two letters. Adjust the count for those two instead of counting the whole window again.',
      steps=[step('count+=int', plan=0, tone='info', expand=lambda s: ['in'], where=lambda s: s.right < s.k - 1, title=lambda s: f'"{s.char}" enters the window',
                  say=lambda s: f'Fill the first window. "{s.char}" is a vowel, so count it.' if s.right == 0 else f'"{s.char}" is not a vowel. The count stays {s.count} while the window grows.'),
             step('best=max', plan=lambda s: 1 if s.left else 2, tone=lambda s: 'good' if s.count > (s._prev.best or 0) else 'move', expand=lambda s: ['win'],
                  title=lambda s: f'"{s.s[s.left:s.right + 1]}": count {s.count}', say=slide1456)],
      facts=lambda s: [('vowels', s.count if s._phase == 'step' else None, 'info'), ('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. Every letter was added once and removed at most once.')

# ---------------------------------------------------------------- 1493 Longest Subarray of 1's After Deleting One Element
example(1493, {'nums': [0, 1, 1, 1, 0, 1, 1, 0, 1]}, 5)
def runs1493(xs):
    best = (0, 0); n = 0
    for i, v in enumerate(xs):
        n = n + 1 if v == 1 else 0
        if n > best[0]: best = (n, i)
    return best
def view1493b(s):
    end = s._phase == 'end'
    nums = s._init.nums
    d = 4 if end else s.index if s._sub else None
    mk = {d: 'bad'} if d is not None else {}
    rest = [] if d is None else nums[:d] + nums[d + 1:]
    n, last = runs1493(rest)
    return [array('nums (red: the deleted element)', nums, ptr=[('delete', d, 'bad')] if d is not None else [], mark=mk),
            array('What is left, longest run of 1s in green', rest if rest else [''] * (len(nums) - 1), mark={k: 'good' for k in range(last - n + 1, last + 1)} if rest else {})]
best1493 = lambda s: max(s.best or 0, runs1493(s.remaining)[0])
def del1493(s):
    i, n = s.index, runs1493(s.remaining)[0]
    if i == 0: return f'Exactly one element must go. Deleting the leading 0 leaves a longest run of {n}.'
    if s.nums[i] == 1: return {1: f'Deleting a 1 shortens its own group: the best run here is only {n}.', 2: f'A 1 from the middle of the first group is no better, again {n}.', 3: f'The third 1 of that group gives {n} too: its neighbour 0 still blocks the next group.'}.get(i, f'Removing the 1 at position {i} joins nothing, so the run stays at {n}.')
    if i == 4: return f'Deleting this 0 glues three 1s to two 1s: a run of {n}.'
    return f'This 0 separates two 1s from one, so removing it gives {n}.'
def gap1493(s):
    xs = s._prev.remaining
    runs = [len(g) for g in ''.join(map(str, xs)).split('0') if g]
    return f'After deleting position {s._prev.index}, every value left was read in turn. Its runs of 1s: {", ".join(map(str, runs))}. Longest: {max(runs)}.'
scene(1493, 'brute', view=view1493b, start='for index', gap=gap1493,
      plan=['Delete one element', 'Scan what is left for the longest run', 'Keep the best over all deletions'],
      intro='One element must be deleted, then we want the longest unbroken run of 1s. The direct way: try deleting each element in turn.',
      steps=[step('remaining=', plan=1, tone=lambda s: 'good' if runs1493(s.remaining)[0] > (s.best or 0) else 'info', expand=lambda s: ['del'],
                  title=lambda s: f'Delete position {s.index}: run of {runs1493(s.remaining)[0]}', say=del1493)],
      facts=lambda s: [('best', best1493(s) if s._phase == 'step' else s.best or 0, 'good')],
      outro=lambda s: f'The answer is {s._result}. Every deletion rescanned almost the whole array.')

def view1493f(s):
    end = s._phase == 'end'
    nums = s._init.nums
    r = None if end or s._phase == 'start' else s.right
    l = None if r is None else s.left
    bad = (s.zeros or 0) > 1
    mk = {}
    if r is not None:
        mk = {k: 'dim' for k in range(l)}
        mk.update({k: 'bad' if nums[k] == 0 else 'info' for k in range(l, r + 1)})
    if end: mk = {k: 'good' for k in (1, 2, 3, 5, 6)}; mk[4] = 'bad'
    return [array('nums (red: zeros inside the window)', nums, ptr=[('left', l, 'info'), ('right', r, 'active')] if r is not None else [], mark=mk,
                  window=(l, r, 'bad' if bad else 'info') if r is not None else None)]
def grow1493(s):
    r, l, z = s.right, s.left, s.zeros
    if r == 0: return 'A window may hold one zero, the element we will delete. Its score is its length minus 1, so here 0.'
    if r == 1: return 'The window has one zero and one 1. Delete the zero and a single 1 remains.'
    if r == 6: return f'Two more 1s after the zero. Deleting it joins {r - l} ones, the best yet.'
    if r == 8: return f'The final window scores {r - l}, so {s.best} stands.'
    return f'Still just {z} zero. The score grows to {r - l}.'
def shrink1493(s):
    gone = s.nums[s.left - 1]
    if gone == 0: return f'That was the older zero. Only one remains, so the window is legal again, starting at {s.left}.'
    if s.left == 3: return 'The 1 at position 2 is gone, but both zeros are still inside. Keep going.'
    return f'Dropping the 1 at position {s.left - 1} does not help yet: the old zero is further right.'
scene(1493, 'fast', view=view1493f, start='for right',
      plan=['Grow the window to the right', 'Two zeros? Shrink from the left', 'Score is the window length minus 1'],
      intro='Turn the deletion around: find the longest window containing at most one zero. Deleting that zero leaves only 1s.',
      steps=[step('zeros+=1', plan=1, tone='bad', where=lambda s: s.zeros == 2, title=lambda s: f'A second zero enters at position {s.right}',
                  say=lambda s: 'Only one element may be deleted, so a window with two zeros is not allowed. The left edge must move.' if s.right == 4 else 'Again two zeros inside. Shrink until the older one has been passed.'),
             step('best=max', where=lambda s: s._prev.right != s.right, plan=2, tone=lambda s: 'good' if s.right - s.left > (s._prev.best or 0) else 'info', title=lambda s: f'Window {s.left} to {s.right} scores {s.right - s.left}',
                  say=grow1493),
             step('left+=1', plan=1, tone='move', title=lambda s: f'Two zeros: move left to {s.left}', say=shrink1493)],
      facts=lambda s: [('zeros inside', s.zeros if s._phase == 'step' else None, 'bad'), ('best', s.best, 'good')],
      outro=lambda s: f'The answer is {s._result}. The left edge only ever moved forward, so this is a single pass.')

# ---------------------------------------------------------------- 1838 Frequency of the Most Frequent Element
example(1838, {'nums': [5, 1, 3, 12, 3, 8], 'k': 8}, 4)
def cost1838(nums, l, r): return sum(nums[r] - nums[k] for k in range(l, r + 1))
def bars1838(s, l, r, ptr, mk=None):
    nums = s.nums
    water = {} if l is None else {k: (nums[r], 'info') for k in range(l, r + 1)}
    return [bars('Values (blue: the increments needed to level up)', nums, ptr=ptr, water=water, mark=mk or {})]
def view1838b(s):
    end = s._phase == 'end'
    if end:
        s_nums = sorted(s._init.nums)
        return [bars('Values (blue: the increments needed to level up)', s_nums, water={k: (5, 'info') for k in range(4)}, mark={k: 'good' for k in range(4)})]
    if s._sub not in ('full', 'break'): return bars1838(s, None, None, [])
    r, over = s.right, s._sub == 'break'
    l = s.left + 1 if over else s.left
    ptr = [('target', r, 'active'), ('too far', s.left, 'bad') if over else ('farthest', l if l != r else None, 'good')]
    return bars1838(s, l, r, ptr, {s.left: 'bad'} if over else {r: 'active'})
def walk1838(s):
    r, l = s.right, s.left
    target, v = s.nums[r], s.nums[l]
    if r == 0: return aim1838(s)
    if l == r: return f'Aim for {target} at position {r}. It needs no increments itself. Now walk left and pay for each neighbour.'
    done = f' Nothing is left to the left: {r + 1} values can all equal {target}.' if l == 0 else ''
    if target == v: return f'The {v} at position {l} already equals {target}, so it is free: cost stays {s.cost}.' + done
    spent = 'exactly the whole budget' if s.cost == s.k else f'within {s.k}'
    return f'Raising the {v} at position {l} to {target} costs {target - v} more. Total {s.cost}, {spent}.' + done
def aim1838(s):
    r, nums = s.right, s.nums
    if r == 0: return 'The smallest value has nothing below it to raise, so its group is just itself.'
    n = r - s.left
    return f'Also lifting the {nums[s.left]} would cost {s.cost} in total, over {s.k}. So {nums[r]} reaches {n} copies, and values further left cost even more.'
sort1838 = step('nums=sorted', plan=0, tone='move', title='Sort the values', say='Only increments are allowed, so the cheapest values to raise into a target are those just below it. Sorting puts them side by side.')
scene(1838, 'brute', view=view1838b,
      plan=['Sort the values', 'Pick a target value', 'Walk left, paying to raise each value', 'Stop when the budget is exceeded'],
      intro=lambda s: f'With at most {s.k} increments of 1, make as many elements equal as possible. Try each value as the one the others are raised to.',
      steps=[sort1838,
             step('if cost>k', plan=3, tone='bad', expand=lambda s: ['break'], where=lambda s: s._branch, title=lambda s: f'Target {s.nums[s.right]}: the budget breaks', calc=lambda s: f'cost {s.cost} > {s.k}', say=aim1838),
             step('if cost>k', plan=2, tone='good', expand=lambda s: ['full'], where=lambda s: not s._branch,
                  title=lambda s: f'Target {s.nums[s.right]}' + (' again' if s.right and s.nums[s.right] == s.nums[s.right - 1] else '') + (': all the way left' if s.left == 0 else f': start at position {s.left}' if s.left == s.right else f': include position {s.left}'),
                  calc=lambda s: f'cost {s.cost} ≤ {s.k}', say=walk1838)],
      facts=lambda s: [('budget', s.k, 'alt'), ('best', (max(s.best or 0, s.right - s.left + 1) if s._sub == 'full' else s.best) if s._phase == 'step' else None, 'good')],
      outro=lambda s: f'The answer is {s._result}. Each target re-added the costs from scratch, although the next target could reuse the window.')

def view1838f(s):
    end = s._phase == 'end'
    if end:
        return [bars('Values (blue: the increments needed to level up)', sorted(s._init.nums), water={k: (5, 'info') for k in range(4)}, mark={k: 'good' for k in range(4)})]
    if s._sub not in ('add', 'drop', 'best'): return bars1838(s, None, None, [])
    l, r = s.left, s.right
    return bars1838(s, l, r, [('left', l if l != r else None, 'info'), ('target', r, 'active')], {k: 'dim' for k in range(l)})
spend1838 = lambda s: s.nums[s.right] * (s.right - s.left + 1) - s.current_sum
calc1838 = lambda s: f'{s.nums[s.right]} × {s.right - s.left + 1} − {s.current_sum} = {spend1838(s)}' + (f' > {s.k}' if spend1838(s) > s.k else f' ≤ {s.k}')
def add1838(s):
    n, c = s.number, spend1838(s)
    if s.right == 0: return f'Start with {n} alone. The cost of a window is what it would be if all were the target, minus what it already sums to.'
    if c > s.k: return f'The target jumps to {n}, so every value in the window now needs far more. The total is over budget.'
    if n == s.nums[s.right - 1]: return f'Another {n} joins. It already matches the target, so the cost does not change.'
    return f'The target rises to {n}. The whole window can still be lifted for {c}.'
def drop1838(s):
    gone = s.nums[s.left - 1]; c = spend1838(s)
    if c > s.k: return f'Removing the {gone}, the most expensive to lift, is not yet enough. Drop another.'
    return f'With the {gone} gone the cost is {c}, affordable again. No sum had to be rebuilt.'
scene(1838, 'fast', view=view1838f,
      plan=['Sort the values', 'Add the next value as the new target', 'Too costly? Drop the smallest', 'Record the window length'],
      intro='For a sorted window raised to its largest value, the cost follows from just the window length and its sum. So one sliding window is enough.',
      steps=[sort1838,
             step('current_sum+=number', plan=1, tone=lambda s: 'bad' if spend1838(s) > s.k else 'info', expand=lambda s: ['add'], title=lambda s: f'New target: {s.number}', calc=calc1838, say=add1838),
             step('left+=1', plan=2, tone='move', expand=lambda s: ['drop'], title=lambda s: f'Drop the {s.nums[s.left - 1]} from the left', calc=calc1838, say=drop1838),
             step('best=max', plan=3, tone='good', expand=lambda s: ['best'], where=lambda s: s.best > (s._prev.best or 0), title=lambda s: f'New best: {s.best}', calc=calc1838,
                  say=lambda s: 'One element is always possible.' if s.right == 0 else f'{s.best} values can all become {s.number} within {s.k} increments.')],
      facts=lambda s: [('budget', s.k, 'alt'), ('window sum', s.current_sum if s._phase == 'step' and s._sub else None, 'info'), ('best', s.best if s._sub else None, 'good')],
      outro=lambda s: f'The answer is {s._result}. After sorting, each element enters and leaves the window at most once.')

# ---------------------------------------------------------------- 240 Search a 2D Matrix II
example(240, {'matrix': [[1, 4, 7, 11], [2, 5, 8, 12], [3, 6, 9, 16], [10, 13, 14, 17]], 'target': 14}, True)
MATRIX240 = 'Matrix (each row and each column is sorted)'
def view240b(s):
    m = s._init.matrix
    r, c = (3, 2) if s._phase == 'end' else (s.row, s.col)
    mk = {}
    if r is not None and s._phase != 'start':
        mk = {(i, j): 'done' for i in range(len(m)) for j in range(len(m[0])) if (i, j) < (r, c)}
        mk[r, c] = 'good' if m[r][c] == s._init.target else 'active'
    return [grid(MATRIX240, m, mark=mk)]
def row240(s):
    r, row, t = s.row, s.matrix[s.row], s.target
    if r == 0: return f'Four cells compared and none is {t}. Even the largest, {row[-1]}, is smaller, but this scan makes no use of that.'
    if r == 1: return f'Row 1 ends at {row[-1]}, still below {t}. It was read cell by cell anyway.'
    return f'Row {r} passes {t} between {row[-2]} and {row[-1]}. No match here either.'
scene(240, 'brute', view=view240b, start='for row',
      plan=['Go through the rows', 'Compare every cell with the target', 'Stop at a match'],
      intro=lambda s: f'Is {s.target} in the matrix? The direct way reads cell after cell and ignores the sorted order.',
      steps=[step('if matrix[row][col]==target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Found at row {s.row}, column {s.col}' if s._branch else f'Row {s.row} has no {s.target}' if s.col == len(s.matrix[0]) - 1 else f'Row {s.row}, column {s.col}: not {s.target}',
                  calc=lambda s: f'{s.matrix[s.row][s.col]} {"=" if s._branch else "≠"} {s.target}',
                  say=lambda s: f'{s.target} turns up after {s.row * len(s.matrix[0]) + s.col + 1} comparisons.' if s._branch else row240(s) if s.col == len(s.matrix[0]) - 1
                      else f'This cell holds {s.matrix[s.row][s.col]}. Move right to column {s.col + 1}.')],
      facts=lambda s: [('target', s.target, 'alt'), ('cells read', 15 if s._phase == 'end' else 0 if s.col is None else s.row * len(s.matrix[0]) + s.col + 1)],
      outro='The answer is True. In the worst case every cell is read. Sorted rows and columns allow a whole line to be discarded per comparison.')

def view240f(s):
    m = s._init.matrix
    end = s._phase == 'end'
    r, c = (3, 2) if end else (0, len(m[0]) - 1) if s._phase == 'start' else (s.row, s.col)
    mk = {(i, j): 'dim' for i in range(len(m)) for j in range(len(m[0])) if i < r or j > c}
    if s._sub == 'left': mk.update({(i, c): 'bad' for i in range(r + 1, len(m))})
    if s._sub == 'down': mk.update({(r, j): 'bad' for j in range(c)})
    hit = end or s._sub == 'hit'
    mk[r, c] = 'good' if hit else 'active'
    return [grid(MATRIX240, m, mark=mk, ptr=[('here', (r, c), 'good' if hit else 'active')])]
def left240(s):
    v, t, c = s.value, s.target, s.col
    return f'{v} is the smallest value left in column {c} and it already exceeds {t}. Everything below it is larger, so drop the whole column.'
def down240(s):
    v, t, r = s.value, s.target, s.row
    if r == 0: return f'{v} is the largest value in row 0, yet below {t}. The whole row is too small: discard it.'
    if r == 1: return f'Same reasoning again: {v} is the biggest candidate left in row 1, so row 1 goes.'
    return f'Row {r} has only {v} and smaller values still in play. None can be {t}; move down.'
scene(240, 'fast', view=view240f, start='while row',
      plan=['Start at the top right corner', 'Too big? Discard the column', 'Too small? Discard the row', 'Equal? Found it'],
      intro='Stand in the top right corner: everything to the left is smaller, everything below is larger. So one comparison tells which way to go.',
      steps=[step('col-=1', before=True, plan=1, tone='move', expand=lambda s: ['left'], title=lambda s: f'{s.value} is too big: drop column {s.col}', calc=lambda s: f'{s.value} > {s.target}', say=left240),
             step('row+=1', before=True, plan=2, tone='move', expand=lambda s: ['down'], title=lambda s: f'{s.value} is too small: drop row {s.row}', calc=lambda s: f'{s.value} < {s.target}', say=down240),
             step('if value==target', plan=3, tone='good', where=lambda s: s._branch, expand=lambda s: ['hit'], title=lambda s: f'Found {s.target}',
                  say=lambda s: f'The corner of what remains holds {s.value}, the target. Five cells were read instead of fifteen.')],
      facts=lambda s: [('target', s.target, 'alt')],
      outro=lambda s: f'The answer is True. Each step removes a row or a column, so at most {len(s._init.matrix) + len(s._init.matrix[0]) - 1} cells are ever read.')

# ---------------------------------------------------------------- 229 Majority Element II
def view229b(s):
    end = s._phase == 'end'
    nums = s._init.nums
    i = None if end else s.index
    judge = s._sub == 'judge' or end
    counts = s.counts or {}
    mk = {k: 'done' for k in range(len(nums) if judge else (i or 0))}
    if not judge and i is not None: mk[i] = 'active'
    return [array('nums', nums, ptr=[('now', i, 'active')] if i is not None and not judge else [], mark=mk),
            mapping('Count of every distinct value', counts, side=False, mark={k: 'good' if v > len(nums) // 3 else 'bad' for k, v in counts.items()} if judge else {s.number: 'info'} if i is not None else {})]
def count229(s):
    v, c = s.number, s.counts[s.number]
    if s.index == 0: return f'Tally every value. {v} appears for the first time.'
    if c == 1: return f'A new value, {v}, gets its own counter. Every distinct value needs one.'
    if c == 3: return f'{v} reaches 3, which is already more than a third of the {len(s.nums)} items.'
    return f'{v} has now been seen {c} times.'
scene(229, 'brute', view=view229b, start='for index',
      plan=['Count every value', 'Keep those above a third'],
      intro=lambda s: f'Which values appear more than {len(s.nums)} ÷ 3 times, that is, more than {len(s.nums) // 3} times? The direct way: count everything.',
      steps=[step('counts[number]=', plan=0, tone='info', title=lambda s: f'Count {s.number}', say=count229),
             step('return [number', plan=1, tone='good', expand=lambda s: ['judge'], title=lambda s: f'Keep counts above {len(s.nums) // 3}',
                  say=lambda s: f'1 and 2 each reach 3 and pass. 3 appears only {s.counts[3]} times and does not.')],
      outro=lambda s: f'The answer is {fmt(s._result)}. It needs a counter for each distinct value, which can grow with the input.')

def view229f(s):
    end = s._phase == 'end'
    nums = s._init.nums
    i = s.index if s._sub == 'vote' else None
    check = s.answer is not None and not end
    if end: mk = {k: 'good' for k, v in enumerate(nums) if v in s._result}
    elif check:
        v = s.answer[-1] if s.answer else None
        mk = {k: 'good' for k, x in enumerate(nums) if x == v}
    else:
        mk = {k: 'done' for k in range(i or 0)}
        if i is not None: mk[i] = 'active'
    a, b = s.first, s.second
    rows = [['first', '–' if a is None else a, s.count_first or 0], ['second', '–' if b is None else b, s.count_second or 0]]
    hot = {}
    if i is not None:
        if a == s.number: hot = {0: 'good'}
        elif b == s.number: hot = {1: 'good'}
        else: hot = {0: 'bad', 1: 'bad'}
    return [array('nums', nums, ptr=[('now', i, 'active')] if i is not None else [], mark=mk),
            table('Only two candidate slots', ['slot', 'value', 'votes'], rows, mark=hot),
            chips('Confirmed', s._result if end else s.answer or [], mark={len(s.answer) - 1: 'good'} if check and s.answer else {})]
scene(229, 'fast', view=view229f, start='for index',
      plan=['At most two values can qualify', 'Match or empty slot: add a vote', 'Third value: cancel three different ones', 'Recount the survivors'],
      intro='Three values cannot each fill more than a third of the array, so at most two qualify. Keep just two candidates and a vote count for each.',
      steps=[step('first,count_first=number,1', plan=1, tone='good', expand=lambda s: ['vote'], title=lambda s: f'{s.number} takes the first slot', say='The slot is empty, so the value moves in with one vote.'),
             step('count_first+=1', plan=1, tone='good', expand=lambda s: ['vote'], title=lambda s: f'Another {s.number}: {s.count_first} votes',
                  say=lambda s: 'It matches the first candidate, which gains a vote.' if s.count_first == 2 else f'The lead of {s.number} grows. It can now survive {s.count_first} cancellations.'),
             step('second,count_second=number,1', plan=1, tone='good', expand=lambda s: ['vote'], title=lambda s: f'{s.number} takes the second slot',
                  say=lambda s: f'{s.number} is not the first candidate and the second slot is free.' if s.index < 5 else f'The second slot had dropped to 0 votes, so {s.number} replaces the old value there.'),
             step('count_second+=1', plan=1, tone='good', expand=lambda s: ['vote'], title=lambda s: f'Another {s.number}: {s.count_second} votes', say=lambda s: f'{s.number} matches the second candidate.'),
             step('count_second-=1', plan=2, tone='bad', expand=lambda s: ['vote'], title=lambda s: f'{s.number} matches neither: cancel',
                  say=lambda s: f'Throw away one {s.first}, one {s.second} and this {s.number} together. Removing three different values cannot hide a real majority.' if s.count_second else f'Cancel again. The second candidate falls to 0 votes, so its slot is up for grabs.'),
             step('answer=[]', plan=3, tone='info', expand=lambda s: ['check'], title=lambda s: f'Survivors: {s.first} and {s.second}', say='Votes are not real counts. A survivor is only a suspect until it is counted in the whole array.'),
             step('answer.append', plan=3, tone='good', expand=lambda s: ['check'], title=lambda s: f'{s.candidate} is confirmed',
                  calc=lambda s: f'{s.nums.count(s.candidate)} > {len(s.nums) // 3}',
                  say=lambda s: f'The value {s.candidate} occurs {s.nums.count(s.candidate)} times in the full array, above the threshold.' if len(s.answer) == 1 else f'{s.candidate} also appears {s.nums.count(s.candidate)} times, so both candidates are real.')],
      outro=lambda s: f'The answer is {fmt(s._result)}. Two values and two counters were enough, whatever the size of the array.')

# ---------------------------------------------------------------- 930 Binary Subarrays With Sum
def view930b(s):
    end = s._phase == 'end'
    nums = s._init.nums
    l, r = (None, None) if end or not s._sub else (s.left, s.right)
    hit = s._sub == 'hit'
    return [array('nums', nums, ptr=[('start', l, 'info'), ('end', r, 'good' if hit else 'active')] if l is not None else [],
                  mark={k: 'good' if hit else 'info' for k in range(l, r + 1)} if l is not None else {}, window=(l, r, 'good' if hit else 'info') if l is not None else None)]
def hit930(s):
    if s.total == 1: return f'This subarray holds exactly {s.goal} ones, so count it. Keep extending: it is not necessarily the last.'
    if s.nums[s.right] == 0: return 'Extending by a 0 leaves the sum unchanged, so this longer subarray counts too.'
    if s.total == 3: return 'Starting one later, the sum only reaches the goal at the final element.'
    return 'Dropping the 0 in front changes nothing in the sum: one more distinct subarray.'
ends930 = lambda s: s.right == len(s.nums) - 1 and s.current_sum < s.goal
def miss930(s):
    if ends930(s):
        n = len(s.nums) - s.left
        return f'Only {n} element{"s are" if n > 1 else " is"} left from position {s.left}, with too few ones.'
    if s.current_sum > s.goal: return f'Adding this {s.nums[s.right]} lifts the sum to {s.current_sum}, past {s.goal}, so this subarray does not count.'
    return f'From position {s.left} to {s.right} the sum is {s.current_sum}, still short of {s.goal}. Extend.'
scene(930, 'brute', view=view930b, start='for left',
      plan=['Fix a start', 'Extend and keep a running sum', 'Count each time the sum equals the goal'],
      intro=lambda s: f'Count the subarrays of 0s and 1s whose sum is exactly {s.goal}. The direct way: from every start, extend and add.',
      steps=[step('total+=1', plan=2, tone='good', expand=lambda s: ['hit'], title=lambda s: f'Positions {s.left} to {s.right} count', calc=lambda s: ' + '.join(map(str, s.nums[s.left:s.right + 1])) + f' = {s.current_sum}', say=hit930),
             step('if current_sum==goal', plan=1, tone='bad', expand=lambda s: ['miss'], where=lambda s: not s._branch,
                  title=lambda s: f'Start {s.left} never reaches {s.goal}' if ends930(s) else f'Positions {s.left} to {s.right}: sum {s.current_sum}',
                  calc=lambda s: ' + '.join(map(str, s.nums[s.left:s.right + 1])) + f' = {s.current_sum}', say=miss930)],
      facts=lambda s: [('goal', s.goal, 'alt'), ('total', s.total, 'good')],
      outro=lambda s: f'The answer is {s._result}. Every start recomputed sums that earlier starts had already added.')

def prefix930(nums):
    out = [0]
    for v in nums: out.append(out[-1] + v)
    return out
def view930f(s):
    end = s._phase == 'end'
    nums = s._init.nums
    pre = prefix930(nums)
    i = s.index if s._sub else None
    shown = len(pre) if end else 1 if i is None else i + 2
    mk, pm, arcs = {}, {}, []
    if i is not None:
        starts = [j for j in range(i + 1) if pre[j] == s.required_sum]
        pm = {i + 1: 'active', **{j: 'good' for j in starts}}
        arcs = [(j, i + 1, 'good') for j in starts]
        mk = {k: 'done' for k in range(i + 1)}
        mk[i] = 'active'
        if starts: mk.update({k: 'good' for k in range(starts[-1], i + 1)})
    return [array('nums', nums, ptr=[('now', i, 'active')] if i is not None else [], mark=mk),
            array('Running sums, starting before the first element', [pre[k] if k < shown else '' for k in range(len(pre))], mark=pm, arcs=arcs, index=False),
            mapping('How often each running sum has occurred', s.prefix_counts, side=False,
                    mark={s.required_sum: 'good'} if s._sub == 'look' and s.required_sum in (s.prefix_counts or {}) else {s.prefix_sum: 'active'} if s._sub == 'store' else {})]
def look930(s):
    need, got = s.required_sum, s.prefix_counts.get(s.required_sum, 0)
    if need < 0: return f'The sum so far is {s.prefix_sum}, short of the goal. No earlier sum can be {fmt(need)}, so nothing ends here.'
    if not got: return f'No earlier running sum equals {need}.'
    if got == 1: return f'One earlier point had sum {need}. The stretch after it adds up to exactly {s.goal}: one subarray ends here.'
    return f'Sum {need} occurred {got} times, so {got} different starts give a subarray ending here. Add all {got} at once.'
def store930(s):
    v, c = s.prefix_sum, s.prefix_counts[s.prefix_sum]
    if c == 1: return f'Sum {v} is seen for the first time. A later position may need it as its starting point.'
    if s.index == 1: return 'The 0 did not change the sum, so sum 1 now has two places it can be cut.'
    return f'Sum {v} has now occurred {c} times. Each occurrence is a separate possible cut.'
scene(930, 'fast', view=view930f, start='for index',
      plan=['Add the element to the running sum', 'Look up how often sum − goal occurred', 'Record the current sum'],
      intro='A subarray sums to the goal when two running sums differ by it. Before anything is read the sum is 0, seen once: the map starts with that.',
      steps=[step('total+=', plan=1, tone=lambda s: 'good' if s.prefix_counts.get(s.required_sum) else 'info', expand=lambda s: ['look'],
                  title=lambda s: f'Sum {s.prefix_sum}: look for {fmt(s.required_sum)}', calc=lambda s: f'{s.prefix_sum} − {s.goal} = {fmt(s.required_sum)}, found {s.prefix_counts.get(s.required_sum, 0)}', say=look930),
             step('prefix_counts[prefix_sum]=', plan=2, tone='move', expand=lambda s: ['store'], title=lambda s: f'Record sum {s.prefix_sum}', say=store930)],
      facts=lambda s: [('goal', s.goal, 'alt'), ('total', s.total, 'good')],
      outro=lambda s: f'The answer is {s._result}. One pass, with a lookup in place of the inner loop.')

# ---------------------------------------------------------------- 443 String Compression
example(443, {'chars': ['a', 'a', 'a', 'b', 'c', 'c']}, [5, ['a', '3', 'b', 'c', '2']])
def view443b(s):
    end = s._phase == 'end'
    copied = end or s._sub == 'copy'
    orig = s._init.chars
    out = list(s.answer or [])
    l, r = (None, None) if copied or s._sub is None else (s.left, s.right)
    chars = out + orig[len(out):] if copied else orig
    mk = {k: 'done' for k in range(l or 0)}
    if l is not None: mk.update({k: 'active' for k in range(l, r)})
    if copied: mk = {k: 'good' if k < len(out) else 'dim' for k in range(len(chars))}
    return [array('chars', chars, ptr=[('run', l, 'active'), ('next', r, 'info')] if l is not None else [], mark=mk, window=(l, r - 1, 'active') if l is not None else None, ends=True),
            chips('Separate output', out, mark={len(out) - 1: 'good'} if s._sub in ('letter', 'digit') else {})]
def letter443(s):
    c, n = s.chars[s.left], s.right - s.left
    if n == 1: return f'"{c}" stands alone. A run of one is written as just the letter, with no number.'
    if s.left == 0: return f'The next letter differs, so the run is over: {n} copies of "{c}". First write the letter itself.'
    return f'The next run is {n} copies of "{c}". Its letter goes out first.'
scene(443, 'brute', view=view443b, start='while left',
      plan=['Measure a run of equal letters', 'Write the letter, then the count if above 1', 'Copy the output back'],
      intro='Each run of the same letter becomes the letter followed by its length. The simple way: build the compressed form separately, then copy it in.',
      steps=[step('right+=1', plan=0, tone='move', expand=lambda s: ['scan'], title=lambda s: f'The run of "{s.chars[s.left]}" reaches length {s.right - s.left}',
                  say=lambda s: f'Position {s.right - 1} is also "{s.chars[s.left]}", so it joins the run that began at position {s.left}.'),
             step('answer.append(chars[left])', plan=0, tone='info', expand=lambda s: ['letter'], title=lambda s: f'Run of "{s.chars[s.left]}": length {s.right - s.left}', say=letter443),
             step('answer.extend', plan=1, tone='good', expand=lambda s: ['digit'], title=lambda s: f'Write the count {s.count}',
                  say=lambda s: f'The {s.count} goes after the letter. A count such as 12 would take two cells, "1" and "2".' if s.left == 0 else f'Add the {s.count} behind the "{s.chars[s.left]}".'),
             step('chars[:len(answer)]=answer', plan=2, tone='move', expand=lambda s: ['copy'], title='Copy the result over the front',
                  say=lambda s: f'The {len(s.answer)} output characters replace the first {len(s.answer)} cells. The rest is ignored.')],
      outro=lambda s: f'The new length is {s._result[0]}. It works, but the separate output costs extra memory, which the problem asks to avoid.')

def view443f(s):
    end = s._phase == 'end'
    chars = s.chars if s.chars is not None else s._init.chars
    r = None if end else s.read
    w = s._result[0] if end else s.write
    if s._phase == 'start': r, w = 0, 0
    wrote = s._sub in ('letter', 'digit')
    done = (w or 0) + (1 if wrote else 0)
    mk = {k: 'good' for k in range(done)}
    if r is not None:
        mk.update({k: 'dim' for k in range(done, r)})
        if s._sub == 'scan': mk.update({k: 'active' for k in range(s.start, r)})
        if s._sub == 'begin': mk.update({k: 'active' for k in range(r, len(chars)) if all(x == chars[r] for x in chars[r:k + 1])})
    if end: mk.update({k: 'dim' for k in range(w, len(chars))})
    ptr = [('write', w, 'info')]
    if r is not None: ptr.append(('read', r, 'active'))
    return [array('chars, rewritten in place', chars, ptr=ptr, mark=mk, ends=True)]
def begin443(s):
    c = s.char
    run = 0
    while s.read + run < len(s.chars) and s.chars[s.read + run] == c: run += 1
    if s.read == 0: return f'read marks the start of a run of "{c}" and will walk to its end.'
    if run == 1: return f'The next run is a single "{c}".'
    return f'A new run begins with "{c}" and covers {run} cells.'
def scan443(s):
    c, r = s.char, s.read
    if r == len(s.chars): return f'The reader is past the last cell, so the run of "{c}" is complete.'
    if s.chars[r] == c: return f'Position {r} holds "{c}" as well, so the reader carries on.'
    return f'Position {r} holds "{s.chars[r]}", not "{c}". The run ends here.'
def letter443f(s):
    c = s.char
    if s.write == 0: return 'Write the letter at the front. It lands on a cell the reader has already passed, so nothing is lost.'
    if s.write == s.start: return f'Here the writer and the run start coincide, so "{c}" is rewritten onto itself.'
    return f'"{c}" moves left from position {s.start} to position {s.write}, into space freed by compression.'
scene(443, 'fast', view=view443f, start='while read',
      plan=['Read to the end of a run', 'Write its letter', 'Write the count if above 1'],
      intro='Compressed text is never longer than the run it replaces, so it can be written over the original. One index reads, another writes behind it.',
      steps=[step('start=read', plan=0, tone='info', expand=lambda s: ['begin'], title=lambda s: f'Read the run of "{s.char}"', say=begin443),
             step('read+=1', plan=0, tone='move', expand=lambda s: ['scan'], title=lambda s: f'"{s.char}" counted: run length {s.read - s.start}', say=scan443),
             step('chars[write]=char', plan=1, tone='good', expand=lambda s: ['letter'], title=lambda s: f'Write "{s.char}" at {s.write}', say=letter443f),
             step('chars[write]=digit', plan=2, tone='good', expand=lambda s: ['digit'], title=lambda s: f'Write the count "{s.digit}"',
                  say=lambda s: f'The run had {s.count}, so "{s.digit}" follows the letter. Longer counts are written one digit per cell.' if s.start == 0 else f'Put "{s.digit}" after the "{s.char}".')],
      outro=lambda s: f'The first {s._result[0]} cells are the answer. The array was edited with only a few variables.')

# ---------------------------------------------------------------- 165 Compare Version Numbers
example(165, {'version1': '1.02.0', 'version2': '1.2.0.3'}, -1)
def view165b(s):
    a, b = s._init.version1.split('.'), s._init.version2.split('.')
    n = max(len(a), len(b))
    split = s.first is not None and s.second is not None
    i = 3 if s._phase == 'end' else s.index if s._sub == 'cmp' else None
    rows = [x + [''] * (n - len(x)) if split else [None] * n for x in (a, b)]
    mk = {}
    if i is not None:
        for r, x in enumerate((a, b)):
            if i >= len(x): rows[r][i] = '0'
        tok = 'bad' if int(rows[0][i]) != int(rows[1][i]) else 'active'
        mk = {(r, c): 'done' for r in (0, 1) for c in range(i)}
        mk.update({(0, i): tok, (1, i): tok})
    return [grid('Revisions, split at the dots', rows, mark=mk, rows_head=['version1', 'version2'], cols_head=list(range(1, n + 1)), axis=False)]
def cmp165(s):
    i, a, b = s.index, s.a, s.b
    x, y = s.first, s.second
    if s._branch: return f'version1 has no fourth revision, so it counts as 0. {a} is below {b}: version1 is the older one.'
    if i == 0: return f'The leftmost revision matters most. Both are {a}, so look further.'
    if x[i] != y[i]: return f'"{x[i]}" and "{y[i]}" look different but are the same number, {a}. Leading zeros do not count.'
    return f'Revision {i + 1} is {a} on both sides.'
scene(165, 'brute', view=view165b, start='first=',
      plan=['Split both versions at the dots', 'Compare revisions as numbers, left to right', 'A missing revision counts as 0'],
      intro=lambda s: f'Which is newer, "{s.version1}" or "{s.version2}"? Compare revision by revision. The first difference decides.',
      steps=[step('second=', plan=0, tone='info', expand=lambda s: ['split'], title='Split into revisions', say=lambda s: f'version1 has {len(s.first)} pieces and version2 has {len(s.second)}.'),
             step('if a!=b', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'bad' if s._branch else 'info', expand=lambda s: ['cmp'],
                  title=lambda s: f'Revision {s.index + 1}: {s.a} vs {s.b}', calc=lambda s: f'{s.a} {"<" if s.a < s.b else ">" if s.a > s.b else "="} {s.b}', say=cmp165)],
      outro='The answer is −1. Splitting stores every revision, even those after the first difference.')

def view165f(s):
    end = s._phase == 'end'
    out = []
    for name, text, i, tag in (('version1', s._init.version1, s.left, 'a'), ('version2', s._init.version2, s.right, 'b')):
        if s._phase == 'start': i = 0
        if end: i = None
        mk, ptr = {6: 'bad'} if end and tag == 'b' else {}, []
        if i is not None:
            reading = s._sub == tag
            stop = min(i, len(text))
            mk = {k: 'done' for k in range(stop)}
            if reading: mk[i] = 'active'
            if i < len(text): ptr = [('here', i, 'active' if reading else 'info')]
            elif not reading: ptr = [('ran out', len(text), 'bad')]
        out.append(array(name, list(text), ptr=ptr, mark=mk, ends=True))
    return out
def digit165(s, tag):
    v, i = (s.a, s.left) if tag == 'a' else (s.b, s.right)
    text = s.version1 if tag == 'a' else s.version2
    d = int(text[i]); name = 'version1' if tag == 'a' else 'version2'
    start = i
    while start and text[start - 1] != '.': start -= 1
    if start != i: return f'The second digit of this revision is {d}: 0 × 10 + {d} = {v}. The leading zero has vanished.'
    if d == 0 and i + 1 < len(text) and text[i + 1] != '.': return f'{name} starts this revision with a 0, which leaves its value at 0 for now.'
    if i == 0: return f'Read digits of {name} up to the next dot, building the number. So far: {v}.'
    return f'This revision of {name} reads {v}.'
def cmp165f(s):
    a, b = s.a, s.b
    if s._branch: return f'version1 ran out, so its number stayed 0. That is below {b}, which settles it: version1 is older.'
    if s.right < 2: return f'Both first revisions are {a}. Jump over the dots and read the next pair.'
    if a == 2: return '"02" and "2" both became 2, so they are equal. Continue after the dots.'
    return f'{a} against {b}: still equal. Only version2 has more text.'
scene(165, 'fast', view=view165f, start='while left',
      plan=['Build the next number of version1', 'Build the next number of version2', 'Different? Decide. Else skip the dots'],
      intro='No need to split. Walk both strings together, turning one revision of each into a number, and stop at the first difference.',
      steps=[step('a=a*10', plan=0, tone='move', expand=lambda s: ['a'], title=lambda s: f'version1 digit: number is {s.a}', say=lambda s: digit165(s, 'a')),
             step('b=b*10', plan=1, tone='move', expand=lambda s: ['b'], title=lambda s: f'version2 digit: number is {s.b}', say=lambda s: digit165(s, 'b')),
             step('if a!=b', plan=2, tone=lambda s: 'bad' if s._branch else 'good', expand=lambda s: ['cmp'], title=lambda s: f'Compare {s.a} with {s.b}',
                  calc=lambda s: f'{s.a} {"<" if s.a < s.b else "="} {s.b}', say=cmp165f)],
      facts=lambda s: [('version1 number', s.a, 'info'), ('version2 number', s.b, 'alt')] if s._phase == 'step' else [],
      outro='The answer is −1, meaning version1 is lower. Only two numbers were held at any time.')
