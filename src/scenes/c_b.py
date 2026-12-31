"""C. Trees & Graphs, Group B."""
from scene import *

# ---------------------------------------------------------------- shared helpers
def ids_under(n):
    return [] if n is None else [n.id] + ids_under(n.left) + ids_under(n.right)

def calls_named(s, name):
    return [c for c in s._calls if c.name == name]

def lineage(s, call=None):
    """The chain of calls that leads to ``call``, outermost first."""
    by, out = {c.id: c for c in s._calls}, []
    c = call or s._call
    while c is not None:
        out.append(c); c = by.get(c.parent)
    return out[::-1]

def listed(values):
    values = [str(fmt(v)) for v in values]
    return values[0] if len(values) == 1 else ', '.join(values[:-1]) + ' and ' + values[-1] if values else 'nothing'

def at_cell(p):
    return f'row {p[0]}, column {p[1]}'

def passes(s, start):
    """Variables of the undrawn passes of loops beginning with ``start``."""
    return [v for loop, v in s._gap if loop.startswith(start)]

def inside(name, where):
    """Only while the loop over ``name`` runs, not when a flag is first set before it."""
    return lambda s: name not in s._stale and where(s)

def near(p, rows, cols):
    r, c = p
    return [(a, b) for a, b in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if 0 <= a < rows and 0 <= b < cols]

# ---------------------------------------------------------------- 94 Binary Tree Inorder Traversal
def done94(s):
    return [c for c in calls_named(s, 'inorderTraversal') if c.done and c.args['root'] is not None]

def after94(node):
    return after94(node.left) + after94(node.right) + [node] if node else []
def view94b(s):
    cur = s._call.args['root'] if s._phase == 'step' else None
    finished = {c.args['root'].id for c in done94(s)}
    if cur is not None and s._ret is not None: finished.add(cur.id)
    if s._phase == 'end': finished = set(ids_under(s._init.root))
    order = {n.id: k for k, n in enumerate(after94(s._init.root))}  # the order in which the calls return
    rows = [[c.args['root'].val, fmt(c.ret)] for c in sorted(done94(s), key=lambda c: order[c.args['root'].id])]
    if cur is not None and s._ret is not None: rows.append([cur.val, fmt(s._ret)])
    if s._phase == 'end': rows = [[s._init.root.val, fmt(s._result)]]
    return [tree('Tree (green = subtree already listed)', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={**{i: 'done' for i in finished}, **({cur.id: 'active'} if cur else {})}),
            chips('Returned so far (node: its list)', [f'{n}: {l}' for n, l in rows], mark={len(rows) - 1: 'info'} if rows and s._phase == 'step' else {}, empty='nothing has returned yet')]
def built_say94(s):
    node, a, b = s._call.args['root'], s.left, s.right
    if not a and not b: return f'{node.val} has no children, so its whole answer is just itself.'
    if not a: return f'There is nothing on the left of {node.val}, so {node.val} leads, followed by {fmt(b)} from the right.'
    if not b: return f'{fmt(a)} from the left goes first, then {node.val}. There is no right side.'
    return f'Left list {fmt(a)}, then {node.val} itself, then right list {fmt(b)}. That order is what "inorder" means.'
scene(94, 'brute', view=view94b,
      plan=['Get the full list for the left subtree', 'Get the full list for the right subtree', 'Join: left list, this node, right list'],
      intro='Inorder means: everything on the left, then the node, then everything on the right. The direct way asks each subtree for its own list and glues the lists together.',
      steps=[step('left=inorderTraversal', plan=0, tone='info', where=lambda s: bool(s.left),
                  title=lambda s: f'Left side of {s._call.args["root"].val} came back', calc=lambda s: f'left list = {fmt(s.left)}',
                  say=lambda s: f'{s._call.args["root"].val} cannot be written yet: its left list goes in front of it. Now the right side is needed.' if s._call.args['root'].right else f'{s._call.args["root"].val} has no right child, so it only needs to be added after this list.'),
             step('return left+', plan=2, tone='good', title=lambda s: f'Subtree of {s._call.args["root"].val} is listed',
                  calc=lambda s: ' + '.join([fmt(s.left), f'[{s._call.args["root"].val}]', fmt(s.right)]) + f' = {fmt(s._ret)}', say=built_say94)],
      outro=lambda s: f'The root returns {fmt(s._result)}. It is correct, but each level copies the lists below it again, so deep values are copied many times.')

def view94f(s):
    step_ = s._phase == 'step'
    waiting = list(s.stack or [])
    got = list(s.answer or [])
    cur = s.node if step_ else None
    done = {n for n in ids_under(s._init.root) if s._nodes[n].val in got}
    return [tree('Tree (blue = waiting, green = visited)', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={**{i: 'done' for i in done}, **{n.id: 'info' for n in waiting}, **({cur.id: 'active'} if cur else {})}),
            chips('Visit order (the answer)', got, mark={len(got) - 1: 'good'} if got and step_ else {}),
            stack('Waiting for their left side', waiting, show=lambda n: n.val)]
def push_say94(s):
    v = s.node.val
    if s.node.left: return f'{v} comes after everything under {s.node.left.val}, so park {v} on the stack and go left.'
    return f'{v} has no left child, so nothing comes before it. It will be taken straight back.'
def visit_say94(s):
    v = s.answer[-1]
    n = next(x for x in (s._nodes[i] for i in ids_under(s._init.root)) if x.val == v)
    if n.right: return f'The left side of {v} is done, so {v} is next in order. Then its right subtree, starting at {n.right.val}, must be listed.'
    if s.stack: return f'{v} has no right child. The next in order is its nearest waiting ancestor, {s.stack[-1].val}, on top of the stack.'
    return f'{v} has no right child and nothing is waiting, so the walk is over.'
scene(94, 'fast', view=view94f, start='while node or stack',
      plan=['Go left as far as possible, stacking each node', 'Take the top node and record it', 'Then repeat inside its right subtree'],
      intro='Recursion is really a stack of nodes waiting for their left side to finish. Keep that stack yourself and write each value straight into one answer list.',
      steps=[step('stack.append', plan=0, tone='move', title=lambda s: f'Park {s.node.val} and look left', say=push_say94),
             step('answer.append', plan=1, tone='good', title=lambda s: f'Record {s.answer[-1]}',
                  calc=lambda s: f'answer = {fmt(s.answer)}', say=visit_say94)],
      outro=lambda s: f'Order {fmt(s._result)}. Each node was stacked once and written once, with no lists copied.')

# ---------------------------------------------------------------- 733 Flood Fill
SIDES733 = 'Pixel colors'
def picture733(s, label, marks, image=None, arrows=None):
    return grid(label, image if image is not None else s.image, mark=marks, arrows=arrows)

def view733b(s):
    start = (s._args['sr'], s._args['sc'])
    sel = set(s.selected or ())
    mark = {p: 'info' for p in sel}
    arrows = []
    added = s._phase == 'step' and s._kind733 == 'add'
    if added:
        p = (s.row, s.col); mark[p] = 'active'
        source = next(q for q in near(p, len(s.image), len(s.image[0])) if q in sel)
        arrows = [(source, p, 'active')]
    if s._phase == 'step' and s._kind733 == 'pass' and not s._branch: mark.update({p: 'bad' for p in left733(s)})
    if s._phase == 'start': mark = {start: 'active'}
    if s._phase == 'end': mark = {p: 'good' for p in sel}
    return [picture733(s, 'The image (blue = chosen for the region)', mark, arrows=arrows)]
def add_say733(s):
    p, sel = (s.row, s.col), set(s.selected)
    q = next(q for q in near(p, len(s.image), len(s.image[0])) if q in sel)
    start = (s._args['sr'], s._args['sc'])
    if q == start: return f'It has color {s.original} and shares a side with the start cell, so it belongs to the region.'
    if len(sel) > 5: return f'It touches the cell at {at_cell(q)}, which joined after the last scan had already gone past this corner. This is why one scan is not enough.'
    return f'Color {s.original}, and it touches the cell at {at_cell(q)}, which only just joined. The region grows from its newest cells too.'
def kind733(name):
    def where(s):
        s.__dict__['_kind733'] = name
        return True
    return where
def pass733(s):
    """Scan number, counted from the frames that closed a scan."""
    n, p = 1, s._prev
    while p is not None:
        n += p._kind733 == 'pass'; p = p._prev
    return n
def end_pass733(s):
    if s.row is None: return False
    s.__dict__['_kind733'] = 'pass'
    return True
def left733(s):
    g, sel = s.image, set(s.selected)
    return [(r, c) for r in range(len(g)) for c in range(len(g[0])) if g[r][c] == s.original and (r, c) not in sel]
def pass_say733(s):
    if s._branch: return f'This scan grew the region to {len(s.selected)} cells. A newly added cell may have neighbors the scan had already passed, so scan the whole image again.'
    rest = left733(s)
    note = f' The {s.original} at {at_cell(rest[0])} touches it only at a corner, so it stays out.' if rest else ''
    return f'A full scan added nothing, so the region is complete.' + note
def gap733(s):
    g, o = s.image, s._init.image
    cells = [(r, c) for r in range(len(o)) for c in range(len(o[0]))]
    prev = s._prev
    low = cells.index((prev.row, prev.col)) + 1 if prev._kind733 == 'add' else 0
    high = cells.index((s.row, s.col)) if s._kind733 == 'add' else len(cells)
    if not passes(s, 'for col') or low >= high: return ''
    chosen = set(prev.selected or ()) | ({(prev.row, prev.col)} if prev._kind733 == 'add' else set())
    skipped = cells[low:high]
    other = [p for p in skipped if o[p[0]][p[1]] != s.original]
    inside = [p for p in skipped if p in chosen]
    apart = [p for p in skipped if p not in other and p not in inside]
    names = lambda ps: ' '.join(f'({r},{c})' for r, c in ps)
    parts = [f'{label} {names(ps)}' for label, ps in (('already chosen', inside), ('other color', other), ('not touching yet', apart)) if ps]
    return 'Also scanned: ' + '; '.join(parts) + '.'
scene(733, 'brute', view=view733b, start='while changed',
      plan=['Scan every cell of the image', 'Add a cell of the same color that touches the region', 'Scan again until nothing is added', 'Paint the whole region'],
      intro=lambda s: f'Repaint the start cell and everything joined to it, side by side, with the same color {s.original}. The direct way: keep scanning the image and adding cells that touch the region.',
      steps=[step('changed=True', plan=1, tone='info', where=inside('row', kind733('add')), title=lambda s: f'Add the cell at {at_cell((s.row, s.col))}',
                  calc=lambda s: f'region size {len(s.selected)}',
                  say=add_say733),
             step('while changed', plan=2, tone=lambda s: 'move' if s._branch else 'good', where=end_pass733,
                  title=lambda s: f'Scan {pass733(s)} finished', say=pass_say733),
             step('return image', plan=3, tone='good', before=True, where=kind733('paint'),
                  title=lambda s: f'Paint {len(s.selected)} cells with color {s._args["color"]}',
                  say='Painting is left to the end, so the old color stays readable while the region is being collected.')],
      gap=gap733,
      routine={'for row,col in selected': 'writes the new color into the collected cells; the Paint step says how many and shows them'},
      outro=lambda s: 'The region is painted. Every scan re-read all cells, including ones settled long ago; a long winding region would need many scans.')

def view733f(s):
    step_ = s._phase == 'step'
    wait = list(s.stack or []) if step_ else []
    start = (s._args['sr'], s._args['sc'])
    g, o = s.image, s._init.image
    painted = [(r, c) for r in range(len(g)) for c in range(len(g[0])) if g[r][c] != o[r][c]]
    mark = {p: 'done' for p in painted}
    mark.update({p: 'info' for p in wait})
    arrows = []
    here = (s.row, s.col) if step_ and s.row is not None else None
    if here: mark[here] = 'active'
    if step_ and s._kind733 == 'paint':
        mark[s.r, s.c] = 'good'; arrows = [(here, (s.r, s.c), 'good')]
    if s._phase == 'start': mark = {start: 'active'}
    if s._phase == 'end': mark = {p: 'good' for p in painted}
    return [picture733(s, 'The image, repainted in place', mark, arrows=arrows),
            stack('Painted, neighbors not checked', wait, show=lambda p: f'row {p[0]}, col {p[1]}')]
def around733(s):
    """What the four sides of the popped cell look like right now."""
    g = s.image
    cells = near((s.row, s.col), len(g), len(g[0]))
    fresh = [p for p in cells if g[p[0]][p[1]] == s.original]
    return fresh, cells
def pop_say733(s):
    fresh, cells = around733(s)
    if fresh: return f'{len(fresh)} of its {len(cells)} neighbors still {"has" if len(fresh) == 1 else "have"} color {s.original}. Each one belongs to the region.'
    off = sum(1 for r, c in cells if s.image[r][c] == s._args['color'])
    return f'Nothing new at {at_cell((s.row, s.col))}: ' + (f'{off} neighbor{"s are" if off != 1 else " is"} already painted' + (' and the rest have another color.' if off < len(cells) else '.') if off else 'no neighbor shares the old color.')
def seed733(s):
    s.__dict__['_kind733'] = 'seed'
    return True
scene(733, 'fast', view=view733f, start='stack=[',
      plan=['Paint the start cell and stack it', 'Take a cell and check its four sides', 'Paint a matching neighbor at once and stack it'],
      intro='Only cells next to the region can ever join it. So remember which painted cells still need their neighbors checked, and never look anywhere else.',
      steps=[step('image[sr][sc]=color', plan=0, tone='move', where=seed733, title=lambda s: f'Paint the start cell {s._args["color"]}',
                  say='The new color also works as the "visited" mark: a painted cell no longer matches the old color, so it is never added twice.'),
             step('row,col=stack.pop()', plan=1, tone='info', where=kind733('pop'), title=lambda s: f'Check around {at_cell((s.row, s.col))}', say=pop_say733),
             step('stack.append((r,c))', plan=2, tone='good', where=kind733('paint'), title=lambda s: f'Paint {at_cell((s.r, s.c))}',
                  say=lambda s: f'It had color {s.original} and touches {at_cell((s.row, s.col))}. Painted now, checked later.')],
      routine={'for r,c in ((row-1': 'checking the sides of one popped cell; the Check around step counts all its neighbors'},
      outro='The stack is empty, so the region is complete. Each region cell was taken once and looked at only its four sides.')

# ---------------------------------------------------------------- 110 Balanced Binary Tree
# Left and right look equal at the root, yet node 3 deeper down leans heavily to one side.
example(110, {'root': [1, 2, 3, 4, 5, None, 6, 7, None, None, None, None, 8]}, False)
def ht110(n): return 0 if n is None else 1 + max(ht110(n.left), ht110(n.right))
def measured110(s):
    """Heights found by the walk the current node needs."""
    cur = check110(s) if s._phase == 'step' else None
    side = [] if cur is None else [cur.left] if s._kind110 == 'left' else [cur.left, cur.right]
    return {i: ht110(s._nodes[i]) for n in side for i in ids_under(n)}
def walks110(s):
    """How many times each node has been visited by the height function."""
    out = {}
    for c in calls_named(s, 'height'):
        n = c.args['node']
        if n is not None: out[n.id] = out.get(n.id, 0) + 1
    return out
def check110(s):
    return next((c.args['node'] for c in reversed(lineage(s)) if c.name == 'check'), None)
def judged110(s):
    """Nodes already judged, as {id: balanced here}."""
    out, p = {}, s
    while p is not None:
        if p._kind110 == 'verdict': out.setdefault(p._at110[0], p._at110[1])
        p = p._prev
    return out
def left110(s):
    s.__dict__['_kind110'] = 'left'
    return s.node.left is not None or s.node.right is not None
def verdict110(s):
    s.__dict__.update(_kind110='verdict', _at110=(s.node.id, abs(s.left - s.right) <= 1))
    return True
def view110b(s):
    step_ = s._phase == 'step'
    cur = check110(s) if step_ else None
    marks = {i: 'done' if ok else 'bad' for i, ok in judged110(s).items()}
    if step_:
        side = [cur.left] if s._kind110 == 'left' else [cur.left, cur.right]
        marks.update({i: 'info' for n in side for i in ids_under(n)})
        marks[cur.id] = 'active' if s._kind110 == 'left' else 'good' if abs(s.left - s.right) <= 1 else 'bad'
    if s._phase == 'end': marks = {i: 'done' if ok else 'bad' for i, ok in judged110(s._prev).items()}
    return [tree('Blue: measured for this node, height below', s._init.root, ptr=[('judging', cur, 'active')] if cur else [],
                 mark=marks, sub=measured110(s))]
def verdict_say110(s):
    v, a, b = s.node.val, s.left, s.right
    if abs(a - b) > 1: return f'{v} has height {a} on the left and {b} on the right, {abs(a - b)} apart. One such node is enough to fail the whole tree.'
    if a == 0 and b == 0: return f'{v} is a leaf: nothing on either side, so it cannot lean.'
    return f'The sides of {v} differ by {abs(a - b)}, which is allowed. That says nothing about the nodes below, so each child must be judged too.'
scene(110, 'brute', view=view110b,
      plan=['Measure the left height', 'Measure the right height and compare', 'Repeat the same test at every child'],
      intro='Balanced means that at every node the two sides differ in height by at most 1. The direct way: visit each node and measure both of its subtrees from scratch.',
      steps=[step('left=height(node.left)', plan=0, tone='info', where=left110, title=lambda s: f'Judge node {s.node.val}: left height is {s.left}',
                  say=lambda s: f'Every node under the left of {s.node.val} was walked just to get this one number.' if s.left > 1 else (f'The left side of {s.node.val} is a single node, so its height is 1.' if s.left else f'{s.node.val} has no left child, so that side has height 0.')),
             step('right=height(node.right)', plan=1, tone=lambda s: 'good' if abs(s.left - s.right) <= 1 else 'bad', where=verdict110,
                  title=lambda s: f'Node {s.node.val}: ' + ('balanced here' if abs(s.left - s.right) <= 1 else 'too uneven'),
                  calc=lambda s: f'heights {s.left} and {s.right}', say=verdict_say110)],
      outro=lambda s: f'Not balanced. The height walks visited {sum(walks110(s).values())} nodes in a tree of {len(ids_under(s._init.root))}, because lower nodes were measured again for every ancestor.')

