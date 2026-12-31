"""C. Trees & Graphs, Group D."""
from scene import *

def listed(items):
    items = [fmt(x) for x in items]
    return ', '.join(items[:-1]) + ' and ' + items[-1] if len(items) > 1 else ''.join(items)

def count_d(n):
    return f'{n} ' + ('entry' if n == 1 else 'entries')

def nodes_of(root):
    """Every node under root, in preorder."""
    return [] if root is None else [root] + nodes_of(root.left) + nodes_of(root.right)

def parent_of(root, node):
    """(parent, 'left' | 'right'), or (None, '') for the root."""
    for n in nodes_of(root):
        for side, c in (('left', n.left), ('right', n.right)):
            if c is not None and c.id == node.id: return n, side
    return None, ''

# ---------------------------------------------------------------- 404 Sum of Left Leaves
example(404, {'root': [3, 9, 20, 4, 6, 15, 7]}, 19)
leaf404 = lambda n: n.left is None and n.right is None

def view404b(s):
    root = s._init.root
    cur = s.node if s._phase == 'step' else None
    got = set(s.leaves or [])
    marks = {n: 'good' for n in nodes_of(root) if n.val in got}
    waiting = {n: 'info' for n in s.stack or [] if n not in marks} if s._phase == 'step' else {}
    look = {cur.left: 'alt'} if cur is not None and cur.left is not None and cur.left.val not in got else {}
    return [tree('Tree · green = collected left leaf, blue = waiting', root, ptr=[('here', cur, 'active')] if cur is not None else [],
                 mark={**waiting, **look, **marks, **({cur: 'active'} if cur is not None and cur not in marks else {})}),
            chips('Left leaves collected', s.leaves or [], side=True, empty='none yet')]

def take404(s):
    n, c = s.node, s.node.left
    if c is None:
        _, side = parent_of(s._init.root, n)
        if side == 'right': return f'{fmt(n)} is a leaf, but it hangs on the right. A node only counts when its parent reaches it through the left arrow, so nothing is collected.'
        return f'{fmt(n)} has no left child, so there is nothing to test here. It was already judged by its parent.'
    if leaf404(c): return f'The left child {fmt(c)} has no children of its own. It is a left leaf.'
    return f'The left child {fmt(c)} has children below it, so it is not a leaf. It is kept in the walk, but its value is not collected.'

scene(404, 'brute', view=view404b, start='while stack',
      plan=['Take any node not yet examined', 'Is its left child a leaf? Collect it', 'Add up the collected values'],
      intro='Only a parent knows whether a child hangs on its left. So visit every node, and let each one inspect its own left child.',
      steps=[step('node=stack.pop()', plan=0, tone='info', title=lambda s: f'Examine node {fmt(s.node)}', say=take404),
             step('leaves.append', plan=1, tone='good', title=lambda s: f'Collect {fmt(s.node.left)}',
                  calc=lambda s: ' + '.join(fmt(v) for v in s.leaves) + f' = {sum(s.leaves)}' if len(s.leaves) > 1 else None,
                  say=lambda s: f'{fmt(s.node.left)} is the first value collected. A list is kept so that the values can be added at the end.' if len(s.leaves) == 1 else f'{fmt(s.node.left)} joins {listed(s.leaves[:-1])} in the list.')],
      outro=lambda s: f'The left leaves add up to {s._result}. The list and the hand-made stack are extra bookkeeping: a node can simply report its own sum upward.')

def view404f(s):
    root = s._init.root
    cur = s._call.node if s._phase == 'step' and s._call and s._call.name == 'visit' else None
    back = {c.node.id: c.ret for c in s._calls if c.name == 'visit' and c.done and c.node is not None}
    if cur is not None and s._ret is not None: back[cur.id] = s._ret
    sub = {i: f'gives {fmt(v)}' for i, v in back.items()}
    if cur is not None and s._ret is None:
        for side, c in (('left', cur.left), ('right', cur.right)):
            if c is not None and c.id not in back: sub[c.id] = f'told: {side}'
    marks = {n: ('good' if back[n.id] and leaf404(n) else 'done') for n in nodes_of(root) if n.id in back}
    if cur is not None and s._ret is None: marks[cur] = 'active'
    return [tree('Tree · "gives" = left-leaf total of that subtree', root, ptr=[('here', cur, 'active')] if cur is not None else [], sub=sub, mark=marks)]

def leafsay404(s):
    n = s._call.node
    if s._call.is_left: return f'{fmt(n)} is a leaf and was told it is a left child, so it hands its own value up.'
    return f'{fmt(n)} is a leaf too, but it was told it is a right child. Its value does not count, so it hands up 0.'

def sum404(s):
    n = s._call.node
    a = next(c.ret for c in s._calls if c.parent == s._call.id and c.node == n.left)
    b = next(c.ret for c in s._calls if c.parent == s._call.id and c.node == n.right)
    if n.id == s._init.root.id: return f'The left side holds {a} and the right side holds {b}. The root is nobody\'s child, so only these two totals are added.'
    return f'{fmt(n)} is not a leaf, so its own value is ignored whichever side it is on. It only passes on what its subtrees found.'

scene(404, 'fast', view=view404f, start='return visit(root',
      plan=['Tell each child which side it is on', 'A leaf gives its value only if it is a left child', 'Other nodes add what their children give'],
      intro='Instead of the parent inspecting the child, pass the fact downward: each child is told whether it hangs on the left. Then every subtree can report its own total.',
      steps=[step('return visit(node.left', before=True, plan=0, tone='info', title=lambda s: f'Node {fmt(s._call.node)} asks both children',
                  say=lambda s: 'The root asks its left child with the flag on, and its right child with the flag off.' if s._call.node.id == s._init.root.id else f'{fmt(s._call.node)} has children, so it is not a leaf. It tags them left and right and waits for both totals.'),
             step('return node.val if is_left', plan=1, tone=lambda s: 'good' if s._ret else 'bad',
                  title=lambda s: f'Leaf {fmt(s._call.node)} gives {fmt(s._ret)}', say=leafsay404),
             step('return visit(node.left', plan=2, tone='move', title=lambda s: f'Node {fmt(s._call.node)} gives {s._ret}',
                  calc=lambda s: ' + '.join(fmt(c.ret) for c in s._calls if c.parent == s._call.id and c.name == 'visit') + f' = {s._ret}',
                  say=sum404)],
      outro=lambda s: f'The answer is {s._result}. One walk, no list and no stack to manage: each node needed only its side and its children\'s totals.')

# ---------------------------------------------------------------- 1254 Number of Closed Islands
example(1254, {'grid': [[1, 1, 1, 1, 1], [1, 0, 0, 1, 0], [1, 0, 1, 1, 0], [1, 1, 1, 0, 1], [0, 0, 1, 1, 1]]}, 2)
def edge1254(grid, r, c): return r in (0, len(grid) - 1) or c in (0, len(grid[0]) - 1)

