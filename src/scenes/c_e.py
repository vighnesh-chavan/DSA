"""Sheet C, Group E."""
from scene import *

def listed(values):
    items = [fmt(v) for v in values]
    if not items: return 'nothing'
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]
def gapped(s, prefix):
    """Variables of the undrawn passes of the loops whose header starts with prefix."""
    return [v for loop, v in s._gap if loop.startswith(prefix)]
plural = lambda n, word: f'{n} {word}' + ('' if n == 1 else 's')

count_e = lambda n: '1 entry' if n == 1 else f'{n} entries'
COLOR_E = {0: '0 (red)', 1: '1 (blue)'}

def tree_nodes(root):
    """Every node of a tree, level by level, with its depth."""
    out, todo = [], [(root, 0)] if root is not None else []
    for node, depth in todo:
        out.append((node, depth))
        todo += [(c, depth + 1) for c in (node.left, node.right) if c is not None]
    return out

def inorder(node):
    return [] if node is None else inorder(node.left) + [node] + inorder(node.right)

# ---------------------------------------------------------------- 637 Average of Levels in Binary Tree
example(637, {'root': [3, 9, 20, 5, None, 15, 7]}, [3.0, 14.5, 9.0])
def levels637(s):
    out = {}
    for node, depth in tree_nodes(s._init.root): out.setdefault(depth, []).append(node)
    return out
def view637b(s):
    lv = levels637(s); done = len(s.answer or [])
    taken = [n for depth in sorted(lv) for n in lv[depth]]
    end = s._phase == 'end'
    mark = {n: 'info' for n in s.queue or [] if s._phase != 'start'}
    if s.node is not None and not end:
        for n in taken[:taken.index(s.node)]: mark[n] = 'done'
        mark[s.node] = 'active'
    if end: mark = {n: 'done' for n in taken}
    row = -1 if end else next((d for d in lv if s.node in lv[d]), 0)
    rows = []
    for d in sorted(lv):
        known = [n.val for n in lv[d]] if d < done else list(s.values or []) if d == done == row and s._phase == 'step' else []
        rows.append([d, ', '.join(map(fmt, known)), fmt(float(s.answer[d])) if d < done else ''])
    return [tree('Tree (blue = waiting in the queue)', s._init.root, mark=mark),
            table('Levels', ['level', 'values', 'average'], rows, mark={row: 'active'}, side=True)]
def read637b(s):
    d = len(s.answer); size = len(levels637(s)[d]); got = len(s.values); kids = [c.val for c in (s.node.left, s.node.right) if c is not None]
    tail = f'Its children {listed(kids)} join the back of the queue.' if len(kids) > 1 else f'Its only child {kids[0]} joins the back of the queue.' if kids else 'It has no children to add.'
    if d == 0: return 'The queue hands out nodes level by level. The root is alone on level 0. ' + tail
    return f'Node {s.node.val} is {got} of {size} on level {d}. ' + tail
def avg637b(s):
    d = len(s.answer) - 1; v = s.values
    if d == 0: return 'The level is complete once as many nodes have left the queue as it held at the start. One value is its own average.'
    if d == 2: return 'These three are the last level: the queue is now empty, so there is nothing deeper.'
    return f'Both nodes of level {d} are in. The queue now holds only the next level, so the two never mix.'
scene(637, 'brute', view=view637b, start='while queue',
      plan=['Take one whole level from the queue', 'Queue the children for the next level', 'Add the level up and divide by its size'],
      intro='A queue visits a tree one level at a time. Collect the values of each level into a list, then average that list.',
      steps=[step('if node.right', plan=1, tone='move', title=lambda s: f'Read node {s.node.val}', say=read637b),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Level {len(s.answer) - 1} averages {fmt(float(s.answer[-1]))}',
                  calc=lambda s: (f'({" + ".join(map(str, s.values))}) ÷ {len(s.values)} = ' if len(s.values) > 1 else f'{s.values[0]} ÷ 1 = ') + fmt(float(s.answer[-1])),
                  say=avg637b)],
      facts=lambda s: [('answer', None if s.answer is None else count_e(len(s.answer)), 'good')],
      outro='Each node was handled once. But every level was kept as a list only to be added up, and an average needs just a total and a count.')

def view637f(s):
    order = [c.node for c in s._calls if c.name == 'visit' and c.node is not None]
    end = s._phase == 'end'
    totals, counts = s.totals or [], s.counts or []
    mark = {n: 'done' for n in order[:-1]}
    if order: mark[order[-1]] = 'active'
    if end or s._sub is not None: mark = {n: 'done' for n, d in tree_nodes(s._init.root)}
    if s._sub is not None: mark.update({n: 'active' for n, d in tree_nodes(s._init.root) if d == s._sub})
    rows = []
    for d in range(3):
        avg = fmt(float(totals[d] / counts[d])) if d < len(totals) and (end or (s._sub is not None and d <= s._sub)) else ''
        rows.append([d] + ([totals[d], counts[d]] if d < len(totals) else ['', '']) + [avg])
    row = s._sub if s._sub is not None else s.depth if s._phase == 'step' else -1
    return [tree('Tree (orange = current)', s._init.root, mark=mark),
            table('One slot per level', ['level', 'total', 'count', 'average'], rows, mark={row: 'active'}, side=True)]
def add637(s):
    d, v, c = s.depth, s.node.val, s.counts[s.depth]
    if d == 0: return 'The call knows its own depth, so the root goes straight into slot 0: add its value to the total and 1 to the count.'
    if c == 1: return f'First visit to depth {d}, so a new slot opens with total {v} and count 1.'
    if v == 7: return '7 comes right after 15, also at depth 2, so it joins the same slot.'
    return f'{v} is at depth {d}, so it joins that slot, although other branches were visited in between.'
scene(637, 'fast', view=view637f, start='visit(root,0)',
      plan=['Visit a node and note its depth', 'Add it to the total and count of that depth', 'Divide each total by its count'],
      intro='No list of values and no queue is needed. Walk the tree in any order and keep only a running total and a count for each depth.',
      steps=[step('counts[depth]+=1', plan=1, tone='move', title=lambda s: f'Add {s.node.val} at depth {s.depth}',
                  calc=lambda s: f'total {s.totals[s.depth]}, count {s.counts[s.depth]}', say=add637),
             step('return [total/count', before=True, expand=lambda s: range(len(s.totals)), plan=2, tone='good',
                  title=lambda s: f'Average of level {s._sub}', calc=lambda s: f'{s.totals[s._sub]} ÷ {s.counts[s._sub]} = {fmt(float(s.totals[s._sub] / s.counts[s._sub]))}',
                  say=lambda s: ['Every node has been added. Now divide: level 0 holds one value.', f'Two values share level 1, so the total is halved.', 'Three values from two different branches meet on level 2.'][s._sub])],
      outro='Same averages. Only two numbers per level were stored, plus the chain of calls down the current branch.')

# ---------------------------------------------------------------- 783 Minimum Distance Between BST Nodes
example(783, {'root': [20, 8, 30, 3, 14, 25, None, None, None, None, 19]}, 1)
def view783b(s):
    nodes = [n for n, d in tree_nodes(s._init.root)]; end = s._phase == 'end'
    vals = list(s.values or [])
    srt = end or (s._phase == 'step' and vals == sorted(vals) and len(vals) == len(nodes))
    k = s._sub + 1 if s._sub is not None else None
    mark = {n: 'done' for n in nodes if n.val in vals}
    if s.node is not None and not srt: mark[s.node] = 'active'
    amark = {}
    if end:
        k = next(i for i in range(1, len(vals)) if vals[i] - vals[i - 1] == s._result)
        amark = {k: 'good', k - 1: 'good'}; mark = {n: 'good' if n.val in (vals[k], vals[k - 1]) else 'done' for n in nodes}
    elif k is not None:
        amark = {k: 'active', k - 1: 'active'}; mark = {n: 'active' if n.val in (vals[k], vals[k - 1]) else 'done' for n in nodes}
    return [tree('Search tree', s._init.root, mark=mark),
            array('Collected values', vals + [None] * (len(nodes) - len(vals)), mark=amark)]
gaps783 = lambda s, k: min(s.values[i] - s.values[i - 1] for i in range(1, k + 1))
def take783(s):
    n = len(s.values)
    if n == 1: return 'First collect every value, in any order. The tree shape is ignored: a stack simply hands out the nodes one by one.'
    if n == 7: return 'That is all of them. They are in no useful order yet: 19 and 20, for example, are far apart in the list.'
    kids = [c.val for c in (s.node.left, s.node.right) if c is not None]
    if kids: return f'The stack hands out {s.node.val}, so it joins the list, and {listed(kids)} {"go" if len(kids) > 1 else "goes"} on the stack.'
    return f'{s.node.val} joins the list. It has no children, so the stack only shrinks.'
def gap783(s):
    k = s._sub + 1; a, b = s.values[k - 1], s.values[k]; g = b - a
    if k == 1: return 'After sorting, the closest value to any number sits right beside it, so only neighbouring pairs need checking.'
    best = gaps783(s, k)
    if g == best and g < gaps783(s, k - 1): return f'{a} and {b} are only {g} apart, the smallest gap so far. In the tree they are not parent and child.'
    return f'{a} and {b} are {g} apart, which does not beat {best}.'
scene(783, 'brute', view=view783b, start='while stack',
      plan=['Collect every value', 'Sort the values', 'Compare each pair of sorted neighbours'],
      intro='The two closest values can sit anywhere in the tree. The blunt way is to pour all values into a list and sort it.',
      steps=[step('if node.right', plan=0, tone='move', title=lambda s: f'Collect {s.node.val}', calc=lambda s: f'{len(s.values)} of 7', say=take783),
             step('values.sort()', plan=1, tone='info', title='Sort the list',
                  say='Sorting costs extra work, and it throws away something useful: a search tree already knows the order of its values.'),
             step('return min(', before=True, expand=lambda s: range(len(s.values) - 1), plan=2,
                  tone=lambda s: 'good' if s._sub == 0 or gaps783(s, s._sub + 1) < gaps783(s, s._sub) else 'info',
                  title=lambda s: f'Gap between {s.values[s._sub]} and {s.values[s._sub + 1]}',
                  calc=lambda s: f'{s.values[s._sub + 1]} − {s.values[s._sub]} = {s.values[s._sub + 1] - s.values[s._sub]}', say=gap783)],
      facts=lambda s: [('stack', 'hidden', 'info'), ('=index', s._sub + 1, 'info')] if s._sub is not None else [],
      outro=lambda s: f'The smallest gap is {s._result}. The walk was cheap; the sort was the extra cost, and the tree order makes it unnecessary.')

def order783(s): return inorder(s._init.root)
def view783f(s):
    nodes = order783(s); end = s._phase == 'end'
    vals = [n.val for n in nodes]
    i = None if s.node is None or s._phase != 'step' else vals.index(s.node.val)
    mark, amark = {}, {}
    if i is not None:
        mark = {n: 'done' for n in nodes[:i]}; mark[nodes[i]] = 'active'
        amark = {j: 'done' for j in range(i)}; amark[i] = 'active'
        if i: mark[nodes[i - 1]] = 'info'; amark[i - 1] = 'info'
    if end:
        k = next(j for j in range(1, len(vals)) if vals[j] - vals[j - 1] == s._result)
        mark = {n: 'good' if n.val in (vals[k], vals[k - 1]) else 'done' for n in nodes}; amark = {k: 'good', k - 1: 'good'}
    shown = len(vals) if end else 0 if i is None else i + 1
    return [tree('Search tree', s._init.root, mark=mark),
            array('Order of visits (left subtree, node, right subtree)', vals[:shown] + [None] * (len(vals) - shown), mark=amark)]
def visit783(s):
    v, p = s.node.val, s.previous
    if p is None: return f'Going left all the way reaches {v}, the smallest value. Nothing came before it, so there is no gap yet.'
    g = v - p
    if p == 3: return f'The next value in order is {v}. Its only possible new closest partner is the one just before, {p}.'
    if g == s.best and g < s._prev.best: return f'{v} comes right after {p}, and they are only {g} apart. {p} was deep in the left subtree of {v}.'
    if v == 19: return f'Climbing down to 19 gives a gap of {g} from {p}. It ties the best of {s.best} and does not beat it.'
    return f'Gap from {p} to {v} is {g}. The best stays {s.best}.'
scene(783, 'fast', view=view783f, start='visit(root)',
      plan=['Visit the tree in sorted order', 'Compare each value with the one before it', 'Keep the smallest gap'],
      intro='In a search tree, everything on the left is smaller and everything on the right is larger. Visiting left, node, right gives sorted order with no sorting.',
      steps=[step('previous=node.val', before=True, plan=lambda s: 0 if s.previous is None else 1,
                  tone=lambda s: 'info' if s.previous is None else 'good' if s.best < (s._prev.best or float('inf')) else 'info',
                  title=lambda s: f'Visit {s.node.val}',
                  calc=lambda s: None if s.previous is None else f'{s.node.val} − {s.previous} = {s.node.val - s.previous}', say=visit783)],
      outro=lambda s: f'The smallest gap is {s._result}. One walk, and only the previous value had to be remembered: no list and no sort.')

# ---------------------------------------------------------------- 513 Find Bottom Left Tree Value
def lv513(s):
    out = {}
    for node, depth in tree_nodes(s._init.root): out.setdefault(depth, []).append(node)
    return out
def view513b(s):
    lv = lv513(s); done = len(s.levels or []); end = s._phase == 'end'
    mark = {}
    if s._phase == 'step' and reading513(s):
        for n in s.queue or []: mark[n] = 'info'
        for d in range(done):
            for n in lv[d]: mark[n] = 'done'
        for n in lv[done][:len(s.values) - 1]: mark[n] = 'done'
        mark[s.node] = 'active'
        return [tree('Tree (blue = waiting in the queue)', s._init.root, mark=mark),
                chips('Saved levels', [f'level {d}: ' + ', '.join(map(fmt, v)) for d, v in enumerate(s.levels or [])], empty='none yet')]
    if s._phase != 'start':
        for d in range(done):
            for n in lv[d]: mark[n] = 'done'
    if end:
        mark = {n: 'done' for d in lv for n in lv[d]}; mark[lv[max(lv)][0]] = 'good'
    elif done:
        for n in lv[done - 1]: mark[n] = 'active'
        for n in s.queue or []: mark[n] = 'info'
    return [tree('Tree (blue = waiting in the queue)', s._init.root, mark=mark),
            chips('Saved levels', [f'level {d}: ' + ', '.join(map(fmt, v)) for d, v in enumerate(s.levels or [])],
                  mark={done - 1: 'good' if end else 'active'} if done else {}, empty='none yet')]
def reading513(s):
    return s.node is not None and s.node in lv513(s).get(len(s.levels), [])
def read513(s):
    d, got, v = len(s.levels), len(s.values), s.node.val
    size = len(lv513(s)[d]); kids = [c.val for c in (s.node.left, s.node.right) if c is not None]
    tail = f'{listed(kids)} {"join" if len(kids) > 1 else "joins"} the queue' if kids else 'nothing new joins the queue'
    return f'{v} is read as value {got} of {size} on level {d}, and {tail}.'
def level513(s):
    d = len(s.levels) - 1; v = s.levels[-1]
    if d == 0: return 'A queue visits the tree level by level, left to right. Each finished level is saved as a list, starting with the root alone.'
    if d == 1: return f'Level 1 is {listed(v)}. Its children are now waiting, so this is not the bottom yet.'
    if d == 2: return f'{v[0]} is leftmost here, but {listed([c.val for c in s.queue])} is still waiting one level lower.'
    return f'The queue is empty, so this is the deepest level. Its first value, {v[0]}, is the answer, although it sits to the right of most of the tree.'
scene(513, 'brute', view=view513b, start='while queue',
      plan=['Read the tree one level at a time', 'Save every level as a list', 'Take the first value of the last level'],
      intro='"Bottom left" means the first node of the deepest level. It need not be reached by always going left.',
      steps=[step('if node.right', plan=0, tone='move', title=lambda s: f'Read node {s.node.val}', say=read513),
             step('levels.append', plan=1, tone=lambda s: 'good' if not s.queue else 'move', title=lambda s: f'Level {len(s.levels) - 1}: {listed(s.levels[-1])}', say=level513)],
      outro=lambda s: f'The answer is {s._result}. Every level was stored, although only one value from the last one was ever needed.')

def new513(s): return s.depth == s.deepest and s.answer == s.node.val
def view513f(s):
    order = [c.node for c in s._calls if c.name == 'visit' and c.node is not None]
    nodes = [n for n, d in tree_nodes(s._init.root)]; end = s._phase == 'end'
    best = next((n for n in nodes if n.val == s.answer), None) if s.deepest is not None and s.deepest >= 0 else None
    mark = {n: 'done' for n in order[:-1]}
    if order: mark[order[-1]] = 'active'
    if best is not None: mark[best] = 'good'
    if end: mark = {**{n: 'done' for n in nodes}, **{n: 'good' for n in nodes if n.val == s._result}}
    return [tree('Tree (green = deepest first find so far)', s._init.root, mark=mark,
                 ptr=[('here', s.node, 'active')] if s._phase == 'step' else [])]
def visit513(s):
    v, d = s.node.val, s.depth
    if new513(s):
        if d == 0: return 'Visit left before right. Then the first node met at any new depth is the leftmost one there, so record it.'
        if d == 3: return f'Depth 3 is deeper than anything so far, so {v} takes over. Being on a right branch does not matter: depth comes first.'
        return f'{v} is the first node seen at depth {d}. It is deeper than the old record, so it takes over.'
    return f'{v} is at depth {d}, and depth {s.deepest} has already been reached. It cannot replace {s.answer}.'
scene(513, 'fast', view=view513f, start='visit(root,0)',
      plan=['Visit left before right, tracking depth', 'A new greatest depth records its node', 'Equal or smaller depth changes nothing'],
      intro='Only one node has to be remembered: the first one found at the greatest depth.',
      steps=[step('visit(node.left,depth+1)', before=True, plan=lambda s: 1 if new513(s) else 2, tone=lambda s: 'good' if new513(s) else 'info',
                  title=lambda s: f'{s.node.val} is first at depth {s.depth}' if new513(s) else f'{s.node.val} is not deeper',
                  calc=lambda s: f'depth {s.depth}, deepest {s.deepest}', say=visit513)],
      outro=lambda s: f'The answer is {s._result}. One walk, and just two remembered numbers instead of a list for every level.')

