"""Sheet D, Group A."""
from scene import *


def chain_states(s):
    """This frame and every earlier one, newest first (history for DP tables)."""
    out, x = [], s
    while x is not None:
        out.append(x); x = x._prev
    return out


def kids(s):
    """Finished calls made directly by the current call, in call order."""
    return [c.ret for c in s._calls if c.parent == s._call.id and c.done]


def tree_of(label, s, text, show=fmt, limit=40, skip_root=True, side=False, opening=None):
    """Call tree in which the call that is returning right now already shows its value."""
    # on the last frame of a clipped tree, stand on the first real call so its branches stay visible
    if s._phase == 'end' and len(s._calls) > limit: s = s.clone(_call=s._calls[1])
    cur = s._call.id if s._call else None
    def name(c):
        t = text(c)
        if c.id == cur and not c.done and s._phase == 'step' and s._ret is not None: t += f' → {show(s._ret)}'
        return t
    if opening and not any(c.id or not skip_root for c in s._calls):
        return nary(label, [(0, None, opening(s), 'info')], side=side)
    return calltree(label, s, name=name, result=lambda c: (show(c.ret), 'done'), skip_root=skip_root, limit=limit, side=side)


def first_base(s, test):
    """True for the first base case only; later ones add nothing new to learn."""
    return bool(s._branch) and not any(c.done and c.args and test(c) for c in s._calls if c.id)


def plural(n, word): return f'{fmt(n)} {word}' + ('' if n == 1 else 's')


# ---------------------------------------------------------------- 70 Climbing Stairs
example(70, {'n': 5}, 8)
def view(s):
    return [tree_of('Each box: a step number → ways to reach it', s, text=lambda c: str(c.n), skip_root=False)]
scene(70, 'brute', view=view, start='if n<=1',
      plan=['Base case: a short staircase has one way', 'Add the answers for the two smaller steps'],
      intro=lambda s: f'Ways to reach step {s.n}: the last move is a single step or a double step. Ask the same question for the two steps before it, then add.',
      steps=[step('if n<=1', plan=0, tone='good', where=lambda s: s._branch, title=lambda s: f'Step {s.n}: base case, 1 way',
                  say='With at most one step left there is exactly one way to finish. Nothing more to split.'),
             step('return climbStairs(n-1)+climbStairs(n-2)', plan=1, tone='good', title=lambda s: f'Step {s.n} has {fmt(s._ret)} ways',
                  calc=lambda s: ' + '.join(fmt(x) for x in kids(s)) + f' = {fmt(s._ret)}',
                  say='Both smaller answers are known now, so adding them gives the ways to reach this step.')],
      facts=lambda s: [('calls made', len(s._calls), 'info'), ('base cases', sum(c.n <= 1 for c in s._calls), 'good')],
      outro=lambda s: f'{s._result} ways to reach step {s.n}. Step 2 was worked out {sum(c.n == 2 for c in s._calls)} separate times: the same small question keeps coming back.')


def known(s):
    """Ways for each step the loop has already produced, read from the history."""
    d = {}
    for x in chain_states(s):
        if x.step is not None and x.step not in d: d[x.step] = x.current
    return d
def view(s):
    k = s.step if s.step is not None else 1
    end = s._phase == 'end'
    return [array('Only two numbers are kept', [s.previous, s.current], heads=[f'step {k - 1}', f'step {k}'],
                  ptr=[('previous', 0, 'info'), ('current', 1, 'active')], mark={1: 'good'} if end else {})]
scene(70, 'fast', view=view, start='for step',
      plan=['Start with the answers for steps 0 and 1', 'Each new step is the sum of the two before it'],
      intro='Steps 0 and 1 have one way each. Every later step is reached from the two steps just before it, so only two numbers need to be kept.',
      steps=[step('previous,current=current,previous+current', plan=1, tone='good', title=lambda s: f'Step {s.step} has {fmt(s.current)} ways',
                  calc=lambda s: f'{fmt(s._prev.current)} + {fmt(s._prev.previous)} = {fmt(s.current)}',
                  say=lambda s: f'Step {s.step} is reached from step {s.step - 1} by one step, or from step {s.step - 2} by two. Add those two counts, then slide both cells one step forward.')],
      facts=lambda s: [('target step', s.n, 'alt')],
      outro=lambda s: f'Step {s.n} has {s._result} ways. The loop kept only two numbers at a time, so memory stays fixed while the work grows with the steps.')


# ---------------------------------------------------------------- 62 Unique Paths
example(62, {'m': 3, 'n': 4}, 10)
def view(s):
    return [tree_of('Each box: cell (row,column) → paths to the finish', s, text=lambda c: f'{c.row + 1},{c.col + 1}')]
scene(62, 'brute', view=view, start='if row==m-1',
      plan=['Reached the last row or column? One path', 'Otherwise add the paths from the two moves'],
      intro=lambda s: f'Count the paths from the top-left corner to the bottom-right corner of a {s.m} by {s.n} grid. From any cell you can only move down or right.',
      steps=[step('if row==m-1', plan=0, tone='good', where=lambda s: s._branch, title=lambda s: f'Row {s.row + 1}, column {s.col + 1}: 1 path',
                  say='On the last row or the last column only one direction is left, so there is exactly one path to the corner.'),
             step('return visit(row+1,col)+visit(row,col+1)', plan=1, tone='good', title=lambda s: f'Row {s.row + 1}, column {s.col + 1}: {fmt(s._ret)} paths',
                  calc=lambda s: ' + '.join(fmt(x) for x in kids(s)) + f' = {fmt(s._ret)}',
                  say='The paths from the cell below and from the cell to the right are known, and every path from here starts with one of those two moves.')],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'{s._result} paths. {len([c for c in s._calls if c.id])} calls were made, and {len([c for c in s._calls if c.id]) - len({(c.row, c.col) for c in s._calls if c.id})} of them recounted a cell that had already been visited.')


def cell_values(s):
    """Paths worked out so far, by (row, col), read from the history of this run."""
    vals = {}
    for x in reversed(chain_states(s)):
        if x.row is not None and x.col is not None: vals[(x.row, x.col)] = x.dp[x.col]
    return vals
def value(vals, r, c):
    """Top row and left column are always 1; other cells are known once worked out."""
    return 1 if r == 0 or c == 0 else vals.get((r, c))
def view(s):
    m, n = s.m, s.n; vals = cell_values(s)
    cur = (s.row, s.col) if s._phase == 'step' and s.row is not None and s.col is not None else None
    arrows = [((cur[0] - 1, cur[1]), cur, 'alt'), ((cur[0], cur[1] - 1), cur, 'info')] if cur else []
    mark = {cur: 'active'} if cur else ({(m - 1, n - 1): 'good'} if s._phase == 'end' else {})
    return [grid('Paths into each cell (top row and left column are 1)', [[value(vals, r, c) for c in range(n)] for r in range(m)],
                 mark=mark, arrows=arrows, rows_head=[f'row {r + 1}' for r in range(m)], cols_head=[f'col {c + 1}' for c in range(n)])]
scene(62, 'fast', view=view, start='for row in range(1,m)',
      plan=['Start from a row of 1s', 'Each cell adds the cell above and the cell to its left', 'The bottom-right cell is the answer'],
      intro=lambda s: f'Every cell is reached from the cell above it or the cell to its left. Fill the grid row by row, so both of those are always known.',
      steps=[step('dp[col]+=dp[col-1]', plan=1, tone='good', title=lambda s: f'Row {s.row + 1}, column {s.col + 1}: {fmt(value(cell_values(s), s.row, s.col))} paths',
                  calc=lambda s: f'{fmt(value(cell_values(s), s.row - 1, s.col))} from above + {fmt(value(cell_values(s), s.row, s.col - 1))} from the left = {fmt(value(cell_values(s), s.row, s.col))}',
                  say='Both neighbours are already final, so their sum is the number of paths into this cell.')],
      facts=lambda s: [('grid', f'{s.m} by {s.n}', 'info')],
      outro=lambda s: f'{s._result} paths. Each cell was worked out once, from two neighbours that were already known.')


# ---------------------------------------------------------------- 72 Edit Distance
example(72, {'word1': 'sea', 'word2': 'eat'}, 2)
def view(s):
    left = lambda w, k: w[k:] or '∅'
    return [tree_of('Each box: letters still to match (first | second word) → edits', s, text=lambda c: f'{left(s.word1, c.i)} | {left(s.word2, c.j)}', limit=22)]
rest_of = lambda w, i: f'"{w[i:]}"' if w[i:] else 'nothing'
scene(72, 'brute', view=view, start='if i==len(word1)', condense=(20, 6),
      plan=['Letters match: move past both, no cost', 'Otherwise try all three edits, keep the cheapest', 'One word used up: insert or delete the rest'],
      intro=lambda s: f'Turn "{s.word1}" into "{s.word2}" with the fewest inserts, deletes and replacements. The direct way: at each mismatch, try all three.',
      steps=[step('if i==len(word1)', plan=2, tone='info', where=lambda s: s._branch, title=lambda s: f'First word used up: {plural(s._ret, "insert")}',
                  say=lambda s: f'Still missing from the second word: {rest_of(s.word2, s.j)}. Each missing letter costs one insert.'),
             step('if j==len(word2)', plan=2, tone='info', where=lambda s: s._branch, title=lambda s: f'Second word used up: {plural(s._ret, "delete")}',
                  say=lambda s: f'Left over in the first word: {rest_of(s.word1, s.i)}. Each leftover letter costs one delete.'),
             step('if word1[i]==word2[j]', plan=0, tone='good', where=lambda s: s._branch, title=lambda s: f'"{s.word1[s.i]}" matches "{s.word2[s.j]}": no cost',
                  say='Equal letters need no edit. The cost here is whatever the two remaining pieces need.'),
             step('return 1+min', plan=1, tone='good', title=lambda s: f'"{s.word1[s.i]}" ≠ "{s.word2[s.j]}": cheapest is {fmt(s._ret)}',
                  calc=lambda s: '1 + min(' + ', '.join(fmt(x) for x in kids(s)) + f') = {fmt(s._ret)}',
                  say=lambda s: f'The three boxes below are: delete "{s.word1[s.i]}", insert "{s.word2[s.j]}", replace one with the other. Each costs 1 plus what is left.')],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'{plural(s._result, "edit")}. It took {len(s._calls) - 1} calls for only {(len(s.word1) + 1) * (len(s.word2) + 1)} possible pairs of positions: the same pairs are solved again and again.')