def region1254(grid, r, c):
    seen, todo = set(), [(r, c)]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < len(grid) and 0 <= y < len(grid[0])) or grid[x][y] != 0: continue
        seen.add((x, y)); todo += [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    return seen

def open1254(grid):
    out = set()
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v == 0 and edge1254(grid, r, c): out |= region1254(grid, r, c)
    return out

def cell1254(p): return f'row {p[0]}, column {p[1]}'
LABEL1254 = 'Grid · 0 = land, 1 = water'

def view1254b(s):
    g = s._init.grid
    marks = {(r, c): 'dim' for r, row in enumerate(g) for c, v in enumerate(row) if v == 1}
    live = s._phase == 'step' and s.r is not None
    cur_region = region1254(g, s.row, s.col) if s._phase == 'step' and s.row is not None else set()
    opened = open1254(g)
    for p in s.visited or []:
        marks[p] = 'bad' if p in opened else 'good'
    # The verdict frame is the only one that stays on the same cell as the frame before it.
    verdict = live and s._prev is not None and (s._prev.r, s._prev.c) == (s.r, s.c)
    if not verdict:
        for p in cur_region & set(s.visited or []): marks[p] = 'info'
    cur = (s.r, s.c) if live and (s.r, s.c) in cur_region and not verdict else None
    if cur: marks[cur] = 'active'
    return [grid(LABEL1254, g, mark=marks, ptr=[('here', cur, 'active')] if cur else [])]

def pop1254(s):
    p = (s.r, s.c); g = s._init.grid
    new = [q for q in ((s.r - 1, s.c), (s.r + 1, s.c), (s.r, s.c - 1), (s.r, s.c + 1))
           if 0 <= q[0] < len(g) and 0 <= q[1] < len(g[0]) and g[q[0]][q[1]] == 0 and q not in s.visited]
    more = (f'It has {len(new)} new land ' + ('neighbour' if len(new) == 1 else 'neighbours') + ' to add to this island.') if new else 'No new land touches it.'
    if edge1254(g, *p): return f'This cell is on the outer ring, so water cannot surround the island: it is marked open. {more}'
    if s.closed is False: return f'This cell is inside, but the island already touched the edge, and that cannot be undone. {more}'
    if not new:
        if len(region1254(g, *p)) == 1: return 'This cell is inside the grid and has no land beside it, so it is a whole island on its own.'
        return f'Row {s.r}, column {s.c} is also inside the grid, with no new land beside it. Nothing more to add from here.'
    return f'This cell is inside the grid, so nothing rules the island out yet. {more}'

def verdict1254(s):
    size = len(region1254(s._init.grid, s.row, s.col))
    cells = f'{size} cell' + ('' if size == 1 else 's')
    if s.closed: return ('The only cell of this island stays' if size == 1 else f'All {cells} of this island stay') + ' off the outer ring, so water surrounds it. Count it.'
    return f'The island of {cells} reaches the edge of the grid, so it is not closed and adds nothing.'

def gap1254b(s):
    return 'The row by row scan passed only water or land already explored. No new island starts there.'
def gap1254f(s):
    kinds = {line.split()[0] + ' ' + line.split()[1] for line, _ in s._gap}
    if 'while stack:' in kinds: return 'Each cell still on the stack was checked for new land beside it, and none was found. The scan then moved on.'
    return 'The scan passed cells where no flood starts: water, or land that does not need flooding at this stage.'
scene(1254, 'brute', view=view1254b, start='for row in range', gap=gap1254b,
      routine={'for nr,nc': 'checking the four neighbours of one cell; the visit step says what new land touches it'},
      plan=['Find land not visited yet', 'Walk its whole island', 'Count it only if no cell was on the edge'],
      intro='0 is land and 1 is water. An island is closed when water surrounds it on every side. So explore each island completely, and watch whether any of its cells sits on the edge of the grid.',
      steps=[step('closed=True', plan=0, tone='info', title=lambda s: f'New island at {cell1254((s.row, s.col))}',
                  say=lambda s: 'Scanning row by row finds unvisited land. Assume this island is closed until one of its cells proves otherwise.' if not s.count else f'Land not visited before, so this is another island. {s.count} closed so far.'),
             step('if r in', plan=1, tone=lambda s: 'bad' if edge1254(s._init.grid, s.r, s.c) else 'move',
                  title=lambda s: f'Visit {cell1254((s.r, s.c))}', say=pop1254),
             step('if closed:count+=1', plan=2, tone=lambda s: 'good' if s.closed else 'bad',
                  title=lambda s: 'Closed island: count it' if s.closed else 'Open island: do not count',
                  calc=lambda s: f'closed islands = {s.count}', say=verdict1254)],
      facts=lambda s: [('rows', 'hidden', 'info'), ('cols', 'hidden', 'info'), ('row', 'hidden', 'info'), ('col', 'hidden', 'info'), ('r', 'hidden', 'info'), ('c', 'hidden', 'info')],
      outro=lambda s: f'{s._result} islands are closed. Every island was explored with a flag attached, even the ones touching the edge. Those can be removed first instead.')

def view1254f(s):
    g = s._init.grid; now = s.grid
    opened = open1254(g)
    marks = {}
    for r, row in enumerate(g):
        for c, v in enumerate(row):
            if v == 1: marks[r, c] = 'dim'
            elif now[r][c] == 1: marks[r, c] = 'bad' if (r, c) in opened else 'good'
    inside = s._call is not None and s._call.name == 'fill' and s._phase == 'step'
    cur = None
    if inside:
        cur = (s.nr, s.nc) if s.nr is not None and 0 <= s.nr < len(g) and 0 <= s.nc < len(g[0]) and now[s.nr][s.nc] == 1 and g[s.nr][s.nc] == 0 and s.r is not None else (s._call.row, s._call.col)
        marks[cur] = 'active'
    elif s._phase == 'step' and s.row is not None:
        cur = (s.row, s.col)
    return [grid(LABEL1254, now, mark=marks, ptr=[('here', cur, 'active')] if cur else [])]

def sink1254(s):
    start = (s._call.row, s._call.col)
    if start in open1254(s._init.grid): return f'It touches the island being removed, which reaches the edge, so it can never be closed. Turn it into water.'
    return 'This cell belongs to the island just counted. Turning it into water stops the scan from counting it twice.'

def start1254(s):
    size = len(region1254(s._init.grid, s._call.row, s._call.col))
    if (s._call.row, s._call.col) in open1254(s._init.grid):
        return f'This land sits on the edge, so its whole island ({size} ' + ('cell' if size == 1 else 'cells') + ') is open. Flood it with water and it will never be counted.'
    return f'Every island that reaches the edge is gone, so any land still found must be closed. Count it, then flood its {size} ' + ('cell.' if size == 1 else 'cells.')

scene(1254, 'fast', view=view1254f, start='for row in range', gap=gap1254f,
      routine={'for nr,nc': 'checking the four neighbours of one cell; every newly flooded neighbour gets its own step'},
      plan=['Flood every island that touches the edge', 'Scan again: each island left is closed', 'Count it and flood it'],
      intro='0 is land and 1 is water. An island that reaches the edge can never be closed. Remove all of those first, and every island that survives must be closed, with no flag to keep.',
      steps=[step('grid[row][col]=1', plan=lambda s: 2 if s.count is not None else 0, tone=lambda s: 'good' if s.count is not None else 'bad',
                  title=lambda s: f'Island {s.count}: closed' if s.count is not None else f'Edge land at {cell1254((s.row, s.col))}', say=start1254),
             step('grid[nr][nc]=1', plan=lambda s: 2 if s.count is not None else 0, tone='move',
                  title=lambda s: f'Flood {cell1254((s.nr, s.nc))}', say=sink1254)],
      facts=lambda s: [('r', 'hidden', 'info'), ('c', 'hidden', 'info'), ('nr', 'hidden', 'info'), ('nc', 'hidden', 'info'), ('rows', 'hidden', 'info'), ('cols', 'hidden', 'info')],
      outro=lambda s: f'{s._result} islands were left after clearing the edge, so {s._result} are closed. Each cell was flooded at most once, and no visited set or closed flag was needed.')

# ---------------------------------------------------------------- 222 Count Complete Tree Nodes
example(222, {'root': [1, 2, 3, 4, 5, 6, 7, 8]}, 8)
count222 = lambda n: len(nodes_of(n))

def view222b(s):
    root = s._init.root
    cur = s._call.root if s._phase == 'step' else None
    back = {c.root.id: c.ret for c in s._calls if c.done and c.root is not None}
    if cur is not None and s._ret is not None: back[cur.id] = s._ret
    return [tree('Tree · number under a node = nodes counted there', root, ptr=[('here', cur, 'active')] if cur is not None else [],
                 sub=back, mark={**{i: 'done' for i in back}, **({cur: 'active'} if cur is not None else {})})]

def say222b(s):
    n = s._call.root; kids = [c for c in (n.left, n.right) if c is not None]
    if not kids: return f'{fmt(n)} has nothing below it, so it counts just itself.' + (' Its parent is still waiting.' if n.val != 1 else '')
    if len(kids) == 1: return f'{fmt(n)} has one child, holding {count222(kids[0])}. Add 1 for {fmt(n)} itself.'
    if n.val == 1: return f'The two sides hold {count222(n.left)} and {count222(n.right)}. Every single node had to be entered to learn that.'
    return f'{fmt(n)} heard {count222(n.left)} from the left and {count222(n.right)} from the right, and adds itself.'

scene(222, 'brute', view=view222b, start='if not root',
      plan=['Count the left subtree', 'Count the right subtree', 'Add one for the node itself'],
      intro='The plain way: a tree holds its root, plus everything on the left, plus everything on the right. This works on any tree and ignores that this one is complete.',
      steps=[step('return 1+countNodes', plan=2, tone='move', title=lambda s: f'Node {fmt(s._call.root)} holds {s._ret}',
                  calc=lambda s: f'1 + {count222(s._call.root.left)} + {count222(s._call.root.right)} = {s._ret}', say=say222b)],
      outro=lambda s: f'{s._result} nodes, after visiting all {s._result}. A complete tree has large perfectly full parts whose size could be calculated without visiting them.')

def spine222(n, side):
    out = []
    while n is not None:
        out.append(n); n = getattr(n, side)
    return out

def view222f(s):
    root = s._init.root
    cur = s._call.root if s._phase != 'start' and s._phase != 'end' else None
    calls = [c for c in s._calls if c.root is not None]
    marks, sub = {}, {}
    for c in calls:
        ret = c.ret if c.done else (s._ret if cur is not None and c.id == s._call.id else None)
        if ret is None: continue
        sub[c.root.id] = ret; marks[c.root.id] = 'done'
        if len(spine222(c.root, 'left')) == len(spine222(c.root, 'right')):
            for n in nodes_of(c.root)[1:]: marks[n.id] = 'dim'
            marks[c.root.id] = 'good'
    ptr = []
    if cur is not None and s._ret is None:
        left, right = spine222(cur, 'left'), spine222(cur, 'right')
        for n in left[1:]: marks[n.id] = 'info'
        for n in right[1:]: marks[n.id] = 'alt'
        marks[cur.id] = 'active'
        ptr = [('here', cur, 'active')]
    elif cur is not None:
        ptr = [('here', cur, 'active')]
    return [tree('Tree · blue = left edge, purple = right edge, faded = never entered', root, ptr=ptr, sub=sub, mark=marks)]

def measure222(s):
    l, r = s.left_height, s.right_height
    if s._branch:
        if l == 1: return 'Both edges are just this node, so the subtree is full: a tree of one level.'
        return f'Both edges reach {l} levels. In a complete tree the last level fills from the left, so if the far right is that deep, every level is full.'
    return f'The left edge is {l} levels deep but the right edge only {r}. The last level is partly filled, so split the problem into the two children.'

def full222(s):
    k, n = s.left_height, s._call.root
    hidden = count222(n) - 1
    if not hidden: return f'A full tree with 1 level holds 1 node: {fmt(n)} itself.'
    return f'Each full level holds twice as many nodes as the one above, so {k} levels hold {" + ".join(str(2 ** i) for i in range(k))}. The {hidden} ' + ('node' if hidden == 1 else 'nodes') + f' below {fmt(n)} are counted without being entered.'

scene(222, 'fast', view=view222f, start='if not root',
      gap=lambda s: f'From {fmt(s._call.root)}, one walk followed left children and one right children, a node at a time, counting levels.',
      plan=['Measure the leftmost and rightmost depth', 'Equal: the subtree is full, use the formula', 'Unequal: count the two children and add one'],
      intro='A complete tree fills level by level, left to right. So most of its subtrees are perfectly full, and two edge walks are enough to recognise one.',
      steps=[step('if left_height==right_height', plan=0, tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'At {fmt(s._call.root)}: edge depths {s.left_height} and {s.right_height}', say=measure222),
             step('return (1<<left_height)-1', plan=1, tone='good', title=lambda s: f'Subtree of {fmt(s._call.root)} holds {s._ret}',
                  calc=lambda s: ' + '.join(str(2 ** i) for i in range(s.left_height)) + (f' = {s._ret}' if s.left_height > 1 else ' node'), say=full222),
             step('return 1+countNodes', plan=2, tone='move', title=lambda s: f'Subtree of {fmt(s._call.root)} holds {s._ret}',
                  calc=lambda s: f'1 + {count222(s._call.root.left)} + {count222(s._call.root.right)} = {s._ret}',
                  say=lambda s: 'Add the root to its two sides. Only the nodes on the uneven boundary ever needed splitting.' if s._call.root.val == 1 else f'Both children of {fmt(s._call.root)} are settled, so their totals plus 1 give this subtree.' if s._call.root.left and s._call.root.right else f'{fmt(s._call.root)} has only one child, and it is settled. Its total plus 1 gives this subtree.')],
      facts=lambda s: [('left', 'hidden', 'info'), ('right', 'hidden', 'info')],
      outro=lambda s: f'{s._result} nodes. Only one path of the tree is split, and each split costs two short edge walks, instead of one visit per node.')

# ---------------------------------------------------------------- 501 Find Mode in Binary Search Tree
example(501, {'root': [4, 2, 6, 1, 2, 6, 7]}, [2, 6])

def view501b(s):
    root = s._init.root
    cur = s.node if s._phase == 'step' and s._call and s._call.name == 'visit' else None
    seen = [c.node for c in s._calls if c.name == 'visit' and c.node is not None]
    counts = s.counts or {}
    top = max(counts.values()) if counts else 0
    final = s._phase == 'end' or (s.best is not None)
    marks = {n: 'done' for n in seen}
    if final: marks = {n: ('good' if counts[n.val] == s.best else 'done') for n in nodes_of(root)}
    elif cur is not None: marks[cur] = 'active'
    return [tree('Tree', root, ptr=[('here', cur, 'active')] if cur is not None and not final else [], mark=marks),
            mapping('Count of each value', counts, mark={k: 'good' for k, v in counts.items() if final and v == top} or ({cur.val: 'active'} if cur is not None else {}))]

def tally501(s):
    v = s.node.val; c = s.counts[v]
    if c == 1: return f'First time {v} appears. The walk cannot know whether more copies are still ahead.'
    return f'{v} was counted before, in another part of the walk. The table remembers it, wherever the copy sits.'

scene(501, 'brute', view=view501b, start='visit(root)',
      plan=['Visit every node and tally its value', 'Find the highest count', 'Return every value with that count'],
      intro='A mode is the most frequent value, and there may be several. The direct way is to count every value in a table, then read off the winners.',
      steps=[step('counts[node.val]=', plan=0, tone='info', title=lambda s: f'Count value {fmt(s.node.val)}',
                  calc=lambda s: f'count of {s.node.val} = {s.counts[s.node.val]}', say=tally501),
             step('best=max(counts', plan=1, tone='good', title=lambda s: f'Highest count is {s.best}',
                  say=lambda s: f'{listed([v for v, c in s.counts.items() if c == s.best])} both reach {s.best}, so both are modes.')],
      outro=lambda s: f'The modes are {listed(s._result)}. The table needs a slot for every different value, and it ignores that an inorder walk of a BST already lines equal values up.')

def before501(s):
    """The value read just before the current one, which is what this step compares with."""
    order = inorder_of(s._init.root); k = order.index(s.node)
    return ('previous', order[k - 1].val if k else 'None', 'info')

def inorder_of(n): return [] if n is None else inorder_of(n.left) + [n] + inorder_of(n.right)

def view501f(s):
    root = s._init.root
    order = inorder_of(root)
    cur = s.node if s._phase == 'step' else None
    k = order.index(cur) + 1 if cur is not None else (len(order) if s._phase == 'end' else 0)
    read = [n.val for n in order[:k]]
    hit = {}
    if cur is not None: hit = {i: 'info' for i in range(k - s.run, k)}
    answer = list(s._result) if s._phase == 'end' else (s.answer or [])
    marks = {n: 'done' for n in order[:k]}
    if cur is not None: marks[cur] = 'active'
    if s._phase == 'end': marks = {n: ('good' if n.val in answer else 'done') for n in order}
    return [tree('Tree · walked left, node, right', root, ptr=([('here', cur, 'active')] if cur is not None else []) + ([('previous', order[k - 2], 'info')] if cur is not None and k > 1 else []), mark=marks),
            array('Values in the order read · blue = current run', read, mark=hit, index=False),
            chips('Modes so far', answer, side=True, empty='none yet')]

def run501(s):
    v, run, best = s.node.val, s.run, s.best
    old = (s._prev.best or 0) if s._prev else 0
    if old == 0: return f'The leftmost node is the smallest value. Its run is 1, which is the best so far, so {v} is the only candidate.'
    if run == 1:
        if best == 1: return f'{v} differs from the value before, so a new run starts. It ties the best length of 1: keep it as well.'
        return f'A new value {v}: the previous run is over for good, because sorted order never returns to it. One copy cannot match {best}.'
    if run > old: return f'{v} repeats, so the run grows to {run}. That beats {old}: every earlier candidate drops out.'
    return f'This run of {v} reaches {run}, the same as the best. {v} joins the modes instead of replacing them.'

scene(501, 'fast', view=view501f, start='visit(root)',
      plan=['Walk left, node, right to read values in order', 'Extend the run, or start a new one', 'Longer run replaces the modes; equal run joins'],
      intro='An inorder walk of a BST reads the values in sorted order, so equal values arrive side by side. Then only the current run needs counting.',
      steps=[step('visit(node.right)', before=True, plan=lambda s: 2 if s.run >= s.best else 1, tone=lambda s: 'good' if s.run >= s.best else 'info',
                  title=lambda s: f'Read {fmt(s.node.val)}: run of {s.run}', calc=lambda s: f'run {s.run}, best {s.best}', say=run501)],
      facts=lambda s: [('answer', count_d(len(s.answer or [])), 'good')] + ([before501(s)] if s._phase == 'step' else []),
      outro=lambda s: f'The modes are {listed(s._result)}. No table was needed: one previous value and two counters replaced it.')

# ---------------------------------------------------------------- 530 Minimum Absolute Difference in BST
example(530, {'root': [20, 8, 31, 1, 17, 29]}, 2)

def view530b(s):
    root = s._init.root
    vals = s.values or []
    l, r = s.left, s.right
    paired = l is not None and r is not None and s._phase == 'step'
    marks = {i: 'done' for i in range(l)} if paired else {}
    arcs = []
    if paired:
        marks[r] = 'info'; marks[l] = 'active'
        arcs = [(l, r, 'info', f'gap {abs(vals[l] - vals[r])}')]
    if s._phase == 'end':
        a, b = min(((i, j) for i in range(len(vals)) for j in range(i + 1, len(vals))), key=lambda p: abs(vals[p[0]] - vals[p[1]]))
        marks = {a: 'good', b: 'good'}; arcs = [(a, b, 'good', f'gap {abs(vals[a] - vals[b])}')]
    node = s.node if s._phase == 'step' and not paired else None
    return [tree('Tree', root, ptr=[('here', node, 'active')] if node is not None else [],
                 mark={**{n: 'done' for n in nodes_of(root) if n.val in vals}, **({node: 'active'} if node is not None else {})}),
            array('Collected values, in the order met', vals, ptr=[('first', l if paired else None, 'active'), ('second', r if paired else None, 'info')], mark=marks, arcs=arcs, index=False)]

def diff530(s): return abs(s.values[s.left] - s.values[s.right])
def old530(s):
    old = s._prev.best
    return None if old is None or old == float('inf') else old
def better530(s): return old530(s) is None or diff530(s) < old530(s)
def pair530(s):
    a, b, g, old = s.values[s.left], s.values[s.right], diff530(s), old530(s)
    if old is None: return f'Take {a} and {b} first. They are {g} apart, which is the first record.'
    if g < old: return f'{a} and {b} are only {g} apart, beating {old}. New record.'
    return f'{a} and {b} are {g} apart, which does not beat {old}.'

scene(530, 'brute', view=view530b, start='while stack',
      plan=['Collect every value', 'Compare every pair of values', 'Keep the smallest gap'],
      intro='The smallest difference is between some two nodes, and they need not be parent and child. The safe way: collect all values and try every pair.',
      gap=lambda s: f'{s.values[-1]} is taken as the first value too, but no value comes after it, so there is no new pair.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Collect {fmt(s.node.val)}',
                  say=lambda s: 'Walk the tree in any order and write each value into a list.' if len(s.values) == 1 else f'{s.node.val} goes into the list: {len(s.values)} values so far, in no useful order.'),
             step('best=min', plan=lambda s: 2 if better530(s) else 1, tone=lambda s: 'good' if better530(s) else 'info',
                  title=lambda s: f'{s.values[s.left]} and {s.values[s.right]}: gap {diff530(s)}',
                  calc=lambda s: f'smallest so far = {s.best}', say=pair530)],
      facts=lambda s: [('stack', 'hidden', 'info')] if s.left is not None else [],
      outro=lambda s: f'The smallest difference is {s._result}. All 15 pairs were tried, although in sorted order only neighbouring values could ever be closest.')

def view530f(s):
    root = s._init.root
    order = inorder_of(root)
    cur = s.node if s._phase == 'step' else None
    k = order.index(cur) + 1 if cur is not None else (len(order) if s._phase == 'end' else 0)
    read = [n.val for n in order[:k]]
    marks = {n: 'done' for n in order[:k]}
    cells, arcs = {}, []
    if cur is not None:
        marks[cur] = 'active'; cells[k - 1] = 'active'
        if k > 1:
            marks[order[k - 2]] = 'info'; cells[k - 2] = 'info'
            arcs = [(k - 2, k - 1, 'info', f'gap {read[-1] - read[-2]}')]
    if s._phase == 'end':
        gaps = [b - a for a, b in zip(read, read[1:])]
        i = gaps.index(min(gaps))
        cells = {i: 'good', i + 1: 'good'}; arcs = [(i, i + 1, 'good', f'gap {gaps[i]}')]
        marks[order[i]] = marks[order[i + 1]] = 'good'
    return [tree('Tree · walked left, node, right', root, ptr=([('here', cur, 'active')] if cur is not None else []) + ([('previous', order[k - 2], 'info')] if cur is not None and k > 1 else []), mark=marks),
            array('Values in the order read (sorted)', read, mark=cells, arcs=arcs, index=False)]

def gap530(s):
    read = [n.val for n in inorder_of(s._init.root)]; k = read.index(s.node.val)
    if k == 0: return f'{read[0]} is the smallest value. There is nothing before it yet, so remember it and move on.'
    g = read[k] - read[k - 1]
    old = min([b - a for a, b in zip(read[:k], read[1:k])], default=None)
    pair = f'{read[k - 1]} is the closest value below {read[k]}. '
    if old is None: return pair + f'Their gap of {g} is the first record.'
    if g < old: return pair + f'The gap {g} beats {old}.'
    return pair + f'The gap {g} is no better than {old}. Smaller values lie even farther away.'

scene(530, 'fast', view=view530f, start='visit(root)',
      plan=['Walk left, node, right to get sorted order', 'Compare each value with the one just before', 'Keep the smallest gap'],
      intro='In sorted order the closest partner of a value is its neighbour. An inorder walk of a BST delivers sorted order for free.',
      steps=[step('visit(node.right)', before=True, plan=lambda s: 1 if s.best == float('inf') else 2, tone=lambda s: 'good' if s.best < (s._prev.best if s._prev.best is not None else float('inf')) else 'info',
                  title=lambda s: f'Read {fmt(s.node.val)}', calc=lambda s: None if s.best == float('inf') else f'smallest gap = {s.best}', say=gap530)],
      facts=lambda s: [before501(s)] if s._phase == 'step' else [],
      outro=lambda s: f'The smallest difference is {s._result}. Only 5 neighbouring pairs were checked, and just one previous value was stored.')

# ---------------------------------------------------------------- 700 Search in a BST
example(700, {'root': [8, 4, 12, None, 6, 10, 14, None, None, 9, 11], 'val': 11}, [11])

def view700b(s):
    root = s._init.root
    cur = s.node if s._phase == 'step' else (s._ret if s._phase == 'end' else None)
    waiting = {n.id for n in s.stack or []}
    seen = set()
    todo = [root]
    while todo and s.node is not None:
        n = todo.pop()
        if n is None or n.id in waiting: continue
        seen.add(n.id)
        if n.id != s.node.id: todo += [n.left, n.right]
    marks = {i: 'bad' for i in seen}
    marks.update({i: 'info' for i in waiting})
    if cur is not None: marks[cur.id] = 'good' if cur.val == s._args['val'] else 'active'
    return [tree('Tree · red = checked, blue = still to check', root, ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks),
            stack('To check (next on top)', s.stack or [], show=lambda n: n.val)]