def heights110(s):
    out = {c.args['node'].id: c.ret for c in calls_named(s, 'height') if c.done and c.args['node'] is not None}
    if s._phase == 'step' and s._call.args.get('node') is not None and s._ret is not None: out[s._call.args['node'].id] = s._ret
    return out
def view110f(s):
    cur = s._call.args.get('node') if s._phase == 'step' else None
    got = heights110(s._prev if s._phase == 'end' else s)
    return [tree('Under each node: the height it reports (−1 = uneven)', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={**{i: 'bad' if h == -1 else 'done' for i, h in got.items()}, **({cur.id: 'bad' if s._ret == -1 else 'active'} if cur else {})},
                 sub=got)]
def good_say110(s):
    n, a, b = s._call.args['node'], s.left, s.right
    if a == 0 and b == 0: return f'{n.val} is a leaf, so it reports 1 to its parent.'
    return f'{a} and {b} differ by at most 1, so {n.val} is fine. It adds itself to the taller side and reports {s._ret}.'
def fail_say110(s):
    n, a, b = s._call.args['node'], s.left, s.right
    if b == -1: return f'The right side of {n.val} already failed. The −1 is passed straight up: no height at {n.val} matters any more.'
    return f'{n.val} sees {a} on the left and {b} on the right. It reports −1 instead of a height, a signal that the tree has failed.'
scene(110, 'fast', view=view110f,
      plan=['Ask both children for their height', 'Sides differ by more than 1: report −1', 'Otherwise report the taller side + 1'],
      intro='The repeated measuring can go. Work from the bottom up: each node tells its parent its height once, and uses −1 to say "something below me is uneven".',
      steps=[step('return1+max', plan=2, tone='good', title=lambda s: f'Node {s._call.args["node"].val} reports height {s._ret}',
                  calc=lambda s: f'1 + max({s.left}, {s.right}) = {s._ret}', say=good_say110),
             step('return-1', plan=1, tone='bad', title=lambda s: f'Node {s._call.args["node"].val} reports −1',
                  calc=lambda s: f'left {fmt(s.left)}, right {fmt(s.right)}', say=fail_say110)],
      outro=lambda s: f'Not balanced. Each node was measured exactly once, with the verdict carried up alongside the height.')

# ---------------------------------------------------------------- 112 Path Sum
example(112, {'root': [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], 'targetSum': 26}, True)
plus112 = lambda values: ' + '.join(fmt(v) for v in values)
def leaf112(n): return n is not None and n.left is None and n.right is None
def tried112(s):
    """Leaves already judged, as {id: matched}."""
    out = {c.args['node'].id: c.ret for c in calls_named(s, 'visit') if c.done and leaf112(c.args['node'])}
    return out
def base112(s):
    cur = s._call.args.get('node') if s._phase == 'step' else None
    on = [c.args['node'] for c in lineage(s) if c.name == 'visit' and c.args['node'] is not None] if s._phase == 'step' else []
    marks = {i: 'good' if ok else 'bad' for i, ok in tried112(s).items()}
    marks.update({n.id: 'info' for n in on})
    if cur: marks[cur.id] = 'active'
    if s._phase == 'end':
        marks = {i: 'bad' for i, ok in tried112(s._prev).items() if not ok}
        marks.update({i: 'good' for i in s._prev._path112})
    if s._phase == 'step': s.__dict__['_path112'] = [n.id for n in on]
    return cur, on, marks
def non_leaf112(s): return s.node is not None and not leaf112(s.node)
def judge112(s, total, ok):
    s.__dict__['_path112'] = [c.args['node'].id for c in lineage(s) if c.name == 'visit']
    return True
