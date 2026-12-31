"""C. Trees & Graphs, Group A."""
from scene import *

names = lambda nodes: ', '.join(fmt(n) for n in nodes)

def andj(items):
    items = [fmt(x) for x in items]
    return ', '.join(items[:-1]) + ' and ' + items[-1] if len(items) > 1 else ''.join(items)
def quoted(words): return andj(f'"{w}"' for w in words)
def up(root, node):
    """(parent, side) of a tree node, or (None, '') for the root."""
    todo = [root]
    while todo:
        n = todo.pop()
        for side, c in (('left', n.left), ('right', n.right)):
            if c is not None:
                if c.id == node.id: return n, side
                todo.append(c)
    return None, ''
def kids(n): return [c for c in (n.left, n.right) if c is not None]

# ---------------------------------------------------------------- 104 Maximum Depth of Binary Tree
example(104, {'root': [1, 2, 3, 4, None, None, 5, None, 6]}, 4)
def ht104(n): return 0 if n is None else 1 + max(ht104(n.left), ht104(n.right))
def waiting104(s): return {t[0].id for t in s.stack or [] if t[0] is not None}
def popped104(s):
    """Nodes already taken off the pile: a node is only pushed once its parent was taken."""
    waiting, out, todo = waiting104(s), set(), [s._init.root]
    while todo:
        n = todo.pop()
        if n is None or n.id in waiting: continue
        out.add(n.id)
        if s.node is None or n.id != s.node.id: todo += [n.left, n.right]
    return out
def view104b(s):
    cur = s.node if s._phase == 'step' else None
    done, wait = popped104(s) if s.stack is not None else set(), waiting104(s)
    return [tree('Tree · blue = waiting on the stack', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={**{i: 'done' for i in done}, **{i: 'info' for i in wait}, **({cur.id: 'active'} if cur else {})}),
            stack('Stack (last in, first out)', s.stack or [], show=lambda x: f'{fmt(x[0].val)} at depth {x[1]}', side=True)]
def deeper104(s): return s.best > (s._prev.best or 0)
scene(104, 'brute', view=view104b, start='while stack',
      plan=['Take a node off the stack and record its depth', 'Put its children on the stack, one level deeper'],
      intro='Walk the whole tree with a stack: a list where the newest entry is taken first. Each waiting node carries its own depth, so nothing else has to remember how far down it is.',
      steps=[step('best=max(best,depth)', plan=0, tone=lambda s: 'good' if deeper104(s) else 'info',
                  title=lambda s: f'Take node {fmt(s.node)}, at depth {s.depth}',
                  calc=lambda s: f'max({s._prev.best or 0}, {s.depth}) = {s.best}',
                  say=lambda s: (f'A new deepest level: {s.best}.' if deeper104(s) else f'Not deeper than {s.best}, so the record stays.') + (' It has no children, so this path ends here.' if s.node.left is None and s.node.right is None else '')),
             step('stack.append((node.left', plan=1, tone='move', where=lambda s: s.node.left is not None,
                  title=lambda s: f'Add left child {fmt(s.node.left)}', calc=lambda s: f'depth {s.depth} + 1 = {s.depth + 1}',
                  say=lambda s: 'It waits on the stack with its depth attached.' + (' The right child goes on top of it, so that side is visited first.' if s.node.right else '')),
             step('stack.append((node.right', plan=1, tone='move', where=lambda s: s.node.right is not None,
                  title=lambda s: f'Add right child {fmt(s.node.right)}', calc=lambda s: f'depth {s.depth} + 1 = {s.depth + 1}',
                  say=lambda s: 'The newest entry on the stack is taken next' + (', so the left child waits until this branch is finished.' if s.node.left else '.'))],
      facts=lambda s: cards(s, 'node depth best:good stack'),
      outro=lambda s: f'The deepest node is {s._result} levels down. Every node was visited once, but each waiting node needed a hand-written depth tag.')

def view104f(s):
    cur = s._call.root if s._phase == 'step' and s._call else None
    back = {c.root.id: c.ret for c in s._calls if c.done and isinstance(c.root, Node)}
    asking = {n.id: 'info' for n in (cur.left, cur.right) if n is not None and n.id not in back} if cur else {}
    return [tree('Tree · number under a node = the depth it reported', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 sub=back, mark={**{n: 'done' for n in back}, **asking})]
kid104 = lambda n: ht104(n)
scene(104, 'fast', view=view104f, start='if not root',
      plan=['Ask both children for their depth', 'Add one for this node and report the larger'],
      intro='The depth of a tree is one (for the root) plus the deeper of its two subtrees. So each node can ask its children the same question and combine the replies.',
      steps=[step('left_depth=maxDepth(root.left)', before=True, plan=0, tone='info', where=lambda s: s._call.root.left is not None or s._call.root.right is not None,
                  title=lambda s: f'Node {fmt(s._call.root)} asks its children',
                  say=lambda s: f'Node {fmt(s._call.root)} cannot know its depth yet. It waits while the blue ' + ('children answer, left first.' if s._call.root.left and s._call.root.right else 'child answers.') ),
             step('return 1+max', plan=1, tone='good', where=tag('report'),
                  title=lambda s: f'Node {fmt(s._call.root)} reports {s._ret}',
                  calc=lambda s: f'1 + max({kid104(s._call.root.left)}, {kid104(s._call.root.right)}) = {s._ret}',
                  say=lambda s: 'A leaf has two empty sides, which count as 0, so it reports 1 (itself).' if s._call.root.left is None and s._call.root.right is None else
                      f'Left side {kid104(s._call.root.left)}, right side {kid104(s._call.root.right)}' + (' (an empty side counts 0)' if not (s._call.root.left and s._call.root.right) else '') + f'. Keep the deeper one and add this node.')],
      facts=lambda s: cards(s, 'root left_depth right_depth', **({} if s._tag else dict(left_depth=None, right_depth=None))),
      outro=lambda s: f'The root reports {s._result}. Depths were built from the leaves upward, so no depth tags or hand-made stack were needed.')

# ---------------------------------------------------------------- 543 Diameter of Binary Tree
example(543, {'root': [1, 2, None, 4, 5, 6, None, None, 7]}, 4)
def ht543(n): return 0 if n is None else 1 + max(ht543(n.left), ht543(n.right))
def thru543(n): return ht543(n.left) + ht543(n.right)
def best543(s): return max([thru543(c.node) for c in s._calls if c.name == 'diameter' and isinstance(c.node, Node)], default=0)
def longest543(root):
    """The nodes on the longest path, to mark in the final picture."""
    todo, best = [root], root
    while todo:
        n = todo.pop()
        if thru543(n) > thru543(best): best = n
        todo += kids(n)
    out = {best: 'good'}
    for n in (best.left, best.right):
        while n is not None: out[n] = 'good'; n = n.left if ht543(n.left) >= ht543(n.right) else n.right
    return out
def view543b(s):
    cur = s._call.node if s._phase == 'step' and s._call else None
    sub = {n.id: f'height {ht543(n)}' for n in (cur.left, cur.right) if n is not None} if cur else {}
    seen = [c.node for c in s._calls if c.name == 'diameter' and c.done and isinstance(c.node, Node)]
    if s._phase == 'end': return [tree('Tree · blue = the two branches being measured', s._init.root, mark=longest543(s._init.root))]
    return [tree('Tree · blue = the two branches being measured', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub,
                 mark={**{n.id: 'done' for n in seen}, **{i: 'info' for i in sub}})]
def inner543(s): return s._ret
def bend543(s):
    n = s._call.node; l, r = ht543(n.left), ht543(n.right)
    if s._call.node.id == s._init.root.id:
        return f'Both branches are walked to the bottom to measure them: {l} levels on the left, {r} on the right. Each level is one edge of the path.'
    if s.through == 0: return f'{fmt(n)} is a leaf. With no branch on either side, no path can bend here.'
    old = max(thru543(c.node) for c in s._calls if c.name == 'diameter' and c.id != s._call.id and isinstance(c.node, Node))
    if s.through > old: return f'{l} edges down the left plus {r} down the right beats the {old} found at the root, so the longest path need not use the root.'
    side = 'left' if l else 'right'
    return f'Only the {side} branch exists under {fmt(n)}, so this path is short. Measuring it still meant walking that branch again.'
def keep543(s):
    n = s._call.node
    if s.through < s._ret: return f'A path lower down has {s._ret} edges, more than the {s.through} through {fmt(n)}, so the lower one is kept.'
    if s.through > 1: return f'The {s.through} edges bending at {fmt(n)} beat anything found entirely below it.'
    return f'Nothing below {fmt(n)} is longer than the single edge starting at it.'
scene(543, 'brute', view=view543b, start='return diameter',
      plan=['Measure both branches and add them: the path bending here', 'Keep the best of this node and both subtrees'],
      intro='A longest path climbs up to one topmost node and comes down again. So try every node as that bend: add the heights of its two branches.',
      steps=[step('through=height', plan=0, tone='info',
                  title=lambda s: f'Bend at {fmt(s._call.node)}: {s.through} edge' + ('' if s.through == 1 else 's'),
                  calc=lambda s: f'{ht543(s._call.node.left)} + {ht543(s._call.node.right)} = {s.through}',
                  say=bend543),
             step('return max(through', plan=1, tone=lambda s: 'good' if s._ret >= best543(s) else 'info', where=lambda s: s._call.node.left is not None or s._call.node.right is not None,
                  title=lambda s: f'Best inside the subtree of {fmt(s._call.node)}: {s._ret}',
                  calc=lambda s: f'max({s.through}, {max(c.ret for c in s._calls if c.parent == s._call.id and c.name == "diameter")}) = {s._ret}',
                  say=keep543)],
      facts=lambda s: cards(s, 'node through:good'),
      outro=lambda s: f'The longest path, in green, has {s._result} edges and never touches the root. Every node re-walked its whole subtree to get heights: that repeated work is what to remove.')

def view543f(s):
    cur = s._call.node if s._phase == 'step' and s._call else None
    back = {c.node.id: f'height {c.ret}' for c in s._calls if c.done and isinstance(c.node, Node)}
    if cur and s._ret is not None: back[cur.id] = f'height {s._ret}'
    if s._phase == 'end': return [tree('Tree · height = nodes on the longest way down', s._init.root, sub=back, mark=longest543(s._init.root))]
    return [tree('Tree · height = nodes on the longest way down', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 sub=back, mark={i: 'done' for i in back})]
up543 = lambda s: s.best > (s._prev.best or 0)
def wait543(s):
    n = s._call.node
    if n.id == s._init.root.id: return 'The root needs both branch heights first: for its own height, and for the path that bends at it.'
    if len(kids(n)) == 2: return f'{fmt(n)} has two children. Both heights must come back before anything can be checked here.'
    side = 'left' if n.left else 'right'
    return f'{fmt(n)} has only a {side} child, so one side will count 0 and the other is still unknown.'
def height543(s):
    n = s._call.node
    if n.id == s._init.root.id: return 'The root has no parent, so this height goes unused. The answer is the best path recorded along the way.'
    if not kids(n): return f'{fmt(n)} is a leaf, so its height is 1: just itself.'
    if len(kids(n)) == 1: return f'Only one side of {fmt(n)} exists, so that branch plus {fmt(n)} is what the parent can extend.'
    if s.left == s.right: return f'A path going up can use only one side of {fmt(n)}. Both are {s.left} high, so either will do.'
    return f'A path going up can use only one side of {fmt(n)}, so the taller one, {max(s.left, s.right)}, is passed on.'
def best543f(s):
    if up543(s): return f'Longer than {s._prev.best or 0}, so the best becomes {s.best}.'
    if s.left + s.right == s.best and s.best: return f'This only ties the best of {s.best}, so nothing changes.'
    if not s.left + s.right: return 'No edges at all can bend at a leaf, so the best stays.'
    return f'{s.left + s.right} is shorter than the {s.best} found lower down, so the best stays.'
scene(543, 'fast', view=view543f, start='height(root)',
      plan=['Get both branch heights from the children', 'Check the path that bends here', 'Report this height to the parent'],
      intro='Walk the tree once, bottom up. A node needs its branch heights anyway to report its own height, and at that same moment it can check the path bending through it.',
      steps=[step('left=height(node.left)', before=True, plan=0, tone='info', where=tag('wait', lambda s: s._call.node.left is not None or s._call.node.right is not None),
                  title=lambda s: f'Node {fmt(s._call.node)} waits for its children',
                  say=wait543),
             step('best=max(best,left+right)', plan=1, tone=lambda s: 'good' if up543(s) else 'info',
                  title=lambda s: f'Path bending at {fmt(s._call.node)}: {s.left + s.right} edge' + ('' if s.left + s.right == 1 else 's'),
                  calc=lambda s: f'{s.left} + {s.right} = {s.left + s.right}',
                  say=best543f),
             step('return 1+max', plan=2, tone='move',
                  title=lambda s: f'Node {fmt(s._call.node)} reports height {s._ret}',
                  calc=lambda s: f'1 + max({s.left}, {s.right}) = {s._ret}',
                  say=height543)],
      facts=lambda s: cards(s, 'node left right best:good', **(dict(left=None, right=None) if s._tag == 'wait' else {})),
      outro=lambda s: f'The longest path, in green, has {s._result} edges. Each height was computed exactly once, and every bend was checked during that same walk.')

# ---------------------------------------------------------------- 103 Binary Tree Zigzag Level Order
example(103, {'root': [1, 2, 3, 4, 5, None, 6, None, 7, 8]}, [[1], [3, 2], [4, 5, 6], [8, 7]])
dirs103 = ['left to right', 'right to left']
def view103b(s):
    cur = s._call.node if s._phase == 'step' and s._call and s._call.name == 'visit' else None
    levels = s._result if s._phase == 'end' else (s.levels or [])
    filed = {v for r in levels for v in r}
    row = None
    if s._phase == 'step': row = s._call.depth if cur else s.depth
    nodes = [c.node for c in s._calls if isinstance(c.args.get('node'), Node)]
    return [tree('Tree · green = already filed', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={n.id: 'done' for n in nodes if n.val in filed}),
            chips('Values filed, one box per level', [f'level {i}:  {names(r)}' for i, r in enumerate(levels)], mark={row: 'active'} if row is not None else {})]
def file103(s):
    n = s._call.node; d = s._call.depth; row = s.levels[d]; p, side = up(s._init.root, n)
    if p is None: return f'Each level gets its own list, opened the first time the walk reaches that depth. The root {fmt(n)} opens level 0.'
    if len(row) == 1:
        if d == 1: return f'The walk goes left first: {fmt(n)} is one step below the root, a depth not seen before.'
        if n.left or n.right: return f'{fmt(n)} hangs under {fmt(p)}, one level deeper again, so another list is opened.'
        return f'{fmt(n)} is the first node at depth {d}. It is a leaf, so the walk now climbs back up.'
    if len(row) == 2 and d == 2: return f'{fmt(n)} is the {side} child of {fmt(p)}. Left branches are walked first, so {fmt(row[0])} is already in place before it.'
    if d == 1: return f'Only now is the right side of the root started. {fmt(n)} joins {fmt(row[0])} on level 1.'
    if len(row) == 2: return f'{fmt(n)} sits under {fmt(p)}, further right than {fmt(row[0])}, so it is filed after it.'
    return f'{fmt(n)} comes from the right half of the tree, under {fmt(p)}, so it lands at the end of level {d}.'
def flip103(s):
    if s.depth == 1: return 'Zigzag means every second level reads right to left, so the finished list for level 1 is flipped.'
    return f'Level {s.depth} is odd too: {andj(s.levels[s.depth])} must read right to left. Levels 0 and 2 stay as filed.'
scene(103, 'brute', view=view103b, start='visit(root,0)',
      plan=['Walk the tree and file each value under its level', 'Afterwards, reverse every other level'],
      intro='Visit left children before right children and file nodes by depth. This fills each level from left to right. Reverse the odd levels after the walk.',
      steps=[step('levels[depth].append', plan=0, tone='info', title=lambda s: f'File {fmt(s._call.node)} under level {s._call.depth}',
                  say=file103),
             step('levels[depth].reverse', plan=1, tone='move', title=lambda s: f'Reverse level {s.depth}', calc=lambda s: f'{names(reversed(s.levels[s.depth]))} → {names(s.levels[s.depth])}',
                  say=flip103)],
      facts=lambda s: cards(s, 'node depth levels:good'),
      outro=lambda s: f'Every second level is now flipped. It works, but those levels were written one way and then rewritten.')

def taken103(s):
    if s.queue is None or s._phase == 'start': return set()
    waiting, out, todo = {n.id for n in s.queue}, set(), [s._init.root]
    while todo:
        n = todo.pop()
        if n is None or n.id in waiting: continue
        out.add(n.id)
        if s.node is None or n.id != s.node.id: todo += [n.left, n.right]
    return out
def view103f(s):
    step_ = s._phase == 'step'
    q = list(s.queue or [])
    ans = s._result if s._phase == 'end' else (s.answer or [])
    building = s._tag in ('write', 'queue')
    rows = [[i, names(r), dirs103[i % 2]] for i, r in enumerate(ans)]
    if building: rows.append([len(ans), names(s.level), dirs103[len(ans) % 2]])
    fresh = step_ and s.level is not None and not s.level
    if s._tag == 'flip' and q: rows.append([len(ans), 'next', dirs103[len(ans) % 2]])
    if fresh: rows.append([len(ans), '…', dirs103[len(ans) % 2]])
    return [tree('Tree · blue = waiting in the queue', s._init.root, ptr=[('taken', s.node, 'active')] if building else [],
                 mark={**{i: 'done' for i in taken103(s)}, **{n.id: 'info' for n in q}, **({s.node.id: 'active'} if building else {})}),
            queue('Queue (front leaves first)', q, show=lambda n: fmt(n), side=True, mark={i: 'active' for i in range(len(q))} if fresh else {}),
            chips('Output per level (arrow = direction filled)', [f'{"→" if d == dirs103[0] else "←"}  {v}' for _, v, d in rows], mark={len(rows) - 1: 'good' if s._tag == 'store' else 'active'} if step_ and rows else {})]
def level103(s):
    n = len(s.answer)
    if n == 0: return 'Everything queued now is exactly one level. This one is written left to right. Children added meanwhile wait for the next round.'
    way = 'front, so it reads right to left' if n % 2 else 'back, so it reads left to right'
    return f'The queue holds {andj(s.queue)}: that is level {n}. Each value will be added at the {way}.'
def write103(s):
    n = s.node; rest = [x for x in s.level if x != n.val]
    if not rest: text = f'{fmt(n)} is the first value of this level.'
    elif s.forward: text = f'{fmt(n)} goes after {andj(rest)}, in the same order the nodes left the queue.'
    else: text = f'{fmt(n)} goes in front of {andj(rest)}, reversing the order without any later flip.'
    return text + ('' if kids(n) else ' It is a leaf, so nothing is queued.')
def child(s, side, more):
    c = getattr(s.node, side)
    return f'{fmt(c)} is the {side} child of {fmt(s.node)}. {more}'
def turn103(s):
    if not s.queue: return 'The flag flips after every level, but the queue is empty, so no level is left to use it.'
    return f'Now waiting: {andj(s.queue)}, still left to right. Only the writing direction changes for them.'