def grid_view(s):
    m, n = len(s.word1), len(s.word2)
    done = {(0, c) for c in range(n + 1)} | {(r, 0) for r in range(m + 1)}
    for x in chain_states(s):
        # the opening still holds the counters of the two set-up loops, so only real steps count
        if x._phase == 'step': done.add((x.row, x.col))
    rows = [[s.dp[r][c] if (r, c) in done else None for c in range(n + 1)] for r in range(m + 1)]
    if s._phase == 'end': done |= {(r, c) for r in range(m + 1) for c in range(n + 1)}
    cur = (s.row, s.col) if s._phase == 'step' and s.row is not None and s.col is not None else None
    arrows = []
    if cur:
        r, c = cur
        arrows = [((r - 1, c - 1), cur, 'info')]
        if s.word1[r - 1] != s.word2[c - 1]: arrows += [((r - 1, c), cur, 'alt'), ((r, c - 1), cur, 'alt')]
    mark = {cur: 'active'} if cur else ({(m, n): 'good'} if s._phase == 'end' else {})
    return [grid('Cost for each pair of prefixes', rows, mark=mark, arrows=arrows,
                 rows_head=['∅'] + list(s.word1 or ''), cols_head=['∅'] + list(s.word2 or ''))]
scene(72, 'fast', view=grid_view, start='for row in range(1,m+1)',
      plan=['An empty start costs one edit per letter', 'Matching last letters: copy the diagonal', 'Mismatch: 1 + the cheapest neighbour', 'The bottom-right cell is the answer'],
      intro='Answer each pair of beginnings once. A cell holds the edits needed to turn that start of the first word into that start of the second word.',
      steps=[step('dp[row][col]=dp[row-1][col-1]', plan=1, tone='good',
                  title=lambda s: f'"{s.word1[s.row - 1]}" and "{s.word2[s.col - 1]}" match: no edit',
                  calc=lambda s: f'diagonal cell = {fmt(s.dp[s.row][s.col])}',
                  say='The last letters are equal, so no edit is needed here. The cost for the shorter prefixes is already the cost for these.'),
             step('dp[row][col]=1+min', plan=2, tone='info',
                  title=lambda s: f'"{s.word1[s.row - 1]}" ≠ "{s.word2[s.col - 1]}": pay 1 plus the cheapest',
                  calc=lambda s: f'1 + min({fmt(s.dp[s.row - 1][s.col])}, {fmt(s.dp[s.row][s.col - 1])}, {fmt(s.dp[s.row - 1][s.col - 1])}) = {fmt(s.dp[s.row][s.col])}',
                  say='Delete the letter (cell above), insert the other letter (cell to the left), or replace (diagonal). Each costs 1, so keep the smallest of the three.')],
      facts=lambda s: [('compare', f'{s.word1[s.row - 1]} vs {s.word2[s.col - 1]}' if s.row else None, 'info')] if s._phase == 'step' else [],
      outro=lambda s: f'{plural(s._result, "edit")}. Every cell was filled once from cells that were already final, so the bottom-right cell is the answer.')


# ---------------------------------------------------------------- 91 Decode Ways
example(91, {'s': '226106'}, 3)
def view(s):
    return [tree_of('Each box: digits still to decode → number of ways', s, text=lambda c: s.s[c.index:] or 'none left')]
scene(91, 'brute', view=view, start='if index==len(s)',
      plan=['Reached the end, or a zero blocks the way', 'Add the one-digit and two-digit choices'],
      intro='Letters are numbered 1 to 26. At each position, take one digit or two digits as the next letter, and count the ways both choices can finish.',
      steps=[step('if index==len(s)', plan=0, tone='good', where=lambda s: s._branch, title='No digits left: 1 way',
                  say='Every digit is assigned to a letter, so this split is one complete decoding.'),
             step('if s[index]=="0"', plan=0, tone='bad', where=lambda s: s._branch, title=lambda s: f'"{s.s[s.index:]}" starts with 0: 0 ways',
                  say='A 0 cannot be a letter by itself, so no decoding can continue through this position.'),
             step('return count', plan=1, tone='good', title=lambda s: f'"{s.s[s.index:]}": {plural(s._ret, "way")}',
                  calc=lambda s: ' + '.join(fmt(x) for x in kids(s)) + f' = {fmt(s._ret)}' if len(kids(s)) == 2 else f'same as the next position: {fmt(s._ret)}',
                  say=lambda s: f'"{s.s[s.index:s.index + 2]}" is a letter too, so the ways after one digit and after two digits are added.' if len(kids(s)) == 2 else 'Only the first digit can be a letter here, so the count is the same as for what follows it.')],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'{plural(s._result, "way")} to decode "{s.s}". Positions near the end were decoded again for each longer route that reached them.')

def fast_cells(s):
    """Positions whose count is known at this frame, and their values (None = not yet)."""
    n = len(s.s); done = {n} | {x.index for x in chain_states(s) if x.index is not None}
    return [s.dp[k] if k in done else None for k in range(n + 1)]
def view(s):
    n = len(s.s); i = s.index if s._phase != 'end' else None
    arcs = []
    if i is not None and s._phase == 'step' and s.s[i] != '0':
        two = i + 1 < n and 10 <= int(s.s[i:i + 2]) <= 26
        arcs.append((i, i + 1, 'info') if two else (i, i + 1, 'info', '1 digit'))
        if two: arcs.append((i, i + 2, 'alt', '2 digits'))
    return [array('Digits, by position', list(s.s), ptr=[('now', i, 'active')] if i is not None else []),
            array('Ways to finish from each position (blank: not yet)', fast_cells(s), ptr=[('now', i, 'active')] if i is not None else [], arcs=arcs,
                  mark={0: 'good'} if s._phase == 'end' else {})]
scene(91, 'fast', view=view, start='for index in range',
      plan=['A 0 cannot start a letter: 0 ways', 'One digit: copy the ways after it', 'Two digits from 10 to 26: add their ways'],
      intro='Work from the end of the message back to the start. The ways from a position depend only on the positions just after it, so one count per position is enough.',
      steps=[step('if s[index]!="0"', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'"0" at position {s.index}: no ways',
                  say='No letter starts with 0, so this position stays at 0 ways. It can still be used as the second digit of 10 or 20.'),
             step('dp[index]=dp[index+1]', plan=1, tone='good', title=lambda s: f'Position {s.index}: one digit gives {fmt(s.dp[s.index])}',
                  calc=lambda s: f'ways from position {s.index + 1} = {fmt(s.dp[s.index])}',
                  say='Read this letter on its own. Whatever comes after it can then be decoded in the same number of ways.'),
             step('dp[index]+=dp[index+2]', plan=2, tone='good',
                  title=lambda s: f'"{s.s[s.index:s.index + 2]}" is also a letter: add its ways',
                  calc=lambda s: f'{fmt(s.dp[s.index] - s.dp[s.index + 2])} + {fmt(s.dp[s.index + 2])} = {fmt(s.dp[s.index])}',
                  say='The two digits form a letter from 10 to 26, so the position after them adds more ways.')],
      facts=lambda s: [('position', s.index, 'active')] if s._phase == 'step' and s.index is not None else [],
      outro=lambda s: f'{plural(s._result, "way")}. Each position was counted once, from the positions after it.')


# ---------------------------------------------------------------- 139 Word Break
example(139, {'s': 'catsandog', 'wordDict': ['cats', 'dog', 'sand', 'and', 'cat']}, False)
words_at = lambda s, i: ', '.join(f'"{w}"' for w in s.wordDict if s.s.startswith(w, i))
def view(s):
    return [chips('Dictionary', s.wordDict),
            tree_of('Each box: text still to split → possible?', s, text=lambda c: s.s[c.start:] or 'none left', show=lambda v: 'yes' if v else 'no')]
scene(139, 'brute', view=view, start='if start==len(s)',
      plan=['Reached the end: the text is split', 'Try each word that fits here'],
      intro='Split the text into dictionary words from left to right. From each position, try every word that starts there, then ask whether the rest can be split.',
      steps=[step('if start==len(s)', plan=0, tone='good', where=lambda s: s._branch, title='Reached the end of the text',
                  say='Everything before this point was covered by words, so the split is complete.'),
             step('return any', plan=1, tone=lambda s: 'good' if s._ret else 'bad',
                  title=lambda s: f'"{s.s[s.start:]}": ' + ('can be split' if s._ret else 'dead end'),
                  calc=lambda s: 'words that fit here: ' + (words_at(s, s.start) or 'none'),
                  say=lambda s: 'One of the words that fit leaves a rest that can be split.' if s._ret else
                      (f'No word starts "{s.s[s.start:]}", so the text cannot be finished from here.' if not words_at(s, s.start) else 'Every word that fits here ends in a dead end, so this position fails too.'))],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: 'No split exists. The letters "og" at the end were reached and rejected twice, once through each way of getting there.')


def fast_reach(s):
    """yes/no once a position has been reached or passed by the scan; blank = not yet."""
    n = len(s.s); dp = s.dp or []
    if not dp: return [None] * (n + 1)
    if s._phase == 'end': return ['yes' if x else 'no' for x in dp]
    here = s.start if s.start is not None else -1
    return ['yes' if dp[k] else ('no' if k <= here else None) for k in range(n + 1)]
def view(s):
    i = s.start if s._phase == 'step' else None
    used = s._phase == 'step' and s.word is not None and s.s.startswith(s.word, s.start) and bool(s.dp[s.start])
    return [chips('Dictionary', s.wordDict, mark={s.wordDict.index(s.word): 'good'} if used else {}),
            array('Letters of the text', list(s.s), ptr=[('start', i, 'active')] if i is not None and i < len(s.s) else [],
                  window=(i, i + len(s.word) - 1, 'good') if used else None),
            array('Can the text before this position be split?', fast_reach(s), heads=list(range(len(s.s) + 1)), ptr=[('start', i, 'active')] if i is not None else [],
                  mark={i + len(s.word): 'good'} if used else {})]