def say700b(s):
    v, t, root = s.node.val, s.val, s._init.root
    if v == t:
        path, n = [], root
        while n is not None and n.val != t:
            path.append(n.val); n = n.left if t < n.val else n.right
        extra, p = [], s._prev
        while p is not None and p.node is not None:
            if p.node.val not in path and p.node.val != t: extra.append(p.node.val)
            p = p._prev
        return f'Found {t}. Checking {listed(extra[::-1])} was avoidable: the ordering of the tree already rules them out.'
    if not s.node.left and not s.node.right: return f'{v} is a leaf and not {t}. Take the next node from the stack.'
    if v == root.val: return f'{v} is not {t}. Ignoring the ordering, {t} could be on either side, so both children go onto the stack next.'
    if v < root.val: return f'{v} is not {t}. It is below {root.val}, so nothing under it can reach {t}, yet its children go onto the stack anyway.'
    return f'{v} is not {t}. Its children go onto the stack next.'

scene(700, 'brute', view=view700b, start='while stack',
      plan=['Take a node and compare its value', 'Not it: put both children on the stack'],
      intro=lambda s: f'Find the node holding {s.val}. Treated as an ordinary tree, the only option is to check nodes one after another.',
      steps=[step('if node.val==val', plan=lambda s: 0 if s.node.val == s.val else 1, tone=lambda s: 'good' if s.node.val == s.val else 'bad',
                  title=lambda s: f'Check {fmt(s.node.val)}: ' + ('found' if s.node.val == s.val else 'not the target'), say=say700b)],
      facts=lambda s: [('val', s._args['val'], 'good')],
      outro=lambda s: 'The node with 11 is returned with its subtree. The whole left half was searched, although every value there is below 8.')

def path700(s):
    out, n = [], s._init.root
    while n is not None:
        out.append(n)
        if s.node is not None and n.id == s.node.id: break
        n = n.left if s._args['val'] < n.val else n.right
    return out

def view700f(s):
    root = s._init.root
    cur = s.node if s._phase == 'step' else (s._ret if s._phase == 'end' else None)
    path = path700(s) if s.node is not None and s._phase != 'start' else []
    marks = {}
    for n in path:
        marks[n.id] = 'done'
        other = n.right if s._args['val'] < n.val else n.left
        if n.val != s._args['val']:
            for x in nodes_of(other): marks[x.id] = 'dim'
    if cur is not None: marks[cur.id] = 'good' if cur.val == s._args['val'] else 'active'
    return [tree('Tree · faded = ruled out without looking', root, ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks)]

def say700f(s):
    v, t = s.node.val, s.val
    if v == t: return f'{t} equals {v}: this node and everything below it is the answer.'
    gone = s.node.left if t > v else s.node.right
    side, keep = ('left', 'right') if t > v else ('right', 'left')
    n = len(nodes_of(gone))
    rel = 'larger' if t > v else 'smaller'
    return f'{t} is {rel} than {v}, and the {side} side holds only {"smaller" if t > v else "larger"} values. ' + (f'{n} nodes are ruled out; go {keep}.' if n > 1 else f'{gone.val} is ruled out; go {keep}.' if n else f'Nothing hangs there; go {keep}.')

scene(700, 'fast', view=view700f, start='while node',
      plan=['Compare the target with this node', 'Smaller: go left. Larger: go right'],
      intro=lambda s: f'A binary search tree keeps smaller values on the left and larger ones on the right. So one comparison with {s.val} discards a whole side.',
      steps=[step('if node.val==val', plan=lambda s: 0 if s.node.val == s.val else 1, tone=lambda s: 'good' if s.node.val == s.val else 'move',
                  title=lambda s: f'At {fmt(s.node.val)}: ' + ('found' if s.node.val == s.val else 'go right' if s.val > s.node.val else 'go left'),
                  calc=lambda s: f'{s.val} {">" if s.val > s.node.val else "<" if s.val < s.node.val else "="} {s.node.val}', say=say700f)],
      facts=lambda s: [('val', s._args['val'], 'good')],
      outro=lambda s: f'Four comparisons, one per level. Each one ruled out a whole side of the tree.')

# ---------------------------------------------------------------- 653 Two Sum IV
example(653, {'root': [5, 3, 6, 2, 4, None, 7], 'k': 10}, True)

def view653b(s):
    root = s._init.root
    vals = s.values or []
    l, r = s.left, s.right
    paired = l is not None and s._phase == 'step'
    marks, arcs = {}, []
    if paired:
        marks = {i: 'done' for i in range(l)}
        marks[l], marks[r] = ('good', 'good') if s._branch else ('active', 'info')
        arcs = [(l, r, 'good' if s._branch else 'bad', f'{vals[l]} + {vals[r]} = {vals[l] + vals[r]}')]
    if s._phase == 'end':
        l, r = next((i, j) for i in range(len(vals)) for j in range(i + 1, len(vals)) if vals[i] + vals[j] == s._args['k'])
        marks = {l: 'good', r: 'good'}; arcs = [(l, r, 'good', f'{vals[l]} + {vals[r]} = {s._args["k"]}')]
    node = s.node if s._phase == 'step' and not paired else None
    return [tree('Tree', root, ptr=[('here', node, 'active')] if node is not None else [], mark={**{n: 'done' for n in nodes_of(root) if n.val in vals}, **({node: 'active'} if node is not None else {})}),
            array('Collected values', vals, ptr=[('first', l if paired else None, 'active'), ('second', r if paired else None, 'info')], mark=marks, arcs=arcs, index=False)]

def pair653(s):
    a, b, k = s.values[s.left], s.values[s.right], s.k
    if s._branch: return f'{a} and {b} are two different nodes adding to {k}. Stop here.'
    over = a + b - k
    text = f'{abs(over)} too ' + ('much.' if over > 0 else 'little.')
    if s.right == len(s.values) - 1: return f'{text} That was the last partner for {a}, so {a} can be in no pair.'
    if s.right == s.left + 1: return f'Hold {a} and try it against each later value. This first sum is {text}'
    return f'{text} Keep {a} and try the next partner.'

scene(653, 'brute', view=view653b, start='while stack',
      plan=['Collect every value', 'Try each pair of different nodes', 'Stop when a pair adds to k'],
      intro=lambda s: f'Do two different nodes add up to {s.k}? The direct way: copy the values out of the tree and test every pair.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Collect {fmt(s.node.val)}',
                  say=lambda s: 'The tree shape is not used at all: each value is just appended to a list.' if len(s.values) == 1 else f'{s.node.val} joins the list, which now holds {len(s.values)} values.'),
             step('if values[left]+values[right]==k', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Try {s.values[s.left]} + {s.values[s.right]}', calc=lambda s: f'{s.values[s.left] + s.values[s.right]} ' + ('=' if s._branch else '≠') + f' {s.k}', say=pair653)],
      facts=lambda s: [('k', s._args['k'], 'good')] + ([('stack', 'hidden', 'info')] if s.left is not None else []),
      outro='Such a pair exists. But each value scanned the rest of the list again to look for its partner.')

def view653f(s):
    root = s._init.root
    cur = s.node if s._phase == 'step' else None
    seen = s.seen or set()
    marks = {n: 'done' for n in nodes_of(root) if n.val in seen}
    waiting = {n.id for n in s.stack or []}
    if s._phase == 'step': marks.update({i: 'info' for i in waiting})
    hit = {}
    if cur is not None:
        marks[cur.id] = 'active'
        if s.complement in seen and s.complement != cur.val or s._ret:
            other = next(n for n in nodes_of(root) if n.val == s.complement)
            marks[cur.id] = marks[other.id] = 'good'; hit = {s.complement: 'good'}
    if s._phase == 'end':
        other = next(n for n in nodes_of(root) if n.val == s.complement)
        marks[other.id] = marks[s.node.id] = 'good'; hit = {s.complement: 'good'}
    shown = sorted(seen)
    return [tree('Tree · blue = waiting', root, ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks),
            chips('Values already seen', shown, mark={i: 'good' for i, v in enumerate(shown) if v in hit}, side=True, empty='none yet')]

def look653(s):
    v, c = s.node.val, s.complement
    if s._branch: return f'{c} was seen earlier, so {c} + {v} = {s.k}. No further nodes are needed.'
    if not s.seen: return f'{v} needs ' + (f'another {c}' if c == v else f'a {c}') + f'. Nothing has been seen yet, so remember {v} for later. A node never pairs with itself.'
    return f'{v} needs {c}, which has not appeared. Remember {v}: a later node may be asking for it.'

scene(653, 'fast', view=view653f, start='while stack',
      plan=['Work out the partner this node needs', 'Already seen it? Answer yes', 'Otherwise remember this value'],
      intro='For each value there is only one partner that would work: k minus the value. A set answers "have I seen it?" at once, with no second scan.',
      steps=[step('if complement in seen', plan=lambda s: 1 if s._branch else 2, tone=lambda s: 'good' if s._branch else 'info',
                  title=lambda s: f'{fmt(s.node.val)} needs {fmt(s.complement)}: ' + ('seen' if s._branch else 'not seen yet'),
                  calc=lambda s: f'{s.k} − {s.node.val} = {s.complement}', say=look653)],
      facts=lambda s: [('k', s._args['k'], 'good')],
      outro='A pair exists, found in one pass with a single lookup per node. The price is a set that can hold every value.')

# ---------------------------------------------------------------- shared: trees drawn while being built
def made(uid, val, left=None, right=None):
    """A drawable tree node that is not (yet) linked inside the running program."""
    return Node(uid, {}, {'val': val, 'left': left, 'right': right})

def built(calls, value, sides):
    """Tree grown from recursion. value(call, k) is the node a call creates (None for none);
    sides names the order in which each call makes its two child calls."""
    nodes, count, made_by = {}, {}, {}
    root = None
    for k, c in enumerate(calls):
        nth = count.get(c.parent, 0); count[c.parent] = nth + 1
        v = value(c, k)
        if v is None: continue
        n = made(('made', c.id), v)
        made_by[c.id] = n
        if c.parent in made_by: object.__getattribute__(made_by[c.parent], '_d')[sides[nth]] = n
        else: root = n
    return root, made_by

# ---------------------------------------------------------------- 617 Merge Two Binary Trees
val617 = lambda n: 0 if n is None else n.val

def key617(a, b): return (a.id if a is not None else None, b.id if b is not None else None)

def overlay617(a, b, text, made_):
    """One drawing of every position used by either tree, so both fit even on a phone."""
    if a is None and b is None: return None
    left = overlay617(a and a.left, b and b.left, text, made_)
    right = overlay617(a and a.right, b and b.right, text, made_)
    made_[key617(a, b)] = n = made(f'pos-{key617(a, b)}', text(a, b), left, right)
    return n

show617 = lambda v: '–' if v is None else str(v)

def view617b(s):
    by = {}
    root = overlay617(s._init.root1, s._init.root2, lambda a, b: show617(a and a.val) + '|' + show617(b and b.val), by)
    built_ = [c for c in s._calls if c.name == 'mergeTrees' and (c.root1 is not None or c.root2 is not None)]
    if s._phase == 'start': built_ = []
    new = {key617(c.root1, c.root2): val617(c.root1) + val617(c.root2) for c in built_}
    cur = by[key617(s._call.root1, s._call.root2)] if s._phase == 'step' else None
    marks = {by[k].id: 'done' for k in new}
    if s._phase == 'end': marks = {by[k].id: 'good' for k in new}
    if cur is not None: marks[cur.id] = 'active'
    return [tree('Each circle: tree 1 | tree 2 · under it: new node', root, ptr=[('root1 | root2', cur, 'active')] if cur is not None else [],
                 sub={by[k].id: v for k, v in new.items()}, mark=marks)]

def say617b(s):
    a, b = s._call.root1, s._call.root2
    if a is not None and b is not None: return f'Both trees have a node in this position, so the new node holds the sum of {a.val} and {b.val}.'
    which, n, other = (1, a, 2) if a is not None else (2, b, 1)
    return f'Only tree {which} has a node here; tree {other} counts as 0. A new node holding {n.val} is still built, copying what already exists.'

scene(617, 'brute', view=view617b, start='if not root1',
      plan=['Visit the same position in both trees', 'Make a new node with the sum', 'Repeat for left and right'],
      intro='Walk both trees in step, position by position. The safe way builds a completely new node wherever either tree has one.',
      steps=[step('result=TreeNode', plan=1, tone=lambda s: 'good' if s._call.root1 is not None and s._call.root2 is not None else 'info',
                  title=lambda s: f'New node {val617(s._call.root1) + val617(s._call.root2)}',
                  calc=lambda s: f'{val617(s._call.root1)} + {val617(s._call.root2)} = {val617(s._call.root1) + val617(s._call.root2)}', say=say617b)],
      outro='The merged tree is complete and both inputs are untouched. But whole branches that exist in only one tree were copied node by node.')

def live617(s): return s._nodes[s._init.root1.id]
def graft617(s):
    """The child call that just returned, when it handed back a tree 2 subtree."""
    kids = [c for c in s._calls if c.parent == s._call.id]
    c = kids[-1] if kids else None
    return c.root2 if c is not None and c.root1 is None and c.root2 is not None else None

def view617f(s):
    now = {n.id: n.val for n in nodes_of(live617(s))}
    second = {n.id for n in nodes_of(s._init.root2)}
    calls = [c for c in s._calls if c.name == 'mergeTrees'] if s._phase != 'start' else []
    summed = {key617(c.root1, c.root2) for c in calls if c.root1 is not None and c.root2 is not None}
    linked_ = {n.id for n in nodes_of(live617(s))} & second
    by = {}
    def text(a, b):
        first = now.get(a.id) if a is not None else (b.val if b.id in linked_ else None)
        return show617(first) + '|' + show617(b and b.val)
    root = overlay617(s._init.root1, s._init.root2, text, by)
    marks = {by[k].id: 'good' for k in summed}
    marks.update({n.id: 'info' for k, n in by.items() if k[0] is None and k[1] in linked_})
    cur, ptr = None, []
    if s._phase == 'step':
        g = graft617(s)
        cur = by[(None, g.id)] if g is not None and s.root1 is not None else by[key617(s._call.root1, s._call.root2)]
        here = by[key617(s._call.root1, s._call.root2)]
        ptr = [('root1 | root2', here, 'active')] + ([('borrowed', cur, 'info')] if cur is not here else [])
    return [tree('Each circle: tree 1 (edited) | tree 2 · blue = borrowed', root, ptr=ptr, mark=marks)]

def add617(s):
    a, b = s._call.root1, s._call.root2
    if a.id == s._init.root1.id: return f'Both roots exist. Add {b.val} from tree 2 into the node of tree 1, then handle the two children.'
    return f'Both trees have a node here. Tree 1 keeps its node: its {a.val} becomes {a.val + b.val}.'

def keep617(s):
    a = s._call.root1
    n = len(nodes_of(a))
    return f'Tree 2 has nothing in this position. The {a.val} of tree 1 is already correct' + (', along with everything below it.' if n > 1 else ', so it stays as it is.')

def hang617(s):
    g = graft617(s); n = len(nodes_of(g))
    return f'Tree 1 had no child in this position. Hook on node {g.val} from tree 2 with one link' + (f', and its {n - 1} descendants come with it.' if n > 1 else ': nothing to copy.')

scene(617, 'fast', view=view617f, start='if not root1',
      plan=['Both nodes exist: add into tree 1', 'One side missing: take the other whole subtree', 'Link the result back into tree 1'],
      intro='Tree 1 can become the answer. Only positions present in both trees need work; anywhere else the existing subtree can be reused as it is.',
      steps=[step('root1.val+=root2.val', plan=0, tone='good', title=lambda s: f'Add into tree 1: now {s.root1.val}',
                  calc=lambda s: f'{s.root1.val - s.root2.val} + {s.root2.val} = {s.root1.val}', say=add617),
             step('if not root2:return root1', plan=1, tone='info', where=lambda s: s._branch and s.root1 is not None,
                  title=lambda s: f'Only tree 1: keep node {s.root1.val}', say=keep617),
             step('root1.left=mergeTrees', plan=2, tone='move', where=lambda s: graft617(s) is not None,
                  title=lambda s: f'Borrow node {graft617(s).val} as a left child', say=hang617),
             step('root1.right=mergeTrees', plan=2, tone='move', where=lambda s: graft617(s) is not None,
                  title=lambda s: f'Borrow node {graft617(s).val} as a right child', say=hang617)],
      outro='Tree 1 now is the merged tree. Work was done only where the trees overlap, plus one link for each borrowed subtree, and no node was created.')

