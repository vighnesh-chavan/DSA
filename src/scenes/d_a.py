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


def seen(s):
    """How many finished calls already had the same arguments as the current one."""
    return sum(c.done and c.args == s._call.args and c.id != s._call.id for c in s._calls)


def nth(k):
    words = ('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth')
    if 1 <= k <= len(words): return words[k - 1]
    suffix = 'th' if 11 <= k % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')
    return f'{k}{suffix}'


# ---------------------------------------------------------------- 70 Climbing Stairs
def stairs_base(s):
    if seen(s) == 1: return f'Step {s.n} turns up a second time. It is a base case, so it answers 1 at once.'
    if seen(s): return f'Another copy of the same base case: step {s.n} for the {nth(seen(s) + 1)} time.'
    if s.n == 1: return 'There is only one way to reach step 1: a single step. Nothing to split.'
    return 'Step 0 is the start. Standing there counts as one way, which lets a double step to step 2 be counted.'
def stairs_sum(s):
    a, b = kids(s)
    if seen(s): return f'Step {s.n} was solved before, but nothing was saved, so its branch was built again for the same {s._ret}.'
    if s.n == 2: return 'The last move is one step from 1 or a double step from 0. Those routes never overlap, so add them.'
    tail = ' That is the full staircase.' if s.n == s._args['n'] else ''
    return f'{a} routes arrive by a single step from {s.n - 1}, and {b} by a double step from {s.n - 2}.' + tail
example(70, {'n': 5}, 8)
def view(s):
    return [tree_of('Each box: a step number → ways to reach it', s, text=lambda c: str(c.n), skip_root=False)]
scene(70, 'brute', view=view, start='if n<=1',
      plan=['Base case: a short staircase has one way', 'Add the answers for the two smaller steps'],
      intro=lambda s: f'Ways to reach step {s.n}: the last move is a single step or a double step. Ask the same question for the two steps before it, then add. It tries the single step first, so it dives to step 1 before adding anything.',
      steps=[step('if n<=1', plan=0, tone='good', where=lambda s: s._branch, title=lambda s: f'Step {s.n}: base case, 1 way',
                  say=stairs_base),
             step('return climbStairs(n-1)+climbStairs(n-2)', plan=1, tone='good', title=lambda s: f'Step {s.n} has {fmt(s._ret)} ways',
                  calc=lambda s: ' + '.join(fmt(x) for x in kids(s)) + f' = {fmt(s._ret)}',
                  say=stairs_sum)],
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
def edge_say(s):
    where, move = ('bottom row', 'right') if s.row == s.m - 1 else ('last column', 'down')
    if seen(s): return f'A {nth(seen(s) + 1)} visit to this cell in the {where}. Only {move} moves remain, so it answers 1 again.'
    return f'This cell is in the {where}, so only {move} moves remain: exactly one path.'
def fork_say(s):
    a, b = kids(s)
    if seen(s): return f'A {nth(seen(s) + 1)} visit: nothing was saved, so both neighbours are explored again to get the same {s._ret}.'
    if not any(c.done and c.ret > 1 for c in s._calls): return 'Every path from here starts by moving down or right. The two groups never overlap, so add them.'
    if s.row == 0 and s.col == 0: return f'From the start, {a} paths begin by moving down and {b} by moving right.'
    return f'Moving down leaves {plural(a, "path")} and moving right leaves {b}.'
example(62, {'m': 3, 'n': 4}, 10)
def view(s):
    return [tree_of('Each box: cell (row,column) → paths to the finish', s, text=lambda c: f'{c.row + 1},{c.col + 1}')]
scene(62, 'brute', view=view, start='if row==m-1',
      plan=['Reached the last row or column? One path', 'Otherwise add the paths from the two moves'],
      intro=lambda s: f'Count the paths from the top-left corner to the bottom-right corner of a {s.m} by {s.n} grid. Each move goes down or right. It tries down first, so it dives to the bottom row before adding anything.',
      steps=[step('if row==m-1', plan=0, tone='good', where=lambda s: s._branch, title=lambda s: f'Row {s.row + 1}, column {s.col + 1}: 1 path',
                  say=edge_say),
             step('return visit(row+1,col)+visit(row,col+1)', plan=1, tone='good', title=lambda s: f'Row {s.row + 1}, column {s.col + 1}: {fmt(s._ret)} paths',
                  calc=lambda s: ' + '.join(fmt(x) for x in kids(s)) + f' = {fmt(s._ret)}',
                  say=fork_say)],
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
def into_say(s):
    vals = cell_values(s); a, b = value(vals, s.row - 1, s.col), value(vals, s.row, s.col - 1)
    if (s.row, s.col) == (1, 1): return 'A path enters from above or from the left, never both, so add the two cells. Row by row, both are already filled.'
    if (s.row, s.col) == (s.m - 1, s.n - 1): return f'This is the finish: {a} paths enter from above and {b} from the left.'
    if s.row == 1: return f'Only {a} path runs down from the top row. The cell just filled on the left brings {b}.'
    if s.col == 1: return f'A new row: the left edge gives {b}, and the cell above, filled one row ago, gives {a}.'
    return f'Both inputs are now inner cells: {a} from the row above, {b} from this row.'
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
                  say=into_say)],
      facts=lambda s: [('grid', f'{s.m} by {s.n}', 'info')],
      outro=lambda s: f'{s._result} paths. Each cell was worked out once, from two neighbours that were already known.')


# ---------------------------------------------------------------- 72 Edit Distance
def view(s):
    left = lambda w, k: w[k:] or '∅'
    return [tree_of('Each box: letters still to match (first | second word) → edits', s, text=lambda c: f'{left(s.word1, c.i)} | {left(s.word2, c.j)}', limit=22)]
def insert_say(s):
    rest = s.word2[s.j:]
    if not rest: return ('Both words are used up together, so nothing is left to pay.' if not seen(s)
                         else f'Both words are finished again, a {nth(seen(s) + 1)} time: still 0.')
    if seen(s): return f'The same leftover "{rest}" is reached a {nth(seen(s) + 1)} time, and costs {len(rest)} again.'
    return f'Nothing is left in the first word, so "{rest}" must be inserted, one edit per letter.'
def delete_say(s):
    rest = s.word1[s.i:]
    if seen(s): return f'"{rest}" is left over with nothing to match, for the {nth(seen(s) + 1)} time.'
    return f'The second word is finished, so "{rest}" must be deleted, one edit per letter.'
def same_say(s):
    c = s.word1[s.i]
    if seen(s): return f'This "{c}" pair was passed before. It is free again, but the pieces after it are recomputed.'
    return f'Both pieces start with "{c}", so keep it for free and move past it in both words.'
def three_say(s):
    a, b = s.word1[s.i], s.word2[s.j]; costs = kids(s); low = min(costs)
    edits = [f'deleting "{a}"', f'inserting "{b}"', f'replacing "{a}" with "{b}"']
    won = [e for e, v in zip(edits, costs) if v == low]
    if seen(s): return f'"{a}" and "{b}" met here before. All three edits are explored again and still give {s._ret}.'
    if not any(c.done and c.i < len(s.word1) and c.j < len(s.word2) and s.word1[c.i] != s.word2[c.j] for c in s._calls if c.id != s._call.id):
        return f'Try all three: delete "{a}", insert "{b}", or replace one with the other. Here {won[0]} is cheapest.'
    best = ' or '.join(won)
    return best[0].upper() + best[1:] + f' is cheapest: 1 now, then {low} more.'
def omitted72(frames):
    matches, mismatches, ends = (sum(f['plan'] == plan for f in frames) for plan in range(3))
    return f'Kept {matches} matched pairs, compared all three edits at {mismatches} mismatches, and finished {ends} branches after a word ran out.'


scene(72, 'brute', view=view, start='if i==len(word1)', condense=(34, 10, omitted72),
      plan=['Letters match: move past both, no cost', 'Otherwise try all three edits, keep the cheapest', 'One word used up: insert or delete the rest'],
      intro=lambda s: f'Turn "{s.word1}" into "{s.word2}" with the fewest inserts, deletes and replacements. The direct way: at each mismatch, try all three.',
      steps=[step('if i==len(word1)', plan=2, tone='info', where=lambda s: s._branch, title=lambda s: f'First word used up: {plural(s._ret, "insert")}' if s._ret else 'Both words used up: 0',
                  say=insert_say),
             step('if j==len(word2)', plan=2, tone='info', where=lambda s: s._branch, title=lambda s: f'Second word used up: {plural(s._ret, "delete")}',
                  say=delete_say),
             step('if word1[i]==word2[j]', plan=0, tone='good', where=lambda s: s._branch, title=lambda s: f'"{s.word1[s.i]}" matches "{s.word2[s.j]}": no cost',
                  say=same_say),
             step('return 1+min', plan=1, tone='good', title=lambda s: f'"{s.word1[s.i]}" ≠ "{s.word2[s.j]}": cheapest is {fmt(s._ret)}',
                  calc=lambda s: '1 + min(' + ', '.join(fmt(x) for x in kids(s)) + f') = {fmt(s._ret)}',
                  say=three_say)],
      facts=lambda s: [('calls made', len(s._calls) - 1, 'info')],
      outro=lambda s: f'{plural(s._result, "edit")}. It took {len(s._calls) - 1} calls for only {(len(s.word1) + 1) * (len(s.word2) + 1)} possible pairs of positions: the same pairs are solved again and again.')