scene(139, 'fast', view=view, start='for start in range',
      plan=['Skip positions nothing can reach', 'Try each word that fits', 'Mark the position where that word ends'],
      intro='Keep one yes-or-no answer per position: can the text before it be split? A new word may only start at a position marked yes.',
      steps=[step('if not dp[start]', plan=0, tone='bad', where=lambda s: s._branch,
                  title=lambda s: f'Position {s.start}: nothing ends here, skip',
                  say='No split of the earlier letters stops exactly here, so no word may start here.'),
             step('if not dp[start]', plan=1, tone='bad', where=lambda s: not s._branch and not words_at(s, s.start),
                  title=lambda s: f'Position {s.start} is yes, but no word fits',
                  say=lambda s: f'The text can be split up to here, yet no word in the dictionary starts "{s.s[s.start:]}".'),
             step('dp[start+len(word)]=True', plan=2, tone='good',
                  title=lambda s: f'"{s.word}" fits: position {s.start + len(s.word)} is reachable',
                  calc=lambda s: f'letters {s.start} to {s.start + len(s.word) - 1} spell "{s.word}"',
                  say='The text before this word can already be split, and the word comes next, so the text up to its end can be split too.')],
      facts=lambda s: [('position', s.start, 'active')] if s._phase == 'step' else [],
      outro=lambda s: 'The last position is still no, so the text cannot be split. Each position was handled once, with no repeated dead ends.')


# ---------------------------------------------------------------- 198 House Robber
def view(s):
    return [tree_of('Each box: houses still open → best money from them', s, text=lambda c: ' '.join(map(str, s.nums[c.index:])) or '∅', opening=lambda s: ' '.join(map(str, s._args['nums'])))]
scene(198, 'brute', view=view, start='return visit(0)',
      plan=['Past the last house: nothing to gain', 'Try skip and take, keep the larger'],
      intro='Robbing a house rules out the next one. The direct way: at every house try both choices, skip it or take it, and compare the results.',
      steps=[step('if index>=len(nums)', plan=0, tone='info', where=lambda s: first_base(s, lambda c: c.index >= len(s.nums)), title='Past the last house: 0',
                  say='No houses are left, so nothing more can be collected. Every branch that runs off the street ends this way.'),
             step('return max', plan=1, tone='good', title=lambda s: f'Houses {" ".join(map(str, s.nums[s.index:]))}: best is {s._ret}',
                  calc=lambda s: f'max(skip {kids(s)[0]}, take {s.nums[s.index]} + {kids(s)[1]}) = {s._ret}',
                  say=lambda s: 'Taking this house, then jumping past its neighbour, gives more.' if s.nums[s.index] + kids(s)[1] > kids(s)[0] else 'Skipping this house is at least as good as taking it.')],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'{s._result} is the most possible. It took {len(s._calls) - 1} calls for only {len(s.nums)} houses, because the same house is solved from many routes.')

def rob_best(s):
    """Best total up to each house, read from the frames so far."""
    d = {}
    for x in chain_states(s):
        if x.index is not None and x.current is not None and x.index not in d: d[x.index] = x.current
    return [d.get(k) for k in range(len(s.nums))]
def view(s):
    i = s.index if s._phase == 'step' else None
    arcs = ([(i - 1, i, 'alt')] if i is not None and i >= 1 else []) + ([(i - 2, i, 'info', f'take +{s.nums[i]}')] if i is not None and i >= 2 else [])
    return [array('Money in each house', s.nums, ptr=[('house', i, 'active')]),
            array('Best total using the houses up to here', rob_best(s), ptr=[('now', i, 'active')], arcs=arcs,
                  mark={len(s.nums) - 1: 'good'} if s._phase == 'end' else {})]
scene(198, 'fast', view=view, start='for index',
      plan=['At each house: skip it or take it', 'Take: add it to the best from two houses back', 'Only the last two totals are needed'],
      intro='The best total up to a house has only two options: the total up to the previous house, or this house plus the total from two houses back.',
      steps=[step('current=max', plan=lambda s: 1 if s.two_back + s.number > s.previous else 0, tone='good',
                  title=lambda s: f'House {s.index}: ' + (f'take it, total {s.current}' if s.two_back + s.number > s.previous else f'skip it, total stays {s.current}'),
                  calc=lambda s: f'max(skip {s.previous}, take {s.two_back} + {s.number}) = {s.current}',
                  say=lambda s: 'The first house has no earlier choice to compete with.' if s.index == 0 else
                      (f'Taking {s.number} on top of {s.two_back} beats keeping {s.previous}.' if s.two_back + s.number > s.previous else f'Keeping {s.previous} is at least as good as {s.two_back} plus {s.number}.'))],
      facts=lambda s: [('skip', s.previous, 'alt'), ('take', s.two_back + s.number, 'info')] if s._phase == 'step' else [],
      outro=lambda s: f'{s._result}. Each house was decided once from the two totals before it, so only two numbers ever had to be stored.')


# ---------------------------------------------------------------- 300 Longest Increasing Subsequence
def lis_dp(s):
    n = len(s.nums); r = s.right
    if s.dp is None: return [None] * n
    if s._phase == 'end': return s.dp
    return [s.dp[k] if r is not None and k <= r else None for k in range(n)]
def view(s):
    step_ = s._phase == 'step'; l, r = (s.left, s.right) if step_ else (None, None)
    smaller = step_ and s.nums[l] < s.nums[r]
    return [array('Numbers', s.nums, ptr=[('from', l, 'info'), ('to', r, 'active')], arcs=[(l, r, 'good' if smaller else 'bad')] if step_ else []),
            array('Longest increasing run that ends at each number', lis_dp(s), ptr=[('from', l, 'info'), ('to', r, 'active')],
                  mark={i: 'good' for i, v in enumerate(s.dp) if v == max(s.dp)} if s._phase == 'end' else {})]
lis_say = lambda s: (f'{s.nums[s.left]} is smaller, so {s.nums[s.right]} can follow its run of {s.dp[s.left]}.' if s.nums[s.left] < s.nums[s.right]
                     else f'{s.nums[s.left]} is not smaller than {s.nums[s.right]}, so {s.nums[s.right]} cannot follow it.')
scene(300, 'brute', view=view, start='for right',
      plan=['Choose where a run ends', 'Look at every earlier number', 'Smaller? It can be extended by one'],
      intro='A run may skip numbers but must keep rising. For each number, find the longest run that ends with it by checking every earlier number.',
      steps=[step('dp[right]=max', plan=2, tone='good', title=lambda s: f'{s.nums[s.left]} → {s.nums[s.right]}: run of {s.dp[s.right]}',
                  calc=lambda s: f'best for {s.nums[s.right]} = max(current, {s.dp[s.left]} + 1) = {s.dp[s.right]}', say=lis_say),
             step('if nums[left]<nums[right]', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'{s.nums[s.left]} cannot come before {s.nums[s.right]}', say=lis_say)],
      facts=lambda s: [('longest so far', max(x for x in lis_dp(s) if x is not None), 'good')] if s._phase == 'step' else [],
      outro=lambda s: f'The longest rising run has {s._result} numbers. Every number was compared with every earlier one.')

def view(s):
    n = len(s.nums); i = s.index if s._phase == 'step' else None
    tails = list(s.tails or [])
    return [array('Numbers, read left to right', s.nums, ptr=[('now', i, 'active')], mark={k: 'dim' for k in range(i or 0)}),
            array('Smallest possible last number for each run length', tails + [None] * (n - len(tails)), heads=[f'len {k + 1}' for k in range(n)],
                  ptr=[('new', s.position, 'good')] if i is not None else [], mark={s.position: 'good'} if i is not None else {})]
scene(300, 'fast', view=view, start='for index',
      plan=['Find the first stored end that is not smaller', 'None: the longest run grows by one', 'Otherwise replace it with the smaller end'],
      intro='For each run length, remember only the smallest number such a run can end with. A smaller end is easier to extend, so it is always the better one.',
      steps=[step('tails.append', plan=1, tone='good', title=lambda s: f'{s.number} extends the longest run to {len(s.tails)}',
                  say=lambda s: f'No run has been stored yet, so {s.number} starts one.' if len(s.tails) == 1 else f'{s.number} is larger than every stored end, including {s.tails[-2]}, so it makes a run one longer.'),
             step('tails[position]=number', plan=2, tone='move', title=lambda s: f'{s.number} is a better end for length {s.position + 1}',
                  calc=lambda s: f'{s._prev.tails[s.position]} → {s.number}',
                  say=lambda s: f'A run of length {s.position + 1} can now end in {s.number} instead of {s._prev.tails[s.position]}. The longest length does not change.')],
      facts=lambda s: [('longest so far', len(s.tails or []), 'good')],
      outro=lambda s: f'{s._result} lengths were reached, so the answer is {s._result}. The stored ends are not necessarily one real run; only how many there are matters.')


# ---------------------------------------------------------------- 322 Coin Change
def coin_tree(s):
    ok = [c for c in s._calls if c.remaining is None or c.remaining >= 0]
    return tree_of('Each box: amount still to pay → fewest coins for it', s.clone(_calls=ok), text=lambda c: str(c.remaining), opening=lambda s: str(s._args['amount']))
coins_fmt = lambda v: '∞' if v == float('inf') else fmt(v)
def view(s):
    return [chips('Coin values (unlimited)', s.coins), coin_tree(s)]
scene(322, 'brute', view=view, start='answer=visit',
      plan=['Amount 0 needs no coins', 'Try every coin that fits, keep the fewest'],
      intro=lambda s: f'Pay {s.amount} with as few coins as possible. Always grabbing the largest coin gives 4 + 1 + 1, so instead try every coin as the next one.',
      steps=[step('if remaining==0', plan=0, tone='good', where=lambda s: first_base(s, lambda c: c.remaining == 0), title='Nothing left to pay: 0 coins',
                  say='This route of coins adds up exactly. The coins used to get here are counted on the way back up.'),
             step('return 1+min', plan=1, tone='good', title=lambda s: f'Amount {s.remaining}: {plural(s._ret, "coin")}',
                  calc=lambda s: '1 + min(' + ', '.join(coins_fmt(x) for x in kids(s)[:sum(c <= s.remaining for c in s.coins)]) + f') = {s._ret}',
                  say='One coin is spent now, plus the cheapest way to pay what remains. Coins larger than the amount are left out.')],
      facts=lambda s: [('target', s.amount, 'alt'), ('calls drawn', sum(1 for c in s._calls if c.id and c.remaining >= 0), 'info')],
      outro=lambda s: f'{plural(s._result, "coin")} (3 + 3). Small amounts such as 2 were solved again in several branches.')