# ---------------------------------------------------------------- 106 Construct Binary Tree
example(106, {'inorder': [4, 9, 3, 15, 20, 7], 'postorder': [4, 9, 15, 7, 20, 3]}, [3, 9, 20, 4, None, 15, 7])

def view106b(s):
    ino, post = s._args['inorder'], s._args['postorder']
    root, by = built([c for c in s._calls if c.name == 'buildTree'], lambda c, k: c.postorder[-1] if c.inorder else None, ('left', 'right'))
    a, b, cur = {}, {}, None
    if s._phase == 'step':
        cur = by.get(s._call.id)
        lo = ino.index(s.inorder[0]); hi = lo + len(s.inorder) - 1; m = ino.index(s.value)
        a = {**span(lo, m - 1, 'info'), m: 'active', **span(m + 1, hi, 'alt')}
        p = post.index(s.value); start = p - len(s.inorder) + 1
        b = {**span(start, start + s.split - 1, 'info'), **span(start + s.split, p - 1, 'alt'), p: 'active'}
    if s._phase == 'end': root = s._ret
    if s._phase == 'start': root = None
    return [tree('Tree being rebuilt', root, ptr=[('root', cur, 'active')] if cur is not None else []),
            array('Inorder · blue = left part, purple = right part', ino, mark=a, index=False, small=True),
            array('Postorder · the last value of a part is its root', post, mark=b, index=False, small=True)]

def say106b(s):
    l, r = s.inorder[:s.split], s.inorder[s.split + 1:]
    v = s.value
    if not l and not r: return f'Only {v} is in this part, so it is a leaf.'
    if not r: return f'{v} ends this part of the postorder, so it is its root. Everything left of {v} in inorder, here {listed(l)}, goes on the left.'
    if not l: return f'{v} is the root of this part. Nothing sits left of it in inorder, so all the rest goes on the right.'
    return f'{v} is last in postorder, so it is the root. In inorder, {listed(l)} {"sits" if len(l) == 1 else "sit"} to its left and {listed(r)} to its right.'

scene(106, 'brute', view=view106b, start='if not inorder',
      plan=['The last postorder value is the root', 'Find it in inorder to split left from right', 'Copy each side and repeat'],
      intro='Postorder ends with the root. Inorder places the root between its left and right subtrees. Together they pin down the tree, one root at a time.',
      steps=[step('split=inorder.index', plan=1, tone='move', title=lambda s: f'Root {s.value}: split the inorder part', say=say106b,
                  calc=lambda s: f'{len(s.inorder[:s.split])} on the left, {len(s.inorder) - s.split - 1} on the right')],
      facts=lambda s: ([('split', f'{s.split} in this part', 'info')] if s._phase == 'step' else []) + [(n, count_d(len((s._call.args if s._phase == 'step' else s._args)[n])), 'alt') for n in ('inorder', 'postorder')],
      outro='The tree is rebuilt. Each step searched the inorder part for the root and copied both lists into smaller ones, work that adds up on tall trees.')

def view106f(s):
    ino, post = s._args['inorder'], s._args['postorder']
    n = len(post)
    calls = [c for c in s._calls if c.name == 'build']
    order = [c for c in calls if c.left <= c.right]
    val = {c.id: post[n - 1 - k] for k, c in enumerate(order)}
    root, by = built(calls, lambda c, k: val.get(c.id), ('right', 'left'))
    a, b, cur = {}, {}, None
    used = len(order) if s._phase != 'start' else 0
    if s._phase == 'step':
        cur = by.get(s._call.id)
        lo, hi, m = s._call.left, s._call.right, s.split
        a = {**span(lo, m - 1, 'info'), m: 'active', **span(m + 1, hi, 'alt')}
    b = {i: 'done' for i in range(n - used, n)}
    if s._phase == 'step': b[n - used] = 'active'
    if s._phase == 'end': root = s._ret
    return [tree('Tree being rebuilt', root, ptr=[('root', cur, 'active')] if cur is not None else []),
            array('Inorder · numbers are the mapped positions, band = left to right', ino, mark=a, index=True, small=True, window=(s._call.left, s._call.right, 'info') if s._phase == 'step' else None),
            array('Postorder · taken from the back, blue = cursor', post, mark={**b, **({s.cursor: 'info'} if s._phase == 'step' and s.cursor >= 0 else {})}, index=False, small=True)]

def say106f(s):
    v, lo, hi, m = s.value, s._call.left, s._call.right, s.split
    if lo == hi: return f'The range holds just position {m}, so {v} is a leaf.'
    if s._call.id == 1: return f'{v} is last, so it is the root. The right side comes just before it: build it first.'
    if m == hi: return f'{v} is next from the back. It ends its range, so it only has a left side.'
    if m == lo: return f'Reading backwards, {v} comes next. It starts its range, so it has no left child.'
    return f'{v} is next from the back, with {m - lo} on the left and {hi - m} on the right.'

scene(106, 'fast', view=view106f, start='cursor=',
      plan=['Note each value\'s inorder position', 'Take the next root from the back', 'Build the right range, then the left'],
      intro='Reading postorder backwards gives the root, the right subtree, then the left. So one cursor supplies the roots, and two numbers describe each part.',
      steps=[step('split=positions', plan=1, tone='move', title=lambda s: f'Next root: {s.value}', say=say106f,
                  calc=lambda s: f'range {s._call.left} to {s._call.right}, split at {s.split}')],
      facts=lambda s: [('cursor', f'{s.cursor} (value {s._args["postorder"][s.cursor]})' if s.cursor >= 0 else '−1 (none left)', 'info')] if s._phase == 'step' else [],
      outro='Every node took one lookup and no list was copied. The map replaces the repeated searching, and the cursor replaces slicing the postorder.')

# ---------------------------------------------------------------- 449 Serialize and Deserialize BST
example(449, {'root': [8, 4, 12, 2, 6, None, 14]}, [8, 4, 12, 2, 6, None, 14])

def view449b(s):
    calls = [c for c in s._calls if c.name == 'decode']
    text = s.tokens or []
    if not calls and s._phase != 'end':
        cur = s.node if s._phase == 'step' else None
        return [tree('Tree: written out, then rebuilt', s._init.root, ptr=[('writing', cur, 'active')] if cur is not None else []),
                array('Text written · # marks an empty child', text, index=False, mark={len(text) - 1: 'active'} if cur is not None else {})]
    root, by = built(calls, lambda c, k: None if text[k] == '#' else int(text[k]), ('left', 'right'))
    k = len(calls) - 1
    mark = {i: 'done' for i in range(k)}
    cur = None
    if s._phase == 'step':
        mark[k] = 'active'
        cur = by.get(s._call.id) or by.get(s._call.parent)
    if s._phase == 'end': root, mark = s._ret, {i: 'done' for i in range(len(text))}
    return [tree('Tree: written out, then rebuilt', root, ptr=[('node' if s._call.id in by else 'parent', cur, 'active')] if cur is not None else []),
            array('Text written · # marks an empty child', text, index=False, mark=mark)]

def empty449(s):
    calls = [c for c in s._calls if c.name == 'decode']
    by = {c.id: c for c in calls}
    p = by[s._call.parent]
    mine = [c.id for c in calls if c.parent == p.id]
    side = ('left', 'right')[mine.index(s._call.id)]
    text = s.tokens
    return side, text[calls.index(p)]

def none449(s):
    side, parent = empty449(s)
    if s.tokens[:len([c for c in s._calls if c.name == 'decode'])].count('#') == 1:
        return f'The mark closes this branch. Without it, the reader could not tell whether the next value belongs under {parent} or somewhere else.'
    calls = [c for c in s._calls if c.name == 'decode']
    here = calls.index(next(c for c in calls if c.id == s._call.parent))
    if side == 'right' and s.tokens[here + 1] == '#': return f'Both slots of {parent} are empty, so {parent} is a leaf and the reader climbs back up.'
    if side == 'right': return f'The left side of {parent} is done, and this mark says nothing hangs on the right.'
    return f'Nothing hangs left of {parent}, so the next item starts its right side.'

def slot449(s):
    """(side, parent value) filled by the current decode call."""
    mine = [c.id for c in s._calls if c.name == 'decode' and c.parent == s._call.parent]
    parent = [c for c in s._calls if c.name == 'decode']
    return ('left', 'right')[mine.index(s._call.id)], next(c for c in parent if c.id == s._call.parent)

def fill449(s):
    if len([c for c in s._calls if c.name == 'decode']) == 1:
        return f'The first item is the root {s.token}. Its left side is read next, then its right side.'
    side, p = slot449(s)
    calls = [c for c in s._calls if c.name == 'decode']
    return f'The reader is filling the {side} side of {s.tokens[calls.index(p)]}, so {s.token} goes exactly there.'

def fits449(s):
    lo, hi, v = s._call.lower, s._call.upper, s.value
    if lo == -float('inf') and hi == float('inf'):
        return f'Any value can be the root. Its left slot will allow less than {v}, and its right slot more than {v}.'
    side, p = slot449(s)
    return f'{v} fits the {side} slot of {hi if side == "left" else lo}. Next, its left slot allows {bound449(lo)} to {v}, and its right slot {v} to {bound449(hi)}.'

def write449b(s):
    n = s.node
    if n.id == s._init.root.id: return 'Write the root first, then everything on its left, then everything on its right.'
    p, side = parent_of(s._init.root, n)
    leaf = n.left is None and n.right is None
    note = (' It is a leaf, so two # marks will follow it.' if 'tokens' in s._vars else ' It is a leaf, and nothing in the text says so.') if leaf else ''
    return f'{n.val} is the {side} child of {p.val}, written after {p.val}' + (' and its whole left side.' if side == 'right' and p.left is not None else '.') + note

scene(449, 'brute', view=view449b, start='encode(root)',
      plan=['Write each node before its children', 'Write # for every missing child', 'Read the text back in the same order'],
      intro='To store a tree as text, the shape must survive. One way that works for any binary tree: write values top down, and mark every empty child.',
      steps=[step('tokens.append(str', plan=0, tone='info', title=lambda s: f'Write {s.node.val}', say=write449b),
             step('if token=="#":return', plan=2, tone='bad', where=lambda s: s._branch,
                  title=lambda s: f'# read: {empty449(s)[1]} has no {empty449(s)[0]} child',
                  say=lambda s: none449(s)),
             step('node=TreeNode(int', plan=2, tone='good', title=lambda s: f'{s.token} read: make a node',
                  say=lambda s: fill449(s))],
      outro=lambda s: 'The same tree comes back. But more than half of the text is markers for empty children, and a search tree does not need them.')

def view449f(s):
    calls = [c for c in s._calls if c.name == 'decode']
    values = s.values or []
    if not calls and s._phase != 'end':
        cur = s.node if s._phase == 'step' else None
        return [tree('Tree: written out, then rebuilt', s._init.root, ptr=[('writing', cur, 'active')] if cur is not None else []),
                array('Values written, parents before children', values, index=False, mark={len(values) - 1: 'active'} if cur is not None else {})]
    taken = {}
    nxt = 0
    for c in calls:
        if nxt < len(values) and c.lower < values[nxt] < c.upper and (c.id != s._call.id or s.value is not None or s._ret is not None):
            taken[c.id] = values[nxt]; nxt += 1
    root, by = built(calls, lambda c, k: taken.get(c.id), ('left', 'right'))
    mark = {i: 'done' for i in range(nxt)}
    cur = None
    if s._phase == 'step':
        if s._call.id in taken: mark[nxt - 1] = 'good'; cur = by[s._call.id]
        else:
            cur = by.get(s._call.parent)
            if nxt < len(values): mark[nxt] = 'bad'
    if s._phase == 'end': root, mark = s._ret, {i: 'done' for i in range(len(values))}
    return [tree('Tree: written out, then rebuilt', root, ptr=[('node' if s._call.id in taken else 'parent', cur, 'active')] if cur is not None else []),
            array('Values written, parents before children', values, index=False, mark=mark, ends=True, ptr=[('next', nxt, 'info')] if s._phase == 'step' else [])]

def bound449(v):
    return '−∞' if v == -float('inf') else '∞' if v == float('inf') else str(v)

def reject449(s):
    lo, hi = s._call.lower, s._call.upper
    if s.cursor == len(s.values): return f'All values are used, so the slot between {bound449(lo)} and {bound449(hi)} is empty.'
    v = s.values[s.cursor]
    if v >= hi: return f'This slot only allows values below {hi}. {v} is too big, so the slot is empty and {v} waits for a slot further up.'
    return f'This slot only allows values above {lo}. {v} is too small, so the slot is empty and {v} waits.'


scene(449, 'fast', view=view449f, start='encode(root)',
      plan=['Write only the values, parents first', 'Give each slot the range of values it may hold', 'Take the next value only if it fits'],
      intro='A search tree already says where a value belongs: smaller left, larger right. So the values alone, parents first, are enough, with no markers.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Write {s.node.val}', say=lambda s: write449b(s)),
             step('if cursor==len', plan=2, tone='bad', where=lambda s: s._branch,
                  title=lambda s: f'Empty slot: {bound449(s._call.lower)} to {bound449(s._call.upper)}', say=reject449),
             step('node=TreeNode(value)', plan=1, tone='good', title=lambda s: f'{s.value} fits: make a node',
                  calc=lambda s: f'{bound449(s._call.lower)} < {s.value} < {bound449(s._call.upper)}',
                  say=fits449)],
      outro=lambda s: f'The same tree comes back from just {len(s.values)} numbers. The ranges rebuild the shape that the markers had to spell out.')

# ---------------------------------------------------------------- 515 Largest Value in Each Tree Row
def view515b(s):
    root = s._init.root
    cur = s.node if s._phase == 'step' and s.node is not None else None
    answer = s.answer or []
    q = list(s.queue or [])
    values = list(s.values or [])
    marks = {n: 'info' for n in q}
    if cur is not None: marks[cur] = 'active'
    return [tree('Tree · blue = waiting in the queue', root, ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks),
            queue('Queue', q, show=lambda n: n.val),
            chips('Values of this row (at Done: largest of each row)', s._result if s._phase == 'end' else values if s._phase == 'step' else [], mark={i: 'good' for i in range(len(answer))} if s._phase == 'end' else {}, side=True)]

def take515(s):
    v = s.values
    kids = [c.val for c in (s.node.left, s.node.right) if c is not None]
    tail = f' Its {"child" if len(kids) == 1 else "children"} {listed(kids)} will join behind.' if kids else ' It has no children.'
    if len(v) == 1: return f'{v[0]} opens a new row.' + tail
    return f'{v[-1]} is in the same row as {listed(v[:-1])}.' + tail

scene(515, 'brute', view=view515b, start='while queue',
      plan=['Take one whole row from the queue', 'Collect the values of that row', 'Record the largest of them'],
      intro='A queue visits the tree row by row. Gather each row into its own list, then ask that list for its largest value.',
      steps=[step('values.append', plan=1, tone='info', title=lambda s: f'Take {s.node.val} from the queue', say=take515),
             step('answer.append(max', plan=2, tone='good', title=lambda s: f'Row {len(s.answer) - 1}: largest is {s.answer[-1]}',
                  calc=lambda s: f'largest of {listed(s.values)} is {s.answer[-1]}',
                  say=lambda s: 'The first row holds only the root.' if len(s.answer) == 1 else f'The row is complete, so its {len(s.values)} values can be compared. The queue now holds only the next row.' if s.queue else 'That was the last row: nothing is left in the queue.')],
      facts=lambda s: [('answer', count_d(len(s.answer or [])), 'good')],
      outro=lambda s: f'The answer is {fmt(s._result)}. Each row was stored in full and scanned again, although one running largest per row is all that is needed.')