scene(103, 'fast', view=view103f, start='while queue',
      plan=['Freeze the queue length: that is one whole level', 'Take nodes left to right, add at back or front', 'Store the level and flip the direction'],
      intro='A queue visits the tree level by level. To zigzag, keep that same visiting order and change only where each value is written: at the back, or at the front.',
      steps=[step('level=deque', plan=0, tone='move', title=lambda s: f'Level {len(s.answer)}: {len(s.queue)} node' + ('s' if len(s.queue) > 1 else '') + ' waiting',
                  say=level103),
             step('if node.left', before=True, plan=1, tone='info', where=tag('write'), title=lambda s: f'Write {fmt(s.node)} at the ' + ('back' if s.forward else 'front'),
                  calc=lambda s: f'level so far: {names(s.level)}',
                  say=write103),
             step('queue.append(node.left', plan=1, tone='move', where=tag('queue'), title=lambda s: f'Queue {fmt(s.node.left)}', say=lambda s: child(s, 'left', 'It waits for the next level.')),
             step('queue.append(node.right', plan=1, tone='move', where=tag('queue'), title=lambda s: f'Queue {fmt(s.node.right)}', say=lambda s: child(s, 'right', 'It waits for the next level.')),
             step('answer.append', plan=2, tone='good', where=tag('store'), title=lambda s: f'Store level {len(s.answer) - 1}', calc=lambda s: f'[{names(s.answer[-1])}]',
                  say='Every node that was in the queue when this level began has been written, so the level is complete.'),
             step('forward=not forward', plan=2, tone='move', where=tag('flip'), title='Flip the writing direction',
                  say=turn103)],
      facts=lambda s: cards(s, 'forward node level queue', **({} if s._tag in ('write', 'queue') else dict(node=None))),
      outro=lambda s: f'Each value was written once, directly in its final place. No level was rewritten.')

# ---------------------------------------------------------------- 105 Construct Binary Tree from Preorder and Inorder
example(105, {'preorder': [1, 2, 4, 5, 3, 6], 'inorder': [4, 2, 5, 1, 3, 6]}, [1, 2, 3, 4, 5, None, 6])
def side105(s, c, parent):
    ino = s._args['inorder']; pre = s._args['preorder']
    return 'L' if ino.index(c) < ino.index(parent) else 'R'
def tree105(s, items):
    """items=[(call id, parent call id, value)] -> nary panel of the tree built so far."""
    val = {i: v for i, _, v in items}; cur = s._call.id if s._phase == 'step' and s._call else None
    rows = [(i, p if p in val else None, v, 'active' if i == cur else 'done', side105(s, v, val[p]) if p in val else '') for i, p, v in items]
    return nary('Tree built so far (L = left child, R = right)', rows)
def items105b(s):
    return [(c.id, c.parent, c.preorder[0]) for c in s._calls if c.args.get('preorder')]
def view105b(s):
    pre, ino = s._args['preorder'], s._args['inorder']
    c = s._call if s._phase == 'step' else None
    has = c is not None and bool(c.preorder)
    r = pre.index(c.preorder[0]) if has else None
    lo = ino.index(c.inorder[0]) if has else None
    hi = lo + len(c.inorder) - 1 if has else None
    m = ino.index(c.preorder[0]) if has else None
    split = has and s.root is not None and s.root.val == c.preorder[0]
    return [array('Preorder', pre, small=True, ptr=[('root', r, 'active')], mark={**span(r + 1, r + len(c.preorder) - 1), r: 'active'} if has else {}),
            array('Inorder', ino, small=True, window=(lo, hi), mark={**(span(lo, m - 1, 'alt') if split else {}), **(span(m + 1, hi, 'pink') if split else {}), **({m: 'active'} if split else {})}),
            tree105(s, items105b(s) if s._phase != 'start' else [])]
def left105(s): return list(s._call.inorder[:s._call.inorder.index(s._call.preorder[0])])
def right105(s): return list(s._call.inorder[s._call.inorder.index(s._call.preorder[0]) + 1:])
def above105b(s):
    """(parent value, side) of the piece being built."""
    by = {c.id: c for c in s._calls}; p = by[s._call.parent].preorder[0]
    return p, 'left' if side105(s, s._call.preorder[0], p) == 'L' else 'right'
def root105(s):
    if s._call.parent not in {c.id for c in s._calls if c.args.get('preorder')}: return 'The very first preorder value is the root of the whole tree.'
    p, side = above105b(s); piece = s._call.preorder
    return f'This piece is the {side} subtree of {fmt(p)}. Its preorder is {names(piece)}, so {fmt(piece[0])} comes first and is its root.'
def parts105(s):
    l, r = left105(s), right105(s); v = s._call.preorder[0]
    if not l and not r:
        p, side = above105b(s)
        return f'{fmt(v)} is the only value left for the {side} side of {fmt(p)}, so it is a leaf.'
    if not l: return f'Nothing comes before {fmt(v)} here, so its left side is empty. {andj(r)} goes right.'
    one = len(l) == 1
    return f'{andj(l)} {"sits" if one else "sit"} before {fmt(v)} in inorder, so {"it goes" if one else "they go"} left. {andj(r)} {"comes" if len(r) == 1 else "come"} after it and {"goes" if len(r) == 1 else "go"} right.'
def done105(s):
    r = s.root; v = fmt(r)
    if s._call.preorder[0] == s._args['preorder'][0]: return f'Left child {fmt(r.left)} and right child {fmt(r.right)} are both built, so the root {v} holds the whole tree.'
    if r.left is None: return f'{v} has only a right child, {fmt(r.right)}. This subtree is finished and goes back to the root.'
    return f'{fmt(r.left)} on the left and {fmt(r.right)} on the right are hung under {v}. Hand {v} back to its parent.'
scene(105, 'brute', view=view105b,
      plan=['The first preorder value is the root', 'Find it in inorder to split left from right', 'Build each side the same way'],
      intro='Preorder lists a root before its subtrees. Inorder lists the left subtree, then the root, then the right subtree. Together they pin down the tree.',
      steps=[step('value=preorder[0]', plan=0, tone='info', title=lambda s: f'{fmt(s._call.preorder[0])} is the root of this piece',
                  say=root105, where=lambda s: len(s._call.preorder) > 1),
             step('root=TreeNode', plan=1, tone='move', title=lambda s: f'Split inorder at {fmt(s._call.preorder[0])}',
                  calc=lambda s: f'left [{names(left105(s))}] · right [{names(right105(s))}]', say=parts105),
             step('root.right=buildTree', plan=2, tone='good',
                  title=lambda s: f'Subtree of {fmt(s._call.preorder[0])} is complete', say=done105, where=lambda s: len(s._call.preorder) > 1)],
      facts=lambda s: cards(s, 'preorder inorder value split'),
      outro=lambda s: 'The tree is rebuilt. Each call searched inorder from the start and copied slices of both lists, which costs extra on tall trees.')

def items105f(s):
    out, k = [], 0
    for c in s._calls:
        if c.name == 'build' and c.left <= c.right:
            if k < s.cursor: out.append((c.id, c.parent, s._args['preorder'][k]))
            k += 1
    return out
def view105f(s):
    pre, ino = s._args['preorder'], s._args['inorder']
    step_ = s._phase == 'step'
    c = s._call if step_ else None
    cursor = s.cursor if s.cursor is not None else 0
    root = None if not step_ or s.value is None else pre.index(s.value)
    lo, hi = (c.left, c.right) if step_ else (None, None)
    m = s.split if step_ and s.split is not None and lo <= s.split <= hi else None
    return [array('Preorder · "cursor" is the next root to use', pre, small=True, ptr=[('root', root, 'active'), ('next', cursor if step_ or s._phase == 'start' else None, 'alt')], ends=True, mark=span(0, cursor - 1, 'done') if cursor else {}),
            array('Inorder · a map already knows each position', ino, small=True, window=(lo, hi), mark={**(span(lo, m - 1, 'alt') if m is not None else {}), **(span(m + 1, hi, 'pink') if m is not None else {}), **({m: 'active'} if m is not None else {})}),
            tree105(s, items105f(s) if s.cursor else [])]
def above105f(s):
    items = {i: (p, v) for i, p, v in items105f(s)}
    p = items[s._call.id][0]
    if p not in items: return None, ''
    pv = items[p][1]
    return pv, 'left' if side105(s, s.value, pv) == 'L' else 'right'
def next105(s):
    p, side = above105f(s)
    if p is None: return 'One cursor, shared by every call, hands out roots in preorder. The first is 1.'
    return f'This is the {side} side of {fmt(p)}. Its root is the next preorder value, {fmt(s.value)}.'
def split105(s):
    ino = s._args['inorder']; l, r = ino[s.left:s.split], ino[s.split + 1:s.right + 1]
    if not l and not r:
        p, side = above105f(s)
        return f'The range holds only {fmt(s.value)}: take it from the cursor, and it is a leaf, the {side} child of {fmt(p)}.'
    if s.left == 0 and s.right == len(ino) - 1: return f'One map lookup, no searching: {andj(l)} go left, {andj(r)} go right.'
    if not l: return f'{fmt(s.value)} starts its range, so it has no left child. {andj(r)} goes right.'
    return f'{andj(l)} is left of position {s.split} and {andj(r)} is right of it. Two smaller ranges remain to build.'
def done105f(s):
    r = s.root
    if s.left == 0 and s.right == len(s._args['inorder']) - 1: return f'Both calls have returned, so {fmt(r)} has children {fmt(r.left)} and {fmt(r.right)}: the whole tree.'
    if r.left is None: return f'Only the right call produced a node, {fmt(r.right)}. Return {fmt(r)} to the call above.'
    return f'The left call gave {fmt(r.left)}, the right call gave {fmt(r.right)}. Return {fmt(r)} to the call above.'
scene(105, 'fast', view=view105f, start='return build(0',
      plan=['Take the next preorder value as the root', 'Look up its inorder position in the map', 'Build the left range, then the right range'],
      intro='Do not copy lists or search them. Remember where every value sits in inorder, read preorder with a single cursor, and describe each subtree by a range of inorder positions.',
      steps=[step('cursor+=1', plan=0, tone='info', title=lambda s: f'Next root: {fmt(s.value)}',
                  calc=lambda s: f'inorder range {s.left} to {s.right}', say=next105, where=lambda s: s.left < s.right),
             step('root=TreeNode', plan=1, tone='move', title=lambda s: f'{fmt(s.value)} sits at inorder position {s.split}',
                  calc=lambda s: f'left range {s.left}–{s.split - 1}, right range {s.split + 1}–{s.right}' if s.left < s.split < s.right else
                      f'left range {s.left}–{s.split - 1}, right side empty' if s.left < s.split else f'left side empty, right range {s.split + 1}–{s.right}' if s.split < s.right else 'both sides empty',
                  say=split105),
             step('root.right=build', plan=2, tone='good',
                  title=lambda s: f'Range {s.left}–{s.right} is complete', say=done105f, where=lambda s: s.left < s.right)],
      facts=lambda s: cards(s, 'left right cursor value split'),
      outro=lambda s: 'The tree is rebuilt. Each value was used once and found by lookup, so the work grows in line with the number of nodes.')

# ---------------------------------------------------------------- 199 Binary Tree Right Side View
example(199, {'root': [1, 2, 3, None, 5, None, 4, 6]}, [1, 3, 4, 6])
def view199b(s):
    step_ = s._phase == 'step'
    q = list(s.queue or [])
    ans = s._result if s._phase == 'end' else (s.answer or [])
    building = s._tag in ('take', 'queue')
    full = levels199(s._init.root)
    rows = [[i, names(full[i]), v] for i, v in enumerate(ans)]
    if building: rows.append([len(ans), names(s.level), '?'])
    return [tree('Tree · green = visible from the right', s._init.root, ptr=[('taken', s.node, 'active')] if building else [],
                 mark={**{n.id: 'info' for n in q}, **{n: 'good' for n, v in ids199(s) if v in set(ans)}, **({s.node.id: 'active'} if building else {})}),
            queue('Queue (front leaves first)', q, show=lambda n: fmt(n), side=True),
            chips('Levels, left to right (→ marks what is seen)', [f'{names_}  → {seen}' for _, names_, seen in rows], mark={len(rows) - 1: 'active'} if step_ and rows else {})]
def levels199(root):
    out, row = [], [root]
    while row:
        out.append([n.val for n in row]); row = [c for n in row for c in (n.left, n.right) if c]
    return out
def ids199(s):
    out, todo = [], [s._init.root]
    while todo:
        n = todo.pop()
        if n: out.append((n.id, n.val)); todo += [n.left, n.right]
    return out
def take199(s):
    n = s.node; k = kids(n)
    if k: return f'{fmt(n)} joins the level. Its {"children" if len(k) > 1 else "child"} {andj(k)} will be queued next.'
    if s.queue: return f'{fmt(n)} joins the level. It is a leaf, so it adds nothing to the queue.'
    return f'{fmt(n)} is the last node waiting, and it is a leaf: the queue is now empty.'
def see199(s):
    hidden = s.level[:-1]
    if len(s.answer) == 1: return 'The root is alone on its level, so it is certainly visible.'
    if not hidden: return f'{fmt(s.level[0])} is alone on the deepest level, so nothing hides it.'
    if len(s.answer) == 2: return f'{andj(hidden)} stands to the left of {fmt(s.level[-1])} and is hidden behind it.'
    return f'{andj(hidden)} came out of the queue first, so it is further left. Only {fmt(s.level[-1])} shows.'
scene(199, 'brute', view=view199b, start='while queue',
      plan=['Take one whole level from the queue, left to right', 'The last node of the level is the visible one'],
      intro='Standing on the right, only one node per level can be seen: the rightmost one. So list every level in full and keep its last value.',
      steps=[step('if node.left', before=True, plan=0, tone='info', where=tag('take'), title=lambda s: f'Take {fmt(s.node)} from the queue',
                  say=take199),
             step('if node.left', plan=0, tone='move', where=tag('queue', lambda s: s._branch), title=lambda s: f'Queue {fmt(s.node.left)}', say=lambda s: child(s, 'left', 'It belongs to the next level.')),
             step('if node.right', plan=0, tone='move', where=tag('queue', lambda s: s._branch), title=lambda s: f'Queue {fmt(s.node.right)}', say=lambda s: child(s, 'right', 'It belongs to the next level, after everything queued before it.')),
             step('answer.append', plan=1, tone='good', title=lambda s: f'{fmt(s.answer[-1])} is visible on level {len(s.answer) - 1}',
                  calc=lambda s: f'last of [{names(s.level)}] is {fmt(s.answer[-1])}',
                  say=see199)],
      facts=lambda s: cards(s, 'node level queue answer:good', **({} if s._tag else dict(node=None))),
      outro=lambda s: f'From the right you see {fmt(s._result)}. Note that {s._result[-1]} comes from the left branch. Every level was copied into a list just to use its last item.')

def view199f(s):
    step_ = s._phase == 'step'
    cur = s._call.node if step_ else None
    ans = s._result if s._phase == 'end' else (s.answer or [])
    seen = [c.node for c in s._calls if isinstance(c.args.get('node'), Node)] if s._phase != 'start' else []
    return [tree('Tree · green = visible, faded = hidden', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={n.id: 'good' if n.val in ans else 'active' if n == cur else 'dim' for n in seen}),
            chips('First node reached, per level', [f'level {i}:  {v}' for i, v in enumerate(ans)], mark={s._call.depth: 'active'} if step_ and s._call.depth < len(ans) else {})]
def first199(s):
    n = s._call.node; d = s._call.depth; p, side = up(s._init.root, n)
    if p is None: return 'No node at depth 0 has been seen, so record it. Going right first means the first node met at any depth is the rightmost.'
    if side == 'left': return f'{fmt(n)} is a left child, yet the walk found nothing else at depth {d} to its right, so it is visible.'
    if d == 1: return f'The walk goes right first, so {fmt(n)} is reached before its sibling. It claims depth 1.'
    return f'Still heading right: {fmt(n)}, under {fmt(p)}, is the first arrival at depth {d}.'
def hid199(s):
    d = s._call.depth; seen = fmt(s.answer[d]); n = s._call.node
    if d == 1: return f'{seen} got to depth 1 first, so {fmt(n)} sits behind it. Still walk below {fmt(n)}: deeper levels may be new.'
    return f'Depth {d} already belongs to {seen}. {fmt(n)} is hidden, but its child lies at a depth nobody has reached.'
scene(199, 'fast', view=view199f, start='visit(root,0)',
      plan=['Always explore the right child before the left', 'First node reached on a level is visible', 'A later node on that level is hidden'],
      intro='If the walk goes right first, then the first node it meets on any level is the rightmost one. No level lists are needed, only the count of levels already seen.',
      steps=[step('answer.append', plan=1, tone='good', title=lambda s: f'{fmt(s._call.node)} is first on level {s._call.depth}',
                  calc=lambda s: f'level {s._call.depth} has no visible node yet',
                  say=first199),
             step('if depth==len(answer)', plan=2, tone='info', where=lambda s: not s._branch and s._call.node is not None,
                  title=lambda s: f'{fmt(s._call.node)} is hidden', calc=lambda s: f'level {s._call.depth} already shows {fmt(s.answer[s._call.depth])}',
                  say=hid199),
             step('visit(node.left', before=True, plan=0, tone='move', where=lambda s: s._call.node.left is not None and s._call.node.right is not None,
                  title=lambda s: f'Right side of {fmt(s._call.node)} done, now left', say='The left side can only contribute on levels the right side never reached.')],
      facts=lambda s: cards(s, 'node depth answer:good'),
      outro=lambda s: f'Visible nodes: {fmt(s._result)}. One walk, keeping only the answer itself and the current path.')

# ---------------------------------------------------------------- 230 Kth Smallest Element in a BST
example(230, {'root': [5, 3, 7, 2, 4, 6, 8, 1], 'k': 4}, 4)
def all230(root):
    return [] if root is None else all230(root.left) + [root] + all230(root.right)
def view230b(s):
    vals = list(s.values or [])
    cur = s.node if s._tag in ('collect', 'pile') else None
    done = {n.id: 'done' for n in all230(s._init.root) if n.val in vals}
    if s._phase == 'end': done = {n.id: 'good' for n in all230(s._init.root) if n.val == s._result}
    i = s.k - 1 if s._tag == 'pick' else None
    shown = sorted(vals) if s._phase == 'end' else vals
    return [tree('Search tree · green = value collected', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark={**done, **({cur.id: 'active'} if cur else {})}),
            array('Collected values', shown, small=True, mark={s.k - 1: 'good'} if i is not None or s._phase == 'end' else {len(vals) - 1: 'active'} if s._tag == 'collect' else {}, index=False),
            chips('Still to visit (last one first)', ['empty' if x is None else fmt(x) for x in s.stack or []], side=True)]
def got230(s):
    n = len(s.values); total = len(all230(s._init.root)); p, side = up(s._init.root, s.node); v = fmt(s.node)
    if n == 1: return f'Start at the root {v}. Order does not matter, since sorting comes later.'
    if n == total: return f'{v} is last. All {n} are stored, ignoring the tree order.'
    extra = f' Only {s.k} matter, yet all are kept.' if n == s.k + 2 else ''
    return f'{v}, the {side} child of {fmt(p)}, joins the list: {n} values so far.' + extra
def pile230(s):
    k = kids(s.node)
    if not k: return f'{fmt(s.node)} has no children: two empty slots go on the list and are skipped later.'
    if len(k) == 1: return f'{fmt(s.node)} has only {fmt(k[0])}. Its other slot is empty and is skipped later.'
    return f'{andj(k)} are waiting now. The last one added, {fmt(k[1])}, comes out first.'