def view(s):
    a = s.amount; t = s.total if s._phase == 'step' else None
    dp = s.dp or []
    top = a if s._phase == 'end' else (t if t is not None else 0)
    vals = [coins_fmt(dp[k]) if dp and k <= top else None for k in range(a + 1)]
    return [chips('Coin values', s.coins, mark={s.coins.index(s.coin): 'active'} if t is not None else {}),
            array('Fewest coins for each amount (∞: none found yet)', vals, heads=list(range(a + 1)), ptr=[('now', t, 'active')],
                  arcs=[(t - s.coin, t, 'info', f'+{s.coin}')] if t is not None else [],
                  mark={a: 'good'} if s._phase == 'end' else ({t - s.coin: 'info'} if t is not None else {}))]
scene(322, 'fast', view=view, start='for total',
      plan=['Amount 0 needs no coins', 'For each amount, try each coin as the last one', 'Keep the fewest'],
      intro='Solve small amounts first. If the last coin has value c, the rest is the amount minus c, and its best answer is already stored.',
      steps=[step('dp[total]=min', plan=2, tone=lambda s: 'good' if s.dp[s.total] == 1 + s.dp[s.total - s.coin] else 'info',
                  title=lambda s: f'Amount {s.total}, last coin {s.coin}',
                  calc=lambda s: f'1 + best for {s.total - s.coin} = {1 + s.dp[s.total - s.coin]}  →  keep {s.dp[s.total]}',
                  say=lambda s: f'This is the best choice seen for {s.total}: {plural(s.dp[s.total], "coin")}.' if s.dp[s.total] == 1 + s.dp[s.total - s.coin] else f'That is worse than the {plural(s.dp[s.total], "coin")} already found, so nothing changes.')],
      facts=lambda s: [('last coin', s.coin, 'active')] if s._phase == 'step' else [],
      outro=lambda s: f'{plural(s._result, "coin")} for {s.amount}. Each amount was worked out once from smaller amounts.')