# ---------------------------------------------------------------- 669 Trim a Binary Search Tree
example(669, {'root': [8, 3, 12, 2, 6, 9, 14, 1, None, 5], 'low': 4, 'high': 10}, [8, 6, 9, 5])
def now669(s, node): return s._nodes[node.id]
def here669(s): return s.root
def under669(s, node): return [n.val for n, d in tree_nodes(node)]
def view669(s, label):
    top = s._ret if s._phase == 'end' else now669(s, s._init.root)
    low, high = s._args['low'], s._args['high']
    values = sorted(n.val for n, d in tree_nodes(s._init.root))
    mark = {}
    ns = {n.val: n for n, d in tree_nodes(top)}
    seen = {c.root.val for c in s._calls if c.root is not None and c.done}
    for v, n in ns.items():
        if v in seen and low <= v <= high: mark[n] = 'good'
    cur = s.root if s._phase == 'step' else None
    if cur is not None and cur.val in ns: mark[ns[cur.val]] = 'active' if low <= cur.val <= high else 'bad'
    if s._phase == 'end': mark = {n: 'good' for n in ns.values()}
    kept = {n.val for n, d in tree_nodes(top)}
    cells = {values.index(v): 'dim' for v in values if v < low or v > high}
    for i, v in enumerate(values):
        if low <= v <= high and s._phase == 'end': cells[i] = 'good'
    if cur is not None: cells[values.index(cur.val)] = 'active' if low <= cur.val <= high else 'bad'
    return [tree(label, top, mark=mark, ptr=[('here', ns.get(cur.val), 'active')] if cur is not None and cur.val in ns else []),
            array(f'Values in order (keep {low} to {high})', values, mark=cells, index=False)]
view669b = lambda s: view669(s, 'Tree with its current links')
def low669(s):
    r = s.root; kids = s._ret
    left = [v for v in under669(s, s._init.root) if v < r.val]
    if kids is None: return f'{r.val} is below {s.low}. It has nothing larger below it, so its parent now gets an empty link.'
    return f'{r.val} is below {s.low}, so it and its smaller side must go. Its right side is larger and survives: the parent is handed {kids.val}.'
def high669(s):
    r, kid = s.root, s._ret
    if kid is None: return f'{r.val} is above {s.high} and has nothing smaller below it, so nothing replaces it.'
    return f'{r.val} is above {s.high}, so it and its larger side must go. The left side survives: the parent is handed {kid.val}.'
def keep669(s):
    r = s.root
    kids = [c.val for c in (r.left, r.right) if c is not None]
    if r.val == s._init.root.val: return f'Both sides are trimmed, and {r.val} is in range. Its links now point at {listed(kids)}, skipping every removed node.'
    if kids: return f'{r.val} is in range, so it stays, with {listed(kids)} below it after trimming.'
    return f'{r.val} is between {s.low} and {s.high} and nothing hangs below it now, so it stays as a leaf.'
scene(669, 'brute', view=view669b, start='if not root',
      plan=['Trim both subtrees first', 'Too small: hand up the right side', 'Too large: hand up the left side', 'In range: keep the node'],
      intro=lambda s: f'Only values from {s.low} to {s.high} may stay. This version trims both sides of a node before judging the node itself, so the first one judged is at the very bottom left: 1.',
      steps=[step('if root.val<low', where=lambda s: s._branch, plan=1, tone='bad', title=lambda s: f'{s.root.val} is too small', calc=lambda s: f'{s.root.val} < {s.low}', say=low669),
             step('if root.val>high', where=lambda s: s._branch, plan=2, tone='bad', title=lambda s: f'{s.root.val} is too large', calc=lambda s: f'{s.root.val} > {s.high}', say=high669),
             step('return root', plan=3, tone='good', title=lambda s: f'Keep {s.root.val}', calc=lambda s: f'{s.low} ≤ {s.root.val} ≤ {s.high}', say=keep669)],
      facts=lambda s: [('low', s._args['low'], 'alt'), ('high', s._args['high'], 'alt')],
      outro=lambda s: f'The trimmed tree is right, but all {len(tree_nodes(s._init.root))} nodes were visited, even those inside sides that were thrown away as a whole.')

view669f = view669b
def drop669(s, side):
    r = s.root
    gone = under669(s, r.left if side == 'left' else r.right)
    child = r.right if side == 'left' else r.left
    word = 'smaller' if side == 'left' else 'larger'
    bound = f'below {s.low}' if side == 'left' else f'above {s.high}'
    if not gone: return f'{r.val} is {bound}. It goes, and the search continues directly in its {"right" if side == "left" else "left"} child, {child.val}.'
    return f'{r.val} is {bound}. Everything on its {side} is {word} still, so {listed([r.val] + gone)} go without {listed(gone)} ever being visited.'
def down669(s):
    r = s.root
    if r.left is None and r.right is None: return f'{r.val} is in range and has no children, so it simply stays as a leaf.'
    if r.val == s._init.root.val: return f'{r.val} is in range, so it is kept. Both sides may still hold bad values, so go into each: left first.'
    return f'{r.val} is in range, so it stays. Its two sides still have to be checked before its links are final.'
scene(669, 'fast', view=view669f, start='if not root',
      plan=['In range: keep it and trim both sides', 'Too small: drop it and its left side', 'Too large: drop it and its right side', 'Return the node that survives'],
      intro=lambda s: f'Keep values from {s.low} to {s.high}. In a search tree, one node that is out of range condemns a whole side without looking at it.',
      steps=[step('if root.val<low', before=True, where=lambda s: s.root.val < s.low, plan=1, tone='bad', title=lambda s: f'{s.root.val} is too small: go right', calc=lambda s: f'{s.root.val} < {s.low}', say=lambda s: drop669(s, 'left')),
             step('if root.val>high', before=True, where=lambda s: s.root.val > s.high, plan=2, tone='bad', title=lambda s: f'{s.root.val} is too large: go left', calc=lambda s: f'{s.root.val} > {s.high}', say=lambda s: drop669(s, 'right')),
             step('root.left=trimBST', before=True, plan=0, tone='info', title=lambda s: f'{s.root.val} stays' + ('; check below it' if s.root.left or s.root.right else ' as a leaf'), calc=lambda s: f'{s.low} ≤ {s.root.val} ≤ {s.high}', say=down669),
             step('return root', where=lambda s: s.root.left is not None or s.root.right is not None, plan=3, tone='good', title=lambda s: f'{s.root.val} is finished', say=keep669)],
      facts=lambda s: [('low', s._args['low'], 'alt'), ('high', s._args['high'], 'alt')],
      outro=lambda s: 'Same tree, with fewer nodes visited: a side that lies wholly out of range is dropped in one move.')

# ---------------------------------------------------------------- 959 Regions Cut By Slashes
example(959, {'grid': ['/\\', '\\/']}, 5)
BACK = chr(92)
TINTS959 = ['info', 'alt', 'pink', 'done', 'active']
def regions959(raster):
    """Free little squares grouped into connected areas, in scanning order."""
    m, seen, out = len(raster), set(), []
    for row in range(m):
        for col in range(m):
            if raster[row][col] == 1 or (row, col) in seen: continue
            comp, todo = [], [(row, col)]
            seen.add((row, col))
            while todo:
                r, c = todo.pop(); comp.append((r, c))
                for q in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= q[0] < m and 0 <= q[1] < m and raster[q[0]][q[1]] != 1 and q not in seen: seen.add(q); todo.append(q)
            out.append(comp)
    return out
def view959b(s):
    raster = s.raster; m = len(raster); end = s._phase == 'end'
    cells = [['' for _ in range(m)] for _ in range(m)]; mark = {}
    filled = 0
    for k, comp in enumerate(regions959(raster)):
        if all(raster[r][c] == 2 for r, c in comp):
            filled += 1
            for r, c in comp: cells[r][c] = str(k + 1); mark[r, c] = TINTS959[k % 5]
    for r in range(m):
        for c in range(m):
            if raster[r][c] == 1: cells[r][c] = '█'; mark[r, c] = 'dim' if end else 'plain'
    return [grid('Each input cell blown up to 3 × 3 squares', cells, mark=mark)]
def paint959(s):
    r, c = s.row, s.col
    ch = s.grid[r][c]
    way = 'top right down to bottom left' if ch == '/' else 'top left down to bottom right'
    if (r, c) == (0, 0): return f'A slash cuts a cell diagonally, which is awkward to search. Blown up to 3 × 3, it becomes a wall of three squares running {way}.'
    if (r, c) == (1, 1): return 'All four slashes are walls now. Together they outline a diamond around the middle of the picture.'
    return f'The cell in row {r}, column {c} holds "{ch}", so its wall runs from {way}.'
def fill959(s):
    size = len(regions959(s.raster)[s.regions - 1])
    if s.regions == 1: return f'From one free square, spread up, down, left and right until the walls stop it. These {size} squares are one region.'
    if size > 4: return f'This fill reaches {size} squares: the whole inside of the diamond, shared between all four cells.'
    return f'A free square was still unfilled, so it starts region {s.regions}: a corner of {size} squares, cut off by one wall.'
scene(959, 'brute', view=view959b, start='for row in range(n)', gap=lambda s: 'The scan also passes squares that are walls or already filled. None of them starts a new region.' if gapped(s, 'for col in range(3*n)') or gapped(s, 'for row in range(3*n)') else '',
      routine={'for i in range(3):raster': 'the three squares of one wall are drawn together', 'while stack': 'the step shows the finished flood fill', 'for nr,nc': 'checking the four neighbours inside that flood fill'},
      plan=['Turn each slash into a wall of 3 small squares', 'Start at a square not yet filled', 'Flood the region and count it'],
      intro='Count the areas the slashes cut the square into. One trick turns this into an ordinary grid of free squares and walls.',
      steps=[step('for i in range(3):raster', where=lambda s: s.i == 2, plan=0, tone='move', title=lambda s: f'Build the wall for "{s.grid[s.row][s.col]}"', say=paint959),
             step('while stack', where=lambda s: not s._branch, plan=2, tone='good', title=lambda s: f'Region {s.regions} filled',
                  calc=lambda s: f'regions = {s.regions}', say=fill959)],
      facts=lambda s: [('i', 'hidden', 'info'), ('stack', 'hidden', 'info'), ('n', 'hidden', 'info')],
      outro=lambda s: f'{s._result} regions. It works, but every input cell costs 9 squares to store and search.')

PARTS959 = ['top', 'right', 'bottom', 'left']
def pos959():
    out = {}
    for i in range(16):
        cell, part = divmod(i, 4); r, c = divmod(cell, 2)
        dx, dy = [(0, -.12), (.16, 0), (0, .12), (-.16, 0)][part]
        out[i] = (.25 + .5 * c + dx, .25 + .5 * r + dy)
    return out
def tries959(s):
    """Every join attempted so far, in order, as (a, b)."""
    out = []
    if s._phase == 'start': return out
    for row in range(2):
        for col in range(2):
            cell, ch = 4 * (row * 2 + col), s.grid[row][col]
            here = s._phase == 'step' and (row, col) == (s.row, s.col)
            if ch != '/': out += [(cell, cell + 1), (cell + 2, cell + 3)]
            if ch != BACK: out += [(cell, cell + 3), (cell + 1, cell + 2)]
            if here and s._sub == 'inside': return out
            if row + 1 < 2: out.append((cell + 2, cell + 8))
            if col + 1 < 2: out.append((cell + 1, cell + 7))
            if here: return out
    return out
def replay959(tries):
    """(root of each triangle, joins that merged, joins that were already connected)."""
    root = list(range(16)); used, spare = [], []
    for a, b in tries:
        x, y = root[a], root[b]
        if x == y: spare.append((a, b)); continue
        root = [x if v == y else v for v in root]; used.append((a, b))
    return root, used, spare
def view959f(s):
    root, used, spare = replay959(tries959(s))
    groups = {}
    for i in range(16): groups.setdefault(root[i], []).append(i)
    big = [g for g in groups.values() if len(g) > 1]
    mark = {i: TINTS959[k % 5] for k, g in enumerate(big) for i in g}
    edges = [(a, b) for a, b in used + spare]
    here = {(s.row, s.col): 'active'} if s._phase == 'step' else {}
    return [grid('Input', [list(r) for r in s.grid], mark=here, axis=False, cell=34, side=True),
            graph('T, R, B, L = the 4 sides. Same colour = one region', range(16), edges, pos=pos959(), height=255,
                  names={i: PARTS959[i % 4][0].upper() for i in range(16)}, mark=mark,
                  edge_mark={**{e: 'info' for e in used}, **{e: 'bad' for e in spare}})]
def inside959(s):
    ch = s.grid[s.row][s.col]
    pairs = 'top with left, and right with bottom' if ch == '/' else 'top with right, and bottom with left'
    if (s.row, s.col) == (0, 0): return f'Cut every cell into four triangles. A "{ch}" leaves {pairs} on the same side, so join those. Each join that merges two groups lowers the count.'
    if closed959(s): return f'This "{ch}" joins {pairs}. One of those two is already connected the long way round (red), so it closes a loop and only one merge counts.'
    return f'"{ch}" in row {s.row}, column {s.col} keeps {pairs} together.'
def closed959(s): return bool(replay959(tries959(s))[2])
def border959(s):
    if closed959(s): return 'These two are already connected, the long way round through the other three cells. Joining them closes a loop, so the count stays.'
    if s.row == 0 and s.col == 0: return 'No slash runs along a cell border, so touching triangles of neighbouring cells are always the same region. Join right and down.'
    if s.row == 0: return 'This cell has no right neighbour, so only the cell below is left to join. Two groups become one.'
    return 'The last row has nothing below it, so join only to the cell on the right. Two groups become one.'
scene(959, 'fast', view=view959f, start='for row', routine={'while parent[node]!=node': 'climbing to the root inside find; the step shows the merged groups'},
      plan=['Split every cell into 4 triangles', 'Join the triangles its slash leaves together', 'Join across borders to neighbours', 'Count the groups left'],
      intro='No enlarged picture is needed. A cell is at most four triangles, and union-find can merge the ones that touch. Each group left at the end is a region.',
      steps=[step('if row+1<n', before=True, expand=lambda s: ['inside'], plan=1, tone='move', title=lambda s: f'Inside row {s.row}, column {s.col}', calc=lambda s: f'{s.count} groups', say=inside959),
             step('if col+1<n', where=lambda s: s.row + 1 < 2 or s.col + 1 < 2, expand=lambda s: ['border'], plan=2, tone=lambda s: 'bad' if closed959(s) else 'move',
                  title=lambda s: 'Already connected' if closed959(s) else 'Join across the borders', calc=lambda s: f'{s.count} groups', say=border959)],
      facts=lambda s: [('count', s.count, 'good')] + [('cell', 'hidden', 'info'), ('n', 'hidden', 'info')],
      outro=lambda s: f'{s._result} groups remain, so {s._result} regions. Only 4 entries per cell instead of 9, and nothing is searched twice.')

# ---------------------------------------------------------------- 1129 Shortest Path with Alternating Colors
example(1129, {'n': 5, 'redEdges': [[0, 1], [0, 3], [1, 2], [2, 4]], 'blueEdges': [[3, 1]]}, [0, 1, 3, 1, -1])
POS1129 = {0: (0, .55), 1: (.38, 0), 3: (.38, 1), 2: (.72, .15), 4: (1, .55)}
COL1129 = ['red', 'blue']
def edges1129(s): return [(a, b, 'R') for a, b in s._args['redEdges']] + [(a, b, 'B') for a, b in s._args['blueEdges']]
def graph1129(s, mark=None, edge_mark=None):
    tones = {**{(a, b): 'bad' for a, b in s._args['redEdges']}, **{(a, b): 'info' for a, b in s._args['blueEdges']}}
    return graph('R = red arrow, B = blue arrow (orange: being tried)', range(5), edges1129(s), directed=True, pos=POS1129, height=178, mark=mark, edge_mark={**tones, **(edge_mark or {})})
def num1129(v): return '–' if v == float('inf') or v < 0 else fmt(v)
def table1129(s, col=None, final=False):
    rows = [[num1129(d[c]) for d in s.distance] for c in (0, 1)] + [[s._result[i] if final else None for i in range(5)]]
    mark = {(r, i): 'active' for i in (col or {}) for r in (0, 1)}
    if final: mark.update({(2, i): 'good' for i in range(5)})
    return grid('Shortest length per node, by last arrow colour', rows, rows_head=['red', 'blue', 'answer'], cols_head=range(5), mark=mark, axis=False)
def view1129b(s):
    live = s._phase == 'step' and not s._branch
    end = s._phase == 'end'
    if s._phase == 'step' and s._branch:
        return [graph1129(s, mark={n: 'done' for n in range(4)}), table1129(s, {i: 1 for i in range(5)})]
    return [graph1129(s, mark={s.a: 'info', s.b: 'active'} if live else {4: 'bad'} if end else {0: 'info'}, edge_mark={(s.a, s.b): 'active'} if live else {}),
            table1129(s, {s.b: 'active'} if live else {}, end)]
def better1129(s): return s._branch
def relax1129(s):
    a, b, c = s.a, s.b, s.color
    other = COL1129[1 - c]
    prev = s.distance[a][1 - c]
    if s._branch is None:
        if a == 0: return f'This {COL1129[c]} arrow leaves the start, so {b} is reached in 1 step, ending on {COL1129[c]}.'
        return f'A {COL1129[c]} arrow may only follow a {other} one. {a} is reached ending on {other} in {prev}, so {b} is reached in {s.candidate}.'
    if prev == float('inf'): return f'No path ending on {other} is known at {a} yet, so this {COL1129[c]} arrow cannot be used in this round.'
    return f'{b} already has a path of {s.distance[b][c]} ending on {COL1129[c]}; {s.candidate} is no shorter.'