def grid_view(s):
    m, n = len(s.word1), len(s.word2)
    done = set()
    for x in chain_states(s):
        if x._phase == 'step':
            if x._sub == 'rows': done |= {(r, 0) for r in range(m + 1)}
            elif x._sub == 'cols': done |= {(0, c) for c in range(n + 1)}
            else: done.add((x.row, x.col))
    rows = [[s.dp[r][c] if (r, c) in done else None for c in range(n + 1)] for r in range(m + 1)]
    if s._phase == 'end': done |= {(r, c) for r in range(m + 1) for c in range(n + 1)}
    cur = None
    if s._phase == 'step':
        cur = (m, 0) if s._sub == 'rows' else (0, n) if s._sub == 'cols' else (s.row, s.col)
    arrows = []
    if cur and s._sub is None:
        r, c = cur
        arrows = [((r - 1, c - 1), cur, 'info')]
        if s.word1[r - 1] != s.word2[c - 1]: arrows += [((r - 1, c), cur, 'alt'), ((r, c - 1), cur, 'alt')]
    mark = {cur: 'active'} if cur else ({(m, n): 'good'} if s._phase == 'end' else {})
    return [grid('Cost for each pair of prefixes', rows, mark=mark, arrows=arrows,
                 rows_head=['∅'] + list(s.word1 or ''), cols_head=['∅'] + list(s.word2 or ''))]
def keep_say(s):
    c = s.word1[s.row - 1]
    if (s.row, s.col) == (2, 1): return f'Both beginnings end in "{c}", so keep it: copy the answer for the two beginnings without it (the diagonal).'
    return f'The "{c}" at the end of both is kept free, so the diagonal {s.dp[s.row][s.col]} carries straight over.'
def pay_say(s):
    r, c = s.row, s.col; d = s.dp
    a, b = s.word1[r - 1], s.word2[c - 1]
    if (r, c) == (1, 1): return 'Three ways in: delete (cell above), insert (cell to the left), replace (diagonal). Add 1 to the smallest.'
    costs = [d[r - 1][c], d[r][c - 1], d[r - 1][c - 1]]; low = min(costs)
    names = [f'deleting "{a}"', f'inserting "{b}"', 'replacing']
    won = [x for x, v in zip(names, costs) if v == low]
    if len(won) == 1: return f'Only {won[0]} reaches the smallest neighbour, {low}, so this cell is {d[r][c]}.'
    if len(won) == 3: return f'Delete, insert and replace all come from cost {low}. Each adds one edit, so this cell is {d[r][c]}.'
    return f'{won[0][0].upper() + won[0][1:]} and {won[1]} tie at {low}, so either way this cell is {d[r][c]}.'
def border_gap(s):
    if s._sub == 'rows': return 'The first column is filled one cell at a time from top to bottom. This frame shows the completed column.'
    if s._sub == 'cols': return 'The top row is filled one cell at a time from left to right. This frame shows the completed row.'
    return ''
scene(72, 'fast', view=grid_view,
      gap=border_gap,
      plan=['An empty start costs one edit per letter', 'Matching last letters: copy the diagonal', 'Mismatch: 1 + the cheapest neighbour', 'The bottom-right cell is the answer'],
      intro='Answer each pair of beginnings once. A cell holds the edits needed to turn that start of the first word into that start of the second word.',
      steps=[step('for row in range(m+1)', where=lambda s: s.row == len(s.word1), plan=0, tone='info', expand=lambda s: ['rows'],
                  title=lambda s: f'First column: "{s.word1}" shrinks into nothing',
                  say=lambda s: f'To empty a beginning of "{s.word1}", delete every letter in it. So the cells read 0 down to {len(s.word1)}, one delete more each row.'),
             step('for col in range(n+1)', where=lambda s: s.col == len(s.word2), plan=0, tone='info', expand=lambda s: ['cols'],
                  title=lambda s: f'Top row: nothing grows into "{s.word2}"',
                  say=lambda s: f'To build a beginning of "{s.word2}" from nothing, insert every letter of it. So the cells read 0 across to {len(s.word2)}.'),
             step('dp[row][col]=dp[row-1][col-1]', plan=1, tone='good',
                  title=lambda s: f'"{s.word1[s.row - 1]}" and "{s.word2[s.col - 1]}" match: no edit',
                  calc=lambda s: f'diagonal cell = {fmt(s.dp[s.row][s.col])}',
                  say=keep_say),
             step('dp[row][col]=1+min', plan=2, tone='info',
                  title=lambda s: f'"{s.word1[s.row - 1]}" ≠ "{s.word2[s.col - 1]}": pay 1 plus the cheapest',
                  calc=lambda s: f'1 + min({fmt(s.dp[s.row - 1][s.col])}, {fmt(s.dp[s.row][s.col - 1])}, {fmt(s.dp[s.row - 1][s.col - 1])}) = {fmt(s.dp[s.row][s.col])}',
                  say=pay_say)],
      facts=lambda s: [('compare', f'{s.word1[s.row - 1]} vs {s.word2[s.col - 1]}' if s.row else None, 'info')] if s._phase == 'step' and s._sub is None else [],
      outro=lambda s: f'{plural(s._result, "edit")}. Every cell was filled once from cells that were already final, so the bottom-right cell is the answer.')


# ---------------------------------------------------------------- 91 Decode Ways
example(91, {'s': '226106'}, 3)
def end_say(s):
    if not seen(s): return 'Every digit now belongs to a letter, so this split is one complete decoding.'
    return f'Another split gets through to the end: the {nth(seen(s) + 1)} complete decoding found.'
def zero_say(s):
    rest = s.s[s.index:]
    if seen(s): return f'"{rest}" is tried a {nth(seen(s) + 1)} time and fails for the same reason.'
    return f'No letter starts with 0, so nothing can be read from "{rest}". This branch adds no ways.'
def split_say(s):
    i = s.index; one, two = s.s[i], s.s[i:i + 2]; got = kids(s)
    redo = 'Solved before, redone now. ' if seen(s) else ''
    if i == len(s.s) - 1: return redo + f'"{one}" is the last digit, so there is no pair to try: one way.'
    if len(got) == 1: return redo + f'"{two}" is above 26, so "{one}" must stand alone. The count carries over.'
    a, b = got
    if not a: return redo + f'"{one}" alone leaves "{s.s[i + 1:]}", which fails. Every way here comes from reading "{two}".'
    return redo + f'"{one}" alone leaves {plural(a, "way")}, and "{two}" read as one letter leaves {b} more.'
def view(s):
    return [tree_of('Each box: digits still to decode → number of ways', s, text=lambda c: s.s[c.index:] or 'none left')]
