"""Sheet A, Group C."""
from scene import *

def plural(n, word): return f'{n} {word}' + ('' if n == 1 else 's')

# ---------------------------------------------------------------- 303 Range Sum Query - Immutable
def done303(s): return len(s.answer or [])
def view(s):
    q = s.left is not None and s._phase != 'end'
    win = (s.left, s.right, 'info') if q else None
    return [array('nums', s.nums, window=win, ptr=[('adding', s.index, 'active')] if q and s.index is not None else [],
                  mark={j: 'done' for j in range(s.left, s.index + 1)} if q and s.index is not None else {}),
            chips('Answers so far', s.answer or [], empty='none yet')]
def add303(s):
    part = s.nums[s.left:s.index + 1]; q = done303(s) + 1; x = fmt(part[-1])
    old = any(a <= s.index <= b for a, b in s.queries[:q - 1])
    if len(part) == 1: return f'Query {q} asks for positions {s.left} to {s.right}. Start a fresh total at zero and walk the range, beginning with {x}.'
    if s.index == s.right: return f'{x} is the last value in the range, so the total for query {q}, {fmt(s.current_sum)}, is complete.'
    if old: return f'{x} at position {s.index} was already added for an earlier query. It is added all over again.'
    return f'Add the next value, {x}. The total now covers {plural(len(part), "value")}.'
def adding303(s):
    k = done303(s)
    return s.index is not None and k < len(s.queries) and list(s.queries[k]) == [s.left, s.right]
def again303(s):
    k = s.right - s.left + 1
    seen = sum(1 for i in range(s.left, s.right + 1) if any(a <= i <= b for a, b in s.queries[:done303(s) - 1]))
    if done303(s) == 2: return f'The second range is walked from scratch: {k} additions, and position {s.left} was already added for query 1.'
    return f'All {k} values are added again, and ' + ('every one of them had' if seen == k else f'{seen} of them had') + ' already been added for an earlier query.'
adds303 = lambda s, k: sum(b - a + 1 for a, b in s.queries[:k])
scene(303, 'brute', view=view, start='for left',
      plan=['Take the next query', 'Add every value inside its range', 'Record the total'],
      intro=lambda s: f'{len(s.queries)} questions ask for the sum of a slice of the same array. The direct way answers each one by adding up its slice.',
      steps=[step('current_sum += nums', plan=1, tone='info',
                  title=lambda s: f'Add {fmt(s.nums[s.index])}', calc=lambda s: f'total = {fmt(s.current_sum)}', say=add303),
             step('answer.append', plan=2, tone='good',
                  title=lambda s: f'Query {done303(s)}: positions {s.left} to {s.right} → {fmt(s.current_sum)}',
                  calc=lambda s: ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in s.nums[s.left:s.right + 1]) + f' = {fmt(s.current_sum)}',
                  say=lambda s: 'Record it. Nothing learned here is kept for the next query.' if done303(s) == 1 else again303(s))],
      facts=lambda s: [('additions so far', adds303(s, done303(s)) + (s.index - s.left + 1 if s._phase != 'end' and adding303(s) else 0), 'info')],
      outro=lambda s: f'{adds303(s, len(s.queries))} additions for {len(s.queries)} queries, and overlapping ranges were summed over and over. Saving running totals once removes that.')

def pre303(s):
    n = len(s.nums); P = s.prefix or []
    cells = list(P) + [None] * (n + 1 - len(P))
    q = s.left is not None and s._phase != 'end' and s._branch is None and s.answer
    mark, pm, ptr = {}, {}, []
    if q:
        mark = {j: 'good' for j in range(s.left, s.right + 1)}
        pm = {s.right + 1: 'good', s.left: 'bad'}
        ptr = [('−', s.left, 'bad'), ('+', s.right + 1, 'good')]
    elif s.index is not None and s._phase != 'end':
        mark = {**{j: 'done' for j in range(s.index)}, s.index: 'active'}
        pm = {s.index: 'info', s.index + 1: 'active'}
    return [array('nums', s.nums, mark=mark),
            array('prefix: sum of everything before this position', cells, mark=pm, ptr=ptr),
            chips('Answers so far', s.answer or [], empty='none yet')]
def build303(s):
    i, x, P = s.index, s.nums[s.index], s.prefix
    if i == 0: return 'Each cell holds the sum of everything to its left. Before position 0 there is nothing, so it starts at 0; adding the first value fills the next cell.'
    if x < 0: return f'A negative value pulls the running total down to {fmt(P[-1])}. Prefix sums do not have to increase.'
    if x == 0: return f'Adding 0 leaves the total at {fmt(P[-1])}.'
    if i == len(s.nums) - 1: return f'The last cell, {fmt(P[-1])}, is the sum of the whole array.'
    return f'Extend the total by one value: {fmt(P[-2])} plus {fmt(x)}. No earlier value is re-added.'
def ask303(s):
    l, r, P, k = s.left, s.right, s.prefix, len(s.answer)
    if k == 1: return f'The cell after position {r} holds everything up to {r}. Remove what lies before position {l}: here that is nothing, so subtract {fmt(P[l])}.'
    if k == 2: return f'{fmt(P[r + 1])} includes positions 0 to {l - 1}, which are not asked for. Their total is exactly cell {l}, so subtracting it leaves positions {l} to {r}.'
    return f'Even the widest range, all {r - l + 1} values, is still just one subtraction.'
scene(303, 'fast', view=pre303, start='for index',
      plan=['Build running totals once', 'Read the total just after the range', 'Subtract the total before the range'],
      intro='A range sum is "everything up to the right end" minus "everything before the left end". Compute those running totals once and every query becomes one subtraction.',
      steps=[step('prefix.append', plan=0, tone='move', title=lambda s: f'Running total after position {s.index}',
                  calc=lambda s: f'{fmt(s.prefix[-2])} + {fmt(s.number)} = {fmt(s.prefix[-1])}', say=build303),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Positions {s.left} to {s.right} sum to {fmt(s.answer[-1])}',
                  calc=lambda s: f'{fmt(s.prefix[s.right + 1])} − {fmt(s.prefix[s.left])} = {fmt(s.answer[-1])}', say=ask303)],
      outro=lambda s: f'Building the totals took {len(s.nums)} additions, once. Each query then cost a single subtraction, however long its range.')

# ---------------------------------------------------------------- 268 Missing Number
def view(s):
    n = len(s.nums)
    num = s.number if s._phase != 'end' else s._result
    hit = s.nums.index(num) if num is not None and num in s.nums else None
    tried = range(num) if num is not None else []
    return [numline('Candidates 0 to n', 0, n, ptr=[('try', num, ('good' if s._phase == 'end' else 'bad') if hit is None and num is not None else 'active')],
                    mark={**{j: 'done' for j in tried}, **({num: 'good'} if num is not None and hit is None else {})}),
            array('nums', s.nums, ptr=[('found', hit, 'active')],
                  mark=({**{j: 'dim' for j in range(hit)}, hit: 'active'} if hit is not None else
                        {j: 'dim' for j in range(n)} if num is not None else {}))]
def look268(s):
    x, n = s.number, len(s.nums)
    if x not in s.nums: return f'All {n} values were checked and none is {x}. It is the one number from 0 to {n} that is absent.'
    k = s.nums.index(x) + 1
    if x == 0: return f'The list is not sorted, so finding 0 means reading it from the front. It took {plural(k, "look")}.'
    return f'{x} turns up after {plural(k, "look")}. That search began again at position 0.'
scene(268, 'brute', view=view, start='for number',
      plan=['Take each candidate from 0 to n', 'Search the list for it', 'The first one not found is missing'],
      intro=lambda s: f'The list holds {len(s.nums)} different numbers from 0 to {len(s.nums)}, so exactly one is absent. The direct way: ask for each number in turn.',
      steps=[step('if number not in nums', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'info', before=False,
                  title=lambda s: f'{s.number} is not in the list' if s.number not in s.nums else f'{s.number} is present', say=look268)],
      outro=lambda s: f'{s._result} is missing. Each candidate restarted the search, up to about n × n looks in total.')

def odd268(s):
    n, i = len(s.nums), s.index
    if i is None: return [n]
    bag = [n] + list(range(i + 1)) + s.nums[:i + 1]
    return sorted(x for x in set(bag) if bag.count(x) % 2)
def before268(s):
    v = len(s.nums)
    for j in range(s.index): v ^= j ^ s.nums[j]
    return v
def xview(s):
    i = s.index if s._phase != 'end' else None
    rows = [('total before', before268(s)), ('position', i), ('value', s.number), ('total after', s.missing)] if i is not None else [('total', s.missing)]
    odd = odd268(s) if s.missing is not None else []
    return [array('nums', s.nums, ptr=[('now', i, 'active')], mark={j: 'done' for j in range(len(s.nums) if s._phase == 'end' else i or 0)}),
            chips('Numbers met an odd number of times', odd, mark={j: 'good' for j in range(len(odd))} if s._phase == 'end' else {}),
            bits('XOR in binary', rows, width=3)]
def xor268(s):
    i, x, n = s.index, s.number, len(s.nums)
    if i == 0: return f'The total starts at {n}, the one candidate no position covers. XOR in position 0 and its value {x}. A number XORed in twice vanishes.'
    seen = [n] + list(range(i)) + s.nums[:i]
    gone = [v for v in dict.fromkeys((i, x)) if seen.count(v) % 2]
    if i == n - 1: return f'The last pair is in. Every number from 0 to {n} has now appeared twice, except one: {s.missing}.'
    if x == i: return f'Position and value are both {i}, so they cancel each other on the spot and the total does not move.'
    if len(gone) == 2: return f'Both {i} and {x} had one copy waiting, so both find their twin and cancel.'
    if gone: return f'{gone[0]} meets its twin and cancels. The other number, {x if gone[0] == i else i}, waits for its own.'
    return f'Neither {i} nor {x} has appeared before, so both stay unpaired for now.'
scene(268, 'fast', view=xview, start='for index',
      plan=['Start the total at n', 'XOR in each position and its value', 'What never pairs up is the answer'],
      intro=lambda s: f'Line up the positions 0 to {len(s.nums)} against the values. Every number appears in both groups except the missing one. XOR cancels pairs in any order.',
      steps=[step('missing ^= index', plan=1, tone='move', title=lambda s: f'Mix in position {s.index} and value {s.number}',
                  calc=lambda s: f'{before268(s)} XOR {s.index} XOR {s.number} = {s.missing}', say=xor268)],
      outro=lambda s: f'Only {s._result} never found a partner. One pass and a single number of memory, with no searching and no extra list.')

# ---------------------------------------------------------------- 680 Valid Palindrome II
def miss680(t):
    i, j = 0, len(t) - 1
    while i < j:
        if t[i] != t[j]: return i, j
        i, j = i + 1, j - 1
    return None
def view(s):
    cut = s.index if s._phase != 'end' else next((k for k in range(len(s.s)) if miss680(s.s[:k] + s.s[k + 1:]) is None), None)
    cand = s.s[:cut] + s.s[cut + 1:] if cut is not None else s.s
    bad = miss680(cand)
    return [array('the word' + ', one letter crossed out', list(s.s), mark={cut: 'bad'} if cut is not None else {}),
            array('what remains', list(cand), mark={bad[0]: 'bad', bad[1]: 'bad'} if bad else {j: 'good' for j in range(len(cand))} if s.s else {})]
def del680(s):
    t, bad, k = s.candidate, miss680(s.candidate), s.index
    if not bad: return f'"{t}" reads the same from both ends, so deleting "{s.s[k]}" at position {k} works.'
    i, j = bad
    if k == 0: return f'Without the first letter, the ends are "{t[i]}" and "{t[j]}". They differ, so this deletion fails.'
    if i == 0: return f'The very ends, "{t[i]}" and "{t[j]}", already differ without position {k}.'
    return f'Deleting position {k} lets {plural(i, "outer pair")} match, then "{t[i]}" meets "{t[j]}".'
scene(680, 'brute', view=view, start='for index',
      plan=['Try the word as it is', 'Delete one letter, then another', 'Stop at the first palindrome'],
      intro='A palindrome reads the same both ways, and one deletion is allowed. As written this word is not one, so delete each letter in turn and test what is left.',
      steps=[step('if candidate == candidate', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Delete position {s.index}: ' + ('palindrome' if s._branch else 'no'),
                  calc=lambda s: f'"{s.candidate}"', say=del680)],
      facts=lambda s: [('deletions tried', s.index + 1 if s.index is not None else 0, 'info')],
      outro=lambda s: 'One deletion makes a palindrome. But each try rebuilt and rechecked the whole word, including outer letters that had already matched.')

example(680, {'s': 'xabcbabx'}, True)
def two680(s):
    n = len(s.s); inner = s.low is not None
    l, r = (s.low, s.high) if inner else (s.left, s.right)
    end = s._phase == 'end'
    if l is None or end: l, r = (None, None) if end else (0, n - 1)
    mark = {}
    if s.left is not None and not end:
        mark = {**{j: 'done' for j in range(s.left)}, **{j: 'done' for j in range(s.right + 1, n)}}
    if inner and not end:
        skipped = s.left if s.skip_left else s.right
        mark.update({j: 'done' for j in range(n) if j < s.low or j > s.high})
        mark[skipped] = 'bad'
        if s.low < s.high and s.s[s.low] != s.s[s.high]: mark[s.low] = mark[s.high] = 'bad'
    elif s.left is not None and not end and s._prev and s._prev.left == s.left and s.left < s.right:
        mark[s.left] = mark[s.right] = 'bad'
    if inner and not end and s._branch and s.low >= s.high:
        mark.update({j: 'good' for j in range(n) if mark.get(j) != 'bad' and s.left <= j <= s.right})
    if inner and not end and s._branch is False and s.low < s.high:
        mark.update({j: 'info' for j in range(s.low + 1, s.high)})
    if end and s.skip_left is not None:
        gone = s.left if s.skip_left else s.right
        mark = {j: 'bad' if j == gone else 'good' for j in range(n)}
    return [array('the word', list(s.s), ptr=[('low' if inner else 'left', l, 'info'), ('high' if inner else 'right', r, 'active')], mark=mark)]