scene(1129, 'brute', view=view1129b, start='for _ in range',
      plan=['Keep two lengths per node: one per last colour', 'Try every arrow after the opposite colour', 'Repeat until a whole round changes nothing'],
      intro='Colours must alternate, so how you arrived decides where you may go next. Keep two lengths per node and keep relaxing every arrow.',
      steps=[step('if candidate<distance', plan=1, tone='bad',
                  where=lambda s: not s._branch,
                  title=lambda s: f'Round {s._ + 1}: {COL1129[s.color]} arrow {s.a} → {s.b}',
                  say=relax1129),
             step('distance[b][color]=candidate', plan=1, tone='good',
                  title=lambda s: f'Round {s._ + 1}: {COL1129[s.color]} arrow {s.a} → {s.b}',
                  calc=lambda s: f'{s.distance[s.a][1 - s.color]} + 1 = {s.candidate}', say=relax1129),
             step('if not changed', where=lambda s: s._branch, plan=2, tone='info', title='A full round changed nothing',
                  say='Every arrow was tried again and no length improved, so the lengths are final.')],
      facts=lambda s: [('color', COLOR_E.get(s.color), 'info'), ('b', s.b, 'info')] + [('edges', 'hidden', 'info')],
      outro='Each answer is the smaller of red and blue, or −1 if both are empty. Arrows were retried round after round, even when nothing near them had changed.')

def view1129f(s):
    live = s._phase == 'step' and s.node is not None
    end = s._phase == 'end'
    waiting = [f'{n} (last {COL1129[c]})' for n, c in s.queue or []]
    if s._phase == 'start': waiting = ['0 (next blue)', '0 (next red)']
    else: waiting = [f'{n} (next {COL1129[1 - c]})' for n, c in s.queue or []]
    if end: waiting = []
    mark = {n: 'info' for n, c in s.queue or []}
    em = {}
    if live:
        mark[s.node] = 'active'
        if s._sub in ('route', 'seen'):
            tone = 'good' if s._sub == 'route' else 'bad'
            em[s.node, s.neighbor] = 'active'
            mark[s.neighbor] = tone
    if end: mark = {4: 'bad'}
    return [graph1129(s, mark=mark, edge_mark=em),
            queue('Queue: node, next colour', waiting, side=True),
            table1129(s, {s.node: 'active'} if live else {}, end)]
def blocked1129(s):
    n, c = s.node, s.color
    blocked = s.graph[1 - c][n]
    if n == 0: return f'The search begins at 0 wanting either colour. No {COL1129[c]} arrow leaves 0, so this opening leads nowhere.'
    if blocked: return f'Node {n} only has {COL1129[1 - c]} arrows onward, and the last arrow was {COL1129[1 - c]} too. That path stops here.'
    return f'No {COL1129[c]} arrow leaves {n}, so this state leads nowhere.'
def route1129(s):
    n, nb, c = s.node, s.neighbor, s.color
    color = COL1129[c]
    if s._sub == 'seen': return f'The {color} arrow to {nb} reaches a state with distance {s.distance[nb][c]} already recorded, so this route adds nothing.'
    return f'The {color} arrow from {n} first reaches {nb} ending in {color}, at length {s.distance[nb][c]}. Queue that state to explore next.'
scene(1129, 'fast', view=view1129f, start='while queue', routine={'for color,edges in enumerate': 'builds the neighbour lists; the diagram already shows every arrow', 'for a,b in edges:graph': 'the same list building'},
      plan=['Start at node 0 with either colour open', 'Take the oldest state from the queue', 'Follow only arrows of the other colour', 'First arrival per node and colour is final'],
      intro='Treat "node plus last colour" as one place. All arrows cost 1, so a breadth-first search over these places reaches each by a shortest path first.',
      steps=[step('color=1-last', where=lambda s: not s.graph[s.color][s.node], plan=2, tone='bad',
                  title=lambda s: f'At {s.node}, no {COL1129[s.color]} arrow', say=blocked1129),
             step('queue.append((neighbor,color))', expand=lambda s: ['route'], plan=3, tone='good',
                  title=lambda s: f'Follow {COL1129[s.color]} arrow {s.node} → {s.neighbor}', say=route1129),
             step('if distance[neighbor][color]==-1', where=lambda s: not s._branch, expand=lambda s: ['seen'], plan=3, tone='info',
                  title=lambda s: f'State at {s.neighbor} already reached', say=route1129)],
      facts=lambda s: [('last', 'hidden', 'info'), ('neighbor', 'hidden', 'info'), ('color', COLOR_E.get(s.color), 'info')] + [('graph', 'hidden', 'info')],
      outro='Node 4 is never entered: the only arrow into it is red, and node 2 is only ever reached by red. Each node was handled at most twice, once per colour.')

# ---------------------------------------------------------------- 1334 Find the City With the Smallest Number of Neighbors
def graph1334(s, mark=None, edge_mark=None, sub=None, side=False, height=170):
    return graph('Roads and their lengths', range(4), s._args['edges'], pos={0: (0, .5), 1: (.4, .5), 2: (.72, 0), 3: (1, 1)}, height=height, mark=mark, edge_mark=edge_mark, sub=sub, side=side)
def far1334(v): return '∞' if v == float('inf') else v
def counts1334(s): return [sum(v <= s.distanceThreshold for v in row) - 1 for row in s.distance]
def view1334b(s):
    d = s.distance; end = s._phase == 'end'
    mark, gmark = {}, {}
    k = s._sub
    if s._phase == 'step' and k is None:
        if s.a is not None and s.b is not None and s._prev.distance and d[s.a][s.b] < s._prev.distance[s.a][s.b]:
            mark = {(s.a, s.b): 'good', (s.b, s.a): 'good', (s.a, s.via): 'info', (s.via, s.b): 'info'}
            gmark = {s.a: 'good', s.b: 'good', s.via: 'alt'}
        else:
            gmark = {s.via: 'alt'}
            if s._branch is None and s.a is not None and s.b is not None and s.a < s.b and s.via not in (s.a, s.b):
                mark = {(s.a, s.b): 'bad', (s.a, s.via): 'info', (s.via, s.b): 'info'}
                gmark.update({s.a: 'active', s.b: 'active'})
    if k is not None:
        mark = {(k, j): 'good' if d[k][j] <= s.distanceThreshold else 'dim' for j in range(4) if j != k}
        gmark = {j: 'good' if d[k][j] <= s.distanceThreshold else 'dim' for j in range(4)}; gmark[k] = 'active'
    if end:
        gmark = {s._result: 'good'}; mark = {(s._result, j): 'good' for j in range(4) if j != s._result and d[s._result][j] <= s.distanceThreshold}
    return [graph1334(s, mark=gmark, side=True, height=130),
            grid('Shortest known distance', [[far1334(v) for v in row] for row in d], rows_head=range(4), cols_head=range(4), mark=mark, axis=False)]
def better1334(s): return s.distance[s.a][s.b] < s._prev.distance[s.a][s.b]
def relax1334(s):
    a, b, v = s.a, s.b, s.via
    old = s._prev.distance[a][b]
    if old == float('inf'): return f'There was no known route from {a} to {b}. Going through {v} joins them: {s.distance[a][v]} and then {s.distance[v][b]}.'
    return f'The route from {a} to {b} through {v} costs {s.distance[a][b]}, shorter than the {old} known before.'
def keep1334(s):
    a, b, v = s.a, s.b, s.via
    x, y, d = s.distance[a][v], s.distance[v][b], s.distance[a][b]
    if x == y == float('inf'): return f'City {v} reaches neither {a} nor {b} yet, so there is no detour to measure.'
    if float('inf') in (x, y): return f'City {v} cannot yet link {a} and {b}: it has no known route to {a if x == float("inf") else b}.'
    return f'Going through {v} from {a} to {b} costs {x + y}, no shorter than the {d} already known.'
def via1334(s):
    v = s.via
    if v == 0: return 'City 0 sits at the end of a single road, so passing through it cannot shorten any trip.'
    if v == 1: return 'Now city 1 may be used on the way. It links 0 to everything else.'
    if v == 2: return 'Now allow city 2 as well. Its cheap roads of length 1 may beat longer routes.'
    return 'Finally allow city 3. Nothing improves, so every distance is now the shortest possible.'
def tally1334(s):
    k = s._sub; d = s.distance[k]; t = s.distanceThreshold
    near = [j for j in range(4) if j != k and d[j] <= t]
    far = [j for j in range(4) if j != k and d[j] > t]
    text = f'City {k} reaches {listed(near)} within {t}' + (f'; {listed(far)} is too far.' if far else '.')
    if k == 3: text += ' It ties with city 0, and a tie goes to the larger number.'
    return text
scene(1334, 'brute', view=view1334b, start='for via', gap=lambda s: 'Mirror pairs match; self and stop-over pairs cannot change.' if gapped(s, 'for a in range') or gapped(s, 'for b in range') else '',
      routine={'for city in range(n):distance': 'writes 0 on the diagonal; shown in the table', 'for a,b,weight in edges': 'writes the direct roads; shown in the table'},
      plan=['Start with the direct roads', 'Allow one more city as a stop-over', 'Count the cities within the limit', 'Fewest wins; a tie goes to the larger number'],
      intro=lambda s: f'Which city reaches the fewest others within distance {s.distanceThreshold}? First find the shortest distance between every pair.',
      steps=[step('for via', where=lambda s: s._branch, plan=1, tone='info', title=lambda s: f'Allow stops at city {s.via}', say=via1334),
             step('distance[a][b]=min', where=lambda s: s.a < s.b and s.via not in (s.a, s.b) and not better1334(s), plan=1, tone='info', title=lambda s: f'{s.a} to {s.b} via {s.via}: no gain',
                  say=keep1334),
             step('distance[a][b]=min', where=lambda s: s.a < s.b and better1334(s), plan=1, tone='good', title=lambda s: f'{s.a} to {s.b} improves to {s.distance[s.a][s.b]}',
                  calc=lambda s: f'{s.distance[s.a][s.via]} + {s.distance[s.via][s.b]} = {s.distance[s.a][s.b]}', say=relax1334),
             step('return min(', before=True, expand=lambda s: range(4), plan=2, tone='info', title=lambda s: f'City {s._sub} has {counts1334(s)[s._sub]} within reach', say=tally1334)],
      facts=lambda s: [('distanceThreshold', s._args['distanceThreshold'], 'alt')],
      outro=lambda s: f'City {s._result}. All pairs were computed, including routes longer than the limit, which could never be counted.')

def view1334f(s):
    live = s._phase == 'step'
    end = s._phase == 'end'
    mark, sub, roads = {}, {}, {}
    d = s.distance
    t = s.distanceThreshold
    if live and d:
        sub = {j: d[j] for j in range(4) if d[j] != float('inf')}
        mark = {j: 'info' for j in sub}
        if s.node is not None and s._sub not in ('start', 'count'):
            mark[s.node] = 'bad' if s._sub == 'stale' else 'active'
        mark[s.source] = 'alt'
        if s._sub in ('better', 'skip'):
            tone = 'good' if s._sub == 'better' else 'bad'
            roads[s.node, s.neighbor] = tone
            mark[s.neighbor] = tone
    if end: mark = {s._result: 'good'}
    best = [None] * 4
    if live or end:
        done = 4 if end else s.source + (1 if s._sub == 'count' else 0)
        full = all_counts1334(s)
        best = [full[i] if i < done else None for i in range(4)]
    return [graph1334(s, mark=mark, edge_mark=roads, sub=sub),
            array('Cities within the limit, per starting city', best, mark={s._result: 'good'} if end else {s.source: 'active'} if live else {})]
def all_counts1334(s):
    edges, t = s._args['edges'], s._args['distanceThreshold']
    d = [[0 if i == j else 10 ** 9 for j in range(4)] for i in range(4)]
    for a, b, w in edges: d[a][b] = d[b][a] = w
    for k in range(4):
        for i in range(4):
            for j in range(4): d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return [sum(v <= t for v in row) - 1 for row in d]
def road1334(s):
    n, nb, c = s.node, s.neighbor, s.candidate
    if c > s.distanceThreshold:
        return f'The route through {n} to {nb} costs {c}, beyond the limit of {s.distanceThreshold}. Extending it would only add distance.'
    if s._sub == 'skip':
        old = s.distance[nb]
        return f'The route through {n} gives {c} to city {nb}, and the recorded route already costs {old}.'
    old = s._prev.distance[nb]
    if old == float('inf'):
        return f'City {nb} is now within the limit. Queue its distance of {c} among the other routes still to explore.'
    return f'City {nb} was at distance {old}, and this route improves it to {c}. Queue the better distance.'
def total1334(s):
    k, c, b = s.source, s.count, s.best_count
    if s._branch:
        if k == 0: return f'City 0 reaches {c} others. It is the first, so it leads for now.'
        if c == b: return f'City {k} reaches {c}, matching the best. The tie goes to the larger number, so city {k} takes the lead.'
        return f'City {k} reaches {c}, fewer than the previous best of {b}, so it takes the lead.'
    return f'City {k} reaches {c}, more than the best of {b}.'
def edge1334(s):
    return f'Road {s.node}–{s.neighbor}: distance {s.candidate}'
def route_cost1334(s):
    return f'{s.cost} + {s.weight} = {s.candidate}'
scene(1334, 'fast', view=view1334f, start='for source', routine={'for a,b,weight in edges': 'builds the neighbour lists from the roads already drawn'},
      plan=['Search outward from one city', 'Take the closest city not yet settled', 'Never record a distance past the limit', 'Count and keep the best city'],
      intro=lambda s: f'Only distances up to {s.distanceThreshold} matter. Run one shortest-path search per city and stop each route as soon as it passes the limit.',
      steps=[step('heap=[(0,source)]', expand=lambda s: ['start'], plan=0, tone='info', title=lambda s: f'Search from city {s.source}',
                  say=lambda s: ['The number under a city is the best distance found from the purple start. Only the start has a known distance so far.', 'Start again from city 1, the best connected one.', 'Start again from city 2, with its two roads of length 1.', 'The last search starts from city 3.'][s.source]),
             step('heapq.heappush', expand=lambda s: ['better'], plan=2, tone='good', title=edge1334, calc=route_cost1334, say=road1334),
             step('if candidate<=distanceThreshold', where=lambda s: not s._branch, expand=lambda s: ['skip'], plan=2, tone='bad', title=edge1334, calc=route_cost1334, say=road1334),
             step('if cost!=distance[node]', where=lambda s: s.cost != s.distance[s.node], expand=lambda s: ['stale'], plan=1, tone='bad', title=lambda s: f'Old entry for city {s.node} ignored',
                  calc=lambda s: f'{s.cost} > {s.distance[s.node]}', say=lambda s: f'City {s.node} already has a route of {s.distance[s.node]}, so the queued {s.cost} is out of date.'),
             step('if count<=best_count', expand=lambda s: ['count'], plan=3, tone=lambda s: 'good' if s._branch else 'bad', title=lambda s: f'City {s.source} counts {s.count}',
                  calc=lambda s: f'{s.count} ≤ {s.best_count}' if s._branch else f'{s.count} > {s.best_count}', say=total1334)],
      facts=lambda s: [('distanceThreshold', s._args['distanceThreshold'], 'alt'), ('=answer', s.answer, 'good')] + [('graph', 'hidden', 'info'), ('distance', 'hidden', 'info')],
      outro=lambda s: f'City {s._result}. Routes longer than the limit were never followed, and only one row of distances was held at a time.')

# ---------------------------------------------------------------- 1462 Course Schedule IV
example(1462, {'numCourses': 5, 'prerequisites': [[0, 1], [1, 2], [3, 1], [2, 4]], 'queries': [[0, 4], [4, 0], [3, 2], [0, 3]]}, [True, False, True, False])
POS1462 = {0: (0, 0), 3: (.1, 1), 1: (.33, .5), 2: (.66, .5), 4: (1, .5)}
def graph1462(s, mark=None, edge_mark=None, height=170, pos=POS1462, side=False):
    return graph('An arrow a → b means a must come before b', range(5), s._args['prerequisites'], directed=True, pos=pos, height=height, mark=mark, edge_mark=edge_mark, side=side)
def view1462b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    qs = s._args['queries']; res = s._result if end else list(s.results or [])
    mark = {}
    if live:
        mark = {n: 'done' for n in s.seen or []}
        if s.node is not None: mark[s.node] = 'active'
        mark[s.target] = 'good' if s.target in (s.seen or set()) else 'alt'
    rows = [[f'{a} before {b}?', ('yes' if res[i] else 'no') if i < len(res) else ''] for i, (a, b) in enumerate(qs)]
    now = {} if end else {min(len(res), len(qs) - 1): 'active'}
    if live and len(res) and s._sub is None and s._branch is None and len(res) == qs.index([s.source, s.target]) + 1: now = {len(res) - 1: 'active'}
    return [graph1462(s, mark=mark), table('Questions', ['question', 'answer'], rows, mark=now, side=True)]
def walk1462(s):
    n, a, b = s.node, s.source, s.target
    nxt = s.graph[n]
    if n == a:
        if not nxt: return f'No arrow leaves {a}, so this walk ends where it began and can never reach {b}.'
        if len(s.results) == 0: return f'Is {a} needed before {b}, perhaps indirectly? Walk the arrows from {a} and see whether {b} turns up. Purple marks the course being looked for.'
        return f'A new question starts from an empty visited set, even though earlier walks already explored much of this graph. Start at {a}.'
    if n == b: return f'{b} turns up, so a chain of prerequisites leads from {a} to {b}.'
    if not nxt and b in s.seen: return f'No arrow leaves {n}, so the walk ends. {b} was already met on the way.'
    if not nxt: return f'{n} has no outgoing arrow and there is nothing else to try. {b} was never met.'
    return f'{n} depends on {a}, directly or through others. Its arrow goes on to {listed(nxt)}.'
def ans1462(s):
    a, b = s.source, s.target
    if s.results[-1]: return f'{b} was visited during the walk from {a}, so {a} is a prerequisite of {b}.'
    return f'The walk from {a} finished without meeting {b}. Arrows point one way, so this is a clear no.'