def view515f(s):
    root = s._init.root
    cur = s._call.node if s._phase == 'step' else None
    answer = s.answer or []
    seen = [c.node for c in s._calls if c.name == 'visit' and c.node is not None]
    marks = {n: 'done' for n in seen}
    if cur is not None: marks[cur] = 'active'
    return [tree('Tree', root, ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks),
            array('Largest seen in each row', answer, index=True, mark={s.depth: 'good'} if s._phase == 'step' else {})]

def new515(s):
    if s.depth == 0: return f'No row has a value yet. The root {s.node.val} is the largest of row 0 so far.'
    return f'First visit to row {s.depth}: {s.node.val} is its largest until something bigger turns up.'

def cmp515(s):
    old = s._prev.answer[s.depth]
    v = s.node.val
    if v > old: return f'{v} beats {old}, the best of row {s.depth} so far, so it takes the place.'
    return f'{v} does not beat {old}, already held for row {s.depth}. Nothing changes.'

scene(515, 'fast', view=view515f, start='visit(root,0)',
      plan=['Walk the tree, carrying the row number', 'New row: record the value', 'Known row: keep the larger value'],
      intro='The walk order does not matter if each node knows its row. Keep one slot per row and update it as nodes are met.',
      steps=[step('answer.append', plan=1, tone='good', title=lambda s: f'{s.node.val} starts row {s.depth}', say=new515),
             step('answer[depth]=max', plan=2, tone=lambda s: 'good' if s.node.val > s._prev.answer[s.depth] else 'info',
                  title=lambda s: f'{s.node.val} arrives in row {s.depth}', calc=lambda s: f'max({s._prev.answer[s.depth]}, {s.node.val}) = {s.answer[s.depth]}', say=cmp515)],
      facts=lambda s: [('answer', count_d(len(s.answer or [])), 'good')],
      outro=lambda s: f'The answer is {fmt(s._result)}. One number per row was kept, with no row lists and no second scan.')

# ---------------------------------------------------------------- 538 Convert BST to Greater Tree
live538 = lambda s: s._nodes[s._init.root.id]

def view538b(s):
    values = s.values or [s._nodes[n.id].val for n in s.nodes or []]
    cur = s.node if s._phase == 'step' and s.index is not None else None
    saving = s.node if s._phase == 'step' and s.index is None else None
    done = {n.id for n in (s.nodes or [])[:(s.index + 1 if s.index is not None else 0)]}
    marks = {i: 'done' for i in done}
    cells = {}
    if saving is not None: marks[saving.id] = 'active'
    if cur is not None:
        marks[cur.id] = 'active'
        cells = {i: ('active' if i == s.index else 'info') for i, v in enumerate(values) if v >= values[s.index]}
    return [tree('Tree, rewritten node by node', live538(s), ptr=[('here', cur or saving, 'active')] if cur is not None or saving is not None else [], mark=marks),
            array('Original values, saved in a list', values, mark=cells, index=False)]

def sum538(s):
    v = s.values[s.index]
    big = [x for x in s.values if x > v]
    if not big: return f'Nothing is larger than {v}, so it stays {v}. The whole list was still scanned to find that out.'
    return f'Scan all {len(s.values)} saved values. {len(big)} of them ' + ('is' if len(big) == 1 else 'are') + f' larger than {v}, and {v} itself is added too.'

scene(538, 'brute', view=view538b, start='while stack',
      plan=['Save every node and its original value', 'For each node, add all values at least as big', 'Write that sum into the node'],
      intro='Each node must become the sum of all original values that are greater than or equal to its own. Save the originals first, then total them per node.',
      steps=[step('nodes.append(node)', plan=0, tone='info', title=lambda s: f'Save node {s.node.val}',
                  say=lambda s: 'Keep every node and its value as it was, because the tree is about to be overwritten.' if len(s.nodes) == 1 else f'{s.node.val} is saved too: {len(s.nodes)} nodes are in the list.'),
             step('node.val=sum', plan=2, tone='move', title=lambda s: f'{s.values[s.index]} becomes {s.node.val}',
                  calc=lambda s: ' + '.join(str(x) for x in sorted((x for x in s.values if x >= s.values[s.index]), reverse=True)) + (f' = {s.node.val}' if s.node.val != s.values[s.index] else ''), say=sum538)],
      facts=lambda s: [('root', 'hidden', 'info')] + ([('index', f'{s.index} (value {s.values[s.index]})', 'info')] if s._phase == 'step' and s.index is not None else []),
      outro='Every node is correct, but each one re-added largely the same big values. A search tree can hand them over in order, largest first.')

def view538f(s):
    order = inorder_of(s._init.root)[::-1]
    cur = s.node if s._phase == 'step' else None
    k = [n.id for n in order].index(cur.id) + 1 if cur is not None else (len(order) if s._phase == 'end' else 0)
    marks = {n.id: 'done' for n in order[:k]}
    if cur is not None: marks[cur.id] = 'active'
    return [tree('Tree, walked right, node, left', live538(s), ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks),
            array('Original values met, largest first', [n.val for n in order[:k]], mark={k - 1: 'active'} if cur is not None else {}, index=False)]

def run538(s):
    order = [n.val for n in inorder_of(s._init.root)][::-1]
    old = (s._prev.total or 0)
    v = s.total - old
    k = order.index(v)
    if k == 0: return f'The rightmost node holds the largest value, {v}. Nothing is bigger, so the running total starts with it.'
    if k == len(order) - 1: return f'{v} is the smallest, so the total now covers every node in the tree.'
    return f'Everything larger than {v} has already been added: that is the {old} carried so far. Add {v} and write the result here.'

scene(538, 'fast', view=view538f, start='visit(root)',
      plan=['Visit the right side first: larger values', 'Add this value to the running total', 'Write the total, then go left'],
      intro='A walk in the order right, node, left reads a search tree from largest to smallest. So one running total always holds everything bigger.',
      steps=[step('node.val=total', plan=1, tone='move', title=lambda s: f'{s.total - (s._prev.total or 0)} becomes {s.total}',
                  calc=lambda s: f'{s._prev.total or 0} + {s.total - (s._prev.total or 0)} = {s.total}', say=run538)],
      facts=lambda s: [('root', 'hidden', 'info')],
      outro='Each node was visited once and added once. The sorted order of a search tree replaced all the repeated summing.')

# ---------------------------------------------------------------- 117 Next Right Pointers II
example(117, {'root': [1, 2, 3, 4, 5, None, 6, 7, None, None, None, None, 8]}, [1, '#', 2, 3, '#', 4, 5, 6, '#', 7, 8, '#'])
live117 = lambda s: s._nodes[s._init.root.id]
TREE117 = 'Tree · dashed arrow = next pointer'

def row117(n):
    out = []
    while n is not None:
        out.append(n.val); n = n.next
    return out

def view117b(s):
    step_ = s._phase == 'step'
    q = list(s.queue or []) if step_ else [live117(s)] if s._phase == 'start' else []
    cur = s.node if step_ else None
    marks = {n: 'info' for n in q}
    if cur is not None: marks[cur.id] = 'active'
    return [tree(TREE117 + ' · blue = in the queue', live117(s), links=True, ptr=[('node', cur, 'active')] if cur is not None else [], mark=marks),
            queue('Queue (front first)', q, show=lambda n: n.val)]

def take117(s):
    n = s.node
    prev = next((x for x in s._nodes.values() if x.next is not None and x.next.id == n.id), None)
    if n.id == s._init.root.id: return 'The root is alone in its row, so there is nothing to its left to link from.'
    if prev is None:
        return f'{n.val} is the first node of its row. A row count taken from the queue keeps it apart from the row above.'
    if prev.val == 5: return f'{prev.val} and {n.val} have different parents. The queue still puts them side by side, so linking them is easy.'
    return f'{n.val} leaves the queue right after {prev.val}, in the same row, so {prev.val} points to {n.val}.'

scene(117, 'brute', view=view117b, start='while queue',
      plan=['Count the nodes of the current row', 'Link each one to the next taken', 'Queue their children for the row below'],
      intro='Each node must point to its right neighbour in the same row. A queue already visits a tree row by row, left to right, so neighbours come out back to back.',
      steps=[step('previous=node', plan=1, tone='info', title=lambda s: f'Take {s.node.val} from the queue', say=take117),
             step('previous.next=None', plan=2, tone='good', where=lambda s: bool(s.queue), title=lambda s: f'Row ending at {s.node.val} is linked',
                  say=lambda s: f'The queue now holds the whole next row: {listed([n.val for n in s.queue])}. {s.node.val} is the rightmost here, so its next stays empty.')],
      outro='Every row is linked. The queue had to hold a whole row at once, which is extra memory the next pointers can replace.')

def view117f(s):
    step_ = s._phase == 'step'
    node = s.node if step_ else None
    child = s.child if step_ and s.tail is not None and s.child is not None and s.tail.id == s.child.id else None
    level = s.level if s._phase != 'end' else None
    marks = {}
    if level is not None:
        n = s._nodes[level.id]
        while n is not None:
            marks[n.id] = 'info'; n = n.next
    if node is not None: marks[node.id] = 'active'
    if child is not None: marks[child.id] = 'good'
    ptr = []
    if level is not None and not (node is not None and node.id == level.id and not node.left and not node.right): ptr.append(('row', level, 'info'))
    if node is not None: ptr.append(('parent' if node.left or node.right else 'here', node, 'active'))
    if step_ and s.tail is not None and s.tail.val != 0: ptr.append(('tail · child' if child is not None else 'tail', s.tail, 'good'))
    return [tree(TREE117 + ' · blue = row being walked', live117(s), links=True, ptr=ptr, mark=marks)]

def hook117(s):
    c, n = s.child, s.node
    prev = s._prev.tail if s._prev else None
    first = s.dummy.next is not None and s.dummy.next.id == c.id
    if first:
        return f'{c.val} is the first child found below this row. It becomes the start of the next row, remembered so we can drop down to it later.'
    if parent_of(s._init.root, prev)[0].id != n.id:
        return f'{prev.val} and {c.val} are cousins. Walking the finished row with next pointers carried us from one parent to the other, so link {prev.val} to {c.val}.'
    return f'{prev.val} and {c.val} share the parent {n.val}. The last child found is {prev.val}, so point it at {c.val}.'

def drop117(s):
    if s.level is None: return 'No node in the bottom row has a child, so there is no row below. The walk stops.'
    return f'The row holding {listed(row117(s._nodes[s.level.id]))} is now linked, so it can be walked like a linked list to link the row under it.'

scene(117, 'fast', view=view117f, start='while level',
      plan=['Walk one finished row using its next pointers', 'Chain each child onto the row below', 'Drop to the first child and repeat'],
      intro='A row whose next pointers are set is already a linked list. Walking it reaches every child of the row below in left to right order, so no queue is needed.',
      routine={'for child': 'checking the two children of one node; every child that exists gets its own step'},
      steps=[step('node=node.next', before=True, where=lambda s: not s.node.left and not s.node.right, plan=0, tone='info', title=lambda s: f'{s.node.val} has no children',
                  say=lambda s: f'{s.node.val} adds nothing to the row below. ' + (f'Follow its next pointer to {s.node.next.val}.' if s.node.next is not None else 'It has no next pointer, so this row is finished.')),
             step('tail=child', plan=1, tone='move', title=lambda s: f'Add child {s.child.val} to the next row', say=hook117),
             step('level=dummy.next', plan=2, tone='good', title=lambda s: f'Drop down to {s.level.val}' if s.level is not None else 'No row below', say=drop117)],
      facts=lambda s: [('dummy', 'hidden', 'info')] + ([('tail', 'dummy', 'info')] if s._phase == 'step' and s.tail.val == 0 else []),
      outro='The same links as before, using only a few pointers: the row already linked served as the queue for the row below it.')

# ---------------------------------------------------------------- shared: fixed graph drawings
def circle_pos(n): return layout(range(n), [], 'circle')

# ---------------------------------------------------------------- 433 Minimum Genetic Mutation
example(433, {'startGene': 'AACCGGTT', 'endGene': 'AAACGCTA', 'bank': ['AACCGGTC', 'AACCGGTA', 'AACCGCTA', 'AAACGGTA', 'AAACGCTA']}, 3)
POS433 = [(0.02, .8), (.17, .02), (.36, .8), (.68, .2), (.68, .9), (.98, .55)]
differ433 = lambda a, b: [i for i in range(len(a)) if a[i] != b[i]]

def genes433(s): return list(dict.fromkeys([s._args['startGene']] + s._args['bank']))
def name433(s, g): return 'SABCDE'[genes433(s).index(g)]

def graph433(s, label, edges, mark, emark, height=290, ptr=()):
    gs = genes433(s)
    ix = {g: i for i, g in enumerate(gs)}
    return graph(label, range(len(gs)), [(ix[a], ix[b]) for a, b in edges], pos={i: POS433[i] for i in range(len(gs))}, height=height, ptr=[(n, ix[g], t) for n, g, t in ptr],
                 names={i: 'SABCDE'[i] for i in range(len(gs))}, sub={i: g for i, g in enumerate(gs)},
                 mark={ix[g]: t for g, t in mark.items()}, edge_mark={(ix[a], ix[b]): t for (a, b), t in emark.items()})

def path433(edges, start, end):
    prev, todo = {start: None}, [start]
    for u in todo:
        for a, b in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in prev: prev[y] = u; todo.append(y)
    out, g = [], end
    while g is not None: out.append(g); g = prev.get(g)
    return out[::-1]

def view433b(s):
    adj = s.graph or {}
    edges, done = [], set()
    for a, row in adj.items():
        for b in row:
            if (b, a) not in done: done.add((a, b)); edges.append((a, b))
    start, end = s._args['startGene'], s._args['endGene']
    mark, emark = {}, {}
    if s.seen is None:
        mark = {end: 'alt'}
        if s._phase == 'step':
            mark.update({s.gene: 'active', s.other: 'info'})
            if len(differ433(s.gene, s.other)) == 1: emark[s.gene, s.other] = 'active'
    else:
        mark = {g: 'done' for g in s.seen}
        if end not in s.seen: mark[end] = 'alt'
        if s._sub == 'goal': mark[s.gene] = 'good'
        elif s._phase == 'step':
            tone = 'bad' if s._sub == 'skip' else 'good'
            mark.update({s.gene: 'active', s.neighbor: tone}); emark[s.gene, s.neighbor] = tone
    if s._phase == 'end':
        p = path433(edges, start, end)
        mark = {g: 'good' for g in p}; emark = {(a, b): 'good' for a, b in zip(p, p[1:])}
    ptr = [] if s._phase != 'step' else [('gene', s.gene, 'active')] + ([('other', s.other, 'info')] if s.seen is None else [('neighbor', s.neighbor, 'good')] if s._sub != 'goal' else [])
    return [graph433(s, 'Genes · a line joins genes one letter apart', edges, mark, emark, ptr=ptr),
            queue('Queue: gene and mutations used', [f'{name433(s, g)} after {k}' for g, k in (s.queue or [])] if s._phase == 'step' else [])]

def edge433(s):
    a, b = s.gene, s.other
    i = differ433(a, b)[0]
    return f'{name433(s, a)} and {name433(s, b)} differ only at position {i + 1} ({a[i]} against {b[i]}), so one mutation turns either into the other.'

def reach433(s):
    g, n = s.gene, s.neighbor
    a, b = name433(s, g), name433(s, n)
    k = s.steps + 1
    if n == s._args['endGene']: return f'The end gene appears next to {a}. The queue works in order of distance, so no shorter route can exist: {k} mutations.'
    if s.steps == 0: return f'{b} is one mutation from the start, so it joins the queue with count 1.'
    return f'{b} is new and sits beside {a}, which is {s.steps} out. So {b} is {k} mutations from the start.'

def apart433(s):
    a, b = s.gene, s.other
    where = differ433(a, b)
    return f'{name433(s, a)} and {name433(s, b)} differ at {len(where)} positions ({listed([i + 1 for i in where])}), so one mutation cannot link them. No line.'