def view112b(s):
    cur, on, marks = base112(s)
    if cur and leaf112(cur): marks[cur.id] = 'good' if sum(s.path) == s.targetSum else 'bad'
    vals = [n.val for n in on] if s._phase == 'step' else [s._nodes[i].val for i in s._prev._path112] if s._phase == 'end' else []
    return [tree('Tree (green or red = a finished leaf)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks),
            chips('Path from the root to here', vals)]
def walk_say112(s):
    n = s._call.args['node']
    if len(s.path) == 1: return f'Every path starts at the root. Collect the values on the way down and add them up once a leaf is reached.'
    kids = [c.val for c in (n.left, n.right) if c]
    return f'The sum so far is {sum(s.path)}. {n.val} still has a child, so the path is not finished: only a leaf can end it. Go on to {kids[0]}.'
scene(112, 'brute', view=view112b,
      plan=['Walk down, keeping the values on the path', 'At a leaf, add up the whole path', 'Wrong sum? Back up and try another leaf'],
      intro=lambda s: f'Is there a path from the root down to a leaf whose values add to {s._args["targetSum"]}? The direct way: keep the whole path and add it up at each leaf.',
      steps=[step('path=path+', plan=0, tone='info', where=non_leaf112, title=lambda s: f'Step down to {s.node.val}', calc=lambda s: f'path {fmt(s.path)}', say=walk_say112),
             step('return sum(path)==targetSum', plan=lambda s: 1, before=True, tone=lambda s: 'good' if sum(s.path) == s.targetSum else 'bad',
                  title=lambda s: f'Leaf {s.node.val}: ' + ('the sum matches' if sum(s.path) == s.targetSum else 'wrong sum'),
                  calc=lambda s: f'{plus112(s.path)} = {sum(s.path)}',
                  say=lambda s: f'That is exactly {s.targetSum}, and it ends at a leaf. One such path is enough, so stop searching.' if sum(s.path) == s.targetSum else f'{sum(s.path)} is {"over" if sum(s.path) > s.targetSum else "short of"} {s.targetSum}. Drop {s.node.val} and try the next branch.')],
      outro='A matching path exists. But every leaf added its whole path again, repeating the sum of the shared upper part.')

def view112f(s):
    cur, on, marks = base112(s)
    if cur and leaf112(cur) and s.remaining == 0: marks[cur.id] = 'good'
    elif cur and leaf112(cur) and s._kind112 == 'leaf': marks[cur.id] = 'bad'
    need, left = {}, s._args['targetSum']
    for n in on:
        left -= n.val; need[n.id] = left
    if s._phase == 'end':
        left = s._args['targetSum']
        for i in s._prev._path112:
            left -= s._nodes[i].val; need[i] = left
    return [tree('Under each path node: the sum still needed below it', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks, sub=need)]
def down_say112(s):
    n = s._call.args['node']
    before = s._call.args['remaining']
    if len(lineage(s)) == 2: return f'Instead of adding values up, take them away from the target. The {n.val} at the root leaves {s.remaining} for the rest of the path.'
    if s.remaining < 0: return f'Now {fmt(s.remaining)} is needed. Values below could be negative in general, so the walk still has to reach a leaf.'
    return f'This node uses {n.val} of the {before} still needed. Whatever is below only has to supply {s.remaining}.'
def leaf_kind112(s):
    s.__dict__['_kind112'] = 'leaf'
    return True
scene(112, 'fast', view=view112f,
      plan=['Subtract this node from what is still needed', 'At a leaf, check that nothing is left', 'Wrong leaf? Back up and try another'],
      intro='No need to keep the path or add it up again. Pass one number down: how much is still missing. At a leaf it must be exactly zero.',
      steps=[step('remaining-=node.val', plan=0, tone='info', where=lambda s: not leaf112(s.node), title=lambda s: f'At {s.node.val}: {fmt(s.remaining)} still needed',
                  calc=lambda s: f'{s._call.args["remaining"]} − {s.node.val} = {fmt(s.remaining)}', say=down_say112),
             step('return remaining==0', plan=1, before=True, where=leaf_kind112, tone=lambda s: 'good' if s.remaining == 0 else 'bad',
                  title=lambda s: f'Leaf {s.node.val}: ' + ('nothing left over' if s.remaining == 0 else f'{fmt(s.remaining)} left over'),
                  calc=lambda s: f'{s._call.args["remaining"]} − {s.node.val} = {fmt(s.remaining)}',
                  say=lambda s: 'Nothing is missing and the path ends at a leaf: the answer is yes.' if s.remaining == 0 else (f'This leaf overshoots by {-s.remaining}. Return and try another branch.' if s.remaining < 0 else f'This leaf is {s.remaining} short and there is nowhere further down to go. Return and try another branch.'))],
      outro='A matching path exists. Each node did one subtraction, and nothing but that single number was carried down.')

# ---------------------------------------------------------------- 226 Invert Binary Tree
def fresh226(s):
    old = set(ids_under(s._init.root))
    return [n for i, n in s._nodes.items() if i not in old]
def view226b(s):
    new = fresh226(s)
    child = {c.id for n in new for c in (n.left, n.right) if c is not None}
    tops = [n for n in new if n.id not in child]
    step_ = s._phase == 'step'
    src = s._call.args['root'] if step_ else None
    cur = s.result if step_ else None
    marks = {n.id: 'done' for n in new}
    if cur is not None: marks[cur.id] = 'active'
    if s._phase == 'end': marks = {n.id: 'good' for n in new}
    return [tree('Original, never changed (orange = being copied)', s._init.root, mark={src.id: 'active'} if src else {}),
            tree('Mirror being built', None, roots=tops, mark=marks)]
def copy_say226(s):
    r = s.root
    if not r.left and not r.right: return f'{r.val} is a leaf: its copy has no children to fill in.'
    return f'A new {r.val}. Its left child will be built from the original right child, {r.right.val if r.right else "nothing"}: that swap is the mirroring.'
scene(226, 'brute', view=view226b,
      plan=['Make a new node with the same value', 'Its left side = mirror of the original right', 'Its right side = mirror of the original left'],
      intro='To mirror a tree, swap left and right at every node. One direct way leaves the original alone and builds a second tree with every pair of children crossed over.',
      steps=[step('result=TreeNode', plan=0, tone='info', title=lambda s: f'Create a copy of {s.root.val}', say=copy_say226),
             step('result.left=invertTree', plan=1, tone='move', where=lambda s: s.result.left is not None, title=lambda s: f'Hang {s.result.left.val} on the left of {s.root.val}',
                  say=lambda s: f'The finished mirror of the right subtree of {s.root.val} now sits on the left.'),
             step('result.right=invertTree', plan=2, tone='good', where=lambda s: s.result.right is not None, title=lambda s: f'Hang {s.result.right.val} on the right of {s.root.val}',
                  say=lambda s: f'The mirror of the left subtree goes on the right, so the subtree of {s.root.val} is complete.')],
      outro='The second tree is an exact mirror. It works, but it allocates a new node for every original one.')

def view226f(s):
    root = s._nodes[s._init.root.id]
    step_ = s._phase == 'step'
    cur = s._call.args['root'] if step_ else None
    done = {c.args['root'].id for c in calls_named(s, 'invertTree') if c.done and c.args['root'] is not None}
    marks = {i: 'done' for i in done}
    if cur:
        here = s._nodes[cur.id]
        marks[cur.id] = 'active'
        if s._kind226 == 'swap': marks.update({c.id: 'info' for c in (here.left, here.right) if c is not None})
        else: marks.update({i: 'good' for i in ids_under(here)})
    if s._phase == 'end': marks = {i: 'good' for i in ids_under(root)}
    return [tree('The same tree, rearranged in place', root, ptr=[('here', cur, 'active')] if cur else [], mark=marks)]
def first_leaf226(s):
    r = s.root
    if r.left or r.right:
        s.__dict__['_kind226'] = 'swap'
        return True
    p, seen = s._prev, False
    while p is not None:
        seen = seen or p._kind226 == 'leaf'; p = p._prev
    s.__dict__['_kind226'] = 'leaf'
    return not seen
def kind226(s):
    s.__dict__['_kind226'] = 'sub'
    return s.root.left is not None
def swap_say226(s):
    r = s.root
    if not r.left and not r.right: return f'{r.val} is a leaf: swapping two empty sides changes nothing. The other leaves behave the same way.'
    a, b = r.left.val if r.left else 'nothing', r.right.val if r.right else 'nothing'
    moved = ' The whole subtree under each child moves with it.' if (r.left and (r.left.left or r.left.right)) else ''
    return f'{a} is now on the left and {b} on the right of {r.val}.' + (moved or f' Below {r.val} there is nothing else to carry along.')
scene(226, 'fast', view=view226f,
      plan=['Swap the two children of this node', 'Do the same inside each child', 'Return once both sides are done'],
      intro='No second tree is needed. A mirror image only means every node has its two children exchanged, so exchange them where they are.',
      steps=[step('root.left,root.right=', plan=0, tone='move', where=first_leaf226, title=lambda s: f'Swap the children of {s.root.val}', say=swap_say226),
             step('return root', plan=2, tone='good', where=kind226, title=lambda s: f'Everything under {s.root.val} is mirrored',
                  say=lambda s: f'Both sides of the root {s.root.val} are done, so the entire tree is now its own mirror image.' if s._call.id == 0 else f'Both children of {s.root.val} have been handled. Nothing inside this subtree needs touching again.')],
      outro='Every node swapped once, in the original tree. No new nodes; the only memory is the chain of calls, as deep as the tree.')

# ---------------------------------------------------------------- 572 Subtree of Another Tree
# The first 4 has an extra node deep below, so it nearly matches; the second 4 matches exactly.
example(572, {'root': [3, 4, 4, 1, 2, 1, 2, None, None, 0], 'subRoot': [4, 1, 2]}, True)
def attempt572(s):
    chain_ = lineage(s)
    return next((c for c in reversed(chain_) if c.name == 'search'), None)
def compared572(s):
    return sum(1 for c in calls_named(s, 'equal') if c.args['a'] is not None and c.args['b'] is not None)
def fresh572(s):
    """First arrival at a comparison, not a return to it after comparing children."""
    return not any(c.parent == s._call.id for c in s._calls)
def view572b(s):
    step_ = s._phase == 'step'
    marks, sub_marks, under = {}, {}, {}
    if step_:
        start = attempt572(s)
        under = {start.args['node'].id: 'start'}
        for c in calls_named(s, 'equal'):
            a, b = c.args['a'], c.args['b']
            if c.id > start.id and a is not None and b is not None and a.val == b.val:
                marks[a.id] = 'good'; sub_marks[b.id] = 'good'
        a, b = s._call.args['a'], s._call.args['b']
        tone = 'active' if a is not None and b is not None and a.val == b.val else 'bad'
        if a is not None: marks[a.id] = tone
        if b is not None: sub_marks[b.id] = tone
    if s._phase == 'end':
        hit = next(c.args['node'] for c in calls_named(s, 'search') if c.ret and s._nodes[c.args['node'].id].val == s._init.subRoot.val)
        marks = {i: 'good' for i in ids_under(hit)}; sub_marks = {i: 'good' for i in ids_under(s._init.subRoot)}
    return [tree('Big tree (green = agrees so far)', s._init.root, mark=marks, sub=under),
            tree('Pattern to find', s._init.subRoot, mark=sub_marks, side=True)]
def differ_say572(s):
    a, b = s.a, s.b
    start = attempt572(s).args['node']
    if a == start: return f'The tops already differ, so {a.val} cannot be where the pattern starts.'
    return f'The match that began at {start.val} breaks here, so abandon that start.'
def cmp_say572(s):
    start = attempt572(s).args['node']
    if s.a == start: return f'The tops agree. Now compare the left sides, then the right.'
    if s.a.left is None and s.a.right is None and s.b.left is None and s.b.right is None: return f'Both {s.a.val} nodes are leaves, so this branch is fully matched.'
    return f'{s.a.val} matches; its children are next.'
def shape_say572(s):
    if s.a is not None: return f'The tree has an extra node, {s.a.val}, where the pattern has nothing. So this start fails.'
    return f'The pattern expects {s.b.val} here, but the tree has no node. This start fails.'
scene(572, 'brute', view=view572b,
      plan=['Choose a node of the big tree as the start', 'Compare both trees node by node', 'Any difference: try the next start'],
      intro='A subtree is a node plus everything below it. Try each node as the start and compare node by node.',
      steps=[step('return a.val==b.val', plan=1, before=True, where=fresh572, tone=lambda s: 'info' if s.a.val == s.b.val else 'bad',
                  title=lambda s: f'{s.a.val} and {s.b.val}: ' + ('same' if s.a.val == s.b.val else 'different'),
                  say=lambda s: cmp_say572(s) if s.a.val == s.b.val else differ_say572(s)),
             step('return a is b', plan=2, before=True, tone='bad', where=lambda s: (s.a is None) != (s.b is None),
                  title='The shapes differ', say=shape_say572)],
      outro='Found. Every node of the big tree may have to be tried as a start, and each try compares again from the top.')

mark572 = lambda t: '#' if t is None else t
def head572(s, seen=0, matched=0):
    s.__dict__.update(_seen572=seen, _matched572=matched)
    return True
def build572(name):
    def where(s):
        s.__dict__['_build572'] = name
        return head572(s)
    return where
def table572(s):
    if s.index is None: return False
    return build572('table')(s)
def scan572(s):
    seen = (s._prev._seen572 or 0) + 1
    s.__dict__['_build572'] = 'scan'
    return head572(s, seen, s.matched)
def drawn572(label, root, sub, mark):
    """Both trees in one low drawing with hand-spaced columns, keyed by the path from each root."""
    big = {'': .32, 'L': .12, 'R': .52, 'LL': .04, 'LR': .2, 'RL': .44, 'RR': .6, 'LRL': .12}
    small = {'': .87, 'L': .78, 'R': .96}
    nodes, edges, pos = [], [], {}
    def walk(n, path, columns):
        nodes.append(n)
        pos[n.id] = (columns[path], len(path) / 3)
        for side, c in (('L', n.left), ('R', n.right)):
            if c is not None:
                edges.append((n.id, c.id))
                walk(c, path + side, columns)
    walk(root, '', big)
    walk(sub, '', small)
    return graph(label, [n.id for n in nodes], edges, pos=pos, height=194, names={n.id: n.val for n in nodes}, mark=mark)

def view572f(s):
    end = s._phase == 'end'
    q = s._prev if end else s
    built = q._build572
    text = [mark572(t) for t in (q.text or [])] if built else []
    pattern = [mark572(t) for t in (q.pattern or [])] if built in ('pattern', 'table', 'scan') else []
    seen, matched = (q._seen572 or 0), (q._matched572 or 0)
    marks, ptr, pmarks, pptr = {}, [], {}, []
    if built == 'scan':
        marks = {i: 'good' for i in range(seen - matched, seen)}
        if not matched: marks = {seen - 1: 'bad'}
        ptr = [] if end else [('read', seen - 1, 'active')]
        pmarks = {i: 'good' for i in range(matched)}
        if matched < len(pattern): pptr = [('needs', matched, 'active')]
    heads = None
    if built in ('table', 'scan') or s._build572 == 'table':
        heads = list(q.prefix)
    root, sub = s._init.root, s._init.subRoot
    shape = lambda n: None if n is None else (n.val, shape(n.left), shape(n.right))
    def find(n):
        if n is None or shape(n) == shape(sub): return n
        return find(n.left) or find(n.right)
    found = {i: 'good' for i in ids_under(find(root)) + ids_under(sub)} if end else {}
    return [drawn572('Big tree (left), pattern (right)', root, sub, found),
            array('Big tree as text (# = empty)', text, mark=marks, ptr=ptr, small=True, index=False),
            array('Pattern (below: fallback length)', pattern, mark=pmarks, ptr=pptr, small=True, heads=heads or [''] * len(pattern))]
def scan_title572(s):
    t = mark572(s.token)
    if s.matched == len(s.pattern): return f'"{t}" completes the pattern'
    if s.matched > s._prev._matched572: return f'"{t}" fits: {s.matched} of {len(s.pattern)} matched'
    if s._prev._matched572: return f'"{t}" breaks the match'
    return f'"{t}" cannot start the pattern'
def scan_say572(s):
    t, i, before = mark572(s.token), s._seen572, s._prev._matched572 or 0
    if s.matched == len(s.pattern): return 'Every item of the pattern appeared in a row, so the pattern tree sits inside the big tree.'
    if s.matched > before:
        if s.matched == 1: return f'Item {i} is 4, the first item of the pattern. A possible copy of the pattern starts here.'
        return f'The pattern next needed "{t}" and item {i} supplies it. {len(s.pattern) - s.matched} left to match.'
    if before:
        return f'After {before} matches the pattern needed "{mark572(s.pattern[before])}" but item {i} is "{t}". The table says restart at 0, without rereading.'
    return f'Item {i} is "{t}", and the pattern begins with 4. Move on.'
scene(572, 'fast', view=view572f,
      plan=['Write both trees as text, marking empty children', 'Note where the pattern repeats its own start', 'Read the big text once, tracking the match'],
      intro='Write both trees as text. Then find one text inside the other.',
      steps=[step('serialize(root,text)', plan=0, tone='move', where=build572('text'), title='Write out the big tree',
                  say='Each node is written before its children. The "#" marks matter: without them, different shapes could give the same text.'),
             step('serialize(subRoot,pattern)', plan=0, tone='move', where=build572('pattern'), title='Write out the pattern the same way',
                  say='Now the question is whether these items appear next to each other, in order, somewhere in the big text.'),
             step('matched=0', plan=1, tone='info', where=table572, title='Look for repeats inside the pattern',
                  say=lambda s: 'If the pattern repeated its own beginning, a failed match could continue from there. It never does, so every number is 0.' if not any(s.prefix) else 'For each position, record how much of the pattern start is repeated there, so a failed match can resume instead of restarting.'),
             step('if matched==len(pattern)', plan=2, where=scan572, tone=lambda s: 'good' if s.matched > s._prev._matched572 else 'bad' if s._prev._matched572 else 'info',
                  title=scan_title572, say=scan_say572)],
      routine={'for index in range(1,len(pattern))': 'fills the fallback table; the Look for repeats step shows and describes the whole table',
               'while matched and token!=pattern[matched]': 'uses the fallback table on the current item; the mismatch frame names the old match and where it resets'},
      facts=lambda s: [('token', '# (empty)' if s.token is None else s.token, 'info')] if s._phase == 'step' and s._build572 == 'scan' else [],
      outro='Found. After writing each tree once, the big text was read a single time, and the pointer in it never moved back.')

# ---------------------------------------------------------------- 102 Binary Tree Level Order Traversal
example(102, {'root': [3, 9, 20, 4, None, 15, 7]}, [[3], [9, 20], [4, 15, 7]])
def levels102(s): return [f'level {i}: {fmt(x)}' for i, x in enumerate(s.answer or [])]
def view102b(s):
    step_ = s._phase == 'step'
    root = s._init.root
    cur, on, target = None, [], None
    if step_ and s._kind102 == 'take':
        chain_ = [c.args['node'] for c in lineage(s) if c.name == 'collect']
        cur, on = chain_[-1], chain_[:-1]
    got = [] if not step_ else list(s.level or [])
    marks = {i: 'done' for i in ids_under(root) if any(s._nodes[i].val in lv for lv in s.answer or [])}
    marks.update({i: 'good' for i in ids_under(root) if s._nodes[i].val in got})
    marks.update({n.id: 'alt' for n in on})
    if step_ and s._kind102 == 'pass':
        row = [root]
        for _ in range(s.depth): row = [c for n in row for c in (n.left, n.right) if c is not None]
        marks.update({n.id: 'info' for n in row})
    if cur: marks[cur.id] = 'active'
    return [tree('Tree (blue = wanted this pass, purple = passed through)', root, ptr=[('collect', cur, 'active')] if cur else [], mark=marks),
            chips('Level being collected', got, mark={len(got) - 1: 'good'} if got and s._kind102 == 'take' else {}),
            chips('Answer', levels102(s))]
def kind102(name):
    def where(s):
        s.__dict__['_kind102'] = name
        return True
    return where
visits102 = lambda s: sum(1 for c in calls_named(s, 'collect') if c.args['node'] is not None)
def take_say102(s):
    on = [c.args['node'].val for c in lineage(s) if c.name == 'collect'][:-1]
    v = s._call.args['node'].val
    if not on: return 'The first pass wants level 0, which is just the root.'
    return f'To get down to {v}, this pass had to walk through {listed(on)} again, though {"it was" if len(on) == 1 else "they were"} already listed.'
scene(102, 'brute', view=view102b, start='for depth',
      plan=['Start a pass for the next level', 'Walk down from the root to that depth', 'Save the level'],
      intro='List the tree one level at a time, left to right. The direct way: find the tree height, then for each level walk down from the root and pick up only the nodes at that depth.',
      steps=[step('level=[]', plan=0, tone='move', where=kind102('pass'), title=lambda s: f'Pass for level {s.depth}',
                  say=lambda s: f'The tree is {ht110(s._init.root)} levels deep, so it takes {ht110(s._init.root)} passes. The first one wants only level 0.' if s.depth == 0 else f'Level {s.depth} is {s.depth} step{"s" if s.depth != 1 else ""} below the root. Nothing from the last pass was kept, so start at the top again.'),
             step('level.append(node.val)', plan=1, tone='good', where=kind102('take'), title=lambda s: f'Pick up {s.level[-1]}', say=take_say102),
             step('answer.append(level)', plan=2, tone='info', where=kind102('save'), title=lambda s: f'Level {len(s.answer) - 1} is {fmt(s.answer[-1])}',
                  say=lambda s: f'Left children were walked before right ones, so {listed(s.answer[-1])} {"is" if len(s.answer[-1]) == 1 else "are"} in left-to-right order.')],
      facts=lambda s: [('depth', len(s.answer), 'info')] if s._kind102 == 'take' else [],
      outro=lambda s: f'Every level started again from the root. A tall, thin tree would revisit its top nodes on every single pass.')

def view102f(s):
    step_ = s._phase == 'step'
    wait = [n for n in s.queue or []]
    cur = s.node if step_ and s._kind102 == 'take' else None
    done = [v for lv in s.answer or [] for v in lv] + list(s.level or [] if step_ else [])
    marks = {i: 'done' for i in ids_under(s._init.root) if s._nodes[i].val in done}
    marks.update({n.id: 'info' for n in wait})
    if cur: marks[cur.id] = 'active'
    got = list(s.level or []) if step_ and s._kind102 != 'pass' else []
    return [tree('Tree (blue = in the queue)', s._init.root, ptr=[('taken', cur, 'active')] if cur else [], mark=marks),
            queue('Queue (next to be taken is in front)', wait, show=lambda n: n.val, mark={i: 'active' for i in range(len(wait))} if step_ and s._kind102 == 'pass' else {}),
            chips('Level being collected, then the answer', levels102(s) + ([f'now: {fmt(got)}'] if got and s._kind102 == 'take' else []))]
def pass_say102(s):
    n = len(s.queue)
    if n == 1: return 'The queue holds only the root: that is level 0. Count it now, and take exactly that many.'
    return f'Everything waiting right now, {listed([x.val for x in s.queue])}, is one level. Take exactly these {n}; children added meanwhile wait behind them.'
def node_say102(s):
    kids = [c.val for c in (s.node.left, s.node.right) if c]
    if kids: return f'Its {"children" if len(kids) > 1 else "child"} {listed(kids)} {"join" if len(kids) > 1 else "joins"} the back of the queue, to be read in the next round.'
    return f'{s.node.val} is a leaf, so nothing new joins the queue.'
scene(102, 'fast', view=view102f, start='while queue',
      plan=['Count the queue: that is one whole level', 'Take a node, record it, queue its children', 'Save the finished level'],
      intro='Instead of walking down again for every level, remember who comes next. A queue serves nodes in the order found: all of one level before any of the next.',
      steps=[step('level=[]', plan=0, tone='move', where=kind102('pass'), title=lambda s: f'Level {len(s.answer)} is {len(s.queue)} node' + ('s' if len(s.queue) != 1 else ''), say=pass_say102),
             step('if node.right:', plan=1, tone='good', where=kind102('take'), title=lambda s: f'Take {s.node.val} from the front', say=node_say102),
             step('answer.append(level)', plan=2, tone='info', where=kind102('save'), title=lambda s: f'Save level {fmt(s.answer[-1])}',
                  say=lambda s: f'The counted nodes are used up. What is left in the queue, {listed([x.val for x in s.queue])}, is the next level.' if s.queue else 'The counted nodes are used up and the queue is empty: the tree is finished.')],
      outro='Every node entered and left the queue once, however deep the tree is.')

# ---------------------------------------------------------------- 235 Lowest Common Ancestor of a BST
# The targets sit four levels down, so the walk has to drop several whole branches to reach them.
example(235, {'root': [20, 10, 30, 5, 15, None, None, None, None, 12, 18, 11, 13], 'p': 11, 'q': 13}, 12)
def targets235(s): return [('p', s._init.p, 'alt'), ('q', s._init.q, 'alt')]
def reports235(s):
    out = {c.args['root'].id: c.ret for c in calls_named(s, 'lowestCommonAncestor') if c.done and c.args['root'] is not None}
    if s._phase == 'step' and s._ret is not None or s._phase == 'step' and s._kind235 == 'pass':
        out[s._call.args['root'].id] = s._ret
    return out
def tag235(name):
    def where(s):
        if s._call.args['root'] is None: return False
        s.__dict__['_kind235'] = name
        return True
    return where
def view235b(s):
    cur = s._call.args['root'] if s._phase == 'step' else None
    got = reports235(s._prev if s._phase == 'end' else s)
    marks = {i: 'info' if v is not None else 'done' for i, v in got.items()}
    if cur: marks[cur.id] = 'active'
    if s._phase == 'end': marks[s._ret.id] = 'good'
    return [tree('Under a node: what it passed up (– = nothing)', s._init.root,
                 ptr=targets235(s) + ([('here', cur, 'active')] if cur else []), mark=marks,
                 sub={i: fmt(v.val) if v is not None else '–' for i, v in got.items()})]
def is_target235(s):
    return s._call.args['root'].val in (s._init.p.val, s._init.q.val)
def found_say235(s):
    r = s._call.args['root']
    if is_target235(s): return f'{r.val} is one of the two targets, so it reports itself. If the other were below it, {r.val} would be the answer anyway.'
    return f'One target came up from the left and one from the right. {r.val} is the lowest node that has both beneath it, so it reports itself.'
def pass_say235(s):
    r = s._call.args['root']
    if s._ret is None:
        return f'{r.val} is a leaf and not a target.' if not r.left and not r.right else f'Neither side of {r.val} found a target, so it has nothing to report.'
    if s._ret.val == s._init.p.val or s._ret.val == s._init.q.val: return f'Only one side of {r.val} found something, the target {s._ret.val}. Pass it up.'
    return f'{s._ret.val}, already known to hold both targets, is simply carried up past {r.val}.'
scene(235, 'brute', view=view235b,
      plan=['Search both subtrees for the two targets', 'A target reports itself', 'Hits from both sides: this node is the answer', 'One hit or none: pass it up'],
      intro=lambda s: f'Find the lowest node that has both {s._args["p"]} and {s._args["q"]} under it (a node counts as under itself). This method works on any binary tree: it searches everywhere and combines the reports.',
      steps=[step('return root', plan=lambda s: 1 if is_target235(s) else 2, tone='good', where=tag235('found'),
                  title=lambda s: f'Found target {s._call.args["root"].val}' if is_target235(s) else f'Both sides hit at {s._call.args["root"].val}', say=found_say235),
             step('return left or right', plan=3, tone=lambda s: 'move' if s._ret is not None else 'info', where=tag235('pass'),
                  title=lambda s: f'{s._call.args["root"].val} passes up {s._ret.val}' if s._ret is not None else f'{s._call.args["root"].val} reports nothing', say=pass_say235)],
      outro=lambda s: f'The answer is {s._result}. All {len(ids_under(s._init.root))} nodes were candidates for the search, because the ordering of the values was never used.')

def parents235(root):
    out, todo = {}, [root]
    while todo:
        n = todo.pop()
        for c in (n.left, n.right):
            if c is not None: out[c.id] = n; todo.append(c)
    return out
def view235f(s):
    root = s._init.root
    node = s.node if s.node is not None else root
    path, up, n = [], parents235(root), node
    while n.id in up: n = up[n.id]; path.append(n.id)
    alive = set(ids_under(node))
    marks = {i: 'dim' for i in ids_under(root) if i not in alive and i not in path}
    marks.update({i: 'done' for i in path})
    marks[node.id] = 'good' if s._phase == 'end' or s._kind235 == 'split' else 'active'
    return [tree('Binary search tree (faded = ruled out)', root,
                 ptr=targets235(s) + [('here', node, marks[node.id])], mark=marks)]
def move235(side):
    def where(s):
        s.__dict__['_kind235'] = side
        return True
    return where
def before235(s): return parents235(s._init.root)[s.node.id]
def left_say235(s):
    p, q, was = s.p.val, s.q.val, before235(s)
    dropped = f' {was.val} and its whole right side are ruled out.' if was.right else f' {was.val} is ruled out.'
    return f'{p} and {q} are both smaller than {was.val}, and smaller values live on the left.' + dropped
def right_say235(s):
    was = before235(s)
    return f'Both targets are bigger than {was.val}, so both lie to the right. {was.val} and everything on its left can be ignored.'
def split_say235(s):
    p, q, v = s.p.val, s.q.val, s.node.val
    if min(p, q) < v < max(p, q): return f'{min(p, q)} is below {v} and {max(p, q)} is above it: they part ways here. No lower node can contain both, so {v} is the answer.'
    return f'{v} is itself one of the targets, so no lower node can contain both. {v} is the answer.'
scene(235, 'fast', view=view235f, start='while node',
      plan=['Both targets smaller: go left', 'Both targets bigger: go right', 'Otherwise they split here: answer'],
      intro='In a binary search tree everything on the left is smaller and everything on the right is bigger. So the two values alone say which way the answer lies, with no searching.',
      steps=[step('node=node.left', plan=0, tone='move', where=move235('left'), title=lambda s: f'Go left, to {s.node.val}', calc=lambda s: f'{s.p.val} < {before235(s).val} and {s.q.val} < {before235(s).val}', say=left_say235),
             step('node=node.right', plan=1, tone='move', where=move235('right'), title=lambda s: f'Go right, to {s.node.val}', calc=lambda s: f'{s.p.val} > {before235(s).val} and {s.q.val} > {before235(s).val}', say=right_say235),
             step('return node', plan=2, tone='good', where=move235('split'), title=lambda s: f'The paths split at {s.node.val}', say=split_say235)],
      outro=lambda s: f'The answer is {s._result}. Only one path from the root was walked, and everything off that path was ignored.')

# ---------------------------------------------------------------- 547 Number of Provinces
# Three groups of different shapes: a chain 0-2-4, a pair 1-5 and city 3 on its own.
example(547, {'isConnected': [[1, 0, 1, 0, 0, 0], [0, 1, 0, 0, 0, 1], [1, 0, 1, 0, 1, 0], [0, 0, 0, 1, 0, 0], [0, 0, 1, 0, 1, 0], [0, 1, 0, 0, 0, 1]]}, 3)
POS547 = {0: (.05, .12), 2: (.3, .9), 4: (.55, .12), 1: (.74, .9), 5: (.98, .62), 3: (.84, .08)}
TINTS547 = ['info', 'alt', 'pink']
def roads547(s):
    m = s._args['isConnected']
    return [(a, b) for a in range(len(m)) for b in range(a + 1, len(m)) if m[a][b]]
def groups547(s):
    """City groups in the order they were opened, up to this frame."""
    out, p = [], s
    seq = []
    while p is not None: seq.append(p); p = p._prev
    for q in seq[::-1]:
        for city, group in q._joined547 or []:
            while len(out) <= group: out.append([])
            if city not in out[group]: out[group].append(city)
    return out
def graph547(s, active=None, road=None, row=None, done=()):
    marks, under = {}, {}
    for k, cities in enumerate(groups547(s)):
        for c in cities: marks[c] = TINTS547[k]; under[c] = f'group {k + 1}'
    if active is not None: marks[active] = 'active'
    marks.update({c: 'good' for c in done})
    m = s._args['isConnected']
    cells, shown = {}, [''] * len(m)
    if row is not None:
        shown = m[row]
        cells = {c: 'info' if c == row else 'active' for c in range(len(m)) if m[row][c]}
        if road: cells[road[1] if road[0] == row else road[0]] = 'good'
    return [graph('Cities and direct connections', range(len(m)), roads547(s), pos=POS547, height=170, mark=marks, sub=under,
                  edge_mark={road: 'good'} if road else {}),
            array('One row of the input matrix, per city (1 = linked)', shown, mark=cells, heads=range(len(m)))]
def joined547(s, *cities):
    s.__dict__['_joined547'] = [(c, s.provinces - 1) for c in cities]
def open_b547(s):
    joined547(s, *s.component); s.__dict__['_kind547'] = 'open'; return True
def grow547(s):
    joined547(s, *s.component); s.__dict__['_kind547'] = 'grow'; return True
def shut547(s):
    if s._branch or s.component is None: return False
    s.__dict__['_kind547'] = 'shut'; return True
def bridge547(s):
    m = s._args['isConnected']
    return next((city, k) for k in groups547(s._prev)[s.provinces - 1] for city in [s.city] if m[s.city][k])
def miss547(s):
    if s._branch: return False
    s.__dict__.update(_kind547='miss', _joined547=[]); return True
def view547b(s):
    step_ = s._phase == 'step'
    road, active = None, None
    if step_ and s._kind547 == 'grow': active = s.city; road = bridge547(s)[::-1]
    if step_ and s._kind547 == 'miss': active = s.city
    panels = graph547(s, active=active, road=road, row=active)
    if step_ and s._kind547 == 'shut': panels[0] = graph547(s, done=s.component)[0]
    return panels
scene(547, 'brute', view=view547b,
      plan=['Start a group from any unclaimed city', 'Pull in every city connected to a member', 'Repeat until a pass adds nothing'],
      intro='Cities joined directly or through others form one province. The direct way: start a group and keep sweeping all unclaimed cities, pulling in any that touch the group.',
      steps=[step('if any(isConnected', plan=1, tone='bad', where=miss547, title=lambda s: f'City {s.city}: no link to the group',
                  say=lambda s: f'City {s.city} has no direct link to {"city" if len(s.component) == 1 else "cities"} {listed(sorted(s.component))}, the group so far. It stays unclaimed for now.'),
             step('provinces+=1', plan=0, tone='move', where=open_b547, title=lambda s: f'Province {s.provinces} starts at city {min(s.component)}',
                  say=lambda s: f'No earlier group claimed city {min(s.component)}, so it opens a new province.'),
             step('changed=True', plan=1, tone='good', where=inside('city', grow547), title=lambda s: f'City {s.city} joins province {s.provinces}',
                  calc=lambda s: f'city {s.city} is connected to city {bridge547(s)[1]}',
                  say=lambda s: f'A connection to any one member is enough. City {s.city} now counts as a member too.' if len(s.component) == 2 else f'City {s.city} has no direct link to where the group began. It gets in through city {bridge547(s)[1]}.'),
             step('while changed', plan=2, tone='info', where=shut547, title=lambda s: f'Province {s.provinces} is complete',
                  say=lambda s: f'A full sweep of the {len(s.remaining)} unclaimed cit{"y" if len(s.remaining) == 1 else "ies"} found no link to this group.' if s.remaining else f'No city is left unclaimed, so city {min(s.component)} forms the last province.')],
      gap=lambda s: 'The final sweep ran with no unclaimed cities left to compare.' if passes(s, 'while changed') and not s.remaining else '',
      outro=lambda s: f'{s._result} provinces. Each sweep asked every unclaimed city about every member, including pairs already tried in the last sweep.')

def view547f(s):
    step_ = s._phase == 'step'
    road, active, row = None, None, None
    if step_:
        kind = s._kind547
        if kind == 'open': active = s.start
        elif kind == 'take': active = row = s.city
        elif kind == 'push': active = row = s.city; road = (s.city, s.neighbor)
        elif kind == 'skip': active = s.start
    return graph547(s, active=active, road=road, row=row) + [stack('Found, links not read', s.stack or [] if step_ else [], show=lambda c: f'city {c}')]
def open_f547(s):
    joined547(s, s.start); s.__dict__['_kind547'] = 'open'; return True
def take547(s):
    s.__dict__['_kind547'] = 'take'; return True
def push547(s):
    joined547(s, s.neighbor); s.__dict__['_kind547'] = 'push'; return True
def skip547(s):
    if not s._branch: return False
    s.__dict__['_kind547'] = 'skip'; return True
def take_say547(s):
    m = s._args['isConnected']
    fresh = [c for c, x in enumerate(m[s.city]) if x and c not in s.visited]
    old = [c for c, x in enumerate(m[s.city]) if x and c in s.visited and c != s.city]
    if fresh: return f'Row {s.city} of the matrix lists its links. New here: city {listed(fresh)}. Every other entry is 0 or an already found city.'
    if old: return f'Row {s.city} links only to {"city " + listed(old)}, already found. Nothing new.'
    return f'Row {s.city} has a single 1, the city itself. It has no links, so its province is just one city.'
scene(547, 'fast', view=view547f,
      plan=['An unvisited city opens a new province', 'Read one found city\'s row of links', 'Mark and stack every new neighbor', 'Visited cities are skipped'],
      intro='Count one province each time the scan meets a city nobody has reached, then walk its connections immediately so the whole province is marked at once.',
      steps=[step('visited.add(start)', plan=0, tone='move', where=open_f547, title=lambda s: f'Province {s.provinces} starts at city {s.start}',
                  say=lambda s: f'The scan reached city {s.start} and no earlier walk marked it, so it belongs to a province not yet counted.'),
             step('city=stack.pop()', plan=1, tone='info', where=take547, title=lambda s: f'Read the links of city {s.city}', say=take_say547),
             step('stack.append(neighbor)', plan=2, tone='good', where=push547, title=lambda s: f'Reach city {s.neighbor}',
                  say=lambda s: f'Connected to city {s.city} and not seen before. Mark it now, and read its own row later.'),
             step('if start in visited', plan=3, tone='info', where=skip547, title=lambda s: f'Scan reaches city {s.start}: skip',
                  say=lambda s: f'City {s.start} was already marked while walking province {next(k + 1 for k, g in enumerate(groups547(s)) if s.start in g)}, so it adds nothing to the count.')],
      routine={'for neighbor,connected in enumerate': 'reading one row of the matrix; the Read the links step shows the row and describes it'},
      outro=lambda s: f'{s._result} provinces. Each city was stacked once and its row read once, with no repeated sweeps.')

# ---------------------------------------------------------------- 113 Path Sum II
example(113, {'root': [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5], 'targetSum': 22}, [[5, 4, 11, 2], [5, 8, 4, 5]])
def walk113(s):
    return [c.args['node'] for c in lineage(s) if c.name == 'visit' and c.args['node'] is not None]
def saved113(s): return [' → '.join(map(str, p)) for p in s.answer or []]
def leaves113(s):
    """Finished leaf verdicts as {id: matched}, collected frame by frame."""
    out, p = {}, s
    while p is not None:
        if p._leaf113: out.setdefault(*p._leaf113)
        p = p._prev
    return out
def tag113(kind):
    def where(s):
        s.__dict__['_kind113'] = kind
        n = s._call.args['node']
        if kind in ('leaf', 'miss', 'save'):
            if not leaf112(n): return False
            ok = sum(c.val for c in walk113(s)) == s._args['targetSum']
            if kind == 'miss' and ok: return False
            s.__dict__.update(_leaf113=(n.id, ok), _kind113='leaf')
        if kind == 'down': return not leaf112(n)
        return True
    return where
def view113(s, label):
    step_ = s._phase == 'step'
    on = walk113(s) if step_ else []
    if step_ and s._kind113 == 'back': on = on[:-1]
    marks = {i: 'good' if ok else 'bad' for i, ok in leaves113(s).items()}
    marks.update({n.id: 'info' for n in on if n.id not in marks})
    cur = s._call.args['node'] if step_ else None
    if cur is not None and cur.id not in marks: marks[cur.id] = 'active'
    under = {}
    if step_ and s.remaining is not None:
        need = s._args['targetSum']
        for n in on: need -= n.val; under[n.id] = need
    return [tree(label, s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks, sub=under),
            chips('Current path', [n.val for n in on]),
            chips('Matching paths saved', saved113(s), mark={i: 'good' for i in range(len(s.answer or []))}, side=True)]
def judge_title113(s):
    return f'Leaf {s.node.val}: ' + ('a match, save the path' if s._leaf113[1] else 'no match')
scene(113, 'brute', view=lambda s: view113(s, 'Tree (red or green = a finished leaf)'),
      plan=['Walk down, keeping a copy of the path', 'At a leaf, add the whole path up', 'Visit every leaf: all matches are wanted'],
      intro=lambda s: f'Return every root-to-leaf path that adds to {s._args["targetSum"]}. The direct way: give each branch its own copy of the path and add it up at the leaf.',
      steps=[step('path=path+', plan=0, tone='info', where=tag113('down'), title=lambda s: f'Step down to {s.node.val}', calc=lambda s: f'path {fmt(s.path)}',
                  say=lambda s: 'Both branches below will start from their own copy of this path.' if s.node.left and s.node.right else f'{s.node.val} has one child, {(s.node.left or s.node.right).val}. The path cannot stop here, since this is not a leaf.'),
             step('if not node.left and not node.right and sum', plan=1, tone='bad', where=tag113('miss'), title=judge_title113,
                  calc=lambda s: f'{plus112(s.path)} = {sum(s.path)}', say=lambda s: f'{sum(s.path)} is not {s.targetSum}, so this copy of the path is thrown away.'),
             step('answer.append(path)', plan=2, tone='good', where=tag113('save'), title=judge_title113,
                  calc=lambda s: f'{plus112(s.path)} = {sum(s.path)}',
                  say=lambda s: 'Saved. Unlike a yes-or-no question, the search goes on, because other paths may match too.' if len(s.answer) == 1 else f'Saved as match number {len(s.answer)}. It shares only the root with the first one.')],
      outro=lambda s: f'{len(s._result)} paths found. Every step down built a new copy of the path, and every leaf added one up again.')

def left_child113(parent, node): return parent.left is not None and parent.left == node
def back_say113(s):
    on = walk113(s)
    node = on[-1]
    if len(on) == 1: return f'Both sides of the root {node.val} are finished, so the search is over and the path is empty again.'
    parent = on[-2]
    if left_child113(parent, node) and parent.right is not None:
        return f'Remove {node.val}; the path ends at {parent.val} again, ready for its other child, {parent.right.val}.'
    return f'Remove {node.val}. {parent.val} has no more children to try, so the walk will leave it too.'
def down_say113(s):
    need = s.remaining
    if len(walk113(s)) == 1: return f'One shared list holds the path. Alongside it, track what is still needed: {need} after the root.'
    return f'{s.node.val} goes on the shared path. The nodes below it must supply {fmt(need)}.'
scene(113, 'fast', view=lambda s: view113(s, 'Tree (target 22; number below = still needed)'),
      plan=['Add the node to one shared path', 'At a leaf with nothing left, copy the path', 'Explore both children', 'Remove the node on the way back'],
      intro='Keep just one path. Add a node on the way down, take it off on the way back, and copy it only when it is actually a match.',
      steps=[step('remaining-=node.val', plan=0, tone='info', where=tag113('down'), title=lambda s: f'Add {s.node.val} to the path', calc=lambda s: f'still needed: {fmt(s.remaining)}', say=down_say113),
             step('if not node.left and not node.right and remaining==0', plan=1, tone='bad', where=tag113('miss'), title=judge_title113,
                  calc=lambda s: f'still needed: {fmt(s.remaining)}',
                  say=lambda s: f'At this leaf {s.remaining} is still missing.' if s.remaining > 0 else f'This path overshoots the target by {-s.remaining}.'),
             step('answer.append(path[:])', plan=1, tone='good', where=tag113('save'), title=judge_title113, calc=lambda s: f'still needed: {fmt(s.remaining)}',
                  say=lambda s: 'Save a copy, because the shared list will keep changing.' if len(s.answer) == 1 else 'A second exact match. Copy the list again: the two saved paths are independent.'),
             step('path.pop()', plan=3, tone='move', where=tag113('back'), title=lambda s: f'Take {s.node.val} back off', say=back_say113)],
      outro=lambda s: f'{len(s._result)} paths. One list was reused for the whole walk, and it was copied only for the matches.')

# ---------------------------------------------------------------- 114 Flatten Binary Tree to Linked List
def loose114(s):
    """The live tree plus any piece that is currently cut off from the root."""
    nodes = {i: s._nodes[i] for i in ids_under(s._init.root)}
    root = nodes[s._init.root.id]
    reached = set(ids_under(root))
    rest = [n for i, n in nodes.items() if i not in reached]
    held = {c.id for n in rest for c in (n.left, n.right) if c is not None}
    return [root] + [n for n in rest if n.id not in held]
def order114(s):
    return [n.val for n in (s.nodes or [])]
def view114b(s):
    step_ = s._phase == 'step'
    link = step_ and s._kind114 == 'link'
    cur = s.node if step_ else None
    marks = {}
    for i, n in enumerate(s.nodes or []):
        if not link or i <= s.index: marks[n.id] = 'done'
    if cur: marks[cur.id] = 'active'
    if link and s.index + 1 < len(s.nodes): marks[s.nodes[s.index + 1].id] = 'info'
    if s._phase == 'end': marks = {i: 'good' for i in ids_under(s._init.root)}
    cells = {s.index: 'active'} if link else {len(s.nodes) - 1: 'good'} if step_ and s.nodes else {}
    if link and s.index + 1 < len(s.nodes): cells[s.index + 1] = 'info'
    return [tree('The tree being rewired', None, roots=loose114(s), mark=marks),
            array('Saved order (node, then left, then right)', order114(s), mark=cells, index=False)]
def kind114(name):
    def where(s):
        s.__dict__['_kind114'] = name
        return True
    return where
def save_say114(s):
    n = s.node
    if n.left and n.right: return f'Record {n.val}. Next comes its whole left side, starting at {n.left.val}, and only then its right side, starting at {n.right.val}.'
    if n.left or n.right: return f'{n.val} is recorded, and its only child {(n.left or n.right).val} is next.'
    return f'{n.val} is a leaf, so the next one comes from a branch still waiting higher up.' if s.stack else f'{n.val} is a leaf and nothing is waiting: the order is complete.'
def link_say114(s):
    if s.index + 1 == len(s.nodes): return f'{s.node.val} is last, so both of its arrows are cleared.'
    nxt = s.nodes[s.index + 1].val
    old = s._prev._nodes[s.node.id]
    if old.right is not None and old.right.val == nxt and old.left is None: return f'{nxt} is already its right child, so nothing visibly moves here.'
    if s.index == 0: return f'The right arrow of {s.node.val} now points at {nxt} and its left is cleared. The old right branch is cut loose, but the saved list still holds it.'
    return f'{nxt} follows {s.node.val} in the saved order, so it becomes the right child, whatever it was before.'
scene(114, 'brute', view=view114b,
      plan=['Save the nodes in preorder', 'Give each node the next one as right child', 'Clear every left child'],
      intro='Flatten means one chain of right children, in preorder: node, left side, right side. The direct way records that order first and rewires afterwards.',
      steps=[step('nodes.append', plan=0, tone='info', where=kind114('save'), title=lambda s: f'Record {s.node.val}', say=save_say114),
             step('node.right=nodes', plan=1, tone='move', where=kind114('link'),
                  title=lambda s: f'Link {s.node.val} to {s.nodes[s.index + 1].val}' if s.index + 1 < len(s.nodes) else f'End the chain at {s.node.val}', say=link_say114)],
      outro='The tree is now a single chain. It needed a list holding every node, on top of the tree itself.')

def view114f(s):
    step_ = s._phase == 'step'
    root = s._nodes[s._init.root.id]
    cur = s.current if step_ else None
    marks, ptr = {}, []
    n = root
    while cur is not None and n is not None and n.id != cur.id: marks[n.id] = 'done'; n = n.right
    if cur:
        marks[cur.id] = 'active'; ptr = [('current', cur, 'active')]
        if s._kind114 == 'find': marks[s.predecessor.id] = 'alt'; ptr.append(('tail', s.predecessor, 'alt'))
        if s._kind114 == 'splice': marks[s.predecessor.id] = 'good'; ptr.append(('tail', s.predecessor, 'good'))
    if s._phase == 'end': marks = {i: 'good' for i in ids_under(root)}
    return [tree('The tree, rewired in place (green path = finished)', root, ptr=ptr, mark=marks)]
def find114(s):
    if s._branch: return False
    s.__dict__['_kind114'] = 'find'
    return True
def step114(s):
    s.__dict__['_kind114'] = 'move'
    return s.current is not None
def move_say114(s):
    was = s._prev.current if s._prev and s._prev.current is not None else s._init.root
    if s._prev and s._prev._kind114 == 'splice': return f'{was.val} is settled: nothing hangs on its left any more. Move down to {s.current.val}.'
    return f'{was.val} has no left child, so it is already in chain shape. Step right to {s.current.val}.'
def gap114f(s):
    if passes(s, 'while predecessor.right'): return f'The search for the last node went right from {s.current.left.val} to {s.predecessor.val}.'
    return 'Node 6 has no left child either. Stepping right from it leaves the tree, so the walk ends.' if s._phase == 'end' else ''
scene(114, 'fast', view=view114f, start='while current',
      plan=['No left child? Just step right', 'Find the last node of the left subtree', 'Hang the right subtree there, move left side over'],
      intro='In the final order, a node\'s right subtree comes straight after the last node of its left subtree. So hook it on there directly, one node at a time, with no list.',
      steps=[step('while predecessor.right', plan=1, tone='info', where=find114, title=lambda s: f'{s.predecessor.val} ends the left side of {s.current.val}',
                  say=lambda s: f'Follow right children down from {s.current.left.val}. In the final order, {s.current.right.val if s.current.right else "nothing"} must come right after {s.predecessor.val}.'),
             step('current.left=None', plan=2, tone='good', where=kind114('splice'), title=lambda s: f'Splice the left side of {s.current.val} into the chain',
                  say=lambda s: f'The old right subtree now hangs under {s.predecessor.val}. Then the left subtree moves to the right of {s.current.val}, leaving its left empty.'),
             step('current=current.right', plan=0, tone='move', where=step114, title=lambda s: f'Move down to {s.current.val}', say=move_say114)],
      gap=gap114f,
      outro='One chain, with no extra list. The tree was rewired in place, without storing the visiting order.')

# ---------------------------------------------------------------- 399 Evaluate Division
# Two separate families of variables, so one query has no answer even though both names exist.
example(399, {'equations': [['a', 'b'], ['b', 'c'], ['d', 'e']], 'values': [2.0, 4.0, 8.0], 'queries': [['a', 'c'], ['c', 'b'], ['a', 'd'], ['d', 'e'], ['x', 'x']]}, [8.0, 0.25, -1.0, 8.0, -1.0])
POS399 = {'a': (.05, .1), 'b': (.5, .1), 'c': (.95, .1), 'd': (.28, .9), 'e': (.72, .9)}
def graph399(s, mark=None, sub=None, edge=None):
    eq = s._args['equations']
    edges = [(a, b, f'{a}/{b} = {fmt(v)}') for (a, b), v in zip(eq, s._args['values'])]
    return graph('Each line records one equation', list('abcde'), edges, pos=POS399, height=170, mark=mark, sub=sub, edge_mark={edge: 'good'} if edge else {})
def queries399(s, current):
    qs = s._args['queries']
    res = list(s.results or [])
    return ops('Queries and answers', [f'{a} ÷ {b}' for a, b in qs], current=current, results=['−1' if r == -1 else r for r in res] + [None] * (len(qs) - len(res)))
def ratio399(s, start, end):
    todo, seen = [(start, 1.0)], set()
    while todo:
        n, r = todo.pop()
        if n == end: return r
        seen.add(n)
        for (a, b), v in zip(s._args['equations'], s._args['values']):
            if a == n and b not in seen: todo.append((b, r * v))
            if b == n and a not in seen: todo.append((a, r / v))
def view399b(s):
    step_ = s._phase == 'step'
    done = s._kind399 == 'answer'
    cur = len(s.results) - (1 if done else 0) if step_ else None
    marks, under, edge = {}, {}, None
    if step_ and s.start in 'abcde':
        seen = set(s.seen or ())
        if done and s.answer != -1: seen.add(s.end)
        marks = {n: 'info' for n in seen}
        under = {n: f'{s.start}/{n} = {fmt(ratio399(s, s.start, n))}' for n in seen}
        if not done: marks[s.node] = 'active'
        if done and s.answer != -1: marks[s.end] = 'good'
    return [queries399(s, cur), graph399(s, mark=marks, sub=under)]
def visit399(s):
    s.__dict__['_kind399'] = 'visit'
    return True
def answer399(s):
    s.__dict__['_kind399'] = 'answer'
    return True
def visit_say399(s):
    n, st_ = s.node, s.start
    linked = listed([b if a == n else a for a, b in s._args['equations'] if n in (a, b)])
    if n == st_: return f'{st_} divided by itself is 1. This is not {s.end}, so stack every name linked to {n}: {linked}.'
    return f'{st_}/{n} is {fmt(s.ratio)}, multiplied along the way. Still not {s.end}, so stack every name linked to {n}: {linked}.'
def answer_say399(s):
    a, b = s.start, s.end
    if a not in 'abcde': return f'No equation mentions {a}, so nothing is known about it, not even {a}/{b}. The answer is −1.'
    if s.answer == -1: return f'Everything reachable from {a} was visited and {b} is not among them. No chain links the two, so the answer is −1.'
    return f'Reached {b}. The product along the walk is {a}/{b}, because the names in between cancel out.'
def gap399(s):
    out = []
    if passes(s, 'for (a,b)'): out.append('Each equation adds two arrows.')
    if passes(s, 'while stack'): out.append('Drop already visited names from the stack.')
    old = list(dict.fromkeys(v['neighbor'] for v in passes(s, 'for neighbor,ratio')))
    if old: out.append(f'Measurements for {listed(old)} are already known.')
    starts = [v['start'] for v in passes(s, 'for start in graph')]
    if len(starts) == 1: out.append(f'{starts[0]} has a unit and starts no group.')
    elif starts: out.append(f'{listed(starts)} have units and start no group.')
    return ' '.join(out)
scene(399, 'brute', view=view399b,
      plan=['Build a graph from the equations', 'For each query, walk from the top name', 'Multiply the ratios along the way', 'Save the product, or −1 if it cannot be reached'],
      intro='a/b = 2 lets us step from a to b multiplying by 2, or from b to a multiplying by one half. A query is then a walk between two names.',
      steps=[step('seen.add(node)', plan=2, tone='info', where=visit399, title=lambda s: f'{s.start} ÷ {s.end}: at {s.node}', calc=lambda s: f'{s.start}/{s.node} = {fmt(s.ratio)}', say=visit_say399),
             step('results.append(answer)', plan=3, tone=lambda s: 'bad' if s.answer == -1 else 'good', where=answer399,
                  title=lambda s: f'{s.start} ÷ {s.end} = ' + ('−1' if s.answer == -1 else fmt(s.answer)), say=answer_say399)],
      gap=gap399,
      routine={'for neighbor,weight in graph': 'stacking the links of one name; the visit step lists all of them'},
      outro='Every query walked the graph from scratch, even though the same ratios were worked out again and again.')

def view399f(s):
    step_ = s._phase == 'step'
    comp, pot = s.component or {}, s.potential or {}
    asking = step_ and s.results is not None
    cur = len(s.results) - 1 if asking and s.results else None
    marks = {n: 'info' if comp[n] == 'a' else 'alt' for n in comp}
    edge = None
    if step_ and s._kind399 == 'walk': marks[s.neighbor] = 'active'; edge = (s.node, s.neighbor)
    elif step_ and s._kind399 == 'root': marks[s.start] = 'active'
    elif asking and s.results:
        for n in (s.a, s.b):
            if n in POS399: marks[n] = 'good' if s.results[-1] != -1 else 'bad'
    under = {n: f'{n} = {fmt(v)} × {comp[n]}' if n != comp[n] else f'{n}: the unit' for n, v in pot.items()}
    return [queries399(s, cur), graph399(s, mark=marks, sub=under, edge=edge)]
def tag399(kind):
    def where(s):
        s.__dict__['_kind399'] = kind
        return True
    return where
def walk_calc399(s):
    return f'{s.neighbor} = {fmt(s.potential[s.node])} ÷ {fmt(s.ratio)} = {fmt(s.potential[s.neighbor])}'
def walk_say399(s):
    return f'The equation gives {s.node}/{s.neighbor} = {fmt(s.ratio)}, so {s.neighbor} is {s.node} divided by that. Now {s.neighbor} is measured in units of {s.start}.'
def query_say399(s):
    a, b = s.a, s.b
    if a not in s.component or b not in s.component: return f'"{a}" never appears in an equation, so there is no value to divide. The answer is −1.'
    if s.component[a] != s.component[b]: return f'{a} is measured in units of {s.component[a]}, {b} in units of {s.component[b]}. The units are unrelated, so the answer is −1.'
    return f'Both are measured in units of {s.component[a]}, so the unit cancels: divide the two stored numbers. No walking.'
scene(399, 'fast', view=view399f,
      plan=['Pick a unit for each connected group', 'Walk once, writing each name in that unit', 'Same unit: divide the two values', 'Different unit or unknown: −1'],
      intro='Instead of walking for every query, do it once. In each connected group call one variable 1 and express all the others as a multiple of it.',
      steps=[step('potential[start]=1.0', plan=0, tone='move', where=tag399('root'), title=lambda s: f'New group: let {s.start} be the unit',
                  say=lambda s: f'Choose {s.start} = 1 for this group. Any choice gives the same answers. The map potential stores every name measured in this unit.' if s.start == 'a' else f'{s.start} was not reached from a, so it starts a separate group with its own unit.'),
             step('potential[neighbor]=', plan=1, tone='info', where=tag399('walk'), title=lambda s: f'Express {s.neighbor} using {s.start}', calc=walk_calc399, say=walk_say399),
             step('results.append(potential', plan=2, tone='good', where=tag399('query'), title=lambda s: f'{s.a} ÷ {s.b} = {fmt(s.results[-1])}',
                  calc=lambda s: f'{fmt(s.potential[s.a])} ÷ {fmt(s.potential[s.b])}', say=query_say399),
             step('results.append(-1.0)', plan=3, tone='bad', where=tag399('query'), title=lambda s: f'{s.a} ÷ {s.b} = −1', say=query_say399)],
      gap=gap399,
      outro='One walk prepared every group. Each query after that was two lookups and one division.')

# ---------------------------------------------------------------- 417 Pacific Atlantic Water Flow
example(417, {'heights': [[1, 2, 3, 5], [3, 2, 4, 4], [2, 4, 1, 3], [6, 1, 1, 2]]}, [[0, 3], [1, 2], [1, 3], [2, 1], [3, 0]])
def oceans417(s, p):
    rows, cols = len(s.heights), len(s.heights[0])
    return p[0] == 0 or p[1] == 0, p[0] == rows - 1 or p[1] == cols - 1
def view417b(s):
    step_ = s._phase == 'step'
    found = {tuple(p): 'good' for p in s.answer or []}
    mark = dict(found)
    if step_:
        mark = {p: 'info' for p in s.seen}
        mark.update({p: t for p, t in found.items() if p not in mark})
        mark[s.row, s.col] = 'good' if s.pacific and s.atlantic else 'bad'
    return [grid('Heights (Pacific top/left, Atlantic bottom/right). Blue: wet. Green: kept', s.heights, mark=mark, ptr=[('rain', (s.row, s.col), 'active')] if step_ else [])]
def title417(s):
    at = f'({s.row}, {s.col})'
    if s.pacific and s.atlantic: return f'{at} drains to both oceans'
    if s.pacific: return f'{at} only reaches the Pacific'
    if s.atlantic: return f'{at} only reaches the Atlantic'
    return f'{at} reaches neither ocean'
def say417(s):
    h = s.heights[s.row][s.col]
    rows, cols = len(s.heights), len(s.heights[0])
    wet = sorted(s.seen)
    pac = next((q for q in wet if oceans417(s, q)[0]), None)
    atl = next((q for q in wet[::-1] if oceans417(s, q)[1]), None)
    if pac and atl:
        if all(oceans417(s, (s.row, s.col))): return 'This corner lies on an edge of each ocean, so its rain needs to go nowhere. It is kept.'
        return f'Water from this {h} can run to ({pac[0]}, {pac[1]}) on the Pacific edge and to ({atl[0]}, {atl[1]}) on the Atlantic edge. It is kept.'
    mine, other = ('Pacific', 'Atlantic') if pac else ('Atlantic', 'Pacific')
    if len(wet) == 1: return f'Every neighbor of this {h} is higher, so the water cannot move. It sits on the {mine} edge and never reaches the {other}.'
    low = min(s.heights[r][c] for r, c in wet)
    return f'Starting at {h}, the water spreads over {len(wet)} cells down to height {low}. Higher ground blocks every way to the {other}.'
scene(417, 'brute', view=view417b,
      plan=['Pour rain on one cell', 'Follow it downhill or level as far as it goes', 'Keep the cell if both oceans are reached'],
      intro='Rain flows to a neighbor that is not higher. Which cells can send water to both oceans? The direct way: pour water on every cell and see where it can go.',
      steps=[step('if pacific and atlantic', plan=2, tone=lambda s: 'good' if s.pacific and s.atlantic else 'bad', title=title417, calc=lambda s: f'row {s.row}, column {s.col}', say=say417)],
      routine={'while stack': 'one flood from one start cell; the step shows every cell it wet', 'for nr,nc in': 'the four sides inside that flood; the step shows the finished flood'},
      outro=lambda s: f'{len(s._result)} cells drain both ways. One search per cell walked the same downhill routes over and over.')

def first417(s):
    """True while the flood that started at the top-left corner is the one running."""
    return (0, 0) in s.starts
def view417f(s):
    step_ = s._phase == 'step'
    pac = set(s.pacific or ()); atl = set(s.atlantic or ())
    here = set(s.seen or ()) if step_ and s._kind417 != 'meet' else set()
    if step_ and s._kind417 != 'meet':
        if first417(s): pac = here
        else: atl = here
    both = pac & atl
    mark = {p: 'info' for p in pac}
    mark.update({p: 'alt' for p in atl})
    mark.update({p: 'good' for p in both})
    if step_ and s._kind417 == 'meet': mark = {p: 'good' for p in both}
    if s._phase == 'end': mark = {tuple(p): 'good' for p in s._result}
    arrows = []
    if step_ and s._kind417 == 'climb':
        mark[s.r, s.c] = 'active'; arrows = [((s.row, s.col), (s.r, s.c), 'active')]
    return [grid('Blue: reaches Pacific. Purple: Atlantic. Green: both', s.heights, mark=mark, arrows=arrows)]
def tag417(kind):
    def where(s):
        s.__dict__['_kind417'] = kind
        return True
    return where
ocean417 = lambda s: 'Pacific' if first417(s) else 'Atlantic'
def start_say417(s):
    if first417(s): return 'Every cell on the top or left edge already touches the Pacific. Now walk inland, only to cells that are level or higher, since water can come back down.'
    return 'Start again from the bottom and right edges, with a fresh set of reached cells. The same uphill rule applies.'
def climb_say417(s):
    a, b = s.heights[s.row][s.col], s.heights[s.r][s.c]
    return f'{b} is {"level with" if a == b else "higher than"} its neighbor {a}, so rain on this cell can run down to it and on to the {ocean417(s)}.'
def gap417(s):
    n = len(passes(s, 'for r,c'))
    if n and s._kind417 != 'climb': n += 1  # the audit leaves out the final check
    if not n: return 'Cells with nothing new around them are not drawn.'
    return f'{n} other neighbor check{"s" if n > 1 else ""} added nothing: off the map, already reached, or lower ground.'
scene(417, 'fast', view=view417f,
      plan=['Start from all cells on one ocean\'s edge', 'Walk uphill or level, never down', 'Do the same from the other ocean', 'Keep cells reached by both'],
      intro='Turn the question around. Instead of asking where each cell drains, start at an ocean and walk uphill to every cell that can drain into it. That is two searches in total.',
      steps=[step('seen=set(starts)', plan=lambda s: 0 if first417(s) else 2, tone='move', where=tag417('edge'), title=lambda s: f'Begin at the {ocean417(s)} edge', calc=lambda s: f'{len(s.seen)} edge cells', say=start_say417),
             step('seen.add', plan=1, tone='info', where=tag417('climb'), title=lambda s: f'{ocean417(s)}: climb to ({s.r}, {s.c})', calc=lambda s: f'{s.heights[s.r][s.c]} ≥ {s.heights[s.row][s.col]}', say=climb_say417),
             step('return[list(cell)', plan=3, tone='good', before=True, where=tag417('meet'), title='Keep only cells reached from both sides',
                  calc=lambda s: f'{len(s.pacific)} Pacific and {len(s.atlantic)} Atlantic, {len(s.pacific & s.atlantic)} shared',
                  say='A cell in both sets can send water either way. Cells reached from just one ocean are dropped.')],
      gap=gap417,
      outro=lambda s: f'{len(s._result)} cells. Each search visits a cell at most once, so the whole job costs about two passes over the grid.')

# ---------------------------------------------------------------- 695 Max Area of Island
example(695, {'grid': [[1, 1, 0, 0, 1], [0, 0, 0, 1, 0], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0]]}, 5)
def island695(g, start):
    todo, out = [start], set()
    while todo:
        r, c = todo.pop()
        if (r, c) not in out and g[r][c] == 1: out.add((r, c)); todo += near((r, c), len(g), len(g[0]))
    return out