scene(91, 'brute', view=view, start='if index==len(s)',
      plan=['Reached the end, or a zero blocks the way', 'Add the one-digit and two-digit choices'],
      intro='Letters are numbered 1 to 26. At each position, take one digit or two digits as the next letter, and count the ways both choices can finish. One digit is tried first, so it dives toward the end before counting.',
      steps=[step('if index==len(s)', plan=0, tone='good', where=lambda s: s._branch, title='No digits left: 1 way',
                  say=end_say),
             step('if s[index]=="0"', plan=0, tone='bad', where=lambda s: s._branch, title=lambda s: f'"{s.s[s.index:]}" starts with 0: 0 ways',
                  say=zero_say),
             step('return count', plan=1, tone='good', title=lambda s: f'"{s.s[s.index:]}": {plural(s._ret, "way")}',
                  calc=lambda s: ' + '.join(fmt(x) for x in kids(s)) + f' = {fmt(s._ret)}' if len(kids(s)) == 2 else f'same as the next position: {fmt(s._ret)}',
                  say=split_say)],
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
def alone_say(s):
    i = s.index; one, two = s.s[i], s.s[i:i + 2]; v = s.dp[i]
    if i == len(s.s) - 1: return f'"{one}" is the last digit. It has one way, copied from the finished message after it.'
    if not v: return f'Reading "{one}" alone leaves position {i + 1}, which has no ways. This choice adds nothing.'
    if int(two) > 26: return f'"{two}" is above 26, so "{one}" must stand alone and the count stays {v}.'
    return f'Read "{one}" alone and {plural(v, "way")} can follow. The pair "{two}" is checked next.'
def pair_say(s):
    i = s.index
    return f'"{s.s[i:i + 2]}" lies between 10 and 26, so the {plural(s.dp[i + 2], "way")} from position {i + 2} can be added.'
scene(91, 'fast', view=view, start='for index in range',
      plan=['A 0 cannot start a letter: 0 ways', 'One digit: copy the ways after it', 'Two digits from 10 to 26: add their ways'],
      intro='Work from the end of the message back to the start. The ways from a position depend only on the positions just after it, so one count per position is enough.',
      steps=[step('if s[index]!="0"', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'"0" at position {s.index}: no ways',
                  say='No letter starts with 0, so this position stays at 0 ways. It can still be used as the second digit of 10 or 20.'),
             step('dp[index]=dp[index+1]', plan=1, tone='good', title=lambda s: f'Position {s.index}: one digit gives {fmt(s.dp[s.index])}',
                  calc=lambda s: f'ways from position {s.index + 1} = {fmt(s.dp[s.index])}',
                  say=alone_say),
             step('dp[index]+=dp[index+2]', plan=2, tone='good',
                  title=lambda s: f'"{s.s[s.index:s.index + 2]}" is also a letter: add its ways',
                  calc=lambda s: f'{fmt(s.dp[s.index] - s.dp[s.index + 2])} + {fmt(s.dp[s.index + 2])} = {fmt(s.dp[s.index])}',
                  say=pair_say)],
      facts=lambda s: [('position', s.index, 'active')] if s._phase == 'step' and s.index is not None else [],
      outro=lambda s: f'{plural(s._result, "way")}. Each position was counted once, from the positions after it.')


# ---------------------------------------------------------------- 139 Word Break
example(139, {'s': 'catsandog', 'wordDict': ['cats', 'dog', 'sand', 'and', 'cat']}, False)
words_at = lambda s, i: ', '.join(f'"{w}"' for w in s.wordDict if s.s.startswith(w, i))
def view(s):
    return [chips('Dictionary', s.wordDict),
            tree_of('Each box: text still to split → possible?', s, text=lambda c: s.s[c.start:] or 'none left', show=lambda v: 'yes' if v else 'no')]
def route(s):
    """The dictionary words chosen on the way down to the current call."""
    calls = {c.id: c for c in s._calls}; c = s._call; words = []
    while c.id and calls[c.parent].id:
        up = calls[c.parent]
        words.append(s.s[up.start:c.start]); c = up
    return ' then '.join(f'"{w}"' for w in reversed(words))
def brute_say(s):
    after = f'After {route(s)}: ' if route(s) else ''
    if s._ret: return after + 'one of the words that fit leaves a rest that can be split.'
    if not words_at(s, s.start): return after + f'no word starts "{s.s[s.start:]}", so this route stops here.'
    return (after + 'every word that fits next ends in a dead end.') if after else 'Every first word leads to a dead end, so the whole text fails.'
scene(139, 'brute', view=view, start='if start==len(s)',
      plan=['Reached the end: the text is split', 'Try each word that fits here'],
      intro='Split the text into dictionary words from left to right. From each position, try every word that starts there, then ask whether the rest can be split.',
      steps=[step('if start==len(s)', plan=0, tone='good', where=lambda s: s._branch, title='Reached the end of the text',
                  say='Everything before this point was covered by words, so the split is complete.'),
             step('return any', plan=1, tone=lambda s: 'good' if s._ret else 'bad',
                  title=lambda s: f'"{s.s[s.start:]}": ' + ('can be split' if s._ret else 'dead end'),
                  calc=lambda s: 'words that fit here: ' + (words_at(s, s.start) or 'none'),
                  say=brute_say)],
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
    trying = s._phase == 'step' and s.word is not None and bool(s.dp[s.start])
    used = trying and s.s.startswith(s.word, s.start)
    tone = 'good' if used else 'bad'
    return [chips('Dictionary', s.wordDict, mark={s.wordDict.index(s.word): tone} if trying else {}),
            array('Letters of the text', list(s.s), ptr=[('start', i, 'active')] if i is not None and i < len(s.s) else [],
                  window=(i, min(i + len(s.word), len(s.s)) - 1, tone) if trying else None),
            array('Can the text before this position be split?', fast_reach(s), heads=list(range(len(s.s) + 1)), ptr=[('start', i, 'active')] if i is not None else [],
                  mark={i + len(s.word): 'good'} if used else {})]
def fits_say(s):
    end = s.start + len(s.word)
    if s._prev.dp and s._prev.dp[end]: return f'Position {end} was already yes. "{s.word}" is a second way to get there, so nothing changes.'
    if not s.start: return f'"{s.word}" begins the text, so by itself it is a valid split of the first {end} letters.'
    return f'"{s.s[:s.start]}" already splits and "{s.word}" follows it, so "{s.s[:end]}" splits too.'
def miss_say(s):
    k = s.start; here = s.s[k:k + len(s.word)]
    text = (f'Only "{here}" is left from position {k}, too short for "{s.word}".' if len(here) < len(s.word)
            else f'From position {k} the letters read "{here}", not "{s.word}".')
    if s.word == s.wordDict[-1] and not words_at(s, k): text += f' That was the last word, so nothing starts at {k}.'
    return text
scene(139, 'fast', view=view, start='for start in range',
      plan=['Skip positions nothing can reach', 'Try each dictionary word here', 'Mark the position where that word ends'],
      intro='Keep one yes-or-no answer per position: can the text before it be split? A new word may only start at a position marked yes.',
      steps=[step('if not dp[start]', plan=0, tone='bad', where=lambda s: s._branch,
                  title=lambda s: f'Position {s.start}: nothing ends here, skip',
                  say=lambda s: f'"{s.s[:s.start]}" cannot be split into words, so no word may start right after it.'),
             step('if s.startswith(word,start)', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Position {s.start}: "{s.word}" does not fit',
                  say=miss_say),
             step('dp[start+len(word)]=True', plan=2, tone='good',
                  title=lambda s: f'"{s.word}" fits: position {s.start + len(s.word)} is reachable',
                  calc=lambda s: f'letters {s.start} to {s.start + len(s.word) - 1} spell "{s.word}"',
                  say=fits_say)],
      facts=lambda s: [('position', s.start, 'active')] if s._phase == 'step' else [],
      outro=lambda s: 'The last position is still no, so the text cannot be split. Each position was handled once, with no repeated dead ends.')


# ---------------------------------------------------------------- 198 House Robber
def rob_say(s):
    skip, later = kids(s); h = s.nums[s.index]; take = h + later
    houses = ' '.join(map(str, s.nums[s.index:]))
    if seen(s) and s.index == len(s.nums) - 1: return f'The last house is examined a {nth(seen(s) + 1)} time, reached by another route.'
    if seen(s): return f'The stretch {houses} was solved on an earlier route. Its {s._ret} is worked out all over again.'
    if s.index == len(s.nums) - 1: return f'Only the last house is left, so taking its {h} is clearly best.'
    if take > skip: return f'Taking {h} plus {later} from beyond the neighbour makes {take}, which beats {skip} without it.'
    if take == skip: return f'Taking {h} plus {later} makes {take}, no better than the {skip} found by skipping.'
    return f'Skipping keeps {skip}. Taking {h} would only reach {take}.'
def view(s):
    return [tree_of('Each box: houses still open → best money from them', s, text=lambda c: ' '.join(map(str, s.nums[c.index:])) or '∅', opening=lambda s: ' '.join(map(str, s._args['nums'])))]
scene(198, 'brute', view=view, start='return visit(0)',
      plan=['Past the last house: nothing to gain', 'Try skip and take, keep the larger'],
      intro='Robbing a house rules out the next one. The direct way: at every house try both choices, skip it or take it, and compare the results. Skipping is tried first, so it runs past the last house before adding.',
      steps=[step('if index>=len(nums)', plan=0, tone='info', where=lambda s: first_base(s, lambda c: c.index >= len(s.nums)), title='Past the last house: 0',
                  say='No houses are left, so nothing more can be collected. Every branch that runs off the street ends this way.'),
             step('return max', plan=1, tone='good', title=lambda s: f'Houses {" ".join(map(str, s.nums[s.index:]))}: best is {s._ret}',
                  calc=lambda s: f'max(skip {kids(s)[0]}, take {s.nums[s.index]} + {kids(s)[1]}) = {s._ret}',
                  say=rob_say)],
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
def grow_say(s):
    a, b, run = s.nums[s.left], s.nums[s.right], s.dp[s.left] + 1
    had = s._prev.dp[s.right] if s._prev.dp else 1
    if a < b and run <= had: return f'{a} also fits before {b}, but gives length {run}, no longer than the {had} already found.'
    return lis_say(s)
def smaller_say(s):
    a, b = s.nums[s.left], s.nums[s.right]
    last = s.left == s.right - 1
    if last and not any(x < b for x in s.nums[:s.right]): return f'No earlier number is below {b}, so its best run stays 1: just itself.'
    if last: return f'The last check for {b}: {a} is too big, so the run ending in {b} stays {s.dp[s.right]}.'
    if s.right == 2: return f'{a} is not below {b}, so no run ending in {a} can take it.'
    if s._prev.right == s.right and s._prev.left is not None and s.nums[s._prev.left] >= b: return f'{a} is too big for {b} as well.'
    return f'A run must rise, and {a} is not below {b}.'
scene(300, 'brute', view=view, start='for right',
      gap=lambda s: f'{s.nums[0]} was taken first. Nothing comes before it, so its best run is 1: just itself.',
      plan=['Choose where a run ends', 'Look at every earlier number', 'Smaller? It can be extended by one'],
      intro='A run may skip numbers but must keep rising. For each number, find the longest run that ends with it by checking every earlier number.',
      steps=[step('dp[right]=max', plan=2, tone='good', title=lambda s: f'{s.nums[s.left]} → {s.nums[s.right]}: run of {s.dp[s.right]}',
                  calc=lambda s: f'best for {s.nums[s.right]} = max(current, {s.dp[s.left]} + 1) = {s.dp[s.right]}', say=grow_say),
             step('if nums[left]<nums[right]', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'{s.nums[s.left]} cannot come before {s.nums[s.right]}', say=smaller_say)],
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
                  say=lambda s: f'No run has been stored yet, so {s.number} starts one.' if len(s.tails) == 1 else f'{s.number} is larger than {s.tails[-2]}, the ' + ('only' if len(s.tails) == 2 else 'largest') + f' stored end, so a run of {len(s.tails)} now exists.'),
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
def pay_first(s):
    r = s.remaining; fits = [c for c in s.coins if c <= r]; vals = kids(s)[:len(fits)]; low = min(vals); coin = fits[vals.index(low)]
    if seen(s):
        return f'Amount {r} again, visit {seen(s) + 1}: nothing was saved, so it is re-solved.'
    if len(fits) == 1: return f'Only the {fits[0]} coin fits, so this costs one more than amount {r - fits[0]}.'
    if not low: return f'A single {r} coin pays this exactly, beating any mix of smaller coins.'
    if r == s._args['amount']: return f'For the full amount, start with a {coin}: the remaining {r - coin} needs only {plural(low, "coin")}.'
    return f'A best first coin is {coin}: it leaves {r - coin}, which needs {plural(low, "coin")}.'
def view(s):
    return [chips('Coin values (unlimited)', s.coins), coin_tree(s)]
scene(322, 'brute', view=view, start='answer=visit',
      plan=['Amount 0 needs no coins', 'Try every coin that fits, keep the fewest'],
      intro=lambda s: f'Pay {s.amount} with as few coins as possible. Always grabbing the largest coin gives 4 + 1 + 1, so instead try every coin as the next one. Coin 1 is tried first, so it dives to amount 0.',
      steps=[step('if remaining==0', plan=0, tone='good', where=lambda s: first_base(s, lambda c: c.remaining == 0), title='Nothing left to pay: 0 coins',
                  say='This route of coins adds up exactly. The coins used to get here are counted on the way back up.'),
             step('return 1+min', plan=1, tone='good', title=lambda s: f'Amount {s.remaining}: {plural(s._ret, "coin")}',
                  calc=lambda s: '1 + min(' + ', '.join(coins_fmt(x) for x in kids(s)[:sum(c <= s.remaining for c in s.coins)]) + f') = {s._ret}',
                  say=pay_first)],
      facts=lambda s: [('target', s.amount, 'alt'), ('calls drawn', sum(1 for c in s._calls if c.id and c.remaining >= 0), 'info')],
      outro=lambda s: f'{plural(s._result, "coin")} (3 + 3). Small amounts such as 2 were solved again in several branches.')

def view(s):
    a = s.amount; t = s.total if s._phase == 'step' else None
    dp = s.dp or []
    top = a if s._phase == 'end' else (t if t is not None else 0)
    vals = [coins_fmt(dp[k]) if dp and k <= top else None for k in range(a + 1)]
    fits = t is not None and s.coin <= t
    return [chips('Coin values', s.coins, mark={s.coins.index(s.coin): 'active' if fits else 'bad'} if t is not None else {}),
            array('Fewest coins for each amount (∞: none found yet)', vals, heads=list(range(a + 1)), ptr=[('now', t, 'active')],
                  arcs=[(t - s.coin, t, 'info', f'+{s.coin}')] if fits else [],
                  mark={a: 'good'} if s._phase == 'end' else ({t - s.coin: 'info'} if fits else {}))]
def before_best(s):
    dp = s._prev.dp
    return dp[s.total] if dp else float('inf')
def try_say(s):
    t, c = s.total, s.coin; got = 1 + s.dp[t - c]; had = before_best(s)
    if had == float('inf'): return f'The first way found to pay {t}: a {c} coin on top of the best for {t - c}.'
    if got < had: return f'Ending with a {c} takes {plural(got, "coin")} instead of {had}, so {t} improves.'
    if got == had: return f'Ending with a {c} also takes {plural(got, "coin")}. A tie, so the stored value stays.'
    return f'Ending with a {c} would need {got}, more than the {had} already found, so nothing changes.'
def big_say(s):
    t, c = s.total, s.coin; first = next(x for x in s.coins if x > t)
    if c == first: return f'A {c} coin is more than the whole amount {t}, so it cannot be the last coin.'
    return f'{c} is larger still than {t}, so this coin is passed over too.'
scene(322, 'fast', view=view, start='for total',
      plan=['Amount 0 needs no coins', 'For each amount, try each coin as the last one', 'Keep the fewest'],
      intro='Solve small amounts first. If the last coin has value c, the rest is the amount minus c, and its best answer is already stored.',
      steps=[step('if coin<=total', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Amount {s.total}: coin {s.coin} is too big',
                  say=big_say),
             step('dp[total]=min', plan=2, tone=lambda s: 'good' if 1 + s.dp[s.total - s.coin] < before_best(s) else 'info',
                  title=lambda s: f'Amount {s.total}, last coin {s.coin}',
                  calc=lambda s: f'1 + best for {s.total - s.coin} = {1 + s.dp[s.total - s.coin]}  →  keep {s.dp[s.total]}',
                  say=try_say)],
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
def set_say(s):
    half = s.total // 2; got = s.selected
    if s._branch: return f'This set makes {got}, and the numbers left over also make {s.total - got}.'
    if not s.mask: return f'The empty set sums to 0, {half} short. Every on/off pattern is one set, tried in turn.'
    if got > half: return f'{got} overshoots {half} by {got - half}, so this set cannot be one part.'
    on = [x for i, x in enumerate(s.nums) if s.mask >> i & 1]
    if len(on) == 1: return f'{got} on its own is {half - got} short of {half}.'
    tried = [sum(x for i, x in enumerate(s.nums) if m >> i & 1) for m in range(s.mask)]
    if got > max(t for t in tried if t <= half): return f'Adding {" and ".join(map(str, on))} gives {got}, the closest yet: only {half - got} to go.'
    return f'{" and ".join(map(str, on))} still leave {half - got} to find.'
scene(416, 'brute', view=view, start='for mask',
      plan=['Each half must reach half the total', 'Try the next set of numbers', 'Stop when a set sums to half'],
      intro=lambda s: f'The total is {sum(s.nums)}, so each part must sum to {sum(s.nums) // 2}. Find one set with that sum and the rest automatically matches. Try every set.',
      steps=[step('if selected==total//2', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Sum {s.selected}: ' + ('half found' if s._branch else 'not half'),
                  calc=lambda s: (' + '.join(str(x) for i, x in enumerate(s.nums) if s.mask >> i & 1) or 'no numbers') + f' = {s.selected}',
                  say=set_say)],
      facts=lambda s: [('half needed', sum(s.nums) // 2, 'alt'), ('sets tried', s._n - (s._phase == 'end'))],
      outro=lambda s: f'True: an equal split exists. Up to {2 ** len(s.nums)} sets may need to be summed, and the number doubles with each extra item.')

def sub_new(s): return s._phase == 'step' and s.subtotal is not None and s.dp[s.subtotal] and s._prev is not None and s._prev.dp is not None and not s._prev.dp[s.subtotal]
def view(s):
    t = sum(s.nums) // 2; new = sub_new(s)
    k = s.subtotal if s._phase == 'step' and s._sub == 'sum' else None
    tone = None if k is None else 'good' if new else 'info' if s.dp[k] else 'bad'
    i = None
    if s._phase == 'step' and s.number is not None: i = s.nums.index(s.number)
    dp = s.dp or []
    return [array('Numbers, used one at a time', s.nums, index=False, ptr=[('adding', i, 'active')], mark={k: 'done' for k in range(i or 0)}),
            array('Can this sum be made?', ['yes' if x else 'no' for x in dp] if dp else [None] * (t + 1), heads=list(range(t + 1)),
                  arcs=[(k - s.number, k, tone, f'+{s.number}')] if k is not None else [],
                  mark={**{k: 'info' for k, x in enumerate(dp) if x}, **({k: tone} if k is not None else {}), **({t: 'good'} if s._phase == 'end' and s._result else {})})]
def offer_say(s):
    if s.number == s.nums[0]: return f'Every sum marked yes can grow by {s.number}. Go from high sums to low, so {s.number} is not counted twice.'
    have = ', '.join(str(k) for k, x in enumerate(s.dp) if x)
    return f'Possible so far: {have}. Add {s.number} to each, keeping results up to {s.target}.'
def check_title(s):
    if sub_new(s): return f'Sum {s.subtotal} is now possible'
    return f'Sum {s.subtotal}: already possible' if s.dp[s.subtotal] else f'Sum {s.subtotal}: still out of reach'
def check_say(s):
    k, n = s.subtotal, s.number
    if sub_new(s): return reach_say(s)
    if s.dp[k]: return f'{k} was marked yes before the {n} arrived, so it stays yes.'
    return f'Making {k} with the {n} needs {k - n} from earlier numbers, and {k - n} is not possible.'
def reach_say(s):
    a = s.subtotal - s.number
    if not a: return f'The {s.number} on its own makes {s.number}.'
    if s.subtotal == s.target: return f'An earlier set made {a}. Adding {s.number} gives {s.target}, half of the total.'
    return f'The set that made {a} plus this {s.number} makes {s.subtotal}.'
scene(416, 'fast', view=view, start='for number',
      plan=['Only sum 0 is possible at first', 'Take the next number', 'Check each sum, high to low: can it be made now?'],
      intro=lambda s: f'Different sets often give the same sum, so remember only which sums are possible. The question becomes: can {sum(s.nums) // 2} be made?',
      steps=[step('for number in nums', plan=1, tone='info', expand=lambda s: ['offer'], title=lambda s: f'Now offer the number {s.number}',
                  say=offer_say, where=lambda s: s._branch),
             step('dp[subtotal]=dp[subtotal] or', plan=2, expand=lambda s: ['sum'],
                  tone=lambda s: 'good' if sub_new(s) else 'info' if s.dp[s.subtotal] else 'bad', title=check_title,
                  calc=lambda s: f'{s.subtotal} − {s.number} = {s.subtotal - s.number}: ' + ('yes' if s._prev.dp[s.subtotal - s.number] else 'no'),
                  say=check_say)],
      facts=lambda s: [('target sum', sum(s.nums) // 2, 'alt')],
      outro=lambda s: f'{sum(s.nums) // 2} can be made, so the answer is True. Each number updated one row of {sum(s.nums) // 2 + 1} yes/no cells instead of doubling the sets.')


# ---------------------------------------------------------------- 494 Target Sum
example(494, {'nums': [1, 1, 2], 'target': 2}, 2)
signed = lambda v: f'+{v}' if v > 0 else fmt(v)
def view(s):
    i = s.index if s._phase == 'step' else None
    return [array('Numbers: each gets a plus or a minus', s.nums, ptr=[('sign next', i, 'active')] if i is not None and i < len(s.nums) else [], mark={k: 'done' for k in range(i or 0)}),
            tree_of('Each box: running total → sign choices below that hit the target', s, text=lambda c: fmt(c.total), opening=lambda s: '0')]
def signs(s):
    by = {c.id: c for c in s._calls}; c = by[s._call.id]; out = []
    while c.index:
        p = by[c.parent]
        out.append(('+' if c.total > p.total else '−') + str(s.nums[p.index])); c = p
    return ' '.join(reversed(out))
def total_say(s):
    t, goal = fmt(s.total), fmt(s.target)
    if not any(c.done and c.index == len(s.nums) for c in s._calls if c.id != s._call.id):
        return f'All signs are chosen: {signs(s)} makes {t}. Only a total of {goal} counts.'
    if s._ret: return f'{signs(s)} lands exactly on {goal}, so this pattern counts.'
    return f'{signs(s)} makes {t}, not {goal}, so this pattern adds nothing.'
def both_say(s):
    a, b = kids(s); x = s.nums[s.index]; t = fmt(s.total)
    if seen(s): return f'Total {t} before the {x} was already solved on another route, yet it is walked all over again.'
    if a and b: return f'Both +{x} and −{x} lead to a hit from {t}, so their counts add.'
    if a: return f'Only +{x} leads to the target from {t}.'
    if b: return f'Only −{x} leads to the target from {t}.'
    return f'Neither +{x} nor −{x} can reach {fmt(s.target)} from {t}.'
scene(494, 'brute', view=view, start='return visit(0,0)',
      plan=['All signs chosen: does the total match?', 'Add the ways for plus and for minus'],
      intro=lambda s: f'Put + or − in front of every number so the result is {s.target}. Count the sign choices by trying both signs at every number. Plus is tried first, so the first pattern finished is all plus.',
      steps=[step('if index==len(nums)', plan=0, tone=lambda s: 'good' if s._ret else 'bad', where=lambda s: s._branch,
                  title=lambda s: f'Total {fmt(s.total)}: ' + ('counts as 1' if s._ret else 'counts as 0'),
                  say=total_say),
             step('return visit(index+1', plan=1, tone='info', title=lambda s: f'Total {fmt(s.total)} at position {s.index}: {plural(s._ret, "way")}',
                  calc=lambda s: f'plus side {kids(s)[0]} + minus side {kids(s)[1]} = {s._ret}',
                  say=both_say)],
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
def push_say(s, sign):
    u = s.total + sign * s.number; new, c = s.following[u], s.count
    op = ('+' if sign > 0 else '−') + str(s.number)
    if new > c: return f'{plural(new - c, "way")} already reached {fmt(u)}, and {c} more {"arrives" if c == 1 else "arrive"} from {fmt(s.total)}. One cell holds both.'
    if c == 2: return f'Both ways of making {fmt(s.total)} move together with {op}: one update instead of 2.'
    if c > 1: return f'All {c} ways of making {fmt(s.total)} move together with {op}: one update instead of {c}.'
    if sign > 0: return f'The one way of making {fmt(s.total)} takes {op} and opens total {fmt(u)}.'
    return f'From {fmt(s.total)} the other choice, {op}, leads to {fmt(u)}.'
scene(494, 'fast', view=view, start='for number',
      plan=['Start with total 0, made one way', 'Push every count to total + number', 'Push every count to total − number'],
      intro='Many sign patterns reach the same total. Instead of walking each one, keep one count per total and update all counts with each number.',
      steps=[step('following[total+number]', plan=1, tone='move', title=lambda s: f'{fmt(s.total)} + {s.number} = {fmt(s.total + s.number)}',
                  calc=lambda s: f'ways for {fmt(s.total + s.number)} is now {s.following[s.total + s.number]}',
                  say=lambda s: push_say(s, 1)),
             step('following[total-number]', plan=2, tone='move', title=lambda s: f'{fmt(s.total)} − {s.number} = {fmt(s.total - s.number)}',
                  calc=lambda s: f'ways for {fmt(s.total - s.number)} is now {s.following[s.total - s.number]}',
                  say=lambda s: push_say(s, -1))],
      facts=lambda s: [('target', s.target, 'alt')],
      outro=lambda s: f'{plural(s._result, "way")} make {s.target}. The work grew with the number of different totals, not with every sign pattern.')


# ---------------------------------------------------------------- 516 Longest Palindromic Subsequence
example(516, {'s': 'abcab'}, 3)
def view(s):
    return [tree_of('Each box: stretch of text → longest palindrome inside', s, text=lambda c: s.s[c.left:c.right + 1] or 'empty', opening=lambda s: s._args['s'])]
def one_say(s):
    c = s.s[s.left]
    if seen(s): return f'"{c}" at position {s.left} is solved a {nth(seen(s) + 1)} time: still 1.'
    return f'"{c}" alone reads the same both ways, so it scores 1.'
def drop_say(s):
    a, b = kids(s); l, r = s.s[s.left], s.s[s.right]
    return f'"{l}" and "{r}" cannot pair up. Without "{l}" the best is {a}; without "{r}" it is {b}.'
scene(516, 'brute', view=view, start='return visit(0',
      plan=['Empty or one letter: length 0 or 1', 'Ends match: use both, solve the inside', 'Ends differ: drop one end or the other'],
      intro='A palindrome may skip letters. Look at the two ends of a stretch: either both can be used, or at least one of them must be left out. It shrinks to single letters before adding anything.',
      steps=[step('if left>right', plan=0, tone='info', where=lambda s: s._branch, title='Nothing left inside: 0', say='The two chosen letters were neighbours, so there is nothing between them.'),
             step('if left==right', plan=0, tone='info', where=lambda s: s._branch, title=lambda s: f'One letter "{s.s[s.left]}": length 1', say=one_say),
             step('if s[left]==s[right]', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'Both ends are "{s.s[s.left]}": length {s._ret}',
                  calc=lambda s: f'2 + {kids(s)[0]} = {s._ret}', say='Matching ends wrap around the best palindrome found between them.'),
             step('return max', plan=2, tone='info', title=lambda s: f'"{s.s[s.left]}" ≠ "{s.s[s.right]}": keep {s._ret}',
                  calc=lambda s: f'max({kids(s)[0]}, {kids(s)[1]}) = {s._ret}', say=drop_say)],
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
def row_say(s):
    if s.left == len(s.s) - 1: return 'One letter reads the same both ways, so it scores 1. Rows are filled from the last letter upward.'
    return f'Now stretches starting at position {s.left}. The first is "{s.s[s.left]}" alone, worth 1.'
def wrap_say(s):
    l, r = s.left, s.right; c = s.s[l]; inner = s.s[l + 1:r]
    return f'The two "{c}" ends wrap around "{inner}". Its stored {s.dp[l][r] - 2} (diagonal) gains 2.'
def shed_say(s):
    l, r = s.left, s.right; x, y = s.s[l], s.s[r]; A, B = s.s[l + 1:r + 1], s.s[l:r]
    a, b = s.dp[l + 1][r], s.dp[l][r - 1]
    if r - l == 1:
        if l == len(s.s) - 2: return f'"{x}" ≠ "{y}", so one must go: the cell below keeps "{y}", the cell to the left keeps "{x}".'
        return f'Two different letters, "{x}" and "{y}": only one of them can be kept.'
    if l == 0 and r == len(s.s) - 1: return f'The whole text: without the first "{x}" is "{A}", without the last "{y}" is "{B}". Both hold {a}.'
    return f'"{x}" and "{y}" do not pair. "{A}" holds {a} and "{B}" holds {b}, so "{s.s[l:r + 1]}" keeps {max(a, b)}.'
scene(516, 'fast', view=view, start='for left',
      plan=['One letter: length 1', 'Ends match: 2 + the inside', 'Ends differ: best after dropping one end'],
      intro='Store one answer per stretch. Every stretch depends only on shorter ones, so fill the table from the last starting letter back to the first.',
      steps=[step('dp[left][left]=1', plan=0, tone='info', title=lambda s: f'Single letter "{s.s[s.left]}": 1', say=row_say),
             step('dp[left][right]=2+', plan=1, tone='good', title=lambda s: f'Ends "{s.s[s.left]}" match: {s.dp[s.left][s.right]}',
                  calc=lambda s: f'2 + {s.dp[s.left][s.right] - 2} = {s.dp[s.left][s.right]}', say=wrap_say),
             step('dp[left][right]=max', plan=2, tone='info', title=lambda s: f'"{s.s[s.left]}" ≠ "{s.s[s.right]}": keep {s.dp[s.left][s.right]}',
                  calc=lambda s: f'max({s.dp[s.left + 1][s.right]}, {s.dp[s.left][s.right - 1]}) = {s.dp[s.left][s.right]}',
                  say=shed_say)],
      facts=lambda s: [('stretch', f'"{s.s[s.left:lps_cell(s)[1] + 1]}"', 'active')] if s._phase == 'step' else [],
      outro=lambda s: f'Length {s._result}, read from the top-right cell. Each stretch was solved exactly once.')


# ---------------------------------------------------------------- 55 Jump Game
def jump_view(s, pos, arcs, window=None, mark=None):
    return array('Longest jump allowed from each position', s.nums, ptr=pos, arcs=arcs, window=window, mark=mark)
def view(s):
    i = s.index if s._phase == 'step' else None
    jump = s.jump if i is not None and s._ret is None and s.jump and s.jump <= s.nums[i] else None
    dead = {c.index for c in s._calls if c.id and c.done and c.ret is False}
    if i is not None and s._ret is False: dead.add(i)
    to = min(i + jump, len(s.nums) - 1) if jump else None
    return [jump_view(s, [('at', i, 'active')] + ([('to', to, 'info')] if jump else []), [], mark={**{k: 'bad' for k in dead}, **({to: 'info'} if jump and to not in dead else {})}),
            tree_of('Each box: a position → can the end be reached from it?', s, text=lambda c: f'at {c.index}', show=lambda v: 'yes' if v else 'no', opening=lambda s: 'at 0')]
def jump_say(s):
    i, j = s.index, s.jump; to = i + j
    if any(c.done and c.index == to and c.ret is False for c in s._calls if c.id):
        return f'Jump {j} from position {i} lands on {to}, which already failed once, but nothing remembers that.'
    return f'Jump {j} from position {i} lands on {to}. Ask again from there.'
def stuck_say(s):
    i = s.index; v = s.nums[i]
    if seen(s): return f'Position {i} again, a {nth(seen(s) + 1)} visit. It failed before, but that was not remembered.'
    if not v: return 'The number here is 0, so no jump can leave it.'
    if v == 1: return 'Its only jump, one step ahead, led to a dead end.'
    return f'Every jump of length 1 to {v} from here led to a dead end.'
scene(55, 'brute', view=view, start='return visit(0)',
      plan=['At or past the last position: success', 'Try every jump length from here', 'All of them fail: dead end'],
      intro='A number says how far one jump may go. Try every jump length from position 0, then again from each landing spot.',
      steps=[step('if index>=len(nums)-1', plan=0, tone='good', where=lambda s: s._branch, title='The last position is reached', say='The end is reachable along this route.'),
             step('if visit(index+jump)', plan=1, tone='info', before=True,
                  title=lambda s: f'From position {s.index}: jump {s.jump}', say=jump_say),
             step('return False', plan=2, tone='bad', title=lambda s: f'Position {s.index} is a dead end',
                  say=stuck_say)],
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
money = lambda v: '−∞' if v == float('-inf') else fmt(v)
def view(s):
    live = s._phase == 'step'
    d = s.day if live else None
    return [chips('Price on day 0, 1, 2, …', s.prices, mark={d: 'active'} if d is not None and d < len(s.prices) else {}),
            tree_of('Each box: day, holding (H) or free (F) → best money from there', s, text=lambda c: f'{c.day}{"H" if c.holding else "F"}', show=money, limit=12, opening=lambda s: '0F')]
def over_say(s):
    k = seen(s) + 1
    if s.holding:
        if k == 1: return 'The days ran out with the share unsold. Such a path is ruled out with minus infinity.'
        return f'This is the {nth(k)} path to run out of days still holding, so it is thrown out too.'
    if k == 1: return 'The days are over and nothing is held, so there is nothing more to earn.'
    return f'This is the {nth(k)} path to finish without a share. It adds nothing further.'
def hold_say(s):
    keep, sold = kids(s); p = s.prices[s.day]; total = p + sold
    if seen(s): return f'Day {s.day} while holding was solved already. It is worked out again, still {money(s._ret)}.'
    if keep == float('-inf'): return f'On the last day, keeping would strand the share, so sell at {p}.'
    if total > keep: return f'Selling at {p} now is worth {total}, more than the {money(keep)} from holding on.'
    if total == keep: return f'Selling at {p} and holding both lead to {total}. Either choice is optimal here.'
    return f'Holding on is worth {money(keep)}, while selling at {p} now gets only {total}.'
def free_say(s):
    wait, held = kids(s); p = s.prices[s.day]; buy = held - p
    if seen(s): return f'Day {s.day} while free was solved already. The same branches are walked to get {money(s._ret)} again.'
    if held == float('-inf'): return f'A share bought at {p} on the last day could never be sold, so just wait.'
    if buy > wait: return f'Buying at {p} leads to {money(buy)}, better than the {money(wait)} from waiting.'
    if buy == wait: return f'Waiting and buying at {p} both lead to {money(wait)}. Either choice is optimal here.'
    return f'Waiting earns {money(wait)}, while buying at {p} would end at only {money(buy)}.'
def omitted122(frames):
    ends, holding, free = (sum(f['plan'] == plan for f in frames) for plan in range(3))
    return f'{free} buy-or-wait choices, {holding} sell-or-hold choices, and {ends} paths ended.'


scene(122, 'brute', view=view, start='return visit(0',
      plan=['No days left: a share still held is worthless', 'Holding: keep it or sell today', 'Free: wait or buy today'],
      intro='Each day there is a choice: buy or wait when free, sell or keep when holding one share. The direct way follows every possible sequence of choices. Waiting is tried first, so the first path finished never buys.',
      condense=(32, 12, omitted122),
      steps=[step('if day==len(prices)', plan=0, tone=lambda s: 'bad' if s.holding else 'info', where=lambda s: s._branch,
                  title=lambda s: 'Ended still holding: rejected' if s.holding else 'Ended free: 0 more',
                  say=over_say),
             step('if holding:return max', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'Day {s.day}, holding: {money(s._ret)}',
                  calc=lambda s: f'max(keep {money(kids(s)[0])}, sell {s.prices[s.day]} + {money(kids(s)[1])}) = {money(s._ret)}',
                  say=hold_say),
             step('return max(visit(day+1,False)', plan=2, tone='good', title=lambda s: f'Day {s.day}, free: {money(s._ret)}',
                  calc=lambda s: f'max(wait {money(kids(s)[0])}, buy −{s.prices[s.day]} + {money(kids(s)[1])}) = {money(s._ret)}',
                  say=free_say)],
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
                  say=lambda s: f'Buy at {s.prices[s.day - 1]} yesterday and sell at {s.prices[s.day]} today.' if s.prices[s.day] > s.prices[s.day - 1] else f'Holding as the price moves from {s.prices[s.day - 1]} to {s.prices[s.day]} adds nothing, so skip this pair.')],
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
      outro=lambda s: f'{s._result} time units. The clock was simulated decision by decision, rescanning every task each time.')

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
def made_say(s):
    d = depth_of(s); prefix = s.word[:d]
    old = next((w for a, w in s.operations[:len(s.results or [])] if a == 'insert' and w.startswith(prefix)), None)
    if old: return f'"{prefix}" is already a path because of "{old}", so reuse it. No new node.'
    if d == 1: return f'Nothing starts with "{s.char}" yet, so create it under the root.'
    return f'No stored word starts "{prefix}", so create a new node for "{s.char}".'
def walk_say(s):
    d = depth_of(s)
    if d == 1: return f'Looking for "{s.word}": the root has a "{s.char}" child, so step onto it.'
    return f'"{s.word[:d]}" is on a path: {d} of {len(s.word)} letters of "{s.word}" matched.'
scene(208, 'fast', view=view, start='for action,word',
      plan=['Walk one letter at a time from the root', 'Insert: create missing letters, mark the end', 'Lookup: a missing letter means no', 'Whole word needs an end mark; a prefix does not'],
      intro='Store words letter by letter in a tree. Words with the same beginning share the same path, so a lookup only follows its own letters.',
      gap=lambda s: 'The lookup checks for a child named ' + ' and '.join(f'"{v["char"]}"' for _, v in s._gap) + ' at the end of the highlighted path.',
      steps=[step('node=node.setdefault', plan=1, tone='move', **tag('char'),
                  title=lambda s: f'Add "{s.word}": letter "{s.char}"',
                  say=made_say),
             step('node["#"]=True', plan=1, tone='good', **tag('mark'), title=lambda s: f'Mark the end of "{s.word}"',
                  say='The end mark records that a whole word stops here, not just that letters pass through.'),
             step('node=node[char]', plan=0, tone='info', **tag('char'), title=lambda s: f'{OPNAME[s.action].capitalize()} "{s.word}": follow "{s.char}"',
                  say=walk_say),
             step('results.append(found', plan=lambda s: 3 if s.found else 2, tone=lambda s: 'good' if s.results[-1] else 'bad', **tag('done'),
                  title=lambda s: f'{OPNAME[s.action].capitalize()} "{s.word}": {shown(s.results[-1])}',
                  say=lambda s: f'No stored word continues with "{s.char}" here, so the search stops at once. Other words are never looked at.' if not s.found else
                      'The path exists, and a prefix needs nothing more.' if s.action == 'startsWith' else
                      'The path exists and ends on an end mark, so the word was inserted.' if s.results[-1] else
                      'The path exists, but no end mark: it is only the start of longer words.')],
      facts=lambda s: [('words stored', sum(1 for a, _ in s.operations[:len(s.results or [])] if a == 'insert') + (1 if s._phase == 'step' and s._sub == 'mark' else 0), 'info')],
      outro=lambda s: 'Every operation took at most one step per letter of its word, however many words are stored.')


# ---------------------------------------------------------------- 739 Daily Temperatures
example(739, {'temperatures': [60, 70, 80, 40, 30, 50, 95, 60]}, [1, 1, 4, 2, 1, 1, 0, 0])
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
def found_say(s):
    passed = s.right - s.left - 1
    now, then = s.temperatures[s.right], s.temperatures[s.left]
    if not passed and not s.left: return f'The very next day already beats {then}, so one look is enough.'
    if not passed: return f'{now} is above {then} straight away: day {s.left} waits just 1.'
    return f'The first warmer day comes after passing {plural(passed, "colder day")}. Stop scanning for day {s.left}.'
def colder_say(s):
    l, r = s.left, s.right; t = s.temperatures
    if r == len(t) - 1: return f'No days are left, so day {l} keeps its 0.'
    return f'{t[r]} does not beat {t[l]}, so day {l} has to look further.'
scene(739, 'brute', view=view, start='for left',
      gap=lambda s: f'the last day ({s.temperatures[-1]}) was taken too. No day comes after it, so it keeps 0.',
      plan=['Take each day in turn', 'Scan forward until a warmer day', 'Record the distance'],
      intro='For each day, how long until a warmer one? The direct way: from every day, look ahead one day at a time.',
      steps=[step('answer[left]=right-left', plan=2, tone='good', title=lambda s: f'Day {s.right} is warmer than day {s.left}',
                  calc=lambda s: f'{s.temperatures[s.right]} > {s.temperatures[s.left]}  →  wait {s.right - s.left}',
                  say=found_say),
             step('if temperatures[right]>temperatures[left]', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Day {s.right} is not warmer than day {s.left}',
                  calc=lambda s: f'{s.temperatures[s.right]} ≤ {s.temperatures[s.left]}',
                  say=colder_say)],
      facts=lambda s: [('comparisons', s._n - (s._phase == 'end'), 'info')],
      outro=lambda s: 'The same later days were read again and again, once for every earlier day still waiting.')

def view(s):
    live = s._phase == 'step'
    i = s.index if live else None
    got = s._sub == 'pop'
    st_ = s.stack or []
    return [days_panel(s, [('today', i, 'active')] + ([('old', s.previous, 'good')] if live and got else []),
                       mark={**{k: 'info' for k in st_}, **({s.previous: 'good'} if live and got else {})}),
            waits(s, {s.previous: 'good'} if live and got else {}),
            stack('Days still waiting (day: temperature)', st_, show=lambda k: f'{k}: {s.temperatures[k]}')]
def wait_say(s):
    i = s.index; t = s.temperatures; now = t[i]
    if len(s.stack) == 1:
        if not i: return f'No earlier day is waiting, so {now} just joins the stack.'
        return f'Every earlier day has its answer, so {now} waits alone.'
    below = t[s.stack[-2]]
    if len(s.stack) == 2 and s._prev._sub != 'pop': return f'{now} is not warmer than {below}, so it answers nobody. It waits on top, where the next day checks first.'
    if s._prev._sub == 'pop': return f'{now} has answered all it can: {below} is not colder, so nothing deeper is either.'
    return f'Still no warmth: {now} joins above {below}, keeping the coolest on top.'
scene(739, 'fast', view=view, start='for index',
      plan=['Look at today', 'Warmer than the latest waiting day? Answer it', 'Today joins the waiting days'],
      intro='Flip the question: each new day answers the earlier, colder days still waiting. Keep those on a stack, coolest on top.',
      steps=[step('answer[previous]=', plan=1, tone='good', expand=lambda s: ['pop'], title=lambda s: f'Day {s.index} answers day {s.previous}',
                  calc=lambda s: f'{s.index} − {s.previous} = {s.index - s.previous} day{"s" if s.index - s.previous > 1 else ""}',
                  say=lambda s: f'{s.temperatures[s.index]} is warmer than {s.temperatures[s.previous]}, and no day in between was. It leaves the stack for good.'),
             step('stack.append', plan=2, tone='move', title=lambda s: f'Day {s.index} waits',
                  say=wait_say)],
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
def union_say(s):
    if len(s._args['intervals']) - len(s.work) == 1:
        return 'They share time, so one interval covering both replaces them. Restart, since the wider one may reach others.'
    return f'{span_text(s.a)} and {span_text(s.b)} share time, leaving {len(s.work)} intervals. Start the pair search over.'
def apart_say(s):
    lo, hi = sorted([list(s.a), list(s.b)])
    if list(lo) not in s._args['intervals']: return f'Even the widened {span_text(lo)} ends before {span_text(hi)} starts, a gap of {hi[0] - lo[1]}.'
    return f'{span_text(hi)} starts {hi[0] - lo[1]} after {span_text(lo)} ends, so these two cannot merge.'
scene(56, 'brute', view=view, start='while changed',
      gap=lambda s: f'{span_text(s.work[-1])} is last in the list, so it has no partner left to test.',
      plan=['Compare every pair', 'Overlap: replace both with their union', 'Start over until nothing changes'],
      intro='Two intervals overlap when the later start is not after the earlier end. The direct way: look for any overlapping pair, merge it, and start again.',
      steps=[step('work.pop(right)', plan=1, tone='good', expand=lambda s: ['merge'], title=lambda s: f'Merge into {span_text(s.work[s.left])}',
                  calc=lambda s: f'{span_text(s.a)} + {span_text(s.b)} = {span_text(s.work[s.left])}',
                  say=union_say),
             step('if max(a[0],b[0])<=min(a[1],b[1])', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'{span_text(s.a)} and {span_text(s.b)}: apart',
                  calc=lambda s: f'later start {max(s.a[0], s.b[0])} > earlier end {min(s.a[1], s.b[1])}', say=apart_say)],
      facts=lambda s: [('intervals left', len(s.work or s.intervals), 'info')],
      outro=lambda s: 'No pair overlaps any more. Each merge restarted the search, so 1–3 was checked against 8–10, then 5–10, then 2–10.')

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
                  say=lambda s: f'{s.end} reaches past {s._prev.answer[-1][1]}, so the block end moves out to {s.end}.' if s.end > s._prev.answer[-1][1] else f'{s.start}–{s.end} lies inside the block, so its end stays.'),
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
def full_say(s):
    if s.index < len(s.rooms) - 1: return f'{s.finish} is after {s.start}, so this meeting cannot use it. Try room {s.index + 2}.'
    if len(s.rooms) == 1: return f'The only room runs until {s.finish}, so there is nowhere else to look.'
    every = 'both' if len(s.rooms) == 2 else f'all {len(s.rooms)}'
    return f'That was the last room: {every} are still in use at {s.start}.'
scene(253, 'brute', view=view, start='for start,end',
      plan=['Take meetings in start order', 'Try each room: is it free by now?', 'None free: open a new room'],
      intro='Handle meetings in the order they start. For each one, walk along the rooms until one has finished, and open a new room only if none has.',
      steps=[step('rooms[index]=end', plan=1, tone='good', expand=lambda s: ['reuse'], title=lambda s: f'Reuse room {s.index + 1} for {s.start}–{s.end}',
                  say=lambda s: f'Its last meeting is over by {s.start}, so it is now busy until {s.end}.'),
             step('if finish<=start', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['busy'], title=lambda s: f'Room {s.index + 1} is still busy',
                  calc=lambda s: f'free at {s.finish}, needed at {s.start}', say=full_say),
             step('else:rooms.append', plan=2, tone='info', expand=lambda s: ['new'], title=lambda s: f'Open room {len(s.rooms)} for {s.start}–{s.end}',
                  say=lambda s: 'The first meeting needs a room.' if len(s.rooms) == 1 else f'Nothing is free at {s.start}, so the number of rooms rises to {len(s.rooms)}.')],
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
                  calc=lambda s: f'{s.ends[s.finish - 1]} ≤ {s.start}  →  running {s.active}', say=lambda s: f'The meeting ending at {s.ends[s.finish - 1]} is over by {s.start}, so one room is free again.'),
             step('best=max', plan=lambda s: 3 if s.best > (s._prev.best or 0) else 2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Start at {s.start}: {s.active} running',
                  calc=lambda s: f'most at once = {s.best}',
                  say=lambda s: ('The first meeting starts, so one room is needed.' if s.best == 1 else f'{s.active} meetings now overlap, more than ever before, so room {s.active} must be added.') if s.best > (s._prev.best or 0) else f'{s.active} overlap now, within the {s.best} rooms already counted.')],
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
def run_say(s):
    l, r, h = s.left, s.right, s.minimum; w = r - l + 1; area = h * w; had = s._prev.best or 0
    if area > had:
        if w == 1: return f'Bar {l} alone is {h} tall, the largest rectangle so far.'
        if h == min(s.heights[l:r]) and w == 3: return f'The height is still {h}, but one more bar of width lifts the area past {had}.'
        return f'Width {w} times height {h} gives {area}, passing {had}.'
    if area == s.best: return f'{area} only matches the best, so nothing changes.'
    if w == 1: return f'Bar {l} alone gives {area}, short of {s.best}. Now stretch right from here.'
    if s.heights[r] == h and h < min(s.heights[l:r]): return f'Bar {r} is only {h} tall and caps the whole run: {area} does not beat {s.best}.'
    if r == len(s.heights) - 1: return f'The last bar is in: width {w} at height {h} gives {area}, under {s.best}.'
    return f'Height {h} still limits this run, {s.best - area} short of the best.'
scene(84, 'brute', view=view, start='for left',
      plan=['Fix the left edge', 'Stretch right, tracking the shortest bar', 'Area = shortest × width'],
      intro='A rectangle across several bars can only be as tall as the shortest of them. The direct way: measure every run of neighbouring bars.',
      steps=[step('best=max', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info',
                  title=lambda s: (f'Bar {s.left} alone' if s.left == s.right else f'Bars {s.left} to {s.right}') + (': new best' if s.best > (s._prev.best or 0) else ''),
                  calc=lambda s: f'{s.minimum} × {s.right - s.left + 1} = {s.minimum * (s.right - s.left + 1)}',
                  say=run_say)],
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
def shut_say(s):
    h = s.heights[s.bar]; i = s.index
    if s._prev.best == 0: return f'The {s.heights[i]} at position {i} is lower than {h}, so this bar stops there. Nothing lower is on its left, so it reaches the start.'
    lead = 'The final 0' if i == len(s.heights) else f'The {s.heights[i]} at position {i}'
    left = f'the {s.heights[s.left - 1]} at position {s.left - 1} blocks the left' if s.left else 'nothing blocks the left'
    return f'{lead} ends height {h} on the right, and {left}.'
def join_say(s):
    i = s.index
    if i == len(s.heights): return 'The closing 0 has emptied the stack of all real bars.'
    h = s.heights[i]
    if not i: return f'Height {h} has no right edge yet, so it waits for a lower bar. Waiting heights never drop.'
    if len(s.stack) == 1: return f'Nothing lower than {h} is to its left, so it could reach back to the start.'
    below = s.heights[s.stack[-2]]
    if s._prev._sub == 'pop': return f'Every taller bar has closed. {h} now rests on {below}, and may still widen.'
    return f'{h} is not lower than {below}, so nothing closes. It waits on top.'
scene(84, 'fast', view=view, start='for index',
      plan=['Bars wait while heights do not drop', 'A lower bar arrives: close taller ones', 'Width reaches back to the bar below'],
      intro='Ask, for each bar, how wide a rectangle of its full height can be. It ends where a lower bar appears on each side, and a stack finds both.',
      steps=[step('best=max', plan=2, tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'info', expand=lambda s: ['pop'],
                  title=lambda s: f'Close height {s.heights[s.bar]}: width {s.right - s.left + 1}',
                  calc=lambda s: f'{s.heights[s.bar]} × {s.right - s.left + 1} = {s.heights[s.bar] * (s.right - s.left + 1)}  →  best {s.best}',
                  say=shut_say),
             step('stack.append', plan=0, tone='move', title=lambda s: f'Position {s.index} joins the stack',
                  say=join_say)],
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
def scan_say(s):
    vals = s.nums[s.left:s.left + s._sub + 1]; top = max(vals); x = vals[-1]
    if s._sub == s.k - 1:
        if x == top: return f'The last number read, {fmt(x)}, takes over, so {fmt(top)} is recorded.'
        if vals[0] == top: return f'{fmt(top)}, the oldest number in this window, still leads. It drops out at the next slide.'
        return f'{fmt(top)} from the middle holds against {fmt(x)}, so it is recorded.'
    if not s._sub:
        if not s.left: return 'The first window starts at position 0. Read its numbers one by one.'
        return f'The window slides to position {s.left}. The {fmt(x)} was read a moment ago, yet it is read again.'
    return f'Largest so far in this window is {fmt(top)}.'
scene(239, 'brute', view=view, start='for left',
      plan=['Place the window', 'Read every number in it', 'Record the largest'],
      intro=lambda s: f'Report the largest number in every window of {s.k} neighbours. The direct way: read all {s.k} numbers of each window.',
      steps=[step('answer.append', plan=lambda s: 2 if s._sub == s.k - 1 else 1, tone=lambda s: 'good' if s._sub == s.k - 1 else 'info', expand=lambda s: range(s.k),
                  title=lambda s: f'Window maximum is {max(s.nums[s.left:s.left + s.k])}' if s._sub == s.k - 1 else f'Read {fmt(s.nums[s.left + s._sub])}',
                  say=scan_say)],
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
def beaten_say(s):
    n, x = fmt(s.number), fmt(s.nums[s._prev.queue[-1]])
    if x == '1': return f'{x} is older and smaller than {n}, so it leaves the window first and can never be the maximum.'
    if len(s.queue) == 0:
        p = s._prev; chained = p.right == s.right and list(p.queue) == list(p._prev.queue or [])[:-1]
        if chained: return f'{x} falls as well, leaving nothing that can rival {n}.'
        return f'{x} is older and smaller than {n}, so it can never win. The queue is now empty.'
    return f'{n} is at least {x} and stays in the window longer, so {x} is useless now.'
def tail_say(s):
    n = fmt(s.number)
    if len(s.queue) > 1:
        ahead = fmt(s.nums[s.queue[-2]])
        return f'{n} is smaller than {ahead}, but outlasts it, so it waits behind.'
    if not s.right: return f'The queue is empty, so {n} starts it.'
    return f'Nothing larger survives, so the newcomer {n} leads the queue.'
def lead_say(s):
    q = s.queue[0]; v = fmt(s.nums[q])
    if q == s.right: return f'The newcomer {v} is at the front, so it is this window\'s maximum.'
    return f'Window {s.left} to {s.right}: {v} at position {q} is still inside, so it leads without a scan.'
scene(239, 'fast', view=view, start='for right',
      plan=['Drop a front that left the window', 'Drop smaller numbers from the back', 'Add the newcomer', 'The front is the maximum'],
      intro='A number that is smaller than a newer one can never be a maximum again. Keep only the numbers that still could be, largest first.',
      steps=[step('while queue and queue[0]<left', plan=0, tone='bad', where=popped, title=lambda s: f'{fmt(s.nums[s._prev.queue[0]])} slid out of the window',
                  say=lambda s: f'Position {s._prev.queue[0]} is left of the window now, so it cannot count any more.'),
             step('while queue and nums[queue[-1]]<=number', plan=1, tone='bad', where=popped, title=lambda s: f'{fmt(s.number)} beats {fmt(s.nums[s._prev.queue[-1]])}: drop it',
                  say=beaten_say),
             step('queue.append', plan=2, tone='move', title=lambda s: f'{fmt(s.number)} joins the back', say=tail_say),
             step('if left>=0', plan=3, tone='good', where=lambda s: s.left >= 0, title=lambda s: f'Window maximum is {fmt(s.answer[-1])}',
                  say=lead_say)],
      facts=lambda s: [('window size', s.k, 'alt')],
      outro=lambda s: 'Each number joined the queue once and left at most once, so the whole pass is linear.')