scene(433, 'brute', view=view433b, start='graph={',
      plan=['Compare every pair of genes', 'Join pairs one letter apart', 'Search outward from the start, level by level'],
      intro=lambda s: f'Turn start S into end gene E ({s._args["endGene"]}) one letter at a time, staying inside the bank. That is a shortest path in a graph, so first build the whole graph.',
      steps=[step('graph[gene].append', plan=1, tone='info', title=lambda s: f'Join {name433(s, s.gene)} and {name433(s, s.other)}', say=edge433),
             step('if sum(a!=b', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'{name433(s, s.gene)} and {name433(s, s.other)}: not joined', say=apart433),
             step('if gene==endGene', plan=2, tone='good', where=lambda s: s._branch, expand=lambda s: ['goal'], title=lambda s: f'{name433(s, s.gene)} comes off the queue: done',
                  say=lambda s: f'The end gene reaches the front of the queue carrying a count of {s.steps}, so that is the answer. No more genes need expanding.'),
             step('if neighbor not in seen', plan=2, tone='info', where=lambda s: not s._branch, expand=lambda s: ['skip'],
                  title=lambda s: f'From {name433(s, s.gene)}, skip {name433(s, s.neighbor)}',
                  say=lambda s: f'{name433(s, s.neighbor)} is next to {name433(s, s.gene)} but was seen already, by a route at least as short. Do not queue it again.'),
             step('seen.add', plan=2, tone=lambda s: 'good' if s.neighbor == s._args['endGene'] else 'move',
                  title=lambda s: f'From {name433(s, s.gene)}, reach {name433(s, s.neighbor)}', say=reach433)],
      gap=lambda s: 'The final gene has no later gene left to compare with.' if any(h.startswith('for i,gene in enumerate(genes)') for h, _ in s._gap) else '',
      facts=lambda s: [('i', 'hidden', 'info')],
      outro=lambda s: f'{s._result} mutations are needed. All 15 pairs were compared to build the graph, including pairs the search never cared about.')

def view433f(s):
    gs = genes433(s); start, end = gs[0], s._args['endGene']
    remaining = s.remaining if s.remaining is not None else set(gs[1:])
    step_ = s._phase == 'step'
    prev_edges = list(s._prev.edges433 or []) if s._prev else []
    new = step_ and s.candidate is not None and s.candidate not in remaining and s.candidate != s.gene and len(differ433(s.gene, s.candidate)) == 1 and not any(s.candidate in e for e in prev_edges) and s.candidate != start and (s._prev.remaining is None or s.candidate in s._prev.remaining)
    edges = prev_edges + ([(s.gene, s.candidate)] if new else [])
    s._vars['edges433'] = edges
    mark = {g: 'done' for g in gs if g not in remaining}
    if end in remaining: mark[end] = 'alt'
    emark = {e: 'info' for e in edges}
    if step_: mark[s.gene] = 'active'
    if new: mark[s.candidate] = 'good'; emark[s.gene, s.candidate] = 'good'
    if s._phase == 'end':
        p = path433(edges + ([(s.gene, end)] if not any(end in e for e in edges) else []), start, end)
        mark = {g: 'good' for g in p}; emark = {(a, b): ('good' if (a, b) in zip(p, p[1:]) else 'info') for a, b in edges}
    shown = s.candidate if new else (s.gene if step_ else start)
    cells = {differ433(s.gene, s.candidate)[0]: 'good'} if new else {}
    return [graph433(s, 'Genes · lines appear only when a mutation finds a gene', edges, mark, emark, 215, [('gene', s.gene, 'active')] + ([('candidate', s.candidate, 'good')] if new else []) if step_ else ()),
            array('Letters of the gene being tried · green = the swap', list(shown), mark=cells, heads=range(1, 9), small=True),
            queue('Queue', [f'{name433(s, g)} after {k}' for g, k in (s.queue or [])] if step_ else [], side=True)]

def pop433(s):
    g = s.gene
    a = name433(s, g)
    if g == s._args['startGene']: return 'No graph is built. Change one of the 8 positions to A, C, G or T, and keep a result only if it is an unused bank gene.'
    if g == s._args['endGene']: return f'The end gene itself leaves the queue. It was first found after {s.steps} mutations, which is the minimum.'
    hits = [x for x in s.remaining if len(differ433(g, x)) == 1]
    if not hits: return f'Every swap of {a} gives a string that is not in the bank or was already claimed. {a} is a dead end.'
    if s.steps == 1 and name433(s, g) == 'B': return f'Try every swap of {a}. S and A are no longer in the set, so the search cannot walk backward or sideways into them.'
    return f'Now try every swap of {a}. Only ' + listed([name433(s, x) for x in genes433(s) if x in hits]) + ' is left to claim among its neighbours.'

def hit433(s):
    g, c = s.gene, s.candidate
    i = differ433(g, c)[0]
    tail = ' That is the end gene.' if c == s._args['endGene'] else {'B': ' Remove it from the set so nothing queues it again.', 'A': ' It waits behind B.', 'D': ' It gets one more than B had.', 'C': ' It lines up after D.'}[name433(s, c)]
    return f'Position {i + 1} of {name433(s, g)} changes from {g[i]} to {c[i]}, giving {name433(s, c)}: it is in the bank, after {s.steps + 1} ' + ('mutation.' if s.steps == 0 else 'mutations.') + tail

scene(433, 'fast', view=view433f, start='while queue',
      gap=lambda s: 'Every other swap since the last step gave no unclaimed bank gene.',
      plan=['Take the closest gene from the queue', 'Try every one-letter swap', 'Queue swaps that are still in the bank'],
      intro='Most pairs of genes never matter. Instead, generate the few possible one-letter swaps of the gene in hand and look each up in the bank set.',
      steps=[step('gene,steps=queue.popleft', plan=0, tone='info', title=lambda s: f'Take {name433(s, s.gene)} ({s.steps} used)', say=pop433),
             step('queue.append((candidate', plan=2, tone='good', title=lambda s: f'Swap finds {name433(s, s.candidate)}', say=hit433)],
      facts=lambda s: [('edges433', 'hidden', 'info'), ('index', 'hidden', 'info'), ('base', 'hidden', 'info'), ('candidate', 'hidden', 'info')],
      outro=lambda s: f'{s._result} mutations. Each expanded gene made 32 quick lookups instead of being compared with every other gene, and the search stopped at the target.')

# ---------------------------------------------------------------- 841 Keys and Rooms
example(841, {'rooms': [[1, 2], [3], [0, 3], [4], [], [2]]}, False)
POS841 = {0: (.02, .5), 1: (.27, .1), 2: (.27, .9), 3: (.55, .5), 4: (.8, .5), 5: (.66, .97)}

def graph841(s, label, mark, emark):
    rooms = s._args['rooms']
    return graph(label, range(len(rooms)), [(a, b) for a, r in enumerate(rooms) for b in r], directed=True, pos=POS841,
                 sub={i: 'keys ' + (', '.join(map(str, r)) if r else 'none') for i, r in enumerate(rooms)}, mark=mark, edge_mark=emark, height=300, ptr=[('room', s.room, 'active')] if s._phase == 'step' else [])

def view841b(s):
    rooms = s._args['rooms']
    got = s.reached or {0}
    mark = {i: 'info' for i in got}
    emark = {}
    if s._phase == 'step':
        mark[s.room] = 'active'
        before = s._prev.reached if s._prev and s._prev.reached else {0}
        for k in rooms[s.room]:
            emark[s.room, k] = 'good' if k not in before else 'bad'
            if k not in before: mark[k] = 'good'
    if s._phase == 'end':
        mark = {i: ('good' if i in got else 'bad') for i in range(len(rooms))}
    return [graph841(s, 'Rooms · an arrow is a key to another room', mark, emark),
            chips('Rooms reached', sorted(got), side=True)]

def sweep841(s):
    n, p = 1, s
    while p._prev is not None and p._prev.room is not None:
        if p._prev.room >= p.room: n += 1
        p = p._prev
    return n

def read841(s):
    rooms = s._args['rooms']
    before = s._prev.reached if s._prev and s._prev.reached else {0}
    keys = rooms[s.room]
    new = [k for k in keys if k not in before]
    if not keys: return f'Room {s.room} holds no keys, so reading it adds nothing, yet the sweep visits it all the same.'
    if new:
        return f'Room {s.room} holds ' + ('a key' if len(new) == 1 else 'keys') + f' to {listed(new)}, not reached before. Something changed, so one more sweep will be needed.'
    times, p = 1, s._prev
    while p is not None and p.room is not None:
        times += p.room == s.room
        p = p._prev
    if times == 1: return f'First read of room {s.room}, but its ' + ('keys open rooms' if len(keys) > 1 else 'key opens a room') + ' already reached. Nothing changes.'
    if times == 2: return f'Room {s.room} has been read before. Its keys cannot have changed, so this second read teaches nothing.'
    if times == 3: return f'Third read of room {s.room}: ' + ('its keys are' if len(keys) > 1 else 'its key is') + ' still for rooms already reached.'
    return f'Read number {times} for room {s.room}, and nothing new again.'

scene(841, 'brute', view=view841b, start='changed=True',
      plan=['Sweep over every room reached so far', 'Add all rooms its keys open', 'Repeat until a sweep adds nothing'],
      intro='Only room 0 is open. Can every room be opened using keys found along the way? The blunt method: keep re-reading all reached rooms until nothing new appears.',
      steps=[step('reached.update', plan=1, tone=lambda s: 'good' if len(s.reached) > len(s._prev.reached or {0}) else 'bad',
                  title=lambda s: f'Sweep {sweep841(s)}: read room {s.room}', say=read841)],
      outro='The last sweep added nothing, and room 5 has no key pointing to it from any reached room. The cost: old rooms were read again and again.')

def view841f(s):
    rooms = s._args['rooms']
    seen = s.visited or {0}
    waiting = s.stack if s.stack is not None else [0]
    mark = {i: ('info' if i in waiting else 'done') for i in seen}
    emark = {}
    if s._phase == 'step':
        mark[s.room] = 'active'
        if s.key is not None and s._vars.get('key') in rooms[s.room] and s._prev is not None and s._prev.room == s.room:
            emark[s.room, s.key] = 'good' if s._branch is None else 'bad'
    if s._phase == 'end':
        mark = {i: ('good' if i in seen else 'bad') for i in range(len(rooms))}; emark = {}
    return [graph841(s, 'Rooms · blue = key held, not yet opened', mark, emark),
            stack('Rooms to open (top first)', waiting if s._phase != 'end' else [])]

def open841(s):
    keys = s._args['rooms'][s.room]
    if not keys: return f'Room {s.room} holds no keys. Nothing is added; go back to the rooms still waiting.'
    return f'Each room is opened exactly once. Room {s.room} holds ' + ('a key' if len(keys) == 1 else 'keys') + f' to {listed(keys)}; check whether each is new.'

scene(841, 'fast', view=view841f, start='while stack',
      plan=['Open a room that is waiting', 'New key: mark its room and set it aside', 'Stop when nothing is waiting'],
      intro='A room never gives different keys the second time. So read each room once, and keep a stack of rooms that can be opened but have not been yet.',
      steps=[step('room=stack.pop', plan=0, tone='info', title=lambda s: f'Open room {s.room}', say=open841),
             step('stack.append(key)', plan=1, tone='good', title=lambda s: f'Key {s.key} is new',
                  say=lambda s: f'Room {s.key} is marked now, before it is opened, so a second key to it will be ignored.' if len(s.visited) == 2 else f'Room {s.key} can now be opened. It goes on the pile.'),
             step('if key not in visited', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Key {s.key} is already known',
                  say=lambda s: 'Room 0 was where we started. Following this key again would loop forever.' if s.key == 0 else f'Room {s.key} is already marked, so it is not queued a second time.')],
      outro='The stack is empty and only 5 of 6 rooms were marked: no reachable room holds a key to room 5. Each room and each key was handled once.')

# ---------------------------------------------------------------- 886 Possible Bipartition
example(886, {'n': 5, 'dislikes': [[1, 2], [2, 3], [3, 4], [1, 4], [4, 5]]}, True)
POS886 = {1: (.38, .08), 2: (.78, .08), 3: (.78, .9), 4: (.38, .9), 5: (.02, .5)}

def graph886(s, label, mark, emark, sub, ptr=()):
    return graph(label, range(1, s._args['n'] + 1), s._args['dislikes'], pos=POS886, mark=mark, edge_mark=emark, sub=sub, height=280, ptr=list(ptr))

def side886(mask, p): return (mask >> (p - 1)) & 1

def view886b(s):
    n = s._args['n']
    mark, emark, sub = {}, {}, {}
    if s._phase != 'start':
        mask = s.mask
        mark = {p: ('alt' if side886(mask, p) else 'info') for p in range(1, n + 1)}
        sub = {p: ('group B' if side886(mask, p) else 'group A') for p in range(1, n + 1)}
        lines = [tuple(e) for e in s._args['dislikes']]
        if s._sub == 'apart': emark = {e: 'good' for e in lines[:lines.index((s.a, s.b)) + 1]}
        elif s.valid: emark = {e: 'good' for e in lines}
        else: emark = {**{e: 'good' for e in lines[:lines.index((s.a, s.b))]}, (s.a, s.b): 'bad'}
    return [graph886(s, 'People · a line means these two dislike each other', mark, emark, sub, [('a', s.a, 'active'), ('b', s.b, 'active')] if s._phase == 'step' else ())]

def try886(s):
    a, b = s.a, s.b
    if s.valid: return f'All {len(s._args["dislikes"])} lines join group A to group B. This split works, so the answer is yes.'
    g = 'B' if side886(s.mask, a) else 'A'
    moved = [p for p in range(1, s._args['n'] + 1) if side886(s.mask, p)]
    if s.mask == 0: return f'First try: everyone in group A. People {a} and {b} dislike each other yet share it, so this split is rejected.'
    who = ('Person' if len(moved) == 1 else 'People') + f' {listed(moved)} ' + ('is' if len(moved) == 1 else 'are') + ' in group B'
    if {a, b} <= set(moved): who = f'People {listed(moved)} are in group B. That puts {a} and {b} together there'
    else: who += f', which leaves {a} and {b} together in group {g}'
    tails = ['One bad line is enough to reject.', 'No need to look at the other lines.', 'On to the next split.']
    return f'{who}. ' + tails[s.mask % 3]

scene(886, 'brute', view=view886b, start='for mask',
      plan=['Choose a split of everyone into two groups', 'Check every dislike pair', 'Stop at the first split with no clash'],
      intro='Can these people be put into two groups so that no two who dislike each other share one? The direct way is to try every possible split.',
      steps=[step('if((mask', plan=1, tone='info', where=lambda s: not s._branch and [s.a, s.b] != s._args['dislikes'][-1], expand=lambda s: ['apart'],
                  title=lambda s: f'Split {s.mask + 1}: {s.a} and {s.b} are apart',
                  say=lambda s: f'In split {s.mask + 1}, {s.a} is in group {"B" if side886(s.mask, s.a) else "A"} and {s.b} in group {"B" if side886(s.mask, s.b) else "A"}, so this line is satisfied.'),
             step('valid=False', plan=1, tone='bad',
                  title=lambda s: f'Split {s.mask + 1}: {s.a} and {s.b} clash', say=try886),
             step('if((mask', where=lambda s: not s._branch and [s.a, s.b] == s._args['dislikes'][-1], plan=2, tone='good',
                  title=lambda s: f'Split {s.mask + 1}: no clash', say=try886)],
      facts=lambda s: [('mask', f'B: {listed([p for p in range(1, s._args["n"] + 1) if side886(s.mask, p)])}' if s.mask else 'all in A', 'alt')] if s._phase == 'step' else [],
      outro='Found on the 11th of 32 splits. Most splits were hopeless from the start: each dislike pair already forces who must be where.')

def view886f(s):
    color = s.color or []
    n = s._args['n']
    mark, sub, emark = {}, {}, {}
    for p in range(1, n + 1):
        if color and color[p] != -1:
            mark[p] = 'alt' if color[p] else 'info'; sub[p] = 'group B' if color[p] else 'group A'
    if s._phase == 'step':
        if s.neighbor is not None and s.node is not None: emark[s.node, s.neighbor] = 'active' if s._branch is None else 'good'
    if s._phase == 'end': emark = {tuple(e): 'good' for e in s._args['dislikes']}
    return [graph886(s, 'People · a line means these two dislike each other', mark, emark, sub, () if s._phase != 'step' else [('start', s.start, 'active')] if s.neighbor is None or s.node is None else [('node', s.node, 'active'), ('neighbor', s.neighbor, 'info')]),
            queue('Queue: placed, neighbours not yet checked', list(s.queue or []) if s._phase == 'step' else [])]