def counted695(s):
    """Times each island has been measured, by its smallest cell."""
    out, p = {}, s
    while p is not None:
        if p._isle695: out[p._isle695] = out.get(p._isle695, 0) + 1
        p = p._prev
    return out
def flood695(s):
    s.__dict__['_isle695'] = min(s.seen)
    s.__dict__['_best695'] = (s._prev._best695 or 0) if s._prev else 0
    return True
def view695b(s):
    step_ = s._phase == 'step'
    mark = {p: 'info' for p in s.seen} if step_ else {}
    if s._phase == 'end': mark = {p: 'good' for p in max((island695(s.grid, (r, c)) for r, row in enumerate(s.grid) for c, x in enumerate(row) if x), key=len)}
    return [grid('Grid (1 = land) · blue = island being measured', s.grid, mark=mark, ptr=[('start', (s.row, s.col), 'active')] if step_ else [])]
def say695b(s):
    n = counted695(s)[s._isle695]
    if n > 1: return f'This is the same island again, now measured {n} times. Starting from another of its cells cannot give a new size.'
    if s.best == len(s.seen) and s.best > ((s._prev.best or 0) if s._prev else 0): return f'Flooding from this cell reaches {len(s.seen)} land cell{"s" if len(s.seen) > 1 else ""}, the largest area so far.'
    return f'Flooding from this cell reaches {len(s.seen)} land cell{"s" if len(s.seen) > 1 else ""}. The record stays {s.best}.'