scene(230, 'brute', view=view230b, start='while stack',
      plan=['Collect every value in the tree', 'Sort them', 'Read the value at place k'],
      intro=lambda s: f'We want the value ranked {s.k} from the smallest. The blunt way ignores that this is a search tree: gather everything, then sort.',
      steps=[step('values.append', plan=0, tone='info', where=tag('collect'), title=lambda s: f'Collect {fmt(s.node)}', say=got230),
             step('stack.extend', plan=0, tone='move', where=tag('pile'), title=lambda s: f'Put the children of {fmt(s.node)} on the list', say=pile230),
             step('values.sort', plan=1, tone='move', title='Sort all the values', say=lambda s: f'All {len(s.values)} values are in order now, even the larger ones that never matter.'),
             step('return values[k-1]', before=True, plan=2, tone='good', where=tag('pick'), title=lambda s: f'Place {s.k} holds {s.values[s.k - 1]}',
                  say=lambda s: f'The list is sorted, so read place {s.k} directly: position {s.k - 1}, counting from 0.')],
      gap=lambda s: 'Empty slots skipped.',
      facts=lambda s: cards(s, 'k node stack values:good', **({} if s._tag in ('collect', 'pile') else dict(node=None))),
      outro=lambda s: f'The answer is {s._result}. All {len(all230(s._init.root))} nodes were visited and sorted to learn about only the {s.k} smallest.')

def taken230(s):
    if s.remaining is None: return []
    return [n.val for n in all230(s._init.root)][:s.k - s.remaining]
def view230f(s):
    step_ = s._phase == 'step'
    cur = s.node if step_ else None
    out = taken230(s) if s._phase != 'end' else [n.val for n in all230(s._init.root)][:s.k]
    waiting = {n.id for n in s.stack or []}
    mark = {**{n.id: 'done' for n in all230(s._init.root) if n.val in out}, **{i: 'info' for i in waiting}}
    if cur: mark[cur.id] = 'active'
    if s._phase == 'end': mark.update({n.id: 'good' for n in all230(s._init.root) if n.val == s._result})
    return [tree('Search tree · blue = waiting on the stack', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=mark),
            chips('Taken, in sorted order', out, mark={len(out) - 1: 'good' if s._phase == 'end' or s.remaining == 0 else 'active'} if out else {}),
            stack('Stack', s.stack or [], show=lambda n: fmt(n))]
def pass230(s):
    n = s.node; v = fmt(n)
    if not n.left:
        if len(s.stack) > 1 and s.remaining == s.k: return f'Nothing lies to the left of {v}, so the leftward walk ends here.'
        return f'{v} has no left child, so nothing under it is smaller. It will be taken next.'
    if len(s.stack) == 1: return f'Anything smaller than {v} lies to its left, so {v} waits on the stack while that side is handled.'
    if len(s.stack) == 2: return f'{v} is smaller than the root but has a left child of its own, so it has to wait too.'
    return f'There is still something smaller than {v} below it. Stack it and keep going left.'
def take230(s):
    n = s.k - s.remaining; v = fmt(s.node)
    if s.remaining == 0: return f'This is place {s.k}. Stop: the root and its right side are never needed.'
    if n == 1: return f'{v} is on top and nothing is left of it, so it is the smallest value in the tree.'
    return f'Everything smaller than {v} has been taken, so it follows {fmt(taken230(s)[-2])} in sorted order.'
def right230(s):
    if s.node: return f'{fmt(s._prev.node)} has a right child. Values just above {fmt(s._prev.node)} live there, so go left from {fmt(s.node)} next.'
    nxt = fmt(s.stack[-1]); v = fmt(s._prev.node)
    if s.k - s.remaining == 1: return f'{v} has no right side, so the next smallest is {nxt}, waiting on top of the stack.'
    return f'No right child under {v} either. Pop again: {nxt} is next.'
scene(230, 'fast', view=view230f, start='while stack or node',
      plan=['Go left as far as possible, remembering each node', 'Take the latest one: it is the next smallest', 'Then move into its right subtree'],
      intro=lambda s: f'In a search tree, everything on the left is smaller and everything on the right is larger. Walking left, node, right yields values in sorted order, so stop after {s.k}.',
      steps=[step('stack.append(node)', plan=0, tone='info', title=lambda s: f'Pass {fmt(s.node)}, keep it for later', say=pass230),
             step('remaining-=1', plan=1, tone=lambda s: 'good' if s.remaining == 0 else 'move', title=lambda s: f'Take {fmt(s.node)}: number {s.k - s.remaining}',
                  calc=lambda s: f'{s.k - s.remaining} of {s.k}', say=take230),
             step('node=node.right', plan=2, tone='move', title=lambda s: f'Go right to {fmt(s.node)}' if s.node else 'Nothing on the right',
                  say=right230)],
      facts=lambda s: cards(s, 'k remaining:alt node stack'),
      outro=lambda s: f'The answer is {s._result}. The walk stopped early: the larger values were never touched and nothing was sorted.')