# ---------------------------------------------------------------- 416 Partition Equal Subset Sum
example(416, {'nums': [2, 7, 3, 4, 6]}, True)
def view(s):
    on = lambda i: s.mask is not None and s.mask >> i & 1
    live = s._phase == 'step'
    return [array('Numbers: the switched-on ones form one half', s.nums, index=False, heads=['on' if (live or s._phase == 'end' and s._result) and on(i) else 'off' for i in range(len(s.nums))],
                  mark={i: ('good' if s.selected == s.total // 2 else 'info') if on(i) else 'dim' for i in range(len(s.nums))} if live else
                       {i: 'good' for i in range(len(s.nums)) if on(i)} if s._phase == 'end' and s._result else {})]
scene(416, 'brute', view=view, start='for mask',
      plan=['Each half must reach half the total', 'Try the next set of numbers', 'Stop when a set sums to half'],
      intro=lambda s: f'The total is {sum(s.nums)}, so each part must sum to {sum(s.nums) // 2}. Find one set with that sum and the rest automatically matches. Try every set.',
      steps=[step('if selected==total//2', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Sum {s.selected}: ' + ('half found' if s._branch else 'not half'),
                  calc=lambda s: (' + '.join(str(x) for i, x in enumerate(s.nums) if s.mask >> i & 1) or 'no numbers') + f' = {s.selected}',
                  say=lambda s: f'This set makes {s.selected}, and the numbers left over also make {s.total - s.selected}.' if s._branch else f'{s.selected} is {"below" if s.selected < s.total // 2 else "above"} {s.total // 2}. Flip the switches to the next combination.')],
      facts=lambda s: [('half needed', sum(s.nums) // 2, 'alt'), ('sets tried', s._n - (s._phase == 'end'))],
      outro=lambda s: f'True: an equal split exists. Up to {2 ** len(s.nums)} sets may need to be summed, and the number doubles with each extra item.')

def sub_new(s): return s._phase == 'step' and s.subtotal is not None and s.dp[s.subtotal] and s._prev is not None and s._prev.dp is not None and not s._prev.dp[s.subtotal]
def view(s):
    t = sum(s.nums) // 2; new = sub_new(s)
    i = None
    if s._phase == 'step' and s.number is not None: i = s.nums.index(s.number)
    dp = s.dp or []
    return [array('Numbers, used one at a time', s.nums, index=False, ptr=[('adding', i, 'active')], mark={k: 'done' for k in range(i or 0)}),
            array('Can this sum be made?', ['yes' if x else 'no' for x in dp] if dp else [None] * (t + 1), heads=list(range(t + 1)),
                  arcs=[(s.subtotal - s.number, s.subtotal, 'good', f'+{s.number}')] if new else [],
                  mark={**{k: 'info' for k, x in enumerate(dp) if x}, **({s.subtotal: 'good'} if new else {}), **({t: 'good'} if s._phase == 'end' and s._result else {})})]
scene(416, 'fast', view=view, start='for number',
      plan=['Only sum 0 is possible at first', 'Take the next number', 'Add it to every sum already possible'],
      intro=lambda s: f'Different sets often give the same sum, so remember only which sums are possible. The question becomes: can {sum(s.nums) // 2} be made?',
      steps=[step('for number in nums', plan=1, tone='info', title=lambda s: f'Now offer the number {s.number}',
                  say=lambda s: f'Every sum already marked yes can grow by {s.number}. Sums are updated from high to low, so {s.number} is used only once.', where=lambda s: s._branch),
             step('dp[subtotal]=dp[subtotal] or', plan=2, tone='good', where=sub_new,
                  title=lambda s: f'Sum {s.subtotal} is now possible',
                  calc=lambda s: f'{s.subtotal - s.number} + {s.number} = {s.subtotal}',
                  say=lambda s: f'{s.subtotal - s.number} could be made without {s.number}, so adding it makes {s.subtotal}.' + (' That is half of the total.' if s.subtotal == s.target else ''))],
      facts=lambda s: [('target sum', sum(s.nums) // 2, 'alt')],
      outro=lambda s: f'{sum(s.nums) // 2} can be made, so the answer is True. Each number updated one row of {sum(s.nums) // 2 + 1} yes/no cells instead of doubling the sets.')


# ---------------------------------------------------------------- 494 Target Sum
example(494, {'nums': [1, 2, 1], 'target': 2}, 2)
signed = lambda v: f'+{v}' if v > 0 else fmt(v)
def view(s):
    i = s.index if s._phase == 'step' else None
    return [array('Numbers: each gets a plus or a minus', s.nums, ptr=[('sign next', i, 'active')] if i is not None and i < len(s.nums) else [], mark={k: 'done' for k in range(i or 0)}),
            tree_of('Each box: running total → sign choices below that hit the target', s, text=lambda c: fmt(c.total), opening=lambda s: '0')]
scene(494, 'brute', view=view, start='return visit(0,0)',
      plan=['All signs chosen: does the total match?', 'Add the ways for plus and for minus'],
      intro=lambda s: f'Put + or − in front of every number so the result is {s.target}. Count the sign choices by trying both signs at every number.',
      steps=[step('if index==len(nums)', plan=0, tone=lambda s: 'good' if s._ret else 'bad', where=lambda s: s._branch,
                  title=lambda s: f'Total {fmt(s.total)}: ' + ('counts as 1' if s._ret else 'counts as 0'),
                  say=lambda s: f'Every number has a sign and the total is {fmt(s.total)}, ' + ('which is the target.' if s._ret else f'not {fmt(s.target)}.')),
             step('return visit(index+1', plan=1, tone='info', title=lambda s: f'Total {fmt(s.total)} at position {s.index}: {plural(s._ret, "way")}',
                  calc=lambda s: f'plus side {kids(s)[0]} + minus side {kids(s)[1]} = {s._ret}',
                  say=lambda s: f'The left branch added {s.nums[s.index]}, the right branch subtracted it. Their counts are added.')],
      facts=lambda s: [('target', s.target, 'alt'), ('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'{plural(s._result, "way")}. All {2 ** len(s.nums)} sign patterns were walked one by one, even where two routes had the same total.')

def view(s):
    live = s._phase == 'step'
    # every processed number doubles the sign patterns counted, which gives how many are done
    k = sum(s.counts.values()).bit_length() - 1 if live else None
    before = (s.counts or {0: 1}) if s._phase != 'end' else {}
    after = s.following if live else s.counts if s._phase == 'end' else {}
    changed = None
    if live:
        old = s._prev.following if s._prev is not None and s._prev._phase == 'step' and s._prev.counts == s.counts else {}
        changed = next((t for t, c in s.following.items() if (old or {}).get(t) != c), None)
    used = {total: 'active'} if live and (total := s.total) is not None else {}
    return [array('Numbers', s.nums, ptr=[('adding', k, 'active')], mark={j: 'done' for j in range(k or 0)}),
            mapping('Total → ways, before this number', before, mark=used, side=False),
            mapping('Total → ways, after this number', after, mark={s.target: 'good'} if s._phase == 'end' else {changed: 'good'} if changed is not None else {}, side=False)]
scene(494, 'fast', view=view, start='for number',
      plan=['Start with total 0, made one way', 'Push every count to total + number', 'Push every count to total − number'],
      intro='Many sign patterns reach the same total. Instead of walking each one, keep one count per total and update all counts with each number.',
      steps=[step('following[total+number]', plan=1, tone='move', title=lambda s: f'{fmt(s.total)} + {s.number} = {fmt(s.total + s.number)}',
                  calc=lambda s: f'ways for {fmt(s.total + s.number)} is now {s.following[s.total + s.number]}',
                  say=lambda s: f'Another route already reached {fmt(s.total + s.number)}, so the two counts are added together.' if s.following[s.total + s.number] > s.count else
                      f'{"The one way" if s.count == 1 else f"All {s.count} ways"} of making {fmt(s.total)} can add {s.number}.'),
             step('following[total-number]', plan=2, tone='move', title=lambda s: f'{fmt(s.total)} − {s.number} = {fmt(s.total - s.number)}',
                  calc=lambda s: f'ways for {fmt(s.total - s.number)} is now {s.following[s.total - s.number]}',
                  say=lambda s: f'Another route already reached {fmt(s.total - s.number)}, so the two counts are added together.' if s.following[s.total - s.number] > s.count else
                      f'{"That one way" if s.count == 1 else f"Those {s.count} ways"} can subtract {s.number} instead.')],
      facts=lambda s: [('target', s.target, 'alt')],
      outro=lambda s: f'{plural(s._result, "way")} make {s.target}. The work grew with the number of different totals, not with every sign pattern.')


# ---------------------------------------------------------------- 516 Longest Palindromic Subsequence
example(516, {'s': 'abcab'}, 3)
def view(s):
    return [tree_of('Each box: stretch of text → longest palindrome inside', s, text=lambda c: s.s[c.left:c.right + 1] or 'empty', opening=lambda s: s._args['s'])]
scene(516, 'brute', view=view, start='return visit(0',
      plan=['Empty or one letter: length 0 or 1', 'Ends match: use both, solve the inside', 'Ends differ: drop one end or the other'],
      intro='A palindrome may skip letters. Look at the two ends of a stretch: either both can be used, or at least one of them must be left out.',
      steps=[step('if left>right', plan=0, tone='info', where=lambda s: s._branch, title='Nothing left inside: 0', say='The two chosen letters were neighbours, so there is nothing between them.'),
             step('if left==right', plan=0, tone='info', where=lambda s: s._branch, title=lambda s: f'One letter "{s.s[s.left]}": length 1', say='A single letter is a palindrome by itself.'),
             step('if s[left]==s[right]', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'Both ends are "{s.s[s.left]}": length {s._ret}',
                  calc=lambda s: f'2 + {kids(s)[0]} = {s._ret}', say='Matching ends wrap around the best palindrome found between them.'),
             step('return max', plan=2, tone='info', title=lambda s: f'"{s.s[s.left]}" ≠ "{s.s[s.right]}": keep {s._ret}',
                  calc=lambda s: f'max({kids(s)[0]}, {kids(s)[1]}) = {s._ret}', say='Different ends cannot both be used. Try without the left one, then without the right one.')],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'Length {s._result}. Dropping ends in different orders reaches the same stretch again: the single letter at position 2 was solved twice.')

def lps_cell(s):
    """Stretch filled at this frame. Right keeps an old value when a new row starts, but that cell is still empty."""
    l, r = s.left, s.right
    return (l, r) if r is not None and r > l and s.dp[l][r] else (l, l)
def lps_known(s):
    d = set()
    for x in chain_states(s):
        if x._phase == 'step': d |= {lps_cell(x), (x.left, x.left)}
    return d
def view(s):
    n = len(s.s); known = lps_known(s); live = s._phase == 'step'
    dp = s.dp
    rows = [[dp[r][c] if (r, c) in known else None for c in range(n)] for r in range(n)] if dp else [[None] * n for _ in range(n)]
    cur = None; arrows = []; mark = {}
    if live:
        cur = l, r = lps_cell(s)
        if r > l:
            if s.s[l] == s.s[r]:
                if r - l > 1: arrows = [((l + 1, r - 1), cur, 'good')]
            else: arrows = [((l + 1, r), cur, 'alt'), ((l, r - 1), cur, 'info')]
        mark = {cur: 'active'}
    if s._phase == 'end': mark = {(0, n - 1): 'good'}
    return [
            grid('Longest palindrome from row position to column position', rows, mark=mark, arrows=arrows,
                 rows_head=[f'{c} {i}' for i, c in enumerate(s.s)], cols_head=[f'{c} {i}' for i, c in enumerate(s.s)])]
scene(516, 'fast', view=view, start='for left',
      plan=['One letter: length 1', 'Ends match: 2 + the inside', 'Ends differ: best after dropping one end'],
      intro='Store one answer per stretch. Every stretch depends only on shorter ones, so fill the table from the last starting letter back to the first.',
      steps=[step('dp[left][left]=1', plan=0, tone='info', title=lambda s: f'Single letter "{s.s[s.left]}": 1', say='One letter reads the same both ways. Start the row for this starting position here.'),
             step('dp[left][right]=2+', plan=1, tone='good', title=lambda s: f'Ends "{s.s[s.left]}" match: {s.dp[s.left][s.right]}',
                  calc=lambda s: f'2 + {s.dp[s.left][s.right] - 2} = {s.dp[s.left][s.right]}', say='Use both ends and add the stored answer for the letters between them (the diagonal cell).'),
             step('dp[left][right]=max', plan=2, tone='info', title=lambda s: f'"{s.s[s.left]}" ≠ "{s.s[s.right]}": keep {s.dp[s.left][s.right]}',
                  calc=lambda s: f'max({s.dp[s.left + 1][s.right]}, {s.dp[s.left][s.right - 1]}) = {s.dp[s.left][s.right]}',
                  say='One end has to go: the cell below drops the left letter, the cell to the left drops the right letter.')],
      facts=lambda s: [('stretch', f'"{s.s[s.left:lps_cell(s)[1] + 1]}"', 'active')] if s._phase == 'step' else [],
      outro=lambda s: f'Length {s._result}, read from the top-right cell. Each stretch was solved exactly once.')


# ---------------------------------------------------------------- 55 Jump Game
def jump_view(s, pos, arcs, window=None, mark=None):
    return array('Longest jump allowed from each position', s.nums, ptr=pos, arcs=arcs, window=window, mark=mark)
def view(s):
    i = s.index if s._phase == 'step' else None
    jump = s.jump if i is not None and s.jump and s.jump <= s.nums[i] else None
    dead = {c.index for c in s._calls if c.id and c.done and c.ret is False}
    if i is not None and s._ret is False: dead.add(i)
    return [jump_view(s, [('at', i, 'active')], [], mark={k: 'bad' for k in dead}),
            tree_of('Each box: a position → can the end be reached from it?', s, text=lambda c: f'at {c.index}', show=lambda v: 'yes' if v else 'no', opening=lambda s: 'at 0')]
scene(55, 'brute', view=view, start='return visit(0)',
      plan=['At or past the last position: success', 'Try every jump length from here', 'All of them fail: dead end'],
      intro='Start at position 0. A number says how far one jump may go. The direct way: try every jump length, and from each landing spot try again.',
      steps=[step('if index>=len(nums)-1', plan=0, tone='good', where=lambda s: s._branch, title='The last position is reached', say='The end is reachable along this route.'),
             step('return False', plan=2, tone='bad', title=lambda s: f'Position {s.index} is a dead end',
                  say=lambda s: f'The number here is 0, so no jump can leave it.' if not s.nums[s.index] else 'Its only jump, one step ahead, led to a dead end.' if s.nums[s.index] == 1 else f'Every jump of length 1 to {s.nums[s.index]} from here led to a dead end.')],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'The end cannot be reached. Position {max(set(c.index for c in s._calls if c.id), key=[c.index for c in s._calls if c.id].count)} was explored again on several routes, though it failed the first time.')

def view(s):
    i = s.index if s._phase == 'step' else None
    far = s.farthest
    n = len(s.nums)
    return [jump_view(s, [('here', i, 'active'), ('farthest', min(far, n - 1) if far is not None else None, 'good')],
                      [(i, min(i + s.number, n - 1), 'info', f'+{s.number}')] if i is not None and s.number and i <= far else [],
                      window=(0, min(far, n - 1), 'good') if far is not None else None)]
scene(55, 'fast', view=view, start='for index',
      plan=['Walk forward while the position is reachable', 'Stretch the farthest reachable position', 'A position beyond it cannot be reached'],
      intro='Every position up to the farthest one reached so far can also be reached, by jumping shorter. So one number, the farthest reach, is enough.',
      steps=[step('farthest=max', plan=1, tone=lambda s: 'good' if s.index + s.number > s._prev.farthest else 'info',
                  title=lambda s: f'From {s.index}: ' + (f'reach grows to {s.farthest}' if s.index + s.number > (s._prev.farthest or 0) else f'reach stays {s.farthest}'),
                  calc=lambda s: f'max({s._prev.farthest or 0}, {s.index} + {s.number}) = {s.farthest}',
                  say=lambda s: f'From here a jump can get to position {s.index + s.number} at most.' if s.number else 'This position allows no jump at all, so it cannot push the reach any further.'),
             step('if index>farthest', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Position {s.index} is out of reach',
                  say=lambda s: f'Nothing before it jumps past position {s.farthest}, so the walk cannot continue.')],
      facts=lambda s: [('farthest reach', s.farthest, 'good'), ('end at', len(s.nums) - 1, 'alt')],
      outro=lambda s: 'False. One pass settled it, without trying any route twice.')


# ---------------------------------------------------------------- 122 Best Time to Buy and Sell Stock II
example(122, {'prices': [1, 5, 3, 6, 4]}, 7)
money = lambda v: '−∞' if v == float('-inf') else fmt(v)
def view(s):
    live = s._phase == 'step'
    d = s.day if live else None
    return [chips('Price on day 0, 1, 2, …', s.prices, mark={d: 'active'} if d is not None and d < len(s.prices) else {}),
            tree_of('Each box: day, holding (H) or free (F) → best money from there', s, text=lambda c: f'{c.day}{"H" if c.holding else "F"}', show=money, limit=12, opening=lambda s: '0F')]
scene(122, 'brute', view=view, start='return visit(0',
      plan=['No days left: a share still held is worthless', 'Holding: keep it or sell today', 'Free: wait or buy today'],
      intro='Each day there is a choice: buy or wait when free, sell or keep when holding one share. The direct way follows every possible sequence of choices.',
      condense=(16, 8),
      steps=[step('if day==len(prices)', plan=0, tone=lambda s: 'bad' if s.holding else 'info', where=lambda s: s._branch,
                  title=lambda s: 'Ended still holding: rejected' if s.holding else 'Ended free: 0 more',
                  say=lambda s: 'The share was never sold, so this sequence is ruled out with minus infinity.' if s.holding else 'No days are left and nothing is held.'),
             step('if holding:return max', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'Day {s.day}, holding: {money(s._ret)}',
                  calc=lambda s: f'max(keep {money(kids(s)[0])}, sell {s.prices[s.day]} + {money(kids(s)[1])}) = {money(s._ret)}',
                  say=lambda s: 'Selling today beats keeping the share: the price is added to what can still be earned while free.' if s.prices[s.day] + kids(s)[1] > kids(s)[0] else 'Keeping the share is at least as good as selling it today.'),
             step('return max(visit(day+1,False)', plan=2, tone='good', title=lambda s: f'Day {s.day}, free: {money(s._ret)}',
                  calc=lambda s: f'max(wait {money(kids(s)[0])}, buy −{s.prices[s.day]} + {money(kids(s)[1])}) = {money(s._ret)}',
                  say=lambda s: 'Buying today wins: pay the price now, then continue while holding.' if kids(s)[1] - s.prices[s.day] > kids(s)[0] else 'Waiting is at least as good as buying today.')],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'Best profit {s._result}. It took {len(s._calls) - 1} calls for {len(s.prices)} days, and each extra day doubles them.')

def view(s):
    d = s.day if s._phase == 'step' else None
    return [bars('Price on each day (green pair: a rise that is collected)', s.prices, ptr=[('yesterday', d - 1 if d else None, 'info'), ('today', d, 'active')],
                 mark={} if d is None else ({d - 1: 'good', d: 'good'} if s.prices[d] > s.prices[d - 1] else {d - 1: 'bad', d: 'bad'}))]
scene(122, 'fast', view=view, start='for day',
      plan=['Look at each pair of neighbouring days', 'Price rose: collect the rise', 'Price fell: collect nothing'],
      intro='Any long climb equals the sum of its daily rises, and a fall can always be skipped. So just add up every rise from one day to the next.',
      steps=[step('profit+=max', plan=lambda s: 1 if s.prices[s.day] > s.prices[s.day - 1] else 2, tone=lambda s: 'good' if s.prices[s.day] > s.prices[s.day - 1] else 'bad',
                  title=lambda s: f'Day {s.day}: ' + (f'rise of {s.prices[s.day] - s.prices[s.day - 1]}' if s.prices[s.day] > s.prices[s.day - 1] else 'price fell'),
                  calc=lambda s: f'{s.prices[s.day]} − {s.prices[s.day - 1]} = {fmt(s.prices[s.day] - s.prices[s.day - 1])}  →  total {s.profit}',
                  say=lambda s: f'Buy at {s.prices[s.day - 1]} yesterday and sell at {s.prices[s.day]} today.' if s.prices[s.day] > s.prices[s.day - 1] else 'Holding through this drop would lose money, so be out of the market for it.')],
      facts=lambda s: [('profit', s.profit, 'good')],
      outro=lambda s: f'Profit {s._result}: exactly the sum of all the rises, found in one pass.')


# ---------------------------------------------------------------- 621 Task Scheduler
example(621, {'tasks': ['A', 'A', 'A', 'B', 'B', 'B', 'C'], 'n': 2}, 8)
def timeline(s):
    """Task run in each time unit so far; a dash is an idle unit."""
    slots = {}
    for x in chain_states(s):
        # a unit ran a task exactly when the remaining counts changed
        if x._phase == 'step' and x._prev is not None and x.counts != x._prev.counts: slots[x.time - 1] = x.task
    return [slots.get(t, 'idle') for t in range(s.time or 0)]
def view(s):
    line = timeline(s)
    return [array('What runs in each time unit', line, mark={i: 'dim' for i, t in enumerate(line) if t == 'idle'}),
            mapping('Copies still to run', s.counts or {}, mark={s.task: 'good'} if s._phase == 'step' and s._prev is not None and s._prev.counts != s.counts else {}, side=True),
            mapping('Earliest time each may run again', s.ready or {}, side=True)]
scene(621, 'brute', view=view, start='while any',
      plan=['See which tasks are off cooldown', 'Run the one with the most copies left', 'None ready: wait idle'],
      intro=lambda s: f'Two copies of the same task need at least {s.n} time units between them. Simulate the clock: at each unit run a ready task, favouring the one with most left.',
      steps=[step('time+=1', plan=1, tone='good', title=lambda s: f'Time {s.time - 1}: run {s.task}',
                  say=lambda s: f'{s.task} may next run at time {s.ready[s.task]}.' if s.counts[s.task] else f'That was the last {s.task}.'),
             step('time=min', plan=2, tone='bad', title=lambda s: f'Nothing ready: idle until {s.time}',
                  say='Every task with copies left is still cooling down, so the processor has to wait.')],
      facts=lambda s: [('time used', s.time or 0, 'info'), ('cooldown', s.n, 'alt')],
      outro=lambda s: f'{s._result} time units. The clock was walked one unit at a time, rescanning the tasks at every step.')

def frame_rows(s, stage_no):
    """Frame of most-frequent copies, then the other tasks poured into the gaps."""
    counts = {}
    for t in s.tasks: counts[t] = counts.get(t, 0) + 1
    top = max(counts.values()); width = s.n + 1
    heavy = [t for t in counts if counts[t] == top]
    rows = [[None] * width for _ in range(top)]
    if stage_no >= 1:
        for c, t in enumerate(heavy[:width]):
            for r in range(top): rows[r][c] = t
    if stage_no >= 2:
        rest = [t for t in counts if t not in heavy for _ in range(counts[t])]
        for c in range(len(heavy), width):
            for r in range(top - 1):
                if rest: rows[r][c] = rest.pop(0)
    if stage_no >= 3:
        for r in range(top - 1):
            for c in range(width):
                if rows[r][c] is None: rows[r][c] = 'idle'
        for c in range(width):
            if rows[top - 1][c] is None: rows[top - 1][c] = ''
    return rows
def view(s):
    k = 3 if s._phase == 'end' else (0 if s._phase == 'start' or s.tied is None else 1 if s.frame is None else (2 if s._sub == 0 else 3) if s._sub is not None else 1)
    counts = {}
    for t in s.tasks: counts[t] = counts.get(t, 0) + 1
    rows = frame_rows(s, k)
    return [chips('Tasks to run', s.tasks),
            grid('Each row is one cooldown block, read left to right', rows, mark={(r, c): 'dim' for r, row in enumerate(rows) for c, x in enumerate(row) if x in ('idle', '')}, axis=False),
            mapping('How often each occurs', counts if s._phase != 'start' else {}, mark={t: 'active' for t, v in counts.items() if s.maximum == v}, side=True)]
scene(621, 'fast', view=view, start='maximum=max',
      plan=['Find the most frequent task', 'Its copies set up blocks of cooldown + 1', 'Fill the gaps with the other tasks', 'Never shorter than the number of tasks'],
      intro=lambda s: f'No clock is needed. The most frequent task forces the shape: its copies must sit at least {s.n + 1} units apart.',
      steps=[step('maximum=max', plan=0, tone='info', title=lambda s: f'Highest count is {s.maximum}', say='These copies are the hardest to space out, so they decide the length.'),
             step('frame=', plan=1, tone='move', title=lambda s: f'Blocks need {s.frame} units',
                  calc=lambda s: f'({s.maximum} − 1) × ({s.n} + 1) + {s.tied} = {s.frame}',
                  say=lambda s: f'{s.maximum - 1} full blocks of {s.n + 1}, then one last block holding only the {s.tied} task{"s" if s.tied > 1 else ""} with the highest count.'),
             step('return max', plan=lambda s: 2 if s._sub == 0 else 3, tone='good', before=True, expand=lambda s: range(2),
                  title=lambda s: 'Pour the other tasks into the gaps' if s._sub == 0 else 'Compare with the number of tasks',
                  calc=lambda s: None if s._sub == 0 else f'max({len(s.tasks)}, {s.frame}) = {max(len(s.tasks), s.frame)}',
                  say=lambda s: 'The other tasks fit inside the existing blocks, so they cost no extra time.' if s._sub == 0 else
                      f'Gaps left over become idle time. With many different tasks there would be no gaps, and the answer would simply be the {len(s.tasks)} tasks.')],
      facts=lambda s: [('cooldown', s.n, 'alt'), ('tasks', len(s.tasks))],
      outro=lambda s: f'{s._result} time units, found by counting alone without simulating a single tick.')


# ---------------------------------------------------------------- 208 Implement Trie
example(208, {'operations': [['insert', 'car'], ['insert', 'cat'], ['search', 'ca'], ['startsWith', 'ca'], ['search', 'cow'], ['search', 'cat']]}, [None, None, False, True, False, True])
OPNAME = {'insert': 'add', 'search': 'find word', 'startsWith': 'find prefix'}
op_items = lambda s: [f'{OPNAME[a]} "{w}"' for a, w in s.operations]
shown = lambda v: '' if v is None else 'yes' if v else 'no'
def view(s):
    n = len(s.results or []) - 1
    return [ops('Operations, in order', op_items(s), current=n if s._phase == 'step' else None, results=[shown(x) or None for x in s.results or []]),
            chips('Stored words', s.words or [])]
scene(208, 'brute', view=view, start='for action,word',
      plan=['Insert: put the whole word in a set', 'Search: look for that exact word', 'Prefix: test every stored word'],
      intro='The simplest store is a set of whole words. Exact lookups are easy, but the set knows nothing about how words begin.',
      steps=[step('words.add', plan=0, tone='move', title=lambda s: f'Add "{s.word}"', say='The word is stored as one indivisible item.'),
             step('elif action=="search"', plan=1, tone=lambda s: 'good' if s.results[-1] else 'bad', where=lambda s: s._branch,
                  title=lambda s: f'Find word "{s.word}": {shown(s.results[-1])}',
                  say=lambda s: 'That exact word is in the set.' if s.results[-1] else f'No stored word is exactly "{s.word}". Being the start of one does not count.'),
             step('else:results.append(any', plan=2, tone=lambda s: 'good' if s.results[-1] else 'bad',
                  title=lambda s: f'Find prefix "{s.word}": {shown(s.results[-1])}',
                  say=lambda s: f'The stored words are checked one after another for starting with "{s.word}". With many words this scan is slow.')],
      facts=lambda s: [('words stored', len(s.words or []), 'info')],
      outro=lambda s: 'All answers are right, but each prefix question may read every stored word. A tree of shared letters avoids that.')

def view(s):
    live = s._phase == 'step'
    done = s._sub == 'done'
    path = (s.word or '')[:depth_of(s)] if live and not done else (s.word[:depth_of(s._prev)] if live else '')
    return [ops('Operations, in order', op_items(s), current=(len(s.results or []) - (1 if done else 0)) if live else None,
                results=[shown(x) or None for x in s.results or []]),
            trie('Letter tree: shared beginnings are stored once (green ends a word)', s.root, path=path)]
def depth_of(s):
    d, x, k = 0, s, len(s.results or [])
    while x is not None and x._phase == 'step' and x._sub == 'char' and len(x.results or []) == k:
        if x._sub == 'char': d += 1
        x = x._prev
    return d
def tag(t):
    """Label a step so the view knows what kind of moment it is showing."""
    return dict(expand=lambda s: [t])
scene(208, 'fast', view=view, start='for action,word',
      plan=['Walk one letter at a time from the root', 'Insert: create missing letters, mark the end', 'Lookup: a missing letter means no', 'Whole word needs an end mark; a prefix does not'],
      intro='Store words letter by letter in a tree. Words with the same beginning share the same path, so a lookup only follows its own letters.',
      steps=[step('node=node.setdefault', plan=1, tone='move', **tag('char'),
                  title=lambda s: f'Add "{s.word}": letter "{s.char}"',
                  say=lambda s: f'Follow "{s.char}" from the current letter, creating it only if it is not there yet.'),
             step('node["#"]=True', plan=1, tone='good', **tag('mark'), title=lambda s: f'Mark the end of "{s.word}"',
                  say='The end mark records that a whole word stops here, not just that letters pass through.'),
             step('node=node[char]', plan=0, tone='info', **tag('char'), title=lambda s: f'Find "{s.word}": follow "{s.char}"',
                  say='The letter exists, so move down to it.'),
             step('results.append(found', plan=lambda s: 3 if s.found else 2, tone=lambda s: 'good' if s.results[-1] else 'bad', **tag('done'),
                  title=lambda s: f'{OPNAME[s.action].capitalize()} "{s.word}": {shown(s.results[-1])}',
                  say=lambda s: f'No stored word continues with "{s.char}" here, so the search stops at once. Other words are never looked at.' if not s.found else
                      'The path exists, and a prefix needs nothing more.' if s.action == 'startsWith' else
                      'The path exists and ends on an end mark, so the word was inserted.' if s.results[-1] else
                      'The path exists, but no end mark: it is only the start of longer words.')],
      facts=lambda s: [('words stored', sum(1 for a, _ in s.operations[:len(s.results or [])] if a == 'insert') + (1 if s._phase == 'step' and s._sub == 'mark' else 0), 'info')],
      outro=lambda s: 'Every operation took at most one step per letter of its word, however many words are stored.')


# ---------------------------------------------------------------- 739 Daily Temperatures
def days_panel(s, ptr, mark=None):
    return bars('Temperature each day', s.temperatures, ptr=ptr, mark=mark)
def waits(s, shown_upto=None):
    return array('Days to wait for a warmer one (0: not found)', s.answer or [''] * len(s.temperatures), mark=shown_upto, small=True)
def view(s):
    live = s._phase == 'step'
    l, r = (s.left, s.right) if live else (None, None)
    warmer = live and s.temperatures[r] > s.temperatures[l]
    return [days_panel(s, [('day', l, 'info'), ('check', r, 'active')], mark={l: 'info', r: 'good' if warmer else 'bad'} if live else {}),
            waits(s, {l: 'good' if warmer else 'active'} if live else {})]
scene(739, 'brute', view=view, start='for left',
      plan=['Take each day in turn', 'Scan forward until a warmer day', 'Record the distance'],
      intro='For each day, how long until a warmer one? The direct way: from every day, look ahead one day at a time.',
      steps=[step('answer[left]=right-left', plan=2, tone='good', title=lambda s: f'Day {s.right} is warmer than day {s.left}',
                  calc=lambda s: f'{s.temperatures[s.right]} > {s.temperatures[s.left]}  →  wait {s.right - s.left}',
                  say='First warmer day found, so record the distance and stop looking for this one.'),
             step('if temperatures[right]>temperatures[left]', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Day {s.right} is not warmer than day {s.left}',
                  calc=lambda s: f'{s.temperatures[s.right]} ≤ {s.temperatures[s.left]}',
                  say=lambda s: 'Keep looking further ahead.' if s.right < len(s.temperatures) - 1 else 'No days are left, so this one keeps its 0.')],
      facts=lambda s: [('comparisons', s._n - (s._phase == 'end'), 'info')],
      outro=lambda s: 'Done. The same later days were read again and again, once for every earlier day still waiting.')

def view(s):
    live = s._phase == 'step'
    i = s.index if live else None
    got = s._sub == 'pop'
    st_ = s.stack or []
    return [days_panel(s, [('today', i, 'active')] + ([('old', s.previous, 'good')] if live and got else []),
                       mark={**{k: 'info' for k in st_}, **({s.previous: 'good'} if live and got else {})}),
            waits(s, {s.previous: 'good'} if live and got else {}),
            stack('Days still waiting (day: temperature)', st_, show=lambda k: f'{k}: {s.temperatures[k]}')]
scene(739, 'fast', view=view, start='for index',
      plan=['Look at today', 'Warmer than the latest waiting day? Answer it', 'Today joins the waiting days'],
      intro='Flip the question: each new day answers the earlier, colder days still waiting. Keep those on a stack, coolest on top.',
      steps=[step('answer[previous]=', plan=1, tone='good', expand=lambda s: ['pop'], title=lambda s: f'Day {s.index} answers day {s.previous}',
                  calc=lambda s: f'{s.index} − {s.previous} = {s.index - s.previous} day{"s" if s.index - s.previous > 1 else ""}',
                  say=lambda s: f'{s.temperatures[s.index]} is warmer than {s.temperatures[s.previous]}, and no day in between was. It leaves the stack for good.'),
             step('stack.append', plan=2, tone='move', title=lambda s: f'Day {s.index} waits',
                  say=lambda s: f'Nothing is left to compare with, so {s.temperatures[s.index]} simply waits.' if len(s.stack) == 1 else
                      f'{s.temperatures[s.index]} is not warmer than {s.temperatures[s.stack[-2]]} below it, so the stack stays ordered and nothing deeper can be answered.')],
      facts=lambda s: [('waiting', len(s.stack or []), 'info')],
      outro=lambda s: 'Days left on the stack never see a warmer one and keep 0. Each day was pushed once and popped at most once.')


# ---------------------------------------------------------------- 56 Merge Intervals
span_text = lambda a: f'{a[0]}–{a[1]}'
def view(s):
    live = s._phase == 'step'
    w = s.work or s.intervals
    l, r = (s.left, s.right) if live else (None, None)
    merged = live and s._sub == 'merge'
    def tone(k):
        if s._phase == 'end': return 'good'
        if merged: return 'good' if k == l else 'plain'
        return 'info' if k == l else 'active' if k == r else 'plain'
    return [intervals('Intervals in the working list', [('', [(a, b, tone(k), f'{a}–{b}') for k, (a, b) in enumerate(w)])])]
scene(56, 'brute', view=view, start='while changed',
      plan=['Compare every pair', 'Overlap: replace both with their union', 'Start over until nothing changes'],
      intro='Two intervals overlap when the later start is not after the earlier end. The direct way: look for any overlapping pair, merge it, and start again.',
      steps=[step('work.pop(right)', plan=1, tone='good', expand=lambda s: ['merge'], title=lambda s: f'Merge into {span_text(s.work[s.left])}',
                  calc=lambda s: f'{span_text(s.a)} + {span_text(s.b)} = {span_text(s.work[s.left])}',
                  say='The two overlap, so one interval covering both replaces them. The pair search then starts again from the beginning.'),
             step('if max(a[0],b[0])<=min(a[1],b[1])', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'{span_text(s.a)} and {span_text(s.b)}: apart',
                  calc=lambda s: f'later start {max(s.a[0], s.b[0])} > earlier end {min(s.a[1], s.b[1])}', say='There is a gap between them, so they stay separate for now.')],
      facts=lambda s: [('intervals left', len(s.work or s.intervals), 'info')],
      outro=lambda s: 'No pair overlaps any more. Every merge restarted the search, so the same pairs were compared many times.')

def view(s):
    ordered = sorted(s._args['intervals'])
    live = s._phase == 'step'
    k = ordered.index([s.start, s.end]) if live and s.start is not None else None
    ans = s.answer or []
    return [intervals('Sorted by start, and the merged result', [
        ('sorted input', [(a, b, 'plain' if s._phase == 'start' else 'active' if j == k else 'dim' if k is None or j < k else 'plain', f'{a}–{b}') for j, (a, b) in enumerate(ordered)]),
        ('merged', [(a, b, 'good' if s._phase == 'end' or j == len(ans) - 1 else 'done', f'{a}–{b}') for j, (a, b) in enumerate(ans)])])]
scene(56, 'fast', view=view, start='for start,end',
      plan=['Sort by start', 'Overlaps the last block? Stretch it', 'Otherwise open a new block'],
      intro='Sort by start first. Then anything that can join a block comes right after it, so only the last block ever needs checking.',
      steps=[step('answer[-1][1]=max', plan=1, tone='good', title=lambda s: f'{s.start}–{s.end} overlaps: block is {span_text(s.answer[-1])}',
                  calc=lambda s: f'start {s.start} ≤ block end {s._prev.answer[-1][1]}',
                  say=lambda s: 'It begins before the block ends, so the block takes the later of the two ends.' if s.end > s._prev.answer[-1][1] else 'It lies inside the block, so the end does not move.'),
             step('answer.append', plan=2, tone='info', title=lambda s: f'{s.start}–{s.end} opens a new block',
                  calc=lambda s: f'start {s.start} > block end {s._prev.answer[-1][1]}' if s._prev.answer else None,
                  say=lambda s: 'There is a gap, and later intervals start even further right, so the previous block is final.' if len(s.answer) > 1 else 'The first interval starts the first block.')],
      facts=lambda s: [('blocks', len(s.answer or []), 'good')],
      outro=lambda s: f'{len(s._result)} blocks. After sorting, a single pass was enough.')


# ---------------------------------------------------------------- 253 Meeting Rooms II
example(253, {'intervals': [[0, 30], [5, 10], [10, 20], [15, 25], [26, 35]]}, 3)
def view(s):
    ms = sorted(s._args['intervals']); live = s._phase == 'step'
    k = next((j for j, m in enumerate(ms) if live and m == [s.start, s.end]), None)
    rooms = s.rooms or []
    return [intervals('Meetings, sorted by start', [('', [(a, b, 'active' if j == k else 'dim' if live and j < k else 'plain', f'{a}–{b}') for j, (a, b) in enumerate(ms)])], marker=(s.start, s.start) if live else None),
            chips('Rooms: busy until', [f'room {j + 1}: {f}' for j, f in enumerate(rooms)], mark={s.index: 'good' if s._sub == 'reuse' else 'bad'} if live and s._sub in ('reuse', 'busy') else {len(rooms) - 1: 'info'} if live and s._sub == 'new' else {})]
scene(253, 'brute', view=view, start='for start,end',
      plan=['Take meetings in start order', 'Try each room: is it free by now?', 'None free: open a new room'],
      intro='Handle meetings in the order they start. For each one, walk along the rooms until one has finished, and open a new room only if none has.',
      steps=[step('rooms[index]=end', plan=1, tone='good', expand=lambda s: ['reuse'], title=lambda s: f'Reuse room {s.index + 1} for {s.start}–{s.end}',
                  say=lambda s: f'Its last meeting is over by {s.start}, so it is now busy until {s.end}.'),
             step('if finish<=start', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['busy'], title=lambda s: f'Room {s.index + 1} is still busy',
                  calc=lambda s: f'free at {s.finish}, needed at {s.start}', say='Check the next room.'),
             step('else:rooms.append', plan=2, tone='info', expand=lambda s: ['new'], title=lambda s: f'Open room {len(s.rooms)} for {s.start}–{s.end}',
                  say=lambda s: 'The first meeting needs a room.' if len(s.rooms) == 1 else 'Every room is occupied at this moment, so one more is needed.')],
      facts=lambda s: [('rooms', len(s.rooms or []), 'info')],
      outro=lambda s: f'{s._result} rooms. Each meeting may scan every room before finding a place.')

def view(s):
    live = s._phase == 'step'
    starts, ends = s.starts or [], s.ends or []
    i = starts.index(s.start) if live and s.start is not None else None
    f = s.finish or 0
    return [intervals('Meetings', [('', [(a, b, 'plain', f'{a}–{b}') for a, b in sorted(s._args['intervals'])])], marker=(s.start, s.start) if live else None),
            array('Start times, sorted', starts, ptr=[('now', i, 'active')], mark={j: 'done' for j in range(i or 0)}, index=False),
            array('End times, sorted', ends, ptr=[('next', f if live and f < len(ends) else None, 'alt')], mark={j: 'done' for j in range(f)}, index=False)]
scene(253, 'fast', view=view, start='for start in starts',
      plan=['Sort starts and ends separately', 'Before a start, free the finished rooms', 'Count the room taken', 'The highest count is the answer'],
      intro='Which meeting ends does not matter, only how many are running. So sort the start times and the end times separately and sweep them in order.',
      steps=[step('active-=1', plan=1, tone='move', title=lambda s: f'A meeting ended at {s.ends[s.finish - 1]}',
                  calc=lambda s: f'{s.ends[s.finish - 1]} ≤ {s.start}  →  running {s.active}', say='It is over by the time the next one starts, so its room is free again.'),
             step('best=max', plan=lambda s: 3 if s.best > (s._prev.best or 0) else 2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Start at {s.start}: {s.active} running',
                  calc=lambda s: f'most at once = {s.best}',
                  say=lambda s: 'More meetings run together than ever before, so another room is needed.' if s.best > (s._prev.best or 0) else 'A free room can take it, so the maximum does not change.')],
      facts=lambda s: [('running', s.active, 'info'), ('most at once', s.best, 'good')] if s._phase == 'step' else [],
      outro=lambda s: f'{s._result} rooms: the most meetings ever running at one time.')


# ---------------------------------------------------------------- 84 Largest Rectangle in Histogram
def view(s):
    live = s._phase == 'step'
    l, r = (s.left, s.right) if live else (None, None)
    win = None
    if s._phase == 'end':
        h = s.heights
        _, a, b = max((min(h[a:b + 1]) * (b - a + 1), a, b) for a in range(len(h)) for b in range(a, len(h)))
        win = (a, b, min(h[a:b + 1]), 'good')
    elif live: win = (l, r, s.minimum, 'good' if s.minimum * (r - l + 1) == s.best else 'info')
    return [bars('Bar heights (box: rectangle across the chosen bars)', s.heights, ptr=[('left', l, 'info'), ('right', r, 'active')], box=win)]
scene(84, 'brute', view=view, start='for left',
      plan=['Fix the left edge', 'Stretch right, tracking the shortest bar', 'Area = shortest × width'],
      intro='A rectangle across several bars can only be as tall as the shortest of them. The direct way: measure every run of neighbouring bars.',
      steps=[step('best=max', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Bars {s.left} to {s.right}' + (': new best' if s.best > (s._prev.best or 0) else ''),
                  calc=lambda s: f'{s.minimum} × {s.right - s.left + 1} = {s.minimum * (s.right - s.left + 1)}',
                  say=lambda s: f'This is larger than anything before, so the best is {s.best}.' if s.best > (s._prev.best or 0) else f'The best stays {s.best}.')],
      facts=lambda s: [('best', s.best, 'good')],
      outro=lambda s: f'Largest area {s._result}. Every one of the {len(s.heights) * (len(s.heights) + 1) // 2} runs of bars was measured.')

def view(s):
    live = s._phase == 'step'
    hs = list(s.heights) + [0]; st_ = s.stack or []
    i = s.index if live else None
    box = None
    if live and s._sub == 'pop': box = (s.left, s.right, s.heights[s.bar], 'good' if s.heights[s.bar] * (s.right - s.left + 1) == s.best else 'info')
    return [bars('Bar heights (the extra 0 at the end flushes the stack)', hs, ptr=[('now', i, 'active')] + ([('popped', s.bar, 'bad')] if live and s._sub == 'pop' else []),
                 mark={k: 'info' for k in st_}, box=box),
            stack('Bars still able to widen (position: height)', st_, show=lambda k: f'{k}: {hs[k]}')]
scene(84, 'fast', view=view, start='for index',
      plan=['Bars wait while heights do not drop', 'A lower bar arrives: close taller ones', 'Width reaches back to the bar below'],
      intro='Ask, for each bar, how wide a rectangle of its full height can be. It ends where a lower bar appears on each side, and a stack finds both.',
      steps=[step('best=max', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info', expand=lambda s: ['pop'],
                  title=lambda s: f'Close height {s.heights[s.bar]}: width {s.right - s.left + 1}',
                  calc=lambda s: f'{s.heights[s.bar]} × {s.right - s.left + 1} = {s.heights[s.bar] * (s.right - s.left + 1)}  →  best {s.best}',
                  say=lambda s: f'Position {s.index} is lower, so this bar cannot extend right. ' + (f'On the left it stops after the lower bar at position {s.left - 1}.' if s.left else 'On the left nothing is lower, so it reaches the start.')),
             step('stack.append', plan=0, tone='move', title=lambda s: f'Position {s.index} joins the stack',
                  say=lambda s: 'The closing 0 has emptied the stack of all real bars.' if s.index == len(s.heights) else
                      f'Height {s.heights[s.index]} may still widen to the right. The stack stays in rising order.')],
      facts=lambda s: [('best', s.best, 'good')],
      outro=lambda s: f'Largest area {s._result}. Each bar entered and left the stack once, instead of testing every run.')


# ---------------------------------------------------------------- 239 Sliding Window Maximum
example(239, {'nums': [1, 3, -1, -3, 2, 5, 3, 6], 'k': 3}, [3, 3, 2, 5, 5, 6])
def view(s):
    live = s._phase == 'step'
    l = s.left if live else None
    j = l + s._sub if live else None
    seen = s.nums[l:j + 1] if live else []
    best = l + seen.index(max(seen)) if live else None
    return [array('Numbers', s.nums, window=(l, l + s.k - 1) if live else None, ptr=[('read', j, 'active')], mark={best: 'good'} if live else {}),
            chips('Maximum of each window', [fmt(x) for x in (s.answer or [])[:len(s.answer or []) - (1 if live and s._sub < s.k - 1 else 0)]])]
scene(239, 'brute', view=view, start='for left',
      plan=['Place the window', 'Read every number in it', 'Record the largest'],
      intro=lambda s: f'Report the largest number in every window of {s.k} neighbours. The direct way: read all {s.k} numbers of each window.',
      steps=[step('answer.append', plan=lambda s: 2 if s._sub == s.k - 1 else 1, tone=lambda s: 'good' if s._sub == s.k - 1 else 'info', expand=lambda s: range(s.k),
                  title=lambda s: f'Window maximum is {max(s.nums[s.left:s.left + s.k])}' if s._sub == s.k - 1 else f'Read {fmt(s.nums[s.left + s._sub])}',
                  say=lambda s: 'The whole window has been read, so its largest is recorded.' if s._sub == s.k - 1 else f'Largest so far in this window is {fmt(max(s.nums[s.left:s.left + s._sub + 1]))}.')],
      facts=lambda s: [('numbers read', s._n - (s._phase == 'end'), 'info')],
      outro=lambda s: f'Neighbouring windows share {s.k - 1} numbers, yet each was read again from scratch.')

def view(s):
    live = s._phase == 'step'
    r = s.right if live else None
    q = list(s.queue or [])
    return [array('Numbers', s.nums, window=(max(0, r - s.k + 1), r) if live else None, ptr=[('new', r, 'active')],
                  mark={**{k: 'info' for k in q}, **({q[0]: 'good'} if live and q else {})}),
            queue('Candidates, largest at the front (position: value)', q, show=lambda k: f'{k}: {fmt(s.nums[k])}', mark={0: 'good'} if live else {}),
            chips('Maximum of each window', [fmt(x) for x in s.answer or []])]
popped = lambda s: s._prev is not None and s.queue is not None and len(s.queue) < len(s._prev.queue or [])
scene(239, 'fast', view=view, start='for right',
      plan=['Drop a front that left the window', 'Drop smaller numbers from the back', 'Add the newcomer', 'The front is the maximum'],
      intro='A number that is smaller than a newer one can never be a maximum again. Keep only the numbers that still could be, largest first.',
      steps=[step('while queue and queue[0]<left', plan=0, tone='bad', where=popped, title=lambda s: f'{fmt(s.nums[s._prev.queue[0]])} slid out of the window',
                  say=lambda s: f'Position {s._prev.queue[0]} is left of the window now, so it cannot count any more.'),
             step('while queue and nums[queue[-1]]<=number', plan=1, tone='bad', where=popped, title=lambda s: f'{fmt(s.number)} beats {fmt(s.nums[s._prev.queue[-1]])}: drop it',
                  say=lambda s: f'{fmt(s.nums[s._prev.queue[-1]])} is older and no larger, so it leaves the window first and can never win.'),
             step('queue.append', plan=2, tone='move', title=lambda s: f'{fmt(s.number)} joins the back', say=lambda s: 'Nothing larger is left, so it is now the front of the queue.' if len(s.queue) == 1 else 'It may become the maximum once the larger numbers ahead of it expire.'),
             step('if left>=0', plan=3, tone='good', where=lambda s: s.left >= 0, title=lambda s: f'Window maximum is {fmt(s.answer[-1])}',
                  say='The front is the largest number still inside the window, so no scan is needed.')],
      facts=lambda s: [('window size', s.k, 'alt')],
      outro=lambda s: 'Each number joined the queue once and left at most once, so the whole pass is linear.')