def out680(s):
    c, a, b = s.s[s.left - 1], s.left - 1, s.right + 1
    if a == 0: return f'Positions {a} and {b} both hold "{c}". A matching outer pair never needs deleting, so step both pointers inward.'
    return f'"{c}" at position {a} mirrors position {b}, so this pair is settled too.'
def stop680(s):
    a, b = s.s[s.left], s.s[s.right]
    return f'"{a}" and "{b}" differ, so the one deletion must be spent here: on one of these two. Letters already matched outside stay.'
def try680(s):
    gone = s.left if s.skip_left else s.right
    if s.skip_left: return f'First guess: delete "{s.s[gone]}" at position {gone}. Then positions {s.low} to {s.high} must be a palindrome, with no more deletions.'
    return f'The other choice is to keep position {s.left} and delete "{s.s[gone]}" at position {gone}. Test positions {s.low} to {s.high}.'
def in680(s):
    a, b = s.low - 1, s.high + 1; c = s.s[a]
    if s.low >= s.high: return f'"{c}" and "{c}" match, and the pointers have now reached each other. Nothing is left that could disagree.'
    return f'"{c}" at {a} matches "{c}" at {b}, so keep checking inward.'
def end680(s):
    if s._branch: return 'Every pair inside matched, so deleting that one letter gives a palindrome. The answer is True.'
    return f'"{s.s[s.low]}" and "{s.s[s.high]}" differ and no deletion is left, so this choice fails. Go back and try the other one.'
scene(680, 'fast', view=two680, start='while left < right',
      plan=['Match letters from both ends inward', 'At a mismatch, try deleting the left one', 'If that fails, delete the right one instead'],
      intro='Compare from both ends. Matching pairs cost nothing, so the single deletion is only worth deciding at the first pair that differs.',
      steps=[step('right -= 1', plan=0, tone='good', title=lambda s: f'"{s.s[s.left - 1]}" matches "{s.s[s.right + 1]}"', say=out680),
             step('for skip_left in', before=True, where=lambda s: s.low is None, plan=1, tone='bad',
                  title=lambda s: f'Mismatch: "{s.s[s.left]}" and "{s.s[s.right]}"', say=stop680),
             step('high = right', plan=lambda s: 1 if s.skip_left else 2, tone='move',
                  title=lambda s: f'Try deleting position {s.left if s.skip_left else s.right}', say=try680),
             step('high -= 1', plan=lambda s: 1 if s.skip_left else 2, tone='good', title=lambda s: 'Inner pair matches', say=in680),
             step('if low >= high', plan=lambda s: 1 if s.skip_left else 2, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: 'This deletion works' if s._branch else 'This deletion fails', say=end680)],
      outro=lambda s: 'Only two deletions were ever tested, and the matched outer letters were never rechecked: about one pass over the word.')

# ---------------------------------------------------------------- 383 Ransom Note
example(383, {'ransomNote': 'aabb', 'magazine': 'abcad'}, False)
def used383(s):
    """Magazine positions already cut out: the first copy of each used letter."""
    used = []
    taken = len(s.magazine) - len(s.available or s.magazine) if s.available is not None else 0
    for c in s.ransomNote[:taken]:
        used.append(next(i for i, x in enumerate(s.magazine) if x == c and i not in used))
    return used
def view(s):
    end, i = s._phase == 'end', s.index
    u = used383(s)
    fail = i is not None and len(u) == i
    note = {j: 'done' for j in range(len(u))}
    if fail: note[i] = 'bad'
    elif i is not None and not end: note[i] = 'good'
    mag = {j: 'done' for j in u}
    if i is not None and not fail and not end: mag[u[-1]] = 'good'
    return [array('ransom note', list(s.ransomNote), ptr=[('need', i, 'bad' if fail else 'active')] if i is not None and not end else [], mark=note),
            array('magazine (used letters are muted)', list(s.magazine), ptr=[('cut', u[-1], 'good')] if i is not None and not fail and not end else [], mark=mag)]
def cut383(s):
    u, c = used383(s), s.char
    if len(u) == s.index: return f'Every "{c}" in the magazine is already used, and the scan found no other. The note cannot be written.'
    p = u[-1]
    if s.index == 0: return f'Search the magazine from the front. The first "{c}" is at position {p}; cut it out so it cannot be used twice.'
    if c in s.ransomNote[:s.index]: return f'A second "{c}" is needed. Searching again from the front, the next unused one is at position {p}.'
    return f'"{c}" is a new letter. The search walks from the front again and finds it at position {p}.'
def b383(s): return len(used383(s)) == s.index
scene(383, 'brute', view=view, start='for index',
      plan=['Take the next letter of the note', 'Search the magazine for an unused copy', 'No copy left? The note cannot be built'],
      intro='Each magazine letter can be used once. The direct way: for every letter of the note, hunt through the magazine and cut out one copy.',
      steps=[step('available.remove', plan=1, tone='good', title=lambda s: f'Cut out one "{s.char}"', say=cut383),
             step('return False', plan=2, tone='bad', title=lambda s: f'No "{s.char}" is left', say=cut383)],
      facts=lambda s: [('letters unused', len(s.available) if s.available is not None else len(s.magazine), 'info')],
      outro='The answer is False. Every letter needed a fresh search, and each removal shifted the letters behind it.')

def cnt383(s):
    end = s._phase == 'end'
    i = s.index if not end else None
    spending = i is not None
    fail = spending and len(s.magazine) - sum(s.counts.values()) == i
    mi = None
    if not spending and s.char is not None and not end: mi = sum(s.counts.values()) - 1
    done = {}
    if i is not None: done = {j: 'done' for j in range(i)}; done[i] = 'bad' if fail else 'good'
    return [array('magazine', list(s.magazine), ptr=[('count', mi, 'active')],
                  mark={j: 'done' for j in range(len(s.magazine) if spending or end else (mi + 1 if mi is not None else 0))}),
            array('ransom note', list(s.ransomNote), ptr=[('need', i, 'bad' if fail else 'active')], mark=done),
            mapping('Copies still unused', s.counts, mark={s.char: 'bad' if fail else 'active'} if s.char is not None and not end else {})]
def in383(s):
    c, k, j = s.char, s.counts[s.char], sum(s.counts.values()) - 1
    if j == 0: return f'Start a count with "{c}". The count records how many copies of each letter the magazine can supply.'
    if k > 1: return f'Another "{c}", so there are now {k} to spend.'
    if j == len(s.magazine) - 1: return f'"{c}" is the last letter. The whole magazine is now summed up; it is never read again.'
    return f'First "{c}" met: it gets its own count.'
def out383(s):
    c, k = s.char, s.counts[s.char]
    if s.index == 0: return f'Now spend. The note needs "{c}"; one lookup shows a copy is available, so take it.'
    if k == 0: return f'That was the last "{c}". Any further "{c}" in the note will fail.'
    return f'One "{c}" taken, {k} still spare.'
scene(383, 'fast', view=cnt383, start='for char',
      plan=['Count the magazine letters', 'Spend one count per note letter', 'A count at zero means False'],
      intro='Only the number of copies of each letter matters, not where they sit. Count the magazine once, then spend from the counts.',
      steps=[step('counts[char] = counts.get', plan=0, tone='info', title=lambda s: f'Count "{s.char}"',
                  calc=lambda s: f'"{s.char}" → {s.counts[s.char]}', say=in383),
             step('counts[char] -= 1', plan=1, tone='good', title=lambda s: f'Spend one "{s.char}"',
                  calc=lambda s: f'"{s.char}" → {s.counts[s.char]}', say=out383),
             step('return False', plan=2, tone='bad', title=lambda s: f'No "{s.char}" left to spend',
                  calc=lambda s: f'"{s.char}" → {s.counts.get(s.char, 0)}',
                  say=lambda s: f'The note asks for one more "{s.char}" than the magazine supplied, so the answer is False.')],
      outro='The answer is False. The magazine was read once, and each note letter cost a single lookup.')

# ---------------------------------------------------------------- 205 Isomorphic Strings
example(205, {'s': 'paper', 't': 'titli'}, False)
def two205(s, mark1, mark2, ptr=()):
    return [array('first word: s', list(s.s), mark=mark1, ptr=[(n, i, t) for n, i, t in ptr]),
            array('second word: t', list(s.t), mark=mark2)]
def view(s):
    i, j = s.index, s.other
    if s._phase == 'end' or i is None or j is None: return two205(s, {}, {})
    bad = s._branch
    return two205(s, {i: 'bad' if bad else 'active', j: 'bad' if bad else 'info'}, {i: 'bad' if bad else 'active', j: 'bad' if bad else 'info'},
                  [('earlier', j, 'info'), ('now', i, 'bad' if bad else 'active')])
def cmp205(s):
    i, j = s.index, s.other
    a, b = s.s[i] == s.s[j], s.t[i] == s.t[j]
    if a != b:
        if b: return f's has different letters here, "{s.s[j]}" and "{s.s[i]}", but t repeats "{s.t[i]}". Two letters would map to one, so the words are not isomorphic.'
        return f's repeats "{s.s[i]}" but t has two different letters, so one letter would map to two.'
    if a: return f's repeats "{s.s[i]}" and t repeats "{s.t[i]}" at the same two positions. The patterns agree.'
    x, y, p, q = s.s[j], s.s[i], s.t[j], s.t[i]
    if (i, j) == (2, 1): return f'The second "{y}" against the "{x}" before it: different in s, and "{p}" and "{q}" differ in t too.'
    if (i, j) == (3, 0): return f'"{y}" is new to s, and its partner "{q}" is new to t. Against the first position nothing clashes.'
    if (i, j) == (3, 1): return f'Neither word repeats between positions 1 and 3, so this check passes as well.'
    if (i, j) == (3, 2): return f'Position 3 is now clear of every earlier one: "{q}" really is a fresh letter for "{y}".'
    if (i, j) == (4, 0): return f'Last position: "{y}" is not "{x}", and "{q}" is not "{p}". Three earlier positions remain to check.'
    if i == 1 and j == 0: return 'Words match in pattern when equal letters sit at equal positions. Here both words have two different letters, which agrees.'
    return f'"{s.s[j]}" and "{s.s[i]}" differ, and so do "{s.t[j]}" and "{s.t[i]}". This pair agrees.'