scene(1462, 'brute', view=view1462b, start='for source', routine={'for a,b in prerequisites:graph': 'builds the neighbour lists from the arrows already drawn'},
      plan=['Take one question', 'Walk the arrows from the first course', 'Was the second course reached?'],
      intro='A course counts as a prerequisite even through a chain of others. The direct way: for every question, search the graph afresh.',
      steps=[step('seen.add(node)', plan=1, tone='move', title=lambda s: f'From {s.source}: visit {s.node}', say=walk1462),
             step('results.append', plan=2, tone=lambda s: 'good' if s.results[-1] else 'bad', title=lambda s: f'{s.source} before {s.target}: ' + ('yes' if s.results[-1] else 'no'), say=ans1462)],
      facts=lambda s: [('node', s.node, 'info')] + [('graph', 'hidden', 'info'), ('stack', 'hidden', 'info')],
      outro='All four answered, but every question started a new search. With many questions the same chains are walked again and again.')

def view1462f(s):
    qs = s._args['queries']; live = s._phase == 'step'; end = s._phase == 'end'
    r = s.reach
    cells = [['✓' if r[a][b] else '·' for b in range(5)] for a in range(5)]
    mark, gm, em = {}, {}, {}
    if live and s._sub is None:
        v = s.via
        gm = {v: 'alt'}
        new = s._prev.reach is not None and s.a is not None and s.b is not None and r[s.a][s.b] and not s._prev.reach[s.a][s.b]
        if new:
            mark = {(s.a, s.b): 'good', (s.a, v): 'info', (v, s.b): 'info'}
            gm.update({s.a: 'good', s.b: 'good'})
    ans = {}
    if s._sub is not None:
        a, b = qs[s._sub]; mark = {(a, b): 'good' if r[a][b] else 'bad'}; gm = {a: 'active', b: 'active'}
    if end: mark = {(a, b): 'good' if r[a][b] else 'bad' for a, b in qs}
    return [graph1462(s, mark=gm, height=100, side=True),
            grid('Is row before column?', cells, mark=mark, rows_head=range(5), cols_head=range(5), axis=False)]
def facts1462(s):
    if s._phase == 'start' or (s._phase == 'step' and s._sub is None): return []
    n = len(s.queries) if s._sub is None else s._sub + 1
    return [(f'{a} before {b}', 'yes' if s.reach[a][b] else 'no', 'good' if s.reach[a][b] else 'bad') for a, b in s._args['queries'][:n]]
def via1462(s):
    v = s.via
    into = [a for a in range(5) if s.reach[a][v]]; out = [b for b in range(5) if s.reach[v][b]]
    if not into: return f'No course comes before {v}, so no chain can pass through it. Nothing to add.'
    if not out: return f'Nothing comes after {v}, so passing through it leads nowhere new.'
    return f'Before {v}: {listed(into)}. After {v}: {listed(out)}. The first come before the second too.'
def new1462(s): return bool(s._prev.reach) and s.reach[s.a][s.b] and not s._prev.reach[s.a][s.b]
scene(1462, 'fast', view=view1462f, start='for via', gap=lambda s: 'Pairs with no new tick.' if gapped(s, 'for a in') or gapped(s, 'for b in') else '',
      routine={'for a,b in prerequisites:reach': 'writes the direct arrows into the table, which the first frame shows'},
      plan=['Write down the direct links', 'Allow one more course in between', 'Answer each question by lookup'],
      intro='Find every "comes before" pair once. Start with the direct arrows.',
      steps=[step('for via', where=lambda s: s._branch, plan=1, tone='info', title=lambda s: f'Chains through course {s.via}', say=via1462),
             step('reach[a][b]=reach[a][b] or', where=new1462, plan=1, tone='good', title=lambda s: f'{s.a} comes before {s.b}: {s.a} → {s.via} → {s.b}',
                  say=lambda s: f'{s.a} is before {s.via}, and {s.via} is before {s.b}.' if s.b != 4 else {0: '0 before 2 is ticked, and 2 is before 4.', 1: '1 is before 2, and 2 is before 4.', 3: '3 before 2 is ticked, and 2 is before 4.'}[s.a]),
             step('return [reach', before=True, expand=lambda s: range(len(s.queries)), plan=2, tone=lambda s: 'good' if s.reach[s.queries[s._sub][0]][s.queries[s._sub][1]] else 'bad',
                  title=lambda s: f'Look up {s.queries[s._sub][0]} before {s.queries[s._sub][1]}',
                  say=lambda s: ['Row 0, column 4 is ticked. No walking.', 'Row 4 has no tick at all: nothing comes after course 4.', 'Row 3, column 2 was ticked when chains through course 1 were allowed.', 'Row 0, column 3 is empty. No arrow ever points into 3.'][s._sub])],
      facts=lambda s: [('=a', s.queries[s._sub][0], 'info'), ('=b', s.queries[s._sub][1], 'info')] if s._sub is not None else facts1462(s) if s._phase == 'end' else [],
      outro='The coloured cells answer the four questions: green yes, red no. Building the table takes work once, then every question is a single lookup.')

# ---------------------------------------------------------------- 1557 Minimum Number of Vertices to Reach All Nodes
POS1557 = {0: (0, .2), 1: (.4, 0), 2: (.45, .6), 3: (0, 1), 4: (.3, 1), 5: (.9, .6)}
def graph1557(s, mark=None, edge_mark=None):
    return graph('One-way edges', range(6), s._args['edges'], directed=True, pos=POS1557, height=200, mark=mark, edge_mark=edge_mark)
def view1557b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    E = s._args['edges']
    mark, em, cm = {}, {}, {}
    ans = list(s.answer or [])
    mark = {n: 'good' for n in ans}
    if live:
        done = not s.has_incoming and s._branch is True
        k = len(E) if done else E.index([s.a, s.b])
        cm = {i: 'dim' for i in range(k)}
        if done: mark[s.node] = 'good'
        else:
            cm[k] = 'bad' if s.has_incoming else 'active'; em = {(s.a, s.b): 'active'}
            mark[s.node] = 'bad' if s.has_incoming else 'active'
    return [graph1557(s, mark=mark, edge_mark=em),
            chips('Edge list, scanned from the left', [f'{a} → {b}' for a, b in E], mark=cm),
            chips('Start set', ans if not end else s._result, side=True, empty='nothing yet')]
def miss1557(s):
    E = s._args['edges']; k = E.index([s.a, s.b]); n = s.node
    if n == 0 and k == 0: return f'Only the arrowhead matters. {s.a} → {s.b} points at {s.b}, not {n}, so keep scanning.'
    if k == len(E) - 1: return f'The last edge points at {s.b}. No edge is left that could point at {n}.'
    return [f'Points at {s.b}. Keep looking for {n}.', f'This one lands on {s.b}, not {n}.', f'Head is {s.b}: no help for {n}.', f'Still nothing into {n}; this enters {s.b}.'][(k + n) % 4]
def hit1557(s):
    k = s._args['edges'].index([s.a, s.b]) + 1
    if s.node == 1: return f'The very first edge points into 1. So 1 can be reached from {s.a}, and starting at 1 would be a waste.'
    return f'Edge {k} of the scan points into {s.node}, coming from {s.a}. Something else can reach it, so leave it out.'
scene(1557, 'brute', view=view1557b, start='for node',
      plan=['Pick a node', 'Scan the edges for one that points into it', 'None found: it must be a starting node'],
      intro='Find the fewest starting nodes from which every node can be reached. First idea: test each node by searching the edge list for an arrow into it.',
      steps=[step('if b==node', where=lambda s: not s._branch, plan=1, tone='info', title=lambda s: f'Node {s.node}: check {s.a} → {s.b}',
                  say=miss1557),
             step('has_incoming=True', plan=1, tone='bad', title=lambda s: f'{s.node} has an arrow coming in', say=hit1557),
             step('if not has_incoming', where=lambda s: s._branch, plan=2, tone='good', title=lambda s: f'Nothing points into {s.node}',
                  say=lambda s: f'All {len(s._args["edges"])} edges were checked. No one can reach {s.node}, so the only way to cover it is to start there.')],
      facts=lambda s: [('answer', None if s.answer is None else count_e(len(s.answer)), 'good')],
      outro=lambda s: f'Start from {listed(s._result)}. The edge list was rescanned for every node, although one look at each edge holds all the information.')