def gap695b(s):
    n = len(passes(s, 'for col'))
    return f'The scan also stepped over {n} water cell{"s" if n > 1 else ""}, which start nothing.' if n else ''
scene(695, 'brute', view=view695b,
      plan=['Pick each land cell as a start', 'Flood its whole island and count it', 'Keep the largest count'],
      intro='An island is land joined side by side; its area is the number of cells. The direct way: from every land cell, explore its island and count.',
      steps=[step('best=max', plan=2, tone=lambda s: 'good' if s.best > ((s._prev.best or 0) if s._prev else 0) else 'bad', where=flood695,
                  title=lambda s: f'From row {s.row}, column {s.col}: area {len(s.seen)}', say=say695b)],
      gap=gap695b,
      routine={'while stack': 'one flood from one start cell; the step shows the whole island', 'for nr,nc in': 'the four sides inside that flood; the step shows the finished island'},
      outro=lambda s: f'The largest area is {s._result}. An island of size k was flooded k times, once from each of its cells.')

def view695f(s):
    step_ = s._phase == 'step'
    seen = set(s.visited or ())
    wait = set(s.stack or ()) if step_ else set()
    now = island695(s.grid, (s.row, s.col)) if step_ and s._kind695 != 'skip' else set()
    mark = {p: 'done' for p in seen}
    mark.update({p: 'info' for p in seen & now})
    mark.update({p: 'alt' for p in wait})
    arrows = []
    if step_ and s._kind695 == 'add': mark[s.nr, s.nc] = 'active'; arrows = [((s.r, s.c), (s.nr, s.nc), 'active')]
    if step_ and s._kind695 == 'skip': mark[s.row, s.col] = 'active'
    if s._phase == 'end': mark = {p: 'good' for p in max((island695(s.grid, p) for p in seen), key=len)}
    return [grid('Grid · blue = this island, purple = waiting, green = counted', s.grid, mark=mark, arrows=arrows, ptr=[('scan', (s.row, s.col), 'active')] if step_ else []),
            stack('Cells to expand', list(s.stack or []) if step_ else [], show=lambda p: f'row {p[0]}, col {p[1]}')]