def place886(s):
    a, b = s.node, s.neighbor
    mine, other = ('B', 'A') if s.color[a] else ('A', 'B')
    return f'{b} dislikes {a}, who is in group {mine}. There is no choice: {b} must go in group {other}.'

def gap886(s):
    loops = [line for line, _ in s._gap]
    if any(l.startswith('for a,b') for l in loops): return 'First, every dislike line was noted for both of the people on it.'
    return 'Everyone is already placed, so no new starting person is needed.'
def check886(s):
    a, b = s.node, s.neighbor
    if b in s.queue: return f'{a} and {b} were each placed by other lines. This line closes a loop of 4 people, and they are already in different groups: no conflict.'
    return f'{a} looks back at {b}, who is already in the other group. This line agrees, so nothing changes.'

scene(886, 'fast', view=view886f, start='for start', gap=gap886,
      plan=['Put any unplaced person in group A', 'Force each disliked neighbour to the other side', 'Two dislikes landing in one group means no'],
      intro='Placing one person forces everyone they dislike into the other group, which forces their dislikes back again. Follow the forcing instead of guessing splits.',
      steps=[step('color[start]=0', plan=0, tone='info', title=lambda s: f'Start with person {s.start}',
                  say='The two groups are interchangeable, so the first person can go in group A without loss. Everything else follows from this.'),
             step('queue.append(neighbor)', plan=1, tone='move', title=lambda s: f'{s.neighbor} goes opposite {s.node}', say=place886),
             step('elif color[neighbor]', plan=2, tone='good', where=lambda s: not s._branch,
                  title=lambda s: f'Check {s.node} against {s.neighbor}', say=check886)],
      facts=lambda s: [('graph', 'hidden', 'alt'), ('color', ', '.join(f'{p}:{"AB"[c]}' for p, c in enumerate(s.color) if p and c != -1), 'alt')] if s._phase == 'step' else [],
      outro='Every line joins two different groups, so the split exists. A loop with an odd number of people would have forced a clash. Each line was examined only twice.')

# ---------------------------------------------------------------- 909 Snakes and Ladders
def board909():
    b = [[-1] * 5 for _ in range(5)]
    b[4][3] = 14; b[1][0] = 7
    return b
example(909, {'board': board909()}, 3)

def cell909(q):
    row, off = divmod(q - 1, 5)
    return 4 - row, off if row % 2 == 0 else 4 - off
jump909 = lambda s, q: q if s._args['board'][cell909(q)[0]][cell909(q)[1]] == -1 else s._args['board'][cell909(q)[0]][cell909(q)[1]]

def board_panel909(s, mark, dist):
    rows = [[None] * 5 for _ in range(5)]
    for q in range(1, 26):
        r, c = cell909(q); to = jump909(s, q)
        rows[r][c] = f'{q}→{to}' if to != q else (f'{q}:{dist[q]}' if q in dist else str(q))
    return grid('Board · 9:2 = 2 rolls · 4→14 ladder · 20→7 snake', rows, mark={cell909(q): t for q, t in mark.items()}, axis=False)

def sweeps909(s):
    """One sweep replayed from its starting distances: a record per square that improves something."""
    dist = list(s.distance); out = []
    number = 1 if s.distance[25] == float('inf') else 2
    for q in range(1, 25):
        got = []
        for land in range(q + 1, min(q + 6, 25) + 1):
            to = jump909(s, land)
            if dist[q] + 1 < dist[to]:
                got.append((land, to, dist[to])); dist[to] = dist[q] + 1
        if got or number == 1: out.append(dict(q=q, got=got, dist=list(dist)))
    for r in out: r['sweep'] = number
    return out or [dict(q=None, got=[], dist=dist, sweep=number)]

known909 = lambda dist: {q: dist[q] for q in range(1, 26) if dist[q] != float('inf')}

def view909b(s):
    mark, dist = {}, {1: 0}
    if s._phase == 'step':
        sub = s._sub; dist = known909(sub['dist'])
        if sub['q']:
            mark[sub['q']] = 'active'
            for land, to, _ in sub['got']: mark[to] = 'good'
    if s._phase == 'end': dist = known909(s.distance); mark = {25: 'good'}
    return [board_panel909(s, mark, dist)]

def relax909(s):
    sub = s._sub
    if not sub['q']: return 'A whole sweep over all squares lowered no number. The values are now final.'
    q, got, d = sub['q'], sub['got'], sub['dist']
    n = d[q]
    if not got:
        if n == float('inf'): return f'Square {q} has no count: landing on it moves you straight to {jump909(s, q)}, so no route ever starts from here.'
        a, b = q + 1, min(q + 6, 25)
        if a == b: return f'From square {q} the die can only use square {a}. It already has a count of {n + 1} or less, so nothing changes.'
        return f'From square {q} the die reaches squares {a} to {b}. Each, after any jump, already has a count of {n + 1} or less, so nothing changes.'
    jumped = [(l, t) for l, t, _ in got if l != t]
    better = [t for _, t, old in got if old != float('inf')]
    if better: return f'Square {q} takes only {n} ' + ('roll' if n == 1 else 'rolls') + f', so it beats earlier routes: {listed(better)} drop to {n + 1}. That is why one pass in order is not trusted.'
    tos = [t for _, t, _ in got]
    one = len(tos) == 1
    if q == 1: text = f'From 1 a die reaches up to 6 ahead. ' + f'{listed(tos)} get {n + 1}.'
    elif one: text = f'Among squares {q + 1} to {min(q + 6, 25)}, only {tos[0]} had no number as low. It becomes {n} + 1 = {n + 1}.'
    else: text = f'{listed(tos)} were still blank, so each gets {n + 1} through square {q}.'
    if jumped: text += f' Landing on {jumped[0][0]} moves straight to {jumped[0][1]}.'
    return text

scene(909, 'brute', view=view909b, start='changed=True',
      gap=lambda s: 'Every die result of the sweep was tried one at a time. Only the lowered numbers shown in these steps changed.',
      plan=['Go through every square in order', 'Offer each die landing one more roll', 'Repeat until no number improves'],
      intro='Reach square 25 from square 1 with the fewest die rolls. A snake or ladder moves you at once. One blunt way: keep improving a table of fewest rolls until it stops changing.',
      steps=[step('changed=False', expand=sweeps909, plan=lambda s: 1 if s._sub['q'] else 2,
                  tone=lambda s: 'move' if s._sub['got'] else 'info',
                  title=lambda s: f'Sweep {s._sub["sweep"]}: from square {s._sub["q"]}' + ('' if s._sub['got'] else ', no change') if s._sub['q'] else f'Sweep {s._sub["sweep"]} changes nothing', say=relax909)],
      facts=lambda s: [('end', 'hidden', 'info'), ('n', 'hidden', 'info'), ('=square', s._sub['q'] or '–', 'info'), ('changed', bool(s._sub['q']), 'info')] if s._phase == 'step' else [],
      outro=lambda s: f'Square 25 needs {s._result} rolls. Numbers were written and later overwritten, and a full extra sweep was needed just to confirm nothing else changes.')

def finds909(s):
    seen = set(s.visited); out = []
    for land in range(s.square + 1, min(s.square + 6, 25) + 1):
        to = jump909(s, land)
        if to not in seen: seen.add(to); out.append((land, to))
    return out

def dist909(s):
    dist = {1: 0}
    p = s
    chain_ = []
    while p is not None and p._phase == 'step':
        chain_.append(p); p = p._prev
    for f in reversed(chain_):
        for _, to in finds909(f): dist.setdefault(to, f.rolls + 1)
    return dist

def view909f(s):
    mark, dist, q = {}, {1: 0}, []
    if s._phase == 'step':
        dist = dist909(s); found = finds909(s) if s.square != 25 else []
        q = [a for a, _ in s.queue] + [t for _, t in found]
        mark = {v: 'done' for v in s.visited}
        mark.update({v: 'info' for v in q})
        mark[s.square] = 'active'
        for _, to in found: mark[to] = 'good'
    if s._phase == 'end': dist = dist909(s._prev); mark = {25: 'good'}
    return [board_panel909(s, mark, dist),
            queue('Squares waiting (front first)', q)]

def pop909(s):
    got = finds909(s); n = s.rolls + 1
    if s.square == 25: return f'Square 25 leaves the queue with {s.rolls} rolls. Squares leave in order of roll count, so no shorter way exists.'
    if not got:
        a, b = s.square + 1, min(s.square + 6, 25)
        span = f'squares {a} to {b}' if a < b else f'square {a}'
        return f'From {s.square} the die reaches {span}. Each, after any jump, already has a count, so nothing joins the queue.'
    jumped = [(l, t) for l, t in got if l != t]
    tos = [t for _, t in got]
    text = f'{listed(tos)} ' + ('is' if len(tos) == 1 else 'are') + ' new, so ' + ('it takes' if len(tos) == 1 else 'each takes') + f' {n} ' + ('roll.' if n == 1 else 'rolls.')
    if jumped: return f'Rolling onto {jumped[0][0]} climbs the ladder to {jumped[0][1]}. ' + text
    if s.square == 14: return 'The ladder pays off: this square was reached in 1 roll and now opens a far stretch. ' + text
    if 25 in tos: return f'One roll from {s.square} can land on 25. It is queued, and counts {n} rolls.'
    if s.square == 2: return text + ' Squares already reached are skipped: their first count was the lowest.'
    if len(tos) == 1: return f'Only {tos[0]} is unexplored among the six results from {s.square}. It joins the back of the queue with {n} rolls.'
    return text

def gap909(s):
    return f'The die results from square {s._prev.square} were each checked, one at a time, before moving on.'

scene(909, 'fast', view=view909f, start='while queue', gap=gap909,
      plan=['Take the square reached in fewest rolls', 'Try all 6 die results, following jumps', 'Queue only squares never reached before'],
      intro='Every roll costs exactly 1, so explore squares in order of roll count. The first time a square is reached is then already the cheapest, and nothing is ever rewritten.',
      steps=[step('square,rolls=queue.popleft', plan=lambda s: 0 if s.square == 25 else 1 if finds909(s) else 2, tone=lambda s: 'good' if s.square == 25 else 'move' if finds909(s) else 'info',
                  title=lambda s: f'Take square {s.square} ({s.rolls} rolls)' if s.rolls != 1 else f'Take square {s.square} (1 roll)', say=pop909)],
      facts=lambda s: [('n', 'hidden', 'info'), ('end', 'hidden', 'info'), ('queue', count_d(len(s.queue) + (len(finds909(s)) if s.square != 25 else 0)), 'alt'), ('visited', count_d(len(s.visited) + (len(finds909(s)) if s.square != 25 else 0)), 'alt')] if s._phase == 'step' else [],
      outro=lambda s: f'{s._result} rolls. Each square entered the queue at most once, so its six die results were tried only once.')

# ---------------------------------------------------------------- 990 Equality Equations
example(990, {'equations': ['a==b', 'd==e', 'b==c', 'a!=d', 'c!=a']}, False)
POS990 = {0: (.08, .25), 1: (.34, .8), 2: (.55, .2), 3: (.74, .75), 4: (.96, .3)}
letter990 = lambda i: 'abcde'[i]
eq990 = lambda e: f'{e[0]} {"=" if e[1] == "=" else "≠"} {e[3]}'
pair990 = lambda e: (ord(e[0]) - 97, ord(e[3]) - 97)

def lettered990(s, *names): return [(k, f'{getattr(s, k)} (letter {letter990(getattr(s, k))})', 'info') for k in names]

def eqchips(s, mark): return chips('Equations', [eq990(e) for e in s._args['equations']], mark=mark)

def view990b(s):
    g = s.graph
    edges = [(a, b) for a in range(5) for b in g[a] if a < b] if g else []
    mark, emark, cm = {}, {}, {}
    eqs = s._args['equations']
    if s._phase == 'step':
        e = s.equation; cm[eqs.index(e)] = 'active'
        if e[1] == '=': mark = {s.a: 'active', s.b: 'active'}; emark = {(s.a, s.b): 'good'}
        else:
            mark = {v: 'info' for v in s.seen or []}
            mark[s.b] = 'alt'
            if s.seen or s.node == s.b: mark[s.node] = 'bad' if s.node == s.b else 'active'
    if s._phase == 'end': mark = {0: 'bad', 2: 'bad'}; cm = {eqs.index('c!=a'): 'bad'}
    return [graph('Letters · a line = said to be equal', range(5), edges, pos=POS990, names={i: letter990(i) for i in range(5)}, mark=mark, edge_mark=emark, height=220,
                  ptr=[('node', s.node, 'active')] if s._phase == 'step' and s.equation[1] == '!' else []),
            eqchips(s, cm)]

def walk990(s):
    a, b = pair990(s.equation)
    left = [v for v in s.stack if v not in s.seen]
    here = letter990(s.node)
    if s.node == a:
        return f'{eq990(s.equation)} is broken only if lines lead from {letter990(a)} to {letter990(b)}. Start at {letter990(a)} and follow them.'
    if not left: return f'Nothing unvisited is left after {here}, and {letter990(b)} never appeared. {eq990(s.equation)} can hold.'
    return f'{here} is equal to {letter990(a)} through the lines. It is not {letter990(b)}, so keep following.'

def gap990(s): return 'Each of the two passes handles one kind of equation and steps over the other kind.'

scene(990, 'brute', view=view990b, start='for equation in equations', gap=gap990,
      plan=['Draw a line for every equality', 'For each inequality, search from one side', 'Reaching the other side is a contradiction'],
      intro='Equality passes along: if a equals b and b equals c, then a equals c. So draw the equalities as lines first, then test each inequality against them.',
      steps=[step('graph[a].append', plan=0, tone='good', title=lambda s: f'Join {letter990(s.a)} and {letter990(s.b)}',
                  say=lambda s: {'a==b': 'Equalities are handled first, whatever order they arrive in. Each one becomes a line.', 'd==e': 'd and e form a separate group: no line connects them to a or b.',
                                 'b==c': 'c hangs on b, so a, b and c are now one connected group, though a = c was never written.'}[s.equation]),
             step('stack.extend', plan=1, tone='info', title=lambda s: f'{eq990(s.equation)}: visit {letter990(s.node)}', say=walk990),
             step('if node in seen', plan=1, tone='info', where=lambda s: s._branch, title=lambda s: f'{letter990(s.node)} was already visited',
                  say=lambda s: f'{letter990(s.node)} is on the to-visit list a second time. Its lines were followed before, so drop it.'),
             step('if node==b:return False', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Reached {letter990(s.b)}: contradiction',
                  say=lambda s: f'The lines lead from {s.equation[0]} to {s.equation[3]}, so they must be equal, but {eq990(s.equation)} says otherwise. No assignment works.')],
      facts=lambda s: [] if s._phase != 'step' else lettered990(s, 'a', 'b') if s.equation[1] == '=' else [('a', 'hidden', 'info'), *lettered990(s, 'node', 'b')],
      outro='The answer is no. Every inequality started a fresh walk over the same lines, repeating work when there are many of them.')

def root990(parent, v):
    while parent[v] != v: v = parent[v]
    return v

def view990f(s):
    parent = s.parent or list(range(26))
    edges = [(v, parent[v]) for v in range(5) if parent[v] != v]
    mark = {v: 'info' for v in range(5) if parent[v] == v}
    cm, emark = {}, {}
    eqs = s._args['equations']
    if s._phase == 'step':
        e = s.equation; a, b = pair990(e); cm[eqs.index(e)] = 'active'
        mark.update({a: 'active', b: 'active'})
        if e[1] == '!': mark[root990(parent, a)] = mark[root990(parent, b)] = 'bad' if root990(parent, a) == root990(parent, b) else 'good'
    if s._phase == 'start': mark = {}
    if s._phase == 'end': mark = {0: 'bad', 2: 'bad'}; cm = {eqs.index('c!=a'): 'bad'}
    return [graph('Groups · an arrow points to the parent letter', range(5), edges, directed=True, pos=POS990, names={i: letter990(i) for i in range(5)},
                  sub={v: 'leader' for v in range(5) if parent[v] == v and s._phase != 'start'}, mark=mark, edge_mark=emark, height=220),
            eqchips(s, cm)]

