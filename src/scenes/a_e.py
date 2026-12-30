"""Sheet A, Group E."""
from scene import *

# Every helper carries its lesson number: scene callbacks look names up when the frames are
# built, after the whole file has loaded.
chars = lambda text: ['␣' if c == ' ' else c for c in text or '']

# ---------------------------------------------------------------- 594 Longest Harmonious Subsequence
def view(s):
    i = s.index if s._phase == 'step' else None
    mark = {}
    if i is not None:
        mark = {j: 'info' if v == s.number else 'alt' for j, v in enumerate(s.nums) if v in (s.number, s.number + 1)}
    if s._phase == 'end': mark = {j: 'good' for j, v in enumerate(s.nums) if v in pair594(s)}
    return [array('nums', s.nums, ptr=[('base', i, 'active')], mark=mark)]
def pair594(s):
    a = max((v for v in s.nums if v + 1 in s.nums), key=lambda v: s.nums.count(v) + s.nums.count(v + 1))
    return (a, a + 1)
def say594b(s):
    x, lo, up = s.number, s.lower, s.upper
    if s.nums.index(x) < s.index:
        return f'Base {x} was already counted earlier. The whole array is scanned twice again and can only give the same result.'
    if not up:
        return f'There is no {x + 1} at all. A group of only {x}s has largest minus smallest equal to 0, so it does not count.'
    if lo + up > (s.best or 0):
        return f'Keeping every {x} and every {x + 1} gives a difference of exactly 1. That is {lo} + {up} = {lo + up} numbers.'
    return f'{x} with {x + 1} gives {lo + up}, which does not beat {s.best}.'
scene(594, 'brute', view=view, start='for index',
      plan=['Take a number as the smaller value', 'Count it and the value one above it', 'Keep the largest combined count'],
      intro='The largest and smallest must differ by exactly 1, so only two neighbouring values can appear. Order does not matter for counting, so try each number as the smaller value.',
      steps=[step('if upper', plan=lambda s: 2 if s.upper and s.lower + s.upper >= (s.best or 0) else 1,
                  tone=lambda s: 'bad' if not s.upper else 'good' if s.lower + s.upper > (s.best or 0) else 'info',
                  title=lambda s: f'Base {s.number}: pair it with {s.number + 1}',
                  calc=lambda s: f'{s.lower} of "{s.number}" + {s.upper} of "{s.number + 1}"' + (f' = {s.lower + s.upper}' if s.upper else ''),
                  say=say594b)],
      facts=lambda s: [('count of base', s.lower if s._phase == 'step' else None, 'info'), ('count of base + 1', s.upper if s._phase == 'step' else None, 'alt'),
                       ('best', max(s.best or 0, s.lower + s.upper if s._phase == 'step' and s.upper else 0), 'good')],
      outro=lambda s: f'The best is {s._result}. Each of the {len(s.nums)} positions rescanned the whole array, even for values already counted.')

def view(s):
    num = s.number if s._phase == 'step' else None
    counting = s._phase == 'step' and s.best is None
    mark, mm = {}, {}
    if counting:
        mark = {**{j: 'done' for j in range(s.index)}, s.index: 'active'}
        mm = {num: 'active'}
    elif num is not None:
        mark = {j: 'info' if v == num else 'alt' for j, v in enumerate(s.nums) if v in (num, num + 1)}
        mm = {num: 'info', **({num + 1: 'alt'} if num + 1 in s.counts else {})}
    if s._phase == 'end':
        a, b = pair594(s)
        mark = {j: 'good' for j, v in enumerate(s.nums) if v in (a, b)}; mm = {a: 'good', b: 'good'}
    return [array('nums', s.nums, ptr=[('now', s.index if counting else None, 'active')], mark=mark),
            mapping('How often each value appears', s.counts, mark=mm)]
def count594(s):
    x, c = s.number, s.counts[s.number]
    if s.index == 0: return 'One pass records how often each value appears. After that the array never has to be searched again.'
    if c == 1: return f'First {x} seen, so it gets its own entry.'
    return f'{x} has now appeared {c} times.'
def pair_say594(s):
    x = s.number
    if x + 1 not in s.counts: return f'There is no entry for {x + 1}, found with one lookup. {x} cannot be the smaller value of a pair.'
    t = s.counts[x] + s.counts[x + 1]
    if t > (s._prev.best or 0): return f'Both {x} and {x + 1} exist. Their stored counts add to {t}, the best so far.'
    return f'{x} and {x + 1} give {t}, which does not beat {s.best}.'
scene(594, 'fast', view=view, start='for index',
      plan=['Count every value once', 'For each value, look up the one above it', 'Keep the largest combined count'],
      intro='A valid group is all copies of some value x plus all copies of x + 1. So only the counts matter, and a hash map can hold them.',
      steps=[step('counts[number] = counts.get', plan=0, tone='info', title=lambda s: f'Count the {s.number}', say=count594),
             step('if number + 1 in counts', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'info' if s._branch else 'bad', where=lambda s: not s._branch,
                  title=lambda s: f'Value {s.number}: no {s.number + 1}', say=pair_say594),
             step('best = max', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Value {s.number} with {s.number + 1}',
                  calc=lambda s: f'{s.counts[s.number]} + {s.counts[s.number + 1]} = {s.counts[s.number] + s.counts[s.number + 1]}', say=pair_say594)],
      facts=lambda s: [('best', s.best, 'good')],
      outro=lambda s: f'{s._result}. One pass to count and one pass over the distinct values replaced all the rescanning.')

# ---------------------------------------------------------------- 58 Length of Last Word
example(58, {'s': '  go far home '}, 4)
def spans58(text):
    out, i = [], 0
    while i < len(text):
        if text[i] == ' ': i += 1; continue
        j = i
        while j < len(text) and text[j] != ' ': j += 1
        out.append((i, j - 1)); i = j
    return out
def view(s):
    sp = spans58(s.s); n = len(sp)
    k = s._sub if s._phase == 'step' else (None if s._phase == 'start' else n)
    shown = 0 if k is None else min(k + 1, n)
    win = None
    if k is not None:
        a, b = sp[min(k, n - 1)]; win = (a, b, 'good' if k >= n else 'active')
    return [array('s (␣ is a space)', chars(s.s), window=win),
            chips('Words cut out', [s.s[a:b + 1] for a, b in sp[:shown]], mark={n - 1: 'good'} if k == n else {shown - 1: 'active'} if shown else {})]
def word58(s):
    sp, k = spans58(s.s), s._sub
    a, b = sp[k]; w = s.s[a:b + 1]
    if k == 0: return f'Splitting drops the {a} leading spaces and copies "{w}" out as the first word.'
    if k == len(sp) - 1: return f'"{w}" is copied too. The trailing space adds no empty word.'
    return f'"{w}" is copied as well, although it will never be looked at again.'
scene(58, 'brute', view=view,
      plan=['Split the text into words', 'Take the last word', 'Return its length'],
      intro='The simplest idea: cut the text into words, then measure the final one. Splitting throws away all the spaces.',
      steps=[step('words = s.split', before=True, expand=lambda s: range(len(spans58(s.s)) + 1), plan=lambda s: 1 if s._sub == len(spans58(s.s)) else 0,
                  tone=lambda s: 'good' if s._sub == len(spans58(s.s)) else 'info',
                  title=lambda s: 'Take the last word' if s._sub == len(spans58(s.s)) else f'Cut out word {s._sub + 1}',
                  say=lambda s: f'Only this word matters. It has 4 letters; the other {len(spans58(s.s)) - 1} words were built for nothing.' if s._sub == len(spans58(s.s)) else word58(s))],
      facts=lambda s: [('words stored', 0 if s._phase == 'start' else min((s._sub if s._sub is not None else 9) + 1, len(spans58(s.s))), 'info')],
      outro='The answer is right, but every word was copied into new storage just to read the last one.')

def view(s):
    n = len(s.s); i = s.index if s.index is not None and s._phase != 'start' else n - 1
    if s._phase == 'start': i = n - 1
    end = s._phase == 'end'
    a, b = spans58(s.s)[-1]
    counted = s.length or 0
    mark = {j: 'dim' for j in range(b + 1, n) if j > i}
    mark.update({j: 'good' for j in range(b - counted + 1, b + 1)})
    return [array('s (␣ is a space)', chars(s.s), ends=True, ptr=[('i', None if end else i, 'active')], mark=mark)]
scene(58, 'fast', view=view, start='while index >= 0 and s[index] == " "',
      plan=['Start at the last character', 'Step left over trailing spaces', 'Count letters until the next space'],
      intro='The last word is at the end, so read from the end. Nothing before that word ever needs to be touched.',
      steps=[step('index -= 1', plan=1, tone='move', where=lambda s: s.length is None, title='Skip a trailing space',
                  say=lambda s: 'This space sits after the last word, so it adds nothing to its length. Step left.'),
             step('length += 1', plan=2, tone='good', title=lambda s: f'Count "{s.s[s.index]}": length {s.length}',
                  say=lambda s: f'The first character that is not a space is "{s.s[s.index]}". The last word ends here, so counting starts.' if s.length == 1 else
                      f'"{s.s[s.index]}" is still not a space, so it belongs to the same word.' if s.length < 4 else
                      f'"{s.s[s.index]}" is the fourth letter of the word, read right to left.'),
             step('return length', before=True, plan=2, tone='info', title='A space: the word is complete',
                  calc=lambda s: f'length = {s.length}',
                  say=lambda s: f'Position {s.index} holds a space, so the word has ended. The {s.index} characters to the left are never read.')],
      facts=lambda s: [('length', s.length or 0, 'good')],
      outro=lambda s: f'{s._result}. One backward walk, with no words built.')

# ---------------------------------------------------------------- 344 Reverse String
def view(s):
    orig = s._init.s; n = len(orig)
    copy, now, src, dst = [''] * n, list(orig), None, None
    if s._phase == 'step':
        phase, k = s._sub
        if phase == 0: copy = orig[::-1][:k + 1] + [''] * (n - k - 1); src = n - 1 - k; dst = k
        else: copy = orig[::-1]; now = orig[::-1][:k + 1] + orig[k + 1:]; src = dst = k
    elif s._phase == 'end': copy = orig[::-1]; now = list(s.s)
    step_ = s._sub[0] if s._phase == 'step' else None
    a = {} if src is None else {src: 'active'} if step_ == 0 else {**{j: 'done' for j in range(src)}, src: 'good'}
    b = {} if dst is None else {dst: 'good' if step_ == 0 else 'active'}
    return [array('s (the list to reverse)', now, mark=a), array('Extra copy', copy, mark=b)]
def say344b(s):
    n = len(s._init.s); phase, k = s._sub; c = s._init.s[n - 1 - k]
    if phase == 0:
        if k == 0: return f'Read the original backwards. Its last character "{c}" becomes the first one in the copy.'
        if k == n - 1: return f'"{c}" completes the copy. It holds the answer, but the problem wants the original list changed.'
        return f'"{c}" from position {n - 1 - k} goes to copy position {k}.'
    if k == 0: return f'Now write the copy back over the list. Position 0 gets "{c}".'
    if k == n - 1: return f'The last write puts "{c}" at position {k}. Every character has been moved twice.'
    return f'Position {k} of the list is overwritten with "{c}".'
scene(344, 'brute', view=view,
      plan=['Build a reversed copy', 'Write the copy back into the list'],
      intro='Reading the list from back to front gives the reversed order. The easy way stores that in a second list first.',
      steps=[step('reversed_copy = s', before=True, expand=lambda s: [(0, k) for k in range(len(s.s))], plan=0, tone='info',
                  title=lambda s: f'Copy "{s._init.s[len(s.s) - 1 - s._sub[1]]}" into slot {s._sub[1]}', say=say344b),
             step('s[:] = reversed_copy', expand=lambda s: [(1, k) for k in range(len(s.s))], plan=1, tone='move',
                  title=lambda s: f'Write back position {s._sub[1]}', say=say344b)],
      facts=lambda s: [('extra cells', len(s._init.s), 'bad')],
      outro=lambda s: f'Reversed, at the cost of {len(s._init.s)} extra cells. Each character has a fixed mirror position, so no copy is really needed.')

def view(s):
    n = len(s.s); l, r = s.left, s.right
    if s._phase == 'start': l, r = 0, n - 1
    end = s._phase == 'end'
    mark = {}
    if end: mark = {j: 'done' for j in range(n)}
    elif s.left is not None:
        mark = {j: 'done' for j in range(n) if j < l or j > r}
        if s._phase == 'step' and s._sub is None and s._branch is None and swapped344(s): mark.update({l: 'good', r: 'good'})
    return [array('s', s.s, ptr=[('L', None if end else l, 'info'), ('R', None if end else r, 'active')], mark=mark)]
swapped344 = lambda s: s.s[s.left] == s._init.s[s.right]
def swap344(s):
    l, r = s.left, s.right; a, b = s.s[l], s.s[r]
    if l == 0: return f'The first and last places must trade. "{a}" goes to the front and "{b}" to the back, in one swap.'
    if r - l == 2: return f'"{a}" and "{b}" trade places. Only the middle character is left between them.'
    return f'"{a}" and "{b}" are both {l} in from their ends, so each belongs where the other stood.'