def tag695(kind):
    def where(s):
        s.__dict__['_kind695'] = kind
        return True
    return where
def skip695(s):
    if not s._branch or (s.row, s.col) not in (s.visited or ()): return False
    p = s._prev
    while p is not None:
        if p._kind695 == 'skip': return False
        p = p._prev
    s.__dict__['_kind695'] = 'skip'
    return True
def done_say695(s):
    cells = f'{s.area} cell{"s" if s.area > 1 else ""}'
    if s.area > (s._prev.best or 0): return f'The stack is empty, so the island is fully counted: {cells}, a new record.'
    return f'The island is fully counted: {cells}. That does not beat {s.best}.'
def gap695f(s):
    sides, cells, out = len(passes(s, 'for nr,nc')), len(passes(s, 'for col')), []
    if sides and s._kind695 == 'size': sides += 1  # the audit leaves out the final check
    if sides: out.append(f'{sides} side check{"s" if sides > 1 else ""} added nothing (off grid, water or marked).')
    if cells: out.append(f'The scan passed {cells} cell{"s" if cells > 1 else ""}: water or already counted.')
    return ' '.join(out) or 'A stacked cell with no new land around it was taken off.'
scene(695, 'fast', view=view695f, start='for row',
      plan=['Scan for land not yet visited', 'Flood from it, marking each cell once', 'Compare the island\'s area with the best'],
      intro='Once an island has been explored, none of its cells needs to start another search. So keep one shared record of visited cells.',
      steps=[step('visited.add((row,col))', plan=0, tone='move', where=tag695('new'), title=lambda s: f'New island at row {s.row}, column {s.col}',
                  say=lambda s: 'No earlier flood reached this land, so it is a new island. Its count starts from zero.' if len(s.visited) == 1 else f'This land is not among the {len(s.visited) - 1} cells already visited, so it cannot belong to an island already measured.'),
             step('visited.add((nr,nc))', plan=1, tone='info', where=tag695('add'), title=lambda s: f'Add row {s.nr}, column {s.nc}',
                  say=lambda s: f'Land next to row {s.r}, column {s.c}. Mark it as it is stacked, so no other neighbor can add it twice.' if len(s.visited) == 2 else f'It shares a side with row {s.r}, column {s.c}, so it is part of the same island.'),
             step('best=max', plan=2, tone=lambda s: 'good' if s.area > (s._prev.best or 0) else 'bad', where=tag695('size'), title=lambda s: f'Island measured: area {s.area}', say=done_say695),
             step('if grid[row][col]!=1', plan=0, tone='info', where=skip695, title=lambda s: f'Row {s.row}, column {s.col} is already counted',
                  say='The scan meets land that a flood has marked, and passes over it at once. The same happens for every later counted cell.')],
      gap=gap695f,
      outro=lambda s: f'The largest area is {s._result}. Every cell was flooded at most once.')

# ---------------------------------------------------------------- 721 Accounts Merge
# Three people called John: two of these accounts chains share emails, one does not.
example(721, {'accounts': [['John', 'a@x', 'b@x'], ['John', 'd@x'], ['Mary', 'm@x'], ['John', 'b@x', 'c@x'], ['John', 'c@x', 'e@x']]},
        [['John', 'a@x', 'b@x', 'c@x', 'e@x'], ['John', 'd@x'], ['Mary', 'm@x']])
def rows721(groups):
    return [[name, ', '.join(sorted(emails))] for name, emails in groups]
def shared721(s):
    return sorted(s.groups[s.left][1] & s.groups[s.right][1])
def view721b(s):
    step_ = s._phase == 'step'
    kind = s._kind721
    mark = {}
    if step_ and kind == 'miss': mark = {s.left: 'info', s.right: 'bad'}
    if step_ and kind == 'merge': mark = {s.left: 'good'}
    groups = s.groups or [(a[0], set(a[1:])) for a in s._args['accounts']]
    if s._phase == 'end': groups = [(g[0], set(g[1:])) for g in s._result]
    return [table('Groups (at first, one per account)', ['group', 'name', 'emails'], [[i, *row] for i, row in enumerate(rows721(groups))], mark=mark)]
def miss721(s):
    if s._branch: return False
    s.__dict__['_kind721'] = 'miss'; return True
def tag721(kind):
    def where(s):
        s.__dict__['_kind721'] = kind
        return True
    return where
def quiet721(s):
    if s._branch: return False
    s.__dict__['_kind721'] = 'done'; return True
def miss_say721(s):
    a, b = s.groups[s.left][0], s.groups[s.right][0]
    if a == b: return f'Both are called {a}, but that proves nothing: two people can share a name. Only a shared email counts.'
    return f'{a} and {b} have no email in common, so these stay apart.'
def merge_say721(s):
    before = s._prev
    a, b = before.groups[s.left], before.groups[s.right]
    both = listed(sorted(a[1] & b[1]))
    return f'They share {both}, so they are the same person. Pool the emails, delete one group, and restart the comparisons.'
scene(721, 'brute', view=view721b,
      plan=['Compare two groups\' email sets', 'Shared email: merge them and restart', 'Stop when no pair overlaps'],
      intro='Accounts belong to one person if they share an email, directly or through a chain. A shared name alone means nothing. The direct way: compare groups pair by pair.',
      steps=[step('if groups[left][1]&groups[right][1]', plan=0, tone='bad', where=miss721, title=lambda s: f'Groups {s.left} and {s.right}: no overlap', say=miss_say721),
             step('changed=True', plan=1, tone='good', where=inside('right', tag721('merge')), title=lambda s: f'Groups {s.left} and {s.right} overlap: merge', say=merge_say721),
             step('while changed', plan=2, tone='good', where=lambda s: s.right is not None and quiet721(s), title='A full pass found no overlap', say='Every pair has been compared and none shares an email. The groups are final.')],
      gap=lambda s: 'The last group has no later group left to compare with.' if passes(s, 'for left in range(len(groups))') else '',
      outro='Three people remain. Each merge restarted the pairwise comparisons, so the same unrelated pairs were tested again and again.')

def root721(parent, i):
    while parent[i] != i: i = parent[i]
    return i
def view721f(s):
    step_ = s._phase == 'step'
    accounts = s._args['accounts']
    parent = s.parent if s.parent is not None else list(range(len(accounts)))
    kind = s._kind721
    cur = s.index if step_ and kind in ('own', 'hit', 'join') else None
    marks = {}
    if cur is not None: marks[cur] = 'active'
    if step_ and kind == 'hit': marks[s.owner[s.email]] = 'alt'
    nodes = []
    for i, a in enumerate(accounts):
        nodes.append((i, None if parent[i] == i else parent[i], i, marks.get(i, 'plain')))
    shown = [f'{i} {a[0]}: {" ".join(a[1:])}' for i, a in enumerate(accounts)]
    return [chips('Accounts (number, name: emails)', shown, mark={cur: 'active'} if cur is not None else {}),
            nary('Account numbers merged so far (top = group leader)', nodes),
            mapping('Email → first account', s.owner or {}, mark={s.email: 'alt' if kind == 'hit' else 'info'} if step_ and s.email else {})]
def hit721(s):
    if s._branch: return False
    s.__dict__['_kind721'] = 'hit'; return True
def own_say721(s):
    return f'{s.email} has not appeared before. Note that account {s.index} has it; nothing to merge yet.'
def join_say721(s):
    a, b = s.a, s.b
    if s.size[a] > 2: return f'{s.email} links accounts {s.index} and {s.owner[s.email]}. Leader {a} has the bigger group, so leader {b} goes under it, keeping the tree shallow.'
    return f'{s.email} links accounts {s.index} and {s.owner[s.email]}. Hang leader {b} under leader {a}: one arrow is enough to merge two whole groups.'
scene(721, 'fast', view=view721f,
      plan=['Remember the first account of each email', 'Email seen before: join the two groups', 'Collect each email under its leader'],
      intro=f'Five accounts, numbered 0 to 4. Read every email once: if it was seen before, the two accounts are one person. Each group is a small tree, and the account at its top is the group leader.',
      steps=[step('owner[email]=index', plan=0, tone='info', where=tag721('own'), title=lambda s: f'New email {s.email}', say=own_say721),
             step('size[a]+=size[b]', plan=1, tone='good', where=tag721('join'), title=lambda s: f'{s.email} was seen: join {s.b} under {s.a}',
                  calc=lambda s: f'accounts {s.index} and {s.owner[s.email]} are one person', say=join_say721),
             step('return sorted', plan=2, tone='good', before=True, where=tag721('collect'), title='Gather the emails by leader',
                  say=lambda s: f'Ask each email\'s account for its leader. {len(s.groups)} leaders remain, so there are {len(s.groups)} people, with their emails sorted.')],
      routine={'for email,index in owner': 'building the map of leader to emails; the Gather step describes it as a whole', 'while parent[index]': 'following arrows up to a leader inside that gathering'},
      outro='Each listed email was read once and each join moved one arrow. No pair of accounts was ever compared directly.')

# ---------------------------------------------------------------- 1091 Shortest Path in Binary Matrix
def eight1091(p, grid_):
    n = len(grid_)
    return [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)
            if (a or b) and 0 <= p[0] + a < n and 0 <= p[1] + b < n and grid_[p[0] + a][p[1] + b] == 0]
def walls1091(s): return {(r, c): 'dim' for r, row in enumerate(s.grid) for c, x in enumerate(row) if x}
def cells1091(s, dist):
    return [['■' if x else dist.get((r, c)) for c, x in enumerate(row)] for r, row in enumerate(s.grid)]
def table1091(s):
    d = s.distance
    if d is None: return {}
    return {(r, c): v for r, row in enumerate(d) for c, v in enumerate(row) if v != float('inf')}
def view1091b(s):
    step_ = s._phase == 'step'
    mark = walls1091(s)
    arrows = []
    if step_ and s._kind1091 == 'set':
        mark[s.row, s.col] = 'active'; mark[s.r, s.c] = 'info'; arrows = [((s.r, s.c), (s.row, s.col), 'active')]
    if s._phase == 'end': mark[len(s.grid) - 1, len(s.grid) - 1] = 'good'
    return [grid('Shortest known path to each cell, counted in cells (■ = blocked)', cells1091(s, table1091(s)), mark=mark, arrows=arrows)]
def set1091(s):
    s.__dict__['_kind1091'] = 'set'
    s.__dict__['_sweep1091'] = sweeps1091(s)
    return True
def sweeps1091(s):
    n, p = 0, s._prev
    while p is not None:
        n += p._kind1091 == 'sweep'; p = p._prev
    return n
def sweep1091(s):
    if s.row is None: return False
    s.__dict__['_kind1091'] = 'sweep'; return True
def set_say1091(s):
    before = s._prev.distance[s.row][s.col] if s._prev and s._prev.distance else float('inf')
    if before == float('inf'): return f'Its neighbor at ({s.r}, {s.c}) is on a path {s.distance[s.r][s.c]} cell{"s" if s.distance[s.r][s.c] > 1 else ""} long, so this cell is one more.'
    return f'A shorter way in: through ({s.r}, {s.c}) it takes {s.distance[s.row][s.col]}, better than {before}.'
def sweep_say1091(s):
    if s._branch: return 'Something improved during this sweep, so other cells may now improve too. Sweep the whole grid again.'
    return f'A whole sweep changed nothing, so every number is final. The bottom-right cell reads {s.distance[-1][-1]}.'
def gap1091b(s):
    n = len(passes(s, 'for dc'))
    if not n: return 'Blocked cells are passed over.'
    if s._kind1091 == 'sweep': n += 1  # the audit leaves out the final check
    return f'{n} other neighbor checks gave no shorter path: off the grid, blocked, or nothing better there.'
scene(1091, 'brute', view=view1091b, start='changed=True',
      plan=['Give the start 1, the rest unknown', 'Lower any cell using one of its 8 neighbors', 'Sweep again until nothing changes'],
      intro='Find the fewest cells on a path from top left to bottom right, stepping in any of 8 directions on open cells. The direct way: keep improving every cell until stable.',
      steps=[step('changed=True', plan=1, tone='info', where=inside('row', set1091), title=lambda s: f'({s.row}, {s.col}) can be reached in {s.distance[s.row][s.col]}',
                  calc=lambda s: f'{s.distance[s.r][s.c]} + 1 = {s.distance[s.row][s.col]}', say=set_say1091),
             step('while changed', plan=2, tone=lambda s: 'move' if s._branch else 'good', where=sweep1091,
                  title=lambda s: f'Sweep {sweeps1091(s) + 1} is over', say=sweep_say1091)],
      gap=gap1091b,
      outro=lambda s: f'The shortest path has {s._result} cells. Every sweep re-examined all cells and all their neighbors, mostly without changing anything.')

def dist1091(s):
    """Path length of every discovered cell (breadth-first over the visited set)."""
    seen = set(s.visited or ())
    out, todo = {(0, 0): 1}, [(0, 0)]
    for p in todo:
        for q in eight1091(p, s.grid):
            if q in seen and q not in out: out[q] = out[p] + 1; todo.append(q)
    return out
def view1091f(s):
    step_ = s._phase == 'step'
    waiting = list(s.queue or [])
    mark = walls1091(s)
    mark.update({p: 'done' for p in s.visited or ()})
    mark.update({(r, c): 'info' for r, c, _ in waiting})
    arrows = []
    if step_ and s._kind1091 == 'add':
        mark[s.r, s.c] = 'active'; arrows = [((s.row, s.col), (s.r, s.c), 'active')]
    elif step_: mark[s.row, s.col] = 'good' if s._kind1091 == 'exit' else 'active'
    if s._phase == 'end': mark[len(s.grid) - 1, len(s.grid) - 1] = 'good'
    return [grid('Path length in cells (blue = in queue, ■ = blocked)', cells1091(s, dist1091(s)), mark=mark, arrows=arrows),
            queue('Queue, nearest first', waiting if s._phase != 'end' else [], show=lambda q: f'({q[0]},{q[1]}) {q[2]}')]
def tag1091(kind):
    def where(s):
        s.__dict__['_kind1091'] = kind
        return True
    return where
def pop1091(s):
    if s.row == s.col == s.n - 1: return False
    s.__dict__['_kind1091'] = 'pop'
    return True
def pop_say1091(s):
    opens = eight1091((s.row, s.col), s.grid)
    fresh = [q for q in opens if q not in s.visited]
    if s.row == 0 and s.col == 0: return 'The start is 1 cell long. Its open neighbors will all be 2; cells are served in order of distance.'
    if fresh: return f'It has {len(fresh)} open neighbor{"s" if len(fresh) > 1 else ""} not yet found. {"They" if len(fresh) > 1 else "It"} will get paths of {s.distance + 1} cells.'
    return f'All {len(opens)} open neighbors of ({s.row}, {s.col}) were already found, at least as early. Nothing to add.'