def view1557f(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    inc = list(s.incoming or [False] * 6)
    final = end or (live and s._sub == 'pick')
    cells = ['yes' if x else ('no' if final else '') for x in inc]
    mark = {i: 'bad' for i, x in enumerate(inc) if x}
    gm = dict(mark); em = {}; am = dict(mark)
    if live and not final: em = {(s.a, s.b): 'active'}; gm[s.b] = 'active'; am[s.b] = 'active'
    if final:
        for i, x in enumerate(inc):
            if not x: gm[i] = 'good'; am[i] = 'good'
    return [graph1557(s, mark=gm, edge_mark=em), array('Has an arrow coming in?', cells, mark=am)]
def mark1557(s):
    a, b = s.a, s.b
    before = s._prev.incoming
    if before and before[b]: return f'{b} was already marked. A second arrow into it changes nothing.'
    if (a, b) == (0, 1): return 'Read each edge once and look only at where it lands. 1 can be reached from elsewhere, so it is never needed as a start.'
    return f'{a} → {b} lands on {b}: mark it. Where the arrow comes from does not matter.'
scene(1557, 'fast', view=view1557f, start='for a,b',
      plan=['Read every edge once', 'Mark the node it points into', 'The unmarked nodes are the answer'],
      intro='A node with an incoming arrow can always be reached through it. So the only question per node is: does anything point here?',
      steps=[step('incoming[b]=True', plan=1, tone='move', title=lambda s: f'Edge {s.a} → {s.b}', say=mark1557),
             step('return [node', before=True, expand=lambda s: ['pick'], plan=2, tone='good', title='Take the unmarked nodes',
                  say=lambda s: f'{listed([i for i, x in enumerate(s.incoming) if not x])} were never marked, so they must be starts. They are also enough: walking any node backwards ends at one of them.')],
      outro=lambda s: f'Start from {listed(s._result)}. One pass over the edges, with no searching at all.')

# ---------------------------------------------------------------- 1722 Minimize Hamming Distance After Swap Operations
example(1722, {'source': [1, 2, 3, 4, 5], 'target': [3, 1, 4, 5, 2], 'allowedSwaps': [[0, 1], [1, 2], [3, 4]]}, 2)
def group1722(s, i):
    g = {i}
    for _ in range(5):
        for a, b in s._args['allowedSwaps']:
            if a in g or b in g: g |= {a, b}
    return sorted(g)
def view1722b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    src, tgt = s._args['source'], s._args['target']
    swaps = s._args['allowedSwaps']
    used = set(s.matched or set())
    tm = {i: 'done' for i in used}; sm = {}
    if live:
        g = group1722(s, s.index)
        for i in g: tm.setdefault(i, 'info')
        sm[s.index] = 'active'
        if s.found is True: tm[s.node] = 'good'; sm[s.index] = 'good'
        elif s._branch: sm[s.index] = 'bad'
        elif s._branch is None and s.node is not None and s.seen: tm[s.node] = 'active'
    return [array('source (arcs = allowed swaps)', src, mark=sm, arcs=[(a, b, 'info') for a, b in swaps], plain=True),
            array('target (green = just claimed, faded green = used)', tgt, mark=tm)]
def try1722(s):
    g = group1722(s, s.index); v = s.number
    if s.index == 0: return f'Swaps can be repeated, so a value may travel anywhere its chain of swaps reaches. From position 0 that is positions {listed(g)}.'
    return f'The value {v} sits at position {s.index}. It can only end up at positions {listed(g)}. Unclaimed ones among them are tinted.'
def look1722(s):
    n, v = s.node, s.number
    if s.target[n] != v: return f'For the {v} from position {s.index}: target position {n} holds {s.target[n]}, so keep looking.'
    if n in s.matched: return f'Target position {n} holds {v}, but an earlier value has already claimed it.'
    return f'Target position {n} holds {v} and nobody has claimed it.'
def got1722(s):
    return f'target wants a {s.number} at position {s.node}, which is reachable and unclaimed. Claim it so no other value can use it.'
def miss1722(s):
    g = group1722(s, s.index)
    return f'No unclaimed {s.number} among target positions {listed(g)}. Wherever this {s.number} goes, that position will differ.'
scene(1722, 'brute', view=view1722b, start='for index', gap=lambda s: 'A position already looked at is taken off the stack again and skipped.' if gapped(s, 'while stack') else '',
      routine={'for a,b in allowedSwaps': 'builds the neighbour lists from the swap arcs already drawn'},
      plan=['Find where this value can travel', 'Claim a matching spot in target', 'No spot: count one mismatch'],
      intro='Only source may be rearranged, using the listed swaps as often as you like. Make as few positions differ from target as possible.',
      steps=[step('found=False', plan=0, tone='info', title=lambda s: f'Where can the {s.number} go?', say=try1722),
             step('seen.add(node)', plan=0, tone='move', title=lambda s: f'The {s.number} tries position {s.node}', say=look1722),
             step('matched.add(node)', plan=1, tone='good', title=lambda s: f'The {s.number} matches position {s.node}', say=got1722),
             step('if not found', where=lambda s: s._branch, plan=2, tone='bad', title=lambda s: f'No home for the {s.number}', calc=lambda s: f'mismatches = {s.distance}', say=miss1722)],
      outro=lambda s: f'{s._result} positions must differ. It works, but the same connected positions were searched again for every value in them.')

def root1722(s, i):
    p = s.parent
    while p[i] != i: i = p[i]
    return i
def view1722f(s):
    end = s._phase == 'end'; start = s._phase == 'start'
    src, tgt = s._args['source'], s._args['target']
    tint = ['info', 'alt', 'pink', 'done', 'plain']
    roots = [root1722(s, i) for i in range(5)] if s.parent else list(range(5))
    multi = []
    for r in roots:
        if roots.count(r) > 1 and r not in multi: multi.append(r)
    col = {i: tint[multi.index(r)] for i, r in enumerate(roots) if r in multi}
    sm, tm = dict(col), dict(col)
    checking = s._phase == 'step' and s.distance is not None and s._sub is None
    done = []
    if checking: done = list(range(s.index + 1))
    if checking or end:
        left = list(src); tm = {}
        for i in (done or range(5)):
            pool = [j for j in range(5) if roots[j] == roots[i] and left[j] == tgt[i]]
            tm[i] = 'good' if pool else 'bad'
            if pool: left[pool[0]] = None
    rows = []
    if s.counts is not None and (s.distance is not None or s._sub == 'pool'):
        for r in multi:
            members = [i for i in range(5) if roots[i] == r]
            rows.append([listed(members), listed([v for (k, v), c in s.counts.items() if k == r for _ in range(c)])])
    return [array('source (same colour = same swap group)', src, mark=sm, arcs=[(a, b, 'info') for a, b in s._args['allowedSwaps']], plain=True),
            array('target (green = supplied, red = mismatch)', tgt, mark=tm),
            table('Unused values per group', ['positions', 'values'], rows, side=True)]
def join1722(s):
    n = 5 - len({root1722(s, i) for i in range(5)})
    a, b = s._args['allowedSwaps'][n - 1]
    if n == 1: return f'Positions {a} and {b} can trade values. Join them into one group: only the group matters, not who swaps with whom.'
    if n == 2: return 'Position 2 joins through position 1. Repeated swaps can now put any of 1, 2, 3 in any order across these three places.'
    return f'Positions {a} and {b} form a second group. No swap links it to the first.'
def take1722(s):
    i, v = s.index, s.number
    if s._branch: return f'Position {i} wants {v}, and its group still has one. Use it up.' if i else f'Position 0 wants {v}. Its group holds a {v}, and order inside a group is free, so it can be brought here.'
    if v == 4: return 'Position 2 wants 4. A 4 does exist, but in the other group, and no swap can carry it across.'
    return f'Position {i} wants {v}, but the only {v} of source is in the other group. One more mismatch.'
scene(1722, 'fast', view=view1722f, start='for a,b', routine={'for index,number in enumerate(source': 'counting each source value into its group; the pool step shows the finished bags', 'while node!=parent[node]': 'climbing to the group root inside find'},
      plan=['Join positions linked by swaps', 'Collect the values held by each group', 'Let each target position take a value'],
      intro='Inside a connected group of positions, swaps can produce any arrangement. So forget the order and keep just the bag of values per group.',
      steps=[step('parent[b]=a', plan=0, tone='move', title='Join two positions into a group', say=join1722),
             step('distance=0', before=True, expand=lambda s: ['pool'], plan=1, tone='info', title='Pool the values of each group',
                  say='Each group now owns a bag of values: the first owns 1, 2 and 3, the second owns 4 and 5. Now let target ask for them one by one.'),
             step('if counts.get', where=lambda s: s._branch, plan=2, tone='good', title=lambda s: f'Position {s.index} gets its {s.number}', say=take1722),
             step('else:distance+=1', plan=2, tone='bad', title=lambda s: f'Position {s.index} cannot get {s.number}', calc=lambda s: f'mismatches = {s.distance}', say=take1722)],
      facts=lambda s: [('distance', s.distance, 'bad'), ('number', s.number, 'info')] + [('key', 'hidden', 'info'), ('size', 'hidden', 'info')],
      outro=lambda s: f'{s._result} mismatches. Groups were built once, and each value was counted once and used at most once.')

# ---------------------------------------------------------------- 2115 Find All Possible Recipes from Given Supplies
example(2115, {'recipes': ['meal', 'burger', 'bun', 'cake'], 'ingredients': [['burger', 'meat'], ['bun', 'meat'], ['yeast', 'flour'], ['flour', 'eggs']], 'supplies': ['yeast', 'flour', 'meat']}, ['bun', 'burger', 'meal'])
def view2115b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    have = set(s._args['supplies']) | set(s.answer or [])
    if end: have |= set(s._result)
    rows, mark = [], {}
    for i, (r, needs) in enumerate(zip(s._args['recipes'], s._args['ingredients'])):
        miss = [x for x in needs if x not in have]
        status = 'made' if r in have else ('' if s._phase == 'start' else 'missing ' + ', '.join(miss) if miss and (end or i < s._n) else '')
        rows.append([r, ', '.join(needs), status])
        if r in have: mark[i] = 'good'
        if live and r == s.recipe: mark[i] = ('good' if s._branch is None else 'active') if r in have else 'bad'
    pantry = list(s._args['supplies']) + [r for r in s._args['recipes'] if r in have]
    return [table('Recipes, checked top to bottom', ['recipe', 'needs', 'status'], rows, mark=mark),
            chips('Available', pantry, mark={i: 'good' for i in range(3, len(pantry))})]
def no2115(s):
    r, have, k = s.recipe, s.available, len(s.answer)
    needs = s._args['ingredients'][s._args['recipes'].index(r)]
    miss = [x for x in needs if x not in have]
    if r in s.answer:
        if r == 'meal': return 'Final sweep: meal is already made, so there is nothing to do for it.'
        if r == 'burger': return 'Burger was made earlier, so this sweep skips it.' if s.changed else 'Burger is made already, and this sweep has found nothing new so far.'
        return 'Bun is already made. It is skipped, not made twice.' if k == 1 else 'Bun has been available for a while, so it is skipped.' if s.changed else 'Bun was made back in the first sweep, so it is skipped again.'
    if r == 'meal' and k < 2: return 'Meal needs a burger, which is not available yet. It might be made later, so this list will have to be read again.' if not k else 'Second sweep. Meal still has no burger, because burger is checked after it.'
    if r == 'burger': return 'Burger needs a bun. Bun comes further down the list, so it has not been made at this moment.'
    if k == 1: return 'Cake needs eggs. No supply and no recipe provides eggs.'
    if k == 2: return 'Cake is checked again, with the same result: still no eggs.'
    if s.changed: return 'Cake once more: eggs are still missing. Meal was made in this sweep, so one more sweep follows.'
    return f'Cake still lacks {listed(miss)}. This whole sweep made nothing, so the search stops.'
scene(2115, 'brute', view=view2115b, start='while changed',
      plan=['Read through all recipes', 'All ingredients available? Make it', 'Repeat until a pass makes nothing'],
      intro='A finished recipe can be an ingredient of another one. So keep reading the list and make whatever has become possible.',
      steps=[step('if recipe not in answer', where=lambda s: not s._branch, plan=0, tone=lambda s: 'info' if s.recipe in s.answer else 'bad', title=lambda s: f'{s.recipe.capitalize()} is already made' if s.recipe in s.answer else f'Cannot make {s.recipe} yet', say=no2115),
             step('available.add', plan=1, tone='good', title=lambda s: f'Make {s.recipe}',
                  say=lambda s: {'bun': 'Yeast and flour are both supplies, so a bun can be made. It now counts as available.', 'burger': 'In the second pass bun exists, and meat was a supply: burger becomes possible.', 'meal': 'Only in the third pass is the burger there for the meal.'}[s.recipe])],
      facts=lambda s: [('answer', None if s.answer is None else count_e(len(s.answer)), 'good')] + [('needs', 'hidden', 'info')] + ([('changed', True, 'info')] if s._phase == 'step' and s._branch is None else []),
      outro='Bun, meal and burger can be made. The order of the list forced several passes, rechecking recipes that had not moved.')

N2115 = ['yeast', 'flour', 'eggs', 'meat', 'bun', 'cake', 'burger', 'meal']
P2115 = {'meat': (.12, 0), 'yeast': (0, .33), 'flour': (.12, .66), 'eggs': (0, 1), 'bun': (.45, .42), 'cake': (.45, 1), 'burger': (.82, .42), 'meal': (1, 0)}
def view2115f(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    a = s._args
    E = [(x, r) for r, needs in zip(a['recipes'], a['ingredients']) for x in needs]
    rem = s.remaining or {r: len(n) for r, n in zip(a['recipes'], a['ingredients'])}
    have = list(a['supplies']) + list(s.answer or [])
    if end: have = list(a['supplies']) + list(s._result)
    mark = {n: 'done' for n in have}; em = {}
    if live:
        for q in s.queue or []: mark[q] = 'info'
        mark[s.item] = 'active'; mark[s.recipe] = 'good' if rem[s.recipe] == 0 else 'alt'; em = {(s.item, s.recipe): 'active'}
    if end: mark.update({'cake': 'bad', 'eggs': 'bad'})
    return [graph('Ingredient → recipe (number = ingredients still missing)', N2115, E, directed=True, pos=P2115, height=320, mark=mark, edge_mark=em, sub=rem),
            queue('Available, not yet passed on', list(s.queue) if s.queue is not None and not end and s._phase != 'start' else [] if end else a['supplies'])]
def dec2115(s):
    x, r, n = s.item, s.recipe, s.remaining[s.recipe]
    if x == 'yeast': return 'Take yeast from the queue and tell only the recipes that use it. Bun now misses just one thing.'
    if r == 'cake': return 'Flour also feeds cake. Its other ingredient is eggs, which never arrives, so its count stays at 1.'
    if n == 0: return f'{x.capitalize()} was the last thing {r} was waiting for.'
    return f'{x.capitalize()} feeds {r}, which still waits for {n} more ingredient.'
scene(2115, 'fast', view=view2115f, start='while queue', gap=lambda s: 'Last, meal leaves the queue. No recipe uses it, so no count changes.' if gapped(s, 'while queue') else '',
      routine={'for recipe,needs in zip(recipes,in': 'counting ingredients; the opening picture shows every count', 'for item in needs:graph': 'drawing one arrow per ingredient'},
      plan=['Count what each recipe is missing', 'Pass each available item to its users', 'A count of zero makes a new item'],
      intro='Turn the arrows around: from each ingredient to the recipes that need it. A recipe then only has to count down as things arrive.',
      steps=[step('remaining[recipe]-=1', plan=1, tone='move', title=lambda s: f'{s.item.capitalize()} counts for {s.recipe}', calc=lambda s: f'{s.recipe}: {s.remaining[s.recipe]} missing', say=dec2115),
             step('queue.append(recipe)', plan=2, tone='good', title=lambda s: f'{s.recipe.capitalize()} can be made',
                  say=lambda s: {'bun': 'Its count reached zero. Bun joins the queue and is passed on like any supply.', 'burger': 'Burger is ready too, and it joins the queue for whoever needs it.', 'meal': 'Meal is ready. Nothing uses a meal, so passing it on will change no counts.'}[s.recipe])],
      facts=lambda s: [('answer', None if s.answer is None else count_e(len(s.answer)), 'good')] + [('graph', 'hidden', 'info')],
      outro='Cake stays stuck at 1. Every ingredient arrow was followed at most once, with no repeated passes over the list.')

# ---------------------------------------------------------------- 2316 Count Unreachable Pairs of Nodes in an Undirected Graph
POS2316 = {0: (0, 0), 2: (.28, 0), 4: (.28, 1), 5: (0, 1), 1: (.62, 0), 6: (.62, 1), 3: (1, .5)}
TINT2316 = ['info', 'alt', 'pink']
def comps2316(edges):
    out = []
    for n in range(7):
        if any(n in c for c in out): continue
        c = [n]
        for u in c:
            for a, b in edges:
                for x, y in ((a, b), (b, a)):
                    if x == u and y not in c: c.append(y)
        out.append(c)
    return out
def graph2316(s, mark):
    return graph('Undirected graph', range(7), s._args['edges'], pos=POS2316, height=170, mark=mark)
def paint2316(s):
    """Colour visited nodes by the group they belong to."""
    mark = {}
    for k, c in enumerate(comps2316(s._args['edges'])):
        for n in c:
            if n in (s.seen or set()) or s._phase == 'end': mark[n] = TINT2316[k]
    return mark
def pairing2316(s): return s._phase == 'step' and s.right is not None
def view2316b(s):
    mark = paint2316(s)
    if s._phase == 'step' and not pairing2316(s) and s.node is not None and not s._branch: mark[s.node] = 'active'
    pairs = [f'{s.sizes[i]} × {s.sizes[j]} = {s.sizes[i] * s.sizes[j]}' for i, j in [(0, 1), (0, 2), (1, 2)]] if s._phase == 'end' else []
    if pairing2316(s):
        allp = [(0, 1), (0, 2), (1, 2)]
        k0 = allp.index((s.left, s.right))
        for i, j in allp[:k0 + 1]:
            pairs.append(f'{s.sizes[i]} × {s.sizes[j]} = {s.sizes[i] * s.sizes[j]}')
        i, j = allp[k0]; mark = {n: 'dim' for n in range(7)}
        for k in (i, j):
            for n in comps2316(s._args['edges'])[k]: mark[n] = TINT2316[k]
    sizes = list(s.sizes or [])
    return [graph2316(s, mark), chips('Group sizes', sizes, mark={i: TINT2316[i] for i in range(len(sizes))}, empty='none yet'),
            chips('Pairs across two groups', pairs, empty='not counted yet')]
def size2316(s):
    k = len(s.sizes); n = s.sizes[-1]
    if k == 1: return f'Starting at 0, the search reaches {n} nodes. They can all reach one another, so none of them forms an unreachable pair among themselves.'
    if n == 1: return 'Node 3 has no edge at all: a group of one.'
    return f'A node not yet seen starts a new group. It holds {n} nodes, cut off from the first group.'
def pair2316(s):
    a, b = s.left, s.right
    if (a, b) == (0, 1): return f'Pick one node from the group of {s.sizes[a]} and one from the group of {s.sizes[b]}. Every such choice is a pair with no path.'
    if (a, b) == (0, 2): return f'The group of {s.sizes[a]} against the lone node gives {s.sizes[a] * s.sizes[b]} more pairs.'
    return f'Last combination of groups: {s.sizes[a]} against {s.sizes[b]}.'
def skip2316(s):
    seen = [v['start'] for v in gapped(s, 'for start in')]
    if seen and s._vars.get('right') is not None: seen.append(s.start)
    if seen: return ('Node ' if len(seen) == 1 else 'Nodes ') + listed(seen) + (' was' if len(seen) == 1 else ' were') + ' already reached, so no new search starts there.'
    return 'The last group has no later group left to pair with.' if gapped(s, 'for left') else ''
scene(2316, 'brute', view=view2316b, start='for start', gap=skip2316,
      routine={'for a,b in edges:graph': 'builds the neighbour lists from the edges already drawn', 'for neighbor in graph[node]': 'checking neighbours; each node reached gets its own step'},
      plan=['Search out each connected group', 'Note its size', 'Multiply the sizes of every two groups'],
      intro='Two nodes are unreachable exactly when they lie in different groups. So first find the groups, then count pairs between them.',
      steps=[step('node=stack.pop()', plan=0, tone='move', title=lambda s: f'Reach node {s.node}',
                  say=lambda s: f'Begin a search at {s.node}.' if s.size == 1 else f'{s.node} is connected to this group, which now has {s.size} nodes.'),
             step('sizes.append', plan=1, tone='info', title=lambda s: f'A group of size {s.sizes[-1]}', say=size2316),
             step('answer+=sizes', plan=2, tone='good', title=lambda s: f'Pairs between two groups: +{s.sizes[s.left] * s.sizes[s.right]}', say=pair2316)],
      outro='14 unreachable pairs. With many small groups, pairing every group with every other group takes many multiplications.')
def view2316f(s):
    mark = paint2316(s)
    if s._phase == 'step' and s.node is not None and not s._branch and s._sub is None: mark[s.node] = 'active'
    return [graph2316(s, mark)]
def add2316(s):
    n, before = s.size, s.processed - s.size
    if before == 0: return f'This first group of {n} has no earlier nodes to pair with, so nothing is added yet.'
    if n == 2: return f'Each of these {n} nodes is cut off from all {before} earlier ones: {n} × {before} new pairs.'
    return f'Node 3 is cut off from all {before} earlier nodes at once. No need to look at the groups separately.'
scene(2316, 'fast', view=view2316f, start='for start', gap=skip2316,
      routine={'for a,b in edges:graph': 'builds the neighbour lists from the edges already drawn', 'for neighbor in graph[node]': 'checking neighbours; each node reached gets its own step'},
      plan=['Search out one group', 'Pair it with all nodes seen before', 'Add its size to the seen total'],
      intro='Pairs can be counted as the groups are found. A new group is cut off from every node in the earlier groups, whatever their shapes.',
      steps=[step('node=stack.pop()', plan=0, tone='move', title=lambda s: f'Reach node {s.node}',
                  say=lambda s: (['Start at node 0 and follow edges.', 'The first group is finished. Node 1 was never reached, so it opens a second group.', 'Node 3 is the only one not yet seen.'][[0, 1, 3].index(s.node)]) if s.size == 1 else f'An edge leads to {s.node}: size {s.size} so far.'),
             step('processed+=size', plan=1, tone='good', title=lambda s: f'Group of {s.size}: add {s.size * (s.processed - s.size)} pairs', calc=lambda s: f'{s.processed - s.size} × {s.size} = {(s.processed - s.size) * s.size}', say=add2316)],
      facts=lambda s: [('size', s.size, 'info')] + [('graph', 'hidden', 'info')],
      outro='Same 14 pairs, counted in one pass. Only a running total of earlier nodes was needed, not a list of sizes.')

# ---------------------------------------------------------------- 847 Shortest Path Visiting All Nodes
POS847 = {0: (.5, .5), 1: (.1, .5), 2: (.85, 0), 3: (.85, 1)}
def graph847(s, mark=None, edge_mark=None, height=150):
    E = [(0, b) for b in s._args['graph'][0]]
    return graph('A star: every trip between outer nodes passes node 0', range(4), E, pos=POS847, height=height, mark=mark, edge_mark=edge_mark)
def layers847(g, starts):
    """Breadth-first layers of (node, visited) states, with one walk to each state."""
    walk = {(n, 1 << n): [n] for n in starts}; layers = [list(walk)]
    while layers[-1]:
        new = []
        for n, m in layers[-1]:
            for x in g[n]:
                st2 = (x, m | 1 << x)
                if st2 not in walk: walk[st2] = walk[n, m] + [x]; new.append(st2)
        layers.append(new)
    return walk, layers
seen847 = lambda m: [i for i in range(4) if m >> i & 1]
state847 = lambda st2: f'at {st2[0]}, seen ' + ' '.join(map(str, seen847(st2[1])))
def walkmarks847(path):
    mark = {n: 'good' for n in path}; mark[path[-1]] = 'active'
    return mark, {(a, b): 'info' for a, b in zip(path, path[1:])}
arrow847 = lambda path: [str(n) for n in path]
def winner847(g, starts):
    walk, layers = layers847(g, starts)
    return next(walk[st2] for layer in layers for st2 in layer if st2[1] == 15)
def view847b(s):
    g = s._args['graph']; end = s._phase == 'end'
    mark, em, path = {}, {}, []
    res = {}
    if s._phase == 'step':
        walk = layers847(g, [s.start])[0]
        path = [s.start] if s._sub == 'begin' else walk[s.node, s.mask]
        mark, em = walkmarks847(path)
        if s._sub in ('new', 'seen'):
            tone = 'good' if s._sub == 'new' else 'bad'
            mark[s.neighbor] = em[s.node, s.neighbor] = tone
    if end:
        path = winner847(g, [1]); mark, em = walkmarks847(path); mark = {n: 'good' for n in range(4)}
    done = 4 if end else 0 if s._phase == 'start' else s.start + (1 if s._sub == 'count' else 0)
    rows = [[i, len(winner847(g, [i])) - 1 if i < done else ''] for i in range(4)]
    return [graph847(s, mark, em), chips('The walk being looked at', arrow847(path), empty='not started'),
            chips('Fewest steps from each start', [f'{i}: {n}' if n != '' else f'{i}: ?' for i, n in rows], mark={s.start: 'active'} if s._phase == 'step' else {}, side=True)]
def gap847b(s):
    states = len(gapped(s, 'while queue'))
    attempts = len(gapped(s, 'for neighbor'))
    if states and attempts:
        return f'Start {s.start}: expand {plural(states, "earlier state")} and try {plural(attempts, "edge")} before the complete walk comes out.'
    return ''
def done847b(s):
    k = s.distance
    if s.start == 0: return 'All four seen. No shorter walk exists from the centre.'
    if s.start == 1: return 'A leaf saves a step, found only by a second search.'
    return f'Leaf {s.start} gives {k} too, after all the work again.'
def edge847(s):
    return f'From {s.node} to {s.neighbor}: {"queue" if s._sub == "new" else "already seen"}'
def attempt847(s):
    n, mask = s.state
    seen = listed(seen847(mask))
    if s._sub == 'seen':
        return f'The state at {n} with {seen} visited has already been queued. An equal or shorter walk got this far.'
    if mask == s.mask:
        return f'Node {n} was visited on this walk, but the state at {n} with {seen} visited is new. Queue it at length {s.distance + 1}.'
    return f'This edge adds node {n}. Queue the state at {n} with {seen} visited, at length {s.distance + 1}.'
scene(847, 'brute', view=view847b, start='for start', gap=gap847b,
      plan=['Pick one start node', 'Search walks by length, tracking what is seen', 'Keep the shortest over all starts'],
      intro='The walk may start anywhere and may repeat nodes and edges. Simplest idea: try each start on its own and keep the best.',
      steps=[step('queue=deque([(start', expand=lambda s: ['begin'], plan=0, tone='info', title=lambda s: f'Search from node {s.start}',
                  say=lambda s: 'The first walk is at node 0 with only 0 visited. Track both where the walk stands and which nodes it has visited.' if s.start == 0 else f'Begin a fresh search at leaf {s.start}. The visited sets from earlier starts are discarded.'),
             step('seen.add(state);queue.append', where=lambda s: s.start == 0, expand=lambda s: ['new'], plan=1, tone='good', title=edge847, say=attempt847),
             step('if state not in seen', where=lambda s: s.start == 0 and not s._branch, expand=lambda s: ['seen'], plan=1, tone='bad', title=edge847, say=attempt847),
             step('answer=min', expand=lambda s: ['count'], plan=2, tone='good', title=lambda s: f'Start {s.start} needs {s.distance} steps', say=done847b)],
      facts=lambda s: [('seen', 'hidden', 'info')] if s._sub == 'begin' else [],
      outro='The minimum over the four searches is 4. Each search rebuilt much the same states as the others.')

def view847f(s):
    g = s._args['graph']; end = s._phase == 'end'
    walk, layers = layers847(g, range(4))
    mark, em, path, states, smark = {}, {}, [], [], {}
    if s._phase == 'start': states = [state847(x) for x in layers[0]]
    if s._phase == 'step':
        path = walk[s.node, s.mask]; mark, em = walkmarks847(path)
        layer = layers[s.distance]
        states = [state847(x) for x in layer]
        smark = {layer.index((s.node, s.mask)): 'good' if s.mask == 15 else 'active'}
        if s._sub in ('new', 'seen'):
            tone = 'good' if s._sub == 'new' else 'bad'
            mark[s.neighbor] = em[s.node, s.neighbor] = tone
    if end:
        path = winner847(g, range(4)); em = walkmarks847(path)[1]; mark = {n: 'good' for n in range(4)}
        states = [state847((path[-1], 15))]; smark = {0: 'good'}
    return [graph847(s, mark, em), chips('One walk, step by step', arrow847(path), empty='not started'),
            chips('All walks of this length: where each stands, what it has seen', states, mark=smark, empty='none yet')]
scene(847, 'fast', view=view847f, start='while queue',
      plan=['Start from every node at once', 'Expand walks one length at a time', 'First state that has seen all wins'],
      intro='Separate searches repeat each other. Since the start is free, put every start into one breadth-first search.',
      steps=[step('queue.append', expand=lambda s: ['new'], plan=1, tone='good', title=edge847, say=attempt847),
             step('if state not in seen', where=lambda s: not s._branch, expand=lambda s: ['seen'], plan=1, tone='bad', title=edge847, say=attempt847),
             step('if mask==full:return', where=lambda s: s.mask == s.full, plan=2, tone='good', title='Every node seen',
                  say=lambda s: f'This is the first state that has seen every node. All shorter walks came out first, so {s.distance} is the minimum.')],
      facts=lambda s: [('mask', picks(s.mask, word='seen'), 'alt')],
      outro='One search, stopped at its first complete walk. The set of seen nodes is what lets a node be revisited without going round in circles.')

# ---------------------------------------------------------------- 924 Minimize Malware Spread
ADJ924 = [[1 if i == j or (min(i, j), max(i, j)) in {(0, 1), (1, 2), (4, 5), (5, 6)} else 0 for j in range(7)] for i in range(7)]
example(924, {'graph': ADJ924, 'initial': [0, 1, 3, 5]}, 5)
E924 = [(0, 1), (1, 2), (4, 5), (5, 6)]
POS924 = {0: (0, 0), 1: (.14, .9), 2: (.3, 0), 3: (.5, .5), 4: (.7, 0), 5: (.86, .9), 6: (1, 0)}
def graph924(s, mark):
    return graph('Network (infection travels along links)', range(7), E924, pos=POS924, height=150, mark=mark)
def view924b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    ini = s._args['initial']
    mark = {n: 'bad' for n in ini}
    rows, rm = [], {}
    cnt = {0: 7, 1: 7, 3: 6, 5: 4}
    done = []
    if live:
        done = ini[:ini.index(s.removed) + (1 if s._branch is not None or (s._sub is None and s._prev.node is not None and s._prev._sub == 'pop') else 0)]
        inf = s.infected or set()
        mark = {n: 'bad' for n in inf}; mark[s.removed] = 'good' if s.removed not in inf else 'bad'
        if s._sub == 'pop': mark[s.node] = 'active'
    if end: done = ini; mark[s._result] = 'good'
    for n in ini:
        rows.append([n, cnt[n] if n in done else ''])
    if live: rm = {ini.index(s.removed): 'active'}
    if end: rm = {ini.index(s._result): 'good'}
    return [graph924(s, mark), table('Remove one, then spread', ['removed', 'infected'], rows, mark=rm, side=True)]
def seed924(s):
    r = s.removed; left = sorted(set(s.initial) - {r})
    if r == 0: return f'Pretend node 0 is not infected. Start the spread from {listed(left)} and see where it gets.'
    if r == 1: return f'Now restore 0 and remove 1 instead: the spread starts from {listed(left)}.'
    if r == 3: return f'Remove 3. It has no links, so nothing else can bring the infection to it.'
    return 'Remove 5. Watch whether anyone else can carry the infection into nodes 4, 5 and 6.'
def spread924(s):
    n, r = s.node, s.removed; near = [b if a == n else a for a, b in E924 if n in (a, b)]
    if not near: return f'Node {n} has no links, so it infects nobody.'
    clean = [x for x in near if x not in s.infected]
    if r in clean: return f'Node {n} infects node {r} again. Taking {r} off the list did not keep it clean.'
    if clean: return f'Node {n} passes the infection to {listed(clean)}.'
    if len(near) == 1: return f'Node {n} only touches node {near[0]}, which has it already.'
    return f'Both neighbours of node {n}, {listed(near)}, are infected: no change.'
def total924(s):
    r, k = s.removed, len(s.infected)
    if r == 0: return f'{k} nodes end up infected. Removing 0 did not help: 1 sits in the same group and reinfects it.'
    if r == 1: return f'Same story: 0 reinfects 1, so again {k}. It does not beat the best so far.'
    if r == 3: return f'Only {k} now. Node 3 stays clean, because no one is linked to it.'
    return f'Only {k}. Node 5 was the sole source in its group, so all three of its nodes stay clean.'
scene(924, 'brute', view=view924b, start='for removed', routine={'for neighbor,edge in enumerate': 'scanning one row of the matrix for links; the step names every linked node'},
      plan=['Remove one infected node from the list', 'Let the infection spread', 'Keep the removal with fewest infected'],
      intro='One node may be taken off the initially infected list, shown in red. Which removal leaves the fewest infected at the end? Try each.',
      steps=[step('infected=set(initial)', plan=0, tone='info', title=lambda s: f'Try removing {s.removed}', say=seed924),
             step('node=stack.pop()', expand=lambda s: ['pop'], plan=1, tone='move', title=lambda s: f'Spread from node {s.node}', say=spread924),
             step('best=len(infected)', plan=2, tone='good', title=lambda s: f'{len(s.infected)} infected: new best', say=total924),
             step('if len(infected)<best', where=lambda s: not s._branch, plan=2, tone='bad', title=lambda s: f'{len(s.infected)} infected: no better', say=total924)],
      facts=lambda s: [('stack', 'hidden', 'info')] if s._sub is None and len(s.infected or []) == 3 else [],
      outro=lambda s: f'Removing {s._result} is best. The whole spread was simulated once for every infected node.')

def view924f(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    ini = s._args['initial']
    tint = ['info', 'alt', 'pink']
    comp = s.component or [-1] * 7
    mark = {n: tint[c] for n, c in enumerate(comp) if c >= 0}
    if s._phase == 'start': mark = {n: 'bad' for n in ini}
    judging = live and s.saved is not None
    if judging: mark = {**mark, s.node: 'active'}
    if end: mark = {**mark, s._result: 'good'}
    sizes = list(s.sizes or [])
    inf = s.infected if s.saved is not None or s._sub == 'count' else None
    members = [[0, 1, 2], [3], [4, 5, 6]]
    rows = [[listed(members[k]), n, inf[k] if inf else ''] for k, n in enumerate(sizes)]
    rm = {comp[s.node]: 'active'} if judging else {}
    return [graph924(s, mark), table('Connected groups', ['nodes', 'size', 'infected inside'], rows, mark=rm)]
def skip924(s):
    seen = [v['start'] for v in gapped(s, 'for start in')]
    if not seen: return ''
    if s._sub == 'count': seen.append(s.start)
    return ('Node ' if len(seen) == 1 else 'Nodes ') + listed(seen) + (' already belongs' if len(seen) == 1 else ' already belong') + ' to a group, so no search starts there.'
def group924(s):
    k = len(s.sizes)
    if k == 1: return 'Infection fills a whole connected group or none of it. So find the groups first. Nodes 0, 1 and 2 form one.'
    if k == 2: return 'Node 3 is linked to nobody: a group of one.'
    return 'Nodes 4, 5 and 6 form the last group.'
def judge924(s):
    n, g = s.node, s.component[s.node]
    if s.infected[g] > 1: return (f'The group of node {n} holds {s.infected[g]} infected nodes. Remove {n} and the other one still infects the whole group.' if n == 0 else f'Node 1 is the other infected node of that group. Without it, node 0 still spreads to everyone there.')
    if n == 3: return 'Node 3 is the only source in its group, so removing it saves the whole group: 1 node.'
    return 'Node 5 is the only source in a group of 3. Saving 3 beats saving 1.'
scene(924, 'fast', view=view924f, start='for start', gap=lambda s: skip924(s),
      routine={'while stack': 'the step shows the finished group', 'for neighbor,edge in enumerate': 'scanning one row of the matrix inside that flood fill', 'for node in initial:infected': 'one count per infected node; the next step shows the totals'},
      plan=['Find the connected groups', 'Count infected nodes in each', 'Save the largest group with one source'],
      intro='Do not simulate each removal. Removing a node only helps if it is the single infected node of its group, and then it saves that whole group.',
      steps=[step('sizes.append', plan=0, tone='info', title=lambda s: f'Group of size {s.sizes[-1]}', say=group924),
             step('answer=min(initial)', before=True, expand=lambda s: ['count'], plan=1, tone='info', title='Count the infected in each group',
                  say='The first group has two infected nodes, the other two have one each. That is all we need to judge every removal.'),
             step('saved=sizes[label]', where=lambda s: s.saved > 0, plan=2, tone='good', title=lambda s: f'Removing {s.node} saves {s.saved}', say=judge924),
             step('if infected[label]==1', where=lambda s: not s._branch, plan=2, tone='bad', title=lambda s: f'Removing {s.node} saves nothing', say=judge924)],
      facts=lambda s: [('stack', 'hidden', 'info'), ('label', 'hidden', 'info')] + ([('node', 'hidden', 'info')] if s.saved is None else [('component', 'hidden', 'info'), ('=answer', s.answer, 'good'), ('infected', count_e(len(s.infected)), 'alt'), ('saved', s.saved, 'good'), ('node', s.node, 'info')]),
      outro=lambda s: f'Remove {s._result}. The groups were found once, and each infected node was judged by looking only at its own group.')

# ---------------------------------------------------------------- 1192 Critical Connections in a Network
E1192 = [[0, 1], [1, 2], [2, 0], [1, 3], [3, 4], [4, 5], [5, 3]]
example(1192, {'n': 6, 'connections': E1192}, [[1, 3]])
POS1192 = {0: (0, .5), 1: (.34, .9), 2: (.2, 0), 3: (.66, .9), 4: (.8, 0), 5: (1, .5)}
def graph1192(s, mark=None, edge_mark=None, sub=None):
    return graph('Network', range(6), E1192, pos=POS1192, height=170, mark=mark, edge_mark=edge_mark, sub=sub)
def gap1192(s):
    if gapped(s, 'for a,b in'): return 'First, all 7 links are stored as neighbour lists.'
    if gapped(s, 'while stack'): return f'This search from {s.a}, {len(s.seen)} nodes taken one at a time. It reached {listed(sorted(s.seen))}.'
    return ''
def view1192b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    mark, em = {}, {}
    found = [tuple(x) for x in (s._result if end else s.answer or [])]
    for e in found: em[e] = 'good'
    if live:
        mark = {n: 'info' for n in s.seen}
        mark[s.a] = 'active'
        mark[s.b] = 'good' if s.b in s.seen else 'bad'
        em[s.a, s.b] = 'bad'
        if s._sub == 'pop':
            if s.b not in s.seen: del mark[s.b]
            mark[s.a] = 'pink'
            mark[s.node] = 'active'
    rows = chips('Critical so far', [f'{a} – {b}' for a, b in found], mark={i: 'good' for i in range(len(found))}, empty='none yet')
    return [graph1192(s, mark, em), rows]
def found(near, seen):
    """Say what a node's neighbours add to a search."""
    near = sorted(set(near)); new = [x for x in near if x not in seen]; old = [x for x in near if x in seen]
    if not new: return f'{listed(old)} {"were" if len(old) > 1 else "was"} already seen, so nothing is added.'
    head = f'{listed(new)} {"are" if len(new) > 1 else "is"} new and {"join" if len(new) > 1 else "joins"}'
    return head + (f'; {listed(old)} already seen.' if old else ' the search.')
def pop1192(s):
    n = s.node
    near = [y for a, b in E1192 for x, y in ((a, b), (b, a)) if x == n and {x, y} != {s.a, s.b}]
    return f'Search at {n}: ' + found(near, s.seen)
def cut1192(s):
    a, b = s.a, s.b
    if b not in s.seen: return f'Without this link, the search from {a} is stuck on {listed(sorted(s.seen))} and never gets to {b}. It was the only way across.'
    k = E1192.index([a, b])
    if k == 0: return f'Cut the link {a} – {b}, drawn red, and search from {a}. Node {b} is still reached the other way round, so this link is not critical.'
    if k == 1: return f'With {a} – {b} cut, the way round goes through 0. A spare route exists.'
    if k == 2: return f'{a} can still get to {b} through 1: the triangle gives every one of its links a backup.'
    return f'The other triangle: {b} is still reached around it, so {a} – {b} has a backup.'
scene(1192, 'brute', view=view1192b, start='for a,b', gap=gap1192,
      routine={'for neighbor in graph[node]': 'following the links of one node; the search step names them'},
      plan=['Cut one link', 'Search from one end', 'Other end lost? The link is critical'],
      intro='A link is critical if cutting it disconnects the network. The direct test: cut each link in turn and see whether its two ends can still meet.',
      steps=[step('node=stack.pop()', where=lambda s: (s.a, s.b) in ((0, 1), (1, 3)), expand=lambda s: ['pop'], plan=1, tone='move', title=lambda s: f'Cut {s.a} – {s.b}: search at {s.node}', say=pop1192),
             step('if b not in seen', plan=2, tone=lambda s: 'good' if s.b not in s.seen else 'move', title=lambda s: f'Cut {s.a} – {s.b}: ' + ('critical' if s.b not in s.seen else 'still connected'), say=cut1192)],
      facts=lambda s: [('answer', None if s.answer is None else count_e(len(s.answer)), 'good')] + [('graph', 'hidden', 'info')],
      outro='Only the bridge 1 – 3 is critical. A full search ran for every single link.')

def view1192f(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    d, low = s.discovery or [-1] * 6, s.low or [-1] * 6
    sub = {i: f'{d[i]} / {low[i]}' for i in range(6) if d[i] >= 0}
    mark = {i: 'done' for i in sub}; em = {}
    path = []
    by = {c.id: c for c in s._calls}; c = s._call
    while c is not None and c.name == 'visit': path.append(c.node); c = by.get(c.parent)
    for call in s._calls:
        if call.name == 'visit' and call.parent is not None and by[call.parent].name == 'visit': em[by[call.parent].node, call.node] = 'info'
    for i in path: mark[i] = 'info'
    for a, b in s.answer or []: em[a, b] = 'good'
    if live:
        mark[s.node] = 'active'
    if end: mark, em = {}, {**em, (1, 3): 'good'}
    return [graph1192(s, mark, em, sub), chips('Under each node: found at / lowest reachable', [f'{a} – {b} critical' for a, b in s.answer or []], mark={0: 'good'} if s.answer else {}, empty='no critical link yet')]
def enter1192(s):
    n, t = s.node, s.discovery[s.node]
    if n == 0: return 'Number each node in the order the search finds it. "Lowest" is the smallest number its subtree can reach without using the link it came in by.'
    if n == 3: return f'Cross to node 3, found number {t}. So far it can reach nothing earlier than itself.'
    return f'Walk deeper to node {n}, found number {t}. Its lowest value starts at its own number.'
def back1192(s):
    n, x = s.node, s.neighbor
    return f'{n} has a link back to {x}, which was found earlier and is not where we came from. So {n} can reach number {s.discovery[x]}: a way round exists.'
def up1192(s):
    n, x = s.node, s.neighbor; lx, dn = s.low[x], s.discovery[n]
    if lx > dn: return f'Nothing below {x} gets back to {n} or earlier: its lowest is {lx}, but node {n} has number {dn}. Cut {n} – {x} and {x} is stranded.'
    if lx == dn: return f'Back from {x}: it can reach number {lx}, which is node {n} itself, by another route. Link {n} – {x} has a backup.'
    return f'Back from {x}: it can reach number {lx}, earlier than {n}. So {n} inherits that, and link {n} – {x} has a backup.'
scene(1192, 'fast', view=view1192f, start='visit(0,-1)', gap=lambda s: 'Also checked, with nothing to change: the link back to the parent, or a node that lowers no number.' if gapped(s, 'for neighbor in') else '',
      routine={'for a,b in connections:graph': 'builds the neighbour lists from the links already drawn'},
      plan=['Number nodes as the search finds them', 'Track the earliest number reachable', 'A child that cannot get back: critical'],
      intro='One depth-first search can test every link. A link into a subtree is critical only if nothing in that subtree has another way back.',
      steps=[step('discovery[node]=low[node]=time', plan=0, tone='move', title=lambda s: f'Find node {s.node}', say=enter1192),
             step('low[node]=min(low[node],discovery[neighbor])', where=lambda s: s.low[s.node] < s._prev.low[s.node] if s._prev and s._prev.low else False, plan=1, tone='info', title=lambda s: f'{s.node} reaches back to {s.neighbor}', calc=lambda s: f'lowest of {s.node} = {s.low[s.node]}', say=back1192),
             step('if low[neighbor]>discovery[node]', plan=2, tone=lambda s: 'good' if s._branch else 'move', title=lambda s: f'{s.node} – {s.neighbor}: ' + ('critical' if s._branch else 'has a backup'),
                  calc=lambda s: f'{s.low[s.neighbor]} > {s.discovery[s.node]}' if s._branch else f'{s.low[s.neighbor]} ≤ {s.discovery[s.node]}', say=up1192)],
      facts=lambda s: [('answer', None if s.answer is None else count_e(len(s.answer)), 'good')] + [('graph', 'hidden', 'info')],
      outro='Only 1 – 3 is critical. Every link was looked at from each end once, instead of one search per link.')

# ---------------------------------------------------------------- 1368 Minimum Cost to Make at Least One Valid Path in a Grid
example(1368, {'grid': [[1, 3, 3], [3, 2, 4], [1, 4, 1]]}, 1)
ARW = {1: '→', 2: '←', 3: '↓', 4: '↑'}
WORD1368 = {1: 'right', 2: 'left', 3: 'down', 4: 'up'}
STEP1368 = {(0, 1): 1, (0, -1): 2, (1, 0): 3, (-1, 0): 4}
def grids1368(s, src=None, dst=None, tone='good', final=False):
    g = s._args['grid']
    d = s.distance or [[0 if (r, c) == (0, 0) else float('inf') for c in range(3)] for r in range(3)]
    cost = [['∞' if v == float('inf') else v for v in row] for row in d]
    cm = {}
    if src: cm = {src: 'info'}
    if dst: cm[dst] = tone
    if final: cm = {(2, 2): 'good'}
    return [grid('Each cell: its arrow, then cheapest cost so far', [[f'{ARW[g[r][c]]} {cost[r][c]}' for c in range(3)] for r in range(3)], mark=cm)]
def view1368b(s):
    live = s._phase == 'step' and s._sub is None
    return grids1368(s, (s.row, s.col) if live else None, (s.r, s.c) if live else None, final=s._phase == 'end')
def why1368(s):
    a, b = (s.row, s.col), (s.r, s.c)
    way = WORD1368[STEP1368[s.r - s.row, s.c - s.col]]
    free = s.grid[s.row][s.col] == STEP1368[s.r - s.row, s.c - s.col]
    head = f'Step {way} from row {s.row}, column {s.col}. '
    return head + ('Its arrow already points that way, so it costs nothing extra.' if free else 'Its arrow points elsewhere, so this costs 1 change.')
def sweep1368(s):
    p = s._prev
    return p is not None and p.row is not None and p._sub is None and (s.row, s.col) < (p.row, p.col)
def better1368(s):
    old = s._prev.distance[s.r][s.c] if s._prev and s._prev.distance else float('inf')
    new = 'A new sweep begins. ' if sweep1368(s) else ''
    if old != float('inf'): return new + f'A cheaper way in: {s.distance[s.r][s.c]} replaces {old}. ' + why1368(s)
    return new + why1368(s)
scene(1368, 'brute', view=view1368b, start='while changed', gap=lambda s: 'Directions that leave the grid or are no cheaper than the cost already known.' if s._gap else '',
      plan=['Start cell costs 0, the rest unknown', 'Try to improve every neighbour of every cell', 'Repeat until a whole sweep changes nothing'],
      intro='Following an arrow is free, going any other way costs 1 to rewrite it. Sweep the grid and keep lowering costs until nothing changes.',
      steps=[step('distance[r][c]=candidate', plan=1, tone='good', title=lambda s: f'Row {s.r}, column {s.c} costs {s.candidate}', calc=lambda s: f'{s.distance[s.row][s.col]} + {s.candidate - s.distance[s.row][s.col]} = {s.candidate}', say=better1368),
             step('return distance', before=True, expand=lambda s: ['last'], plan=2, tone='info', title='A sweep with no change',
                  say='Every cell tried all four directions again and nothing got cheaper, so these costs are final.')],
      facts=lambda s: [('directions', 'hidden', 'info'), ('index', 'hidden', 'info')],
      outro=lambda s: f'{s._result} change is enough. Every sweep re-examines all cells, including ones that can no longer improve.')

def view1368f(s):
    live = s._phase == 'step' and s.r is not None and s._branch is not None
    stop = s._phase == 'step' and s._sub == 'stop'
    q = [] if s._phase == 'end' else list(s.queue) if s.queue is not None else [(0, 0, 0)]
    gs = grids1368(s, (s.row, s.col) if s._phase == 'step' and not stop else None, (s.r, s.c) if s._phase == 'step' and not stop else None, final=stop or s._phase == 'end')
    return gs + [queue('Cells to expand (cost @ row, column)', [f'{c} @ {r},{k}' for c, r, k in q])]
def free1368(s):
    lead = 'A free move: the cost does not rise, so this cell goes to the front of the line. '
    if (s.r, s.c) == (0, 1): return lead + 'It will be expanded before anything that costs more.'
    old = s._prev.distance[s.r][s.c] if s._prev and s._prev.distance else float('inf')
    if old != float('inf'): return f'This free route gives {s.candidate}, beating the {old} found earlier. The cell joins the front, and its old entry will be ignored.'
    return why1368(s) + ' It joins the front.'
def paid1368(s):
    if (s.row, s.col) == (0, 0): return 'Stepping down from the start goes against its arrow: cost 1. Paid cells wait at the back until the free ones are done.'
    return why1368(s) + ' It waits at the back.'
scene(1368, 'fast', view=view1368f, start='while queue', gap=lambda s: 'Moves off the grid or no cheaper, and queued cells whose moves improve nothing.' if s._gap else '',
      plan=['Take the cheapest cell from the front', 'Free move: add it to the front', 'Paid move: add it to the back', 'Stop when the goal comes out'],
      intro='Every move costs only 0 or 1. A double-ended queue keeps cells in cost order by itself: free moves jump to the front, paid ones line up behind.',
      steps=[step('else:queue.appendleft', plan=1, tone='good', title=lambda s: f'Row {s.r}, column {s.c} is free: {s.candidate}', say=free1368),
             step('if edge_cost:queue.append', where=lambda s: s._branch, plan=2, tone='move', title=lambda s: f'Row {s.r}, column {s.c} costs {s.candidate}', say=paid1368),
             step('if (row,col)==', where=lambda s: s._branch, expand=lambda s: ['stop'], plan=3, tone='good', title=lambda s: f'Goal taken out at cost {s.cost}',
                  say='The goal reached the front of the queue. Everything cheaper was expanded first, so no better route can still turn up.')],
      facts=lambda s: [('directions', 'hidden', 'info'), ('index', 'hidden', 'info')],
      outro=lambda s: f'{s._result} change is enough. Each cell was expanded once at its best cost, with no repeated sweeps.')

# ---------------------------------------------------------------- 1579 Remove Max Number of Edges to Keep Graph Fully Traversable
POS1579 = {1: (.4, 0), 2: (0, .5), 3: (1, .5), 4: (.6, 1)}
WHO1579 = {3: 'both', 1: 'Alice', 2: 'Bob'}
def names1579(s): return [f'{WHO1579[k]} {a}–{b}' for k, a, b in s._args['edges']]
def reach1579(edges):
    seen = [1]
    for u in seen:
        for a, b in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in seen: seen.append(y)
    return seen
def usable1579(s, mask, who):
    return [(a, b) for i, (k, a, b) in enumerate(s._args['edges']) if mask >> i & 1 and k in (who, 3)]
def pair1579(s, mine, marks, groups, label='{} can use', height=126):
    """Alice's graph beside Bob's, nodes coloured by what each one can reach."""
    return [graph(label.format(WHO1579[who]), range(1, 5), mine(who), pos=POS1579, height=height, mark=groups(who), edge_mark=marks(who), side=who == 2) for who in (1, 2)]
def gap1579(s):
    masks = [v['mask'] for v in gapped(s, 'for mask')]
    if not masks: return ''
    tested = [m for m in masks if m.bit_count() < s._prev.best]
    pruned = len(masks) - len(tested)
    notes = []
    if tested: notes.append(f'{plural(len(tested), "other set")} tested, all disconnected for at least one person.')
    if pruned: notes.append(f'{plural(pruned, "set")} skipped because keeping that many edges cannot improve the best.')
    return ' '.join(notes)
def view1579b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    mask = s.mask if live else 0b111111
    if end: mask = next(m for m in range(64) if bin(m).count('1') == 6 - s._result and all(len(reach1579(usable1579(s, m, who))) == 4 for who in (1, 2)))
    cm = {}
    if end: cm = {i: 'good' if mask >> i & 1 else 'dim' for i in range(6)}
    if live:
        cm = {i: ('good' if s._sub == 'best' else 'info') if mask >> i & 1 else 'dim' for i in range(6)}
    def groups(who):
        if not live or who > s.person: return {}
        r = s.seen if who == s.person else range(1, 5)
        return {n: 'good' if len(r) == 4 else 'info' if n in r else 'bad' for n in range(1, 5)}
    mine = lambda who: usable1579(s, mask, who)
    return pair1579(s, mine, lambda who: {}, groups) + [chips('Edges (highlighted = kept in this attempt)', names1579(s), mark=cm)]
def count1579(s): return bin(s.mask).count('1')
def check1579(s):
    who = WHO1579[s.person]
    edges = usable1579(s, s.mask, s.person)
    roads = listed([f'{a}–{b}' for a, b in edges])
    if len(s.seen) < 4:
        lost = listed([n for n in range(1, 5) if n not in s.seen])
        lead = f'Using {roads},' if edges else 'With no usable edges,'
        stop = ' Reject this set before checking Bob.' if s.person == 1 else ' Reject this set even though Alice connects.'
        return f'{lead} {who} cannot reach {lost} from node 1.{stop}'
    if s.person == 1: return f'Alice reaches every node using {roads}. Bob still needs his own reachability check.'
    return f'Bob reaches every node using {roads}. Both pass, so this set is valid.'
def ok1579(s):
    k = count1579(s)
    return f'First set that works: keep {k}, remove {6 - k}. Now only smaller sets matter.'
scene(1579, 'brute', view=view1579b, start='for mask', gap=gap1579,
      routine={'for index,(kind,a,b)': 'collecting the edges of the set, shown in each graph', 'while stack': 'one reachability check from node 1, drawn as the finished flood', 'for neighbor in graph[node]': 'following the retained edges within that flood'},
      plan=['Choose a set of edges to keep', 'Can Alice reach every node?', 'Can Bob reach every node?', 'Keep the smallest set that works'],
      intro='Alice and Bob each use their own edges plus the shared ones. Consider each subset and test it if it keeps fewer edges than the best valid set so far.',
      steps=[step('if len(seen)!=n', where=lambda s: s.mask < 16 or s.mask >= 40, plan=lambda s: s.person,
                  tone=lambda s: 'good' if len(s.seen) == 4 else 'bad', title=lambda s: f'Set {s.mask + 1}: check {WHO1579[s.person]}', say=check1579),
             step('if valid:best=kept', where=lambda s: s._branch, expand=lambda s: ['best'], plan=3, tone='good', title=lambda s: f'{count1579(s)} edges are enough', say=ok1579)],
      facts=lambda s: [('mask', picks(s.mask, none='keeps nobody', word='keeps'), 'alt'), ('kept', s.kept, 'info'), ('person', None if s.person is None else f'{s.person} ({WHO1579[s.person]})', 'info')] + [('graph', 'hidden', 'info'), ('stack', 'hidden', 'info')],
      outro=lambda s: f'At most {s._result} edges can be removed. To be sure, all 64 subsets of the 6 edges had to be considered.')

def root1579(p, x):
    while p[x] != x: x = p[x]
    return x
def view1579f(s):
    end = s._phase == 'end'
    E = s._args['edges']
    used = list(s._prev.kept1579 or []) if s._prev and s._prev.kept1579 else []
    now = None
    if s._phase == 'step':
        now = now1579(s)
        if s._sub != 'skip': used = used + [now]
    elif end: used = list(s._prev.kept1579)
    s._vars['kept1579'] = used
    cm = {i: 'good' for i in used}
    if end: cm.update({i: 'dim' for i in range(6) if i not in used})
    if now is not None: cm[now] = 'bad' if s._sub == 'skip' else 'good'
    mine = lambda who: [(E[i][1], E[i][2]) for i in used if E[i][0] in (who, 3)]
    def marks(who):
        if now is None or E[now][0] not in (who, 3): return {}
        return {(E[now][1], E[now][2]): 'bad' if s._sub == 'skip' else 'good'}
    def drawn(who):
        extra = [(E[now][1], E[now][2])] if now is not None and s._sub == 'skip' and E[now][0] in (who, 3) else []
        return mine(who) + extra
    def groups(who):
        r = [root1579(list(range(5)), n) for n in range(5)]
        p = (s.alice if who == 1 else s.bob) or list(range(5))
        roots = [root1579(p, n) for n in range(5)]
        multi = []
        for n in range(1, 5):
            if roots[1:].count(roots[n]) > 1 and roots[n] not in multi: multi.append(roots[n])
        return {n: ['info', 'alt'][multi.index(roots[n]) % 2] for n in range(1, 5) if roots[n] in multi}
    return pair1579(s, drawn, marks, groups, "{}'s kept edges") + [chips('Edges (green = kept, red = redundant)', names1579(s), mark=cm)]
def now1579(s):
    """Which input edge the loop is on, told apart by the edges already handled."""
    E = s._args['edges']
    done = list(s._prev.done1579 or []) if s._prev and s._prev.done1579 else []
    i = E.index([s.kind, s.a, s.b])
    s._vars['done1579'] = done + [i]
    return i
def skip1579(s):
    who = WHO1579[s.kind]
    if (s.a, s.b) == (1, 3): return f'{who} already gets from 1 to 3 via shared edges. Remove this one.'
    return f'1 and 2 are already joined by the shared edge. A second link between them is pure waste.'
scene(1579, 'fast', view=view1579f, start='for kind', gap=lambda s: 'Edges of the other kind are skipped.' if gapped(s, 'for kind') else '',
      routine={'while node!=parent[node]': 'climbing to the group root inside find'},
      plan=['Shared edges first: they serve both', "Then each person's own edges", 'Keep an edge only if it joins two groups', 'Both must end as one group'],
      intro='Keep an edge only if it connects something not yet connected. A shared edge does that job for two people at once, so shared edges go first.',
      steps=[step('alice_components-=1;bob_components-=1', plan=0, tone='good', title=lambda s: f'Keep shared edge {s.a}–{s.b}',
                  say=lambda s: 'One shared edge merges two groups for Alice and for Bob at the same time. Using private edges here would take two.' if s.a == 1 else 'Another shared edge that helps both. Nodes 1, 2 and 3 are now one group for each of them.'),
             step('used+=1;alice_components-=1', plan=2, tone='good', title=lambda s: f'Keep Alice edge {s.a}–{s.b}', say='Node 4 is still alone for Alice, and this edge brings it in. Her graph is now one group.'),
             step('used+=1;bob_components-=1', plan=2, tone='good', title=lambda s: f'Keep Bob edge {s.a}–{s.b}', say='Bob still cannot reach node 4. His edge 3–4 fixes that, and now both graphs are complete.'),
             step('if kind==1 and union', where=lambda s: s.kind == 1 and not s._branch, expand=lambda s: ['skip'], plan=2, tone='bad', title=lambda s: f'Alice edge {s.a}–{s.b} is redundant', say=skip1579)],
      facts=lambda s: [('bob', None if s.bob is None else count_e(len(s.bob)), 'alt'), ('bob_components', s.bob_components, 'info')] + [('done1579', 'hidden', 'info'), ('kept1579', 'hidden', 'info')],
      outro=lambda s: f'Only 4 of the 6 edges were needed, so {s._result} can be removed. Each edge was looked at once per pass instead of trying 64 subsets.')

# ---------------------------------------------------------------- 1697 Checking Existence of Edge Length Limited Paths
E1697 = [[0, 1, 2], [1, 2, 4], [0, 2, 6], [3, 4, 3], [2, 3, 8]]
Q1697 = [[0, 4, 9], [0, 2, 4], [0, 2, 5], [1, 3, 8]]
example(1697, {'n': 5, 'edgeList': E1697, 'queries': Q1697}, [True, False, True, False])
POS1697 = {0: (0, .9), 1: (.2, 0), 2: (.45, .9), 3: (.72, 0), 4: (1, .9)}
def graph1697(s, mark=None, edge_mark=None):
    return graph('Edges with their lengths', range(5), E1697, pos=POS1697, height=150, mark=mark, edge_mark=edge_mark)
def rows1697(s, ans, now):
    return table('Is there a path using only edges shorter than the limit?', ['from', 'to', 'limit', 'answer'],
                 [[a, b, l, '' if ans.get(i) is None else 'yes' if ans[i] else 'no'] for i, (a, b, l) in enumerate(Q1697)], mark={now: 'active'} if now is not None else {})
def find1697(s): return reach_path(s)
def view1697b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    res = s._result if end else list(s.answer or [])
    ans = dict(enumerate(res))
    mark, em, now = {}, {}, None
    if live:
        now = Q1697.index([s.source, s.target, s.limit])
        em = {(a, b): 'info' if w < s.limit else 'dim' for a, b, w in E1697}
        searched = s._sub is None and s._branch is None and len(s.stack or []) == 1 and len(res) == now
        mark = {s.source: 'active', s.target: 'alt'}
        if not searched:
            mark = {n: 'info' for n in s.seen}; mark[s.source] = 'active'; mark[s.target] = 'good' if s.target in s.seen else 'bad'
            if s._sub == 'pop':
                if s.target not in s.seen: mark[s.target] = 'alt'
                mark[s.source] = 'pink'
                mark[s.node] = 'active'
                for a, b, w in E1697:
                    if w < s.limit and s.node in (a, b): em[a, b] = 'active'
    return [graph1697(s, mark, em), rows1697(s, ans, now)]
def open1697(s):
    a, b, l = s.source, s.target, s.limit
    heavy = [f'{x}–{y}' for x, y, w in E1697 if w >= l]
    if not heavy: return f'Can {a} reach {b} using only edges shorter than {l}? Every edge qualifies.'
    return f'Can {a} reach {b} with every step shorter than {l}? Edges {listed(heavy)} are too long and fade out.' if len(heavy) > 1 else f'Limit {l}: only edge {heavy[0]} is too long for this question.'
def pop1697(s):
    n, l = s.node, s.limit
    near = [y for a, b, w in E1697 for x, y in ((a, b), (b, a)) if x == n and w < l]
    if not near: return f'No edge at node {n} is under {l}.'
    return f'Under {l}, from node {n}: ' + found(near, s.seen)
def end1697(s):
    seen = sorted(s.seen)
    if s.answer[-1]: return f'The search from {s.source} reaches {listed(seen)}, which includes {s.target}.'
    if s.limit == 8: return 'Edge 2–3 has length exactly 8. The rule says strictly shorter, so it cannot be used and 3 stays out of reach.'
    return f'From {s.source} the search only reaches {listed(seen)}. Node {s.target} is not among them.'
scene(1697, 'brute', view=view1697b, start='for source', routine={'for a,b,weight in edgeList': 'builds the neighbour lists from the edges already drawn', 'for neighbor,weight in graph[node]': 'checking the edges of one node; the search step names the usable ones'},
      plan=['Take one question', 'Ignore edges that are too long', 'Search from the start node'],
      intro='Each question has its own length limit. The direct way: for each one, walk the graph using only the short enough edges.',
      steps=[step('stack=[source]', plan=1, tone='info', title=lambda s: f'Question: {s.source} to {s.target}, under {s.limit}', say=open1697),
             step('node=stack.pop()', expand=lambda s: ['pop'], plan=2, tone='move', title=lambda s: f'Search at node {s.node}', say=pop1697),
             step('answer.append', plan=2, tone=lambda s: 'good' if s.answer[-1] else 'bad', title=lambda s: f'{s.source} to {s.target}: ' + ('yes' if s.answer[-1] else 'no'), say=end1697)],
      facts=lambda s: [('answer', None if s.answer is None else count_e(len(s.answer)), 'good'), ('limit', s.limit, 'info')] + [('graph', 'hidden', 'info'), ('stack', 'hidden', 'info')],
      outro='Every question started from nothing, although a larger limit allows everything a smaller one did, and more.')

def view1697f(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    p = s.parent or list(range(5))
    roots = [root1579(p, n) for n in range(5)]
    multi = []
    for r in roots:
        if roots.count(r) > 1 and r not in multi: multi.append(r)
    mark = {n: ['info', 'alt'][multi.index(r) % 2] for n, r in enumerate(roots) if r in multi}
    cur = s.cursor or 0
    joined = None
    em = {}
    if s.edges:
        upto = cur + (1 if live and s._sub is None and s.index is not None and s._branch is not None else 0)
        em = {(a, b): 'info' for a, b, w in s.edges[:cur]}
        if live and s._branch is not None and cur < len(s.edges):
            a, b, w = s.edges[cur]; em[a, b] = 'bad' if not s._branch else 'good'
        elif live and s.a is not None and cur < len(s.edges) and s._sub == 'join':
            a, b, w = s.edges[cur]; em[a, b] = 'good'
    ans = {}
    if end: ans = dict(enumerate(s._result))
    elif s._prev and s._prev.shown1697: ans = dict(s._prev.shown1697)
    now = None
    if live and s._sub == 'answer':
        ans[s.index] = s.answer[s.index]; now = s.index
        mark = {**mark, Q1697[s.index][0]: 'active', Q1697[s.index][1]: 'good' if s.answer[s.index] else 'bad'}
    s._vars['shown1697'] = ans
    return [graph1697(s, mark, em), rows1697(s, ans, now if now is not None else s.index if live else None)]
def join1697(s):
    a, b, w = s.edges[s.cursor]
    if w == 2: return 'The smallest limit is 4, so it goes first. Edge 0–1 is shorter than 4: join its ends. Same colour means connected.'
    if w == 3: return 'Edge 3–4 is also under 4. It forms a second, separate group. Nothing else is short enough yet.'
    if w == 4: return 'The limit rises to 5, so length 4 is now allowed. Everything joined earlier stays; only this edge is new.'
    return 'For limit 9 the edge of length 8 finally counts. It merges the two groups into one.'
def ask1697(s):
    a, b, l = Q1697[s.index]
    if l == 4: return '0 and 2 have different colours, so no path of short edges links them.'
    if l == 5: return 'Now 0 and 2 share a colour: the answer is yes, without any search.'
    if l == 8: return 'Edge 2–3 has length 8, not under 8, so it has not been added. 1 and 3 are in different groups.'
    return '0 and 4 are now in the same group, so a path with every edge under 9 exists.'
scene(1697, 'fast', view=view1697f, start='for index',
      plan=['Sort questions and edges by length', 'Add every edge below the limit', 'Same group? Then a path exists'],
      intro='Answer questions from the smallest limit to the largest. Add newly allowed edges, and follow parent links to compare the group leaders of each pair.',
      routine={'while node!=parent[node]': 'following parent links to compare leaders, then showing the connected groups by colour'},
      steps=[step('parent[v]=u', expand=lambda s: ['join'], plan=1, tone='move', title=lambda s: f'Add edge {s.edges[s.cursor][0]}–{s.edges[s.cursor][1]}', calc=lambda s: f'{s.edges[s.cursor][2]} < {s.limit}', say=join1697),
             step('if u!=v', where=lambda s: not s._branch, plan=1, tone='info', title='This edge changes nothing', calc=lambda s: f'{s.edges[s.cursor][2]} < {s.limit}',
                  say='Edge 0–2 is allowed, but 0 and 2 are already in one group through node 1. The groups stay as they are.'),
             step('answer[index]=find', expand=lambda s: ['answer'], plan=2, tone=lambda s: 'good' if s.answer[s.index] else 'bad', title=lambda s: f'Limit {Q1697[s.index][2]}: ' + ('connected' if s.answer[s.index] else 'not connected'), say=ask1697)],
      facts=lambda s: [('limit', s.limit, 'info'), ('a', s.a, 'info'), ('b', s.b, 'info')] + [('size', 'hidden', 'info'), ('edges', 'hidden', 'info'), ('shown1697', 'hidden', 'info'), ('ordered', 'hidden', 'info'), ('index', 'hidden', 'info'), ('u', 'hidden', 'info'), ('v', 'hidden', 'info')],
      outro='Answers go back into the original question order. Each edge was added once in total, not once per question.')

# ---------------------------------------------------------------- 2050 Parallel Courses III
R2050 = [[3, 1], [4, 1], [1, 2], [4, 5], [5, 2]]
example(2050, {'n': 5, 'relations': R2050, 'time': [4, 2, 3, 1, 3]}, 9)
POS2050 = {3: (0, 0), 4: (0, 1), 1: (.5, 0), 5: (.5, 1), 2: (1, .5)}
def graph2050(s, mark=None, edge_mark=None, sub=None):
    return graph('a → b: finish a before starting b', range(1, 6), R2050, directed=True, pos=POS2050, height=160, mark=mark, edge_mark=edge_mark, sub=sub)
months2050 = lambda s: array('Months each course takes (courses 1 to 5)', s._args['time'], heads=range(1, 6))
def view2050b(s):
    live = s._phase == 'step'; end = s._phase == 'end'
    fin = s.finish or [None] * 5
    sub = {i + 1: f'done at {v}' for i, v in enumerate(fin) if v is not None}
    mark = {i + 1: 'done' for i, v in enumerate(fin) if v is not None}
    em = {}
    if live:
        c = s.course + 1
        mark[c] = 'good' if fin[s.course] is not None else 'bad'
        em = {(a, b): 'active' for a, b in R2050 if b == c}
    if end:
        mark = {2: 'good'}
    return [graph2050(s, mark, em, sub), months2050(s)]
def wait2050(s):
    c = s.course + 1
    need = [p + 1 for p in s.prerequisites[s.course] if s.finish[p] is None]
    if c == 1: return f'Course 1 needs {listed(need)}, which have no finish month yet. Skip it and come back on a later pass.'
    return f'Course 2 is still waiting for {listed(need)}. Skip it too.'
def fin2050(s):
    c = s.course + 1; pre = [p + 1 for p in s.prerequisites[s.course]]; t = s.time[s.course]; v = s.finish[s.course]
    if not pre: return f'Course {c} has no prerequisite, so it starts immediately and ends after {t}.'
    if c == 5: return f'Course 5 waits only for course 4, which ends at {s.finish[3]}. Add its own {t}.'
    if c == 1: return f'Second pass. Courses run in parallel, so course 1 waits for the slower of 3 and 4, then adds its own {t}.'
    return f'Course 2 starts when both 1 and 5 are done. The later one, {max(s.finish[0], s.finish[4])}, decides.'
scene(2050, 'brute', view=view2050b, start='while completed', gap=lambda s: f'Courses {listed([v["course"] + 1 for v in gapped(s, "for course in")])} already have an end month, so this sweep passes them by.' if gapped(s, 'for course in') else '',
      routine={'for a,b in relations:prerequisites': 'lists what each course waits for; the arrows already show it'},
      plan=['Scan all courses', 'All prerequisites finished? Compute its end', 'Repeat until every course has an end'],
      intro='Any number of courses may run at once. A course ends at: the latest end among its prerequisites, plus its own length.',
      steps=[step('if finish[course] is None', where=lambda s: not s._branch and s.finish[s.course] is None, plan=1, tone='bad', title=lambda s: f'Course {s.course + 1} cannot be timed yet', say=wait2050),
             step('completed+=1', plan=1, tone='good', title=lambda s: f'Course {s.course + 1} ends at month {s.finish[s.course]}',
                  calc=lambda s: f'{s.finish[s.course] - s.time[s.course]} + {s.time[s.course]} = {s.finish[s.course]}', say=fin2050)],
      facts=lambda s: [('course', None if s.course is None else f'{s.course} (no. {s.course + 1})', 'info')],
      outro=lambda s: f'The last course ends at month {s._result}. The list had to be scanned again because courses appear before their prerequisites.')

def view2050f(s):
    live = s._phase == 'step' and s._sub is None; end = s._phase == 'end'
    t = s._args['time']
    fin = s.finish or t
    ind = s.indegree
    ready = lambda i: end or (ind is not None and ind[i] == 0)
    sub = {i + 1: (f'done at {v}' if ready(i) else f'≥ {v}') for i, v in enumerate(fin)} if s._phase != 'start' else {}
    mark = {i + 1: 'done' for i in range(5) if ready(i)} if s._phase != 'start' else {}
    em = {}
    if live:
        a, b = s.course + 1, s.neighbor + 1
        mark[a] = 'active'; mark[b] = 'good' if ready(s.neighbor) else 'info'; em = {(a, b): 'active'}
    if s._sub == 'terminal': mark[s.course + 1] = 'active'
    if end or s._sub == 'max': mark = {i + 1: 'good' if v == max(fin) else 'done' for i, v in enumerate(fin)}
    return [graph2050(s, mark, em, sub), months2050(s)]
def push2050(s):
    a, b = s.course + 1, s.neighbor + 1
    if (a, b) == (3, 1): return f'Courses 3 and 4 need nothing, so they start at once. Course 3 ends at 3, which means course 1 cannot end before 3 + 4.'
    if (a, b) == (4, 1): return 'Course 4 ends at 1, allowing 1 + 4 = 5. Course 1 already has to wait until 7, so nothing changes. Now all its inputs are in.'
    if (a, b) == (4, 5): return 'Course 5 has one prerequisite, so its end is settled at once: 1 + 3.'
    if a == 1: return 'Course 1 is final, so pass its end on. Course 2 gets at least 7 + 2, but course 5 has not reported yet.'
    return 'Course 5 would only require 4 + 2 = 6. The longer chain through 1 already demands more.'
scene(2050, 'fast', view=view2050f, start='while queue', routine={'for a,b in relations:graph': 'builds the neighbour lists and input counts from the arrows already drawn'},
      plan=['Start courses that need nothing', 'Pass each end time to later courses', 'Keep the latest; wait for all inputs', 'The largest end time is the answer'],
      intro='Handle a course only after all its prerequisites. Each one hands its end time forward, so every course learns its latest prerequisite.',
      steps=[step('indegree[neighbor]-=1', plan=lambda s: 1 if s.indegree[s.neighbor] else 2, tone='move', title=lambda s: f'Course {s.course + 1} reports to course {s.neighbor + 1}',
                  calc=lambda s: f'{s.finish[s.course]} + {s.time[s.neighbor]} = {s.finish[s.course] + s.time[s.neighbor]}', say=push2050),
             step('course=queue.popleft()', where=lambda s: not s.graph[s.course], expand=lambda s: ['terminal'], plan=2, tone='info',
                  title=lambda s: f'Course {s.course + 1} ends at month {s.finish[s.course]}',
                  say=lambda s: f'All inputs to course {s.course + 1} have arrived, so its end is final. There are no later courses to notify along its arrows.'),
             step('return max(finish)', before=True, expand=lambda s: ['max'], plan=3, tone='good', title='Take the latest end',
                  say='Course 2 ends last. Its chain 3, 1, 2 is the slowest path, and no amount of parallel study can shorten it.')],
      facts=lambda s: [(n, None if s[n] is None else f'{s[n]} (no. {s[n] + 1})', 'info') for n in ('course', 'neighbor')] + [('graph', 'hidden', 'info')],
      outro=lambda s: f'{s._result} months in total. Each arrow was followed exactly once.')

# ---------------------------------------------------------------- 2092 Find All People With Secret
M2092 = [[2, 3, 5], [1, 2, 5], [4, 5, 3], [3, 4, 8]]
example(2092, {'n': 6, 'meetings': M2092, 'firstPerson': 1}, [0, 1, 2, 3, 4])
POS2092 = {0: (0, .1), 1: (.14, .9), 2: (.36, .1), 3: (.56, .9), 4: (.76, .1), 5: (1, .9)}
def view2092(s, extra=None):
    end = s._phase == 'end'; live = s._phase == 'step'
    known = set(s._result) if end else set(s.known or {0, 1})
    t = s.time if live else None
    E = [(0, 1, 0)] + [tuple(m) for m in M2092]
    em = {}
    if live:
        em = {(a, b): 'alt' if w == t else 'dim' for a, b, w in E}
    mark = {n: 'info' for n in known}
    if end: mark = {n: 'good' for n in known}
    if live and extra: mark.update(extra[0]); em.update(extra[1])
    return [graph('Meetings (number = time)', range(6), E, pos=POS2092, height=160, mark=mark, edge_mark=em),
            chips('Know the secret', sorted(known))]
def view2092b(s):
    ex = None
    if s._phase == 'step':
        ex = ({}, {(s.a, s.b): 'good' if s._branch is None or s._branch else 'bad'})
    return view2092(s, ex)
def idle2092(s):
    a, b = s.a, s.b
    if a in s.known and b in s.known: return f'{a} and {b} both know already, so this meeting at time {s.time} changes nothing.' + ('' if s.changed or (a, b) == (2, 3) else ' A whole sweep brought no news, so this time slot is over.')
    if s.time == 3: return f'Time 3 is the earliest. Neither {a} nor {b} knows anything yet, and hearing it later cannot travel back in time.'
    return f'Now time 5. Neither {a} nor {b} knows, so nothing happens here yet. Another meeting at the same moment may change that.'
def tell2092(s):
    a, b = s.a, s.b
    if (a, b) == (1, 2): return 'Person 1 knows, so 2 learns it. The meeting 2–3 was already passed over, so this moment needs another sweep.'
    if (a, b) == (2, 3): return 'Second sweep: 2 knows now, and at the same instant tells 3. That is why one pass over a time is not enough.'
    return '3 learned it at time 5, so at time 8 it reaches 4.'
scene(2092, 'brute', view=view2092b, start='for time',
      plan=['Take meetings in time order', 'Spread across meetings at that time', 'Sweep again until nothing changes'],
      intro='Person 0 tells person 1 at time 0. A secret spreads only forward in time, but meetings held at the same moment can chain together.',
      steps=[step('if (a in known)!=(b in known)', where=lambda s: not s._branch, plan=lambda s: 2 if s.a in s.known else 1, tone=lambda s: 'info' if s.a in s.known else 'bad', title=lambda s: f'Time {s.time}: {s.a} and {s.b} ' + ('both know' if s.a in s.known else 'know nothing'), say=idle2092),
             step('known.update', plan=1, tone='good', title=lambda s: f'Time {s.time}: ' + (f'{s.a} tells {s.b}' if (s.a, s.b) != (3, 4) else '3 tells 4'), say=tell2092)],
      facts=lambda s: [('edges', None if s.edges is None else count_e(len(s.edges)), 'alt')] + [('ordered', 'hidden', 'info'), ('a', 'hidden', 'info'), ('b', 'hidden', 'info')],
      outro='Person 5 only met someone before the secret arrived. Repeating sweeps over one time slot can be slow when the chain is listed backwards.')

def view2092f(s):
    ex = None
    if s._phase == 'step':
        ex = ({p: 'active' for p in s.queue or []}, {})
        if s._sub == 'hop': ex = ({s.person: 'active', s.neighbor: 'good'}, {(s.person, s.neighbor): 'good', (s.neighbor, s.person): 'good'})
    return view2092(s, ex)
def seed2092(s):
    q = list(s.queue)
    if not q: return 'Only the meetings of this moment matter. Nobody in the 4–5 meeting knows, so no search starts and it is forgotten.'
    if s.time == 5: return 'Build a small graph of the time 5 meetings. Start the search from whoever in it already knows: just person 1.'
    return 'At time 8 the only meeting is 3–4, and 3 already knows.'
def hop2092(s):
    a, b = s.person, s.neighbor
    if b == 2: return '1 tells 2. Person 2 joins the queue and will pass it on within the same instant.'
    if b == 3: return '2 tells 3 straight away. The order in which the meetings were listed no longer matters.'
    return '3 passes it to 4, the last person who can ever hear it.'
scene(2092, 'fast', view=view2092f, start='for time', gap=lambda s: 'Someone who already knows is met again and skipped: the search adds only new listeners.' if gapped(s, 'for neighbor in') or gapped(s, 'while queue') else '',
      routine={'for a,b,_ in group': 'draws the meetings of one moment as a small graph'},
      plan=['Group the meetings by time', 'Start from people who already know', 'Breadth-first search inside that group'],
      intro='Each moment is its own little network. Searching outward from the people who already know reaches everyone in one go, with no repeated sweeps.',
      steps=[step('queue=deque(', plan=1, tone='info', title=lambda s: f'Time {s.time}', say=seed2092),
             step('queue.append(neighbor)', expand=lambda s: ['hop'], plan=2, tone='good', title=lambda s: f'{s.person} tells {s.neighbor}', say=hop2092)],
      outro='Persons 0 to 4 know the secret. Person 5 never does: that meeting happened too early. Each meeting was handled once.')