scene(344, 'fast', view=view, start='while left < right',
      plan=['Point at both ends', 'Swap the two characters', 'Move both pointers inward'],
      intro='In a reversed list, the first and last characters trade places, then the second and second to last. Two pointers can do those trades inside the list.',
      steps=[step('s[left], s[right] =', plan=1, tone='good', title=lambda s: f'Swap positions {s.left} and {s.right}',
                  calc=lambda s: f'"{s.s[s.right]}" ↔ "{s.s[s.left]}"', say=swap344),
             step('right -= 1', plan=2, tone='move', title='Both pointers step inward',
                  say=lambda s: f'Positions {s.left - 1} and {s.right + 1} are final. ' + (f'The pointers meet at "{s.s[s.left]}", which is its own mirror, so stop.' if s.left >= s.right else f'Positions {s.left} to {s.right} are still in the old order.'))],
      facts=lambda s: [('swaps done', sum(a != b for a, b in zip(s.s, s._init.s)) // 2, 'info'), ('extra cells', 0, 'good')],
      outro=lambda s: f'{len(s.s) // 2} swaps reversed {len(s.s)} characters in place, with no second list.')

# ---------------------------------------------------------------- 345 Reverse Vowels of a String
example(345, {'s': 'education'}, 'odicatuen')
V345 = 'aeiouAEIOU'
where345 = lambda text: [i for i, c in enumerate(text) if c in V345]
def view(s):
    text = s.s; pos = where345(text)
    out, bag, mark, at = list(text), [], {}, None
    if s._phase == 'step' and s._sub is not None:
        at = pos[s._sub]; bag = [text[i] for i in pos[:s._sub + 1]]; mark = {at: 'info'}
    elif s._phase == 'step':
        at = s.index; out = s.chars; bag = s.collected
        mark = {i: 'done' for i in pos if i < at}; mark[at] = 'good' if at in pos else 'active'
    elif s._phase == 'end': out = list(s._result); mark = {i: 'good' for i in pos}
    return [array('Characters', out, ptr=[('now', at, 'active')], mark=mark),
            stack('Saved vowels (top is taken first)', bag, side=False, mark={len(bag) - 1: 'info'} if bag else {})]
def save345(s):
    pos = where345(s.s); k = s._sub; c = s.s[pos[k]]
    if k == 0: return f'First collect every vowel in order. "{c}" goes in at the bottom.'
    if k == len(pos) - 1: return f'"{c}" is the last vowel, so it sits on top and will be handed out first.'
    return f'"{c}" at position {pos[k]} is saved on top of the earlier ones.'
def put345(s):
    pos = where345(s.s); c = s.chars[s.index]; n = pos.index(s.index)
    if n == 0: return f'The first vowel position receives the last vowel, "{c}". Taking from the top reverses the order.'
    if 2 * n == len(pos) - 1: return f'Position {s.index} takes "{c}", the same letter it had. This is the middle vowel.'
    if n == len(pos) - 1: return f'The last vowel position gets "{c}", the very first vowel saved.'
    return f'Position {s.index} held "{s.s[s.index]}" and now takes "{c}" from the top.'
def stay345(s):
    c, i, held = s.char, s.index, len(s.collected)
    if not held: return f'"{c}" at position {i} is a consonant, and every saved vowel has already been placed.'
    return f'Position {i} holds "{c}", not a vowel. It keeps its place while the {held} saved ' + ('vowel waits.' if held == 1 else 'vowels wait.')
scene(345, 'brute', view=view,
      plan=['Collect all vowels in order', 'Walk left to right, placing the last saved vowel first'],
      intro='Only vowels move; every other letter stays put. So pull the vowels out, then put them back in the opposite order.',
      steps=[step('collected =', before=True, expand=lambda s: range(len(where345(s.s))), plan=0, tone='info',
                  title=lambda s: f'Save vowel "{s.s[where345(s.s)[s._sub]]}"', say=save345),
             step('chars[index] = collected.pop', plan=1, tone='move', title=lambda s: f'Place "{s.chars[s.index]}" at position {s.index}', say=put345),
             step('if char in vowels', plan=1, tone='info', where=lambda s: not s._branch, title=lambda s: f'"{s.char}" stays', say=stay345)],
      facts=lambda s: [('vowels held', len(s.collected) if s.collected is not None and s._sub is None else (s._sub + 1 if s._sub is not None else 0), 'info')],
      outro=lambda s: f'"{s._result}". It works, but it needs a separate store for the vowels and two passes over the text.')

def view(s):
    text = list(s.chars) if s.chars is not None else list(s.s)
    n = len(text); l, r = s.left, s.right
    if s._phase == 'start': l, r = 0, n - 1
    end = s._phase == 'end'
    mark = {}
    if end: mark = {i: 'good' for i in where345(s.s)}
    elif s._phase == 'step':
        mark = {i: 'done' for i in range(n) if i < l or i > r}
    return [array('Characters', text, ptr=[('L', None if end else l, 'info'), ('R', None if end else r, 'active')], mark=mark)]
def swapsay345(s):
    a, b = s.chars[s.left], s.chars[s.right]
    if s._prev.chars and s.left == 0: return f'Both pointers are on vowels. The outermost vowels trade places: "{a}" comes to the front, "{b}" goes to the back.'
    return f'"{b}" and "{a}" are the next vowel from each side, so they trade places.'
def skipl345(s):
    c = s.chars[s.left - 1]
    return f'"{c}" is not a vowel, so it must stay where it is. L moves on to look for one.'
def skipr345(s):
    c = s.chars[s.right + 1]
    if s.right == len(s.chars) - 2: return f'"{c}" is a consonant and never moves. R steps left until it finds a vowel to pair with L.'
    if s.left >= s.right: return f'"{c}" is not a vowel. R now meets L, so no pair of vowels is left to swap.'
    return f'"{c}" is not a vowel, so R passes over it.'
scene(345, 'fast', view=view, start='while left < right',
      plan=['Move L right until it is on a vowel', 'Move R left until it is on a vowel', 'Swap them and step both inward'],
      intro='Reversing the vowels means the first trades with the last, the second with the second to last. Two pointers can find those pairs directly.',
      steps=[step('left += 1', plan=0, tone='move', where=lambda s: s.chars[s.left - 1] not in V345, title=lambda s: f'L skips "{s.chars[s.left - 1]}"', say=skipl345),
             step('right -= 1', plan=1, tone='move', where=lambda s: s.chars[s.right + 1] not in V345, title=lambda s: f'R skips "{s.chars[s.right + 1]}"', say=skipr345),
             step('chars[left], chars[right] =', plan=2, tone='good', title=lambda s: f'Swap "{s.chars[s.right]}" and "{s.chars[s.left]}"',
                  calc=lambda s: f'positions {s.left} and {s.right}', say=swapsay345)],
      facts=lambda s: [],
      outro=lambda s: f'"{s._result}". Each position was visited by one pointer only, and no vowels were stored separately.')

# ---------------------------------------------------------------- 557 Reverse Words in a String III
example(557, {'s': 'I code up'}, 'I edoc pu')
def view(s):
    i = s.index if s._phase == 'step' and s.word is not None else None
    win = None
    if i is not None:
        a, b = spans58(s.s)[i]; win = (a, b, 'active')
    out = [] if s._phase == 'start' else list(s.answer or [])
    return [array('s (␣ is a space)', chars(s.s), window=win),
            chips('Words after splitting', s.words if s._phase != 'start' else [], mark={i: 'active'} if i is not None else {}),
            chips('Reversed words so far', out, mark={len(out) - 1: 'good'} if s._phase == 'step' and i is not None else {})]
def rev557(s):
    w = s.word
    if len(w) == 1: return f'"{w}" has one letter, so it reads the same backwards. It still goes through the copy step.'
    if s.index == len(s.words) - 1: return f'"{w}" becomes "{w[::-1]}". All words are done and only need joining with spaces.'
    return f'Flip the letters inside "{w}" only, giving "{w[::-1]}". Its place among the words does not change.'
scene(557, 'brute', view=view,
      plan=['Split at the spaces', 'Reverse each word', 'Join the words with spaces'],
      intro='Word order stays; only the letters inside each word flip. So handle one word at a time.',
      steps=[step('words = s.split', plan=0, tone='info', title=lambda s: f'Split into {len(s.words)} words', say=lambda s: 'Splitting at each space makes a separate copy of every word.'),
             step('answer.append', plan=1, tone='good', title=lambda s: f'Reverse "{s.word}"', calc=lambda s: f'"{s.word}" → "{s.word[::-1]}"', say=rev557)],
      facts=lambda s: [],
      outro=lambda s: f'"{s._result}". It builds a list of words, a list of reversed words and then the joined text.')

def view(s):
    text = s.chars if s.chars is not None else list(s.s)
    win = None; ptr = []; mark = {}
    if s._phase == 'step':
        if s.index is not None:
            a = s.start if s.start is not None else 0
            scanning = s._branch is False
            win = (a, s.index if scanning else s.index - 1, 'info')
            if scanning: ptr = [('scan', s.index, 'active')]
        if s.left is not None and s._branch is None and s.index is not None and s.right is not None and s._sub == 'swap':
            ptr = [('L', s.left, 'info'), ('R', s.right, 'active')]; mark = {s.left: 'good', s.right: 'good'}
        mark.update({j: 'done' for j in range(s.start or 0)})
    if s._phase == 'end': mark = {j: 'done' for j in range(len(text))}
    return [array('One working array (␣ is a space)', chars(text), ends=True, window=win, ptr=ptr, mark=mark)]
def found557(s):
    a, b = s.left, s.right; w = ''.join(s.chars[a:b + 1])
    end = 'the end of the text' if s.index == len(s.chars) else f'a space at position {s.index}'
    if a == b: return f'Reaching {end} closes the word "{w}". With one letter, the two pointers already meet: nothing to swap.'
    return f'Reaching {end} closes the word "{w}", at positions {a} to {b}. Reverse just that stretch.'
def inner557(s):
    a, b = s.chars[s.left], s.chars[s.right]
    if s.right - s.left > 1 and s.left == s.start: return f'Swap the outer letters of this word: "{a}" moves to the front and "{b}" to the back.'
    if s.left > s.start: return f'The inner pair trades too. This word now reads "{"".join(s.chars[s.start:s.index])}".'
    return f'Two letters need a single swap, giving "{"".join(s.chars[s.start:s.index])}".'
def scan557(s):
    i, a = s.index, s.start; c = s.chars[i]
    if i == a: return f'"{c}" at position {i} is not a space, so a word begins here. Keep reading to find where it ends.'
    return f'Position {i} holds "{c}", not a space: the word from position {a} is at least {i - a + 1} letters long.'
scene(557, 'fast', view=view, start='for index',
      plan=['Scan for the end of a word', 'Swap its letters from both ends inward', 'Begin the next word after the space'],
      intro='Put the text in one array of characters. Each word is a stretch of it, and any stretch can be reversed in place with two pointers.',
      steps=[step('if index == len(chars)', plan=0, tone='info', where=lambda s: not s._branch, title=lambda s: f'Read "{s.chars[s.index]}" at position {s.index}', say=scan557),
             step('left, right = start, index - 1', plan=0, tone='info', title=lambda s: f'Word found: "{"".join(s.chars[s.left:s.right + 1])}"', say=found557),
             step('chars[left], chars[right] =', plan=1, tone='move', expand=lambda s: ['swap'],
                  title=lambda s: f'Swap positions {s.left} and {s.right}', say=inner557)],
      facts=lambda s: [('word starts at', s.start if s._phase == 'step' else None, 'info')],
      outro=lambda s: f'"{s._result}". One array was edited in place; no separate words were created.')

# ---------------------------------------------------------------- 696 Count Binary Substrings
example(696, {'s': '0001101'}, 4)
def view(s):
    text = s.s; n = len(text); ptr, mark = [], {}
    win = None
    if s._phase == 'step':
        matched = s.right - s.middle == s.length
        mark = {**{j: 'info' for j in range(s.left, s.middle)}, **{j: 'alt' for j in range(s.middle, s.right)}}
        if s.right > s.middle: win = (s.left, s.right - 1, 'good' if matched else 'bad')
        else: win = (s.left, s.middle - 1, 'bad')
        ptr = [('start', s.left, 'active')]
    return [array('s', list(text), ptr=ptr, window=win, mark=mark)]
def say696b(s):
    c = s.s[s.left]; other = '1' if c == '0' else '0'
    need, got = s.length, s.right - s.middle
    lead = f'The run of "{c}" from here has length {need}'
    if got == need: return f'{lead}, and just as many "{other}" characters follow, so "{s.s[s.left:s.right]}" counts. Only one substring can start here.'
    if s.right == len(s.s): return f'{lead}, so it needs as many "{other}" characters next. ' + ('The text ends first.' if got == 0 else f'The text ends after {got}.')
    return f'{lead}, so it needs as many "{other}" characters next. Only {got} comes before "{c}" returns, so nothing starts here.'
scene(696, 'brute', view=view, start='for left',
      plan=['Start at each position', 'Measure the run of equal characters', 'Ask for just as many of the other one'],
      intro='A valid substring is a block of one digit followed by an equally long block of the other. So from a given start, its length is forced.',
      steps=[step('if right - middle == length', plan=2, tone=lambda s: 'good' if s.right - s.middle == s.length else 'bad',
                  title=lambda s: f'From position {s.left}: ' + ('found one' if s.right - s.middle == s.length else 'none'),
                  calc=lambda s: f'need {s.length}, found {s.right - s.middle}', say=say696b)],
      routine={'while middle < len(s)': 'reads letters to measure one run; the step states the measured length',
               'while right < len(s)': 'reads letters of the other digit; the step states how many were found and why it stopped'},
      facts=lambda s: [('total', (s.total + int(s.right - s.middle == s.length)) if s._phase == 'step' else (s._result or 0), 'good')],
      outro=lambda s: f'{s._result} substrings. Neighbouring starts measured the same runs again and again.')

def runs696(text):
    out, i = [], 0
    while i < len(text):
        j = i
        while j < len(text) and text[j] == text[i]: j += 1
        out.append((i, j - 1)); i = j
    return out
def view(s):
    text = s.s
    mark, win, ptr = {}, None, []
    if s._phase == 'step':
        i = s.index
        # At a digit change the two runs being counted are the ones that just ended.
        r = runs696(text[:i] if s._ret is None and text[i] != text[i - 1] else text[:i + 1])
        if s._ret is not None: r = runs696(text); i = None
        a, b = r[-1]; win = (a, b, 'active')
        if len(r) > 1: mark = {j: 'info' for j in range(r[-2][0], r[-2][1] + 1)}
        ptr = [('now', i, 'active')]
    return [array('s (orange band: current run, blue: previous run)', list(text), ptr=ptr, window=win, mark=mark)]
def grow696(s):
    c, i = s.s[s.index], s.index
    if i == 1: return f'Same digit again, so the current run of {c}s grows. Nothing can be counted until the digit changes.'
    if s.previous == 0: return f'The first run is now {s.current} long.'
    return f'Another {c}: the current run of {c}s is {s.current} long, next to {s.previous} before it.'
def turn696(s):
    i = s.index; runs = runs696(s.s[:i])
    cur = runs[-1][1] - runs[-1][0] + 1
    if len(runs) == 1: return f'The first run has ended, but nothing comes before it, so it adds 0. It will be the previous run, {cur} long.'
    before = runs[-2][1] - runs[-2][0] + 1
    return f'Runs of {before} and {cur} meet. They form one substring for each length up to the shorter one: {min(before, cur)} more.'
scene(696, 'fast', view=view, start='for index',
      plan=['Measure the run being read', 'When the digit changes, add the smaller run', 'The current run becomes the previous one'],
      intro='Every valid substring straddles one boundary between a run of 0s and a run of 1s. Two runs of lengths a and b give as many as the smaller of a and b.',
      steps=[step('current += 1', plan=0, tone='info', title=lambda s: f'The run grows to {s.current}', say=grow696),
             step('total += min', plan=1, tone=lambda s: 'good' if min(s.previous, s.current) else 'info', title=lambda s: f'Digit changes at position {s.index}',
                  calc=lambda s: f'add min({s.previous}, {s.current}) = {min(s.previous, s.current)}', say=turn696),
             step('return total + min', plan=1, tone='good', title='Count the last boundary too',
                  calc=lambda s: f'{s.total} + min({s.previous}, {s.current}) = {s._ret}',
                  say=lambda s: f'The text ends without another change, so the final pair of runs, {s.previous} and {s.current} long, is added here.')],
      facts=lambda s: [('previous run', s.previous if s._phase == 'step' else None, 'info'), ('current run', s.current if s._phase == 'step' else None, 'active'),
                       ('total', s.total if s._phase != 'end' else None, 'good')],
      outro=lambda s: f'{s._result} substrings from a single pass, keeping just two run lengths.')

# ---------------------------------------------------------------- 459 Repeated Substring Pattern
example(459, {'s': 'abaaabaa'}, True)
def built459(s): return s.s[:s.length] * (len(s.s) // s.length)
def view(s):
    text = s.s; n = len(text)
    built, mark, bmark = [''] * n, {}, {}
    if s._phase == 'step':
        mark = {j: 'info' for j in range(s.length)}
        if n % s.length == 0:
            built = list(built459(s))
            bmark = {j: 'info' for j in range(s.length)}
            if s._sub == 'check':
                bmark = {j: 'good' if built[j] == text[j] else 'bad' for j in range(n)}
    elif s._phase == 'end':
        k = next(k for k in range(1, n) if n % k == 0 and text[:k] * (n // k) == text)
        built = list(text); mark = {j: 'good' for j in range(k)}; bmark = {j: 'good' for j in range(n)}
    return [array('s (the block being tried is blue)', list(text), mark=mark), array('The block, repeated', built, mark=bmark)]
def make459(s):
    k, n = s.length, len(s.s)
    return f'A block of {k} fits {n // k} times into {n} characters. Repeat "{s.s[:k]}" and compare the result with the text.'
def test459(s):
    built = built459(s); wrong = [j for j in range(len(s.s)) if built[j] != s.s[j]]
    if wrong: return f'The first difference is at position {wrong[0]}: "{built[wrong[0]]}" was built but the text has "{s.s[wrong[0]]}". This block length fails.'
    return f'All {len(s.s)} positions agree, so the text really is "{s.s[:s.length]}" repeated.'
scene(459, 'brute', view=view, start='for length',
      plan=['Pick a block length that divides the total', 'Repeat the first block to full length', 'Equal to the text? Then yes'],
      intro='If the text is a block repeated, that block is its own beginning. So try each possible beginning, up to half the length.',
      steps=[step('if len(s) % length == 0', plan=0, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Length {s.length} is impossible',
                  calc=lambda s: f'{len(s.s)} ÷ {s.length} leaves {len(s.s) % s.length}',
                  say=lambda s: f'Whole copies of length {s.length} can never add up to {len(s.s)} characters, so nothing is built.'),
             step('candidate = s[:length]', plan=1, tone='info', expand=lambda s: ['build'],
                  title=lambda s: f'Try the block "{s.s[:s.length]}"', say=make459),
             step('if candidate == s', before=True, plan=2, expand=lambda s: ['check'],
                  tone=lambda s: 'good' if built459(s) == s.s else 'bad',
                  title=lambda s: 'It matches' if built459(s) == s.s else 'It does not match', say=test459)],
      facts=lambda s: [('block length', s.length if s._phase == 'step' else None, 'info'), ('text length', len(s.s))],
      outro=lambda s: f'Yes. Each length that divides the total needed its own full copy of the text to compare.')

def view(s):
    text = s.s; n = len(text)
    inner = (text + text)[1:-1]
    show, mark, win, smark = [], {}, None, {}
    if s._phase != 'start':
        full = text + text
        show = list(full)
        if s._sub == 'double': mark = {j: 'info' if j < n else 'alt' for j in range(2 * n)}
        else: mark = {0: 'dim', 2 * n - 1: 'dim'}
        k = s._sub if isinstance(s._sub, int) else (hit459(text) if s._phase == 'end' else None)
        if k is not None:
            ok = inner[k:k + n] == text
            win = (k + 1, k + n, 'good' if ok else 'bad')
            smark = {j: 'good' if inner[k + j] == text[j] else 'bad' for j in range(n)}
    at = [('window', win[0], 'active')] if win else []
    return [array('s', list(text), mark=smark), array('s written twice', show, window=win, mark=mark, ptr=at)]
def hit459(text): return (text + text)[1:-1].find(text)
def slide459(s):
    n = len(s.s); k = s._sub; inner = (s.s + s.s)[1:-1]
    part = inner[k:k + n]
    if part == s.s: return f'Here "{part}" is exactly the text, starting {k + 1} characters into the doubled string. So the text repeats every {k + 1} characters.'
    j = next(j for j in range(n) if part[j] != s.s[j])
    return f'The window "{part}" differs from the text at its position {j}. Slide one place right.'
scene(459, 'fast', view=view,
      plan=['Write the text twice', 'Cut off the first and last character', 'Is the text still inside?'],
      intro='A repeating text looks the same after shifting it by one block. Writing it twice puts every possible shift side by side.',
      steps=[step('doubled = s + s', plan=0, tone='info', expand=lambda s: ['double'], title='Write the text twice',
                  say='Every rotation of the text now appears as a stretch of this longer string. The blue half and the purple half are the two copies.'),
             step('interior = doubled', plan=1, tone='move', title='Trim both ends',
                  say=lambda s: 'The two original copies are a match by default. Removing one character at each end breaks both, so only real shifts remain.'),
             step('return s in interior', before=True, plan=2, expand=lambda s: range(hit459(s.s) + 1),
                  tone=lambda s: 'good' if s._sub == hit459(s.s) else 'bad',
                  title=lambda s: f'Shift by {s._sub + 1}: ' + ('it matches' if s._sub == hit459(s.s) else 'no match'), say=slide459)],
      facts=lambda s: [('shift', s._sub + 1 if isinstance(s._sub, int) else None, 'info')],
      outro=lambda s: 'Yes. A single substring search replaces building a new candidate for every block length.')

# ---------------------------------------------------------------- 13 Roman to Integer
VAL13 = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
TABLE13 = lambda: mapping('Symbol values', {k: VAL13[k] for k in 'IVXLCDM'})
def view(s):
    text = s.s; mark, ptr = {}, []
    if s._phase == 'step':
        if s.index is None:
            if s.pair in s._prev.s:
                i = text.find(s.expanded); mark = {j: 'alt' for j in range(i, i + len(s.expanded))}
        else:
            i = s.index; mark = {**{j: 'done' for j in range(i)}, i: 'active'}
    elif s._phase == 'end': mark = {j: 'done' for j in range(len(text))}
    cur = s.char if s._phase == 'step' and s.index is not None else None
    rules = ['IV', 'IX', 'XL', 'XC', 'CD', 'CM']
    rmark = {}
    if s._phase == 'step' and s.index is None:
        k = rules.index(s.pair); rmark = {**{j: 'done' for j in range(k)}, k: 'active'}
    elif s._phase != 'start': rmark = {j: 'done' for j in range(len(rules))}
    return [array('Numeral', list(text), mark=mark), chips('Rewrite rules, applied in this order', rules, mark=rmark),
            mapping('Symbol values', {k: VAL13[k] for k in 'IVXLCDM'}, mark={cur: 'active'} if cur else {})]
def expand13(s):
    small, big = s.pair[0], s.pair[1]
    return f'"{s.pair}" means {VAL13[big]} − {VAL13[small]} = {VAL13[big] - VAL13[small]}. Spell it with plain additions instead: "{s.expanded}".'
def run13(s):
    i = s.index; c = s.char; v = VAL13[c]; k = count13(s); n = k
    while i + n - k + 1 < len(s.s) and s.s[i + n - k + 1] == c: n += 1
    if i == 0: return f'Now every symbol only adds. The first "{c}" is worth {v}.'
    if i == len(s.s) - 1: return f'This is the last symbol. Adding its {v} finishes the sum.'
    if n == 1: return f'A single "{c}" adds {v} to the running total.'
    return f'Copy {k} of {n} in a row of "{c}": together they have added {k * v} so far.'
def count13(s):
    i = s.index; k = 1
    while i - k >= 0 and s.s[i - k] == s.s[i]: k += 1
    return k
found13 = lambda s: s.pair in s._prev.s
def rule13(s):
    if found13(s): return expand13(s)
    small, big = s.pair[0], s.pair[1]
    return f'The text has no "{small}" directly before "{big}", so the rule for "{s.pair}" changes nothing.'
scene(13, 'brute', view=view,
      plan=['Rewrite each subtracting pair', 'Now every symbol just adds', 'Sum all the symbol values'],
      intro='Adding symbol values would be easy, except for pairs like "IV" that subtract. One way round: first rewrite those pairs so that nothing subtracts.',
      steps=[step('s = s.replace', plan=0, tone=lambda s: 'move' if found13(s) else 'info',
                  title=lambda s: f'Rewrite "{s.pair}"' if found13(s) else f'No "{s.pair}" here', calc=lambda s: f'"{s.pair}" → "{s.expanded}"' if found13(s) else None, say=rule13),
             step('total += values[char]', plan=2, tone='info', title=lambda s: f'Add the "{s.char}" at position {s.index}',
                  calc=lambda s: f'{s.total - VAL13[s.char]} + {VAL13[s.char]} = {s.total}', say=run13)],
      facts=lambda s: [('length now', len(s.s), 'info'), ('total', s.total, 'good')],
      outro=lambda s: f'{s._result}. The rewriting made the text longer, only to avoid one comparison per symbol.')

def view(s):
    text = s.s; i = s.index if s._phase == 'step' else None
    mark = {}
    if i is not None:
        mark = {j: 'done' for j in range(i)}
        mark[i] = 'bad' if minus13(s) else 'good'
        if i + 1 < len(text): mark[i + 1] = 'info'
    if s._phase == 'end': mark = {j: 'done' for j in range(len(text))}
    return [array('Numeral', list(text), ptr=[('now', i, 'active'), ('next', i + 1 if i is not None and i + 1 < len(text) else None, 'info')], mark=mark),
            mapping('Symbol values', {k: VAL13[k] for k in 'IVXLCDM'}, mark={s.char: 'active'} if i is not None else {})]
minus13 = lambda s: s.index + 1 < len(s.s) and VAL13[s.s[s.index]] < VAL13[s.s[s.index + 1]]
def sign13(s):
    c, v = s.char, s.value
    if s.index + 1 == len(s.s): return f'Nothing follows "{c}", so it can only add {v}.'
    n = s.s[s.index + 1]
    if minus13(s): return f'The next symbol "{n}" ({VAL13[n]}) is larger than "{c}" ({v}). That order means this {v} is taken away.'
    if s.index == 0: return f'"{c}" is not smaller than the next symbol "{n}", so it simply adds {v}.'
    return f'"{c}" ({v}) is at least as big as the "{n}" after it, so add it.'
scene(13, 'fast', view=view, start='for index',
      plan=['Read one symbol and peek at the next', 'Smaller than the next: subtract it', 'Otherwise add it'],
      intro='Numerals normally go from large to small and add up. A smaller symbol placed before a larger one is the signal to subtract.',
      steps=[step('total -= value', plan=1, tone='bad', title=lambda s: f'Subtract "{s.char}"', calc=lambda s: f'{s.total + s.value} − {s.value} = {fmt(s.total)}', say=sign13),
             step('total += value', plan=2, tone='good', title=lambda s: f'Add "{s.char}"', calc=lambda s: f'{fmt(s.total - s.value)} + {s.value} = {s.total}', say=sign13)],
      facts=lambda s: [('total', s.total, 'good')],
      outro=lambda s: f'{s._result}, in one pass over the original text with no rewriting.')

# ---------------------------------------------------------------- 409 Longest Palindrome
example(409, {'s': 'bcacdcd'}, 5)
def view(s):
    i = s.index if s._phase == 'step' and s.length is None else None
    c = None; mm = {}
    if i is not None: mm = {s.char: 'active'}
    elif s._phase == 'step' and s.count is not None and s._ret is None:
        c = list(s.counts)[pos409(s)]; mm = {c: 'info'}
    mm.update({k: 'done' for k in list(s.counts or {})[:pos409(s)]} if c else {})
    if s._sub == 'mid':
        odd = [k for k, n in s.counts.items() if n % 2]
        mm = {k: 'alt' for k in odd}; c = None
    mark = {i: 'active'} if i is not None else {j: 'info' for j, x in enumerate(s.s) if x == c}
    return [array('Letters available', list(s.s), ptr=[('now', i, 'active')], mark=mark),
            mapping('Letter counts', s.counts, mark=mm)]
def pos409(s):
    # Which count the summing loop is on, recovered from how much has been added so far.
    if s.length is None or s._ret is not None: return 0
    total = 0
    for k, (c, n) in enumerate(s.counts.items()):
        total += n // 2 * 2
        if total == s.length and n == s.count: return k
    return 0
def count409(s):
    c, n = s.char, s.counts[s.char]
    if s.index == 0: return 'The letters may be used in any order, so all that matters is how many of each there are.'
    if n == 1: return f'First "{c}" seen.'
    return f'"{c}" has now appeared {n} times.'
def pairs409(s):
    c = list(s.counts)[pos409(s)]; n = s.count
    if n < 2: return f'Only one "{c}". It cannot be mirrored, so it gives no pair here.'
    if n % 2: return f'{n} copies of "{c}": {n // 2 * 2} go in mirrored pairs and one is left over.'
    return f'All {n} copies of "{c}" split evenly between the two halves.'
def centre409(s):
    left = len(s.s) - s.length
    return f'{left} letters were left unpaired. A palindrome has exactly one middle spot, so one of them can still be used.'
scene(409, 'brute', view=view, start='for index',
      plan=['Count every letter', 'Use each count in mirrored pairs', 'One leftover may sit in the middle'],
      intro='A palindrome reads the same both ways, so letters come in mirrored pairs, plus at most one single letter in the middle.',
      steps=[step('counts[char] = counts.get', plan=0, tone='info', title=lambda s: f'Count "{s.char}"', say=count409),
             step('length += count', plan=1, tone=lambda s: 'good' if s.count > 1 else 'bad',
                  title=lambda s: f'"{list(s.counts)[pos409(s)]}" gives {s.count // 2 * 2}',
                  calc=lambda s: f'{s.length - s.count // 2 * 2} + {s.count // 2 * 2} = {s.length}', say=pairs409),
             step('return length + int', before=True, expand=lambda s: ['mid'], plan=2, tone='good', title='Place one leftover in the middle',
                  calc=lambda s: f'{s.length} + 1 = {s.length + 1}', say=centre409)],
      facts=lambda s: [('length so far', s._result if s._phase == 'end' else s.length, 'good')],
      outro=lambda s: f'{s._result}. It counts everything first and then walks the counts a second time.')

def view(s):
    i = s.index if s._phase == 'step' and s._ret is None else None
    wait = sorted(s.unmatched or [])
    hi = {k: 'info' for k, c in enumerate(wait) if c == s.char} if i is not None else {}
    if s._sub == 'mid': i, hi = None, {0: 'good'}
    return [array('Letters available', list(s.s), ptr=[('now', i, 'active')], mark={**{j: 'done' for j in range(i)}, i: 'active'} if i is not None else {}),
            chips('Waiting for a partner', wait, mark=hi)]
def wait409(s):
    c = s.char
    if s.index == 0: return f'No "{c}" is waiting, so this one waits for a second copy.'
    if s.s[:s.index].count(c): return f'The earlier "{c}" copies are already paired, so this one starts waiting again.'
    return f'"{c}" has no partner yet. It joins the waiting letters.'
def pair409(s):
    c = s.char
    if s.length == 2: return f'A "{c}" was waiting. Together they take one place on each side of the palindrome.'
    return f'This "{c}" completes a pair with the waiting one. The palindrome grows to {s.length} paired letters.'
scene(409, 'fast', view=view, start='for index',
      plan=['Read the next letter', 'Partner waiting? Count a pair', 'Otherwise let it wait', 'Any letter left over fills the middle'],
      intro='Counting is not even needed: just remember which letters are waiting for a partner, and count each pair as it completes.',
      steps=[step('length += 2', plan=1, tone='good', title=lambda s: f'Pair up "{s.char}"', calc=lambda s: f'{s.length - 2} + 2 = {s.length}', say=pair409),
             step('unmatched.add', plan=2, tone='info', title=lambda s: f'"{s.char}" waits', say=wait409),
             step('return length + int', before=True, expand=lambda s: ['mid'], plan=3, tone='good', title='One waiting letter goes in the middle',
                  calc=lambda s: f'{s.length} + 1 = {s.length + 1}',
                  say=lambda s: f'{len(s.unmatched)} letter is still waiting. It can sit in the centre, where it needs no partner.' if len(s.unmatched) == 1 else f'{len(s.unmatched)} letters are still waiting. Only one of them can take the single centre spot.')],
      facts=lambda s: [('paired letters', s.length, 'good')],
      outro=lambda s: f'{s._result}, found in a single pass.')

# ---------------------------------------------------------------- 454 4Sum II
example(454, {'nums1': [1, 2], 'nums2': [-2, -1], 'nums3': [-1, 2], 'nums4': [0, 1]}, 3)
def rows454(s): return [s.nums1, s.nums2, s.nums3, s.nums4]
def pick454(s, names, tone):
    return {(r, rows454(s)[r].index(s[n])): tone for r, n in enumerate(names) if n is not None}
def table454(s, mark):
    return grid('Pick one number from each row', rows454(s), mark=mark, rows_head=['A', 'B', 'C', 'D'], axis=False)
def view(s):
    mark = {}
    if s._phase == 'step':
        ok = 'good' if s.a + s.b + s.c + s.d == 0 else 'bad'
        mark = pick454(s, ['a', 'b', 'c', 'd'], ok)
    return [table454(s, mark)]
def tried454(s):
    if s._phase == 'end': return 16
    if s._phase == 'start': return 0
    return 8 * s.nums1.index(s.a) + 4 * s.nums2.index(s.b) + 2 * s.nums3.index(s.c) + s.nums4.index(s.d) + 1
found454 = lambda s: s._result if s._phase == 'end' else (s.total or 0) + (1 if s._phase == 'step' and s.a + s.b + s.c + s.d == 0 else 0)
total454 = lambda s: s.a + s.b + s.c + s.d
def say454b(s):
    a, b, c, d = map(fmt, (s.a, s.b, s.c, s.d)); v = fmt(total454(s))
    if total454(s) == 0: return f'These four cancel out exactly, so this is match number {found454(s)}.'
    if tried454(s) == 1: return 'Every choice of one number per row is a candidate: 2 × 2 × 2 × 2 = 16 of them. This first one misses.'
    if s.d != s.nums4[0]: return f'A, B and C stay {a}, {b}, {c}. With D now {d} the sum is {v}, not 0.'
    if s.c != s.nums3[0]: return f'D is used up, so C moves to {c} and D starts again: {a}, {b}, {c}, {d} give {v}.'
    if s.b != s.nums2[0]: return f'Every C and D was tried with A = {a}, so B moves to {b}. The sum is {v}.'
    return f'All 8 choices using the first A are done. A moves to {a} and the other rows restart, giving {v}.'
scene(454, 'brute', view=view, start='for a',
      plan=['Pick one number from each row', 'Add the four', 'Count it if the sum is 0'],
      intro='The direct way tries every combination of four numbers, one from each row, and counts those that add to 0.',
      steps=[step('if a + b + c + d == 0', plan=lambda s: 2 if total454(s) == 0 else 1, tone=lambda s: 'good' if total454(s) == 0 else 'bad',
                  title=lambda s: f'Combination {tried454(s)}: ' + ('a match' if total454(s) == 0 else 'no match'),
                  calc=lambda s: f'{fmt(s.a)} + ({fmt(s.b)}) + ({fmt(s.c)}) + {fmt(s.d)} = {fmt(total454(s))}', say=say454b)],
      facts=lambda s: [('combinations tried', tried454(s), 'info'), ('matches', found454(s), 'good')],
      outro=lambda s: f'{s._result} matches after all 16 combinations. With n numbers per row that is n × n × n × n sums.')

def view(s):
    mark, mm = {}, {}
    second = s.c is not None and s._phase == 'step'
    if s._phase == 'step':
        if second:
            mark = pick454(s, [None, None, 'c', 'd'], 'active'); mm = {s.needed: 'good' if s.counts.get(s.needed) else 'bad'}
        else:
            mark = pick454(s, ['a', 'b'], 'info'); mm = {s.pair_sum: 'info'}
    return [table454(s, mark), mapping('Sums from A + B → how many ways', s.counts, mark=mm)]
def store454(s):
    n = s.counts[s.pair_sum]
    if n > 1: return f'A different pair also gives {fmt(s.pair_sum)}. The count becomes {n}, so one lookup will later stand for both pairs.'
    if s.a == s.nums1[0] and s.b == s.nums2[0]: return 'Split the four rows into two halves. First record every sum the top two rows can make.'
    return f'{fmt(s.pair_sum)} is a new sum, so it is stored with 1 way to make it.'
def look454(s):
    k = s.counts.get(s.needed, 0)
    if k > 1: return f'{k} different pairs from the top rows make {fmt(s.needed)}, so this one choice of C and D completes {k} matches.'
    if k == 1: return f'One top pair makes {fmt(s.needed)}, which cancels {fmt(s.c + s.d)}. That is one match.'
    return f'No top pair sums to {fmt(s.needed)}, so this C and D cannot be completed.'
scene(454, 'fast', view=view, start='for a',
      plan=['Store every sum of A and B with its count', 'For each C and D, work out the missing sum', 'Add how many ways make it'],
      intro='A + B + C + D = 0 means A + B must equal −(C + D). So the two halves can be worked out separately and matched by lookup.',
      steps=[step('counts[pair_sum] = counts.get', plan=0, tone='info', title=lambda s: f'Store the sum {fmt(s.pair_sum)}',
                  calc=lambda s: f'{fmt(s.a)} + ({fmt(s.b)}) = {fmt(s.pair_sum)}', say=store454),
             step('total += counts.get', plan=2, tone=lambda s: 'good' if s.counts.get(s.needed) else 'bad',
                  title=lambda s: f'Look for {fmt(s.needed)}: ' + (f'{s.counts.get(s.needed)} found' if s.counts.get(s.needed) else 'none'),
                  calc=lambda s: f'needed = −({fmt(s.c)} + {fmt(s.d)}) = {fmt(s.needed)}', say=look454)],
      facts=lambda s: [('matches', s.total, 'good')],
      outro=lambda s: f'{s._result} matches from 4 stored sums and 4 lookups, instead of 16 four-way sums.')

# ---------------------------------------------------------------- 2486 Append Characters to Make Subsequence
example(2486, {'s': 'coaching', 't': 'chimes'}, 3)
def match2486(s, limit):
    hit = []
    for i, c in enumerate(s.s):
        if len(hit) < limit and c == s.t[len(hit)]: hit.append(i)
    return hit
def view(s):
    mark, tm = {}, {}
    ptr = []
    if s._phase == 'step' and s._sub == 'scan':
        hit = [i for i in match2486(s, s.length) if i <= s.index]
        mark = {i: 'done' for i in range(s.index + 1)}; mark.update({i: 'info' for i in hit})
        if s.index not in hit: mark[s.index] = 'bad'
        tm = {j: 'info' if j < s.matched else None for j in range(len(s.t))}
        ptr = [('now', s.index, 'active')]
    elif s._phase == 'step':
        hit = match2486(s, s.length); ok = len(hit) == s.length
        mark = {i: 'good' if ok else 'info' for i in hit}
        tm = {j: ('good' if ok else 'info') if j < len(hit) else 'bad' if j < s.length else 'dim' for j in range(len(s.t))}
    elif s._phase == 'end':
        k = len(s.t) - s._result
        mark = {i: 'good' for i in match2486(s, k)}; tm = {j: 'good' if j < k else 'alt' for j in range(len(s.t))}
    return [array('s (given)', list(s.s), ptr=ptr, mark=mark), array('t (must appear in order)', list(s.t), mark=tm)]
def scan2486(s):
    c, m, i = s.char, s.matched, s.index
    if i in match2486(s, s.length): return f'"{c}" at position {i} is the letter of t wanted next, so {m} of {s.length} are now matched.'
    return f'Looking for "{s.t[m]}". The "{c}" at position {i} is not it, so read on.'
def rest2486(s):
    hit = match2486(s, s.length)
    return 's was read again from the start, matching ' + ', '.join(f'"{s.s[i]}" at position {i}' for i in hit) + '.'
def say2486b(s):
    k, m = s.length, s.matched
    if m == k: return f'"{s.t[:k]}" is found in order, with other letters in between. So s already covers it, and only "{s.t[k:]}" has to be appended.'
    if k == len(s.t): return f'Can s already hold all of t? Scanning finds "{s.t[:m]}", then never sees a later "{s.t[m]}".'
    return f'Try "{s.t[:k]}". The scan again gets to "{s.t[:m]}" and no further, so this prefix is still too long.'
scene(2486, 'brute', view=view, start='for length',
      plan=['Guess how much of t is already in s', 'Scan s to check that prefix', 'Append what the prefix leaves over'],
      intro='Characters can only be added at the end of s. So s must supply a beginning of t, and the rest is appended. Try the longest beginning first.',
      gap=rest2486,
      steps=[step('matched += 1', plan=1, tone='good', where=lambda s: s.length == len(s.t), expand=lambda s: ['scan'],
                  title=lambda s: f'First guess: "{s.char}" matches', say=scan2486),
             step('if matched < length and char == t[matched]', plan=1, tone='info', where=lambda s: s.length == len(s.t) and not s._branch,
                  expand=lambda s: ['scan'], title=lambda s: f'First guess: pass "{s.char}"', say=scan2486),
             step('if matched == length', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Prefix of length {s.length}: ' + ('found' if s._branch else 'not found'),
                  calc=lambda s: f'matched {s.matched} of {s.length}', say=say2486b)],
      facts=lambda s: [('prefix tried', s.length if s._phase == 'step' else None, 'info')],
      outro=lambda s: f'{s._result} characters. Every guess rescanned s from the start, although one scan learns how far t gets.')

def view(s):
    i = s.index if s._phase == 'step' else None
    m = s.matched or 0
    hit = match2486(s, m)
    mark = {j: 'done' for j in range(i or 0)}
    mark.update({j: 'good' for j in hit})
    if i is not None and i not in hit: mark[i] = 'bad'
    if s._phase == 'end': mark = {j: 'good' for j in hit}
    tm = {j: 'good' for j in range(m)}
    if s._phase == 'end': tm.update({j: 'alt' for j in range(m, len(s.t))})
    return [array('s (given)', list(s.s), ptr=[('now', i, 'active')], mark=mark),
            array('t (must appear in order)', list(s.t), ptr=[('wanted', m if s._phase != 'end' and m < len(s.t) else None, 'info')], mark=tm)]
def take2486(s):
    c, m = s.char, s.matched
    if m == 1: return f'"{c}" is the first letter of t. Taking the earliest copy leaves the most room for the letters after it.'
    return f'"{c}" is exactly what t needs next. Now s covers "{s.t[:m]}".'
def skip2486(s):
    want = s.t[s.matched]
    if s.index == 0: return f't starts with "{want}", not "{s.char}". s cannot be rearranged or deleted from, so just pass it.'
    if s.index == len(s.s) - 1: return f'"{s.char}" is not "{want}" either, and s is now used up.'
    return f'Waiting for "{want}". "{s.char}" does not help, so only the pointer in s moves.'
scene(2486, 'fast', view=view, start='for index',
      plan=['Read s once, left to right', 'Matches the wanted letter of t? Advance', 'Append the letters never matched'],
      intro='One pointer in t marks the next letter wanted. Matching each letter as early as possible always reaches the furthest into t.',
      steps=[step('matched += 1', plan=1, tone='good', title=lambda s: f'"{s.char}" matches', say=take2486),
             step('if matched < len(t) and char == t[matched]', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'"{s.char}" is not wanted', say=skip2486)],
      facts=lambda s: [('matched', s.matched, 'good'), ('still missing', len(s.t) - (s.matched or 0), 'info')],
      outro=lambda s: f'{s._result} letters, "{s.t[s.matched:]}", must be appended. One pass over s was enough.')

# ---------------------------------------------------------------- 1052 Grumpy Bookstore Owner
def lost1052(s, l, r): return [s.customers[i] for i in range(l, r + 1) if s.grumpy[i]]
def calm1052(s): return [i for i, g in enumerate(s.grumpy) if not g]
def arrays1052(s, win, mark, ptr=None):
    return [array('Customers per minute', s.customers, window=win, mark=mark, ptr=ptr),
            array('Owner grumpy? (1 = yes)', s.grumpy, window=win, mark={i: 'pink' for i, g in enumerate(s.grumpy) if g})]
def best_window1052(s):
    m = s.minutes
    l = max(range(len(s.customers) - m + 1), key=lambda i: sum(lost1052(s, i, i + m - 1)))
    return l, l + m - 1
def view(s):
    win, mark = None, {}
    if s._phase == 'step':
        if s.left is None: mark = {i: 'good' for i in calm1052(s)}
        else:
            win = (s.left, s.right, 'active'); mark = {i: 'pink' for i in range(s.left, s.right + 1) if s.grumpy[i]}
    elif s._phase == 'end':
        a, b = best_window1052(s); win = (a, b, 'good')
        mark = {i: 'good' for i in calm1052(s) + list(range(a, b + 1))}
    return arrays1052(s, win, mark)
def base1052(s):
    return f'Customers in calm minutes are satisfied whatever happens: {" + ".join(str(s.customers[i]) for i in calm1052(s))} = {s.baseline}. Only grumpy minutes can be improved.'
def calc_lost1052(s):
    v = lost1052(s, s.left, s.right)
    return 'nothing to rescue' if not sum(v) else ' + '.join(map(str, v)) + (f' = {sum(v)}' if len(v) > 1 else ' rescued')
def win1052(s):
    total = s.extra; where = f'Minutes {s.left} to {s.right}'
    if not total: return f'{where}: every grumpy minute here has no customers, so calming the owner gains nothing.'
    if total > (s._prev.best_extra or 0): return f'{where} would win back {total} customers who are otherwise lost, the best so far.'
    if total == s.best_extra: return f'{where} win back {total}. That only ties the best so far.'
    return f'{where} win back just {total}, well short of the best, {s.best_extra}.'
scene(1052, 'brute', view=view, start='for left',
      plan=['Count customers who are already satisfied', 'Try the calm period at every start', 'Add the best rescue to the baseline'],
      intro=lambda s: f'The owner can stay calm for {s.minutes} minutes in a row. Calm minutes change nothing for customers already happy, so measure only who gets rescued.',
      steps=[step('baseline = sum', plan=0, tone='info', title=lambda s: f'Already satisfied: {s.baseline}', say=base1052),
             step('best_extra = max', plan=1, tone=lambda s: 'good' if s.extra > (s._prev.best_extra or 0) else 'info',
                  title=lambda s: f'Calm from minute {s.left} to {s.right}', calc=calc_lost1052, say=win1052)],
      facts=lambda s: [('baseline', s.baseline if s._phase != 'start' else None, 'info'), ('rescued here', s.extra if s._phase == 'step' and s.left is not None else None, 'active'), ('best rescue', s.best_extra if s._phase != 'start' else None, 'good')],
      outro=lambda s: f'{s.baseline} + {s.best_extra} = {s._result}. Each window added up its {s.minutes} minutes again from scratch.')

def view(s):
    win, mark, ptr = None, {}, []
    if s._phase == 'step':
        if s.right is None: mark = {i: 'good' for i in calm1052(s)}
        else:
            win = (s.left, s.right, 'active'); mark = {i: 'pink' for i in range(s.left, s.right + 1) if s.grumpy[i]}
            ptr = [('new', s.right, 'active'), ('out', s.left - 1 if s.left else None, 'bad')]
    elif s._phase == 'end':
        a, b = best_window1052(s); win = (a, b, 'good')
        mark = {i: 'good' for i in calm1052(s) + list(range(a, b + 1))}
    return arrays1052(s, win, mark, ptr)
def slide1052(s):
    r, l = s.right, s.left; gain = s.customers[r] * s.grumpy[r]
    if r < s.minutes - 1:
        if not s.grumpy[r]: return f'Minute {r} is calm already, so it adds nothing to the rescue. The window is still filling.'
        if not gain: return f'Minute {r} is grumpy but has no customers, so there is nobody to rescue yet. The window is still filling.'
        return f'Minute {r} is a grumpy one, so its {gain} customers can be rescued. The window is still filling.'
    if l == 0: return f'The window now has its full {s.minutes} minutes, rescuing {s.extra}. From here it only slides.'
    out = s.customers[l - 1] * s.grumpy[l - 1]
    enter = f'Minute {r} brings in {gain}' if gain else f'Minute {r} brings in nothing'
    leave = f'minute {l - 1} takes away {out}' if out else f'minute {l - 1} leaves without changing the sum'
    return f'{enter} and {leave}.' + (f' {s.extra} is a new best.' if s.extra > (s._prev.best_extra or 0) else '')
scene(1052, 'fast', view=view, start='for right',
      plan=['Count customers who are already satisfied', 'Slide a fixed window: add one, drop one', 'Keep the best rescue'],
      intro='Neighbouring calm periods share all but one minute at each end. So keep one running sum and only adjust those two ends.',
      steps=[step('baseline = sum', plan=0, tone='info', title=lambda s: f'Already satisfied: {s.baseline}', say=base1052),
             step('extra += number * grumpy', plan=1, tone='move', where=lambda s: s.right < s.minutes - 1, title=lambda s: f'Take in minute {s.right}', say=slide1052),
             step('best_extra = max', plan=2, tone=lambda s: 'good' if s.extra > (s._prev.best_extra or 0) else 'info',
                  title=lambda s: f'Window is minutes {s.left} to {s.right}', calc=lambda s: f'rescued = {s.extra}', say=slide1052)],
      facts=lambda s: [('baseline', s.baseline if s._phase != 'start' else None, 'info'), ('rescued in window', s.extra if s._phase == 'step' and s.right is not None else None, 'active'), ('best rescue', s.best_extra if s._phase != 'start' else None, 'good')],
      outro=lambda s: f'{s.baseline} + {s.best_extra} = {s._result}. Every minute entered the window once and left at most once.')

# ---------------------------------------------------------------- 1208 Get Equal Substrings Within Budget
example(1208, {'s': 'abcdef', 't': 'bdgefg', 'maxCost': 4}, 3)
costs1208 = lambda s: [abs(ord(a) - ord(b)) for a, b in zip(s.s, s.t)]
def arrays1208(s, win, ptr):
    return [array('s', list(s.s), window=win), array('t (target)', list(s.t), window=win),
            array('Cost to turn each letter of s into t', costs1208(s), window=win, ptr=ptr)]
def best1208(s):
    c, k = costs1208(s), s._result
    l = next(i for i in range(len(c) - k + 1) if sum(c[i:i + k]) <= s.maxCost)
    return (l, l + k - 1, 'good')
def view(s):
    win, ptr = None, []
    if s._phase == 'step' and s.right is not None:
        if s.left <= s.right:
            win = (s.left, s.right, 'good' if s.cost <= s.maxCost else 'bad')
        ptr = [('L', s.left, 'info'), ('R', s.right, 'active')]
    elif s._phase == 'end': win = best1208(s)
    return arrays1208(s, win, ptr)
def calc1208(s):
    part = costs1208(s)[s.left:s.right + 1]
    return f'{" + ".join(map(str, part))} = {s.cost}' if len(part) > 1 else f'cost = {s.cost}'
def over1208(s):
    if s.left == 0: return f'Costs only add up, so once the total {s.cost} passes {s.maxCost}, every longer stretch from this start fails too. Stop here.'
    if s.right == s.left: return f'Position {s.left} alone costs {s.cost}, more than the whole budget. Nothing can start here.'
    return f'From position {s.left}, adding position {s.right} makes {s.cost}. This start reaches only length {s.right - s.left}.'
def ok1208(s):
    n = s.right - s.left + 1
    if s.left == 0 and n == 1: return f'Changing "{s.s[0]}" to "{s.t[0]}" costs {s.cost}, inside the budget of {s.maxCost}.'
    if s.best > (s._prev.best or 0): return f'Positions {s.left} to {s.right} cost {s.cost}, within {s.maxCost}. Length {n} is a new best.'
    if s.right == len(s.s) - 1: return f'The text ends while still affordable, but length {n} does not beat {s.best}.'
    if n == 1: return f'Position {s.left} alone costs {s.cost}, which fits. Length 1 does not beat {s.best}, so keep extending.'
    return f'Positions {s.left} to {s.right} cost {s.cost}, which fits. Length {n} only ' + ('ties' if n == s.best else 'trails') + f' the best of {s.best}.'
scene(1208, 'brute', view=view, start='for left',
      plan=['Fix a start position', 'Extend while the total cost fits', 'Keep the longest length reached'],
      intro=lambda s: f'Changing a letter costs the distance between the two letters. Find the longest stretch whose costs add to at most {s.maxCost}.',
      steps=[step('if cost > maxCost', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'Over budget from position {s.left}', calc=calc1208, say=over1208),
             step('best = max', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Positions {s.left} to {s.right} fit' if s.right > s.left else f'Position {s.left} fits', calc=calc1208, say=ok1208)],
      facts=lambda s: [('budget', s.maxCost, 'alt'), ('cost', s.cost if s._phase == 'step' else None, 'active'), ('best length', s.best, 'good')],
      outro=lambda s: f'The longest affordable length is {s._result}. Every new start added up the same costs again.')
def take1208(s):
    c = costs1208(s)[s.right]
    if s.cost > s.maxCost: return f'Turning "{s.s[s.right]}" into "{s.t[s.right]}" costs {c}. The total {s.cost} breaks the budget of {s.maxCost}, so the left end must give some back.'
    if s.right == 0: return f'The window starts with one letter costing {c}, within the budget.'
    return f'Position {s.right} adds only {c}. The total {s.cost} still fits, so the window keeps its new letter.'
def drop1208(s):
    c = costs1208(s)[s.left - 1]
    if s.cost > s.maxCost: return f'Refunding {c} leaves {s.cost}, still more than {s.maxCost}. Keep dropping from the left.'
    if s.left > s.right: return f'Refunding {c} empties the window. Position {s.right} alone cost more than the budget allows.'
    return f'Refunding {c} brings the total to {s.cost}, which fits again.'
scene(1208, 'fast', view=view, start='for right',
      plan=['Take in the next position', 'Over budget? Drop positions from the left', 'Record the longest window'],
      intro='Costs are never negative, so a window over budget only gets worse by growing. Shrink it from the left instead of starting over.',
      steps=[step('cost += abs', plan=0, tone=lambda s: 'bad' if s.cost > s.maxCost else 'info', title=lambda s: f'Take in position {s.right}', calc=calc1208, say=take1208),
             step('left += 1', plan=1, tone='move', title=lambda s: f'Drop position {s.left - 1}', calc=lambda s: f'cost = {s.cost}', say=drop1208),
             step('best = max', plan=2, tone='good', where=lambda s: s.best > (s._prev.best or 0), title=lambda s: f'Best length is now {s.best}',
                  say=lambda s: 'One affordable letter gives a first answer of 1.' if s.best == 1 else f'"{s.s[s.left:s.right + 1]}" can all be changed for {s.cost}. No earlier window was this long.')],
      facts=lambda s: [('budget', s.maxCost, 'alt'), ('cost', s.cost if s._phase == 'step' else None, 'active'), ('best length', s.best, 'good')],
      outro=lambda s: f'{s._result}. Both ends only move right, so each position is added once and removed at most once.')

# ---------------------------------------------------------------- 978 Longest Turbulent Subarray
def dirs978(a): return ['↑' if y > x else '↓' if y < x else '=' for x, y in zip(a, a[1:])]
def arrays978(s, win, ptr, dm):
    return [array('arr', s.arr, window=win, ptr=ptr),
            array('Direction of each neighbouring step', dirs978(s.arr), mark=dm, index=False)]
def answer978(s):
    a, k = s.arr, s._result
    for i in range(len(a) - k + 1):
        d = dirs978(a[i:i + k])
        if '=' not in d and all(x != y for x, y in zip(d, d[1:])): return i, i + k - 1
def view(s):
    win, ptr, dm = None, [], {}
    if s._phase == 'step' and s.right is not None and s.left == len(s.arr) - 1:
        win = (s.left, s.left, 'info'); ptr = [('start', s.left, 'info')]
    elif s._phase == 'step' and s.right is not None:
        bad = bool(s._branch)
        win = (s.left, s.right - 1 if bad else s.right, 'info')
        ptr = [('start', s.left, 'info'), ('next', s.right, 'bad' if bad else 'active')]
        dm = {j: 'good' for j in range(s.left, s.right)}
        if bad: dm[s.right - 1] = 'bad'
    elif s._phase == 'end':
        a, b = answer978(s); win = (a, b, 'good'); dm = {j: 'good' for j in range(a, b)}
    return arrays978(s, win, ptr, dm)
def break978(s):
    l, r = s.left, s.right; a = s.arr
    if s.sign == 0:
        if l == 1: return f'{a[r - 1]} and {a[r]} are equal. A turbulent stretch needs every step to go up or down, so this start stops.'
        if l == r - 1: return f'Starting on the first {a[l]}, the very next step is flat, so nothing longer than length 1 begins here.'
        return f'Starting at {a[l]}, the steps alternate up to the pair of {a[r]}s. That is length {r - l}, not more than {s.best}.'
    way = 'up' if s.sign > 0 else 'down'
    return f'The step to {a[r]} goes {way}, the same way as the step before. From position {l}, the pattern lasts for length {r - l}.'
def grow978(s):
    n = s.right - s.left + 1; part = ', '.join(map(str, s.arr[s.left:s.right + 1]))
    if s.best == 2 and s.left == 0: return 'Any two different neighbours already count: one step has nothing to alternate with.'
    if s.best > (s._prev.best or 0): return f'{part} goes up and down in turn, {n} values: the longest so far.'
    end = ' The array ends here.' if s.right == len(s.arr) - 1 else ''
    if n == 2: return f'New start: {part} is one step ' + ('up' if s.arr[s.right] > s.arr[s.left] else 'down') + f', length 2, still short of {s.best}.' + end if s.best > 2 else f'New start: {part} is one step, length 2. It only ties the best.' + end
    return f'{part} still flips at every step, but {n} values do not beat {s.best}.' + end
scene(978, 'brute', view=view, start='for left',
      plan=['Fix a start', 'Extend while the steps keep flipping', 'Keep the longest length'],
      intro='Turbulent means the steps between neighbours alternate: up, down, up, down. Test this from every starting position.',
      steps=[step('if sign == 0 or sign == previous', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'Start {s.left} stops at position {s.right}', say=break978),
             step('previous = 0', plan=0, tone='info', where=lambda s: s.left == len(s.arr) - 1, title=lambda s: f'Start {s.left}: nothing follows',
                  say=lambda s: f'The last start holds only the {s.arr[s.left]}. There is no step to test, so it adds nothing.'),
             step('best = max', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: f'{s.right - s.left + 1} values from position {s.left}', say=grow978)],
      facts=lambda s: [('best length', s.best, 'good')],
      outro=lambda s: f'The longest is {s._result}. Starts inside one good stretch walked over the same steps again.')

def view(s):
    win, ptr, dm = None, [], {}
    if s._phase == 'step':
        i = s.index; n = max(s.rising, s.falling)
        win = (i - n + 1, i, 'info'); ptr = [('now', i, 'active')]
        dm = {j: 'good' for j in range(i - n + 1, i)}
        dm[i - 1] = 'bad' if s.arr[i] == s.arr[i - 1] else 'active'
    elif s._phase == 'end':
        a, b = answer978(s); win = (a, b, 'good'); dm = {j: 'good' for j in range(a, b)}
    return arrays978(s, win, ptr, dm)
def step978(s):
    i = s.index; x, y = s.arr[i - 1], s.arr[i]
    if x == y: return f'{x} to {y} is flat. No alternating stretch can cross it, so both lengths fall back to 1.'
    way, other = ('up', 'down') if y > x else ('down', 'up')
    n = s.rising if y > x else s.falling
    if i == 1: return f'{x} to {y} goes {way}. That is a stretch of length 2; no stretch ends going {other} here.'
    before = s._prev.falling if y > x else s._prev.rising
    if before == 1: return f'{x} to {y} goes {way}, but the step before did not go {other}. Only this pair counts, length 2.'
    return f'{x} to {y} goes {way}, right after a step {other}. It extends that stretch from length {before} to {n}.'
scene(978, 'fast', view=view, start='for index',
      plan=['Look at the newest step', 'Up extends a stretch that ended going down', 'Down extends one that ended going up', 'Keep the longest'],
      intro='Whether the next value extends a stretch depends only on the direction of the last step. So carry two lengths: ending going up, and ending going down.',
      steps=[step('best = max', plan=lambda s: 3 if s.best > (s._prev.best or 1) else 1 if s.arr[s.index] > s.arr[s.index - 1] else 2 if s.arr[s.index] < s.arr[s.index - 1] else 0,
                  tone=lambda s: 'good' if s.best > (s._prev.best or 1) else 'bad' if s.arr[s.index] == s.arr[s.index - 1] else 'info',
                  title=lambda s: f'{s.arr[s.index - 1]} → {s.arr[s.index]}: ' + ('up' if s.arr[s.index] > s.arr[s.index - 1] else 'down' if s.arr[s.index] < s.arr[s.index - 1] else 'flat'),
                  say=step978)],
      facts=lambda s: [('ending up', s.rising if s._phase == 'step' else None, 'active'), ('ending down', s.falling if s._phase == 'step' else None, 'alt'), ('best', s.best, 'good')],
      outro=lambda s: f'{s._result}, from one pass with just two running lengths.')

# ---------------------------------------------------------------- 791 Custom Sort String
example(791, {'order': 'cbz', 's': 'abcbdc'}, 'ccbbad')
def rank791(s, c): return s.order.index(c) if c in s.order else len(s.order)
def moves791(s):
    return [('rank', i) for i in range(len(s.s))] + [('place', r) for r in sorted({rank791(s, c) for c in s.s})]
def view(s):
    text = s.s; ranks = ['?'] * len(text); out = []; mark, om, ptr = {}, {}, []
    ordered = sorted(text, key=lambda c: rank791(s, c))
    if s._phase == 'step':
        kind, x = s._sub
        if kind == 'rank':
            ranks = [rank791(s, c) for c in text[:x + 1]] + ['?'] * (len(text) - x - 1)
            mark = {x: 'active'}; ptr = [('now', x, 'active')]
            if text[x] in s.order: om = {s.order.index(text[x]): 'active'}
        else:
            ranks = [rank791(s, c) for c in text]
            out = [c for c in ordered if rank791(s, c) <= x]
            mark = {i: 'good' for i, c in enumerate(text) if rank791(s, c) == x}
            if x < len(s.order): om = {x: 'good'}
    elif s._phase == 'end': ranks = [rank791(s, c) for c in text]; out = ordered
    return [array('s, with the rank of each letter below it', list(text), heads=ranks, ptr=ptr, mark=mark),
            array('order (position is the rank)', list(s.order), mark=om),
            chips('Sorted result', out)]
def placed791(s): return s._sub[0] == 'place'
def rank_say791(s):
    i = s._sub[1]; c = s.s[i]
    if c not in s.order: return f'"{c}" is not listed in the order, so it gets rank {len(s.order)}: after every listed letter.'
    if c in s.s[:i]: return f'Another "{c}" gets the same rank {rank791(s, c)}, so the copies will end up together.'
    return f'"{c}" sits at position {rank791(s, c)} of the order, and that number becomes its sorting key.'
def place_say791(s):
    r = s._sub[1]
    if r == len(s.order):
        left = ''.join(c for c in s.s if c not in s.order)
        return f'Rank {r} holds the unlisted letters, "{left}". Any order is allowed, and the sort keeps them as they appeared.'
    c = s.order[r]; n = s.s.count(c)
    if r == 0: return f'The sort now lines letters up by rank. Every "{c}", rank 0, comes first: {n} of them.'
    return f'Next in rank is "{c}", so {n} of them follow.'
scene(791, 'brute', view=view,
      plan=['Give every letter a rank from the order', 'Sort the letters by rank'],
      intro='The order says which letters must come before which. Turn it into a number per letter and let an ordinary sort do the work.',
      steps=[step('chars = sorted', before=True, expand=moves791, plan=lambda s: 1 if placed791(s) else 0, tone=lambda s: 'good' if placed791(s) else 'info',
                  title=lambda s: f'Place rank {s._sub[1]}' if placed791(s) else f'Rank of "{s.s[s._sub[1]]}" is {rank791(s, s.s[s._sub[1]])}',
                  say=lambda s: place_say791(s) if placed791(s) else rank_say791(s))],
      outro=lambda s: f'"{s._result}". Sorting compares letters with each other, more work than needed when there are only 26 kinds.')

def view(s):
    text = s.s; i = s.index if s._phase == 'step' and s.answer is None else None
    mm = {s.char: 'active'} if i is not None else {}
    mark = {j: 'done' for j in range(i or 0)}
    if i is not None: mark[i] = 'active'
    elif s.answer is not None: mark = {j: 'done' for j in range(len(text))}
    at = s.order.index(s.char) if s._phase == 'step' and s.answer and s.char in s.order and s.char not in s.counts else None
    used = {j: 'done' for j in range(len(s.order))} if s._phase == 'end' else {j: 'done' for j in range(len(s.answer or []))} if s.answer else {}
    if at is not None: used[at] = 'good' if s.answer[-1] else 'bad'
    return [array('s', list(text), ptr=[('now', i, 'active')], mark=mark),
            array('order to follow', list(s.order), ptr=[('write', at, 'active')], mark=used),
            mapping('Letters still to write', {k: v for k, v in (s.counts or {}).items() if k not in ''.join(s.answer or [])}, mark=mm)]
def count791(s):
    c = s.char; n = s.counts[c]
    if s.index == 0: return 'Only the number of each letter matters: all copies of a letter will sit together. So count first.'
    return f'First "{c}" recorded.' if n == 1 else f'That makes {n} copies of "{c}".'
def emit791(s):
    c = s.char; block = s.answer[-1]
    if not block: return f'"{c}" is in the order but not in s, so there is nothing to write.'
    if c == s.order[0]: return f'Walk the order, not s. "{c}" comes first, so write all {len(block)} copies and cross it off.'
    return f'"{c}" is next in the order: write its block of {len(block)} and remove it from the counts.'
def rest791(s):
    c = s.char
    if c == next(k for k in s.counts if k not in s.order): return f'"{c}" is still in the counts, so the order never mentioned it. It may go anywhere; the end is simplest.'
    return f'"{c}" is unlisted as well and is appended after the others.'
scene(791, 'fast', view=view, start='for index',
      plan=['Count each letter', 'Write blocks in the order given', 'Append the unlisted letters'],
      intro=lambda s: f'No comparisons are needed. If the counts are known, walk the order "{s.order}" and write out each letter that many times.',
      steps=[step('counts[char] = counts.get', plan=0, tone='info', title=lambda s: f'Count "{s.char}"', say=count791),
             step('answer.append(char * counts.pop', plan=1, tone=lambda s: 'good' if s.answer[-1] else 'bad',
                  title=lambda s: f'Write "{s.answer[-1]}"' if s.answer[-1] else f'No "{s.char}" to write', say=emit791),
             step('answer.append(char * count)', plan=2, tone='good', title=lambda s: f'Append "{s.answer[-1]}"', say=rest791)],
      facts=lambda s: [('result so far', ''.join(s.answer or []) or None, 'good')] if s._phase == 'step' else [],
      outro=lambda s: f'"{s._result}". One pass to count and one walk over the order, with no sorting.')

# ---------------------------------------------------------------- 12 Integer to Roman
example(12, {'num': 2694}, 'MMDCXCIV')
PLACES12 = ['thousands', 'hundreds', 'tens', 'ones']
def row12(k):
    if k == 0: return ['', 'M', 'MM', 'MMM']
    one, five, ten = [('C', 'D', 'M'), ('X', 'L', 'C'), ('I', 'V', 'X')][k - 1]
    return ['', one, one * 2, one * 3, one + five, five, five + one, five + one * 2, five + one * 3, one + ten]
def view(s):
    digits = f'{s.num:04d}'; k = len(s.answer or []) - 1 if s._phase == 'step' else None
    out = [] if s._phase == 'start' else [x for x in s.answer or []]
    row = [x or '–' for x in row12(k)] if k is not None else []
    return [array('Digits of the number', list(digits), heads=PLACES12, ptr=[('now', k, 'active')], mark={k: 'active'} if k is not None else {}),
            array('Lookup row for this place (position is the digit)', row, mark={s.digit: 'good'} if k is not None else {}),
            chips('Pieces of the numeral', out, mark={k: 'good'} if k is not None else {})]
def say12b(s):
    k = len(s.answer) - 1; d = s.digit; piece = s.answer[-1]
    if k == 0: return f'Handle one decimal place at a time. A {d} in the thousands is simply "{piece}": the symbol for 1000 repeated.'
    if k == 1: return f'{d * 100} is five hundred and one hundred more, so the row gives "{piece}": the larger symbol first.'
    if k == 2: return f'{d * 10} is ten short of a hundred. It is written "{piece}", the small symbol in front to subtract.'
    return f'{d} is one short of five, so the last row gives "{piece}". All four places are done.'
scene(12, 'brute', view=view,
      plan=['Split the number into its decimal places', 'Look each digit up in that place\'s row', 'Join the four pieces'],
      intro='Each decimal place is written on its own, and each place has at most ten possible digits. So list every spelling in advance.',
      steps=[step('answer.append', plan=1, tone='good', title=lambda s: f'{PLACES12[len(s.answer) - 1].title()} digit {s.digit}', calc=lambda s: f'{s.digit} → "{s.answer[-1] or "nothing"}"', say=say12b)],
      outro=lambda s: f'"{s._result}". Four lookups, but all 34 table entries had to be typed out and checked by hand.')

SYM12 = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I']
VALS12 = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
def view(s):
    k = SYM12.index(s.symbol) if s._phase == 'step' else None
    mark = {} if k is None else {**{j: 'dim' for j in range(k)}, k: 'bad' if s._branch is False else 'active'}
    return [array('Symbol values, largest first', VALS12, heads=SYM12, ptr=[('check' if s._branch is False else 'use', k, 'active')], mark=mark),
            chips('Numeral so far', s.answer or [], mark={len(s.answer) - 1: 'good'} if s._phase == 'step' and s._branch is not False else {})]
def say12f(s):
    v, sym, left = s.value, s.symbol, s.num
    if not s._prev.answer: return f'Take the largest value that still fits. {v} goes into {left + v}, so write "{sym}" and subtract it.'
    if s._prev.symbol == sym: return f'{v} still fits into {left + v}, so "{sym}" is written again before moving down the list.'
    if left == 0: return f'"{sym}" is also an entry of the list. It takes the last {v}, and nothing remains.'
    if len(sym) == 2: return f'{v} fits into {left + v}. The subtractive pair "{sym}" is a list entry of its own, so no special case is needed.'
    return f'Everything larger than {v} is now too big for {left + v}, so "{sym}" is next.'
def over12(s):
    v, c, n = s.value, s.symbol, s.num
    if n == 0: return f'Nothing is left to write, so "{c}", worth {v}, is not needed.'
    special = {'L': f'"L" is 50, but only {n} remains. The list simply moves on.',
               'XL': f'The pair "XL" needs 40, also far out of reach of {n}.',
               'X': f'Even a single ten, "X", is too much for {n}.',
               'IX': f'"IX" means 9, still more than {n}.',
               'V': f'"V" is 5, only just above the {n} left. It cannot be used.'}
    if n < 10 and c in special: return special[c]
    if c == 'CD': return f'"CD" needs {v}, yet only {n} remain. It is passed over.'
    return f'"{c}" is worth {v}, more than the {n} still left, so it is skipped.'
scene(12, 'fast', view=view, start='for value, symbol',
      plan=['Start with the largest value', 'While it fits, write it and subtract', 'Move to the next smaller value'],
      intro='A numeral is written from large to small. So repeatedly take the biggest value that still fits, treating pairs such as "CM" as values too.',
      steps=[step('num -= value', plan=1, tone='good', title=lambda s: f'Write "{s.symbol}"', calc=lambda s: f'{s.num + s.value} − {s.value} = {s.num}', say=say12f),
             step('while num >= value', plan=2, tone='info', where=lambda s: not s._branch and s.symbol not in s.answer,
                  title=lambda s: f'{s.value} does not fit', say=over12)],
      facts=lambda s: [('still to write', s.num if s._phase != 'end' else None, 'info')],
      outro=lambda s: f'"{s._result}". One short list of 13 values did the job of four lookup rows.')

# ---------------------------------------------------------------- 43 Multiply Strings
example(43, {'num1': '123', 'num2': '45'}, '5535')
HEADS43 = ['10000s', '1000s', '100s', '10s', '1s']
def inputs43(s, i, j):
    return [array('num1', list(s.num1), ptr=[('digit', i, 'active')], mark={i: 'active'} if i is not None else {}),
            array('num2', list(s.num2), ptr=[('digit', j, 'info')], mark={j: 'info'} if j is not None else {})]
def view(s):
    n = len(s.num1) + len(s.num2)
    total = list(s.answer) if s.answer is not None else [0] * n
    part, mark, i, j = [None] * n, {}, None, None
    if s._phase == 'step':
        j = s.right
        if s._sub == 'digit':
            i = s.left; lo = i + j + 1
            part = [s.partial[k] if k >= lo else None for k in range(n)]; mark = {(0, lo): 'good'}
        elif s._sub == 'row':
            part = list(s.partial); mark = {(0, j): 'good'}
        else:
            part = list(s.partial); mark = {(0, s.index): 'active', (1, s.index): 'good'}
    elif s._phase == 'end': mark = {(1, k): 'good' for k in range(n) if k >= n - len(s._result)}
    return inputs43(s, i, j) + [grid('Written by place value', [part, total], rows_head=['this row', 'total'], cols_head=HEADS43, mark=mark)]
def digit43(s):
    a, b = int(s.num1[s.left]), int(s.num2[s.right]); carry_in = s.product - a * b
    body = f'{a} × {b} = {a * b}' + (f', plus the carried {carry_in} makes {s.product}' if carry_in else '')
    if s.product < 10: return f'{body}. It is a single digit, so nothing is carried on.'
    return f'{body}. Write {s.product % 10} in this column and carry {s.product // 10} to the left.'
value43 = lambda digits: int(''.join(map(str, digits)))
def add43(s):
    k = s.index; old = s._prev.answer[k]; row = s.partial[k]; carried = s.total - old - row
    name = HEADS43[k]
    if not (row or carried) and k: return f'The row has nothing for the {name}, so the total keeps its {old} there.'
    if not (old or carried) and k: return f'The total is still empty in the {name}, so the {row} from the row drops straight in.'
    body = f'In the {name}, the total has {old} and the row has {row}' + (f', plus {carried} carried' if carried else '')
    if s.total >= 10: return f'{body}: {s.total}. Keep {s.total % 10} and carry 1 left.'
    if k == 0: return f'{body}: {s.total}. The total is now {value43(s.answer)}.'
    return f'{body}, which makes {s.total}.'
scene(43, 'brute', view=view, start='for right',
      plan=['Take one digit of num2', 'Multiply it across num1, with carries', 'Add that row into the total'],
      intro='Do it as on paper: each digit of the second number produces one row, shifted by its place, and the rows are added up.',
      steps=[step('carry = product // 10', plan=1, tone='info', expand=lambda s: ['digit'], title=lambda s: f'{s.num1[s.left]} × {s.num2[s.right]}', say=digit43),
             step('partial[right] = carry', plan=1, tone='move', expand=lambda s: ['row'], title=lambda s: f'Row for digit {s.num2[s.right]} is complete',
                  calc=lambda s: f'row = {value43(s.partial)}',
                  say=lambda s: f'The last carry, {s.carry}, goes into the next column on the left.' if s.carry else 'There is no carry left over, so the next column gets 0 and this row is finished.'),
             step('carry = total // 10', plan=2, tone='good', expand=lambda s: ['add'], title=lambda s: f'Add the {HEADS43[s.index]} column',
                  calc=lambda s: f'{s._prev.answer[s.index]} + {s.partial[s.index]} + {s.total - s._prev.answer[s.index] - s.partial[s.index]} carried = {s.total}', say=add43)],
      outro=lambda s: f'{s._result}. It builds a whole row per digit and adds it separately.')

def view(s):
    n = len(s.num1) + len(s.num2)
    total = list(s.answer) if s.answer is not None else [0] * n
    mark, i, j = {}, None, None
    if s._phase == 'step':
        if s._sub == 'strip': mark = {(0, k): 'good' for k in range(n) if k >= n - len(str(value43(total)))}
        else: i, j = s.left, s.right; mark = {(0, i + j + 1): 'good', (0, i + j): 'alt'}
    elif s._phase == 'end': mark = {(0, k): 'good' for k in range(n - len(s._result), n)}
    rows = [total] if s._phase != 'end' else [[None] * (n - len(s._result)) + list(s._result)]
    return inputs43(s, i, j) + [grid('One shared answer array', rows, rows_head=['answer'], cols_head=HEADS43, mark=mark)]
def cell43(s):
    a, b = int(s.num1[s.left]), int(s.num2[s.right]); old = s.total - s.product; col = s.left + s.right + 1
    head = HEADS43[col][:-1]
    if s.left == len(s.num1) - 1 and s.right == len(s.num2) - 1:
        return f'The digits at positions {s.left} and {s.right} can only affect two columns. {s.product % 10} stays in the {head}s and {s.total // 10} goes one to the left.'
    have = f'{s.product} plus the {old} already there makes {s.total}' if old else f'The column holds 0, so adding {s.product} gives {s.total}'
    if s.total >= 10: return f'{have}. Keep {s.total % 10} in the {head}s and push {s.total // 10} left.'
    return f'{have}, which fits in one digit of the {head}s.'
scene(43, 'fast', view=view, start='for left',
      plan=['Pick one digit from each number', 'Add their product at its two columns', 'Drop leading zeros at the end'],
      intro='Digit i of one number times digit j of the other always lands in the same two columns. So add every product straight into one array.',
      steps=[step('answer[left + right] +=', plan=1, tone='info', expand=lambda s: ['cell'],
                  title=lambda s: f'{s.num1[s.left]} × {s.num2[s.right]} into the {HEADS43[s.left + s.right + 1]}', calc=lambda s: f'{int(s.num1[s.left])} × {int(s.num2[s.right])} = {s.product}', say=cell43),
             step('return "".join', before=True, expand=lambda s: ['strip'], plan=2, tone='good', title='Read off the digits',
                  say=lambda s: f'The {HEADS43[0]} column was never needed, so that leading zero is dropped.')],
      outro=lambda s: f'{s._result}. No separate rows were built and no whole number was ever converted.')

# ---------------------------------------------------------------- 38 Count and Say
example(38, {'n': 5}, '111221')
def view38(s, built, kind):
    term = s.term or '1'
    win, out, mark = None, '', {}
    if s._phase == 'step':
        if s._sub == 'group':
            win = (s.left, s.right - 1, 'active'); out = built(s)
            mark = {len(out) - 1: 'good'} if isinstance(out, list) else {len(out) - 2: 'alt', len(out) - 1: 'good'}
    elif s._phase == 'end': mark = {}
    return [array('Current term', list(term), window=win),
            array('Pieces waiting to be joined' if kind == 'fast' else 'Next term, grown one string at a time', list(out), mark=mark, index=False)]
def number38(s): return 1 if s._phase == 'start' or s.step is None else s.step + 1
def group38(s):
    k, c = s.right - s.left, s.term[s.left]; n = s.step
    many = 'once' if k == 1 else f'{k} times in a row'
    if n == 1: return f'Term 1 is "1". Say it aloud: one "1". Writing the count, then the digit, gives the next term.'
    if s.left == 0: return f'Now read term {n}, "{s.term}". The first digit "{c}" appears {many}, so write {k} then {c}.'
    if s.right == len(s.term): return f'The last group is "{c}", seen {many}. That finishes term {n + 1}.'
    return f'At position {s.left} the digit changes to "{c}", which appears {many}: write {k}{c}.'
def next38(s):
    return f'"{s.term}" replaces the previous term. ' + ('It is the fifth term, which was asked for.' if s.step == 4 else f'The {["", "second", "third", "fourth"][s.step]} term is read next.')
def scene38(kind, built, at_group, at_term, intro, outro):
    scene(38, kind, view=lambda s: view38(s, built, kind), start='for step',
          plan=['Start from "1"', 'Read the term as runs of equal digits', 'Write each run as count then digit'],
          intro=intro, outro=outro,
          steps=[step(at_group, plan=2, tone='good', expand=lambda s: ['group'], title=lambda s: f'{s.right - s.left} of "{s.term[s.left]}"',
                      calc=lambda s: f'write "{s.right - s.left}{s.term[s.left]}"', say=group38),
                 step(at_term, plan=1, tone='move', expand=lambda s: ['term'], title=lambda s: f'Term {s.step + 1} is "{s.term}"', say=next38)],
          routine={'while right<len(term) and term[right]': 'scans repeated copies of one digit; the frame highlights the whole run and shows its count'},
          facts=lambda s: [('building term', number38(s) if s._phase == 'step' else None, 'info')])
scene38('brute', lambda s: s.next_term, 'next_term += str', 'term = next_term',
        'Every term is a spoken description of the one before it: how many of each digit, in order. So build the terms one after another.',
        lambda s: f'"{s._result}". Adding to a growing string can copy it each time, which is the only weakness here.')
scene38('fast', lambda s: list(s.pieces), 'pieces.append', 'term = "".join',
        'The reading is the same as before, since every term must be generated. The change: collect the pieces in a list and join them once per term.',
        lambda s: f'"{s._result}". The same scans as before, but each term is assembled in one join.')

# ---------------------------------------------------------------- 2444 Count Subarrays With Fixed Bounds
example(2444, {'nums': [1, 5, 3, 1, 7, 5, 1], 'minK': 1, 'maxK': 5}, 5)
def bad2444(s): return {i: 'bad' for i, v in enumerate(s.nums) if v < s.minK or v > s.maxK}
def view(s):
    win, ptr, mark = None, [], {}
    if s._phase == 'step':
        out = s.minimum < s.minK or s.maximum > s.maxK
        if out: mark = {s.right: 'bad'}; win = (s.left, s.right - 1, 'info')
        else: win = (s.left, s.right, 'good')
        ptr = [('start', s.left, 'info'), ('end', s.right, 'bad' if out else 'active')]
    return [array('nums', s.nums, window=win, ptr=ptr, mark=mark)]
def hit2444(s):
    l, r = s.left, s.right
    if s.total == 1: return f'From {l} to {r} the smallest value is {s.minK} and the largest is {s.maxK}: exactly the two bounds. Count it.'
    before = s.nums[l:r]
    if r > l and min(before) == s.minK and max(before) == s.maxK: return f'Adding the {s.nums[r]} keeps both bounds in place, so this longer stretch counts too.'
    return f'Starting at {l}, both bounds are present once position {r} is reached.'
def stop2444(s):
    v = s.nums[s.right]; l = s.left
    if s.right == l: return f'Position {l} holds {v}, outside {s.minK} to {s.maxK}. No stretch can start here.'
    side = f'above {s.maxK}' if v > s.maxK else f'below {s.minK}'
    return f'{v} is {side}. Every longer stretch from {l} would contain it, so this start is finished.'
def wait2444(s):
    l, r = s.left, s.right
    need = [f'a {b}' for b, got in ((s.minK, s.minimum), (s.maxK, s.maximum)) if b != got]
    span = f'Position {l} alone' if l == r else f'Positions {l} to {r}'
    return f'{span}: smallest {s.minimum}, largest {s.maximum}. It still lacks ' + ' and '.join(need) + ', so it is not counted.'
scene(2444, 'brute', view=view, start='for left',
      plan=['Fix a start', 'Extend, tracking smallest and largest', 'Count when both equal the bounds'],
      intro=lambda s: f'A stretch counts when its smallest value is {s.minK} and its largest is {s.maxK}. Check every start and every end.',
      steps=[step('total += 1', plan=2, tone='good', title=lambda s: f'Positions {s.left} to {s.right} count', say=hit2444),
             step('if minimum == minK and maximum == maxK', plan=1, tone='info', where=lambda s: not s._branch,
                  title=lambda s: f'Start {s.left}, end {s.right}: not yet', say=wait2444),
             step('if minimum < minK or maximum > maxK', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'{s.nums[s.right]} ends start {s.left}', say=stop2444)],
      facts=lambda s: [('smallest', s.minimum if s._phase == 'step' else None, 'info'), ('largest', s.maximum if s._phase == 'step' else None, 'alt'), ('counted', s.total, 'good')],
      outro=lambda s: f'{s._result} stretches. Each start re-examined the values its neighbours had already seen.')

def view(s):
    win, ptr, mark = None, [], {}
    if s._phase == 'step':
        r = s.right; mark = {j: 'bad' for j in range(r + 1) if j in bad2444(s)}
        first = min(s.last_min, s.last_max)
        if first > s.last_invalid: win = (s.last_invalid + 1, first, 'good')
        ptr = [('end', r, 'active'), (f'last {s.minK}', s.last_min if s.last_min >= 0 else None, 'info'),
               (f'last {s.maxK}', s.last_max if s.last_max >= 0 else None, 'alt'), ('barrier', s.last_invalid if s.last_invalid >= 0 else None, 'bad')]
    return [array('nums (green band: the starts that work for this end)', s.nums, window=win, ptr=ptr, mark=mark)]
def calc2444(s):
    a, b = s.last_invalid + 1, min(s.last_min, s.last_max)
    if b < a: return None
    return f'start {a} → 1 more' if a == b else f'starts {a} to {b} → {b - a + 1} more'
def end2444(s):
    r, b, a, c = s.right, s.last_invalid, s.last_min, s.last_max
    add = max(0, min(a, c) - b)
    if b == r: return f'{s.nums[r]} is out of bounds. No stretch may cross position {r}, so it becomes the barrier and nothing is added.'
    if a < 0 or c < 0: return f'No {s.maxK if c < 0 else s.minK} has appeared yet, so no stretch ending here can be valid.'
    if add == 0: return f'Since the barrier, only one of the two bounds has appeared. The latest {s.minK if a < b else s.maxK} is behind it, so add 0.'
    first = min(a, c)
    where = f'Any start from {b + 1} to {first}' if first > b + 1 else f'Only the start at {first}'
    return f'{where} keeps both a {s.minK} and a {s.maxK} inside, so this end adds {add}.'
scene(2444, 'fast', view=view, start='for right',
      plan=['Remember the last value out of bounds', 'Remember the latest smallest and largest', 'Count the valid starts for this end'],
      intro='Fix where the stretch ends instead. A start works if it comes after the last forbidden value and no later than both the latest minimum and maximum.',
      steps=[step('total += max', plan=lambda s: 0 if s.last_invalid == s.right else 2, tone=lambda s: 'bad' if s.last_invalid == s.right else 'good' if min(s.last_min, s.last_max) > s.last_invalid else 'info',
                  title=lambda s: f'End at position {s.right}: add {max(0, min(s.last_min, s.last_max) - s.last_invalid)}',
                  calc=calc2444, say=end2444)],
      facts=lambda s: [('counted', s.total, 'good')],
      outro=lambda s: f'{s._result} stretches from one pass, using three remembered positions.')

# ---------------------------------------------------------------- 273 Integer to English Words
example(273, {'num': 45000312}, 'Forty Five Million Three Hundred Twelve')
SCALES273 = ['units', 'thousands', 'millions', 'billions']
def group273(s, k): return (s._init.num // 1000 ** k) % 1000
def table273(s, cur, shown):
    order = [3, 2, 1, 0]
    return table('Three-digit groups of the number', ['group', 'digits'], [[SCALES273[k], f'{group273(s, k):03d}' if k in shown else '?'] for k in order],
                 mark={order.index(cur): 'active'} if cur is not None else {})
def view(s):
    cur, shown, words = None, set(), []
    if s._phase == 'step':
        k = {10 ** 9: 3, 10 ** 6: 2, 1000: 1, 1: 0}[s.divisor]; cur = k
        shown = set(range(k, 4))
        words = list(s.answer) + (list(s.words) if s._sub == 'word' else [])
    elif s._phase == 'end': shown = {0, 1, 2, 3}; words = s._result.split()
    return [table273(s, cur, shown), chips('Words so far', words, mark={len(words) - 1: 'good'} if words and s._phase == 'step' and s._sub != 'cut' else {})]
def cut273(s):
    k = {10 ** 9: 3, 10 ** 6: 2, 1000: 1, 1: 0}[s.divisor]
    if not s.chunk:
        return f'English names numbers three digits at a time. There are no {SCALES273[k]} here, so nothing is said for this group.' if k == 3 else f'The {SCALES273[k]} group is 000. It adds no words, and no "{SCALES273[k][:-1].title()}" either.'
    if k == 0: return f'The last group is {s.chunk}. It is spoken like any other, but with no scale word after it.'
    return f'{s.chunk} {SCALES273[k][:-1]}: first say {s.chunk} as an ordinary number under 1000, then add the scale word.'
def word273(s):
    w = s.words[-1]
    if w == 'Hundred': return f'A hundreds digit is spoken as its own word followed by "Hundred". That leaves {s.value % 100} to say.'
    if w.endswith('ty'): return f'From 20 upward the tens have their own names: "{w}". Then only the last digit remains.'
    if s.value >= 10: return f'What is left, {s.value}, is below 20 and has a single name of its own: "{w}".'
    return f'The final digit {s.value} is "{w}".'
scene(273, 'brute', view=view, start='answer = []',
      plan=['Cut off the billions, millions, thousands', 'Say each group as a number under 1000', 'Add the scale word'],
      intro='A large number is read as a few numbers under 1000, each followed by its scale. Work from the biggest scale downward.',
      steps=[step('num %= divisor', plan=0, tone='info', expand=lambda s: ['cut'], title=lambda s: f'{SCALES273[{10 ** 9: 3, 10 ** 6: 2, 1000: 1, 1: 0}[s.divisor]].title()} group: {s.chunk:03d}', say=cut273),
             step('words.extend', plan=1, tone='good', expand=lambda s: ['word'], title=lambda s: f'"{s.words[-2]}" "{s.words[-1]}"', say=word273),
             step('words.append(tens', plan=1, tone='good', expand=lambda s: ['word'], title=lambda s: f'Say "{s.words[-1]}"', say=word273),
             step('words.append(small', plan=1, tone='good', expand=lambda s: ['word'], title=lambda s: f'Say "{s.words[-1]}"', say=word273),
             step('answer.append(scale)', plan=2, tone='move', expand=lambda s: ['scale'], title=lambda s: f'Add "{s.scale}"',
                  say=lambda s: f'The group is complete, so name its size: "{s.scale}".')],
      outro=lambda s: f'"{s._result}". One pass over the four fixed scales; the answer list grows in reading order.')

def view(s):
    cur, shown, words, groups = None, set(), [], []
    if s._phase == 'step':
        cur = s.scale_index; shown = set(range(cur + 1))
        words = [] if s._sub in ('cut', 'store') else list(s.words)
        groups = list(s.groups)
    elif s._phase == 'end': shown = {0, 1, 2}; groups = list(s.groups)
    return [table273(s, cur, shown), chips('Words of the current group', words, mark={len(words) - 1: 'good'} if words else {}),
            chips('Finished groups (smallest scale first)', groups, mark={len(groups) - 1: 'good'} if s._sub == 'store' else {})]
def peel273(s):
    k = s.scale_index
    if k == 0: return f'The remainder after dividing by 1000 is the last three digits, {s.chunk}. Start there; the rest, {s.num}, waits.'
    if not s.chunk: return f'The {SCALES273[k]} group is 000. Skip it entirely: saying "{SCALES273[k][:-1].title()}" here would be wrong.'
    return f'Next three digits from the right: {s.chunk}, the {SCALES273[k]}.' + (' Nothing is left after them.' if not s.num else '')
def word273f(s):
    w = s.words[-1]
    if w == 'Hundred': return f'{s.chunk} starts with a hundreds digit: say it, then "Hundred". That leaves {s.chunk % 100}.'
    if w.endswith('ty'): return f'{s.chunk} is at least 20, so its tens digit has a name of its own, "{w}".'
    if s.chunk >= 10: return f'{s.chunk} is below 20, where every number has one word: "{w}".'
    return f'Only the digit {s.chunk} is left: "{w}".'
scene(273, 'fast', view=view, start='while num',
      plan=['Peel off the last three digits', 'Say that group under 1000, with its scale', 'Reverse the groups at the end'],
      intro='Peel three digits at a time from the right. Dividing by 1000 repeatedly needs no list of large divisors.',
      steps=[step('num, chunk = divmod', plan=0, tone='info', expand=lambda s: ['cut'], title=lambda s: f'Peel off {s.chunk:03d}', say=peel273),
             step('words.extend', plan=1, tone='good', expand=lambda s: ['word'], title=lambda s: f'"{s.words[-2]}" "{s.words[-1]}"', say=word273f),
             step('words.append(tens', plan=1, tone='good', expand=lambda s: ['word'], title=lambda s: f'Say "{s.words[-1]}"', say=word273f),
             step('words.append(small', plan=1, tone='good', expand=lambda s: ['word'], title=lambda s: f'Say "{s.words[-1]}"', say=word273f),
             step('words.append(scales', plan=1, tone='good', expand=lambda s: ['word'], title=lambda s: f'Add "{s.words[-1]}"',
                  say=lambda s: f'This group sits in the {SCALES273[s.scale_index]} place, so it ends with "{s.words[-1]}".'),
             step('groups.append', plan=1, tone='move', expand=lambda s: ['store'], title='Store the finished group',
                  say=lambda s: f'"{s.groups[-1]}" is set aside. ' + ('It was found first but will be read last.' if len(s.groups) == 1 else 'It was found later, so it will be read earlier.'))],
      outro=lambda s: f'Reading the stored groups in reverse gives "{s._result}".')