def gap1091f(s):
    n = len(passes(s, 'for dc'))
    if n and s._kind1091 == 'pop': n += 1  # the audit leaves out the final check
    return f'{n} other neighbor check{"s" if n > 1 else ""} added nothing: off the grid, blocked, or already found.' if n else ''
scene(1091, 'fast', view=view1091f, start='while queue',
      plan=['Take the nearest waiting cell', 'Queue each new open neighbor, one step further', 'The first arrival at the exit is shortest'],
      intro='Every step costs the same, so explore in rings: all cells 2 long, then all cells 3 long. A queue does exactly that, and the first time a cell is found is its best.',
      steps=[step('row,col,distance=queue.popleft()', plan=0, tone='move', where=pop1091, title=lambda s: f'Take ({s.row}, {s.col}), path length {s.distance}', say=pop_say1091),
             step('queue.append((r,c', plan=1, tone='info', where=tag1091('add'), title=lambda s: f'Find ({s.r}, {s.c}) at {s.distance + 1}',
                  say=lambda s: f'Reached from ({s.row}, {s.col}). Mark it now, so that a longer route found later can never add it again.' if len(s.visited) == 2 else f'One step beyond ({s.row}, {s.col}), so its path is {s.distance + 1} long. It waits behind every nearer cell.'),
             step('return distance', plan=2, tone='good', before=True, where=tag1091('exit'), title=lambda s: f'The exit comes off the queue at {s.distance}',
                  say=lambda s: f'({s.row}, {s.col}) is the exit, so stop. Cells leave the queue in order of distance: no shorter path can still be waiting.')],
      gap=gap1091f,
      outro=lambda s: f'The shortest path has {s._result} cells. Each open cell entered the queue once.')

# ---------------------------------------------------------------- 1631 Path With Minimum Effort
def cells_of_path(s):
    return [(c.args['row'], c.args['col']) for c in lineage(s) if c.name == 'visit']
def view1631b(s):
    step_ = s._phase == 'step'
    path = cells_of_path(s) if step_ else []
    if step_ and s._kind1631 == 'arrive': s.__dict__['_best1631'] = list(path)
    if s._phase == 'end':
        p = s
        while p is not None and not p.__dict__.get('_best1631'): p = p._prev
        path = p.__dict__['_best1631'] if p else []
    mark = {c: 'good' if s._phase == 'end' else 'info' for c in path}
    arrows = [(a, b, 'good' if s._phase == 'end' else 'info') for a, b in zip(path, path[1:])]
    if step_:
        mark[path[-1]] = 'bad' if s._kind1631 == 'cut' else 'active' if s._kind1631 == 'extend' else 'good'
    return [grid('Heights · blue = path being tried, green = best', s.heights, mark=mark, arrows=arrows)]
def cut1631(s):
    if not s._branch: return False
    s.__dict__['_kind1631'] = 'cut'; return True
def arrive1631(s):
    s.__dict__['_kind1631'] = 'arrive'; return True
def climbs1631(s):
    path = cells_of_path(s); h = s._args['heights']
    return [abs(h[a[0]][a[1]] - h[b[0]][b[1]]) for a, b in zip(path, path[1:])]
def cut_say1631(s):
    last = climbs1631(s)[-1]
    how = f'The last step alone changes height by {last}.' if last >= s.best else f'An earlier step on this route already changed height by {s.effort}.'
    return back1631(s) + how + f' The best full path has effort {s.best}, so drop this route.'
def extend1631(s):
    if s._branch or (s.row, s.col) == (len(s.heights) - 1, len(s.heights[0]) - 1): return False
    s.__dict__['_kind1631'] = 'extend'; return True
def back1631(s):
    p = s._prev
    if p is None or p._phase != 'step': return ''
    old, new = cells_of_path(p), cells_of_path(s)
    return f'Go back to ({new[-2][0]}, {new[-2][1]}) and try another side. ' if len(new) > 1 and old != new[:-1] else ''
def extend_say1631(s): return back1631(s) + reach_say1631(s)
def reach_say1631(s):
    if (s.row, s.col) == (0, 0): return 'Start in the top-left corner. Nothing has been climbed, so the effort is 0.'
    last = climbs1631(s)[-1]
    bar = 'No full path is known yet.' if s.best == float('inf') else f'Still under the best, {s.best}, so go on.'
    return f'The step into ({s.row}, {s.col}) changes height by {last}; the route\'s effort is {s.effort}. {bar}'
def gap1631b(s):
    n = len(passes(s, 'for r,c'))
    return f'{n} other neighbor{"s were" if n > 1 else " was"} not entered: off the grid or already on the path.' if n else ''
scene(1631, 'brute', view=view1631b,
      plan=['Extend a path to any unused neighbor', 'Drop it once it is no better than the best', 'At the exit, record the new best'],
      intro='A path\'s effort is its largest single height change between neighbors. Find the smallest possible effort. The direct way: try every route, dropping hopeless ones early.',
      steps=[step('if effort>=best', plan=0, tone='info', where=extend1631, title=lambda s: f'Path reaches ({s.row}, {s.col}), effort {s.effort}', say=extend_say1631),
             step('if effort>=best', plan=1, tone='bad', where=cut1631, title=lambda s: f'Drop: effort {s.effort}, best is {s.best}', calc=lambda s: 'height changes ' + ', '.join(map(str, climbs1631(s))), say=cut_say1631),
             step('best=effort', plan=2, tone='good', where=arrive1631, title=lambda s: f'Reached the exit with effort {s.effort}', calc=lambda s: f'largest of {", ".join(map(str, climbs1631(s)))} is {s.effort}',
                  say=lambda s: f'The first complete path sets a bar of {s.effort}. Later routes must do strictly better.' if s._prev is None or (s._prev.best or float("inf")) == float("inf") else f'This route beats the previous best of {s._prev.best}.')],
      gap=gap1631b,
      outro=lambda s: f'The smallest effort is {s._result}. The number of routes grows explosively with the grid, even with early dropping.')

def known1631(s):
    d = s.distance
    return [[None if d is None or v == float('inf') else v for v in row] for row in (d or [[None] * len(s.heights[0]) for _ in s.heights])]
def route1631(s):
    """A route to the exit that never needs more than the final effort."""
    h, rows, cols = s.heights, len(s.heights), len(s.heights[0])
    todo, seen = [[(0, 0)]], {(0, 0)}
    for path in todo:
        r, c = path[-1]
        if path[-1] == (rows - 1, cols - 1): return path
        for q in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= q[0] < rows and 0 <= q[1] < cols and q not in seen and abs(h[r][c] - h[q[0]][q[1]]) <= s._result: seen.add(q); todo.append(path + [q])
def view1631f(s):
    step_ = s._phase == 'step'
    settled = {}
    p = s
    while p is not None:
        if p._done1631: settled[p._done1631] = 'done'
        p = p._prev
    mark, arrows = dict(settled), []
    if step_ and s.row is not None:
        mark[s.row, s.col] = 'good' if s._kind1631 == 'exit' else 'active'
        if s._kind1631 == 'push': mark[s.r, s.c] = 'info'; arrows = [((s.row, s.col), (s.r, s.c), 'info')]
    route = mark
    if s._phase == 'end':
        mark[len(s.heights) - 1, len(s.heights[0]) - 1] = 'good'
        path = route1631(s); route = {q: 'good' for q in path}; arrows = [(a, b, 'good') for a, b in zip(path, path[1:])]
    return [grid('Heights', s.heights, mark=route, arrows=arrows),
            grid('Best effort so far (green = final)', known1631(s), mark=mark, axis=False),
            chips('Waiting (effort, cell), smallest first', [f'{e}: ({r},{c})' for e, r, c in sorted(s.heap or [])] if s._phase != 'end' else [], side=True)]
def pop1631(s):
    if s.effort != s.distance[s.row][s.col] or (s.row, s.col) == (len(s.heights) - 1, len(s.heights[0]) - 1): return False
    s.__dict__.update(_kind1631='pop', _done1631=(s.row, s.col)); return True
def push1631(s):
    s.__dict__['_kind1631'] = 'push'; return True
def exit1631(s):
    s.__dict__['_kind1631'] = 'exit'; return True
def pop_say1631(s):
    if s.row == 0 and s.col == 0: return 'Nothing climbed yet. Take the cheapest waiting cell and check its sides; only those that improve are shown.'
    rest = f'next needs {min(s.heap)[0]}' if s.heap else 'nothing else waits'
    return f'Cheapest waiting entry ({rest}), so no detour can beat it. Check its sides; only gains are shown.'
def push_say1631(s):
    a, b = s.heights[s.row][s.col], s.heights[s.r][s.c]
    old = s._prev.distance[s.r][s.c] if s._prev and s._prev.distance else float('inf')
    why = f'Route so far: {s.effort}. This step: {abs(a - b)}. The larger counts.'
    return why + (f' That beats the old {old}.' if old != float('inf') else '')
scene(1631, 'fast', view=view1631f, start='while heap',
      plan=['Take the waiting cell with the least effort', 'Give neighbors the larger of effort, step', 'The exit, when taken, is optimal'],
      intro='A route costs its worst step, and extending it can never make that smaller. So cells can be settled cheapest first, like shortest-path search.',
      steps=[step('effort,row,col=heapq.heappop', plan=0, tone='move', where=pop1631, title=lambda s: f'Settle ({s.row}, {s.col}) with effort {s.effort}', say=pop_say1631),
             step('heapq.heappush(heap', plan=1, tone='info', where=push1631, title=lambda s: f'({s.r}, {s.c}) can be reached with {s.candidate}',
                  calc=lambda s: f'larger of {s.effort} and |{s.heights[s.row][s.col]} − {s.heights[s.r][s.c]}| = {s.candidate}', say=push_say1631),
             step('return effort', plan=2, tone='good', before=True, where=exit1631, title=lambda s: f'The exit is taken with effort {s.effort}',
                  say='It is the cheapest thing left waiting, so no other route to the exit can do better.')],
      routine={'for r,c in ((row-1': 'checking the sides of one settled cell; the Settle step says that only sides that gain are shown'},
      outro=lambda s: f'The smallest effort is {s._result}. The green path is one route that needs only that. Each cell was settled at most once.')

# ---------------------------------------------------------------- 297 Serialize and Deserialize Binary Tree
class Shown297:
    """A node of the partly rebuilt tree, for drawing only."""
    def __init__(self, id, val):
        self.id, self.val, self.left, self.right, self.next = id, val, None, None, None

def preorder297(node, parent=None, side=None):
    if node is None: return [('#', parent, side)]
    return [(node.val, parent, side)] + preorder297(node.left, node.val, 'left') + preorder297(node.right, node.val, 'right')

def rebuilt297(tokens):
    """The tree described by the tokens read so far. ids are 1000 + token index."""
    at = [0]
    def build():
        i = at[0]
        if i >= len(tokens): return None
        at[0] += 1
        if tokens[i] == '#': return None
        node = Shown297(1000 + i, tokens[i])
        node.left, node.right = build(), build()
        return node
    return build()

def index297(s):
    return [c.id for c in calls_named(s, 'deserialize')].index(s._call.id)

def view297(s, written, lit, read):
    """written: tokens of text so far. lit: {position: token}. read: tokens already decoded, or None."""
    full = preorder297(s._init.root)
    original = {}
    if read is None and s._phase == 'step':
        if s._kind297 == 'sub':
            node = s._call.args['node']
            original = {**{i: 'done' for i in ids_under(node)}, node.id: 'active'}
        elif s._kind297 == 'write':
            ids = []
            def walk(n):
                if n is None: ids.append(None); return
                ids.append(n.id); walk(n.left); walk(n.right)
            walk(s._init.root)
            original = {i: 'done' for i in ids[:len(written)] if i is not None}
            node = s._call.args['node']
            if node is not None: original[node.id] = 'active'
            else: original[lineage(s)[-2].args['node'].id] = 'active'
    built, marks = None, {}
    if read is not None:
        tokens = [t for t, _, _ in full]
        built = rebuilt297(tokens[:read])
        marks = {1000 + i: 'done' for i in range(read)}
        if s._phase == 'step':
            t, parent, side = full[read - 1]
            if t != '#': marks[1000 + read - 1] = 'active'
            else:
                stack = [built]
                while stack:
                    n = stack.pop()
                    if n is None: continue
                    if n.val == parent: marks[n.id] = 'info'
                    stack += [n.left, n.right]
        if s._phase == 'end': marks = {1000 + i: 'good' for i in range(read)}
    shape = tree('One tree: the original while writing, the rebuilt copy while reading', s._init.root, mark=original) if read is None else \
        tree('One tree: the original while writing, the rebuilt copy while reading', None, roots=[built], mark=marks)
    return [shape, chips('The text, one token per node (# = no child)', written, mark=lit, empty='nothing written yet')]

def view297b(s):
    full = [str(t) for t, _, _ in preorder297(s._init.root)]
    kind = s._kind297
    if s._phase == 'end': return view297(s, full, {i: 'done' for i in range(len(full))}, len(full))
    if s._phase == 'start': return view297(s, [], {}, None)
    if kind == 'sub': return view297(s, s._ret.split(','), {0: 'active'}, None)
    if kind == 'split': return view297(s, full, {i: 'info' for i in range(len(full))}, None)
    k = index297(s) + 1
    return view297(s, full, {**{i: 'done' for i in range(k - 1)}, k - 1: 'active'}, k)

def view297f(s):
    full = [str(t) for t, _, _ in preorder297(s._init.root)]
    kind = s._kind297
    if s._phase == 'end': return view297(s, full, {i: 'done' for i in range(len(full))}, len(full))
    if s._phase == 'start': return view297(s, [], {}, None)
    if kind == 'write': return view297(s, list(s.tokens), {len(s.tokens) - 1: 'active'}, None)
    if kind == 'split': return view297(s, full, {i: 'info' for i in range(len(full))}, None)
    k = index297(s) + 1
    return view297(s, full, {**{i: 'done' for i in range(k - 1)}, k - 1: 'active'}, k)

def tag297(kind):
    def where(s):
        s.__dict__['_kind297'] = kind
        return True
    return where

def sub_say297(s):
    n = s._call.args['node']
    if not n.left and not n.right:
        if n.val == 3 or n.val == 2: return f'{n.val} is a leaf. It writes its value, then # for each missing child.'
        return f'Leaf {n.val} becomes three tokens: itself and two # marks, which say the branch stops here.'
    if s._call.id == 0 or n.id == s._init.root.id: return f'The root {n.val} goes first, then the text of its left subtree and then of its right. This string now describes the whole tree.'
    return f'{n.val} writes itself first, then copies in its whole left text and then its right text. Those tokens get copied again at every level above.'

def make_say297(s):
    k = index297(s)
    t, parent, side = preorder297(s._init.root)[k]
    if parent is None: return f'The first token is always the root, so make node {t}. Everything after it describes its left side, then its right.'
    if [x for x, _, _ in preorder297(s._init.root)[k + 1:k + 3]] == ['#', '#']: return f'Token {t} goes {side} of {parent}. Two # marks follow it, so it will turn out to be a leaf.'
    return f'The next unfilled place is the {side} child of {parent}, and the token is {t}. Make the node; its own children come next in the text.'

def make_title297(s):
    return f'Token {preorder297(s._init.root)[index297(s)][0]}: make a node'

def none_title297(s):
    _, parent, side = preorder297(s._init.root)[index297(s)]
    return f'Token #: {parent} has no {side} child'

def none_say297(s):
    k = index297(s)
    _, parent, side = preorder297(s._init.root)[k]
    if k == len(preorder297(s._init.root)) - 1: return f'The last token closes the right side of {parent}. Every place is now filled or marked empty.'
    if side == 'left': return f'Nothing hangs on the left of {parent}. The very next token therefore belongs to its right side.'
    return f'Both sides of {parent} are settled, so reading moves back up to the nearest node still waiting for a right child.'

split297 = 'Now rebuild from the text alone. Read it left to right; each token fills the next open place in the same order it was written.'
scene(297, 'brute', view=view297b,
      plan=['A node\'s text: value, left text, right text', 'Missing child is written as #', 'Read tokens back in the same order'],
      intro='Turn a tree into text and back again. The text must record where branches end, or different shapes would look the same. The direct way glues child texts together.',
      steps=[step('return str(node.val)', plan=0, tone='info', where=tag297('sub'), title=lambda s: f'Text of the subtree at {s._call.args["node"].val}', say=sub_say297),
             step('tokens=encoded.split', plan=2, tone='move', where=tag297('split'), title='Split the text into tokens', say=split297),
             step('node=TreeNode', plan=2, tone='good', where=tag297('make'), title=make_title297, say=make_say297),
             step('return None', plan=1, tone='bad', where=tag297('none'), title=none_title297, say=none_say297)],
      outro='The same tree is back. But gluing strings re-copies deep nodes at every level, and removing from the front of a list shifts everything behind it.')

def write_title297(s):
    n = s._call.args['node']
    if n is not None: return f'Write {n.val}'
    calls = [c.id for c in s._calls if c.parent == s._call.parent]
    return f'Write #: no {"left" if calls.index(s._call.id) == 0 else "right"} child of {lineage(s)[-2].args["node"].val}'

def write_say297(s):
    n = s._call.args['node']
    if n is not None:
        if s._call.id == 0 or len(s.tokens) == 1: return f'Visit the root first: {n.val} opens the text, so the reader will know where to begin.'
        p = lineage(s)[-2].args['node']
        side = 'left' if p.left is not None and p.left.id == n.id else 'right'
        if not n.left and not n.right: return f'{n.val} sits {side} of {p.val} and has no children, so two # marks will follow it.'
        return f'Append {n.val} to one shared list as soon as we step {side} from {p.val}. Nothing already written is copied.'
    p = lineage(s)[-2].args['node'].val
    calls = [c.id for c in s._calls if c.parent == s._call.parent]
    if calls.index(s._call.id) == 0: return f'The left of {p} is empty. Saying so with # stops the reader from hanging the next value there.'
    return f'The right of {p} is empty as well. With this mark, everything under {p} is written down.'