# ---------------------------------------------------------------- 236 Lowest Common Ancestor of a Binary Tree
example(236, {'root': [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 'p': 6, 'q': 4}, 5)
def ends236(s): return {s.p.id: 'alt', s.q.id: 'alt'}
def ans236(s): return {n.id: 'good' for n in all230(s._init.root) if n.val == s._result}
def view236b(s):
    step_ = s._phase == 'step'
    finding = step_ and s._call.name == 'find'
    cur = s._call.node if finding else s.a if step_ else None
    path = list(s.path or []) if finding else []
    first, second = list(s.first or []), list(s.second or [])
    mark = {**{n.id: 'info' for n in path}, **ends236(s), **({cur.id: 'active'} if cur else {})}
    if s._phase == 'end': mark = {**ends236(s), **ans236(s)}
    at = next((i for i, n in enumerate(first) if n == s.a), None) if step_ and not finding else None
    hl = {} if at is None else {at: 'good' if s.a == s.b else 'bad'}
    return [tree(f'Tree · purple = {fmt(s.p)} and {fmt(s.q)}, blue = current path', s._init.root, ptr=[] if not cur else [('node', cur, 'active')] if finding else [('a', s.a, 'active'), ('b', s.b, 'active')], mark=mark),
            chips(f'Path from the root to {fmt(s.p)}', [fmt(n) for n in first], mark=hl, side=True),
            chips(f'Path from the root to {fmt(s.q)}', [fmt(n) for n in second], mark=hl, side=True)]
def try236(s):
    n = s._call.node; t = s._call.target; v = fmt(n)
    if n == t:
        return f'{names(s.path)} is the route to {fmt(t)}.' + (' Now find the other target.' if t == s.p else ' Both routes are known.')
    again = t == s.q
    if n.id == s._init.root.id:
        return f'The second search starts again from the root, building a separate path for {fmt(t)}.' if again else f'{v} is the root, so every route starts with it. Search below it for {fmt(t)}.'
    if not kids(n):
        if n == s.p: return f'{v} was the first target, but in this search it is just a leaf that is not {fmt(t)}.'
        return f'{v} is a leaf and not {fmt(t)}. There is nothing below it to search.'
    if again and n in (s.first or []): return f'{v} again: nothing from the first search is reused. Look under it for {fmt(t)}.'
    return f'{v} is not {fmt(t)}. Keep it and search {andj(kids(n))}.'
def drop236(s):
    n = s._call.node; p = s.path[-1]
    if p.left is not None and p.left.id == n.id and p.right is not None:
        if n == s.p: return f'Removing {fmt(n)} returns to {fmt(p)}, whose right child {fmt(p.right)} is still unsearched.'
        return f'{fmt(n)} leads nowhere. Back at {fmt(p)}, the right child {fmt(p.right)} is the only hope left.'
    return f'Nothing below {fmt(n)} holds {fmt(s._call.target)}, so it comes off the path.'
def share236(s):
    if s.a.id == s._init.root.id: return f'Every route starts at the root, so {fmt(s.a)} is shared. Keep comparing for a deeper shared node.'
    return f'{fmt(s.a)} is on both routes too, and it is deeper than the root, so it replaces the earlier answer.'
scene(236, 'brute', view=view236b, start='find(root,p,first)',
      plan=['Search for each target, keeping the path walked', 'Dead end: step back and drop the node', 'Compare the paths from the root down'],
      intro=lambda s: f'The lowest common ancestor is the deepest node lying on both routes from the root: to {fmt(s.p)} and to {fmt(s.q)}. So find both routes, then compare them.',
      steps=[step('path.append', plan=0, tone=lambda s: 'good' if s._call.node == s._call.target else 'info',
                  title=lambda s: f'Reached {fmt(s._call.target)}' if s._call.node == s._call.target else f'Try {fmt(s._call.node)} on the way to {fmt(s._call.target)}',
                  say=try236),
             step('path.pop', plan=1, tone='bad', title=lambda s: f'Drop {fmt(s._call.node)}: dead end', say=drop236),
             step('answer=a', plan=2, tone='good', title=lambda s: f'Both routes pass through {fmt(s.a)}', say=share236),
             step('if a is not b', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Routes split: {fmt(s.a)} and {fmt(s.b)}', say=lambda s: f'From here the routes go different ways, so the last shared node, {fmt(s.answer)}, is the answer.')],
      facts=lambda s: cards(s, 'p q' if s._phase == 'start' else 'node target first second' if s._call.name == 'find' else 'a b answer:good first second'),
      outro=lambda s: f'The lowest common ancestor is {s._result}. It took two separate searches and two stored paths.')

def view236f(s):
    step_ = s._phase == 'step'
    cur = s._call.root if step_ else None
    sub = {c.root.id: (f'↑{fmt(c.ret)}' if c.ret is not None else '↑–') for c in s._calls if c.done and isinstance(c.args.get('root'), Node)} if s._phase != 'start' else {}
    if cur and s._tag != 'ask': sub[cur.id] = f'↑{fmt(s._ret)}' if s._ret is not None else '↑–'
    mark = {**{i: 'done' for i in sub}, **ends236(s), **({cur.id: 'active'} if cur else {})}
    if s._phase == 'end': mark = {**ends236(s), **ans236(s)}
    return [tree('Tree · ↑ = what a node reported to its parent (– means nothing)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub, mark=mark)]
def is_end236(s): return s._call.root in (s.p, s.q)
def got236(s): return s._ret
def hit236(s):
    n = s._call.root
    if not is_end236(s): return 'One target came up from the left and the other from the right. No deeper node can contain both.'
    if n == s.p: return 'This is one of the two targets. Stop here: if the other one is below it, this node is the ancestor anyway.'
    return f'{fmt(n)} is the other target. It reports itself upward, without looking any lower.'
def pass236(s):
    n = s._call.root; v = fmt(n)
    if s._ret is None:
        if kids(n): return f'Both children of {v} came back empty, so the whole subtree here holds neither target.'
        p = up(s._init.root, n)[0]
        k = sum(1 for c in s._calls if c.done and c.id != s._call.id and c.ret is None and isinstance(c.args.get('root'), Node))
        if k == 0: return f'{v} is a leaf and neither {fmt(s.p)} nor {fmt(s.q)}, so it sends nothing up to {fmt(p)}.'
        if k == 1: return f'The search has moved to the right half. Leaf {v} is not a target either.'
        return f'{v} is also not a target, so both replies reaching {fmt(p)} are empty.'
    side = 'left' if n.left is not None and s.left is not None else 'right'
    if n.id == s._init.root.id: return f'Only the {side} side of the root found anything. So {fmt(s._ret)} travels to the top and is the answer.'
    return f'Only the {side} child of {v} found something, {fmt(s._ret)}, so {v} simply forwards it.'
scene(236, 'fast', view=view236f, start='if not root',
      plan=['Not a target: ask the left side, then the right', 'Reached p or q: report it upward', 'Hits from both sides: this node is the ancestor', 'Otherwise pass up the single hit, if any'],
      intro=lambda s: f'Ask every subtree one question: did you find {fmt(s.p)} or {fmt(s.q)}? The node where the two answers first meet is the lowest common ancestor.',
      steps=[step('left=lowestCommonAncestor(root.left', before=True, where=tag('ask', lambda s: bool(kids(s._call.root))), plan=0, tone='info',
                  title=lambda s: f'{fmt(s._call.root)} asks its children',
                  say=lambda s: f'{fmt(s._call.root)} is neither {fmt(s.p)} nor {fmt(s.q)}. The search goes down to {fmt(kids(s._call.root)[0])} first' + (f', and to {fmt(kids(s._call.root)[1])} afterwards.' if len(kids(s._call.root)) > 1 else '.')),
             step('return root', plan=lambda s: 1 if is_end236(s) else 2, tone='good', where=lambda s: s._call.root is not None,
                  title=lambda s: f'Found {fmt(s._call.root)}: report it' if is_end236(s) else f'Both sides hit: {fmt(s._call.root)} is the answer',
                  say=hit236),
             step('return left or right', where=tag('pass'), plan=3, tone=lambda s: 'move' if s._ret is not None else 'info',
                  title=lambda s: f'{fmt(s._call.root)} passes up {fmt(s._ret)}' if s._ret is not None else f'{fmt(s._call.root)} has nothing to report',
                  say=pass236)],
      facts=lambda s: cards(s, 'root p q left right', **(dict(left=None, right=None) if s._tag == 'ask' or s._tag is None and is_end236(s) else {})),
      outro=lambda s: f'The lowest common ancestor is {s._result}. One walk did it, with no paths stored.')

# ---------------------------------------------------------------- 133 Clone Graph
POS133 = {1: (.1, 0), 2: (.9, 0), 3: (.9, 1), 4: (.1, 1)}
def orig133(s):
    seen, todo = {}, [s._init.node]
    while todo:
        n = todo.pop()
        if n.val not in seen: seen[n.val] = n; todo += n.neighbors
    return seen
def safe_graph(*args, **kw):
    # The page needs both lists even when empty; the panel builder drops empty ones.
    panel = graph(*args, **kw)
    panel.setdefault('e', []); panel.setdefault('xy', [])
    return panel
def graph133(label, vals, edges, **kw):
    return safe_graph(label, vals, edges, pos=POS133, height=150, **kw)
def both133(s, copies, cur_o=None, done=(), edge=None):
    o = orig133(s); vals = sorted(o)
    und = sorted({tuple(sorted((a, n.val))) for a, x in o.items() for n in x.neighbors})
    have = sorted(c.val for c in copies)
    made = [(c.val, n.val) for c in copies for n in c.neighbors]
    return [graph133('Original graph, addresses A1 to A4', vals, und, sub={v: f'A{v}' for v in vals}, mark={**{v: 'done' for v in done}, **({cur_o: 'active'} if cur_o else {})}),
            graph133('Copy being built, addresses B1 to B4', have, made, directed=True, sub={v: f'B{v}' for v in have}, names={v: f'{v}′' for v in have}, mark={cur_o: 'active'} if cur_o in have else {}, edge_mark={edge: 'good'} if edge else {})]
def view133b(s):
    step_ = s._phase == 'step'
    cur = None; edge = None
    if step_:
        if s.neighbor is not None and s.index is not None:
            cur = s.original.val; edge = (s.original.val, s.neighbor.val)
        elif s.copies is None: cur = s.current.val
    return both133(s, list(s.copies or []), cur, [n.val for n in s.originals or []], edge) + [chips('To do (last one first)', [fmt(n) for n in s.todo or []] if step_ and s.copies is None else [], side=True)]
def found133(s):
    have = [n.val for n in s.originals]; need = [n.val for n in s.current.neighbors if n.val not in have]
    known = [n.val for n in s.current.neighbors if n.val in have]; v = fmt(s.current)
    if len(have) == 1: return f'Start from the given node {v}. Its neighbors are {andj(need)}.'
    if not need: return f'Both neighbors of {v}, {andj(known)}, are listed already, so every node has been collected.'
    return f'{andj(known)} is already listed, but {andj(need)} is not yet, so the collection goes on.'
def link133(s):
    o = [n.val for n in s.originals]; a, b = s.original.val, s.neighbor.val; pos = o.index(b) + 1
    total = sum(len(n.neighbors) for n in s.originals)
    made = sum(len(c.neighbors) for c in s.copies)
    back = a in [n.val for n in s.copies[pos - 1].neighbors]
    if made == 1: return f'Which copy stands for {b}? Scan the list for its address A{b}: that is entry {pos}, so take copy {pos}, at B{b}.'
    if made == total: return f'This is the last of {total} links, and each one needed its own search of the list.'
    if back: return f'{b}′ already points to {a}′, but each direction is stored separately. The list is searched again and finds {b} at entry {pos}.'
    return f'A fresh search of the list finds {b} at entry {pos}, so {a}′ links to copy {pos}.'
scene(133, 'brute', view=view133b,
      plan=['Collect every node of the original', 'Make one blank copy of each', 'Recreate every connection between the copies'],
      intro='A copy needs new nodes wired exactly like the originals. The plain approach works in separate passes: find all nodes, create them, then wire them.',
      steps=[step('originals.append', plan=0, tone='info', title=lambda s: f'Found node {fmt(s.current)}', say=found133),
             step('todo.extend', plan=0, tone='move', where=tag('more'), title=lambda s: f'Put the neighbors of {fmt(s.current)} on the to-do list',
                  say=lambda s: f'{andj(s.current.neighbors)} are added unchecked. Repeats are caught when they come off.'),
             step('copies=', plan=1, tone='move', title=lambda s: f'Create {len(s.copies)} blank copies', say='Each copy has the right value but no connections yet.'),
             step('copies[index].neighbors.append', plan=2, tone='good', title=lambda s: f'Connect {fmt(s.original)}′ → {fmt(s.neighbor)}′',
                  calc=lambda s: f'original {fmt(s.original)} lists {fmt(s.neighbor)}', say=link133)],
      gap=lambda s: 'A node taken from the to-do list again is already listed, so it is skipped.',
      facts=lambda s: cards(s, 'current todo originals' if s.copies is None else 'original neighbor index originals copies:good'),
      outro=lambda s: 'The copy matches the original. Finding the matching copy meant scanning the list every time, which grows expensive on big graphs.')

def view133f(s):
    step_ = s._phase == 'step'
    clones = dict(s.clones or {})
    cur = s.current.val if step_ else None
    edge = (s.current.val, s.neighbor.val) if step_ and s.neighbor is not None and s.copy is not None and s.copy.val == s.current.val and s.copy.neighbors and s.copy.neighbors[-1].val == s.neighbor.val else None
    return both133(s, list(clones.values()), cur, [n.val for n in clones], edge) + [mapping('clones: address of original → address of copy', {f'A{k.val}': f'B{v.val}' for k, v in clones.items()}, mark={f'A{cur}': 'active'} if cur in {k.val for k in clones} else {})]
def chain133(s):
    by = {c.id: c for c in s._calls}; c, out = s._call, []
    while c is not None and c.name == 'clone': out.append(c.current.val); c = by.get(c.parent)
    return out
def new133(s):
    v = s.current.val; have = {k.val for k in s.clones}
    seen = [n.val for n in s.current.neighbors if n.val in have]; new = [n.val for n in s.current.neighbors if n.val not in have]
    if len(have) == 1: return f'The map stores the two addresses. Do it before visiting neighbors {andj(new)}, so any path that loops back to A{v} finds the copy at B{v}.'
    if not new: return f'{v} is the last unseen node. Its neighbors {andj(seen)} are both in the map already.'
    return f'{v}′ goes into the map at once. Neighbor {andj(seen)} is known already; {andj(new)} is still to be copied.'
def again133(s):
    v = s.current.val; chain = chain133(s); asker = chain[1]
    if v in chain[1:]: return f'{asker} points back to {v}, which is still being copied. The map gives B{v} for A{v} at once, so the walk cannot loop forever.'
    return f'{asker} also lists {v}, finished earlier. The map gives B{v} for A{v}, the same {v}′, so no second copy appears.'
def again133_shown(s):
    return len(s.clones) == 2 or s.current.val not in chain133(s)[1:]
def tie133(s):
    a, b = s.current.val, s.neighbor.val
    child = [c for c in s._calls if c.parent == s._call.id and c.name == 'clone'][-1]
    reused = not any(c.parent == child.id and c.name == 'clone' for c in s._calls)
    if not reused:
        if a == chain133(s)[-1]: return f'The whole walk under {b} is finished, so {b}′ comes back and the start copy {a}′ links to it.'
        return f'{b} and everything below it are copied. Its call returns {b}′, which {a}′ now lists.'
    if b not in chain133(s): return f'{b}′ was built earlier and is shared, so {a}′ simply points to the same node.'
    return f'{b}′ came straight from the map, so this link closes a loop back to {b} without walking it again.'
scene(133, 'fast', view=view133f,
      plan=['First visit: create the copy and record it', 'Seen before: hand back the recorded copy', 'Link the copy to each neighbor copy'],
      intro='Graphs have loops, so copying neighbors blindly never ends. Keep a map from each original to its copy: it stops repeats and finds the right copy instantly.',
      steps=[step('clones[current]=copy', where=tag('new'), plan=0, tone='info', title=lambda s: f'Create {fmt(s.current)}′ and store A{fmt(s.current)} → B{fmt(s.current)}',
                  say=new133),
             step('return clones[current]', plan=1, tone='move', title=lambda s: f'A{fmt(s.current)} is in the map: reuse {fmt(s.current)}′ at B{fmt(s.current)}',
                  say=again133, where=tag('seen', again133_shown)),
             step('copy.neighbors.append', plan=2, tone='good', title=lambda s: f'Link {fmt(s.current)}′ → {fmt(s.neighbor)}′',
                  say=tie133)],
      facts=lambda s: cards(s, 'current neighbor copy:good clones', copy=None if s._tag == 'seen' or s.copy is None else f'node {fmt(s.copy)}′', **(dict(neighbor=None) if s._tag else {})),
      outro=lambda s: 'Every node was copied once and every connection followed once. The map replaced all the searching.')

# ---------------------------------------------------------------- 200 Number of Islands
example(200, {'grid': [['1', '1', '0', '0', '1'], ['1', '0', '0', '0', '1'], ['0', '0', '1', '0', '0'], ['1', '0', '1', '1', '0']]}, 4)
def land200(g): return {(r, c) for r, row in enumerate(g) for c, x in enumerate(row) if x == '1'}
def whole200(g, start):
    land, todo, out = land200(g), [start], set()
    while todo:
        r, c = todo.pop()
        if (r, c) in land and (r, c) not in out: out.add((r, c)); todo += [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]
    return out
def view200b(s):
    g = s._init.grid; land = land200(g)
    left = set(s.land) if s.land is not None else land
    comp = set(s.component or ()) if s._phase == 'step' else set()
    same = s._prev is not None and s._prev.component == s.component
    full = s._phase == 'step' and bool(s._closed)
    mark = {**{p: 'done' for p in land - left}, **{p: 'good' if full else 'info' for p in comp}}
    if s._phase == 'step' and s.cell is not None and s.cell in comp and not same and len(comp) > 1: mark[s.cell] = 'active'
    if s._phase == 'step' and not s._closed and s._branch is False and s.cell is not None and s.cell in left: mark[s.cell] = 'bad'
    return [grid('Map (1 = land) · blue = island being grown, green = counted', g, mark=mark)]
def size200(s): return len(s.component)
def seed200(s):
    (r, c), = s.component
    if s.islands == 1: return f'The first unclaimed land cell, reading row by row, is row {r}, column {c}. Count its island now. The scans only grow it.'
    left = len(s.land) + 1
    return f'{left} land {"cells are" if left > 1 else "cell is"} still unclaimed, so there is another island. Seed it at row {r}, column {c}.'
def join200(s):
    r, c = s.cell
    for x, y in sorted(s.component):
        if abs(r - x) + abs(c - y) == 1:
            where = 'below' if r > x else 'above' if r < x else 'right of' if c > y else 'left of'
            return f'It is directly {where} row {x}, column {y}, which is already in the group.'
def earlier(s, test):
    """True if any earlier frame passes the test."""
    p = s._prev
    while p is not None and not test(p): p = p._prev
    return p is not None
def apart200(s):
    r, c = s.cell
    x, y = min(s.component, key=lambda p: (abs(p[0] - r) + abs(p[1] - c), p))
    d = abs(x - r) + abs(y - c)
    s.__dict__.update(_apart=True, _d=d)
    old = s._prev
    while old is not None and not (old._apart and old.cell == s.cell and old.islands == s.islands): old = old._prev
    if old is not None and d < old._d: return f'The group has grown toward it: now {d} from row {x}, column {y}, instead of {old._d}. Still not side by side.'
    if old is not None:
        first = not earlier(s, lambda p: p._again)
        s.__dict__['_again'] = True
        if first: return f'This cell is tested again, as every scan retests all leftover land. Still {d} from row {x}, column {y}.'
        return f'Again {d} from row {x}, column {y}, so leave this cell in the set.'
    if not earlier(s, lambda p: p._apart): return f'Its closest group cell is row {x}, column {y}, {d} moves away. Joining takes exactly 1, so it stays unclaimed for now.'
    return f'{d} moves from row {x}, column {y}, the nearest cell of island {s.islands}: not side by side.'
def closed200(s):
    if s._branch: return False
    s.__dict__['_closed'] = True
    return True
def close200(s):
    n = len(s.component)
    if not s.land: return 'No land is left anywhere, so this island is complete and so is the count.'
    if n == 1: return 'No leftover cell touches this one: a single cell is an island by itself.'
    if s.islands == 1: return f'A full scan added nothing: no leftover land touches these {n} cells.'
    return f'No land still unclaimed touches these {n} cells, so island {s.islands} is closed.'
scene(200, 'brute', view=view200b, start='while land',
      plan=['Take the first unclaimed land cell', 'Test all remaining land, row by row', 'A scan that adds nothing ends the island'],
      intro='Start an island at the first unclaimed land cell. Then sweep all remaining land, row by row, and add every cell that touches the island. Repeat until a sweep adds nothing.',
      steps=[step('islands+=1', plan=0, tone='move', where=tag('seed'), title=lambda s: f'Island {s.islands} starts', say=seed200),
             step('changed=True', where=lambda s: s.cell is not None and s.cell in s.component and len(s.component) > 1, plan=1, tone='info', title=lambda s: f'Row {s.cell[0]}, column {s.cell[1]} joins', calc=lambda s: f'island size {size200(s)}',
                  say=join200),
             step('if any(', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Row {s.cell[0]}, column {s.cell[1]} does not touch', say=apart200),
             step('while changed', plan=2, tone='good', where=closed200, title=lambda s: f'Island {s.islands} is complete', calc=lambda s: f'size {size200(s)}',
                  say=close200)],
      gap=lambda s: 'The final scan began with no leftover land, so it had no cell to compare.' if any(h == 'while changed:' for h, _ in s._gap) and not s.land else '',
      facts=lambda s: cards(s, 'islands:good cell changed land component', **(dict(cell=None, changed=None) if s._tag == 'seed' else dict(cell=None) if s._closed else {}), **({'cell': f'({s.cell[0]}, {s.cell[1]})'} if s.cell and s._tag != 'seed' and not s._closed else {})),
      outro=lambda s: f'There are {s._result} islands. Each growth round re-tested every leftover cell against the whole group.')

def view200f(s):
    g = s._init.grid; step_ = s._phase == 'step'
    seen = set(s.visited or ())
    waiting = list(s.stack or [])
    mark = dict.fromkeys(seen, 'done')
    mark.update(dict.fromkeys(waiting, 'alt'))
    pointers = []
    if step_:
        if s._sub in ('seed', 'skip'):
            pointers.append(('scan', (s.row, s.col), 'active'))
        else:
            pointers.append(('expand', (s.r, s.c), 'active'))
            mark[s.r, s.c] = 'active'
            if s._sub == 'push':
                pointers.append(('added', (s.nr, s.nc), 'alt'))
    return [grid('Map · purple = visited and on stack, green = expanded', g, mark=mark, ptr=pointers),
            stack('Visited cells still to expand', waiting, show=lambda p: f'{p[0]}, {p[1]}', mark={len(waiting) - 1: 'alt'} if waiting else {})]
def look200(s):
    g = s._init.grid; groups = {'new': [], 'seen': [], 'water': [], 'off': []}
    for word, (r, c) in zip(('above', 'below', 'left', 'right'), ((s.r - 1, s.c), (s.r + 1, s.c), (s.r, s.c - 1), (s.r, s.c + 1))):
        if not (0 <= r < len(g) and 0 <= c < len(g[0])): groups['off'].append(word)
        elif g[r][c] != '1': groups['water'].append(word)
        else: groups['seen' if (r, c) in s.visited else 'new'].append(word)
    say_ = {'new': 'new land', 'seen': 'land already marked', 'water': 'water', 'off': 'off the map'}
    text = '. '.join(f'{andj(v).capitalize()}: {say_[k]}' for k, v in groups.items() if v)
    end = ' Check up, down, left, then right.' if groups['new'] else ' Nothing to add.'
    return text + '.' + end
def island200(s):
    if s.islands == 1: return 'This land was never reached by an earlier flood, so it must belong to a new island.'
    if s.islands == 2: return 'The scan moves on and meets unmarked land: the first flood could not get here through the water.'
    if s.islands == 3: return 'Neither earlier flood marked this cell, so it starts another island.'
    return 'Water or the map edge is on every side that could have led here, so no flood reached this corner.'
def skip200(s):
    k = 0
    seeds = []
    for p in sorted(land200(s._init.grid)):
        if not any(p in whole200(s._init.grid, q) for q in seeds): seeds.append(p)
    k = next(i for i, q in enumerate(seeds, 1) if (s.row, s.col) in whole200(s._init.grid, q))
    return f'Flood {k} already marked row {s.row}, column {s.col}. The scan passes it, and the count stays {s.islands}.'
def water200(s):
    g = s._init.grid; p = s._prev
    if s._phase == 'end': return f'The scan ends on row {len(g) - 1}, column {len(g[0]) - 1}, which is water.'
    last = (p.row, p.col) if p and p.row is not None else (0, -1)
    cells = [(r, c) for r in range(len(g)) for c in range(len(g[0])) if last < (r, c) < (s.row, s.col) and g[r][c] != '1']
    by = {}
    for r, c in cells: by.setdefault(r, []).append(c)
    return 'Water passed over: ' + '; '.join(f'row {r}, column{"s" if len(cs) > 1 else ""} {andj(cs)}' for r, cs in by.items()) + '.' if cells else ''
scene(200, 'fast', view=view200f, start='for row',
      plan=['Unvisited land found by the scan: count a new island', 'Flood outward, marking every connected cell', 'Visited land is skipped by the scan'],
      intro='Scan the map row by row. When the scan finds unvisited land, count an island and push its first cell. Mark each cell visited when adding it to the stack.',
      steps=[step('visited.add((row,col))', expand=lambda s: ['seed'], plan=0, tone='good',
                  title=lambda s: f'New island {s.islands}: mark and push the seed',
                  calc=lambda s: f'row {s.row}, column {s.col}', say=island200),
             step('r,c=stack.pop()', expand=lambda s: ['pop'], plan=1, tone='move',
                  title=lambda s: f'Pop row {s.r}, column {s.c} and check its neighbors', say=look200),
             step('stack.append((nr,nc))', expand=lambda s: ['push'], plan=1, tone='info',
                  title=lambda s: f'Mark and push row {s.nr}, column {s.nc}',
                  say=lambda s: f'It touches row {s.r}, column {s.c}. It is now visited, so no other cell can put it on the stack again.'),
             step('if grid[row][col]!="1"', expand=lambda s: ['skip'], plan=2, tone='info',
                  title=lambda s: f'Skip row {s.row}, column {s.col}', say=skip200, where=lambda s: s._branch and s._init.grid[s.row][s.col] == '1')],
      gap=water200, routine={'for nr,nc in': 'checking the four neighbours of one cell; the Look around step reports all four'},
      facts=lambda s: cards(s, {'pop': 'r c', 'push': 'nr nc'}.get(s._sub, 'row col') + ' islands:good visited' + ('' if s._sub == 'skip' else ' stack')),
      outro=lambda s: f'There are {s._result} islands. Every cell was handled a fixed number of times.')

# ---------------------------------------------------------------- 207 Course Schedule
example(207, {'numCourses': 5, 'prerequisites': [[1, 0], [2, 1], [3, 2], [1, 3], [4, 0]]}, False)
POS207 = {0: (.02, .5), 1: (.34, .5), 2: (.66, 0), 3: (.66, 1), 4: (.34, 0)}
def graph207(label, s, mark=None, sub=None, edge_mark=None):
    return graph(label, range(s._args['numCourses']), [(p, c) for c, p in s._args['prerequisites']], directed=True, pos=POS207, height=220, mark=mark, sub=sub, edge_mark=edge_mark)
def view207b(s):
    done = set(s.completed or ())
    req = s.requirements
    cur = s.course if s._phase == 'step' and s.course is not None and s._sub is None else None
    sub = {i: 'needs ' + ', '.join(map(str, sorted(set(r) - done))) if set(r) - done else 'ready' for i, r in enumerate(req or []) if i not in done}
    return [graph207('Arrow: finish the tail course first · green = finished', s, mark={**{i: 'done' for i in done}, **({cur: 'good' if cur in done else 'bad'} if cur is not None else {})}, sub=sub)]
def passend207(s): return len(s.completed) == s.before
def fin207(s):
    need = sorted(s.requirements[s.course])
    if not need: return f'Course {s.course} has no prerequisites, so it can be taken right away.'
    return f'Course {s.course} needs only {andj(need)}, which is done, so take it in this same sweep.'
def block207(s):
    c = s.course; miss = sorted(set(s.requirements[c]) - set(s.completed)); m = andj(miss)
    if s.before == 0:
        if c == 1: return f'Course 1 needs {m}, which the sweep has not reached yet. Leave it for later.'
        return f'Course {c} needs {m}, and {m} was just found blocked.'
    if c == 1: return f'Second look at course 1: nothing has changed, {m} is still not done.'
    if c == 2: return f'Course 2 is checked again, only to find that {m} is still not done.'
    return f'{c} needs {m}, {m} needs {andj(sorted(s.requirements[miss[0]]))}, and that needs {c}: a circle.'
def pairs207(s): return f'First all {len(s._args["prerequisites"])} pairs are read, one by one, into a list for each course.'
def gap207(s):
    if any(src.startswith('for course,') for src, _ in s._gap): return pairs207(s)
    done = [v['course'] for _, v in s._gap]
    return f'Course {andj(done)} is already finished, so this sweep passes it.'
scene(207, 'brute', view=view207b, start='while len(completed)',
      plan=['Sweep all courses, finishing any that is unblocked', 'Sweep again while the last one made progress', 'A sweep with no progress means a cycle'],
      intro='A course can be taken once all its prerequisites are done. Keep sweeping through the courses, taking whatever is possible.',
      steps=[step('completed.add', plan=0, tone='good', title=lambda s: f'Finish course {s.course}', say=fin207),
             step('if course not in completed', plan=0, tone='bad', where=lambda s: not s._branch and s.course not in s.completed,
                  title=lambda s: f'Course {s.course} is blocked', say=block207),
             step('if len(completed)==before', expand=lambda s: ['end'], plan=lambda s: 2 if passend207(s) else 1, tone=lambda s: 'bad' if passend207(s) else 'move',
                  title=lambda s: 'A whole sweep changed nothing' if passend207(s) else f'Sweep done: {len(s.completed) - s.before} courses finished',
                  say=lambda s: 'The remaining courses all wait on one another, so none of them can ever start.' if passend207(s) else 'Progress was made, which may have unblocked others. Sweep again.')],
      gap=gap207,
      facts=lambda s: cards(s, 'numCourses course before requirements completed:good', **(dict(course=None) if s._sub == 'end' else {})),
      outro=lambda s: f'Only {sum(1 for _ in (s.completed or ()))} of {s._args["numCourses"]} courses can be finished, so the answer is False. Every sweep rechecked courses that had not changed.')

def view207f(s):
    done = list(s.completed or [])
    step_ = s._phase == 'step'
    cur = s.course if s._tag in ('take', 'drop', 'join') else None
    dep = s.dependent if s._tag in ('drop', 'join') else None
    sub = {i: f'waits {d}' for i, d in enumerate(s.indegree or [])}
    stuck = s._phase == 'end' or (step_ and s._sub == 'stuck')
    mark = {**{i: 'info' for i in s.queue or []}, **{i: 'done' for i in done}}
    if cur is not None: mark[cur] = 'active'
    if dep is not None: mark[dep] = 'alt'
    if stuck: mark = {i: 'done' for i in done}
    if stuck: mark.update({i: 'bad' for i in range(s._args['numCourses']) if i not in done})
    return [graph207('Arrow: finish the tail course first · "waits" = unfinished prerequisites', s, mark=mark, sub=sub, edge_mark={(cur, dep): 'active'} if dep is not None else {}),
            queue('Ready to take', s.queue or [], side=True),
            chips('Finished, in order', done)]
def take207(s):
    deps = s.graph[s.course]
    if not deps: return f'No course depends on {s.course}, so taking it unlocks nothing new.'
    return f'Nothing blocks course {s.course}. Courses {andj(deps)} were counting on it, so lower their counts.'
scene(207, 'fast', view=view207f, start='queue=deque',
      plan=['Count prerequisites; courses with none are ready', 'Take a ready course', 'Lower the count of each course it unlocks', 'Courses that never become ready sit in a cycle'],
      intro='Sweeping repeatedly is wasteful: a course only changes status when one of its own prerequisites finishes. So count what each course still waits for.',
      steps=[step('completed=[]', plan=0, tone='info', title='Start with the courses that wait for nothing', say=lambda s: f'Course {", ".join(map(str, s.queue))} has a count of 0, so it can be taken immediately.'),
             step('completed.append', where=tag('take'), plan=1, tone='good', title=lambda s: f'Take course {s.course}', say=take207),
             step('indegree[dependent]-=1', where=tag('drop'), plan=2, tone=lambda s: 'good' if s.indegree[s.dependent] == 0 else 'move',
                  title=lambda s: f'Course {s.dependent} waits for one less', calc=lambda s: f'{s.indegree[s.dependent] + 1} − 1 = {s.indegree[s.dependent]}',
                  say=lambda s: 'Its count is 0: nothing is left to wait for.' if s.indegree[s.dependent] == 0 else f'It still needs {s.indegree[s.dependent]} more, so it stays blocked.'),
             step('queue.append(dependent)', where=tag('join'), plan=2, tone='good', title=lambda s: f'Course {s.dependent} joins the ready queue', say=lambda s: 'It will be taken after ' + (f'course {andj(s.queue[:-1])}, which was ready first.' if len(s.queue) == 2 else f'courses {andj(s.queue[:-1])}, which were ready first.') if len(s.queue) > 1 else 'It is the only course ready now, so it is taken next.'),
             step('return len(completed)', before=True, plan=3, tone='bad', where=lambda s: len(s.completed) < s.numCourses, expand=lambda s: ['stuck'],
                  title='The ready queue is empty too soon', calc=lambda s: f'{len(s.completed)} of {s.numCourses} taken',
                  say='The red courses each wait on another red course. That circle can never be broken.')],
      gap=pairs207,
      facts=lambda s: cards(s, 'course dependent indegree queue completed:good', **({} if s._tag in ('drop', 'join') else dict(dependent=None)), **({} if s._tag else dict(course=None))),
      outro=lambda s: 'The answer is False: the courses form a cycle. Each course and each arrow was handled at most once.')

# ---------------------------------------------------------------- 684 Redundant Connection
example(684, {'edges': [[1, 2], [3, 4], [2, 4], [5, 6], [1, 3], [4, 5]]}, [1, 3])
POS684 = {1: (0, 0), 2: (.34, 0), 3: (0, 1), 4: (.34, 1), 5: (.66, .5), 6: (1, .5)}
def graph684(label, edges, **kw):
    return safe_graph(label, range(1, 7), edges, pos=POS684, height=142, **kw)
def edge684(e): return f'{e[0]}–{e[1]}'
def list684(s, i, bad=False, side=False):
    edges = s._args['edges']
    mark = {**{j: 'done' for j in range(i or 0)}, **({i: 'bad' if bad else 'active'} if i is not None else {})}
    return chips('Edges in order', [edge684(e) for e in edges], mark=mark, side=side)
def view684b(s):
    edges = s._args['edges']
    i = edges.index([s.a, s.b]) if s._phase == 'step' else edges.index(s._result) if s._phase == 'end' else None
    have = sorted({tuple(sorted((u, v))) for u, row in enumerate(s.graph or []) for v in row})
    added = i is not None and s._phase == 'step' and tuple(sorted(edges[i])) in have
    hit = s._phase == 'step' and s._branch is True
    shown, em = list(have), {}
    if i is not None:
        if not added: shown.append(tuple(edges[i]))
        em[tuple(edges[i])] = 'good' if added else 'bad' if hit or s._phase == 'end' else 'alt'
    mark = {}
    if s._phase == 'step' and not added:
        mark = {**{v: 'info' for v in s.seen or ()}, s.a: 'alt', s.b: 'alt', **({s.node: 'active'} if s.node is not None and s.node in (s.seen or ()) else {})}
    return [graph684('Edges kept so far, plus the one being tested', shown, mark=mark, edge_mark=em),
            list684(s, i, hit or s._phase == 'end'),
            chips('Nodes still to search', s.stack or [] if s._phase == 'step' and not added else [], side=True)]
def piece684(g, v):
    out, todo = set(), [v]
    while todo:
        x = todo.pop()
        if x not in out: out.add(x); todo += g[x]
    return sorted(out)
def test684(s):
    g = s.graph; a, b = s.a, s.b
    if not any(g): return f'Before keeping an edge, search from {a} for {b} through the edges already kept. None are kept yet.'
    if not g[a] and not g[b]: return f'Neither {a} nor {b} has a kept edge yet. The search from {a} still has to run before the edge is kept.'
    if a == 2: return f'{a} is joined to {andj(g[a])}, and {b} to {andj(g[b])}. Is there a way across?'
    return f'Both {a} and {b} have edges by now. Follow them outward from {a}, looking for {b}.'
def walk684(s):
    g = s.graph; n = s.node; fresh = [v for v in g[n] if v not in s.seen]
    if not g[n]: return f'{n} has no kept edges, so this search cannot go anywhere.'
    if not fresh: return f'The only way out of {n} leads back to where the search came from: a dead end.'
    if n == s.a: return f'{n} is the starting end. Its kept edge leads to {andj(fresh)}, so look there next.'
    return f'{n} is not {s.b}, but it leads on to {andj(fresh)}, which has not been searched.'
def kept684(s):
    piece = piece684(s.graph, s.a)
    if len(piece) > 2: return f'This edge bridges two pieces: {andj(piece)} are now all connected.'
    if s.a == 1: return f'No route from 1 to 2, so keeping the edge makes no loop. They form the first piece.'
    if s.a == 3: return f'{andj(piece)} become a second piece, separate from 1 and 2.'
    return f'{andj(piece)} are a pair of their own, with no link to the larger piece.'
scene(684, 'brute', view=view684b, start='for a,b',
      plan=['Before adding an edge, search for a path between its ends', 'A path already exists: this edge closes a loop', 'No path: keep the edge'],
      intro='A tree has no loops. Add the edges one by one, and before each, ask whether its two ends are already connected. The first edge that answers yes is the extra one.',
      steps=[step('seen=set()', where=tag('test'), plan=0, tone='move', title=lambda s: f'Test edge {s.a}–{s.b}', say=test684),
             step('stack.extend', plan=0, tone='info', title=lambda s: f'Search reaches {s.node}', say=walk684),
             step('if node==b', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'Found {s.b}: edge {s.a}–{s.b} is extra',
                  say=lambda s: f'{s.a} could already reach {s.b}, so adding this edge would make a loop.'),
             step('graph[b].append(a)', plan=2, tone='good', where=tag('keep'), title=lambda s: f'No path: keep {s.a}–{s.b}', calc=lambda s: f'{s.a} now lists {s.b}, and {s.b} lists {s.a}', say=kept684)],
      gap=lambda s: 'A node already searched also comes off the list in between, and is skipped.',
      facts=lambda s: cards(s, 'a b graph:good' if s._tag == 'keep' else 'a b node stack seen', **(dict(node=None) if s._tag == 'test' else {})),
      outro=lambda s: f'Edge {s._result[0]}–{s._result[1]} is redundant. Every new edge started a fresh search of the graph.')

def forest684(s, parent, mark):
    n = len(parent); rows, todo = [], [(i, None) for i in range(1, n) if parent[i] == i]
    while todo:
        v, up = todo.pop(0)
        rows.append((v, up, v, mark.get(v, 'plain')))
        todo += [(c, v) for c in range(1, n) if parent[c] == v and c != v]
    return nary('Groups: each node points up toward its leader', rows)
def view684f(s):
    edges = s._args['edges']; step_ = s._phase == 'step'
    i = edges.index([s.a, s.b]) if step_ else edges.index(s._result) if s._phase == 'end' else None
    parent = list(s.parent or range(7))
    tested = step_ and s._prev is not None and s._prev.a == s.a and s._prev.b == s.b
    bad = s._phase == 'end' or (tested and s.root_a == s.root_b)
    joined = step_ and not bad and s.parent[s.root_b] == s.root_a
    kept = [tuple(e) for e in edges[:(i or 0) + (1 if joined else 0)]] if i is not None else []
    shown = kept + ([tuple(edges[i])] if i is not None and not joined else [])
    em = {tuple(edges[i]): 'good' if joined else 'bad' if bad else 'alt'} if i is not None else {}
    mark = {s.root_a: 'active', s.root_b: 'bad' if bad else 'alt'} if step_ else {}
    return [graph684('The graph', shown, edge_mark=em, mark={s.a: 'info', s.b: 'info'} if step_ else {}),
            forest684(s, parent, mark), list684(s, i, bad, side=True)]
def lead684(s):
    a, b, ra, rb = s.a, s.b, s.root_a, s.root_b
    if (a, ra, rb) == (1, a, b): return 'A leader points to itself. Nothing is linked yet, so 1 and 2 each lead a group.'
    if ra == a and rb == b: return f'{a} and {b} have not joined any group, so each is its own leader.'
    if ra != a and rb != b: return f'{a} climbs to {ra} and {b} climbs to {rb}. Different leaders: no path joins them.'
    return f'{a} leads itself. {b} climbs to {rb}, because its group was merged under 1.'
def join684(s):
    ra, rb = s.root_a, s.root_b; small = s.size[rb]; big = s.size[ra] - small
    if big > 1: return f'Both groups have {big}, so either can lead. Only {rb} moves; its followers come along.'
    if ra == 1: return f'The smaller group goes under the larger. This is a tie, so {ra} stays leader.'
    if ra == 3: return f'Another tie between single nodes: {rb} now points to {ra}.'
    return f'{ra} and {rb} make a third group, still apart from the one led by 1.'
scene(684, 'fast', view=view684f, start='for a,b',
      plan=['Find the leader of each end', 'Same leader: already connected, so extra', 'Different leaders: merge the two groups'],
      intro='Searching again for every edge is wasteful. Only one fact matters: are both ends in the same group? Keep one leader per group and compare leaders.',
      steps=[step('root_a,root_b=find(a),find(b)', plan=0, tone='info', title=lambda s: f'Edge {s.a}–{s.b}: find both leaders',
                  say=lead684),
             step('if root_a==root_b', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'Same leader {s.root_a}: {s.a}–{s.b} is extra',
                  say=lambda s: f'{s.a} and {s.b} are already in one group, so this edge only closes a loop.'),
             step('size[root_a]+=size[root_b]', plan=2, tone='good', where=tag('merge'), title=lambda s: f'Merge: {s.root_b} now follows {s.root_a}',
                  calc=lambda s: f'size of group {s.root_a}: {s.size[s.root_a] - s.size[s.root_b]} + {s.size[s.root_b]} = {s.size[s.root_a]}', say=join684)],
      gap=lambda s: f'{s._gap[0][1]["node"]} is not a leader: go up to {s.parent[s._gap[0][1]["node"]]}.',
      facts=lambda s: cards(s, 'root_a:good root_b parent size' if s._tag == 'merge' else 'a b root_a root_b parent', **({} if s._phase == 'start' else dict(parent='6 nodes', size='6 nodes'))),
      outro=lambda s: f'Edge {s._result[0]}–{s._result[1]} is redundant. No search of the graph was ever needed, only short walks up to a leader.')

# ---------------------------------------------------------------- 743 Network Delay Time
example(743, {'times': [[2, 4, 1], [3, 2, 1], [1, 2, 4], [3, 4, 5], [1, 3, 1]], 'n': 4, 'k': 1}, 3)
POS743 = {1: (0, .5), 2: (.5, 1), 3: (.5, 0), 4: (1, .5)}
def graph743(s, label, mark=None, edge=None, token='active'):
    d = s.distance
    sub = {v: f'time {fmt(d[v])}' if d else 'time ∞' for v in range(1, 5)}
    return graph(label, range(1, 5), [tuple(e) for e in s._args['times']], directed=True, pos=POS743, height=220, mark=mark, sub=sub, edge_mark={edge: token} if edge else {})
def last743(s):
    """At the end, single out the node the signal reaches last."""
    return {v: 'good' if s.distance[v] == s._result else 'done' for v in range(1, 5)} if s._phase == 'end' else {}
def view743b(s):
    e = (s.source, s.target) if s._phase == 'step' and s._sub is None else None
    good = e and s.distance[s.target] == s.candidate and s._branch is not False
    return [graph743(s, 'Signal starts at node 1 · best known arrival times', mark={s.source: 'info', s.target: 'good' if good else 'bad'} if e else last743(s), edge=e, token='good' if good else 'bad')]
def calc743(s): return f'{fmt(s.distance[s.source])} + {s.weight} = {fmt(s.candidate)}'
def grouped743(s): return f'First all {len(s._args["times"])} links are read and grouped by the node they leave from.'
def new743(s):
    t, src_ = s.target, s.source; old = s._prev.distance[t] if s._prev.distance else float('inf')
    if old != float('inf'): return f'Node {t} had time {old}. Going through node {src_} is faster, so replace it.'
    if t == 2: return 'Node 2 has no time yet, so any route counts. The direct link from the start gives 4.'
    if t == 3: return 'Node 3 is reached for the first time, again straight from the start.'
    return f'Node {t} gets its first time by extending the best time known for node {src_} right now.'
def no743(s):
    t = s.target; d = s.distance[t]
    if s.distance[s.source] == float('inf'): return f'Node {s.source} has no arrival time yet, so this link has nothing to pass on to node {t}.'
    if s.candidate == d: return f'This link gives {s.candidate}, exactly what node {t} already has: no gain.'
    return f'{s.candidate} would be later than the {d} node {t} already has, so ignore it.'
def round743(s):
    if s._ == s.n - 2: return 'A fastest route between 4 nodes uses at most 3 links, so after 3 rounds the times are final.'
    if not s.changed: return 'Nothing improved, so the times are final.'
    if s._ == 0: return 'Nodes 2 and 3 now have times, so links leaving them may help. Go around again.'
    return 'Node 2 got faster after node 4 was computed from it, so node 4 may improve too. Go around again.'
scene(743, 'brute', view=view743b, start='for _ in range',
      plan=['Try every link: can it make an arrival earlier?', 'If so, record the earlier time', 'Repeat for at most one round fewer than the node count'],
      intro=lambda s: 'The signal reaches a node by its fastest route. Simple idea: go through every link again and again, shortening arrival times whenever a link allows it.',
      steps=[step('changed=True', plan=1, tone='good', title=lambda s: f'Node {s.target} can be reached at {s.candidate}', calc=calc743,
                  say=new743),
             step('if candidate<distance[target]', plan=0, tone='bad',
                  title=lambda s: f'Link {s.source} → {s.target} does not help', calc=calc743, say=no743, where=lambda s: not s._branch),
             step('if not changed', expand=lambda s: ['end'], plan=2, tone='move', title=lambda s: 'Last round finished' if s._ == s.n - 2 else 'Round finished',
                  say=round743)],
      facts=lambda s: cards(s, 'n k' if s._phase == 'start' else 'changed distance' if s._sub == 'end' else 'source target weight candidate:good changed', **(dict(distance=f'{s.n} nodes') if s._sub == 'end' else {})),
      outro=lambda s: f'The last node is reached at time {s._result}. Every round rechecked every link, including ones whose start had not changed.')

def entries743(s): return sorted(s.heap or [])
def view743f(s):
    step_ = s._phase == 'step'
    d = s.distance or []
    waiting = {(c, v) for c, v in s.heap or []}
    done = {v: 'done' for v in range(1, 5) if d and d[v] != float('inf') and (d[v], v) not in waiting}
    mark = {**done, **last743(s)}
    if step_ and s.node is not None: mark[s.node] = 'active'
    if step_ and s._prev is not None and s._prev.node == s.node and s._prev.cost == s.cost and s.cost != d[s.node]: mark[s.node] = 'bad'
    edge = (s.node, s.neighbor) if s._tag in ('save', 'push') else None
    if edge: mark[s.neighbor] = 'alt'
    return [graph743(s, 'Signal starts at node 1 · green = time is final', mark=mark, edge=edge, token='good'),
            chips('Priority queue, earliest first', [f'node {v} at {c}' for c, v in entries743(s)] if s._phase != 'end' else [], mark={0: 'info'} if s.heap else {})]
def waiting743(s): return andj(f'node {v} at {c}' for c, v in entries743(s))
def pop743(s):
    if s.node == s._args['k']: return 'Only the start is waiting. Take it: the signal is there at time 0.'
    if not s.heap: return f'Nothing else is waiting, so {s.cost} is the final time for node {s.node}.'
    return f'This is sooner than everything else waiting ({waiting743(s)}), so no later route can improve it.'
def stale743(s):
    n = s.node; d = s.distance[n]
    if s.heap: return f'This entry says {s.cost}, but node {n} was already settled at {d}. Skip it.'
    return f'Node {n} settled at {d}, so this {s.cost} is old too. The queue is now empty.'
def save743(s):
    t = s.neighbor; old = s._prev.distance[t]
    return f'This beats the {old} recorded for node {t}, so replace it.' if old != float('inf') else f'This is the first route found to node {t}.'
def push743(s):
    t = s.neighbor
    if any(v == t and c != s.candidate for c, v in s.heap): return f'The older entry for node {t} stays in the queue. It will be skipped when it comes out.'
    ahead = [f'node {v} at {c}' for c, v in entries743(s) if c < s.candidate]
    return f'It waits behind {andj(ahead)}.' if ahead else 'It is the earliest entry, so it is first in the queue.'
scene(743, 'fast', view=view743f, start='heap=[(0,k)]',
      plan=['Take the earliest waiting arrival: it is final', 'Offer each neighbor a time through this node', 'Ignore outdated queue entries'],
      intro='Always expand the node that the signal reaches next. Link times are never negative, so no later route can arrive sooner: expand each node only once.',
      steps=[step('cost,node=heapq.heappop', plan=0, tone='move', title=lambda s: f'Take node {s.node} at time {s.cost}',
                  say=pop743, where=lambda s: s.cost == s.distance[s.node]),
             step('if cost!=distance[node]', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Outdated entry: node {s.node} at time {s.cost}',
                  say=stale743),
             step('distance[neighbor]=candidate', where=tag('save'), plan=1, tone='good', title=lambda s: f'Node {s.neighbor} now reachable at {s.candidate}', calc=lambda s: f'{s.cost} + {s.weight} = {s.candidate}',
                  say=save743),
             step('heapq.heappush', where=tag('push'), plan=1, tone='move', title=lambda s: f'Queue node {s.neighbor} at {s.candidate}', say=push743)],
      gap=grouped743,
      facts=lambda s: cards(s, 'n k' if s._phase == 'start' else 'cost neighbor weight candidate:good heap' if s._tag in ('save', 'push') else 'cost node heap'),
      outro=lambda s: f'The last node is reached at time {s._result}. Each node was expanded once, always earliest first.')

# ---------------------------------------------------------------- 787 Cheapest Flights Within K Stops
example(787, {'n': 4, 'flights': [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200], [0, 2, 450]], 'src': 0, 'dst': 3, 'k': 1}, 650)
POS787 = {0: (0, .5), 1: (.5, 0), 2: (.5, 1), 3: (1, .5)}
def graph787(s, label, mark=None, edge_mark=None):
    return graph(label, range(4), [tuple(f) for f in s._args['flights']], directed=True, pos=POS787, height=220, mark=mark, edge_mark=edge_mark)
def path787(s):
    by = {c.id: c for c in s._calls}; c, out = s._call, []
    while c is not None and c.name == 'visit': out.append(c.node); c = by.get(c.parent)
    return out[::-1]
def view787b(s):
    path = path787(s) if s._phase == 'step' else []
    if s._phase == 'step' and s._sub == 'fly': path = path + [s.neighbor]
    if s._phase == 'end': path = [0, 2, 3]
    return [graph787(s, 'Flight prices · trip from 0 to 3', mark={**{v: 'info' for v in path}, **({path[-1]: 'good' if path[-1] == 3 else 'active'} if path else {})},
                     edge_mark={(a, b): 'good' if path[-1] == 3 else 'active' for a, b in zip(path, path[1:])}),
            chips('Route being tried', path)]
def fly787(s):
    left = s.remaining - 1; nb = s.neighbor; total = s.cost + s.price
    if nb == s.dst: return f'This flight lands on city {nb}, the destination, for a total of {total}.'
    if not left: return f'This spends the last allowed flight and ends at city {nb}' + (', back at the start.' if nb == s.src else ', short of the destination.')
    if nb == 1: return f'One stop allows two flights. After this one, {left} flight remains to get from city {nb} to city {s.dst}.'
    return f'Now try the other way out of the start. From city {nb} one more flight is allowed.'
def arrive787(s):
    if s.cost >= 700: return f'The first complete route costs {s.cost}. It is the price to beat.'
    return f'{s.cost} is cheaper than the earlier 700, so it becomes the new best.'
def turn787(s):
    if s.remaining and s.cost >= s.best: return f'Cost {s.cost} is already no better than {s.best}.'
    if s.node == s.src: return f'Back at the start with no flights left: {s.cost} spent for nothing.'
    return f'No flights are left at city {s.node}, so this route is dropped, even though city {s.dst} is one flight away.'
scene(787, 'brute', view=view787b, start='visit(src,k+1,0)',
      plan=['Follow a flight and add its price', 'Arrived: keep the cheapest total', 'No flights left, or already too expensive: turn back'],
      intro=lambda s: f'At most {s.k} stop means at most {s.k + 1} flights. Try every route within that limit and remember the cheapest one that lands at {s.dst}.',
      steps=[step('visit(neighbor', before=True, expand=lambda s: ['fly'], plan=0, tone='move', title=lambda s: f'Fly {s.node} → {s.neighbor}', calc=lambda s: f'{s.cost} + {s.price} = {s.cost + s.price}',
                  say=fly787),
             step('best=min(best,cost)', plan=1, tone='good', title=lambda s: f'Arrived at {s.dst} for {s.cost}', say=arrive787),
             step('if remaining==0', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Turn back at {s.node}',
                  say=turn787)],
      gap=lambda s: f'First all {len(s._args["flights"])} flights are read into a list of departures for each city.',
      facts=lambda s: cards(s, 'src dst k' if s._phase == 'start' else 'neighbor price remaining cost best:good' if s._sub == 'fly' else 'node remaining cost best:good'),
      outro=lambda s: f'The cheapest allowed trip costs {s._result}. The route 0 → 1 → 2 → 3 is cheaper but uses three flights. Every route was walked separately.')

def wins787(s): return s.updated[s.target] < s._prev.updated[s.target]
def view787f(s):
    step_ = s._phase == 'step'
    prior = s._prev._prev if s._phase == 'end' else s._prev
    committed = s._phase == 'end' or (step_ and s._sub == 'save')
    relax = step_ and s._sub == 'try'
    old = prior.distance if committed else s.distance
    new = s.distance if committed else s.updated
    marks = {}
    if relax: marks = {(0, s.source): 'info', (1, s.target): 'good' if wins787(s) else 'bad'}
    if committed: marks = {(1, city): 'good' for city in range(s.n) if new[city] < old[city]}
    if s._phase == 'end': marks = {(1, s.dst): 'good'}
    best = [0, 2, 3] if s._phase == 'end' else []
    return [graph787(s, 'Flight prices · trip from 0 to 3', mark={s.source: 'info', s.target: 'active'} if relax else {v: 'good' for v in best}, edge_mark={(s.source, s.target): 'active'} if relax else {e: 'good' for e in zip(best, best[1:])}),
            grid('Cheapest price to each city', [old, new or [None] * s.n], rows_head=['before round', 'this round'],
                 cols_head=[f'city {i}' for i in range(s.n)], mark=marks)]
def calc787(s): return f'{fmt(s.distance[s.source])} + {s.price} = {fmt(s.distance[s.source] + s.price)}'
def copy787(s):
    if s.round_no == 0: return 'Copy the prices into a new row. Flights read the old row and write the new one, so a round adds at most one flight.'
    have = [v for v, d in enumerate(s.distance) if v and d != float('inf')]
    return f'Cities {andj(have)} have prices now, so this round can carry trips one flight beyond them.'
def relax787(s):
    a, t = s.source, s.target; base = s.distance[a]; cand = base + s.price; had = s._prev.updated[t]
    if base == float('inf'):
        return f'City {a} had no price before this round, so the flight to city {t} has nothing to extend yet.'
    if not wins787(s):
        if t == s._args['src']: return f'The start already costs 0, so no flight back to it can ever help.'
        if cand == had: return f'City {t} already has {had}, the very same price: nothing changes.'
        return f'{cand} is more than the {had} that city {t} already has.'
    if a == s._args['src']: return f'A direct flight from the start, so city {t} gets its first price.'
    if s.updated[a] != base: return f'The old price {base} of city {a} uses one flight. Extending the new price {s.updated[a]} would use three flights. The valid total beats {fmt(had)}.'
    if had == float('inf'): return f'City {t} gets its first price, by way of city {a}.'
    return f'Going through city {a} costs {cand}, less than the direct {had}.'
def round787(s):
    if s.round_no == 0: return 'One-flight prices are known for cities 1 and 2. City 3 cannot be reached yet.'
    return f'{s.k + 1} rounds allow {s.k} stop, so this row is final and the loop ends.'
scene(787, 'fast', view=view787f, start='for round_no',
      plan=['Copy last round: each round allows one more flight', 'Extend only prices from the previous round', 'Keep the new row and start the next round'],
      intro=lambda s: f'Instead of walking routes, keep one best price per city. Round 1 knows all one-flight trips, round 2 all trips of up to two flights. Stop after {s.k + 1} rounds.',
      steps=[step('updated=distance[:]', plan=0, tone='move', title=lambda s: f'Round {s.round_no + 1}: routes of up to {s.round_no + 1} flight' + ('s' if s.round_no else ''),
                  say=copy787),
             step('updated[target]=min', expand=lambda s: ['try'], plan=1,
                  tone=lambda s: 'good' if wins787(s) else 'bad', calc=calc787,
                  title=lambda s: f'Flight {s.source} → {s.target}: ' + ('cheaper, record it' if wins787(s) else 'not cheaper'),
                  say=relax787),
             step('distance=updated', expand=lambda s: ['save'], plan=2, tone='info', title=lambda s: f'Round {s.round_no + 1} done', say=round787)],
      facts=lambda s: cards(s, 'src dst k' if s._phase == 'start' else 'round_no source target price' if s._sub == 'try' else 'k round_no distance updated'),
      outro=lambda s: f'City {s._args["dst"]} costs {s._result} after {s._args["k"] + 1} rounds, by the green route 0 → 2 → 3. Each round looks at each flight once.')

# ---------------------------------------------------------------- 994 Rotting Oranges
example(994, {'grid': [[2, 1, 1, 0], [1, 1, 0, 1], [0, 1, 1, 1], [0, 0, 1, 2]]}, 3)
def cells994(g, v): return [(r, c) for r, row in enumerate(g) for c, x in enumerate(row) if x == v]
def grid994(g, mark, label):
    return grid(label, g, mark=mark)
def view994b(s):
    g = s.grid if s._phase != 'end' else s._init.grid
    mark = {p: 'bad' for p in cells994(g, 2)}
    if s._phase == 'step': mark.update({p: 'active' for p in s.newly or [] if g[p[0]][p[1]] == 1})
    if s._tag == 'none': mark = {p: 'done' for p in cells994(g, 2)}
    if s._tag == 'far': mark[s.row, s.col] = 'info'
    if s._phase == 'end': mark = {p: 'bad' for p in cells994(g, 1) + cells994(g, 2)}; g = [[2 if x else 0 for x in row] for row in g]
    return [grid994(g, mark, '2 = rotten (red) · 1 = fresh (orange: about to rot) · 0 = empty')]
def fresh994(s): return len(cells994(s.grid, 1))
def spot(cells): return andj(f'row {r} column {c}' for r, c in cells)
def cap(text): return text[0].upper() + text[1:]
def noted994(s):
    r, c = s.row, s.col
    by = [(x, y) for x, y in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if 0 <= x < len(s.grid) and 0 <= y < len(s.grid[0]) and s.grid[x][y] == 2]
    if len(s.newly) == 1 and s.minutes == 0: return f'This fresh orange touches rot at {spot(by)}. It is only noted: changing it now would let it infect others in the same minute.'
    return f'Fresh, and next to rot at {spot(by)}, so it turns this minute.'
def turned994(s):
    f = fresh994(s)
    if s.minutes == 1: return f'All noted oranges change together. {f} are still fresh, so the whole box has to be scanned again.'
    if f: return f'{f} fresh orange is left. One more full scan is needed.'
    return 'That was the last fresh orange.'
def gap994(s):
    if any(src.startswith('for row,col in newly') for src, _ in s._gap):
        return 'Any cells left in the scan are empty or already rotten. The noted oranges are changed one by one, all as one minute.'
    return 'Cells passed in between are empty or already rotten.'
scene(994, 'brute', view=view994b, start='while True',
      plan=['Scan the whole box for fresh oranges next to rotten ones', 'Rot them all at once: one minute passes', 'Stop when none are fresh, or none can rot'],
      intro='Each minute, rot spreads one step from every rotten orange at the same time. Simulate it directly: scan the box, mark who turns, then apply the changes together.',
      steps=[step('newly.append', where=tag('note'), plan=0, tone='info', title=lambda s: f'Note row {s.row}, column {s.col}', say=noted994),
             step('if any(', where=tag('far', lambda s: not s._branch), plan=0, tone='move', title=lambda s: f'Row {s.row}, column {s.col} stays fresh',
                  say=lambda s: f'It is fresh orange number {s.fresh} in this scan, but nothing beside it is rotten yet.' if s.minutes == 0 else 'Checked again: still no rotten orange beside it.'),
             step('minutes+=1', where=tag('minute'), plan=1, tone='bad', title=lambda s: f'Minute {s.minutes}: {len(s.newly)} orange' + ('s turn' if len(s.newly) != 1 else ' turns') + ' rotten',
                  say=turned994),
             step('if fresh==0', plan=2, tone='good', where=tag('none', lambda s: s._branch), title='Scan finds nothing fresh', say='Every orange has rotted, so stop counting.')],
      gap=gap994,
      facts=lambda s: cards(s, 'minutes' + {'minute': ' newly', 'none': ' fresh:good newly'}.get(s._tag, ' fresh:good row col newly')),
      outro=lambda s: f'All oranges are rotten after {s._result} minutes. Each minute rescanned the entire box, mostly cells that could not change.')

def view994f(s):
    g = s.grid if s.grid is not None else s._init.grid
    q = list(s.queue or [])
    mark = {p: 'bad' for p in cells994(g, 2)}
    mark.update({p: 'alt' for p in q})
    if s._tag in ('take', 'rot'): mark[s.row, s.col] = 'info'
    if s._tag == 'rot': mark[s.r, s.c] = 'active'
    if s._phase == 'end': q, mark = [], {p: 'bad' for p in cells994(g, 2)}
    return [grid994(g, mark, '2 = rotten · 1 = fresh · 0 = empty · purple = waiting in the queue'), queue('Oranges that rot their neighbors next', q, show=lambda p: f'row {p[0]}, col {p[1]}')]
def near994(p, q): return abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1
def fresh_by994(s):
    g = s.grid; r, c = s.row, s.col
    return [(x, y) for x, y in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if 0 <= x < len(g) and 0 <= y < len(g[0]) and g[x][y] == 1]
def rot994(s):
    if s.fresh == 0: return 'That was the last fresh orange.'
    if s.minutes == 0 and s.fresh == len(cells994(s._init.grid, 1)) - 1: return 'Mark it rotten at once, so no other orange can queue it again. It spreads only in the next minute.'
    return f'It joins the queue and spreads next minute. {s.fresh} {"orange is" if s.fresh == 1 else "oranges are"} still fresh.'
def take994(s):
    near = fresh_by994(s)
    return f'Fresh next to it: {spot(near)}.' if near else 'Nothing to rot. ' + idle994(s)
def idle994(s):
    g = s.grid; r, c = s.row, s.col
    kinds = {}
    for side, x, y in (('above', r - 1, c), ('below', r + 1, c), ('left', r, c - 1), ('right', r, c + 1)):
        inside = 0 <= x < len(g) and 0 <= y < len(g[0])
        kinds.setdefault(('rotten' if g[x][y] == 2 else 'empty') if inside else 'off the box', []).append(side)
    text = '; '.join(f'{andj(v)}: {k}' for k, v in kinds.items())
    return text[0].upper() + text[1:] + '.'
def layer994(s):
    if not s.fresh: return 'No fresh oranges remain, so stop without processing the rest of the queue.'
    if s.minutes == 1: return f'The queue now holds exactly the oranges that rotted this minute. {s.fresh} are still fresh.'
    return f'Only the newest ring, {spot(s.queue)}, can still spread, with {s.fresh} orange left fresh.'
scene(994, 'fast', view=view994f, start='queue=deque()',
      plan=['Queue every orange that is rotten at the start', 'Each one rots only its fresh neighbors', 'One full queue layer equals one minute'],
      intro='Only an orange that just rotted can infect anything new. Keep exactly those in a queue and process them layer by layer, all sources together.',
      steps=[step('minutes=0', plan=0, tone='move', title='Queue the starting rotten oranges', say=lambda s: f'{len(s.queue)} sources spread at once. {s.fresh} oranges are still fresh.'),
             step('row,col=queue.popleft', where=tag('take'), plan=1, tone='move', title=lambda s: f'Take row {s.row}, column {s.col} from the queue', say=take994),
             step('queue.append((r,c))', where=tag('rot'), plan=1, tone='bad', title=lambda s: f'Row {s.r}, column {s.c} rots', say=rot994),
             step('minutes+=1', plan=2, expand=lambda s: ['layer'], tone='good', title=lambda s: f'Minute {s.minutes} complete',
                  say=layer994)],
      gap=lambda s: 'One scan queues rot and counts fresh.',
      routine={'for r,c in': 'checking the four neighbours of one orange; the take step names every fresh one, and each of those gets its own step'},
      facts=lambda s: cards(s, 'minutes fresh:good ' + {'take': 'row col ', 'rot': 'r c '}.get(s._tag, '') + 'queue'),
      outro=lambda s: f'All oranges are rotten after {s._result} minutes. Once nothing is fresh, the oranges still in the queue do not matter.')

# ---------------------------------------------------------------- 210 Course Schedule II
example(210, {'numCourses': 5, 'prerequisites': [[0, 2], [2, 4], [1, 2], [3, 1], [3, 0]]}, [4, 2, 0, 1, 3])
POS210 = {4: (0, .5), 2: (.33, .5), 0: (.66, 0), 1: (.66, 1), 3: (1, .5)}
def graph210(label, s, mark=None, sub=None, edge_mark=None):
    return graph(label, range(5), [(p, c) for c, p in s._args['prerequisites']], directed=True, pos=POS210, height=210, mark=mark, sub=sub, edge_mark=edge_mark)
def view210b(s):
    done = list(s.order or [])
    req = s.requirements or []
    cur = s.course if s._phase == 'step' and s.course is not None and s._sub is None else None
    sub = {i: 'needs ' + ', '.join(map(str, sorted(set(r) - set(done)))) if set(r) - set(done) else 'ready' for i, r in enumerate(req) if i not in done}
    return [graph210('Arrow: finish the tail course first · green = taken', s, mark={**{i: 'done' for i in done}, **({cur: 'good' if cur in done else 'bad'} if cur is not None else {})}, sub=sub),
            chips('Order so far', done)]
def need210(s, c): return sorted(p for x, p in s._args['prerequisites'] if x == c)
def take210b(s):
    c = s.course; need = need210(s, c)
    if not need: return f'Course {c} has no prerequisites, so it can start the order.'
    if len(need) == 1:
        if c == 2: return f'Its only prerequisite, {need[0]}, was taken in the last sweep, so {c} can follow.'
        if c == 0: return f'Course {need[0]} is in the order now, so course 0 is free.'
        return f'Course {c} also needed only {need[0]}, so it goes right after course 0.'
    return f'{andj(need)} were both taken moments ago in this same sweep, so {c} is free too.'
def wait210(s):
    c = s.course; miss = sorted(set(s.requirements[c]) - set(s.completed)); m = andj(miss)
    if s.before == 0:
        if c == 0: return f'Course 0 needs course {m} first, and nothing has been taken yet.'
        if c == 1: return f'Course 1 waits for course {m} as well.'
        if c == 2: return f'Course 2 needs course {m}, which the sweep has not reached yet.'
        return f'Course {c} needs both {m}, and both were just passed over.'
    if c == 0: return f'Checked again: course {m} is still not taken, because the sweep only reaches it after course 0.'
    if c == 1: return f'Course 1 is blocked again for the same reason. Course {m} comes a moment later.'
    return f'{m} are still missing. Course 2 was taken just now, but they were passed over before it.'
def sweep210(s):
    if len(s.order) == s.numCourses: return 'All courses are placed.'
    n = fmt(s.order[-1])
    if len(s.order) == 1: return f'Only course {n} was free. Taking it may unblock others, so sweep again from course 0.'
    return f'Course {n} unblocks courses the sweep had already passed, so it must start over once more.'
def pairs210(s): return f'First all {len(s._args["prerequisites"])} pairs are read, one by one, into a list for each course.'
def gap210(s):
    if any(src.startswith('for course,') for src, _ in s._gap): return pairs210(s)
    return f'Course {andj(v["course"] for _, v in s._gap)} is already taken, so this sweep passes it.'
scene(210, 'brute', view=view210b, start='while len(order)',
      plan=['Sweep all courses, taking any that is unblocked', 'Sweep again while the last one made progress'],
      intro='Build the order directly: sweep through the courses and take each one whose prerequisites are already taken. A sweep that takes nothing would mean a cycle.',
      steps=[step('order.append', plan=0, tone='good', title=lambda s: f'Take course {s.course}', say=take210b),
             step('if course not in completed', plan=0, tone='bad', where=lambda s: not s._branch and s.course not in s.completed,
                  title=lambda s: f'Course {s.course} must wait', say=wait210),
             step('if len(order)==before', expand=lambda s: ['end'], plan=1, tone='move', title=lambda s: f'Sweep done: {len(s.order) - s.before} taken',
                  say=sweep210)],
      gap=gap210,
      facts=lambda s: cards(s, 'numCourses course before completed order:good', **(dict(course=None) if s._sub == 'end' else {})),
      outro=lambda s: f'One valid order is {fmt(s._result)}. Blocked courses were checked again in every sweep.')

def view210f(s):
    order = list(s.order or [])
    step_ = s._phase == 'step'
    cur = s.course if step_ and order else None
    dep = s.dependent if s._tag in ('drop', 'join') else None
    mark = {**{i: 'info' for i in s.queue or []}, **{i: 'done' for i in order}}
    if cur is not None and s._phase == 'step': mark[cur] = 'active'
    if dep is not None: mark[dep] = 'alt'
    return [graph210('Arrow: finish the tail course first · "waits" = prerequisites left', s, mark=mark, sub={i: f'waits {d}' for i, d in enumerate(s.indegree or [])},
                     edge_mark={(cur, dep): 'active'} if dep is not None else {}),
            queue('Ready to take', s.queue or [], side=True),
            chips('Order so far', order)]
def take210(s):
    deps = s.graph[s.course]
    if not deps: return f'Nothing depends on course {s.course}. It simply completes the order.'
    if len(deps) > 1: return f'Courses {andj(deps)} both list {s.course} as a prerequisite, so lower both counts.'
    if not [d for d in s.order[:-1]]: return f'Only course {deps[0]} depends on {s.course}, so only that count needs to change.'
    return f'Course {s.course} counts toward course {deps[0]}. No other count is touched.'
def cross210(s):
    d = s.dependent; need = need210(s, d); c = s.course
    if s.indegree[d]: return f'It needs {andj(need)}. Only {c} is taken, so it still waits.'
    if len(need) > 1: return f'{c} was the last one missing of {andj(need)}, so course {d} is ready.'
    return f'Course {d} needed only {c}, so its count is 0: it is ready.'
scene(210, 'fast', view=view210f, start='queue=deque',
      plan=['Count prerequisites; courses with none are ready', 'Take a ready course and add it to the order', 'Cross it off each course that needed it'],
      intro='A course becomes available at the exact moment its last prerequisite is taken. Count what each one waits for, and the moment a count hits zero, queue it.',
      steps=[step('order=[]', plan=0, tone='info', title=lambda s: f'Only course {", ".join(map(str, s.queue))} waits for nothing', say='Courses with a count of 0 can start the order.'),
             step('order.append', where=tag('take'), plan=1, tone='good', title=lambda s: f'Take course {s.course}', say=take210),
             step('indegree[dependent]-=1', where=tag('drop'), plan=2, tone=lambda s: 'good' if s.indegree[s.dependent] == 0 else 'move',
                  title=lambda s: f'Course {s.dependent} waits for one less', calc=lambda s: f'{s.indegree[s.dependent] + 1} − 1 = {s.indegree[s.dependent]}',
                  say=cross210),
             step('queue.append(dependent)', where=tag('join'), plan=2, tone='good', title=lambda s: f'Course {s.dependent} joins the ready queue', say=lambda s: f'It queues behind course {andj(s.queue[:-1])}.' if len(s.queue) > 1 else 'It is the only course ready now, so it is taken next.')],
      gap=pairs210,
      facts=lambda s: cards(s, 'course dependent indegree queue order:good', **({} if s._tag in ('drop', 'join') else dict(dependent=None)), **({} if s._tag else dict(course=None))),
      outro=lambda s: f'The order {fmt(s._result)} takes every course. Each arrow was crossed off exactly once.')

# ---------------------------------------------------------------- 785 Is Graph Bipartite?
example(785, {'graph': [[1, 3], [0, 2], [1, 3], [0, 2], [5, 6], [4, 6], [4, 5]]}, False)
POS785 = {0: (0, 0), 1: (.34, 0), 2: (.34, 1), 3: (0, 1), 4: (.66, .5), 5: (1, 0), 6: (1, 1)}
def graph785(s, label, mark=None, edge_mark=None, sub=None):
    adj = s._args['graph']
    edges = [(u, v) for u, row in enumerate(adj) for v in row if u < v]
    return graph(label, range(len(adj)), edges, pos=POS785, height=200, mark=mark, edge_mark=edge_mark, sub=sub)
GROUP785 = ['group A', 'group B']
def view785b(s):
    mark, em, sub = {}, {}, {}
    if s._phase == 'step':
        side = [(s.mask >> v) & 1 for v in range(7)]
        mark = {v: 'alt' if side[v] else 'info' for v in range(7)}
        sub = {v: 'AB'[side[v]] for v in range(7)}
        em = {tuple(sorted((s.node, s.neighbor))): 'bad'}
    if s._phase == 'end': em = {(4, 5): 'bad', (5, 6): 'bad', (4, 6): 'bad'}
    return [graph785(s, 'Every edge must join a node in A to a node in B', mark, em, sub)]
def why785(s):
    m = s.mask; u, v = s.node, s.neighbor
    b = [x for x in range(7) if m >> x & 1]
    g = 'B' if m >> u & 1 else 'A'
    if m == 0: return f'All seven nodes start in group A, so edge {u}–{v} already sits inside a group. One such edge rejects the whole split.'
    if m == 127: return 'The last split puts every node in B. It fails like the first one, so no split is left.'
    if m == 126: return 'Only node 0 is left in A. Edges among the other six still sit inside group B.'
    text = f'B holds {andj(b)}. '
    if m in (5, 10): return text + f'This splits the square 0–1–2–3 perfectly, but triangle edge {u}–{v} still has both ends in {g}.'
    return text + f'Edge {u}–{v} has both ends in {g}, so reject.'
def gap785(s):
    masks = [v['mask'] for src, v in s._gap if 'mask' in v]
    if masks and s.mask - max(masks[0], 0) > 1: return f'Splits {masks[0] + 1} to {s.mask} are tried too. Each leaves some edge inside one group.'
    return ''
scene(785, 'brute', view=view785b, start='for mask',
      plan=['Try a split; reject it if an edge stays inside a group', 'Out of splits: the answer is no'],
      intro='A graph is bipartite if its nodes split into two groups with every edge crossing between them. The blunt test: try every possible split.',
      steps=[step('if valid', plan=lambda s: 1 if s.mask == 127 else 0, tone='bad', title=lambda s: f'Split {s.mask + 1} fails on edge {s.node}–{s.neighbor}',
                  calc=lambda s: f'{s.node} and {s.neighbor} are both in {GROUP785[(s.mask >> s.node) & 1]}', say=why785, where=lambda s: not s._branch and (s.mask < 16 or s.mask >= 126))],
      gap=gap785, routine={'for node,neighbors in': 'reading the edges of one split; the step names the first edge that fails it',
                           'for neighbor in neighbors': 'reading the edges of one split; the step names the first edge that fails it'},
      facts=lambda s: cards(s, 'mask node neighbor valid', mask=f'{s.mask} = {s.mask:07b}' if s.mask is not None else None),
      outro='All 128 splits of seven nodes fail, so the answer is False. The triangle 4–5–6 was the cause all along, and no split of the other nodes could fix it.')

def view785f(s):
    step_ = s._phase == 'step'
    color = list(s.color) if s.color else [-1] * 7
    mark = {v: 'alt' if c == 1 else 'info' for v, c in enumerate(color) if c != -1}
    sub = {v: 'AB'[c] for v, c in enumerate(color) if c != -1}
    em = {}
    node = s.node if step_ and s.node is not None and s.neighbor is not None else None
    if step_ and node is not None and s.neighbor in s._args['graph'][node] and s._sub is None:
        em = {tuple(sorted((node, s.neighbor))): 'bad' if color[node] == color[s.neighbor] else 'good'}
    if s._sub == 'start' or s._tag == 'take': em = {}
    if s._tag == 'take': mark[s.node] = 'active'
    if s._phase == 'end': em = {(5, 6): 'bad'} if not s._result else {}
    return [graph785(s, 'A / B under a node = its group', mark, em, sub), queue('Queue of nodes to check', s.queue or [] if s._phase != 'end' else [], side=True)]
def force785(s):
    v, n = s.neighbor, s.node; g = 'AB'[s.color[v]]; other = 'AB'[s.color[n]]
    if v == 1: return f'Node 1 touches node 0, which is in group {other}, so it has no choice: it must be {g}.'
    if v == 3: return f'Node 3 also touches node 0, so it is forced into group {g} as well.'
    if v == 2: return f'Node 2 touches node 1 in group {other}, so it swings back to group {g}.'
    if v == 5: return f'Node 5 touches node 4, so it must take the other group, {g}.'
    return f'Node 6 touches node 4 too, so it is forced into {g}, the same group as node 5.'
def agree785(s):
    d = 'AB'[s.color[s.node]]
    if s._branch: return f'Both are forced into group {d}. The choices were forced, so no other split can work.'
    other = 'AB'[s.color[s.neighbor]]
    if s.neighbor in (s.queue or []): return f'This edge closes the square. Node 2 was placed through node 1, yet it still differs from node 3, so there is no clash.'
    return f'Node {s.neighbor} is already in {other} and node {s.node} is in {d}. They differ, so this edge is fine.'
scene(785, 'fast', view=view785f, start='for start',
      plan=['Put an uncoloured node in group A', 'Force each neighbor into the other group', 'A neighbor already in the same group: fail'],
      intro='No need to guess. Once one node is placed, every neighbor is forced into the other group, and their neighbors back again. Just follow the forced choices and watch for a clash.',
      steps=[step('queue=deque([start])', expand=lambda s: ['start'], plan=0, tone='move', title=lambda s: f'Start a new piece at node {s.start}', say=lambda s: 'The choice of group for the first node is free, so call it A.' if s.start == 0 else f'Node {s.start} was never reached, so it is a separate piece and needs its own start.'),
             step('node=queue.popleft', where=tag('take'), plan=1, tone='move', title=lambda s: f'Take node {s.node} from the queue',
                  say=lambda s: f'It is in group {"AB"[s.color[s.node]]}. Check its neighbors {andj(s._args["graph"][s.node])}, one by one.'),
             step('queue.append(neighbor)', where=tag('wait'), plan=1, tone='info', title=lambda s: f'Queue node {s.neighbor}', say=lambda s: f'Its group is settled. Its own neighbors {andj(s._args["graph"][s.neighbor])} are checked when it comes out.'),
             step('color[neighbor]=1-color[node]', plan=1, tone='info', title=lambda s: f'Node {s.neighbor} must go in group {"AB"[s.color[s.neighbor]]}',
                  say=force785),
             step('elif color[neighbor]==color[node]', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'bad' if s._branch else 'good',
                  title=lambda s: f'Clash on edge {s.node}–{s.neighbor}' if s._branch else f'Edge {s.node}–{s.neighbor} already agrees',
                  say=agree785)],
      gap=lambda s: f'Nodes {andj(range(1, s.start))} already have a group, so no new piece starts at them.',
      facts=lambda s: cards(s, 'start node neighbor color queue', **(dict(node=None, neighbor=None) if s._sub == 'start' else dict(neighbor=None) if s._tag == 'take' else {})),
      outro='The first piece split cleanly, the triangle could not, so the answer is False. Each node and edge was looked at only a constant number of times.')

# ---------------------------------------------------------------- 98 Validate Binary Search Tree
example(98, {'root': [8, 4, 12, 2, 6, 10, 14, None, None, None, None, 7]}, False)
def view98b(s):
    vals = list(s.values or [])
    cur = s.node if s._phase == 'step' and s.index is None else None
    i = s.index if s._phase == 'step' else None
    mark = {n.id: 'done' for n in all230(s._init.root) if n.val in vals}
    if cur: mark[cur.id] = 'active'
    am = {}
    if i is not None: am = {i - 1: 'bad' if vals[i] <= vals[i - 1] else 'good', i: 'bad' if vals[i] <= vals[i - 1] else 'good'}
    if s._phase == 'end': am = {3: 'bad', 4: 'bad'}; mark = {n.id: 'bad' for n in all230(s._init.root) if n.val in (7, 8)}
    return [tree('Tree · green = already read', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=mark),
            array('Values read left, node, right', vals, mark=am, index=False, small=True)]
def bad98(s): return s.values[s.index] <= s.values[s.index - 1]
def read98(s):
    n = s.node; v = fmt(n); p, side = up(s._init.root, n)
    if len(s.values) == 1: return f'{v} is the leftmost node: nothing in the tree should be smaller, so it is written first.'
    before_ = s.values[-2]
    if s.values[-1] <= before_: return f'{v} is written right after {fmt(before_)} but is smaller. The check will catch this.'
    if p is None: return f'The whole left half is written, so the root {v} comes next.'
    if n.left is None: return f'{v} is the {side} child of {fmt(p)} with nothing on its left, so it follows {fmt(before_)} directly.'
    if n.left.val == before_: return f'The left child {fmt(before_)} is done, so its parent {v} is written now.'
    return f'Everything on the left of {v}, ending with {fmt(before_)}, is written, so {v} follows.'
def pair98(s):
    a, b = s.values[s.index - 1], s.values[s.index]
    if b <= a: return f'{b} comes after {a} but is smaller, so the list does not rise all the way. The answer is False.'
    if s.index == 1: return f'{b} is larger than {a}, as a search tree requires. Check the next pair.'
    if s.index == 2: return f'{b} is larger than {a}: still rising.'
    return f'Up to the root {b} the list keeps rising. The next pair starts the right half.'
scene(98, 'brute', view=view98b, start='visit(root)',
      plan=['Read the tree left, node, right into a list', 'Check each neighbor pair increases', 'Any step down or repeat: not a search tree'],
      intro='Reading a valid search tree left, node, right gives strictly increasing values. So write the values out in that order and check the list.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Read {fmt(s.node)}', say=read98),
             step('if values[index]<=values[index-1]', plan=lambda s: 2 if bad98(s) else 1, tone=lambda s: 'bad' if bad98(s) else 'good',
                  title=lambda s: f'{s.values[s.index - 1]} then {s.values[s.index]}: ' + ('goes down' if bad98(s) else 'increases'),
                  say=pair98)],
      facts=lambda s: cards(s, 'node index values'),
      outro='The list is not increasing, so this is not a binary search tree. The whole tree was copied into a list before any check happened.')

def rng98(lo, hi): return f'{fmt(lo)} to {fmt(hi)}'
def view98f(s):
    step_ = s._phase == 'step'
    cur = s._call.node if step_ else None
    calls = [c for c in s._calls if c.name == 'valid' and isinstance(c.args.get('node'), Node)] if s._phase != 'start' else []
    sub = {c.node.id: rng98(c.lower, c.upper) for c in calls}
    mark = {c.node.id: 'done' if c.lower < c.node.val < c.upper else 'bad' for c in calls}
    if cur and mark.get(cur.id) != 'bad': mark[cur.id] = 'active'
    if step_ and s._sub == 'split':
        for n in (cur.left, cur.right):
            if n is not None:
                mark[n.id] = 'info'; sub[n.id] = rng98(s.lower, cur.val) if n == cur.left else rng98(cur.val, s.upper)
    return [tree('Tree · under each node: the range it must fit in', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub, mark=mark)]
def fits98(s):
    n = s._call.node; v = fmt(n); lo, hi = s.lower, s.upper; p, side = up(s._init.root, n)
    if s._branch: return f'It is smaller than its parent, as a left child should be, but it sits in the right subtree of {fmt(lo)}, so it must also be larger than {fmt(lo)}.'
    if p is None: return f'{v} is the root. No ancestor restricts it, so any value is allowed.'
    if lo == -float('inf'):
        if up(s._init.root, p)[0] is None: return f'{v} is left of {fmt(p)}, so it only has to stay below {fmt(hi)}.'
        return f'{v} is left of {fmt(p)}, itself left of the root. The tighter limit, below {fmt(hi)}, is what counts.'
    if hi == float('inf'): return f'{v} is right of {fmt(p)}, so it only has to be above {fmt(lo)}.'
    return f'{v} has two limits from two ancestors: above {fmt(lo)} and below {fmt(hi)}.'
def pass98(s):
    n = s._call.node; v = fmt(n); lo, hi = s.lower, s.upper
    if up(s._init.root, n)[0] is None: return f'Everything left of {v} must be below it, everything right above it. These limits are handed down.'
    if n.right is None: return f'Only a left child here. It must be below {v}, and still above the {fmt(lo)} set higher up.'
    return f'Left child of {v} must fit {rng98(lo, n.val)}, right child {rng98(n.val, hi)}. Old limits are never dropped.'
scene(98, 'fast', view=view98f, start='return valid(root,-float',
      plan=['Check the node sits inside its allowed range', 'Narrow the range for each child', 'A value outside its range: stop, False'],
      intro='Comparing a node only with its parent is not enough: every ancestor sets a limit. Carry those limits down as an open range, and check each node once.',
      steps=[step('if not lower<node.val<upper', plan=lambda s: 2 if s._branch else 0, tone=lambda s: 'bad' if s._branch else 'good',
                  title=lambda s: f'{fmt(s._call.node)} ' + ('breaks its range' if s._branch else 'fits its range'), calc=lambda s: f'{fmt(s.lower)} < {fmt(s._call.node)} < {fmt(s.upper)}' + (' is false' if s._branch else ''),
                  say=fits98),
             step('return valid(node.left', before=True, expand=lambda s: ['split'], plan=1, tone='info', where=lambda s: (s._call.node.left is not None or s._call.node.right is not None) and not any(c.parent == s._call.id for c in s._calls),
                  title=lambda s: f'Limits for the children of {fmt(s._call.node)}', say=pass98)],
      facts=lambda s: cards(s, 'node lower upper'),
      outro='The answer is False. The single walk stopped at the first broken limit, without building any list.')

# ---------------------------------------------------------------- 79 Word Search
example(79, {'board': [['A', 'B', 'C'], ['B', 'F', 'D']], 'word': 'ABCD'}, True)
def inside79(s):
    b = s._args['board']; return 0 <= s._call.row < len(b) and 0 <= s._call.col < len(b[0])
def chain79(s):
    by = {c.id: c for c in s._calls}; c, out = s._call, []
    while c is not None and c.name == 'visit': out.append((c.row, c.col)); c = by.get(c.parent)
    return out[::-1]
def view79(s, fast):
    b = s._args['board']; w = s._args['word']; step_ = s._phase == 'step'
    used = set(s.used or ())
    cur = (s._call.row, s._call.col) if step_ else None
    mark = {p: 'info' for p in used}
    if cur: mark[cur] = 'active'
    n = len(used)
    if step_ and fast and s._sub in ('miss', 'used'): mark[cur] = 'bad'
    if step_ and not fast and s._sub == 'full': mark[cur] = 'good' if s.path == w else 'bad'
    if step_ and fast and s._sub == 'found': mark = {p: 'good' for p in used | {cur}}; n = len(w)
    if s._phase == 'end': mark = {p: 'good' for p in [(0, 0), (0, 1), (0, 2), (1, 2)]}; n = len(w)
    board = grid('Board · blue = cells in the current path', b, mark=mark, ptr=[('here', cur, 'active')] if cur else [])
    if fast:
        return [board, chips('Word to spell (blue = letters matched)', list(w), mark={i: 'good' if s._phase == 'end' or (step_ and s._sub == 'found') else 'info' for i in range(n)})]
    spelt = w if s._phase == 'end' else (s.path if s._sub in ('attempt', 'full') else spelled79(s)) if step_ else ''
    checked = s._sub == 'full' or s._phase == 'end'
    colors = {i: 'good' if x == w[i] else 'bad' for i, x in enumerate(spelt)} if checked else {}
    return [board, chips(f'Path letters · compared with "{w}" at full length', list(spelt), mark=colors)]
def spelled79(s): return ''.join(s._args['board'][r][c] for r, c in chain79(s))
def grow79(s):
    cell = chain79(s)[-1]; r, c = cell; t = spelled79(s); w = s._args['word']
    earlier = any(x.name == 'visit' and x.id < s._call.id and (x.row, x.col) == (1, 0) for x in s._calls)
    if len(t) == 1: return f'Start a walk at this {t}. Nothing is compared until {len(w)} letters have been collected.'
    if t == w[:len(t)]:
        if len(t) == 2: return f'{"Another walk takes the other B" if (r, c) == (0, 1) else "Step to the B"}, at row {r}, column {c}. No comparison is made.'
        return 'This C keeps the walk on track, though this method will not notice until the end.'
    if (chain79(s)[-2]) == (0, 1): return 'F can never stand where C is needed, but nothing checks, so the walk goes on.'
    return 'This F can never match the C needed here, but the walk carries on to four letters anyway.'
def full79(s):
    if s._ret: return 'It equals the word, so the search stops.'
    end = s.path[-1]; second = chain79(s)[1] == (0, 1)
    if second: return f'"{s.path}" was already rejected once through the lower B, and is built all over again.'
    if end == 'D': return 'The D is right, but letter 3 is F, so the whole walk was wasted.'
    return f'Only now is it compared, although the mistake was already made at letter 3.'
def back79(s):
    t = spelled79(s); cell = chain79(s)[-1]
    if len(t) == 3: return f'Both walks through this F failed, so it becomes free again{" for the upper B" if chain79(s)[1] == (1, 0) else ""}.'
    return 'Every walk through the lower B is used up. Free it, and let A try its other neighbor.'
scene(79, 'brute', view=lambda s: view79(s, False), start='return any(visit(row,col,""',
      plan=['Walk to any unused neighbor, collecting letters', 'At full length, compare with the word', 'Step back and free the cell'],
      intro='Spell out every walk of the right length that never reuses a cell, and only then compare it with the word.',
      steps=[step('used.add', plan=0, tone='info', title=lambda s: f'Path now spells "{spelled79(s)}"', say=grow79),
             step('return path==word', before=True, expand=lambda s: ['attempt'], plan=0, tone='move',
                  title=lambda s: f'Move to "{s.path[-1]}" to finish this walk',
                  say=lambda s: f'The walk now spells "{s.path}". Next compare all four letters with "{s.word}".'),
             step('return path==word', expand=lambda s: ['full'], plan=1, tone=lambda s: 'good' if s._ret else 'bad', title=lambda s: f'Compare "{s.path}" with "{s.word}"',
                  say=full79),
             step('used.remove', plan=2, tone='move', where=lambda s: not s.found, title=lambda s: f'Step back from "{spelled79(s)}"', say=back79)],
      facts=lambda s: cards(s, 'word row col path:good used'),
      outro='The word exists. Several walks were followed to full length although their third letter was already wrong.')

def match79(s):
    r, c = s._call.row, s._call.col; i = s._call.index; w = s._args['word']
    if i == 0: return f'The first letter is here. Take the cell and look around it for "{w[1]}".'
    if i == 1:
        if (r, c) == (1, 0): return f'The B below A fits. Look around it for "{w[2]}".'
        return f'The other B, right of A, fits too. Try for "{w[2]}" from here.'
    return f'This C is next to the second B. Only "{w[3]}" is still missing.'
def tried_outside79(s):
    start = len(s._prev._calls)
    rows, cols = len(s._args['board']), len(s._args['board'][0])
    outside = [call for call in s._calls[start:] if call.name == 'visit' and not (0 <= call.row < rows and 0 <= call.col < cols)]
    if not outside: return ''
    return f'{len(outside)} off-board {"direction was" if len(outside) == 1 else "directions were"} skipped first. '
def miss79(s):
    r, c, i = s._call.row, s._call.col, s._call.index
    letter, wanted = s._args['board'][r][c], s.word[i]
    return tried_outside79(s) + f'Row {r}, column {c} has "{letter}". The path needs "{wanted}", so abandon this direction.'
def revisit79(s):
    r, c = s._call.row, s._call.col
    return tried_outside79(s) + f'Row {r}, column {c} is in the current path, so it cannot be used again.'
scene(79, 'fast', view=lambda s: view79(s, True), start='return any(visit(row,col,0',
      plan=['Letter matches: take the cell and go on', 'Wrong letter: abandon this direction at once', 'No way onward: free the cell and back up'],
      intro='Check each letter as it is reached. A wrong letter ends that branch immediately, so only paths that match the start of the word are ever extended.',
      steps=[step('used.add', plan=0, tone='good', title=lambda s: f'"{s._args["board"][s._call.row][s._call.col]}" matches letter {s._call.index + 1}',
                  say=lambda s: tried_outside79(s) + match79(s)),
             step('return False', expand=lambda s: ['used'], plan=1, tone='bad',
                  where=lambda s: inside79(s) and (s._call.row, s._call.col) in s.used,
                  title=lambda s: f'Skip the used cell at {s._call.row}, {s._call.col}', say=revisit79),
             step('return False', expand=lambda s: ['miss'], plan=1, tone='bad', where=lambda s: inside79(s) and (s._call.row, s._call.col) not in s.used,
                  title=lambda s: f'"{s._args["board"][s._call.row][s._call.col]}" is not "{s._args["word"][s._call.index]}"', say=miss79),
             step('if not (0<=row', before=True, expand=lambda s: ['attempt'], plan=0, tone='move',
                  where=lambda s: s._call.index == len(s.word) - 1 and inside79(s) and (s._call.row, s._call.col) not in s.used,
                  title=lambda s: f'Move to row {s._call.row}, column {s._call.col}',
                  say=lambda s: tried_outside79(s) + f'This cell is unused. Check whether it holds the final letter, "{s.word[-1]}".'),
             step('return True', expand=lambda s: ['found'], plan=0, tone='good', title='Last letter found', say='Every letter has been matched along one path, so the answer is True.'),
             step('used.remove', plan=2, tone='move', where=lambda s: not s.found, title=lambda s: f'Back out of row {s._call.row}, column {s._call.col}',
                  say=lambda s: tried_outside79(s) + 'No C is next to this B. Free the cell, and let A try its other neighbor.')],
      facts=lambda s: cards(s, 'word row col index used'),
      outro='The word exists. One dead end was tried and dropped early, and wrong letters were never extended.')

# ---------------------------------------------------------------- 124 Binary Tree Maximum Path Sum
example(124, {'root': [-10, 9, 20, -3, None, 15, 7]}, 42)
def gain124(n): return 0 if n is None else max(0, n.val + max(gain124(n.left), gain124(n.right)))
def thru124(n): return n.val + gain124(n.left) + gain124(n.right)
def best124(s): return max([thru124(c.node) for c in s._calls if c.name == 'best' and isinstance(c.args.get('node'), Node)], default=None)
def view124b(s):
    cur = s._call.node if s._phase == 'step' else None
    sub = {n.id: f'adds {fmt(gain124(n))}' for n in (cur.left, cur.right) if n is not None} if cur else {}
    seen = [c.node for c in s._calls if c.name == 'best' and c.done and isinstance(c.node, Node)]
    mark = {**{n.id: 'done' for n in seen}, **{i: 'info' for i in sub}}
    if cur: mark[cur.id] = 'active'
    if s._phase == 'end': mark = {n.id: 'good' for n in all230(s._init.root) if n.val in (15, 20, 7)}
    return [tree('Tree · "adds" = the most a branch can contribute', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub, mark=mark)]
def top124(s):
    n = s._call.node; v = fmt(n)
    if n.id == s._init.root.id: return f'Topped at {v}, a path may use one run down each side. Measuring them walks both subtrees completely.'
    if not kids(n):
        if n.val < 0: return f'{v} is a leaf, so the only path topped here is {v} itself.'
        if n.val == 15: return 'A leaf again: 15 alone, well short of the 42 already found through 20.'
        return 'The leaf 7 alone is also far below the best.'
    if len(kids(n)) == 1: return f'The only child of {v} is negative and would lower the sum, so that side counts 0.'
    return f'{v} gains from both sides, {fmt(gain124(n.left))} and {fmt(gain124(n.right))}. This is the largest sum found.'
def under124(s):
    n = s._call.node; v = fmt(n)
    if s.through != s._ret: return f'The best path, {fmt(s._ret)}, lies lower down and never touches {v}.'
    if len(kids(n)) == 1: return f'The child on its own is worse than {v}, so {v} alone is best here.'
    return f'Using both children of {v} beats anything that stays inside one of them.'
scene(124, 'brute', view=view124b, start='return best(root)',
      plan=['Add the best gain on each side: the path topped here', 'Keep the best of this node and both subtrees'],
      intro='A path has one topmost node, where it may use both sides. Try every node as that top: take the best downward run on each side, ignoring a side that would lower the sum.',
      steps=[step('through=node.val', plan=0, tone='info', title=lambda s: f'Path topped by {fmt(s._call.node)}: {fmt(s.through)}',
                  calc=lambda s: f'{fmt(s._call.node)} + {fmt(gain124(s._call.node.left))} + {fmt(gain124(s._call.node.right))} = {fmt(s.through)}',
                  say=top124),
             step('return max(through', plan=1, tone='good', where=lambda s: s._call.node.left is not None or s._call.node.right is not None,
                  title=lambda s: f'Best within the subtree of {fmt(s._call.node)}: {fmt(s._ret)}', say=under124)],
      facts=lambda s: cards(s, 'node through:good'),
      outro=lambda s: f'The maximum path sum is {s._result}. The downward gains were measured again for every node above them.')

def view124f(s):
    cur = s._call.node if s._phase == 'step' else None
    calls = [c for c in s._calls if isinstance(c.args.get('node'), Node)] if s._phase != 'start' else []
    sub = {c.node.id: f'adds {fmt(max(0, c.ret))}' for c in calls if c.done and c.node.id != s._init.root.id}
    if cur and s._ret is not None:
        sub[cur.id] = f'branch {fmt(s._ret)}' if cur.id == s._init.root.id else f'adds {fmt(max(0, s._ret))}'
    mark = {i: 'done' for i in sub}
    if cur: mark[cur.id] = 'active'
    if s._phase == 'end': mark = {n.id: 'good' for n in all230(s._init.root) if n.val in (15, 20, 7)}
    return [tree('Tree · "adds" = contribution a parent can use', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub, mark=mark)]
def raw124(s): return [c.ret for c in s._calls if c.parent == s._call.id and isinstance(c.args.get('node'), Node)]
def bend124(s):
    n = s._call.node; here = n.val + s.left + s.right; old = s._prev.best
    if old is None or old == -float('inf'): return f'The first complete path seen is {fmt(n)} alone. It is the record for now.'
    if s.best > old: return f'{fmt(here)} beats the old record of {fmt(old)}.'
    if n.val > 0 and not kids(n): return f'{fmt(here)} does not beat {fmt(s.best)}, so the record stays.'
    return f'Even using both sides this gives only {fmt(here)}, short of {fmt(s.best)}.'
def offer124(s):
    n = s._call.node; v = fmt(n)
    if n.id == s._init.root.id: return 'The root has no parent, so this offer goes unused. The answer is the best path recorded.'
    if len(kids(n)) == 2: return f'A parent can continue down only one side of {v}, so the offer is {v} + {fmt(max(s.left, s.right))} and the {fmt(min(s.left, s.right))} is left out.'
    if kids(n): return f'With the negative branch dropped, {v} can offer only itself.'
    if n.val < 0: return f'Return {v}, the sum of the only downward path here. The parent drops the negative result and uses a contribution of 0.'
    if n.val == 15: return 'A positive leaf: a parent gains 15 by extending into it.'
    return 'This leaf offers 7, which will lose to its sibling one level up.'
scene(124, 'fast', view=view124f, start='gain(root)',
      plan=['Drop any child offer that is negative', 'Score the path that bends at this node', 'Offer the parent the node plus one side only'],
      intro='Walk the tree once, from the leaves up. At each node two different numbers matter: the best path bending here, and the best single branch a parent could extend.',
      steps=[step('left=max(0,gain', before=True, where=tag('wait', lambda s: bool(kids(s._call.node))), plan=0, tone='info', title=lambda s: f'Node {fmt(s._call.node)} waits for its children',
                  say=lambda s: f'{fmt(s._call.node)} needs what {andj(kids(s._call.node))} can add before any path through it can be scored.'),
             step('right=max(0,gain', plan=0, tone='bad', where=lambda s: any(r < 0 for r in raw124(s)), title=lambda s: f'Node {fmt(s._call.node)} refuses a negative side',
                  calc=lambda s: f'max(0, {fmt(min(raw124(s)))}) = 0', say='Extending into that branch would only lower the total, so the path simply does not go there.'),
             step('best=max(best,node.val', plan=1, tone=lambda s: 'good' if s._prev.best is None or s.best > s._prev.best else 'info',
                  title=lambda s: f'Path bending at {fmt(s._call.node)}: {fmt(s._call.node.val + s.left + s.right)}', calc=lambda s: f'{fmt(s._call.node)} + {fmt(s.left)} + {fmt(s.right)} = {fmt(s._call.node.val + s.left + s.right)}',
                  say=bend124),
             step('return node.val+max', plan=2, tone='move', title=lambda s: f'Node {fmt(s._call.node)} has branch sum {fmt(s._ret)}',
                  calc=lambda s: f'{fmt(s._call.node)} + max({fmt(s.left)}, {fmt(s.right)}) = {fmt(s._ret)}',
                  say=offer124)],
      facts=lambda s: cards(s, 'node left right best:good', **(dict(left=None, right=None) if s._tag == 'wait' else {})),
      outro=lambda s: f'The maximum path sum is {s._result}: 15 → 20 → 7. It does not pass through the root.')

# ---------------------------------------------------------------- 127 Word Ladder
POS127 = {'hit': (0, .5), 'hot': (.22, .5), 'dot': (.47, 0), 'lot': (.47, 1), 'dog': (.73, 0), 'log': (.73, 1), 'cog': (1, .5)}
def graph127(label, edges, **kw):
    return safe_graph(label, list(POS127), edges, pos=POS127, height=200, **kw)
def view127b(s):
    step_ = s._phase == 'step'
    edges = sorted({tuple(sorted((a, b))) for a, row in (s.graph or {}).items() for b in row})
    building = step_ and s.queue is None
    mark, sub, em = {}, {}, {}
    if building:
        mark = {s.word: 'active', s.other: 'alt'}
        if s._tag == 'link':
            pair = tuple(sorted((s.word, s.other))); edges = sorted(set(edges) | {pair}); em = {pair: 'good'}
    elif step_:
        mark = {**{w: 'done' for w in s.seen or ()}, **{w: 'info' for w, _ in s.queue}, s.word: 'active'}
        if s.neighbor is not None and s._sub == 'add': mark[s.neighbor] = 'alt'; em = {tuple(sorted((s.word, s.neighbor))): 'good'}
    if s._phase == 'end': mark = {w: 'good' for w in ['hit', 'hot', 'dot', 'dog', 'cog']}
    return [graph127('Words one letter apart are linked', edges, mark=mark, edge_mark=em),
            queue('Queue: word and ladder length', [] if s._phase == 'end' else s.queue or [], show=lambda q: f'{q[0]} · {q[1]}')]
def diff127(a, b): return next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
def ladder127(args, word):
    par = parents127(args); out = [word]
    while out[-1] in par: out.append(par[out[-1]])
    return ' → '.join(f'"{w}"' for w in reversed(out))
def diffs127(s): return [i + 1 for i, (a, b) in enumerate(zip(s.word, s.other)) if a != b]
def links127(s):
    d = diffs127(s)
    if s.word == s.beginWord and s.other == 'hot': return f'"hit" and "hot" differ only in letter {d[0]}, so one step joins them. Every pair of words is compared like this.'
    if len(d) == 1: return f'"{s.word}" and "{s.other}" differ only in letter {d[0]}: link them.'
    return f'"{s.word}" and "{s.other}" differ in letters {andj(d)}. One change cannot turn one into the other.'
def visit127(s):
    if s.word == s.endWord: return f'This is the target, first reached at length {s.depth}.'
    near = s.graph[s.word]; new = [w for w in near if w not in s.seen]
    if s.word == s.beginWord: return f'Words are visited in order of ladder length. The start links only to {quoted(new)}.'
    if not new: return f'Every word linked to "{s.word}" was reached already, so it adds nothing.'
    old = [w for w in near if w in s.seen and w in [x for x, _ in s.queue]]
    return f'Unseen from here: {quoted(new)}.' + (f' {quoted(old)} is already waiting in the queue.' if old else f' The other links lead back.')
def reach127(s): return f'First time seen, so this is a shortest way to it: {ladder127(s._args, s.neighbor)}.'
def gap127(s):
    neighbors = list(dict.fromkeys(v['neighbor'] for h, v in s._gap if h.startswith('for neighbor')))
    starts = [v['word'] for h, v in s._gap if h.startswith('for i,word')]
    notes = []
    if starts: notes.append(f'The last word, {quoted(starts)}, has no later word to compare with.')
    if neighbors: notes.append(f'{quoted(neighbors)} {"were" if len(neighbors) > 1 else "was"} seen before, so not added again.')
    return ' '.join(notes)
scene(127, 'brute', view=view127b, start='for i,word',
      plan=['Compare every pair of words to build the links', 'Explore words in order of ladder length', 'Add each unseen neighbor, one word longer'],
      intro=lambda s: f'Treat words as points, linked when they differ in one letter. The shortest ladder from "{s.beginWord}" to "{s.endWord}" is then the shortest route. First build all the links.',
      steps=[step('if sum(', where=lambda s: not s._branch, plan=0, tone='bad', title=lambda s: f'Compare "{s.word}" with "{s.other}": no link', say=links127),
             step('graph[other].append(word)', where=tag('link'), plan=0, tone='good', title=lambda s: f'Compare "{s.word}" with "{s.other}": link them', say=links127),
             step('word,depth=queue.popleft()', plan=1, tone=lambda s: 'good' if s.word == s.endWord else 'move', title=lambda s: f'Visit "{s.word}" at length {s.depth}',
                  say=visit127),
             step('queue.append((neighbor', expand=lambda s: ['add'], plan=2, tone='info', title=lambda s: f'Reach "{s.neighbor}" at length {s.depth + 1}', say=reach127)],
      gap=gap127,
      facts=lambda s: cards(s, 'beginWord endWord' if s._phase == 'start' else 'i word other graph' if s.queue is None else 'word depth neighbor seen queue', **({} if s._sub == 'add' else dict(neighbor=None))),
      outro=lambda s: f'The shortest ladder has {s._result} words. Comparing every pair of words is the costly part when the list is large.')

def parents127(args):
    begin, todo, rest, out = args['beginWord'], [args['beginWord']], [w for w in args['wordList']], {}
    while todo:
        w = todo.pop(0)
        for i in range(len(w)):
            for n in sorted(x for x in rest if x[:i] + x[i + 1:] == w[:i] + w[i + 1:] and x != w):
                out[n] = w; rest.remove(n); todo.append(n)
    return out
def view127f(s):
    step_ = s._phase == 'step'
    remaining = set(s.remaining if s.remaining is not None else s._args['wordList'])
    par = parents127(s._args)
    found = [w for w in POS127 if w in par and w not in remaining] if s._phase != 'start' else []
    edges = [(par[w], w) for w in found]
    queued = [w for w, _ in s.queue or []]
    mark = {**{w: 'done' for w in found + [s._args['beginWord']]}, **{w: 'info' for w in queued}}
    if step_: mark[s.word] = 'active'
    if step_ and s._sub == 'add': mark[s.candidate] = 'alt'
    em = {(s.word, s.candidate): 'good'} if step_ and s._sub == 'add' else {}
    if s._phase == 'end':
        route = [s._args['endWord']]
        while route[-1] in par: route.append(par[route[-1]])
        mark = {w: 'good' for w in route}; em = {(b, a): 'good' for a, b in zip(route, route[1:])}
    return [graph127('Links are drawn only when a word is discovered', edges, mark=mark, edge_mark=em),
            queue('Queue: word and ladder length', [] if s._phase == 'end' else s.queue or [], show=lambda q: f'{q[0]} · {q[1]}'),
            chips('Words not reached yet', [w for w in s._args['wordList'] if w in remaining] if s._phase != 'end' else [])]
def try127(s):
    par = parents127(s._args); new = [w for w, p in par.items() if p == s.word]
    used = [w for w in s._args['wordList'] if w not in new and w not in s.remaining and sum(x != y for x, y in zip(w, s.word)) == 1]
    if s.word == s.beginWord: return f'Try all 26 letters in each of the 3 positions and keep only unused list words. That finds just {quoted(new)}.'
    if not new: return f'No spelling gives an unused word: {quoted(used)} {"were" if len(used) > 1 else "was"} taken earlier.'
    if len(new) > 1: return f'The spellings turn up two unused words, {quoted(new)}.'
    return f'Only {quoted(new)} is still unused' + (f'; {quoted(used)} {"were" if len(used) > 1 else "was"} taken earlier.' if used else '.')
def add127(s):
    old = s.word[s.index]
    if s.candidate == 'hot': return 'Letter 2 changed from "i" to "o". Removing "hot" from the unused words stops it being queued twice.'
    return f'"{old}" became "{s.char}" in position {s.index + 1}. Ladder: {ladder127(s._args, s.candidate)}.'
def gap127(s):
    if s._sub == 'add' and s._prev._sub == 'add': return f'Spellings between "{s._prev.candidate}" and "{s.candidate}" matched no unused word.'
    if s._sub == 'add': return f'Spellings of "{s.word}" tried before this one matched no unused word.'
    return f'All remaining spellings of "{s._prev.word}" are tried; none is an unused word.'
scene(127, 'fast', view=view127f, start='while queue',
      plan=['Take the word with the shortest ladder', 'Change one letter at a time and keep real words', 'Stop the first time the target comes out'],
      intro='Do not compare all pairs. For the current word, try replacing each position with each of the 26 letters, and check whether the result is an unused word in the set.',
      steps=[step('word,depth=queue.popleft()', plan=0, tone='move', where=lambda s: s.word != s.endWord, title=lambda s: f'Expand "{s.word}" at length {s.depth}', say=try127),
             step('queue.append((candidate', expand=lambda s: ['add'], plan=1, tone='info', title=lambda s: f'"{s.word}" → "{s.candidate}"', calc=lambda s: f'length {s.depth} + 1 = {s.depth + 1}',
                  say=add127),
             step('if word==endWord', plan=2, tone='good', where=lambda s: s._branch, title=lambda s: f'"{s.word}" is the target', say=lambda s: f'Words leave the queue in order of length, so {s.depth} is the shortest.')],
      gap=gap127,
      facts=lambda s: cards(s, 'beginWord endWord' if s._phase == 'start' else 'index char candidate remaining queue' if s._sub == 'add' else 'word depth remaining queue'),
      outro=lambda s: f'The shortest ladder has {s._result} words. Each word tried a fixed set of spellings, with no pairwise comparison.')