scene(205, 'brute', view=view, start='for index',
      plan=['Compare each position with every earlier one', 'Both words must repeat, or both differ', 'One disagreement means False'],
      intro='Isomorphic means one consistent letter swap turns s into t. So s repeats a letter exactly where t does. Check that for every pair of positions.',
      steps=[step('if (s[index] == s[other])', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'bad' if s._branch else 'good',
                  title=lambda s: f'Positions {s.other} and {s.index}: ' + ('disagree' if s._branch else 'agree'),
                  calc=lambda s: f's: {s.s[s.other]} {"=" if s.s[s.other] == s.s[s.index] else "≠"} {s.s[s.index]} · t: {s.t[s.other]} {"=" if s.t[s.other] == s.t[s.index] else "≠"} {s.t[s.index]}',
                  say=cmp205)],
      facts=lambda s: [('pairs compared', s.index * (s.index - 1) // 2 + s.other + 1 if s.index is not None and s.other is not None else 0, 'info')],
      gap=lambda s: 'Position 0 has no earlier position, so there is no pair to compare for it.',
      outro='The answer is False. Each position is compared with every earlier one until a clash, so the work grows with the square of the length.')

def maps(s):
    i = s.index if s._phase != 'end' else None
    fail = i is not None and s.source is not None and (s.forward.get(s.source, s.target) != s.target or s.backward.get(s.target, s.source) != s.source)
    m = {j: 'done' for j in range(i or 0)}
    if i is not None: m[i] = 'bad' if fail else 'active'
    fm = {s.source: 'bad' if fail and s.source in s.forward else 'active'} if i is not None else {}
    bm = {s.target: 'bad' if fail else 'active'} if i is not None else {}
    return two205(s, m, m, [('now', i, 'bad' if fail else 'active')] if i is not None else []) + [
        mapping('s letter → t letter', s.forward, mark=fm), mapping('t letter ← s letter', s.backward, mark=bm, arrow='←')]
def add205(s):
    a, b = s.source, s.target
    if s.index == 0: return f'"{a}" has no partner yet and "{b}" is unclaimed. Record the pair in both directions.'
    if a in s.s[:s.index]: return f'"{a}" was already tied to "{b}", and "{b}" to "{a}". Both lookups agree, so nothing new is learned.'
    if s.index == 1: return f'New letters on both sides again: "{a}" and "{b}" become partners.'
    return f'"{a}" is new and nobody owns "{b}", so this pair is allowed.'
def bad205(s):
    a, b = s.source, s.target
    if a in s.forward and s.forward[a] != b: return f'"{a}" already maps to "{s.forward[a]}", so it cannot also map to "{b}". The answer is False.'
    return f'"{a}" is new, so the first map sees no problem. The second shows "{b}" already belongs to "{s.backward[b]}". The answer is False.'
scene(205, 'fast', view=maps, start='for index',
      plan=['Read the next pair of letters', 'Check both maps for a conflict', 'Remember the pair in both directions'],
      intro='Each letter of s needs exactly one partner in t, and no two letters may share one. One map per direction enforces both rules.',
      steps=[step('backward[target] = source', plan=2, tone='good', title=lambda s: f'"{s.source}" pairs with "{s.target}"', say=add205),
             step('return False', plan=1, tone='bad', title=lambda s: f'"{s.target}" is already taken', say=bad205)],
      outro='The answer is False. One pass was enough, with each pair checked by two instant lookups instead of comparing all earlier positions.')

# ---------------------------------------------------------------- 724 Find Pivot Index
def sides724(s):
    i = s.index if s._phase != 'end' else s._result
    if i is None or i < 0: return [array('nums: left side (blue), pivot, right side (purple)', s.nums)]
    ok = sum(s.nums[:i]) == sum(s.nums[i + 1:])
    return [array('nums: left side (blue), pivot, right side (purple)', s.nums, ptr=[('pivot', i, 'good' if ok else 'active')],
                  mark={**{j: 'info' for j in range(i)}, i: 'good' if ok else 'active', **{j: 'alt' for j in range(i + 1, len(s.nums))}})]
facts724 = lambda s: [('left sum', s.left_sum if s._phase == 'step' else None, 'info'), ('right sum', s.right_sum if s._phase == 'step' else None, 'alt')]
def plus724(v): return ' + '.join(map(fmt, v)) if v else 'nothing'
def why724b(s):
    i, l, r, n = s.index, s.left_sum, s.right_sum, s.nums
    if s._branch: return f'{plus724(n[:i])} and {plus724(n[i + 1:])} both make {l}. Position {i} is the first balance point.'
    if i == 0: return f'Nothing lies left of position 0, so its left sum is 0. The {len(n) - 1} values on the right are added up: {r}.'
    if r - l > 6: return f'Both sides are summed again from scratch. The left is still {r - l} behind.'
    return f'Only {r - l} apart now, but the pivot must balance exactly.'
scene(724, 'brute', view=sides724, start='for index',
      plan=['Choose a pivot position', 'Add up each side of it', 'Stop when the two sums are equal'],
      intro='The pivot is a position where everything on its left adds up to the same as everything on its right. The direct way tries each position and adds both sides.',
      steps=[step('if left_sum == right_sum', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Position {s.index}: ' + ('balanced' if s._branch else 'unbalanced'),
                  calc=lambda s: f'left {s.left_sum} ' + ('=' if s._branch else '≠') + f' right {s.right_sum}', say=why724b)],
      facts=facts724,
      outro=lambda s: f'Position {s._result} is the pivot. Neighbouring pivots share almost the same sides, yet every side was added again from the beginning.')
def why724(s):
    i, l, r, x = s.index, s.left_sum, s.right_sum, s.nums[s.index]
    if s._branch: return f'Subtracting leaves {r} on the right, exactly the left sum. So position {i} is the pivot, found without adding either side again.'
    if i == 0: return f'The right side is whatever is left of the total after removing the left side and the pivot. Unequal, so {x} moves into the left sum.'
    if i == 1: return f'The left sum is just {l}, the value passed. The right follows by subtraction: {r}. Then {x} joins the left.'
    return f'Still {r - l} apart. Adding {x} to the left will raise it to {l + x} for the next position.'
scene(724, 'fast', view=sides724, start='total = sum',
      plan=['Add up the whole list once', 'Right sum = total − left sum − pivot', 'Equal? Done. Else pivot joins the left'],
      intro='The two sides and the pivot make up the whole list. So with the total and a running left sum, the right sum needs no adding at all.',
      steps=[step('total = sum', plan=0, tone='info', title='Add up the whole list', calc=lambda s: f'{plus724(s.nums)} = {s.total}',
                  say='This is the only time the full list is summed. From now on the left sum simply grows as the pivot moves right.'),
             step('if left_sum == right_sum', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Position {s.index}: ' + ('balanced' if s._branch else 'unbalanced'),
                  calc=lambda s: f'{s.total} − {s.left_sum} − {s.number} = {s.right_sum}', say=why724)],
      facts=lambda s: [('total', s.total, 'good')] + facts724(s),
      outro=lambda s: f'Pivot {s._result}. One pass to total and one to scan, keeping only two running numbers.')

# ---------------------------------------------------------------- 26 Remove Duplicates from Sorted Array
example(26, {'nums': [0, 0, 1, 1, 1, 2, 3, 3]}, [4, [0, 1, 2, 3]])
def view(s):
    i = s.index if s._phase != 'end' else None
    u = s.unique or []
    written = s._phase == 'end' or (s._branch is None and i == len(s._init.nums) - 1 and s._prev is not None and s._prev.index == i and s._prev._n > 0 and s.nums != s._init.nums)
    return [array('nums', s.nums, ptr=[('read', i, 'active')] if i is not None and not written else [],
                  mark={j: 'good' for j in range(len(u))} if written else {j: 'done' for j in range(i or 0)}),
            array('unique: separate list', u + [None] * (len(s.nums) - len(u)), mark={len(u) - 1: 'good'} if u and not written else {})]
def new26(s):
    x = s.number
    if len(s.unique) == 1: return f'The first value, {x}, cannot be a repeat, so keep it.'
    k = len(s.unique)
    if k == 2: return f'{x} differs from {s.unique[-2]}, the last value kept. Because the list is sorted, {x} cannot have appeared earlier.'
    if k == 3: return f'A jump from {s.unique[-2]} to {x}: the run of {s.unique[-2]}s is over, so {x} is kept.'
    return f'{x} is larger than everything kept so far, so it must be new.'
def dup26(s):
    x, i = s.number, s.index
    k = s.nums[:i + 1].count(x)
    if k == 2 and x == 0: return f'{x} equals the last value kept. In a sorted list copies sit side by side, so one comparison is enough.'
    if k == 2 and x == 1: return f'The second {x} matches what was just kept. Nothing is added.'
    if k == 2: return f'The final value repeats the {x} before it, so the kept list is already complete.'
    return f'This is copy number {k} of {x}, so it is skipped as well.'
scene(26, 'brute', view=view, start='for index',
      plan=['Read each value in order', 'Keep it if it differs from the last kept', 'Copy the kept values back to the front'],
      intro='The list is sorted, and each value must end up once at the front. The easy way collects the distinct values in a second list, then copies them back.',
      steps=[step('unique.append', plan=1, tone='good', title=lambda s: f'Keep {s.number}', say=new26),
             step('if not unique or number', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Skip {s.number}', say=dup26),
             step('nums[:len(unique)] = unique', plan=2, tone='move', title='Copy back to the front',
                  calc=lambda s: f'first {len(s.unique)} cells = {fmt(s.unique)}',
                  say=lambda s: f'The first {len(s.unique)} cells now hold the answer. Whatever remains after them is ignored.')],
      facts=lambda s: [('kept', len(s.unique or []), 'good')],
      outro=lambda s: f'{s._result[0]} distinct values. The second list costs extra memory, yet the front of the array itself has room for them.')
def two26(s):
    end = s._phase == 'end'
    w = s._result[0] if end else s.write
    r = None if end else s.read
    ptr = [('write', w if not end and w < len(s.nums) else None, 'info'), ('read', r, 'active')]
    mark = {j: 'done' if s._phase == 'start' else 'good' for j in range(w or 0)}
    if r is not None and r >= w: mark[r] = 'active'
    return [array('nums (green = kept, distinct so far)', s.nums, ptr=ptr, mark=mark)]
def keep26(s):
    x, r, w = s.nums[s.write - 1], s.read, s.write - 1
    if w == r: return f'{x} is new. Write and read are at the same cell, so it simply stays where it is.'
    if w == 1: return f'{x} is new. Copy it from position {r} to position {w}, over a spare duplicate whose value is already kept.'
    if w == 2: return f'{x} arrives at position {r}. It moves back to cell {w}, right after the kept values.'
    return f'The gap between reading and writing is now {r - w}, the number of copies dropped. {x} slides back that far.'
def skip26(s):
    x, r = s.nums[s.read], s.read
    if r == 1: return f'The first value is always kept, so write starts at 1. {x} at position 1 repeats it: only read moves on.'
    if s.nums[r - 1] == x and s.read - s.write >= 2: return f'Another {x}. Write stays at position {s.write} while read runs ahead over the copies.'
    return f'{x} is already the last kept value. Write stays put and waits for something new.'
scene(26, 'fast', view=two26, start='for read',
      plan=['Read every value in turn', 'Same as the last kept? Skip it', 'New? Write it next to the kept ones'],
      intro='Kept values can never outnumber the values read. So the front of the same array can hold them: one pointer reads, a slower one writes.',
      steps=[step('if nums[read] != nums[write - 1]', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'The {s.nums[s.read]} at position {s.read} is a repeat', calc=lambda s: f'{s.nums[s.read]} = {s.nums[s.write - 1]} (last kept)', say=skip26),
             step('write += 1', plan=2, tone='good', title=lambda s: f'{s.nums[s.read]} is new: write it', say=keep26)],
      facts=lambda s: [('distinct so far', s.write, 'good')],
      outro=lambda s: f'{s._result[0]} distinct values sit at the front, in order. No second list: just two positions.')

# ---------------------------------------------------------------- 977 Squares of a Sorted Array
def view(s):
    n = len(s.nums); q = s.squares
    shown = [] if q is None else list(q)
    if q is not None and s._sub is not None: shown = shown[:s._sub + 1]
    srt = s._phase == 'end' or (q is not None and s._sub is None)
    return [array('nums', s.nums, ptr=[('squaring', s._sub, 'active')], mark={s._sub: 'active'} if s._sub is not None else {}),
            array('squares', shown + [None] * (n - len(shown)),
                  mark={j: 'good' for j in range(n)} if srt else ({s._sub: 'active'} if s._sub is not None else {}))]
def sq977(s):
    i, x = s._sub, s.nums[s._sub]
    if i == 0: return f'Squaring loses the sign: {fmt(x)} becomes {x * x}, which is large although {fmt(x)} is the smallest value.'
    if x == 0: return 'Zero stays zero: the smallest square sits in the middle of the list, not at the front.'
    if x < 0: return f'{fmt(x)} becomes {x * x}. The squares are falling while the values rise.'
    if i == len(s.nums) - 1: return f'The last square, {x * x}, is the largest. Big squares sit at both ends.'
    return f'{x} becomes {x * x}. Past zero the squares rise again.'
scene(977, 'brute', view=view, start='squares = ',
      plan=['Square every value', 'Sort the squares'],
      intro='The input is sorted, but negative values make large squares. The direct way ignores the order: square everything, then sort.',
      steps=[step('squares = [', plan=0, tone='move', expand=lambda s: range(len(s.nums)), title=lambda s: f'Square {fmt(s.nums[s._sub])}',
                  calc=lambda s: f'{fmt(s.nums[s._sub])} × {fmt(s.nums[s._sub])} = {s.nums[s._sub] ** 2}', say=sq977),
             step('squares.sort', plan=1, tone='good', title='Sort the squares', calc=lambda s: fmt(s.squares),
                  say='A general sort puts them in order. It does about n log n work and learns nothing from the input already being sorted.')],
      outro=lambda s: f'Sorted squares: {fmt(s._result)}. The sort was the expensive part, and the order of the input makes it unnecessary.')
def two977(s):
    n = len(s.nums); end = s._phase == 'end'
    w = s.write
    ans = s._result if end else [None] * n if w is None else [None] * w + s.answer[w:]
    l, r = (None, None) if end else (s.left, s.right)
    if w is None and not end: l, r = 0, n - 1
    chosen = None if w is None or end else (l if s.answer[w] == s.nums[l] ** 2 and s._branch is None and (s._prev.left or 0) == l and took_left977(s) else r)
    mark = {} if end else {**{j: 'done' for j in range(n) if l is not None and (j < l or j > r)}}
    if chosen is not None: mark[chosen] = 'good'
    return [array('nums', s.nums, ptr=[('L', l, 'info'), ('R', r, 'alt')], mark=mark),
            array('answer, filled from the back', ans, ptr=[('write', None if end else w, 'good')], mark={w: 'good'} if w is not None and not end else {j: 'good' for j in range(n)} if end else {})]
def took_left977(s): return s.left_square > s.right_square
def why977(s):
    a, b, L, R, w = s.nums[s.left], s.nums[s.right], s.left_square, s.right_square, s.write
    left = took_left977(s)
    if s.left == s.right: return f'Both pointers are on {fmt(a)}, the last value left. Its square fills the first cell.'
    if w == len(s.nums) - 1: return f'The biggest square must be at one of the two ends. {R} beats {L}, so it takes the last cell and R steps in.' if not left else f'The biggest square must be at one of the two ends. {L} beats {R}, so it takes the last cell and L steps in.'
    if left: return f'Now the negative end is the bigger one: {fmt(a)} squares to {L}, more than {R}. Write {L} and move L inward.'
    return f'{fmt(b)} squares to {R}, at least as large as {L}. Write {R} and move R inward.'
scene(977, 'fast', view=two977, start='for write',
      plan=['Compare the squares at both ends', 'Write the larger one at the back', 'Move that end inward'],
      intro='Because the input is sorted, the largest squares are at the two ends and shrink towards zero. So fill the answer from its last cell backwards.',
      steps=[step('answer[write] = left_square', plan=1, tone='move', title=lambda s: f'Left end wins: write {s.left_square}',
                  calc=lambda s: f'{s.left_square} > {s.right_square}', say=why977),
             step('answer[write] = right_square', plan=1, tone='move', title=lambda s: f'Right end wins: write {s.right_square}',
                  calc=lambda s: f'{s.left_square} ≤ {s.right_square}', say=why977)],
      outro=lambda s: f'{fmt(s._result)} came out already in order. One pass, one comparison per cell, and no sort.')

# ---------------------------------------------------------------- 392 Is Subsequence
def view(s):
    pos = s.positions if s._phase != 'end' else ([] if not s._result else s.positions)
    pos = list(pos or [])
    ok = s.candidate == s.s
    return [array('text t: highlighted letters are picked', list(s.t), mark={j: 'good' if ok else 'active' for j in pos}),
            array('picked letters, in order', list(s.candidate or ' ' * len(s.s)), index=False, mark={k: 'good' if c == s.s[k] else 'bad' for k, c in enumerate(s.candidate or '')}),
            array('wanted: s', list(s.s), index=False)]
def why392b(s):
    c = s.candidate
    if s._branch: return f'Positions {", ".join(map(str, s.positions))} spell "{c}" in their original order, so the answer is True.'
    k = next(i for i, (a, b) in enumerate(zip(c, s.s)) if a != b)
    if s.positions == (0, 1, 2): return f'Start with the first {len(c)} positions. "{c}" fails at its letter {k + 1}: "{c[k]}" is not "{s.s[k]}".'
    p = s.positions
    if k == 1:
        n = s._n
        if n == 2: return f'Only the last pick moved, yet "{c[1]}" in second place was already wrong. The whole group is still built and compared.'
        if n == 3: return f'Position {p[2]} gives "{c[2]}", but the "{c[1]}" before it dooms this group anyway.'
        return f'This is the {n}th group, and the fourth to start with "{c[:2]}". Nothing was learned from the earlier three.'
    return f'"{c[:k]}" is right so far, then "{c[k]}" appears where "{s.s[k]}" is needed.'
scene(392, 'brute', view=view, start='for positions',
      plan=['Pick as many positions of t as s is long', 'Read the letters at those positions', 'Stop if they spell s'],
      intro=lambda s: f'A subsequence keeps the order but may skip letters. The direct way: try every group of {len(s.s)} positions in the text.',
      steps=[step('if candidate == s', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'"{s.candidate}": ' + ('matches' if s._branch else 'not it'), say=why392b)],
      facts=lambda s: [('groups tried', s._n if s._phase != 'end' else None, 'info')],
      outro=lambda s: f'"{s.s}" is a subsequence. The number of position groups grows explosively with longer text, though one scan is enough.')
def two392(s):
    end = s._phase == 'end'
    r = None if end else s.right
    L = s.left or 0
    hit = []
    j = 0
    for i, c in enumerate(s.t[:len(s.t) if end else (r + 1 if r is not None else 0)]):
        if j < len(s.s) and s.s[j] == c: hit.append(i); j += 1
    mark = {i: 'done' for i in range((r + 1) if r is not None else 0)}
    mark.update({i: 'good' for i in hit})
    return [array('s: letters still wanted', list(s.s), ptr=[('want', L if not end and L < len(s.s) else None, 'info')], mark={k: 'good' for k in range(L)}),
            array('text t', list(s.t), ptr=[('read', r, 'active')], mark=mark)]
def hit392(s):
    c, k = s.char, s.left
    if k == len(s.s): return f'That was the last wanted letter, so all of "{s.s}" has been found in order.'
    if k == 1: return f'The first wanted letter appears. Take it at once: taking the earliest one leaves the most text for the rest.'
    return f'"{c}" is the letter being waited for. Now wait for "{s.s[k]}", only further right.'
def miss392(s):
    c, want = s.char, s.s[s.left] if s.left < len(s.s) else None
    if want is None: return f'"{s.s}" is already complete, so "{c}" changes nothing.'
    if s.s[s.left - 1] == c: return f'"{c}" was already used. Now "{want}" is wanted.'
    if c in s.s: return f'"{c}" belongs to s, but "{want}" must come first.'
    return f'"{c}" is not "{want}". Skipping text letters is allowed, so just read on.'
scene(392, 'fast', view=two392, start='for right',
      plan=['Read the text left to right', 'Matches the wanted letter? Advance in s', 'All of s matched means True'],
      intro='Order is all that matters. So walk the text once, always waiting for the next letter of s, and take the first time it shows up.',
      steps=[step('left += 1', plan=1, tone='good', title=lambda s: f'Found "{s.char}"', calc=lambda s: f'{s.left} of {len(s.s)} letters matched', say=hit392),
             step('if left < len(s) and s[left] == char', plan=0, tone='info', where=lambda s: not s._branch, title=lambda s: f'Pass over "{s.char}"',
                  calc=lambda s: f'{s.left} of {len(s.s)} letters matched', say=miss392)],
      outro=lambda s: f'Every letter of "{s.s}" was matched in one pass over the text, with no choices to undo.')

# ---------------------------------------------------------------- 643 Maximum Average Subarray I
def win643(s, l, r, tone='info'):
    return array('nums', s.nums, window=(l, r, tone), ptr=[('left', l, 'info'), ('right', r, 'active')])
def best643(s):
    n, k = len(s.nums), s.k
    l = max(range(n - k + 1), key=lambda i: sum(s.nums[i:i + k]))
    return l, l + k - 1
def view(s):
    if s._phase == 'end': l, r = best643(s); return [array('nums', s.nums, window=(l, r, 'good'))]
    l, r = (s.left, s.right) if s.right is not None else (None, None)
    i = s.index
    now = i is not None and l is not None and l <= i <= r
    marks = {j: 'done' for j in range(l, i + 1)} if now else {}
    if now and s._sub == 'adding': marks[i] = 'active'
    return [array('nums', s.nums, window=(l, r, 'info') if l is not None else None, ptr=[('left', l, 'info'), ('right', r, 'active')],
                  mark=marks)]
def add643(s):
    x, i, w = fmt(s.nums[s.index]), s.index, fmt(s.current_sum)
    if i == s.left:
        if s.left == 0: return f'The first window covers positions 0 to {s.right}. Its total starts at zero, then takes in {x}.'
        return f'Window {s.left} to {s.right} starts again from zero. First in: {x}, which the last window had already added.'
    if s.left > 0: return f'{x} at position {i} is added once more. The window total is now {w}.'
    return f'Add {x} from position {i}. The first window total is now {w}.'
facts643 = lambda s: [] if s._phase == 'start' else [('window size', s.k, 'alt'), ('window sum', s.current_sum if s._phase != 'end' else None, 'info'), ('best sum', None if s.left == 0 and s._sub == 'adding' else s.max_sum, 'good')]
newbest643 = lambda s: s._prev is None or s._prev.max_sum is None or s.max_sum > s._prev.max_sum
def why643b(s):
    w, k = s.current_sum, s.k
    if s.left == 0: return f'All {k} values of the first window are added, giving {w}. It is the sum to beat.'
    into, out = s.nums[s.right], s.nums[s.left - 1]
    if s.left == 1: return f'All {k} are added again to get {w}. Yet {k - 1} of them were in the last window: only {fmt(out)} left and {fmt(into)} came in.'
    if w < s.max_sum: return f'This window swaps {fmt(out)} for {fmt(into)} and adds up to {w}, short of {s.max_sum}.'
    if s.right == len(s.nums) - 1: return f'The last window sums to {w}, the largest of all. No further start leaves room for {k} values.'
    return f'{fmt(into)} joins and {fmt(out)} drops out: {w} beats the earlier {s._prev.max_sum}.'
scene(643, 'brute', view=view, start='for left',
      plan=['Take every window of k values', 'Add up its k values', 'Keep the largest sum'],
      intro=lambda s: f'Every window has the same size, {s.k}, so the largest average is simply the largest sum. Add up each window.',
      steps=[step('current_sum += nums[index]', plan=1, tone='info', expand=lambda s: ['adding'], title=lambda s: f'Window {s.left} to {s.right}: add position {s.index}',
                  calc=lambda s: f'total = {fmt(s.current_sum)}', say=add643),
             step('max_sum = max(max_sum, current_sum)', plan=lambda s: 2 if s.current_sum == s.max_sum else 1,
                  tone=lambda s: 'good' if s.current_sum == s.max_sum else 'bad',
                  title=lambda s: f'Window {s.left} to {s.right}: sum {s.current_sum}',
                  calc=lambda s: ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in s.nums[s.left:s.right + 1]) + f' = {fmt(s.current_sum)}', say=why643b)],
      facts=facts643,
      outro=lambda s: f'Largest sum {s.max_sum}, average {fmt(s._result)}. Neighbouring windows share {s.k - 1} values, and those were added over and over.')
def fview(s):
    if s._phase == 'end': l, r = best643(s); return [array('nums', s.nums, window=(l, r, 'good'))]
    if s.max_sum is None:
        i = s.index
        return [array('nums', s.nums, window=(0, i, 'info') if i is not None else None, ptr=[('adding', i, 'active')] if i is not None else [])]
    r = s.right if s.right is not None else s.k - 1
    l = s.left if s.right is not None else 0
    ptr = [('enters', s.right, 'good'), ('leaves', l - 1, 'bad')] if s.right is not None else []
    return [array('nums', s.nums, window=(l, r, 'info'), ptr=ptr, mark={s.right: 'good', l - 1: 'bad'} if s.right is not None else {})]
def why643(s):
    into, out, w = s.nums[s.right], s.nums[s.left - 1], s.current_sum
    if out < 0: return f'Removing a negative value, {fmt(out)}, raises the sum. With {fmt(into)} coming in it becomes {w}.' + (' A new best.' if newbest643(s) else '')
    if into < out: return f'A smaller value enters than leaves, so the sum drops to {w}. The best stays {s.max_sum}.'
    return f'{into} enters and only {out} leaves, lifting the sum to {w}, the best so far.'
scene(643, 'fast', view=fview, start='for index',
      plan=['Add up the first window', 'Slide: add the new value, drop the old', 'Keep the largest sum'],
      intro=lambda s: f'Two neighbouring windows of size {s.k} differ by just two values. So adjust the previous sum instead of adding the window again.',
      steps=[step('current_sum += nums[index]', plan=0, tone='info', title=lambda s: f'First window: add {fmt(s.nums[s.index])}',
                  calc=lambda s: f'total = {fmt(s.current_sum)}',
                  say=lambda s: f'Build the first window of {s.k} once, starting with {fmt(s.nums[0])}.' if s.index == 0 else f'{fmt(s.nums[s.index])} joins. {plural(s.index + 1, "value")} of {s.k} are in, totalling {fmt(s.current_sum)}.'),
             step('max_sum = current_sum', plan=0, tone='info', title=lambda s: f'First window sums to {s.current_sum}',
                  calc=lambda s: ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in s.nums[:s.k]) + f' = {fmt(s.current_sum)}',
                  say='This is the only window added up in full. Every later one is made from the one before it.'),
             step('max_sum = max', plan=1, tone=lambda s: 'good' if newbest643(s) else 'bad',
                  title=lambda s: f'Slide: sum becomes {s.current_sum}',
                  calc=lambda s: f'{fmt(s._prev.current_sum)} + {fmt(s.nums[s.right])} − {fmt(s.nums[s.left - 1])} = {fmt(s.current_sum)}'.replace('− −', '+ '), say=why643)],
      facts=facts643,
      outro=lambda s: f'Best sum {s.max_sum}, so the average is {fmt(s._result)}. Each slide cost one addition and one subtraction, whatever the window size.')

# ---------------------------------------------------------------- 647 Palindromic Substrings
example(647, {'s': 'abaab'}, 8)
def pals647(s, upto):
    """Palindromic substrings (by position) the brute force has confirmed so far."""
    n = len(s.s); out = []
    for a in range(n):
        for b in range(a, n):
            if (a, b) <= upto and s.s[a:b + 1] == s.s[a:b + 1][::-1]: out.append(s.s[a:b + 1])
    return out
def view(s):
    q = s.left is not None and s._phase != 'end'
    ok = q and s.candidate == s.candidate[::-1]
    found = pals647(s, (len(s.s), 0) if s._phase == 'end' else (s.left, s.right)) if s.left is not None or s._phase == 'end' else []
    return [array('s', list(s.s), window=(s.left, s.right, 'good' if ok else 'bad') if q else None, ptr=[('start', s.left, 'info'), ('end', s.right, 'active')] if q else []),
            chips('Palindromes counted (by where they sit)', found, mark={len(found) - 1: 'good'} if ok else {}, empty='none yet')]
def why647b(s):
    w = s.candidate; a, b = s.left, s.right
    if len(w) == 1: return 'A single letter always reads the same both ways.' if a == 0 else f'Start moves to position {a}. "{w}" alone counts' + (f', even though an equal "{w}" was counted earlier: the position is different.' if w in s.s[:a] else '. It is the first "' + w + '" met.')
    if s._branch:
        if len(w) == 2: return f'Both letters are "{w[0]}", so "{w}" mirrors itself.'
        return f'"{w}" reads the same backwards, so it counts. Checking it compared its letters all over again.'
    if w[0] != w[-1]:
        if len(w) == 2: return f'Two different letters, "{w[0]}" then "{w[1]}": reversed, they swap places.'
        if len(w) == len(s.s): return f'The whole text starts with "{w[0]}" and finishes with "{w[-1]}", so it does not read back the same.'
        if a == 1: return f'It opens with "{w[0]}" but closes with "{w[-1]}". One comparison at the ends settles it.'
        return f'The first and last letters already disagree, so the inside does not matter.'
    return f'The ends match, but inside them "{w[1:-1]}" is not a palindrome, so neither is "{w}".'
scene(647, 'brute', view=view, start='for left',
      plan=['Take every substring', 'Read it both ways', 'Count it if the two readings match'],
      intro='Count every substring that is a palindrome; equal text at different positions counts separately. The direct way tests all of them.',
      steps=[step('if candidate == candidate', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'"{s.candidate}" at {s.left} to {s.right}: ' + ('count it' if s._branch else 'no'), say=why647b)],
      facts=lambda s: [('total', len(pals647(s, (s.left, s.right))) if s.left is not None and s._phase != 'end' else None, 'good')],
      outro=lambda s: f'{s._result} palindromes. Each test started over, although a longer palindrome is just a shorter one with a matching letter on each side.')

def span647(s):
    """The palindrome confirmed around the current centre (inclusive), if any."""
    a, b = s.left + 1, s.right - 1
    return (a, b) if a <= b else None
def found647(s):
    out = []
    for c in range(len(s.s)):
        for off in (0, 1):
            l, r = c, c + off
            while l >= 0 and r < len(s.s) and s.s[l] == s.s[r]:
                out.append(s.s[l:r + 1]); l -= 1; r += 1
    return out[:s.total or 0]
def open647(s): return s.left >= 0 and s.right < len(s.s) and s.s[s.left] == s.s[s.right]
def two647(s):
    q = s.left is not None and s._phase != 'end'
    sp = span647(s) if q else None
    grew = q and sp is not None
    mid = '' if not q else f'position {s.center}' if s.offset == 0 else f'between {s.center} and {s.center + 1}'
    mark = {}
    if q and not grew: mark = {j: 'bad' for j in (s.left, s.right) if 0 <= j < len(s.s)}
    return [array('s', list(s.s), ends=True, window=(sp[0], sp[1], 'good') if sp else None,
                  ptr=[('left', s.left, 'info'), ('right', s.right, 'active')] if q else [], mark=mark),
            chips('Palindromes counted', found647(s), mark={s.total - 1: 'good'} if grew else {}, empty='none yet')]
def grew647(s):
    a, b = span647(s); w = s.s[a:b + 1]
    if not open647(s):
        why = 'the edge of the text is reached' if s.left < 0 or s.right >= len(s.s) else f'"{s.s[s.left]}" and "{s.s[s.right]}" differ'
        stop = f' It can grow no further: {why}.'
    else: stop = f' The next letters outward are both "{s.s[s.left]}", so it grows again.'
    if len(w) == 1: head = f'The single letter "{w}" is the smallest palindrome here.'
    elif len(w) == 2: head = f'Two equal letters give "{w}", centred between them.'
    else: head = f'A matching "{w[0]}" on each side makes "{w}".'
    return head + stop
def none647(s):
    c = s.center
    if s.right >= len(s.s): return 'There is no letter after the last one, so no even-length palindrome is centred here.'
    return f'"{s.s[c]}" and "{s.s[c + 1]}" differ, so nothing of even length is centred between them.'
scene(647, 'fast', view=two647, start='for center',
      plan=['Pick each possible middle', 'Compare the two letters around it', 'Match: count one and grow outward'],
      intro=lambda s: f'Every palindrome has a middle: a letter, or the gap between two letters. Grow outward from each of the {2 * len(s.s) - 1} middles while the two ends match.',
      steps=[step('right += 1', plan=2, tone='good', title=lambda s: f'Count "{s.s[s.left + 1:s.right]}"',
                  calc=lambda s: f'total = {s.total}', say=grew647),
             step('left,right = center', plan=1, tone='bad', where=lambda s: not open647(s),
                  title=lambda s: f'No match between {s.center} and {s.center + 1}', say=none647)],
      facts=lambda s: [('total', s.total, 'good')],
      outro=lambda s: f'{s._result} palindromes. Each comparison either counted one or closed a middle, so no palindrome was re-read from scratch.')

# ---------------------------------------------------------------- 523 Continuous Subarray Sum
example(523, {'nums': [3, 5, 6, 2, 4, 3], 'k': 6}, True)
def view(s):
    q = s.right is not None and s._phase != 'end'
    if s._phase == 'end': return [array('nums', s.nums, window=(s.left, s.right, 'good'))]
    tone = None
    if q: tone = 'good' if s._branch else 'bad'
    return [array('nums', s.nums, window=(s.left, s.right, tone) if q else None, ptr=[('start', s.left, 'info'), ('end', s.right, 'active')] if q else [])]
def why523b(s):
    size, t, k = s.right - s.left + 1, s.current_sum, s.k
    rem = t % k
    if s._branch: return f'{t} is {t // k} × {k}, and the run holds {size} values. Both conditions hold, so the answer is True.'
    if size == 1 and rem == 0: return f'{t} is a multiple of {k}, but a run needs at least two values. It does not count.'
    if size == 1: return f'A new start at position {s.left}. One value alone is never long enough.' if s.left else f'Start at position 0 with just {t}. A run needs at least two values.'
    if s.right == len(s.nums) - 1: return f'{t} leaves {rem}. That was the last end for start {s.left}, with no success.'
    x = s.nums[s.right]
    if rem == 0: return f'{t} divides by {k}.'
    if size == 2: return f'With two values the run is long enough, but {t} is {k - rem} short of the next multiple of {k}.'
    if size == 3: return f'Adding {x} makes {t}. That leaves {rem} over, so this run fails too.'
    if size == 4: return f'The run now holds four values and sums to {t}: not a multiple of {k}.'
    return f'{size} values make {t}. Still {k - rem} short of a multiple, so keep extending.'
scene(523, 'brute', view=view, start='for left',
      plan=['Fix where the run starts', 'Extend it, keeping its sum', 'Two or more values and a multiple of k?'],
      intro=lambda s: f'Find a run of at least two neighbours whose sum is a multiple of {s.k}. The direct way: add up every run.',
      steps=[step('if right-left+1 >= 2', plan=lambda s: 1 if s.right == s.left else 2, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Run {s.left} to {s.right}: sum {s.current_sum}' + (' works' if s._branch else ''),
                  calc=lambda s: f'{s.current_sum} ÷ {s.k} leaves {s.current_sum % s.k}', say=why523b)],
      facts=lambda s: [('k', s.k, 'alt')],
      outro=lambda s: 'Such a run exists. But every start added its runs from nothing, about n × n sums in the worst case.')
def two523(s):
    end = s._phase == 'end'
    i = s.index
    mark, win = {}, None
    hit = i is not None and s.remainder is not None and (s.first_index or {}).get(s.remainder, i) < i
    if hit:
        a = s.first_index[s.remainder] + 1
        win = (a, i, 'good' if i - a + 1 >= 2 else 'bad')
    return [array('nums', s.nums, window=win, ptr=[('now', i, 'active')] if i is not None and not end else [], mark={j: 'done' for j in range(i or 0)} if not win else {}),
            mapping('Remainder → first position that had it (−1 = before the start)', s.first_index,
                    mark={s.remainder: ('good' if not hit or i - s.first_index[s.remainder] >= 2 else 'bad')} if s.remainder is not None else {}, side=False)]
def new523(s):
    r, i, k, P = s.remainder, s.index, s.k, s.prefix_sum
    if i == 0: return f'Remainder {r} is new. Keep the earliest position for it, since an earlier position gives a longer run.'
    if i == 1: return f'The total is now {P}, leaving {r}. No earlier total left {r}, so no run ending here divides by {k}.'
    return f'{r} has not been seen either. Remember that the total first left {r} at position {i}.'
def hit523(s):
    r, i = s.remainder, s.index; f = s.first_index[r]; k = s.k
    part = s.nums[f + 1:i + 1]
    if not s._branch: return f'Remainder {r} was also at position {f}, so the {part[0]} between is a multiple of {k}. But that run is one value. Keep the older position.'
    return f'Remainder {r} was first at position {f}. The values after it, up to here, sum to {sum(part)}: {len(part)} values, a multiple of {k}.'
scene(523, 'fast', view=two523, start='for index',
      plan=['Extend the running total', 'Look up its remainder', 'Seen two or more places back? Done', 'New remainder: record its position'],
      intro=lambda s: f'A run is the difference of two running totals. That difference is a multiple of {s.k} exactly when both totals leave the same remainder.',
      steps=[step('first_index[remainder]=index', plan=3, tone='info', title=lambda s: f'Total {s.prefix_sum} leaves {s.remainder}',
                  calc=lambda s: f'{s.prefix_sum} ÷ {s.k} leaves {s.remainder}', say=new523),
             step('if index-first_index', plan=2, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Remainder {s.remainder} again: ' + ('long enough' if s._branch else 'too short'),
                  calc=lambda s: f'{s.index} − {s.first_index[s.remainder] if s.first_index[s.remainder] >= 0 else "(−1)"} = {s.index - s.first_index[s.remainder]}', say=hit523)],
      facts=lambda s: [('k', s.k, 'alt'), ('running total', s.prefix_sum, 'info')],
      outro=lambda s: 'Such a run exists. One pass, with one lookup per value: the remainders replaced all the repeated adding.')

# ---------------------------------------------------------------- 451 Sort Characters By Frequency
example(451, {'s': 'bananas'}, 'aaannbs')
def view(s):
    r = s.ranked or []
    n = 0 if s._sub is None else s._sub + 1
    if s._phase == 'end': n = len(r)
    out = ''.join(c * s.counts[c] for c in r[:n])
    return [array('s', list(s.s), mark={j: 'active' for j, c in enumerate(s.s) if s._sub is not None and c == r[s._sub]}),
            mapping('Count of each letter', {c: s.counts[c] for c in r} if r else s.counts, side=False, mark={r[s._sub]: 'active'} if s._sub is not None else {}),
            array('answer', list(out) + [''] * (len(s.s) - len(out)), mark={j: 'good' for j in range(len(out))})]
def emit451(s):
    c = s.ranked[s._sub]; n = s.counts[c]
    if s._sub == 0: return f'"{c}" is the most frequent, so all {n} copies go first, kept together.'
    if s._sub == len(s.ranked) - 1: return f'"{c}" comes last, and the answer now uses every letter.'
    if n == 1: return f'"{c}" appears once. It ties with other single letters, and either order is accepted.'
    return f'Next in rank is "{c}" with {n} copies.'
scene(451, 'brute', view=view, start='for char',
      plan=['Count every letter', 'Sort the letters by their counts', 'Write each letter that many times'],
      intro='Letters must be grouped, with the more frequent groups first. The direct way: count them, then sort the distinct letters by count.',
      steps=[step('counts[char]=counts.get', plan=0, tone='info', where=lambda s: sum(s.counts.values()) == len(s.s), title='Count every letter',
                  calc=lambda s: f'{len(s.s)} letters, {len(s.counts)} different',
                  say='One pass gives the count of each letter. The order of the letters in the word no longer matters.'),
             step('ranked=sorted', plan=1, tone='move', title='Sort the letters by count', calc=lambda s: ', '.join(f'{c} ({s.counts[c]})' for c in s.ranked),
                  say='A general comparison sort puts the biggest count first. It never uses the fact that a count cannot exceed the length of the word.'),
             step('return "".join', before=True, plan=2, tone='good', expand=lambda s: range(len(s.ranked)),
                  title=lambda s: f'Write "{s.ranked[s._sub] * s.counts[s.ranked[s._sub]]}"', say=emit451)],
      routine={'for char in s': 'building the count map; the step shows and describes the finished counts'},
      outro=lambda s: f'The answer is "{s._result}". The sort is the step that bucketing by count can remove.')
def done451(s):
    if s._phase == 'end': return s._result
    return ''.join(s.answer or [])
def gap451(s):
    empty = [v['frequency'] for loop, v in s._gap if loop.startswith('for frequency')]
    if not empty: return ''
    return f'Buckets {max(empty)} down to {min(empty)} were checked first. All are empty, so nothing was written.'
def two451(s):
    b = s.buckets
    top = max(s.counts.values()) if s.counts and s.buckets is not None else 0
    rows = [[f, ', '.join(b[f]) if b[f] else '–'] for f in range(top, 0, -1)] if b else []
    out = done451(s)
    f = s.frequency if s.frequency is not None else None
    mark = {k: 'active' for k, r in enumerate(rows) if f == r[0]} if s._phase != 'end' else {}
    return [mapping('Count of each letter', s.counts, side=False, mark={s.char: 'active'} if s.char is not None and s.answer is None and s._phase != 'end' else {}),
            table('Buckets: how often → which letters', ['times', 'letters'], rows, mark=mark),
            array('answer', list(out) + [''] * (len(s.s) - len(out)), mark={j: 'good' for j in range(len(out))})]
def drop451(s):
    c, f = s.char, s.frequency; mates = s.buckets[f]
    if len(mates) > 1: return f'"{c}" also appears {f} time' + ('s' if f > 1 else '') + f', so it joins "{mates[0]}" in the same bucket. No comparison is needed.'
    if len([x for x in s.buckets if x]) == 1: return f'"{c}" goes into the bucket numbered {f}. The bucket number is its count, so position alone records the ranking.'
    return f'"{c}" drops straight into bucket {f}.'
def read451(s):
    c, f = s.char, s.frequency
    if len(''.join(s.answer)) == f: return f'Read buckets from the highest count down. The first letter found is "{c}", so its {f} copies lead.'
    if f == 1 and s.buckets[1].index(c) > 0: return f'"{c}" shares the last bucket, so it follows directly. The answer is full.'
    if f == 1: return f'Bucket 1 holds the letters seen once. "{c}" is written first.'
    return f'The next bucket down is {f}, holding "{c}".'
scene(451, 'fast', view=two451, start='for index',
      plan=['Count every letter', 'Put each letter in the bucket of its count', 'Read buckets from high to low'],
      intro=lambda s: f'No letter can appear more than {len(s.s)} times. So counts can be used as bucket numbers, and no sorting is needed.',
      steps=[step('counts[char]=counts.get', plan=0, tone='info', where=lambda s: s.index == len(s.s) - 1, title='Count every letter',
                  calc=lambda s: f'{len(s.s)} letters, {len(s.counts)} different', say='One pass, exactly as before. The difference is what happens to the counts next.'),
             step('buckets[frequency].append', plan=1, tone='move', title=lambda s: f'"{s.char}" goes to bucket {s.frequency}', say=drop451),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Write "{s.char * s.frequency}"', say=read451)],
      routine={'for index,char in enumerate(s)': 'building the count map; the step shows and describes the finished counts'},
      gap=gap451,
      outro=lambda s: f'The answer is "{s._result}". Counting, bucketing and reading each take one pass.')

# ---------------------------------------------------------------- 16 3Sum Closest
example(16, {'nums': [4, -1, 8, -5, 1], 'target': 6}, 7)
def near16(s, a, b): return abs(a - s.target) < abs(b - s.target)
def view(s):
    q = s.first is not None and s._phase != 'end'
    ptr = [('a', s.first, 'alt'), ('b', s.left, 'info'), ('c', s.right, 'active')] if q else []
    return [array('nums', s.nums, ptr=ptr, mark={s.first: 'alt', s.left: 'info', s.right: 'active'} if q else {})]
def best16(s):
    if s.total is not None and s._phase == 'step' and near16(s, s.total, s.best): return s.total
    return s.best
def facts16(s): return [('target', s.target, 'alt'), ('closest sum so far', best16(s), 'good')]
trip16 = lambda s: ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in (s.nums[s.first], s.nums[s.left], s.nums[s.right])) + f' = {fmt(s.total)}'
def why16b(s):
    d, t = abs(s.total - s.target), fmt(s.total)
    if s._branch: return f'{t} is {d} away from {s.target}, closer than {fmt(s.best)}. It becomes the sum to beat.'
    if s.total == s.best: return 'This is the triple the search started with, so nothing changes.'
    if d == abs(s.best - s.target): return f'{t} is also {d} away, a tie with {fmt(s.best)}. Only a strictly closer sum replaces it.'
    b, bd = fmt(s.best), abs(s.best - s.target)
    if bd > 1: return f'{t} misses by {d}, worse than the {bd} of the current {b}.'
    if s.total < 0: return f'A negative total is far from {s.target}: {d} away.'
    if d > 5: return f'{t} ' + ('overshoots by' if s.total > s.target else 'falls short by') + f' {d}, nowhere near the best so far.'
    if d > 3: return f'Using {fmt(s.nums[s.first])}, {fmt(s.nums[s.left])} and {fmt(s.nums[s.right])} leaves a gap of {d}.'
    if s.total > s.target: return f'Close, {d} over, but {b} is only {bd} away and stays.'
    return f'{t} is {d} under, which does not beat {b}.'
scene(16, 'brute', view=view, start='for first',
      plan=['Take every group of three', 'Measure how far its sum is from the target', 'Keep the closest sum'],
      intro=lambda s: f'Pick three values whose sum lands closest to {s.target}. The direct way tries every group of three.',
      steps=[step('if abs(total-target)', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Sum {fmt(s.total)}: ' + ('closer' if s._branch else 'no better'), calc=trip16, say=why16b)],
      facts=lambda s: [('target', s.target, 'alt'), ('closest sum so far', s.total if s._branch else s.best, 'good')],
      outro=lambda s: f'The closest sum is {fmt(s._result)}. All ten triples were tried; with more values the count grows with n × n × n.')
def why16(s):
    t, goal = s.total, s.target
    low = t < goal
    move = 'b' if low else 'c'
    old, new = s.nums[s.left if low else s.right], s.nums[s.left + 1 if low else s.right - 1]
    lead = f'{fmt(t)} is {abs(t - goal)} ' + ('under' if low else 'over') + '. '
    if s.left + 1 == s.right: return lead + f'No pair is left to try with {fmt(s.nums[s.first])} as the first value.'
    if low: return lead + f'With c already the largest left, {fmt(old)} cannot do better. Move b up to {fmt(new)} to raise the sum.'
    return lead + f'With b the smallest left, {fmt(old)} can only overshoot more. Move c down to {fmt(new)}.'
scene(16, 'fast', view=view, start='for first',
      plan=['Sort, then fix the first value', 'Add the values at both ends of the rest', 'Too small: raise b. Too big: lower c'],
      intro=lambda s: f'The values are sorted first. That gives a direction: moving b right raises the sum and moving c left lowers it, so most triples never need testing.',
      steps=[step('if total<target', plan=2, tone=lambda s: 'good' if s.total == s.best and (s._prev.best != s.best or s._prev.total is None) else 'move',
                  title=lambda s: f'Sum {fmt(s.total)}: ' + ('raise b' if s._branch else 'lower c'), calc=trip16, say=why16)],
      facts=lambda s: [('target', s.target, 'alt'), ('closest sum so far', s.best, 'good')],
      outro=lambda s: f'The closest sum is {fmt(s._result)}. For each first value the two pointers crossed the rest once, instead of testing every pair.')

# ---------------------------------------------------------------- 986 Interval List Intersections
def rows986(s, a, b, found, tone='active'):
    first = [(x, y, tone if i == a else 'done' if a is not None and i < a else 'plain', f'{x}–{y}') for i, (x, y) in enumerate(s.firstList)]
    second = [(x, y, tone if i == b else 'done' if b is not None and i < b else 'plain', f'{x}–{y}') for i, (x, y) in enumerate(s.secondList)]
    return [('first', first), ('second', second), ('shared', [(x, y, 'good', ' ') for x, y in found])]
def pair986(s): return s.firstList[s.left], s.secondList[s.right]
def now986(s):
    a, b = pair986(s)
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return lo, hi
def got986(s):
    found = list(s.answer or [])
    lo, hi = now986(s)
    if lo <= hi and [lo, hi] not in found: found.append([lo, hi])
    return found
def brute986(s):
    if s._phase == 'end' or s.start is None: return [intervals('Time line', rows986(s, None, None, s.answer or []))]
    a, b = s.left, s.right
    first = [(x, y, 'active' if i == a else 'plain', f'{x}–{y}') for i, (x, y) in enumerate(s.firstList)]
    second = [(x, y, 'info' if i == b else 'plain', f'{x}–{y}') for i, (x, y) in enumerate(s.secondList)]
    shared = [(x, y, 'good', ' ') for x, y in got986(s)]
    return [intervals('Time line', [('first', first), ('second', second), ('shared', shared)])]
def calc986(s):
    a, b = pair986(s); lo, hi = now986(s)
    return f'latest start {lo}, earliest end {hi}'
def why986b(s):
    a, b = pair986(s); lo, hi = now986(s)
    if lo < hi: return f'{a[0]}–{a[1]} and {b[0]}–{b[1]} are both active from {lo} to {hi}, so record that piece.'
    if lo == hi: return f'They only touch at {lo}. The ends are included, so a single point still counts.'
    if b[0] > a[1]:
        if s.right == len(s.secondList) - 1: return f'Even the last one, {b[0]}–{b[1]}, is tried, although it begins after {a[1]}.'
        if s.right == 1: return f'{b[0]} is later than {a[1]}, so there is no overlap. The second list is sorted, so everything after it misses too.'
        return f'This starts at {b[0]}, further still from the end at {a[1]}. It was bound to fail.'
    if s.right == 0: return f'Back to the start of the second list: {b[0]}–{b[1]} was over before {a[0]} arrived.'
    return f'{b[0]}–{b[1]} also finished before {a[0]}, so nothing is shared.'
scene(986, 'brute', view=brute986, start='for left',
      plan=['Pair every interval with every other', 'Latest start to earliest end', 'Keep it if that range is not empty'],
      intro='Find the times covered by both lists. Two intervals share the range from the later start to the earlier end. The direct way tries every pair.',
      steps=[step('if start<=end', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{pair986(s)[0][0]}–{pair986(s)[0][1]} with {pair986(s)[1][0]}–{pair986(s)[1][1]}', calc=calc986, say=why986b)],
      facts=lambda s: [('pairs tried', s.left * len(s.secondList) + s.right + 1 if s.start is not None and s._phase != 'end' else None, 'info')],
      outro=lambda s: f'{len(s._result)} shared pieces, but {len(s.firstList) * len(s.secondList) - len(s._result)} of the {len(s.firstList) * len(s.secondList)} pairs shared nothing. Because both lists are sorted, such pairs can be skipped.')
def fast986(s):
    if s._phase == 'end' or s.start is None:
        a = b = None if s._phase == 'end' else 0
        return [intervals('Time line', rows986(s, a, b, s.answer or []))]
    return [intervals('Time line', rows986(s, s.left, s.right, s.answer or []))]
def why986(s):
    a, b = pair986(s); lo, hi = now986(s)
    if a[1] < b[1]: who, other, end, oend = 'first', 'second', a[1], b[1]
    else: who, other, end, oend = 'second', 'first', b[1], a[1]
    got = f'They share {lo} to {hi}. ' if lo < hi else f'They share the single point {lo}. ' if lo == hi else 'No overlap. '
    last = (s.left == len(s.firstList) - 1) if who == 'first' else (s.right == len(s.secondList) - 1)
    if last: return got + f'The interval ending at {end} is the last of the {who} list, so nothing else can overlap.'
    return got + f'The {who} one ends at {end}, before {oend}. It cannot reach anything later, so advance the {who} list.'
scene(986, 'fast', view=fast986, start='while left<len',
      plan=['Look at one interval from each list', 'Record what they share', 'Drop the one that ends first'],
      intro='Both lists are sorted and do not overlap themselves. So walk them together: whichever interval ends first can never meet anything further on.',
      steps=[step('if firstList[left][1]<secondList', plan=lambda s: 1 if now986(s)[0] <= now986(s)[1] else 2, tone=lambda s: 'good' if now986(s)[0] <= now986(s)[1] else 'move',
                  title=lambda s: f'{pair986(s)[0][0]}–{pair986(s)[0][1]} with {pair986(s)[1][0]}–{pair986(s)[1][1]}', calc=calc986, say=why986)],
      outro=lambda s: f'{len(s._result)} shared pieces. Each comparison retired one interval, so the work is one pass over both lists.')

# ---------------------------------------------------------------- 18 4Sum
def signed(v): return ' + '.join(f'({fmt(x)})' if x < 0 else fmt(x) for x in v)
def four18(s): return [s.nums[i] for i in (s.first, s.second, s.left, s.right)]
def view(s):
    q = s.right is not None and s._phase != 'end'
    idx = (s.first, s.second, s.left, s.right) if q else ()
    found = sorted(s.answer or [], key=repr)
    if q and s._branch and tuple(sorted(four18(s))) not in [tuple(x) for x in found]: found = found + [tuple(sorted(four18(s)))]
    return [array('nums', s.nums, ptr=[(n, i, t) for (n, t), i in zip((('a', 'alt'), ('b', 'pink'), ('c', 'info'), ('d', 'active')), idx)],
                  mark={i: t for i, t in zip(idx, ('alt', 'pink', 'info', 'active'))}),
            chips('Quadruples found (no repeats)', [fmt(list(x)) for x in found], empty='none yet')]
def why18b(s):
    v = four18(s); t = sum(v); g = s.target
    if s._branch:
        k = len(s.answer or [])
        if k == 0: return f'These four reach {g}. Store them sorted in a set, so the same values found in another order count once.'
        if k == 1: return f'A second match, using both {fmt(v[2])} and {fmt(v[3])}. Sorted, it differs from the first, so the set keeps it.'
        return f'This one uses both zeros with {fmt(v[2])} and {fmt(v[3])}: a third distinct set.'
    if s.left == s.second + 1 and s.right == s.left + 1:
        if any(sorted((s.nums[i], s.nums[j])) == sorted((v[0], v[1])) for i in range(len(s.nums)) for j in range(i + 1, len(s.nums)) if (i, j) < (s.first, s.second)):
            return f'The values {fmt(v[0])} and {fmt(v[1])} already led an earlier round, from other positions. Anything found now would repeat a set.'
        return f'A new pair of leading values, {fmt(v[0])} and {fmt(v[1])}. The first try with them gives {fmt(t)}.'
    off = f'{abs(t - g)} ' + ('under' if t < g else 'over')
    if s.right == len(s.nums) - 1:
        if s.left == len(s.nums) - 2: return f'{off.capitalize()}. No positions are left to move to with {fmt(v[0])} and {fmt(v[1])} in front, so the second value changes.'
        if s.left == s.second + 1: return f'{off.capitalize()}, and that was the last choice for d. So c moves on from {fmt(v[2])}.'
        return f'The last d for this c lands {off}. Next, c moves past position {s.left}.'
    return f'{fmt(t)} is {off}, so keep the first three and try the next d.'
def gap18b(s):
    n = len(s.nums)
    firsts = [v['first'] for loop, v in s._gap if loop.startswith('for first')]
    if firsts: return f'Also stepped through: a at position {min(firsts)} or later, and other late b and c. None leaves four positions, so no sum.'
    if any(loop.startswith('for second') for loop, v in s._gap): return f'Also stepped through: c at position {n - 1}, then b at {n - 2} and {n - 1}. None leaves room for four values, so no sum.'
    return f'Also stepped through: c at position {n - 1}. No position is left for d, so there is nothing to add.'
scene(18, 'brute', view=view, start='for first',
      plan=['Choose four positions', 'Add the four values', 'Store matches without repeats'],
      intro=lambda s: f'Find every different set of four values that adds up to {s.target}. The direct way tries all choices of four positions.',
      steps=[step('if nums[first]+nums[second]', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Sum {fmt(sum(four18(s)))}: ' + ('keep it' if s._branch else 'no'), calc=lambda s: f'{signed(four18(s))} = {fmt(sum(four18(s)))}', say=why18b)],
      facts=lambda s: [('target', s.target, 'alt')],
      gap=gap18b,
      outro=lambda s: f'{len(s._result)} quadruples. Six values already need fifteen tries, and the count grows with n to the fourth power.')
def look18(s):
    """'skip' for a repeated leading value, otherwise the four positions being summed."""
    return s.left is None or s.right is None or s.total is None or (s.second > 0 and s.second > s.first + 1 and s.nums[s.second] == s.nums[s.second - 1])
def vfast18(s):
    q = s.second is not None and s._phase != 'end'
    ptr, mark = [], {}
    if q:
        a, b = s.first, s.second
        ptr = [('a', a, 'alt'), ('b', b, 'pink')]; mark = {a: 'alt', b: 'pink'}
        if not look18(s):
            c, d = s.left, s.right
            if added18(s): c, d = used18(s)
            ptr += [('c', c, 'info'), ('d', d, 'active')]; mark.update({c: 'info', d: 'active'})
        else: mark[b] = 'bad'
    return [array('nums, sorted', s.nums, ptr=ptr, mark=mark), chips('Quadruples found', [fmt(x) for x in s.answer or []], mark={len(s.answer) - 1: 'good'} if q and added18(s) else {}, empty='none yet')]
def added18(s): return s._prev is not None and s.answer is not None and s._branch is None and len(s.answer) > len(s._prev.answer or [])
def used18(s):
    """Positions that made the latest quadruple: the pointers have already stepped past them."""
    want = s.answer[-1]
    c = next(i for i in range(s.second + 1, len(s.nums)) if s.nums[i] == want[2])
    d = max(i for i in range(c + 1, len(s.nums)) if s.nums[i] == want[3])
    return c, d
def why18(s):
    v = four18(s); t = sum(v)
    if s.left > s.second + 1 and s.nums[s.left] == s.nums[s.left - 1] and s._prev.total == t: return f'The new c is another {fmt(v[2])}, so the sum stays {fmt(t)}. Still too small: move c once more.'
    if t < s.target: return f'{fmt(t)} is too small. d is already the largest value left, so only a bigger c can help: move c right.'
    return f'{fmt(t)} is too big. c is the smallest value left, so d must come down.'
def hit18(s):
    q = s.answer[-1]
    if len(s.answer) == 1: return f'Exactly {s.target}. Record it, then move both c and d inward, stepping over equal values so it is not found twice.'
    if len(s.answer) == 2: return f'With b now {fmt(q[1])}, the very first c and d already fit. Record it.'
    return f'After lowering d, the values {", ".join(map(fmt, q))} reach {s.target}. That is the third different quadruple.'
scene(18, 'fast', view=vfast18, start='for first',
      plan=['Sort the values', 'Fix a and b, skipping repeats', 'Move c and d toward each other', 'Record a match and step past copies'],
      intro='Sort first. Then fix two values and let two pointers look for the other pair: a small sum moves one up, a big sum moves the other down.',
      steps=[step('total=nums', plan=2, tone='move', where=lambda s: s.total != s.target,
                  title=lambda s: f'Sum {fmt(s.total)}: ' + ('raise c' if s.total < s.target else 'lower d'), calc=lambda s: f'{signed(four18(s))} = {fmt(s.total)}', say=why18),
             step('answer.append', plan=3, tone='good', title=lambda s: f'Found {fmt(s.answer[-1])}', calc=lambda s: f'{signed(s.answer[-1])} = {s.target}', say=hit18),
             step('continue', before=True, plan=1, tone='bad', title=lambda s: f'Skip the repeated {fmt(s.nums[s.second])}',
                  say=lambda s: f'b would be {fmt(s.nums[s.second])} again while a is still {fmt(s.nums[s.first])}. It could only rebuild quadruples already handled.')],
      facts=lambda s: [('target', s.target, 'alt')],
      outro=lambda s: f'{len(s._result)} quadruples, no set needed. Sorting lets one pointer pass replace two of the four nested choices.')

# ---------------------------------------------------------------- 904 Fruit Into Baskets
example(904, {'fruits': [2, 1, 2, 3, 3, 2, 1]}, 4)
def view(s):
    q = s.right is not None and s._phase != 'end'
    if s._phase == 'end': return [array('fruit types, tree by tree', s.fruits, window=(*best904(s), 'good')), chips('Types met on this walk', sorted(set(s.fruits[best904(s)[0]:best904(s)[1] + 1])))]
    over = q and len(set(s.fruits[s.left:s.right + 1])) > 2
    return [array('fruit types, tree by tree', s.fruits, window=(s.left, s.right, 'bad' if over else 'info') if q else None,
                  ptr=[('start', s.left, 'info'), ('end', s.right, 'active')] if q else [], mark={s.right: 'bad'} if over else {}),
            chips('Types met on this walk', list(s.basket or []), mark={list(s.basket).index(s.fruits[s.right]): 'bad'} if over else {})]
def size904(s): return s.right - s.left + (0 if len(s.basket) > 2 else 1)
def record904(s):
    """This start's walk is longer than every walk from an earlier start."""
    before = 0
    for i in range(s.left):
        j = i
        while j < len(s.fruits) and len(set(s.fruits[i:j + 1])) <= 2: j += 1
        before = max(before, j - i)
    return size904(s) > before
def take904(s):
    a, r = s.left, s.right; t, n = s.fruits[r], r - a + 1
    if r == a: return f'Empty both baskets and start at position {a}. The first tree there gives type {t}.'
    if t not in s.fruits[a:r]: return f'Type {t} at position {r} takes the second basket. The walk from {a} now has {n} trees.'
    return f'Type {t} at position {r} is already in a basket, so the walk from {a} grows to {n} trees.'
def why904b(s):
    a, n = s.left, size904(s)
    if len(s.basket) > 2:
        new, r = s.fruits[s.right], s.right
        kept = ' and '.join(map(str, sorted(set(s.fruits[a:r]))))
        if a == 0: return f'Baskets take types {kept}. Type {new} at position {r} fits neither, so this walk ends with {n} trees.'
        if a == 1: return f'One tree later, the same type {new} blocks the way. Only {n} trees: starting later did not help.'
        if record904(s): return f'Skipping the early trees pays off: types {kept} carry on to position {r - 1}, giving {n} trees.'
        if n == 3: return f'This walk lies inside the previous one, up to position {r - 1}. It can only be shorter: {n} trees.'
        return f'Types {kept} give just {n} trees before position {r} brings in type {new}.'
    if a == len(s.fruits) - 1: return 'The last start has only one tree left to take.'
    return f'No third type turns up before the row ends, so this walk takes all {n} remaining trees.'
scene(904, 'brute', view=view, start='for left',
      plan=['Pick the first tree', 'Take trees until a third type appears', 'Keep the longest walk'],
      intro='Two baskets means the walk may hold only two fruit types, and it cannot skip a tree. So: the longest stretch with at most two types. Try every first tree.',
      steps=[step('max_length=max', plan=1, tone='info', where=lambda s: s.right < len(s.fruits) - 1,
                  title=lambda s: f'From {s.left}: take the tree at {s.right}', say=take904),
             step('break', before=True, plan=lambda s: 2 if record904(s) else 1, tone=lambda s: 'good' if record904(s) else 'bad', title=lambda s: f'From {s.left}: ' + plural(size904(s), 'tree'), say=why904b),
             step('max_length=max', plan=2, tone='good', where=lambda s: s.right == len(s.fruits) - 1, title=lambda s: f'From {s.left}: ' + plural(size904(s), 'tree'), say=why904b)],
      facts=lambda s: [('longest so far', s.max_length, 'good')],
      outro=lambda s: f'The longest walk takes {s._result} trees. Each start refilled the baskets from nothing, re-reading trees already counted.')
def best904(s):
    return max((( i, j) for i in range(len(s.fruits)) for j in range(i, len(s.fruits)) if len(set(s.fruits[i:j + 1])) <= 2), key=lambda q: q[1] - q[0])
def two904(s):
    q = s.right is not None and s._phase != 'end'
    if s._phase == 'end': return [array('fruit types, tree by tree', s.fruits, window=(*best904(s), 'good')), mapping('Type → how many in window', {k: s.fruits[best904(s)[0]:best904(s)[1] + 1].count(k) for k in s.fruits[best904(s)[0]:best904(s)[1] + 1]}, side=False)]
    over = q and len(s.counts) > 2
    return [array('fruit types, tree by tree', s.fruits, window=(s.left, s.right, 'bad' if over else 'info') if q else None,
                  ptr=[('start', s.left, 'info'), ('end', s.right, 'active')] if q else []),
            mapping('Type → how many in window', s.counts, mark={s.fruit: 'bad' if over else 'active'} if q and s.fruit in (s.counts or {}) else {}, side=False)]
def drop904(s):
    out, left = s.outgoing, s.counts.get(s.outgoing, 0)
    if left: return f'One {out} leaves from the left, but {left} of type {out} remains. ' + ('Still three types, so keep dropping.' if len(s.counts) > 2 else 'The window is legal.')
    return f'That was the last {out} in the window, so the type disappears and only two remain. The window starts at {s.left} now.'
def grow904(s):
    n = s.right - s.left + 1
    if s.right == 0: return 'The first tree goes into a basket. The window can grow as long as no third type gets in.'
    if s.right == 1: return f'Type {s.fruit} takes the second basket. Both are now spoken for.'
    if n > s._prev.max_length: return f'Type {s.fruit} already has a basket, so the window stretches to {n} trees, the longest yet.'
    return f'Back within two types with {n} trees. That is short of the best, {s.max_length}.' if n < s.max_length else f'{n} trees, equal to the best so far.'
scene(904, 'fast', view=two904, start='for right',
      plan=['Add the next tree to the window', 'Three types? Drop trees from the left', 'Record the longest legal window'],
      intro='Keep one window that never holds more than two types. When a new tree breaks that, shrink from the left instead of starting over.',
      steps=[step('counts[fruit]=counts.get', plan=0, tone='bad', where=lambda s: len(s.counts) > 2, title=lambda s: f'Type {s.fruit} is a third type',
                  say=lambda s: f'Types {", ".join(str(k) for k in s.counts if k != s.fruit)} fill both baskets. Trees must leave from the left until one of those types is gone.'),
             step('left+=1', plan=1, tone='move', title=lambda s: f'Drop a {s.outgoing} from the left', say=drop904),
             step('max_length=max', plan=2, tone='good', where=lambda s: s._prev.right != s.right, title=lambda s: f'Window of {s.right - s.left + 1}: trees {s.left} to {s.right}', say=grow904)],
      facts=lambda s: [('longest so far', s.max_length, 'good')],
      outro=lambda s: f'The answer is {s._result}. Both ends only moved right, so every tree entered and left the window at most once.')

# ---------------------------------------------------------------- 918 Maximum Sum Circular Subarray
def run918(s):
    n = len(s.nums); return [(s.left + i) % n for i in range(s.length + 1)]
def circ918(s):
    n = len(s.nums)
    return max((sum(s.nums[(a + i) % n] for i in range(m)), a, m) for a in range(n) for m in range(1, n + 1))
def view(s):
    if s._phase == 'end':
        _, a, m = circ918(s); return [array('nums (the two ends are joined)', s.nums, mark={(a + i) % len(s.nums): 'good' for i in range(m)})]
    q = s.length is not None
    run, end = [], None
    if q:
        run, end = run918(s), s.right
        if summary918(s):  # the last start is shown as one frame: draw its best run
            m = from918(s)[1]
            run = [(s.left + i) % len(s.nums) for i in range(m)]; end = run[-1]
    mark = {i: 'info' for i in run}
    ptr = [('start', s.left, 'alt'), ('end', end, 'active')] if q else []
    return [array('nums (the two ends are joined)', s.nums, ptr=ptr, mark=mark)]
def from918(s):
    n = len(s.nums); sums = [sum(s.nums[(s.left + i) % n] for i in range(m)) for m in range(1, n + 1)]
    return max(sums), sums.index(max(sums)) + 1
def summary918(s): return s.left == len(s.nums) - 1 and s.length == len(s.nums) - 1
def why918b(s):
    n = len(s.nums)
    if summary918(s):
        top = from918(s)[0]
        return f'The last start reaches {fmt(top)}: it misses the 5 and the {fmt(s.nums[5])}, short of {s.best}.'
    x, w = s.nums[s.right], fmt(s.current_sum)
    if s.length == 0:
        if s.left == 0: return 'A run is a stretch of neighbours. Start with one value and lengthen it.'
        return f'Start again at position {s.left} with {fmt(x)} alone. Sums from the earlier starts are not reused.'
    text = f'{fmt(x)} at position {s.right} joins, ' + ('lifting' if x > 0 else 'lowering') + f' the sum to {w}.'
    if s.right == 0 and s.left > 0: text = f'Past the end, the run wraps to position 0. {fmt(x)} makes the sum {w}.'
    if improved918(s): return text + ' A new best.'
    if s.length == n - 1: return text + f' All {n} runs from position {s.left} are done.'
    return text
def improved918(s): return s.best > s._prev.best or s.left == 0 and s.length == 0
def calc918(s):
    if summary918(s) or s.length == 0: return None
    x = s.nums[s.right]
    return f'{fmt(s.current_sum - x)} + {f"({fmt(x)})" if x < 0 else x} = {fmt(s.current_sum)}'
def gap918(s):
    n = len(s.nums); a = n - 1
    if not s._gap: return ''
    sums = [sum(s.nums[(a + i) % n] for i in range(m)) for m in range(1, n + 1)]
    return f'Position {a}, runs of 1 to {n} values: {", ".join(map(fmt, sums))}. None beats {s.best}.'
scene(918, 'brute', view=view, start='for left',
      plan=['Choose where the run starts', 'Lengthen it, wrapping around', 'Keep the largest sum'],
      intro='The array is a circle, so a run may pass the end and continue at the front, using each position once. The direct way sums every run from every start.',
      steps=[step('best=max(best', plan=lambda s: 2 if improved918(s) else 1, tone=lambda s: 'good' if improved918(s) else 'info',
                  where=lambda s: s.left < len(s.nums) - 1 or s.length == len(s.nums) - 1,
                  title=lambda s: f'All runs from position {s.left}' if summary918(s) else f'Run of {s.length + 1} from {s.left}: sum {fmt(s.current_sum)}',
                  calc=calc918, say=why918b)],
      gap=gap918,
      facts=lambda s: [('best', s.best, 'good')],
      outro=lambda s: f'The best run sums to {s._result}. That was {len(s.nums) * len(s.nums)} running sums, one for every start and length.')
def runs918(s):
    """Positions of the best and worst runs ending at the current index."""
    i = s.index; hi = lo = 0; cmax = cmin = 0
    for j in range(i + 1):
        x = s.nums[j]
        if x >= cmax + x: hi = j
        if x <= cmin + x: lo = j
        cmax, cmin = max(x, cmax + x), min(x, cmin + x)
    return hi, lo
def extreme918(s, pick):
    n = len(s.nums)
    _, a, b = pick((sum(s.nums[a:b + 1]), a, b) for a in range(n) for b in range(a, n))
    return a, b
def two918(s):
    n = len(s.nums)
    best_row, worst_row, ptr = {}, {}, []
    if s._phase == 'end' or s.min_sum is not None and s.total == sum(s.nums) and s._branch is None and s._prev is not None and s._prev.index == n - 1 and s._prev.total == s.total:
        a, b = extreme918(s, min)
        best_row = {i: 'good' for i in range(n) if not a <= i <= b}
        worst_row = {i: 'bad' for i in range(a, b + 1)}
    elif s.index is not None:
        hi, lo = runs918(s); i = s.index
        best_row = {j: 'info' for j in range(hi, i + 1)}
        worst_row = {j: 'bad' for j in range(lo, i + 1)}
        ptr = [('now', i, 'active')]
    return [array('best run', s.nums, ptr=ptr, mark=best_row), array('worst run', s.nums, ptr=ptr, mark=worst_row)]
def why918(s):
    i, x = s.index, s.number
    if i == 0: return f'Both runs are just {x} so far. At every position each run either takes the value on, or restarts from it.'
    hi, lo = runs918(s)
    if lo == i and x < 0:
        if x < -5: return f'A big loss. The worst run restarts at {fmt(x)}. The best run is still {s.current_max}, above zero, so it carries on.'
        return f'{fmt(x)} is lowest on its own, so the worst run starts here. The best run keeps going at {s.current_max}.'
    if x < 0: return f'Adding {fmt(x)} deepens the worst run to {fmt(s.current_min)}. The best run drops to {s.current_max} but stays positive.'
    if hi == i: return f'Restarting at {x} beats carrying the old run on.'
    if s.current_max == s.max_sum: return f'Carrying the run on gives {s.current_max}, the best straight stretch so far.'
    if i == len(s.nums) - 1: return f'The last value lifts the best run here to {s.current_max}, short of {s.max_sum}. Both extremes are now known.'
    return f'{x} lifts the best run to {s.current_max}. The worst run here shrinks to {fmt(s.current_min)}, but {fmt(s.min_sum)} stays on record.'
def end918(s):
    w = s.total - s.min_sum
    return f'A wrapping run is everything except one middle stretch. Removing the worst stretch, {fmt(s.min_sum)}, leaves {w}, which beats the straight best of {s.max_sum}.'
scene(918, 'fast', view=two918, start='for index',
      plan=['Track the best run ending here', 'Also track the worst run', 'A wrapping run = total − worst run'],
      intro='A best run either stays in the middle, or wraps. If it wraps, what it leaves out is one straight stretch, and that stretch should have the smallest sum.',
      steps=[step('total+=number', plan=lambda s: 1 if s.number < 0 else 0, tone='info', title=lambda s: f'Take in {fmt(s.number)}',
                  calc=lambda s: f'best here {s.current_max}, worst here {fmt(s.current_min)}', say=why918),
             step('return max(max_sum', before=True, plan=2, tone='good', title='Compare straight with wrapping',
                  calc=lambda s: f'{s.total} − ({fmt(s.min_sum)}) = {s.total - s.min_sum}  vs  {s.max_sum}', say=end918)],
      facts=lambda s: [('total', s.total if s.index is not None else None, 'alt'), ('best straight run', s.max_sum if s.index is not None else None, 'good'), ('worst run so far', s.min_sum if s.index is not None else None, 'bad')],
      outro=lambda s: f'The answer is {s._result}. One pass tracked both extremes, so wrapping needed no extra scanning.')

# ---------------------------------------------------------------- 8 String to Integer (atoi)
example(8, {'s': ' -2147483649x'}, -2147483648)
def view(s):
    i = s.index if s._phase != 'end' else None
    done = len(s.s) - 1 if s._phase == 'end' else (i or 0)
    mark = {j: 'done' for j in range(done)}
    if i is not None and i < len(s.s): mark[i] = 'active'
    return [array('s', list(s.s), ptr=[('next', i if i is not None and i < len(s.s) else None, 'active')], mark=mark),
            chips('Digits collected', s.digits or [], empty='none yet', mark=chips8(s))]
def space8(s): return 'A leading space carries no information, so step over it.'
def sign8(s): return 'A sign may appear once, right here. A minus means the final number is negated.'
def stop8(s): return f'"{s.s[s.index]}" is not a digit, so reading ends. {len(s.digits)} digits were saved in a list.'
def keep8(s):
    n = len(s.digits)
    if n == 1: return 'Digits are only stored for now. No arithmetic happens in this pass.'
    return f'"{s.digits[-1]}" at position {s.index - 1} is a digit, so it joins the list: {n} stored so far.'
def build8(s):
    d, v = s.digit, s.value
    k = len(str(v)); old = v // 10
    if k == 1: return 'Now turn the saved digits into a number, left to right: ten times the value so far, plus the next digit.'
    if v == 214748364: return 'Nine digits in, the value still fits a 32-bit integer.'
    if v == 2 ** 31: return f'One more digit would give 2147483649, past the limit. Cap it at 2147483648.'
    return f'Shift {old} one place left and add {d}: digit number {k} from the list is in.'
def chips8(s):
    return {len(str(s.value)) - 1: 'active'} if s.value and s._phase != 'end' else {}
scene(8, 'brute', view=view, start='while index',
      plan=['Skip spaces and read the sign', 'Collect the digits', 'Build the number and clamp it'],
      intro='Turn text into a 32-bit integer: skip spaces, read an optional sign, then digits until something else. The direct way saves the digits first.',
      steps=[step('index+=1', plan=0, tone='move', where=lambda s: s.index == 1, title='Skip the space', say=space8),
             step('sign=-1', plan=0, tone='info', title='Read the minus sign', say=sign8),
             step('index+=1', plan=1, tone='move', where=lambda s: bool(s.digits) and s.value is None,
                  title=lambda s: f'Save the digit "{s.digits[-1]}"', say=keep8),
             step('value=0', plan=1, tone='info', title='Stop at the first non-digit', say=stop8),
             step('value=min', plan=2, tone=lambda s: 'bad' if s.value == 2 ** 31 else 'info',
                  title=lambda s: 'Build from the first digit' if s.value == 2 else 'After nine digits' if s.value == 214748364 else 'The tenth digit overflows' if s.value == 2 ** 31 else f'Build in the digit {s.digit}',
                  calc=lambda s: f'value = {s.value}' if s.value == 2 ** 31 else f'{s.value // 10} × 10 + {s.digit} = {s.value}', say=build8)],
      facts=lambda s: [('sign', ('−' if s.sign == -1 else '+') if s.sign else None, 'alt'), ('value', s.value, 'good')],
      outro=lambda s: f'The answer is {fmt(s._result)}, the smallest 32-bit integer. It needed a list of digits and a second pass over them.')
def two8(s):
    i = s.index if s._phase != 'end' else None
    done = len(s.s) - 2 if s._phase == 'end' else (i or 0)
    mark = {j: 'done' for j in range(done)}
    if s._phase == 'end': mark[len(s.s) - 2] = 'bad'
    if i is not None and i < len(s.s): mark[i] = 'active'
    return [array('s', list(s.s), ptr=[('next', i if i is not None and i < len(s.s) else None, 'active')], mark=mark)]
def digit8(s):
    v, d, lim = s.value, s.digit, s.limit
    k = len(str(v))
    if k == 1: return f'Before adding a digit, ask whether ten times the value plus {d} stays within the limit. With value 0 it clearly does.'
    before, room = v // 10, (lim - d) // 10
    if k == 2: return f'Shift the 2 one place left and add {d}. No list is kept.'
    if k == 3: return f'The check compares {before}, the value so far, with {room}. Far below, so append {d}.'
    if k == 5: return f'Five digits held as one number: {v}. The limit is still far away.'
    if k == 9: return f'{v} is the critical size: one more digit could cross {lim}.'
    if k == 4: return f'Each digit makes the number ten times bigger: {before} becomes {before * 10}, then plus {d}.'
    if k == 6: return f'{before} has five digits and the room is nine digits, so {d} is clearly safe.'
    if k == 7: return f'The order of the digits is kept automatically: earlier ones move left as {d} arrives.'
    return f'Now {v}. The limit has ten digits, this has eight: two places to spare.'
def over8(s):
    return f'Room is left for a value up to {(s.limit - s.digit) // 10} before adding {s.digit}, but it is already {s.value}. Return the limit now, before anything overflows.'
scene(8, 'fast', view=two8, start='while index<len(s) and s[index]==',
      plan=['Skip spaces and read the sign', 'Set the limit for that sign', 'Add digits while they still fit', 'Too big? Return the limit at once'],
      intro='One pass is enough: build the number while reading. The care is in checking, before each digit, that the result will still fit in 32 bits.',
      steps=[step('index+=1', plan=0, tone='move', where=lambda s: s.index == 1, title='Skip the space', say=space8),
             step('sign=-1', plan=0, tone='info', title='Read the minus sign', say=sign8),
             step('value=0', plan=1, tone='info', title='Pick the limit', calc=lambda s: f'limit = {s.limit}',
                  say='Negative numbers reach one further than positive ones: 2147483648 against 2147483647. The sign is known, so fix the limit now.'),
             step('value=value*10+digit', plan=2, tone='good', title=lambda s: f'Take the digit {s.digit}', calc=lambda s: f'value = {s.value}', say=digit8),
             step('return sign*limit', before=True, plan=3, tone='bad', title=lambda s: f'The digit {s.digit} would overflow',
                  calc=lambda s: f'{s.value} > ({s.limit} − {s.digit}) ÷ 10', say=over8)],
      facts=lambda s: [('sign', ('−' if s.sign == -1 else '+') if s.sign else None, 'alt'), ('value', s.value, 'good'), ('limit', s.limit, 'info')],
      outro=lambda s: f'The answer is {fmt(s._result)}. One pass, one running number, and the value never left the safe range.')

# ---------------------------------------------------------------- 6 Zigzag Conversion
example(6, {'s': 'PAYPALISH', 'numRows': 4}, 'PIALSYAHP')
def cell6(s, i):
    cyc = 2 * s.numRows - 2; k, r = divmod(i, cyc)
    return (r, k * (s.numRows - 1)) if r < s.numRows else (cyc - r, k * (s.numRows - 1) + r - s.numRows + 1)
def zig6(s, upto):
    cols = cell6(s, len(s.s) - 1)[1] + 1
    g = [[''] * cols for _ in range(s.numRows)]
    for i in range(upto):
        r, c = cell6(s, i); g[r][c] = s.s[i]
    return g
def view(s):
    i = s.index
    n = 0 if i is None else i + 1
    if s._phase == 'end': n = len(s.s)
    mark = {cell6(s, i): 'active'} if i is not None and s._phase != 'end' else {}
    return [array('s', list(s.s), ptr=[('now', i if s._phase != 'end' else None, 'active')], mark={j: 'done' for j in range(n)}),
            grid('Zigzag, row by row', zig6(s, n), mark=mark, axis=False)]
def put6(s):
    r, c = cell6(s, s.index); ch, i = s.char, s.index
    if i == 0: return f'The first letter starts row 0. From here the writing goes downward.'
    if r == 0: return f'"{ch}" is back in the top row, so the direction turns downward again.'
    if r == s.numRows - 1: return f'"{ch}" hits the bottom row. The next letter must head back up.'
    text = ''.join(x for x in zig6(s, i + 1)[r] if x)
    if i % (2 * s.numRows - 2) < s.numRows: return f'Going down: "{ch}" joins row {r}' + (f', which now reads "{text}".' if len(text) > 1 else '.')
    return f'On the way up: "{ch}" joins row {r}, which now reads "{text}".'
scene(6, 'brute', view=view, start='for index',
      plan=['Walk down, then up, one letter at a time', 'Append each letter to its row', 'Join the rows in order'],
      intro=lambda s: f'Write the text in a zigzag over {s.numRows} rows, then read row by row. The direct way simulates the writing.',
      steps=[step('row+=direction', plan=1, tone='move', title=lambda s: f'"{s.char}" goes to row {cell6(s, s.index)[0]}', say=put6)],
      outro=lambda s: f'Reading the rows gives "{s._result}". It works, but every letter was first copied into a row list and then joined.')
def pick6(s):
    """Positions already read, in order."""
    out, cyc = [], 2 * s.numRows - 2
    for row in range(s.numRows):
        for i in range(row, len(s.s), cyc):
            out.append(i); d = i + cyc - 2 * row
            if 0 < row < s.numRows - 1 and d < len(s.s): out.append(d)
    return out
def two6(s):
    k = len(s.answer or []) if s._phase != 'end' else len(s.s)
    order = pick6(s)[:k]
    now = order[-1] if order and s._phase != 'end' else None
    mark = {i: 'done' for i in order}
    if now is not None: mark[now] = 'active'
    return [array('s', list(s.s), ptr=[('read', now, 'active')], mark=mark),
            grid('Where each letter sits in the zigzag', zig6(s, len(s.s)), mark={cell6(s, i): 'active' if i == now else 'done' for i in order}, axis=False)]
def top6(s):
    i, row, c = s.index, s.row, s.cycle
    if row == 0: return f'Row 0 is touched once per cycle, so its positions are {c} apart. Start at position 0.' if i == 0 else f'Jump one whole cycle of {c}: position {i} is the next letter on top.'
    if row == s.numRows - 1: return 'The bottom row also has one letter per cycle. It needs no diagonal partner, and it completes the text.'
    if i == row: return f'Row {row} starts at position {row}. Its letters come from both the downward and the upward stroke.'
    return f'A full cycle after position {i - c} comes position {i}, again on the downward stroke.'
def diag6(s):
    d, i, c, row = s.diagonal, s.index, s.cycle, s.row
    if d - i == 4: return f'Row {row} also catches the way back up, {c} − 2 × {row} = {d - i} positions later. No grid is needed to find it.'
    return f'On row {row} the upward letter is closer, only {d - i} positions after the downward one.'
scene(6, 'fast', view=two6, start='for row',
      plan=['One cycle is 2 × rows − 2 letters', 'For each row, jump a cycle at a time', 'Middle rows also take the upward letter'],
      intro=lambda s: f'The zigzag repeats every {2 * s.numRows - 2} letters. So the positions in each row can be calculated, and the answer read off directly.',
      steps=[step('answer.append(s[index])', plan=1, tone='good', title=lambda s: f'Row {s.row}: take position {s.index}', say=top6),
             step('answer.append(s[diagonal])', plan=2, tone='info', title=lambda s: f'Row {s.row}: take position {s.diagonal}', say=diag6)],
      facts=lambda s: [('cycle length', s.cycle, 'alt'), ('answer so far', ''.join(s.answer) if s.answer and s._phase != 'end' else None, 'good')],
      outro=lambda s: f'"{s._result}" was read straight from the text. No row lists, only the answer itself.')