scene(297, 'fast', view=view297f,
      plan=['Visit node, then left, then right', 'Append each value or # to one list', 'Join once, then read forward once'],
      intro='Same text, built without re-copying: walk the tree once, appending each token to one list, and join it at the very end. Reading uses a cursor that only moves forward.',
      steps=[step('tokens.append("#")', plan=1, tone='bad', where=tag297('write'), title=write_title297, say=write_say297),
             step('tokens.append(str', plan=1, tone='info', where=tag297('write'), title=write_title297, say=write_say297),
             step('encoded=', plan=2, tone='move', where=tag297('split'), title='Join, then read it back', say=split297),
             step('node=TreeNode', plan=2, tone='good', where=tag297('make'), title=make_title297, say=make_say297),
             step('return None', plan=2, tone='bad', where=tag297('none'), title=none_title297, say=none_say297)],
      outro='One pass to write and one pass to read. Each node and each # is handled once.')

# ---------------------------------------------------------------- 815 Bus Routes
example(815, {'routes': [[1, 2, 7], [3, 6, 7], [2, 4], [6, 8]], 'source': 1, 'target': 8}, 3)
POS815 = {2: (0.08, 0.4), 0: (0.36, 0.4), 1: (0.64, 0.4), 3: (0.92, 0.4)}

def view815b(s):
    routes, step_ = s._args['routes'], s._phase == 'step'
    adj = s.graph or []
    edges = [(a, b, ', '.join(map(str, sorted(set(routes[a]) & set(routes[b]))))) for a, near_ in enumerate(adj) for b in near_ if a < b]
    kind = s._kind815
    marks = {b: 'info' for b in (s.seen or [])}
    lit = {}
    if step_ and kind in ('edge', 'miss'):
        marks = {s.left: 'bad' if kind == 'miss' else 'active', s.right: 'bad' if kind == 'miss' else 'active'}
        if kind == 'edge': lit = {(s.left, s.right): 'active'}
    elif step_ and kind in ('pop', 'push', 'return'):
        marks[s.bus] = 'good' if kind == 'return' else 'active'
        if kind == 'push': marks[s.neighbor] = 'alt'; lit = {(s.bus, s.neighbor): 'active'}
    elif s._phase == 'end': marks = {0: 'good', 1: 'good', 3: 'good'}
    waiting = [f'bus {b}: {r}' for b, r in (s.queue or [])] if s._phase != 'end' else []
    return [graph('Buses, their stops below. A line = shared stop', range(len(routes)), edges, pos=POS815, height=150,
                  names={i: f'B{i}' for i in range(len(routes))}, mark=marks, edge_mark=lit,
                  sub={i: ','.join(map(str, r)) for i, r in enumerate(routes)}),
            queue('Buses to try (bus: rides)', waiting)]

def tag815(kind):
    def where(s):
        s.__dict__['_kind815'] = kind
        return True
    return where

def miss815(s):
    if s._branch: return False
    s.__dict__['_kind815'] = 'miss'
    return True

def pop815(s):
    if s._args['target'] in s.sets[s.bus]: return False
    s.__dict__['_kind815'] = 'pop'
    return True

def miss_say815(s):
    a, b = s._args['routes'][s.left], s._args['routes'][s.right]
    return f'Bus {s.left} stops at {listed(a)}, bus {s.right} at {listed(b)}. No stop in common, so you cannot change between them.'

def pop_say815(s):
    new = [n for n in s.graph[s.bus] if n not in s.seen]
    head = f'Stop {s._args["target"]} is not on bus {s.bus}. '
    if new: return head + f'Changing from it reaches {"buses" if len(new) > 1 else "bus"} {listed(new)}, which will cost {s.rides + 1} rides.'
    return head + 'All the buses it connects to were already found: this branch ends here.'

def gap815b(s):
    old = [v['neighbor'] for v in passes(s, 'for neighbor')]
    return f'{"Buses" if len(old) > 1 else "Bus"} {listed(old)} had already been found, so it is not queued again.' if old else 'Bus 3 is the last one, so no later bus is left to compare it with.' if s._kind815 == 'start' else ''
def gap815f(s):
    out = []
    if passes(s, 'for bus,route'): out.append('First, the index was built from every stop of every bus.')
    stops = [v['neighbor'] for v in passes(s, 'for neighbor')]
    if stops: out.append(f'Stop {listed(stops)} was already queued or visited.')
    buses = [v['bus'] for v in passes(s, 'for bus in')]
    if buses: out.append(f'Bus {listed(buses)} was already ridden, so it is skipped.')
    return ' '.join(out)
scene(815, 'brute', view=view815b,
      plan=['Link two buses if they share a stop', 'Start from every bus at the source', 'Search bus to bus, counting rides'],
      intro='There are four bus routes. You pay per bus, not per stop, so travel from stop 1 to stop 8 with the fewest buses. The direct way: compare every pair of routes first.',
      steps=[step('graph[right].append(left)', plan=0, tone='info', where=tag815('edge'), title=lambda s: f'Buses {s.left} and {s.right} connect',
                  say=lambda s: f'Both stop at {listed(sorted(s.sets[s.left] & s.sets[s.right]))}, so a rider can change between them there.'),
             step('if sets[left]&sets[right]', plan=0, tone='bad', where=miss815, title=lambda s: f'Buses {s.left} and {s.right}: no link', say=miss_say815),
             step('starts=', plan=1, tone='move', where=tag815('start'), before=False, title=lambda s: f'Board at stop {s._args["source"]}',
                  say=lambda s: f'Only bus {listed(s.starts)} serves the source, so the search starts there with 1 ride.'),
             step('bus,rides=queue.popleft()', plan=2, tone='move', where=pop815, title=lambda s: f'Try bus {s.bus} ({s.rides} ride{"s" if s.rides > 1 else ""})', say=pop_say815),
             step('queue.append((neighbor', plan=2, tone='info', where=tag815('push'), title=lambda s: f'Bus {s.neighbor} needs {s.rides + 1} rides',
                  say=lambda s: f'Change from bus {s.bus} to bus {s.neighbor}. It waits in line behind every bus that needs fewer rides.'),
             step('return rides', plan=2, tone='good', before=True, where=tag815('return'), title=lambda s: f'Bus {s.bus} reaches stop {s._args["target"]}',
                  say=lambda s: f'Buses are tried in order of rides, so the first one that serves the target gives the minimum: {s.rides}.')],
      gap=gap815b,
      outro=lambda s: f'{s._result} buses. Comparing every pair of routes is the costly part when there are many long routes.')

def view815f(s):
    routes, step_ = s._args['routes'], s._phase == 'step'
    kind = s._kind815
    used = set(s.used_buses or [])
    marks = {b: 'done' for b in used}
    if step_ and kind in ('board', 'push'): marks[s.bus] = 'active'
    hit = {}
    if step_ and kind in ('pop', 'push', 'return', 'board'):
        hit = {s.neighbor if kind == 'push' else s.stop: 'active'}
    waiting = [f'stop {a}: {r}' for a, r in (s.queue or [])] if s._phase != 'end' else []
    return [table('Routes (shaded = already ridden)', ['bus', 'stops'], [[i, ', '.join(map(str, r))] for i, r in enumerate(routes)], mark=marks),
            mapping('Stop → buses that serve it', {k: ','.join(map(str, v)) for k, v in (s.stop_buses or {}).items()}, mark=hit),
            queue('Stops to visit (stop: rides used)', waiting)]

def stop815(s):
    if s.stop == s._args['target']: return False
    s.__dict__['_kind815'] = 'pop'
    return True

def stop_say815(s):
    fresh = [b for b in s.stop_buses.get(s.stop, []) if b not in s.used_buses]
    if s.rides == 0: return f'Nothing has been ridden yet. Look up which buses serve the source: bus {listed(fresh)}.'
    if fresh: return f'Look up stop {s.stop}. Bus {listed(fresh)} has not been ridden, so changing onto it opens new stops.'
    on = s.stop_buses[s.stop]
    return f'Only bus {listed(on)} comes here, and {"it was" if len(on) == 1 else "they were"} already ridden. Nothing new: each bus is boarded once.'

def push_say815(s):
    if s.neighbor == s._args['target']: return f'Bus {s.bus} stops at the target. It joins the queue at {s.rides + 1} rides.'
    rides = f'{s.rides + 1} ride{"s" if s.rides else ""}'
    before = [n for n in s._args['routes'][s.bus][:s._args['routes'][s.bus].index(s.neighbor)] if any(a == n and r == s.rides + 1 for a, r in s.queue)]
    if before: return f'Stop {s.neighbor} is on the same bus, so it also costs {rides}. It queues behind stop {before[-1]}.'
    return f'Riding bus {s.bus} gets to stop {s.neighbor} with {rides} in total. Queue it to look for changes there.'

scene(815, 'fast', view=view815f, start='queue=deque',
      plan=['Index: stop → the buses serving it', 'Take a stop; board its unused buses', 'Queue every new stop of that bus'],
      intro='No need to compare routes with each other. Note which buses serve each stop, then search outward from stop 1. Every bus is boarded at most once.',
      steps=[step('stop,rides=queue.popleft()', plan=1, tone='move', where=stop815, title=lambda s: f'At stop {s.stop}, {s.rides} ride{"" if s.rides == 1 else "s"} so far', say=stop_say815),
             step('used_buses.add(bus)', plan=1, tone='good', where=tag815('board'), title=lambda s: f'Board bus {s.bus} (ride {s.rides + 1})',
                  say=lambda s: f'Mark bus {s.bus} as ridden. Boarding it again later could never use fewer rides.' if s.rides == 0 else f'Changing to bus {s.bus} at stop {s.stop} makes it ride {s.rides + 1}. Its other stops all become reachable at once.'),
             step('queue.append((neighbor', plan=2, tone='info', where=tag815('push'), title=lambda s: f'Stop {s.neighbor} is reachable', say=push_say815),
             step('return rides', plan=1, tone='good', before=True, where=tag815('return'), title=lambda s: f'Stop {s.stop} is the target',
                  say=lambda s: f'Stops leave the queue in order of rides, so {s.rides} is the fewest possible.')],
      gap=gap815f,
      outro=lambda s: f'{s._result} buses. Each stop and each route was handled at most once, with no pairwise comparison.')

# ---------------------------------------------------------------- 827 Making A Large Island
example(827, {'grid': [[1, 1, 0], [1, 0, 0], [0, 1, 1]]}, 6)

def flood827(grid, start):
    seen, todo = {start}, [start]
    while todo:
        for r, c in near(todo.pop(), len(grid), len(grid)):
            if grid[r][c] == 1 and (r, c) not in seen: seen.add((r, c)); todo.append((r, c))
    return seen

def flipped827(s):
    old = s._args['grid']
    return next(((r, c) for r, row in enumerate(s.grid) for c, v in enumerate(row) if v != old[r][c]), None)

def view827b(s):
    step_ = s._phase == 'step'
    grid_ = s.grid if step_ and s.grid else s._args['grid']
    marks = {}
    if step_:
        flip = flipped827(s)
        if s._kind827 == 'island': marks = {p: 'info' for p in flood827(grid_, (s.r, s.c))}
        elif flip: marks = {p: 'good' for p in flood827(grid_, flip)}
        if flip: marks[flip] = 'active'
    if s._phase == 'end':
        grid_ = [[1, 1, 0], [1, 1, 0], [0, 1, 1]]
        marks = {p: 'good' for p in flood827(grid_, (1, 1))}
        marks[1, 1] = 'active'
    return [grid('Grid (orange = filled water cell, blue = island counted)', grid_, mark=marks)]

def island827(s):
    s.__dict__['_kind827'] = 'island'
    return True

def trial827(s):
    s.__dict__['_kind827'] = 'trial'
    return True

def island_title827(s):
    flip = flipped827(s)
    return f'{"Trial (%d, %d)" % flip if flip else "As given"}: an island of {s.area}'

def island_say827(s):
    flip, cells = flipped827(s), flood827(s.grid, (s.r, s.c))
    if not flip: return f'Before changing anything, flood the island containing ({s.r}, {s.c}) and count its {s.area} cells.'
    if flip in cells: return f'With ({flip[0]}, {flip[1]}) filled, flooding finds {s.area} joined cells. This counting starts from scratch.'
    return f'This island of {s.area} does not touch ({flip[0]}, {flip[1]}), yet it is counted again in this trial.'

def trial_say827(s):
    flip = flipped827(s)
    size = len(flood827(s.grid, flip))
    return f'Filling ({flip[0]}, {flip[1]}) makes a {size}-cell island through it. Best so far is {s.answer}. Then the cell goes back to water.'

scene(827, 'brute', view=view827b,
      plan=['Measure the islands as they are', 'Turn one water cell into land', 'Re-measure everything, keep the best'],
      intro='You may turn one water cell into land. Which choice makes the largest island? The direct way: try every water cell and measure the whole grid again each time.',
      steps=[step('best=max(best,area)', plan=2, tone='info', where=island827, title=island_title827, say=island_say827),
             step('answer=largest()', plan=0, tone='move', where=trial827, title=lambda s: f'Without any change the best is {s.answer}',
                  say='This is the value to beat. Now try each water cell in turn.'),
             step('answer=max', plan=2, tone='good', where=trial827, title=lambda s: f'Trial ({flipped827(s)[0]}, {flipped827(s)[1]}) is done', say=trial_say827)],
      routine={'while stack': 'one flood of one island; the step shows the whole island', 'for nr,nc in': 'the four sides inside that flood; the step shows the finished island'},
      gap=lambda s: 'Also scanned, not drawn: cells that start nothing. Islands skip water and counted cells; trials skip land.',
      outro=lambda s: f'Filling (1, 1) gives {s._result}. Every trial flooded the whole grid again, although only one cell had changed.',
      facts=lambda s: [('answer', s.answer, 'info')])

def touching827(s):
    return sorted({s.labels[r][c] for r, c in near((s.row, s.col), len(s.grid), len(s.grid)) if s.labels[r][c]})

def view827f(s):
    step_, kind = s._phase == 'step', s._kind827
    labels = s.labels or [[0] * len(s._args['grid'])] * len(s._args['grid'])
    marks, ptr = {}, []
    if step_ and kind == 'size':
        marks = {(r, c): 'active' for r, row in enumerate(labels) for c, v in enumerate(row) if v == s.island}
    if step_ and kind == 'try':
        ids = touching827(s)
        marks = {(r, c): 'info' for r, row in enumerate(labels) for c, v in enumerate(row) if v in ids}
        marks[s.row, s.col] = 'active'
    areas = s.areas or {}
    rows = [[i, a] for i, a in areas.items()]
    shown = [[v if v else '·' for v in row] for row in labels] if s.labels is not None else [['?' if v else '·' for v in row] for row in s._args['grid']]
    if s._phase == 'end':
        marks = {p: 'good' for p in flood827([[1, 1, 0], [1, 1, 0], [0, 1, 1]], (1, 1))}
        marks[1, 1] = 'active'
    ids = touching827(s) if step_ and kind == 'try' else []
    return [grid('Island number on each land cell (? = not yet, · = water)', shown, mark=marks),
            table('Island sizes', ['island', 'cells'], rows, mark={k: 'info' for k, (i, _) in enumerate(rows) if i in ids}, side=True)]

def tag827(kind):
    def where(s):
        s.__dict__['_kind827'] = kind
        return True
    return where

def sum827(s):
    ids = touching827(s)
    return ' + '.join(['1'] + [str(s.areas[i]) for i in ids]) + f' = {1 + sum(s.areas[i] for i in ids)}'

def try_say827(s):
    ids = touching827(s)
    sides = [s.labels[r][c] for r, c in near((s.row, s.col), len(s.grid), len(s.grid)) if s.labels[r][c]]
    if len(sides) > len(ids): return f'{len(sides)} land neighbors, but only {len(ids)} different island{"s" if len(ids) > 1 else ""}. Using a set of numbers counts each island once.'
    return f'This cell touches {"islands" if len(ids) > 1 else "island"} {listed(ids)}. Filling it adds itself plus {"those sizes" if len(ids) > 1 else "that size"}, read from the table.'

scene(827, 'fast', view=view827f,
      plan=['Number each island and store its size', 'For each water cell, list adjacent islands', 'Add 1 plus those sizes; keep the best'],
      intro='Filling one cell only joins the islands that touch it. So measure each island once, write its number on its cells, and every water cell becomes a quick addition.',
      steps=[step('areas[island]=area', plan=0, tone='info', where=tag827('size'), title=lambda s: f'Island {s.island} has {s.area} cells',
                  say=lambda s: 'Flood it once, stamping its number on every cell and recording the size under that number.' if s.island == 1 else f'The next unnumbered land starts island {s.island}. No later step will need to walk these cells again.'),
             step('best=max(areas', plan=2, tone='move', where=tag827('base'), title=lambda s: f'Without any change the best is {s.best}',
                  say='The largest existing island is the value to beat. Now price each water cell.'),
             step('best=max(best,1+sum', plan=2, tone='good', where=tag827('try'), title=lambda s: f'Water cell ({s.row}, {s.col}): {1 + sum(s.areas[i] for i in touching827(s))} cells',
                  calc=sum827, say=try_say827)],
      routine={'while stack': 'numbering one island; the step shows every cell stamped', 'for nr,nc in': 'the four sides inside that flood; the step shows the finished island'},
      gap=lambda s: 'Also scanned: cells that start nothing. Numbering skips water and numbered cells; pricing skips land.',
      outro=lambda s: f'Filling (1, 1) gives {s._result}. Each land cell was flooded once, and each water cell only looked at its four neighbors.',
      facts=lambda s: [(k, s[k], 'info') for k in ('best', 'row', 'col')])