def union990(s):
    return {'a==b': 'Every letter starts as its own group. Make the leader of a point to b: the two now share one leader.',
            'd==e': 'A second group forms: d points to e. Nothing connects it to the first.',
            'b==c': 'The leader of b is b itself. Point it to c, and a follows along without being touched.'}[s.equation]

def check990(s):
    a, b = pair990(s.equation)
    ra, rb = letter990(root990(s.parent, a)), letter990(root990(s.parent, b))
    moved = [v for v in range(5) if s._prev.parent and s._prev.parent[v] != s.parent[v]]
    short = f' The lookup also re-pointed {letter990(moved[0])} straight at {letter990(s.parent[moved[0]])}.' if moved else ''
    if ra != rb: return f'Follow arrows to the leaders: {letter990(a)} leads to {ra}, {letter990(b)} to {rb}. Different groups, so they may differ.' + short
    return f'{letter990(a)} and {letter990(b)} both lead to {ra}: one group, so they must be equal. That contradicts {eq990(s.equation)}.'

scene(990, 'fast', view=view990f, start='for equation in equations', gap=gap990,
      plan=['Merge the two groups of each equality', 'Each group is known by one leader', 'An inequality inside one group fails'],
      intro='The only question is whether two letters are in the same group. Store that directly: each letter points towards a leader, and merging groups adds one arrow.',
      steps=[step('parent[find(a)]=find(b)', plan=0, tone='good', title=lambda s: f'{eq990(s.equation)}: merge', say=union990),
             step('if find(a)==find(b):return False', plan=2, tone=lambda s: 'bad' if root990(s.parent, s.a) == root990(s.parent, s.b) else 'good',
                  title=lambda s: f'Check {eq990(s.equation)}', say=check990)],
      facts=lambda s: lettered990(s, 'a', 'b') if s._phase == 'step' else [],
      outro='The answer is no. Each test only followed a few arrows to two leaders instead of walking the whole group again.')

# ---------------------------------------------------------------- 1376 Time Needed to Inform All Employees
example(1376, {'n': 7, 'headID': 0, 'manager': [-1, 0, 0, 1, 1, 2, 5], 'informTime': [2, 3, 1, 0, 0, 6, 0]}, 9)

def org1376(s, mark, label):
    man, inf = s._args['manager'], s._args['informTime']
    order = [0, 1, 2, 3, 4, 5, 6]
    return nary(label, [(i, None if man[i] < 0 else man[i], f'#{i} · {inf[i]}m', mark.get(i, 'plain')) for i in order])

def up1376(s, e):
    out = [e]
    while s._args['manager'][out[-1]] != -1: out.append(s._args['manager'][out[-1]])
    return out

LABEL1376 = 'Company · #person · minutes to tell own reports'

def view1376b(s):
    mark = {}
    if s._phase == 'step':
        path = up1376(s, s.employee)
        mark = {v: 'info' for v in path[1:]}; mark[s.employee] = 'active'
        if s._sub == 'climb': mark[s.current] = 'alt'
    if s._phase == 'end': mark = {v: 'good' for v in up1376(s, 6)}
    return [org1376(s, mark, LABEL1376)]

def walk1376(s):
    path = up1376(s, s.employee)
    if len(path) == 1: return 'This is the head, who knows the news at minute 0. There is no chain above to add up.'
    m, best = s.minutes, s._prev.best or 0
    chain_ = ', then '.join(f'#{v}' for v in path[1:])
    text = f'Above #{s.employee} sits {chain_}. ' if len(path) > 2 else f'Only #{path[1]} is above #{s.employee}. '
    if m > best: return text + f'The news needs {m} minutes to arrive, the longest wait so far.'
    return text + f'The news arrives at minute {m}, no later than the record of {best}.'

scene(1376, 'brute', view=view1376b, start='for employee',
      plan=['Pick an employee', 'Add the times of every manager above', 'Keep the longest total'],
      intro='The head has news. Each manager needs some minutes to tell direct reports, all at once. Everyone is informed when the slowest chain finishes, so measure every chain.',
      steps=[step('current=boss', plan=1, tone='move', expand=lambda s: ['climb'], title=lambda s: f'#{s.employee}: climb to #{s.current}',
                  calc=lambda s: f'minutes = {s.minutes}',
                  say=lambda s: f'#{s.current} needs {s._args["informTime"][s.current]} minute' + ('' if s._args["informTime"][s.current] == 1 else 's') + f' to pass the news down towards #{s.employee}. Total so far: {s.minutes}.'),
             step('best=max', plan=lambda s: 2 if s.minutes > (s._prev.best or 0) else 1, tone=lambda s: 'good' if s.minutes > (s._prev.best or 0) else 'info',
                  title=lambda s: f'Employee #{s.employee} hears at minute {s.minutes}',
                  calc=lambda s: ' + '.join(str(s._args['informTime'][v]) for v in up1376(s, s.employee)[1:]) + f' = {s.minutes}' if len(up1376(s, s.employee)) > 2 else None,
                  say=walk1376)],
      outro=lambda s: f'{s._result} minutes. The time of #0 was added again for every single person below: shared parts of the chains are recomputed each time.')

def view1376f(s):
    mark = {}
    stack_ = []
    if s._phase == 'step':
        done, p = [], s
        while p is not None and p._phase == 'step': done.append(p.employee); p = p._prev
        stack_ = list(s.stack) + [(r, s.minutes + s._args['informTime'][s.employee]) for r in s.reports[s.employee]]
        mark = {v: 'done' for v in done}; mark.update({e: 'info' for e, _ in stack_}); mark[s.employee] = 'active'
    if s._phase == 'end': mark = {v: 'good' for v in up1376(s, 6)}
    return [org1376(s, mark, LABEL1376),
            stack('Waiting: who, at what minute', stack_, show=lambda x: f'#{x[0]} at {x[1]}')]

def down1376(s):
    e, m = s.employee, s.minutes
    reports, t = s.reports[e], s._args['informTime'][e]
    if not reports: 
        best = s._prev.best or 0
        if m > best: return f'#{e} has no reports, so this chain ends here. At minute {m} it is the longest one seen.'
        return f'#{e} has no reports. Its chain ends at minute {m}, which does not beat {best}.'
    who = listed([f'#{r}' for r in reports])
    if m == 0: return f'The head starts at minute 0 and needs {t} minutes, so {who} hear at minute {t}. That total is passed down, never re-added.'
    return f'#{e} heard at minute {m} and needs {t} more, so {who} ' + ('hears' if len(reports) == 1 else 'hear') + f' at minute {m + t}.'

def gap1376(s):
    if any(line.startswith('for employee') for line, _ in s._gap): return 'First, each person was filed under their manager, so every manager has a list of reports.'
    return 'The reports were put on the stack one at a time, each with the same arrival minute.'

scene(1376, 'fast', view=view1376f, start='while stack', gap=gap1376,
      plan=['Start at the head with minute 0', 'Hand each report its arrival minute', 'The latest arrival is the answer'],
      intro='A report hears exactly when the manager heard, plus the manager\'s own delay. So carry that running total down the tree and add each delay only once.',
      steps=[step('best=max(best,minutes)', plan=lambda s: 1 if s.reports[s.employee] else 2, tone=lambda s: 'move' if s.reports[s.employee] else ('good' if s.minutes > (s._prev.best or 0) else 'info'),
                  title=lambda s: f'#{s.employee} hears at minute {s.minutes}', say=down1376)],
      facts=lambda s: [('stack', count_d(len(s.stack) + len(s.reports[s.employee])), 'alt')] if s._phase == 'step' else [],
      outro=lambda s: f'{s._result} minutes, along the chain #0, #2, #5, #6. Each person was handled once, because a manager\'s total is computed a single time and reused.')

# ---------------------------------------------------------------- 1514 Path with Maximum Probability
example(1514, {'n': 5, 'edges': [[3, 4], [2, 3], [2, 4], [1, 3], [1, 2], [0, 2], [0, 1]], 'succProb': [0.5, 0.75, 0.25, 0.25, 0.5, 0.25, 0.75], 'start_node': 0, 'end_node': 4}, 0.140625)
POS1514 = {0: (.02, .5), 1: (.3, .06), 2: (.34, .94), 3: (.72, .2), 4: (.98, .8)}

def net1514(s, label, mark, emark, best, ptr=()):
    a = s._args
    return graph(label, range(a['n']), [(u, v, p) for (u, v), p in zip(a['edges'], a['succProb'])], pos=POS1514, mark=mark, edge_mark=emark,
                 sub={i: fmt(float(x)) for i, x in enumerate(best)}, height=290, ptr=list(ptr))

def direction(s):
    """Which way the edge just improved: the end whose value equals the other times p."""
    old = s._prev.best or [1.0, 0, 0, 0, 0]
    return (s.a, s.b) if s.best[s.b] != old[s.b] else (s.b, s.a)

def view1514brute(s):
    best = s.best or [1.0, 0.0, 0.0, 0.0, 0.0]
    mark, emark = {4: 'alt'}, {}
    if s._phase == 'step' and s.probability is not None and s._prev is not None:
        old = s._prev.best or [1.0, 0, 0, 0, 0]
        if old != best:
            src, dst = direction(s); mark.update({src: 'info', dst: 'good'}); emark[s.a, s.b] = 'good'
        else:
            mark.update({s.a: 'info', s.b: 'info'}); emark[s.a, s.b] = 'active'
    if s._phase == 'end': mark = {v: 'good' for v in range(5)}; emark = {e: 'good' for e in ((0, 1), (1, 2), (2, 3), (3, 4))}
    return [net1514(s, 'Line = success chance · beside node = best so far', mark, emark, best, [('a', s.a, 'active'), ('b', s.b, 'active')] if s._phase == 'step' else ())]

def relax1514(s):
    u, v = direction(s); old = s._prev.best or [1.0, 0, 0, 0, 0]
    new, was = fmt(s.best[v]), old[v]
    if was == 0: return f'{v} had no route yet. Going through {u} works with chance {new}. Chances along a path multiply.'
    return f'A longer route through {u} succeeds with {new}, better than the {fmt(was)} held by {v}.' + (' Anything built on the old value is now out of date.' if v != 4 else '')

calc1514 = lambda s: f'{fmt(s.best[direction(s)[0]])} × {fmt(s.probability)} = {fmt(s.best[direction(s)[1]])}'

def fresh1514(s):
    p = s._prev
    return (p.a, p.b, p['_']) != (s.a, s.b, s['_'])

def same1514(s):
    a, b, p, k = s.a, s.b, s.probability, s['_'] + 1
    x, y = s.best[a], s.best[b]
    if not x and not y: return f'Pass {k}: neither {a} nor {b} has a route yet, so this line has nothing to offer.'
    hi, lo = (a, b) if x >= y else (b, a)
    return f'Pass {k}: going through {hi} offers {lo} only {fmt(s.best[hi] * p)}, no better than its {fmt(s.best[lo])}. The other direction does not help either.'

scene(1514, 'brute', view=view1514brute, start='for _ in range',
      plan=['Look at every line in turn', 'Improve an end if going through helps', 'Repeat: at most one pass fewer than there are nodes'],
      intro='Find the most reliable route from 0 to 4. A route succeeds only if every line on it does, so its chances multiply. Keep improving estimates, pass after pass.',
      steps=[step('best[b]=best[a]*probability', plan=1, tone='good', title=lambda s: f'Pass {s["_"] + 1}: improve node {direction(s)[1]}', calc=calc1514, say=relax1514),
             step('best[a]=best[b]*probability', plan=1, tone='good', title=lambda s: f'Pass {s["_"] + 1}: improve node {direction(s)[1]}', calc=calc1514, say=relax1514),
             step('if best[b]*probability>best[a]', plan=0, tone='info', where=lambda s: not s._branch and fresh1514(s),
                  title=lambda s: f'Pass {s["_"] + 1}: line {s.a}–{s.b} changes nothing', say=same1514)],
      outro=lambda s: f'The best chance is {s._result} (shown rounded to {fmt(s._result)}), along 0, 1, 2, 3, 4. 4 passes over all 7 lines were run, mostly re-checking lines that could not help.')

def view1514f(s):
    best = s.best or [1.0, 0.0, 0.0, 0.0, 0.0]
    mark, emark, heap_ = {4: 'alt'}, {}, []
    if s._phase == 'step':
        done = {p.node for p in chain1514(s) if p.node is not None}
        mark.update({v: 'done' for v in done})
        heap_ = sorted([(-a, b) for a, b in s.heap], reverse=True)
        mark[s.node] = 'active'
        if s._sub == 'keep':
            mark[s.neighbor] = 'bad'; emark[s.node, s.neighbor] = 'bad'
        elif s.neighbor is not None and s._vars.get('candidate') is not None and s._branch is None:
            mark[s.neighbor] = 'good'; emark[s.node, s.neighbor] = 'good'
    if s._phase == 'end': mark = {v: 'good' for v in range(5)}; emark = {e: 'good' for e in ((0, 1), (1, 2), (2, 3), (3, 4))}
    return [net1514(s, 'Line = success chance · beside node = best so far', mark, emark, best, () if s._phase != 'step' else [('node', s.node, 'active')] + ([('neighbor', s.neighbor, 'info')] if emark else [])),
            chips('Waiting, most likely first', [f'node {v}: {fmt(p)}' for p, v in heap_])]

def chain1514(s):
    out, p = [], s
    while p is not None and p._phase == 'step': out.append(p); p = p._prev
    return out

def pop1514(s):
    p, v = s.probability, s.node
    if s._branch: return f'This entry says {fmt(p)}, but node {v} has since improved to {fmt(s.best[v])}. It is out of date, so throw it away.'
    if v == 4: return f'Node 4 is now the most likely entry waiting. Every other route is already no better, and more lines can only lower a chance.'
    if v == 0: return 'The start succeeds with chance 1. Always expand the most likely waiting node: its value can never be beaten later.'
    return f'Node {v} is the most likely one waiting, at {fmt(p)}. Any other way in would pass through something weaker, so this value is final.'

def push1514(s):
    u, v = s.node, s.neighbor
    old = s._prev.best[v]
    if old == 0: return f'First route to {v}: multiply the chance of reaching {u} by the chance of this line. The result joins the waiting list.'
    return f'Going through {u} lifts {v} from {fmt(old)} to {fmt(s.candidate)}. The old entry stays in the list and will be ignored later.'

scene(1514, 'fast', view=view1514f, start='while heap',
      gap=lambda s: 'First, each line was noted at both of its ends, with its chance.',
      plan=['Take the most likely waiting node', 'Offer its neighbours a route through it', 'Stop when the target is taken'],
      intro='Multiplying by a chance never raises a value. So the most likely unfinished node is already as good as it can get: settle nodes in that order.',
      steps=[step('if probability<best[node]:continue', plan=lambda s: 2 if s.node == 4 else 0, tone=lambda s: 'bad' if s._branch else ('good' if s.node == 4 else 'info'),
                  title=lambda s: f'Out-of-date entry for node {s.node}' if s._branch else f'Take node {s.node}', say=pop1514),
             step('if candidate>best[neighbor]', plan=1, tone='info', where=lambda s: not s._branch, expand=lambda s: ['keep'],
                  title=lambda s: f'No gain for node {s.neighbor}',
                  say=lambda s: f'Through {s.node}, node {s.neighbor} would get {fmt(s.candidate)}. It already has {fmt(s.best[s.neighbor])}, so nothing is added to the list.'),
             step('heapq.heappush', plan=1, tone='move', title=lambda s: f'Better route to node {s.neighbor}',
                  calc=lambda s: f'{fmt(s.probability)} × {fmt(s.candidate / s.probability)} = {fmt(s.candidate)}', say=push1514)],
      facts=lambda s: [('negative', 'hidden', 'info'), ('graph', 'hidden', 'info'), ('edge_probability', 'hidden', 'info'), ('best', 'hidden', 'info')],
      outro=lambda s: f'{s._result} (shown rounded to {fmt(s._result)}), along 0, 1, 2, 3, 4. The longest route wins because its lines are strong, and the search stopped as soon as node 4 was taken.')
