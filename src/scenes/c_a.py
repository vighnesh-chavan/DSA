"""C. Trees & Graphs, Group A."""
from scene import *

names = lambda nodes: ', '.join(fmt(n) for n in nodes)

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
        out.add(n.id); todo += [n.left, n.right]
    return out
def view104b(s):
    cur = s.node if s._phase == 'step' else None
    done, wait = popped104(s) if s.stack is not None else set(), waiting104(s)
    return [tree('Tree · blue = waiting in the pile', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={**{i: 'done' for i in done}, **{i: 'info' for i in wait}, **({cur.id: 'active'} if cur else {})}),
            stack('Pile (last in, first out)', s.stack or [], show=lambda x: f'{fmt(x[0].val)} at depth {x[1]}', side=True)]
def deeper104(s): return s.best > (s._prev.best or 0)
scene(104, 'brute', view=view104b, start='while stack',
      plan=['Take a node off the pile and record its depth', 'Put its children on the pile, one level deeper'],
      intro='Walk the whole tree with an explicit pile. Each waiting node carries its own depth, so nothing else has to remember how far down it is.',
      steps=[step('best=max(best,depth)', plan=0, tone=lambda s: 'good' if deeper104(s) else 'info',
                  title=lambda s: f'Take node {fmt(s.node)}, at depth {s.depth}',
                  calc=lambda s: f'max({s._prev.best or 0}, {s.depth}) = {s.best}',
                  say=lambda s: (f'A new deepest level: {s.best}.' if deeper104(s) else f'Not deeper than {s.best}, so the record stays.') + (' It has no children, so this path ends here.' if s.node.left is None and s.node.right is None else '')),
             step('stack.append((node.left', plan=1, tone='move', where=lambda s: s.node.left is not None,
                  title=lambda s: f'Add left child {fmt(s.node.left)}', calc=lambda s: f'depth {s.depth} + 1 = {s.depth + 1}',
                  say=lambda s: 'It waits on the pile with its depth attached.' + (' The right child goes on top of it, so that side is visited first.' if s.node.right else '')),
             step('stack.append((node.right', plan=1, tone='move', where=lambda s: s.node.right is not None,
                  title=lambda s: f'Add right child {fmt(s.node.right)}', calc=lambda s: f'depth {s.depth} + 1 = {s.depth + 1}',
                  say=lambda s: 'The newest entry on the pile is taken next' + (', so the left child waits until this branch is finished.' if s.node.left else '.'))],
      facts=lambda s: [('deepest so far', s.best, 'good'), ('waiting', len(s.stack or []), 'info')] if s._phase != 'end' else [],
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
             step('return 1+max', plan=1, tone='good',
                  title=lambda s: f'Node {fmt(s._call.root)} reports {s._ret}',
                  calc=lambda s: f'1 + max({kid104(s._call.root.left)}, {kid104(s._call.root.right)}) = {s._ret}',
                  say=lambda s: 'A leaf has two empty sides, which count as 0, so it reports 1 (itself).' if s._call.root.left is None and s._call.root.right is None else
                      f'Left side {kid104(s._call.root.left)}, right side {kid104(s._call.root.right)}' + (' (an empty side counts 0)' if not (s._call.root.left and s._call.root.right) else '') + f'. Keep the deeper one and add this node.')],
      facts=lambda s: [('reported', s._ret, 'good')] if s._phase == 'step' and s._ret is not None else [],
      outro=lambda s: f'The root reports {s._result}. Depths were built from the leaves upward, so no depth tags or hand-made pile were needed.')

# ---------------------------------------------------------------- 543 Diameter of Binary Tree
example(543, {'root': [1, 2, None, 4, 5, 6, None, None, 7]}, 4)
def ht543(n): return 0 if n is None else 1 + max(ht543(n.left), ht543(n.right))
def thru543(n): return ht543(n.left) + ht543(n.right)
def best543(s): return max([thru543(c.node) for c in s._calls if c.name == 'diameter' and isinstance(c.node, Node)], default=0)
def view543b(s):
    cur = s._call.node if s._phase == 'step' and s._call else None
    sub = {n.id: f'height {ht543(n)}' for n in (cur.left, cur.right) if n is not None} if cur else {}
    seen = [c.node for c in s._calls if c.name == 'diameter' and c.done and isinstance(c.node, Node)]
    return [tree('Tree · blue = the two branches being measured', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub,
                 mark={**{n.id: 'done' for n in seen}, **{i: 'info' for i in sub}})]
def inner543(s): return s._ret
scene(543, 'brute', view=view543b, start='return diameter',
      plan=['Measure both branches and add them: the path bending here', 'Keep the best of this node and both subtrees'],
      intro='A longest path climbs up to one topmost node and comes down again. So try every node as that bend: add the heights of its two branches.',
      steps=[step('through=height', plan=0, tone='info',
                  title=lambda s: f'Bend at {fmt(s._call.node)}: {s.through} edge' + ('' if s.through == 1 else 's'),
                  calc=lambda s: f'{ht543(s._call.node.left)} + {ht543(s._call.node.right)} = {s.through}',
                  say=lambda s: 'A leaf has no branches, so no path bends here.' if s.through == 0 else 'Both branches were just walked all the way down to measure them. A branch of height h gives h edges from this node.'),
             step('return max(through', plan=1, tone=lambda s: 'good' if s._ret >= best543(s) else 'info', where=lambda s: s._call.node.left is not None or s._call.node.right is not None,
                  title=lambda s: f'Best inside the subtree of {fmt(s._call.node)}: {s._ret}',
                  calc=lambda s: f'max({s.through}, {max(c.ret for c in s._calls if c.parent == s._call.id and c.name == "diameter")}) = {s._ret}',
                  say=lambda s: 'Bending at this node is the longest option in this subtree.' if s.through == s._ret else 'The longer path lies lower down and does not use this node at all.')],
      facts=lambda s: [('best so far', best543(s), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'The longest path has {s._result} edges and never touches the root. Every node re-walked its whole subtree to get heights: that repeated work is what to remove.')

def view543f(s):
    cur = s._call.node if s._phase == 'step' and s._call else None
    back = {c.node.id: f'height {c.ret}' for c in s._calls if c.done and isinstance(c.node, Node)}
    if cur and s._ret is not None: back[cur.id] = f'height {s._ret}'
    return [tree('Tree · height = nodes on the longest way down', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 sub=back, mark={i: 'done' for i in back})]
up543 = lambda s: s.best > (s._prev.best or 0)
scene(543, 'fast', view=view543f, start='height(root)',
      plan=['Get both branch heights from the children', 'Check the path that bends here', 'Report this height to the parent'],
      intro='Walk the tree once, bottom up. A node needs its branch heights anyway to report its own height, and at that same moment it can check the path bending through it.',
      steps=[step('left=height(node.left)', before=True, plan=0, tone='info', where=lambda s: s._call.node.left is not None or s._call.node.right is not None,
                  title=lambda s: f'Node {fmt(s._call.node)} waits for its children',
                  say='Its height and its bend path both depend on the two branches, so those are solved first.'),
             step('best=max(best,left+right)', plan=1, tone=lambda s: 'good' if up543(s) else 'info',
                  title=lambda s: f'Path bending at {fmt(s._call.node)}: {s.left + s.right} edge' + ('' if s.left + s.right == 1 else 's'),
                  calc=lambda s: f'{s.left} + {s.right} = {s.left + s.right}',
                  say=lambda s: f'Longer than {s._prev.best or 0}, so the best becomes {s.best}.' if up543(s) else f'Not longer than {s.best}, so the best stays.'),
             step('return 1+max', plan=2, tone='move',
                  title=lambda s: f'Node {fmt(s._call.node)} reports height {s._ret}',
                  calc=lambda s: f'1 + max({s.left}, {s.right}) = {s._ret}',
                  say=lambda s: 'A parent can only continue down one side, so only the taller branch is passed up.' if s.left or s.right else 'A leaf counts just itself.')],
      facts=lambda s: [('best path', s.best, 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'The longest path has {s._result} edges. Each height was computed exactly once, and every bend was checked during that same walk.')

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
scene(103, 'brute', view=view103b, start='visit(root,0)',
      plan=['Walk the tree and file each value under its level', 'Afterwards, reverse every other level'],
      intro='Ignore the zigzag at first. Walk the tree in any order, drop each value into the list for its level, then fix the direction of the odd levels at the end.',
      steps=[step('levels[depth].append', plan=0, tone='info', title=lambda s: f'File {fmt(s._call.node)} under level {s._call.depth}',
                  say=lambda s: f'First value seen on level {s._call.depth}, so a new list is opened for it.' if len(s.levels[s._call.depth]) == 1 else
                      f'It goes after {names(s.levels[s._call.depth][:-1])}. Left children are walked first, so the level stays in left to right order.'),
             step('levels[depth].reverse', plan=1, tone='move', title=lambda s: f'Reverse level {s.depth}', calc=lambda s: f'{names(reversed(s.levels[s.depth]))} → {names(s.levels[s.depth])}',
                  say='Zigzag means every second level reads right to left. Flipping the finished list does that.')],
      facts=lambda s: [('levels found', len(s.levels or []), 'info')] if s._phase != 'end' else [],
      outro=lambda s: f'Every second level is now flipped. It works, but those levels were written one way and then rewritten.')

def taken103(s):
    if s.queue is None or s._phase == 'start': return set()
    waiting, out, todo = {n.id for n in s.queue}, set(), [s._init.root]
    while todo:
        n = todo.pop()
        if n is None or n.id in waiting: continue
        out.add(n.id); todo += [n.left, n.right]
    return out
def view103f(s):
    step_ = s._phase == 'step'
    q = list(s.queue or [])
    ans = s._result if s._phase == 'end' else (s.answer or [])
    building = step_ and bool(s.level) and not (ans and list(s.level) == list(ans[-1]))
    rows = [[i, names(r), dirs103[i % 2]] for i, r in enumerate(ans)]
    if building: rows.append([len(ans), names(s.level), dirs103[len(ans) % 2]])
    fresh = step_ and s.level is not None and not s.level
    if fresh: rows.append([len(ans), '…', dirs103[len(ans) % 2]])
    return [tree('Tree · blue = waiting in the queue', s._init.root, ptr=[('taken', s.node, 'active')] if building else [],
                 mark={**{i: 'done' for i in taken103(s)}, **{n.id: 'info' for n in q}, **({s.node.id: 'active'} if building else {})}),
            queue('Queue (front leaves first)', q, show=lambda n: fmt(n), side=True, mark={i: 'active' for i in range(len(q))} if fresh else {}),
            chips('Output per level (arrow = direction filled)', [f'{"→" if d == dirs103[0] else "←"}  {v}' for _, v, d in rows], mark={len(rows) - 1: 'active'} if step_ and rows else {})]
scene(103, 'fast', view=view103f, start='while queue',
      plan=['Freeze the queue length: that is one whole level', 'Take nodes left to right, add at back or front', 'Store the level and flip the direction'],
      intro='A queue visits the tree level by level. To zigzag, keep that same visiting order and change only where each value is written: at the back, or at the front.',
      steps=[step('level=deque', plan=0, tone='move', title=lambda s: f'Level {len(s.answer)}: {len(s.queue)} node' + ('s' if len(s.queue) > 1 else '') + ' waiting',
                  say=lambda s: f'Everything queued right now is one level. This one is written {dirs103[len(s.answer) % 2]}. Children that join later belong to the next level.'),
             step('if node.left', before=True, plan=1, tone='info', title=lambda s: f'Write {fmt(s.node)} at the ' + ('back' if s.forward else 'front'),
                  calc=lambda s: f'level so far: {names(s.level)}',
                  say=lambda s: ('Writing at the back keeps the visiting order.' if s.forward else 'Writing at the front reverses the order as it is built.') + (' Its children join the queue.' if s.node.left or s.node.right else ' It has no children to queue.')),
             step('forward=not forward', plan=2, tone='good', title=lambda s: f'Level {len(s.answer) - 1} is done, flip direction',
                  calc=lambda s: f'[{names(s.answer[-1])}]',
                  say=lambda s: 'The queue now holds exactly the next level, still in left to right order.' if s.queue else 'The queue is empty, so there are no more levels.')],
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
def parts105(s):
    l, r = left105(s), right105(s)
    if not l and not r: return 'Nothing is on either side of it, so it is a leaf.'
    a = f'{names(l)} form the left subtree' if len(l) > 1 else f'{fmt(l[0])} is the left subtree' if l else 'the left side is empty'
    b = f'{names(r)} the right one' if l else f'{names(r)} form the right subtree' if len(r) > 1 else f'{names(r)} is the right subtree'
    if not r: b = 'the right side is empty'
    return f'In inorder, {a}; {b}.'
scene(105, 'brute', view=view105b,
      plan=['The first preorder value is the root', 'Find it in inorder to split left from right', 'Build each side the same way'],
      intro='Preorder lists a root before its subtrees. Inorder lists the left subtree, then the root, then the right subtree. Together they pin down the tree.',
      steps=[step('value=preorder[0]', plan=0, tone='info', title=lambda s: f'{fmt(s._call.preorder[0])} is the root of this piece',
                  say=lambda s: 'The very first preorder value is the root of the whole tree.' if s._call.parent is None else 'This slice of preorder starts with the root of the subtree being built.'),
             step('root=TreeNode', plan=1, tone='move', title=lambda s: f'Split inorder at {fmt(s._call.preorder[0])}',
                  calc=lambda s: f'left [{names(left105(s))}] · right [{names(right105(s))}]', say=lambda s: parts105(s)),
             step('root.right=buildTree', plan=2, tone='good', where=lambda s: len(s._call.preorder) > 1,
                  title=lambda s: f'Subtree of {fmt(s._call.preorder[0])} is complete', say=lambda s: 'Both sides have been built and hung under it, so this piece can be handed to its parent.')],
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
    return [array('Preorder · "next" is the next root to use', pre, small=True, ptr=[('root', root, 'active'), ('next', cursor if step_ or s._phase == 'start' else None, 'alt')], ends=True, mark=span(0, cursor - 1, 'done') if cursor else {}),
            array('Inorder · a map already knows each position', ino, small=True, window=(lo, hi), mark={**(span(lo, m - 1, 'alt') if m is not None else {}), **(span(m + 1, hi, 'pink') if m is not None else {}), **({m: 'active'} if m is not None else {})}),
            tree105(s, items105f(s) if s.cursor else [])]
scene(105, 'fast', view=view105f, start='return build(0',
      plan=['Take the next preorder value as the root', 'Look up its inorder position in the map', 'Build the left range, then the right range'],
      intro='Do not copy lists or search them. Remember where every value sits in inorder, read preorder with a single cursor, and describe each subtree by a range of inorder positions.',
      steps=[step('cursor+=1', plan=0, tone='info', title=lambda s: f'Next root: {fmt(s.value)}',
                  calc=lambda s: f'inorder range {s.left} to {s.right}', say=lambda s: 'The cursor hands out roots in preorder. It only ever moves forward, shared by all calls.'),
             step('root=TreeNode', plan=1, tone='move', title=lambda s: f'{fmt(s.value)} sits at inorder position {s.split}',
                  calc=lambda s: f'left range {s.left}–{s.split - 1}, right range {s.split + 1}–{s.right}' if s.left < s.split < s.right else
                      f'left range {s.left}–{s.split - 1}, right side empty' if s.left < s.split else f'left side empty, right range {s.split + 1}–{s.right}' if s.split < s.right else 'both sides empty',
                  say=lambda s: 'One map lookup splits the range: no searching and no copying.' if s.left < s.right else 'A range of one value has nothing on either side, so this is a leaf.'),
             step('root.right=build', plan=2, tone='good', where=lambda s: s.left < s.right,
                  title=lambda s: f'Range {s.left}–{s.right} is complete', say=lambda s: f'Node {fmt(s.root)} now has everything from its range hanging below it.')],
      outro=lambda s: 'The tree is rebuilt. Each value was used once and found by lookup, so the work grows in line with the number of nodes.')

# ---------------------------------------------------------------- 199 Binary Tree Right Side View
example(199, {'root': [1, 2, 3, None, 5, None, 4, 6]}, [1, 3, 4, 6])
def view199b(s):
    step_ = s._phase == 'step'
    q = list(s.queue or [])
    ans = s._result if s._phase == 'end' else (s.answer or [])
    building = step_ and bool(s.level) and not (ans and s.level[-1] == ans[-1])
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
scene(199, 'brute', view=view199b, start='while queue',
      plan=['Take one whole level from the queue, left to right', 'The last node of the level is the visible one'],
      intro='Standing on the right, only one node per level can be seen: the rightmost one. So list every level in full and keep its last value.',
      steps=[step('if node.left', before=True, plan=0, tone='info', title=lambda s: f'Take {fmt(s.node)} from the queue',
                  say=lambda s: ('Add it to this level. Its children join the queue for the next level.' if s.node.left or s.node.right else 'Add it to this level. It has no children to queue.')),
             step('answer.append', plan=1, tone='good', title=lambda s: f'{fmt(s.answer[-1])} is visible on level {len(s.answer) - 1}',
                  calc=lambda s: f'last of [{names(s.level)}] is {fmt(s.answer[-1])}',
                  say=lambda s: 'It is the only node on this level.' if len(s.level) == 1 else 'The nodes before it on this level are hidden behind it.')],
      facts=lambda s: [('visible so far', '[' + names(s.answer or []) + ']', 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'From the right you see {fmt(s._result)}. Note that {s._result[-1]} comes from the left branch. Every level was copied into a list just to use its last item.')

def view199f(s):
    step_ = s._phase == 'step'
    cur = s._call.node if step_ else None
    ans = s._result if s._phase == 'end' else (s.answer or [])
    seen = [c.node for c in s._calls if isinstance(c.args.get('node'), Node)] if s._phase != 'start' else []
    return [tree('Tree · green = visible, faded = hidden', s._init.root, ptr=[('here', cur, 'active')] if cur else [],
                 mark={n.id: 'good' if n.val in ans else 'active' if n == cur else 'dim' for n in seen}),
            chips('First node reached, per level', [f'level {i}:  {v}' for i, v in enumerate(ans)], mark={s._call.depth: 'active'} if step_ and s._call.depth < len(ans) else {})]
scene(199, 'fast', view=view199f, start='visit(root,0)',
      plan=['Always explore the right child before the left', 'First node reached on a level is visible', 'A later node on that level is hidden'],
      intro='If the walk goes right first, then the first node it meets on any level is the rightmost one. No level lists are needed, only the count of levels already seen.',
      steps=[step('answer.append', plan=1, tone='good', title=lambda s: f'{fmt(s._call.node)} is first on level {s._call.depth}',
                  calc=lambda s: f'level {s._call.depth} has no visible node yet',
                  say=lambda s: 'No node on this level has been reached yet, and right goes first, so nothing can be further right.'),
             step('if depth==len(answer)', plan=2, tone='info', where=lambda s: not s._branch and s._call.node is not None,
                  title=lambda s: f'{fmt(s._call.node)} is hidden', calc=lambda s: f'level {s._call.depth} already shows {fmt(s.answer[s._call.depth])}',
                  say=lambda s: f'{fmt(s.answer[s._call.depth])} was reached first and is further right. Still explore below: deeper levels may be new.'),
             step('visit(node.left', before=True, plan=0, tone='move', where=lambda s: s._call.node.left is not None and s._call.node.right is not None,
                  title=lambda s: f'Right side of {fmt(s._call.node)} done, now left', say='The left side can only contribute on levels the right side never reached.')],
      facts=lambda s: [('levels seen', len(s.answer or []), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'Visible nodes: {fmt(s._result)}. One walk, keeping only the answer itself and the current path.')

# ---------------------------------------------------------------- 230 Kth Smallest Element in a BST
example(230, {'root': [5, 3, 7, 2, 4, 6, 8, 1], 'k': 4}, 4)
def all230(root):
    return [] if root is None else all230(root.left) + [root] + all230(root.right)
def view230b(s):
    vals = list(s.values or [])
    cur = s.node if s._phase == 'step' and s._sub is None and s.stack is not None and vals and s.node is not None and s.node.val == vals[-1] else None
    done = {n.id: 'done' for n in all230(s._init.root) if n.val in vals}
    if s._phase == 'end': done = {n.id: 'good' for n in all230(s._init.root) if n.val == s._result}
    i = s._sub
    ptr = [(f'#{i + 1}', i, 'good' if i == s.k - 1 else 'active')] if i is not None else [('new', len(vals) - 1, 'active')] if cur else [(f'rank {s.k}', s.k - 1, 'good')] if s._phase == 'end' else []
    shown = sorted(vals) if s._phase == 'end' else vals
    return [tree('Search tree · green = value collected', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark={**done, **({cur.id: 'active'} if cur else {})}),
            array('Collected values', shown, ptr=ptr, small=True, mark={**({j: 'dim' for j in range(i)} if i else {}), **({i: 'good' if i == s.k - 1 else 'active'} if i is not None else {s.k - 1: 'good'} if s._phase == 'end' else {})}, index=False),
            chips('Still to visit', [fmt(x) for x in s.stack or [] if x is not None], side=True)]
scene(230, 'brute', view=view230b, start='while stack',
      plan=['Collect every value in the tree', 'Sort them', 'Count k places from the front'],
      intro=lambda s: f'We want the value ranked {s.k} from the smallest. The blunt way ignores that this is a search tree: gather everything, then sort.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Collect {fmt(s.node)}', say=lambda s: 'The order of collection does not matter here, because sorting comes later.' if len(s.values) == 1 else
                      (f'A leaf: nothing new joins the to-visit list. {len(s.values)} values collected.' if s.node.left is None and s.node.right is None else f'Its children join the to-visit list. {len(s.values)} values collected.')),
             step('values.sort', plan=1, tone='move', title='Sort all the values', say=lambda s: f'All {len(s.values)} values are now in order, including the many larger ones that can never matter.'),
             step('return values[k-1]', before=True, plan=2, expand=lambda s: range(s.k), tone=lambda s: 'good' if s._sub == s.k - 1 else 'move',
                  title=lambda s: f'Count {s._sub + 1}: {s.values[s._sub]}', say=lambda s: f'This is place {s.k}, so it is the answer.' if s._sub == s.k - 1 else 'Smaller than the answer, keep counting.')],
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
scene(230, 'fast', view=view230f, start='while stack or node',
      plan=['Go left as far as possible, remembering each node', 'Take the latest one: it is the next smallest', 'Then move into its right subtree'],
      intro=lambda s: f'In a search tree, everything on the left is smaller and everything on the right is larger. Walking left, node, right yields values in sorted order, so stop after {s.k}.',
      steps=[step('stack.append(node)', plan=0, tone='info', title=lambda s: f'Pass {fmt(s.node)}, keep it for later', say=lambda s: f'Anything smaller than {fmt(s.node)} lies to its left, so that side must be finished first.' if s.node.left else f'Nothing lies to the left of {fmt(s.node)}, so the leftward walk ends here.'),
             step('remaining-=1', plan=1, tone=lambda s: 'good' if s.remaining == 0 else 'move', title=lambda s: f'Take {fmt(s.node)}: number {s.k - s.remaining}',
                  calc=lambda s: f'{s.k - s.remaining} of {s.k}', say=lambda s: f'This is the value in place {s.k}. Stop here: nothing else needs visiting.' if s.remaining == 0 else 'Nothing smaller is left unvisited, so it is the next in sorted order.'),
             step('node=node.right', plan=2, tone='move', title=lambda s: f'Go right to {fmt(s.node)}' if s.node else 'Nothing on the right',
                  say=lambda s: f'Values here are just above the one taken. Start again by going left from {fmt(s.node)}.' if s.node else 'The next smallest is therefore the node waiting on top of the stack.')],
      facts=lambda s: [('still needed', s.remaining, 'alt')] if s._phase != 'end' else [],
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
    return [tree(f'Tree · purple = {fmt(s.p)} and {fmt(s.q)}, blue = current path', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=mark),
            chips(f'Path from the root to {fmt(s.p)}', [fmt(n) for n in first], mark=hl, side=True),
            chips(f'Path from the root to {fmt(s.q)}', [fmt(n) for n in second], mark=hl, side=True)]
scene(236, 'brute', view=view236b, start='find(root,p,first)',
      plan=['Search for each target, keeping the path walked', 'Dead end: step back and drop the node', 'Compare the paths from the root down'],
      intro=lambda s: f'The lowest common ancestor is the deepest node lying on both routes from the root: to {fmt(s.p)} and to {fmt(s.q)}. So find both routes, then compare them.',
      steps=[step('path.append', plan=0, tone=lambda s: 'good' if s._call.node == s._call.target else 'info',
                  title=lambda s: f'Reached {fmt(s._call.target)}' if s._call.node == s._call.target else f'Try {fmt(s._call.node)} on the way to {fmt(s._call.target)}',
                  say=lambda s: 'The path on screen is now a complete route from the root.' if s._call.node == s._call.target else 'It joins the path for now. It stays only if the target is somewhere below it.'),
             step('path.pop', plan=1, tone='bad', title=lambda s: f'Drop {fmt(s._call.node)}: dead end', say=lambda s: f'Neither side below {fmt(s._call.node)} contains {fmt(s._call.target)}, so it is not on the route.'),
             step('answer=a', plan=2, tone='good', title=lambda s: f'Both routes pass through {fmt(s.a)}', say='A shared node is an ancestor of both. Keep going in case they share a deeper one.'),
             step('if a is not b', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Routes split: {fmt(s.a)} and {fmt(s.b)}', say=lambda s: f'From here the routes go different ways, so the last shared node, {fmt(s.answer)}, is the answer.')],
      outro=lambda s: f'The lowest common ancestor is {s._result}. It took two separate searches and two stored paths.')

def view236f(s):
    step_ = s._phase == 'step'
    cur = s._call.root if step_ else None
    sub = {c.root.id: (f'↑{fmt(c.ret)}' if c.ret is not None else '↑–') for c in s._calls if c.done and isinstance(c.args.get('root'), Node)} if s._phase != 'start' else {}
    if cur: sub[cur.id] = f'↑{fmt(s._ret)}' if s._ret is not None else '↑–'
    mark = {**{i: 'done' for i in sub}, **ends236(s), **({cur.id: 'active'} if cur else {})}
    if s._phase == 'end': mark = {**ends236(s), **ans236(s)}
    return [tree('Tree · ↑ = what a node reported to its parent (– means nothing)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub, mark=mark)]
def is_end236(s): return s._call.root in (s.p, s.q)
def got236(s): return s._ret
scene(236, 'fast', view=view236f, start='if not root',
      plan=['Reached p or q: report it upward', 'Hits from both sides: this node is the ancestor', 'Otherwise pass up the single hit, if any'],
      intro=lambda s: f'Ask every subtree one question: did you find {fmt(s.p)} or {fmt(s.q)}? The node where the two answers first meet is the lowest common ancestor.',
      steps=[step('return root', plan=lambda s: 0 if is_end236(s) else 1, tone='good', where=lambda s: s._call.root is not None,
                  title=lambda s: f'Found {fmt(s._call.root)}: report it' if is_end236(s) else f'Both sides hit: {fmt(s._call.root)} is the answer',
                  say=lambda s: 'This is one of the two targets. Nothing below needs searching: if the other target is down there, this node is the ancestor anyway.' if is_end236(s) else
                      'One target came up from the left and the other from the right. No deeper node can contain both.'),
             step('return left or right', plan=2, tone=lambda s: 'move' if s._ret is not None else 'info',
                  title=lambda s: f'{fmt(s._call.root)} passes up {fmt(s._ret)}' if s._ret is not None else f'{fmt(s._call.root)} has nothing to report',
                  say=lambda s: 'Only one side found something, so that result travels up unchanged.' if s._ret is not None else 'Neither side contains a target.')],
      facts=lambda s: [('looking for', f'{fmt(s.p)} and {fmt(s.q)}', 'alt')] if s._phase != 'end' else [],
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
    return safe_graph(label, vals, edges, pos=POS133, height=170, **kw)
def both133(s, copies, cur_o=None, done=(), edge=None):
    o = orig133(s); vals = sorted(o)
    und = sorted({tuple(sorted((a, n.val))) for a, x in o.items() for n in x.neighbors})
    have = sorted(c.val for c in copies)
    made = [(c.val, n.val) for c in copies for n in c.neighbors]
    return [graph133('Original graph', vals, und, mark={**{v: 'done' for v in done}, **({cur_o: 'active'} if cur_o else {})}),
            graph133('Copy being built', have, made, directed=True, names={v: f'{v}′' for v in have}, mark={cur_o: 'active'} if cur_o in have else {}, edge_mark={edge: 'good'} if edge else {})]
def view133b(s):
    step_ = s._phase == 'step'
    cur = None; edge = None
    if step_:
        if s.neighbor is not None and s.index is not None:
            cur = s.original.val; edge = (s.original.val, s.neighbor.val)
        elif s.copies is None: cur = s.current.val
    return both133(s, list(s.copies or []), cur, [n.val for n in s.originals or []], edge)
scene(133, 'brute', view=view133b,
      plan=['Collect every node of the original', 'Make one blank copy of each', 'Recreate every connection between the copies'],
      intro='A copy needs new nodes wired exactly like the originals. The plain approach works in separate passes: find all nodes, create them, then wire them.',
      steps=[step('originals.append', plan=0, tone='info', title=lambda s: f'Found node {fmt(s.current)}', say='Add it to the list of originals. Its neighbors still need to be looked at.'),
             step('copies=', plan=1, tone='move', title=lambda s: f'Create {len(s.copies)} blank copies', say='Each copy has the right value but no connections yet.'),
             step('copies[index].neighbors.append', plan=2, tone='good', title=lambda s: f'Connect {fmt(s.original)}′ → {fmt(s.neighbor)}′',
                  calc=lambda s: f'original {fmt(s.original)} lists {fmt(s.neighbor)}', say=lambda s: f'Search the list to find which copy stands for {fmt(s.neighbor)}, then link to it.')],
      facts=lambda s: [('nodes found', len(s.originals or []), 'info')] if s._phase != 'end' else [],
      outro=lambda s: 'The copy matches the original. Finding the matching copy meant scanning the list every time, which grows expensive on big graphs.')

def view133f(s):
    step_ = s._phase == 'step'
    clones = dict(s.clones or {})
    cur = s.current.val if step_ else None
    edge = (s.current.val, s.neighbor.val) if step_ and s.neighbor is not None and s.copy is not None and s.copy.val == s.current.val and s.copy.neighbors and s.copy.neighbors[-1].val == s.neighbor.val else None
    return both133(s, list(clones.values()), cur, [n.val for n in clones], edge) + [mapping('original → copy', {k.val: f'{v.val}′' for k, v in clones.items()}, mark={cur: 'active'} if cur in {k.val for k in clones} else {})]
scene(133, 'fast', view=view133f,
      plan=['First visit: create the copy and record it', 'Seen before: hand back the recorded copy', 'Link the copy to each neighbor copy'],
      intro='Graphs have loops, so copying neighbors blindly never ends. Keep a map from each original to its copy: it stops repeats and finds the right copy instantly.',
      steps=[step('clones[current]=copy', plan=0, tone='info', title=lambda s: f'Create {fmt(s.current)}′ and record it',
                  say='It goes into the map before its neighbors are explored, so a path that loops back finds it.'),
             step('return clones[current]', plan=1, tone='move', title=lambda s: f'{fmt(s.current)} was seen: reuse {fmt(s.current)}′',
                  say='No new node and no further walking. This is what stops the loop.'),
             step('copy.neighbors.append', plan=2, tone='good', title=lambda s: f'Link {fmt(s.current)}′ → {fmt(s.neighbor)}′',
                  say=lambda s: f'The call for neighbor {fmt(s.neighbor)} returned its copy. Add it to the list of {fmt(s.current)}′.')],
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
    full = s._phase == 'step' and same and s._prev.islands == s.islands
    mark = {**{p: 'done' for p in land - left}, **{p: 'good' if full else 'info' for p in comp}}
    if s._phase == 'step' and s.cell is not None and s.cell in comp and not same and len(comp) > 1: mark[s.cell] = 'active'
    return [grid('Map (1 = land) · blue = island being grown, green = counted', g, mark=mark)]
def size200(s): return len(s.component)
scene(200, 'brute', view=view200b, start='while land',
      plan=['Pick any uncounted land: a new island', 'Scan all remaining land for cells that touch it', 'A scan that adds nothing ends the island'],
      intro='An island is a group of land cells joined side by side. Start from any land cell and keep scanning the leftover land for neighbors of the group.',
      steps=[step('islands+=1', plan=0, tone='move', title=lambda s: f'Island {s.islands} starts', say='Any leftover land cell will do as a seed. The counter goes up for it.'),
             step('land.remove(cell)', plan=1, tone='info', title=lambda s: f'Row {s.cell[0]}, column {s.cell[1]} joins', calc=lambda s: f'island size {size200(s)}',
                  say='It shares a side with a cell already in the group, so it belongs to the same island.'),
             step('while changed', plan=2, tone='good', where=lambda s: not s._branch, title=lambda s: f'Island {s.islands} is complete', calc=lambda s: f'size {size200(s)}',
                  say='A full scan of the leftover land found no further neighbor.')],
      facts=lambda s: [('islands', s.islands, 'good'), ('unclaimed land', len(s.land) if s.land is not None else None, 'info')] if s._phase != 'end' else [],
      outro=lambda s: f'There are {s._result} islands. Each growth round re-tested every leftover cell against the whole group.')

def view200f(s):
    g = s._init.grid; step_ = s._phase == 'step'
    seen = set(s.visited or ())
    if s._phase == 'end': seen = land200(g)
    now = whole200(g, (s.row, s.col)) if step_ and s.row is not None else set()
    wait = set(s.stack or []) if step_ else set()
    mark = {**{p: 'done' for p in seen}, **{p: 'info' for p in seen & now}, **{p: 'alt' for p in wait & now}}
    skip = step_ and s._branch is True
    at = (s.r, s.c) if step_ and s.r is not None and (s.r, s.c) in now and not skip else None
    if at: mark[at] = 'active'
    return [grid('Map (1 = land) · purple = waiting, green = already counted', g, mark=mark, ptr=[('scan', (s.row, s.col), 'active')] if step_ else []),
            stack('Cells to expand', s.stack or [], show=lambda p: f'row {p[0]}, col {p[1]}')]
scene(200, 'fast', view=view200f, start='for row',
      plan=['Unvisited land found by the scan: count a new island', 'Flood outward, marking every connected cell', 'Visited land is skipped by the scan'],
      intro='Scan the map once. The first time an island is touched, count it and immediately mark all of it, so it can never be counted again.',
      steps=[step('islands+=1', plan=0, tone='good', title=lambda s: f'New island number {s.islands}', calc=lambda s: f'found at row {s.row}, column {s.col}',
                  say='This land was never reached by an earlier flood, so it must belong to a new island.'),
             step('r,c=stack.pop()', plan=1, tone='move', title=lambda s: f'Look around row {s.r}, column {s.c}', say='Check the cell above, below, left and right.'),
             step('stack.append((nr,nc))', plan=1, tone='info', title=lambda s: f'Mark row {s.nr}, column {s.nc}', say='Unvisited land next door: it is part of this island. Mark it now so it is queued only once.'),
             step('if grid[row][col]!="1"', plan=2, tone='info', where=lambda s: s._branch and (s.row, s.col) in s.visited,
                  title=lambda s: f'Skip row {s.row}, column {s.col}', say='This land was already marked by a flood, so it is not a new island.')],
      facts=lambda s: [('islands', s.islands, 'good')] if s._phase != 'end' else [],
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
scene(207, 'brute', view=view207b, start='while len(completed)',
      plan=['Sweep all courses, finishing any that is unblocked', 'Sweep again while the last one made progress', 'A sweep with no progress means a cycle'],
      intro='A course can be taken once all its prerequisites are done. Keep sweeping through the courses, taking whatever is possible.',
      steps=[step('completed.add', plan=0, tone='good', title=lambda s: f'Finish course {s.course}', say='Everything it needs is already done, so take it now.'),
             step('if course not in completed', plan=0, tone='bad', where=lambda s: not s._branch and s.course not in s.completed,
                  title=lambda s: f'Course {s.course} is blocked', say=lambda s: f'Still waiting for: {", ".join(map(str, sorted(set(s.requirements[s.course]) - set(s.completed))))}. Look at it again in a later sweep.'),
             step('if len(completed)==before', expand=lambda s: ['end'], plan=lambda s: 2 if passend207(s) else 1, tone=lambda s: 'bad' if passend207(s) else 'move',
                  title=lambda s: 'A whole sweep changed nothing' if passend207(s) else f'Sweep done: {len(s.completed) - s.before} courses finished',
                  say=lambda s: 'The remaining courses all wait on one another, so none of them can ever start.' if passend207(s) else 'Progress was made, which may have unblocked others. Sweep again.')],
      facts=lambda s: [('finished', len(s.completed or ()), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'Only {sum(1 for _ in (s.completed or ()))} of {s._args["numCourses"]} courses can be finished, so the answer is False. Every sweep rechecked courses that had not changed.')

def view207f(s):
    done = list(s.completed or [])
    step_ = s._phase == 'step'
    cur = s.course if step_ and done else None
    dep = s.dependent if step_ and cur is not None and s.dependent is not None and s.graph and s.dependent in s.graph[cur] else None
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
scene(207, 'fast', view=view207f, start='queue=deque',
      plan=['Count prerequisites; courses with none are ready', 'Take a ready course', 'Lower the count of each course it unlocks', 'Courses that never become ready sit in a cycle'],
      intro='Sweeping repeatedly is wasteful: a course only changes status when one of its own prerequisites finishes. So count what each course still waits for.',
      steps=[step('completed=[]', plan=0, tone='info', title='Start with the courses that wait for nothing', say=lambda s: f'Course {", ".join(map(str, s.queue))} has a count of 0, so it can be taken immediately.'),
             step('completed.append', plan=1, tone='good', title=lambda s: f'Take course {s.course}', say='Its prerequisites are all done. Now tell the courses that depend on it.'),
             step('indegree[dependent]-=1', plan=2, tone=lambda s: 'good' if s.indegree[s.dependent] == 0 else 'move',
                  title=lambda s: f'Course {s.dependent} waits for one less', calc=lambda s: f'{s.indegree[s.dependent] + 1} − 1 = {s.indegree[s.dependent]}',
                  say=lambda s: 'Nothing left to wait for, so it joins the ready queue.' if s.indegree[s.dependent] == 0 else f'It still needs {s.indegree[s.dependent]} more, so it stays blocked.'),
             step('return len(completed)', before=True, plan=3, tone='bad', where=lambda s: len(s.completed) < s.numCourses, expand=lambda s: ['stuck'],
                  title='The ready queue is empty too soon', calc=lambda s: f'{len(s.completed)} of {s.numCourses} taken',
                  say='The red courses each wait on another red course. That circle can never be broken.')],
      facts=lambda s: [('finished', len(s.completed or []), 'good')] if s._phase != 'end' else [],
      outro=lambda s: 'The answer is False: the courses form a cycle. Each course and each arrow was handled at most once.')

# ---------------------------------------------------------------- 684 Redundant Connection
example(684, {'edges': [[1, 2], [3, 4], [2, 4], [5, 6], [1, 3], [4, 5]]}, [1, 3])
POS684 = {1: (0, 0), 2: (.34, 0), 3: (0, 1), 4: (.34, 1), 5: (.66, .5), 6: (1, .5)}
def graph684(label, edges, **kw):
    return safe_graph(label, range(1, 7), edges, pos=POS684, height=150, **kw)
def edge684(e): return f'{e[0]}–{e[1]}'
def list684(s, i, bad=False, side=False):
    edges = s._args['edges']
    mark = {**{j: 'done' for j in range(i or 0)}, **({i: 'bad' if bad else 'active'} if i is not None else {})}
    return chips('Edges in the order given', [edge684(e) for e in edges], mark=mark, side=side)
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
scene(684, 'brute', view=view684b, start='for a,b',
      plan=['Before adding an edge, search for a path between its ends', 'A path already exists: this edge closes a loop', 'No path: keep the edge'],
      intro='A tree has no loops. Add the edges one by one, and before each, ask whether its two ends are already connected. The first edge that answers yes is the extra one.',
      steps=[step('seen=set()', plan=0, tone='move', title=lambda s: f'Test edge {s.a}–{s.b}', say=lambda s: f'Search from {s.a} through the kept edges, looking for {s.b}.'),
             step('seen.add', plan=0, tone='info', title=lambda s: f'Search reaches {s.node}', say=lambda s: f'It is not {s.b}, so continue through its kept edges.'),
             step('if node==b', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'Found {s.b}: edge {s.a}–{s.b} is extra',
                  say=lambda s: f'{s.a} could already reach {s.b}, so adding this edge would make a loop.'),
             step('graph[b].append(a)', plan=2, tone='good', title=lambda s: f'No path: keep {s.a}–{s.b}', say=lambda s: f'The search ran out without finding {s.b}, so this edge joins two separate pieces.')],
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
scene(684, 'fast', view=view684f, start='for a,b',
      plan=['Find the leader of each end', 'Same leader: already connected, so extra', 'Different leaders: merge the two groups'],
      intro='Searching again for every edge is wasteful. Only one fact matters: are both ends in the same group? Keep one leader per group and compare leaders.',
      steps=[step('root_a,root_b=find(a),find(b)', plan=0, tone='info', title=lambda s: f'Edge {s.a}–{s.b}: find both leaders',
                  calc=lambda s: f'leader of {s.a} is {s.root_a}, leader of {s.b} is {s.root_b}', say='Follow the upward links from each end until a node that leads itself.'),
             step('if root_a==root_b', plan=1, tone='bad', where=lambda s: s._branch, title=lambda s: f'Same leader {s.root_a}: {s.a}–{s.b} is extra',
                  say=lambda s: f'{s.a} and {s.b} are already in one group, so this edge only closes a loop.'),
             step('size[root_a]+=size[root_b]', plan=2, tone='good', title=lambda s: f'Merge: {s.root_b} now follows {s.root_a}',
                  calc=lambda s: f'group size {s.size[s.root_a]}', say='The smaller group hangs under the larger leader, which keeps the upward chains short.')],
      outro=lambda s: f'Edge {s._result[0]}–{s._result[1]} is redundant. No search of the graph was ever needed, only short walks up to a leader.')

# ---------------------------------------------------------------- 743 Network Delay Time
example(743, {'times': [[2, 4, 1], [3, 2, 1], [1, 2, 4], [3, 4, 5], [1, 3, 1]], 'n': 4, 'k': 1}, 3)
POS743 = {1: (0, .5), 2: (.5, 1), 3: (.5, 0), 4: (1, .5)}
def graph743(s, label, mark=None, edge=None, token='active'):
    d = s.distance
    sub = {v: f'time {fmt(d[v])}' if d else 'time ∞' for v in range(1, 5)}
    return graph(label, range(1, 5), [tuple(e) for e in s._args['times']], directed=True, pos=POS743, height=220, mark=mark, sub=sub, edge_mark={edge: token} if edge else {})
def view743b(s):
    e = (s.source, s.target) if s._phase == 'step' and s._sub is None else None
    good = e and s.distance[s.target] == s.candidate and s._branch is not False
    return [graph743(s, 'Signal starts at node 1 · best known arrival times', mark={s.source: 'info', s.target: 'good' if good else 'bad'} if e else {}, edge=e, token='good' if good else 'bad')]
def calc743(s): return f'{fmt(s.distance[s.source])} + {s.weight} = {fmt(s.candidate)}'
scene(743, 'brute', view=view743b, start='for _ in range',
      plan=['Try every link: can it make an arrival earlier?', 'If so, record the earlier time', 'Repeat for at most one round fewer than the node count'],
      intro=lambda s: 'The signal reaches a node by its fastest route. Simple idea: go through every link again and again, shortening arrival times whenever a link allows it.',
      steps=[step('distance[target]=candidate', plan=1, tone='good', title=lambda s: f'Node {s.target} can be reached at {s.candidate}', calc=calc743,
                  say=lambda s: f'Going through node {s.source} is the fastest route to {s.target} seen so far.'),
             step('if candidate<distance[target]', plan=0, tone='bad', where=lambda s: not s._branch and s.candidate != float('inf'),
                  title=lambda s: f'Link {s.source} → {s.target} does not help', calc=calc743, say=lambda s: f'Node {s.target} is already reached at {s.distance[s.target]} or sooner.'),
             step('if not changed', expand=lambda s: ['end'], plan=2, tone='move', title=lambda s: 'Last round finished' if s._ == s.n - 2 else 'Round finished',
                  say=lambda s: 'A fastest route between 4 nodes uses at most 3 links, so after 3 rounds the times are final.' if s._ == s.n - 2 else 'Some time improved, so later links may improve too. Go around again.' if s.changed else 'Nothing improved, so the times are final.')],
      outro=lambda s: f'The last node is reached at time {s._result}. Every round rechecked every link, including ones whose start had not changed.')

def entries743(s): return sorted(s.heap or [])
def view743f(s):
    step_ = s._phase == 'step'
    d = s.distance or []
    waiting = {(c, v) for c, v in s.heap or []}
    done = {v: 'done' for v in range(1, 5) if d and d[v] != float('inf') and (d[v], v) not in waiting}
    mark = dict(done)
    if step_ and s.node is not None: mark[s.node] = 'active'
    if step_ and s._prev is not None and s._prev.node == s.node and s._prev.cost == s.cost and s.cost != d[s.node]: mark[s.node] = 'bad'
    edge = (s.node, s.neighbor) if step_ and s.neighbor is not None and s.candidate == s.cost + s.weight and s._sub == 'push' else None
    if edge: mark[s.neighbor] = 'alt'
    return [graph743(s, 'Signal starts at node 1 · green = time is final', mark=mark, edge=edge, token='good'),
            chips('Priority queue, earliest first', [f'node {v} at {c}' for c, v in entries743(s)] if s._phase != 'end' else [], mark={0: 'info'} if s.heap else {})]
scene(743, 'fast', view=view743f, start='heap=[(0,k)]',
      plan=['Take the earliest waiting arrival: it is final', 'Offer each neighbor a time through this node', 'Ignore outdated queue entries'],
      intro='Always expand the node that the signal reaches next. Nothing can arrive there sooner later on, so each node only needs to be expanded once.',
      steps=[step('cost,node=heapq.heappop', plan=lambda s: 0 if s.cost == s.distance[s.node] else 2, tone='move', title=lambda s: f'Take node {s.node} at time {s.cost}',
                  say=lambda s: 'It is the earliest entry waiting.' if s.cost == s.distance[s.node] else f'But node {s.node} already has the better time {s.distance[s.node]}.'),
             step('if cost!=distance[node]', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Outdated entry for node {s.node}',
                  say=lambda s: f'A faster route to {s.node} was found after this one was queued. Skip it.'),
             step('heapq.heappush', expand=lambda s: ['push'], plan=1, tone='good', title=lambda s: f'Node {s.neighbor} now reachable at {s.candidate}', calc=lambda s: f'{s.cost} + {s.weight} = {s.candidate}',
                  say=lambda s: f'Better than before, so record it and queue node {s.neighbor}.')],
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
scene(787, 'brute', view=view787b, start='visit(src,k+1,0)',
      plan=['Follow a flight and add its price', 'Arrived: keep the cheapest total', 'No flights left, or already too dear: turn back'],
      intro=lambda s: f'At most {s.k} stop means at most {s.k + 1} flights. Try every route within that limit and remember the cheapest one that lands at {s.dst}.',
      steps=[step('visit(neighbor', before=True, expand=lambda s: ['fly'], plan=0, tone='move', title=lambda s: f'Fly {s.node} → {s.neighbor}', calc=lambda s: f'{s.cost} + {s.price} = {s.cost + s.price}',
                  say=lambda s: f'{s.remaining} flight{"s" if s.remaining != 1 else ""} still allowed before taking this one.'),
             step('best=min(best,cost)', plan=1, tone='good', title=lambda s: f'Arrived at {s.dst} for {s.cost}', say=lambda s: f'The cheapest complete route so far costs {s.best}.'),
             step('if remaining==0', plan=2, tone='bad', where=lambda s: s._branch, title=lambda s: f'Turn back at {s.node}',
                  say=lambda s: 'No flights are left and this is not the destination.' if s.remaining == 0 else f'Cost {s.cost} is already no better than {s.best}.')],
      facts=lambda s: [('cheapest', s.best, 'good'), ('flights left', s.remaining, 'alt')] if s._phase == 'step' else [],
      outro=lambda s: f'The cheapest allowed trip costs {s._result}. The route 0 → 1 → 2 → 3 is cheaper but uses three flights. Every route was walked separately.')

def wins787(s): return s.updated[s.target] < s._prev.updated[s.target]
def view787f(s):
    step_ = s._phase == 'step'
    old = list(s.distance) if s.distance else [0] + [float('inf')] * 3
    new = list(s.updated) if s.updated else None
    relax = step_ and s._sub == 'try'
    if step_ and s._sub == 'save': new = None
    r = s.round_no if s.round_no is not None else -1
    marks = {}
    if relax: marks = {(0, s.source): 'info', (1, s.target): 'good' if wins787(s) else 'bad'}
    if s._phase == 'end': marks = {(0, 3): 'good'}
    return [graph787(s, 'Flight prices · trip from 0 to 3', mark={s.source: 'info', s.target: 'active'} if relax else {}, edge_mark={(s.source, s.target): 'active'} if relax else {}),
            grid('Cheapest price to each city', [old, new or [None] * 4], rows_head=['before round', 'this round'], cols_head=['city 0', 'city 1', 'city 2', 'city 3'], mark=marks)]
def calc787(s): return f'{fmt(s.distance[s.source])} + {s.price} = {fmt(s.distance[s.source] + s.price)}'
scene(787, 'fast', view=view787f, start='for round_no',
      plan=['Copy last round: each round allows one more flight', 'Extend only prices from the previous round', 'Keep the new row and start the next round'],
      intro=lambda s: f'Instead of walking routes, keep one best price per city. Round 1 knows all one-flight trips, round 2 all trips of up to two flights. Stop after {s.k + 1} rounds.',
      steps=[step('updated=distance[:]', plan=0, tone='move', title=lambda s: f'Round {s.round_no + 1}: routes of up to {s.round_no + 1} flight' + ('s' if s.round_no else ''),
                  say='Start from the old prices. New prices go in a separate row, so one round can never chain two flights.'),
             step('updated[target]=min', expand=lambda s: ['try'], plan=1, where=lambda s: s.distance[s.source] != float('inf'),
                  tone=lambda s: 'good' if wins787(s) else 'bad', calc=calc787,
                  title=lambda s: f'Flight {s.source} → {s.target}: ' + ('cheaper, record it' if wins787(s) else 'not cheaper'),
                  say=lambda s: f'Uses the price of city {s.source} from before this round, then adds one flight.' if wins787(s) else f'City {s.target} already has {fmt(s.updated[s.target])}, so keep that.'),
             step('distance=updated', expand=lambda s: ['save'], plan=2, tone='info', title=lambda s: f'Round {s.round_no + 1} done', say='The new row becomes the starting point for the next round.')],
      outro=lambda s: f'City {s._args["dst"]} costs {s._result} after {s._args["k"] + 1} rounds. Each round looks at each flight once, with no route enumeration.')

# ---------------------------------------------------------------- 994 Rotting Oranges
example(994, {'grid': [[2, 1, 1, 0], [1, 1, 0, 1], [0, 1, 1, 1], [0, 0, 1, 2]]}, 3)
def cells994(g, v): return [(r, c) for r, row in enumerate(g) for c, x in enumerate(row) if x == v]
def grid994(g, mark, label):
    return grid(label, g, mark=mark)
def view994b(s):
    g = s.grid if s._phase != 'end' else s._init.grid
    mark = {p: 'bad' for p in cells994(g, 2)}
    if s._phase == 'step': mark.update({p: 'active' for p in s.newly or [] if g[p[0]][p[1]] == 1})
    if s._phase == 'step' and s._branch is True: mark = {p: 'done' for p in cells994(g, 2)}
    if s._phase == 'end': mark = {p: 'bad' for p in cells994(g, 1) + cells994(g, 2)}; g = [[2 if x else 0 for x in row] for row in g]
    return [grid994(g, mark, '2 = rotten (red) · 1 = fresh (orange: about to rot) · 0 = empty')]
def fresh994(s): return len(cells994(s.grid, 1))
scene(994, 'brute', view=view994b, start='while True',
      plan=['Scan the whole box for fresh oranges next to rotten ones', 'Rot them all at once: one minute passes', 'Stop when none are fresh, or none can rot'],
      intro='Each minute, rot spreads one step from every rotten orange at the same time. Simulate it directly: scan the box, mark who turns, then apply the changes together.',
      steps=[step('newly.append', plan=0, tone='info', title=lambda s: f'Row {s.row}, column {s.col} will rot', say='It touches a rotten orange. It is only noted for now, so it cannot infect others during this same minute.'),
             step('minutes+=1', plan=1, tone='bad', title=lambda s: f'Minute {s.minutes}: {len(s.newly)} orange' + ('s turn' if len(s.newly) != 1 else ' turns') + ' rotten',
                  say='All the noted oranges change together.'),
             step('if fresh==0', plan=2, tone='good', where=lambda s: s._branch, title='Scan finds nothing fresh', say='Every orange has rotted, so stop counting.')],
      facts=lambda s: [('minute', s.minutes, 'info'), ('fresh', fresh994(s), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'All oranges are rotten after {s._result} minutes. Each minute rescanned the entire box, mostly cells that could not change.')

def view994f(s):
    g = s.grid if s.grid is not None else s._init.grid
    q = list(s.queue or [])
    mark = {p: 'bad' for p in cells994(g, 2)}
    mark.update({p: 'alt' for p in q})
    if s._phase == 'step' and s._sub is None and s.r is not None and s.queue and (s.r, s.c) == s.queue[-1]:
        mark[s.r, s.c] = 'active'; mark[s.row, s.col] = 'info'
    return [grid994(g, mark, '2 = rotten · 1 = fresh · 0 = empty · purple = waiting in the queue'), queue('Oranges that rot their neighbors next', q, show=lambda p: f'row {p[0]}, col {p[1]}')]
scene(994, 'fast', view=view994f, start='queue=deque()',
      plan=['Queue every orange that is rotten at the start', 'Each one rots only its fresh neighbors', 'One full queue layer equals one minute'],
      intro='Only an orange that just rotted can infect anything new. Keep exactly those in a queue and process them layer by layer, all sources together.',
      steps=[step('minutes=0', plan=0, tone='move', title='Queue the starting rotten oranges', say=lambda s: f'{len(s.queue)} sources spread at once. {s.fresh} oranges are still fresh.'),
             step('queue.append((r,c))', plan=1, tone='bad', title=lambda s: f'Row {s.r}, column {s.c} rots', calc=lambda s: f'from row {s.row}, column {s.col}',
                  say='Mark it rotten right away so no other neighbor queues it again. It spreads in the next layer.'),
             step('minutes+=1', plan=2, expand=lambda s: ['layer'], tone='good', title=lambda s: f'Minute {s.minutes} complete',
                  say=lambda s: f'The queue now holds exactly the oranges that rotted this minute. {s.fresh} still fresh.' if s.fresh else 'No fresh oranges remain, so stop.')],
      facts=lambda s: [('minute', s.minutes, 'info'), ('fresh', s.fresh, 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'All oranges are rotten after {s._result} minutes. Each cell entered the queue at most once.')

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
scene(210, 'brute', view=view210b, start='while len(order)',
      plan=['Sweep all courses, taking any that is unblocked', 'Sweep again while the last one made progress'],
      intro='Build the order directly: sweep through the courses and take each one whose prerequisites are already taken. A sweep that takes nothing would mean a cycle.',
      steps=[step('order.append', plan=0, tone='good', title=lambda s: f'Take course {s.course}', say='All its prerequisites are in the order already, so it can come next.'),
             step('if course not in completed', plan=0, tone='bad', where=lambda s: not s._branch and s.course not in s.completed,
                  title=lambda s: f'Course {s.course} must wait', say=lambda s: f'Still missing: {", ".join(map(str, sorted(set(s.requirements[s.course]) - set(s.completed))))}.'),
             step('if len(order)==before', expand=lambda s: ['end'], plan=1, tone='move', title=lambda s: f'Sweep done: {len(s.order) - s.before} taken',
                  say=lambda s: 'All courses are placed.' if len(s.order) == s.numCourses else 'Progress was made, so sweep again for the newly unblocked ones.')],
      facts=lambda s: [('taken', len(s.order or []), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'One valid order is {fmt(s._result)}. Blocked courses were checked again in every sweep.')

def view210f(s):
    order = list(s.order or [])
    step_ = s._phase == 'step'
    cur = s.course if step_ and order else None
    dep = s.dependent if step_ and s._sub == 'cross' else None
    mark = {**{i: 'info' for i in s.queue or []}, **{i: 'done' for i in order}}
    if cur is not None and s._phase == 'step': mark[cur] = 'active'
    if dep is not None: mark[dep] = 'alt'
    return [graph210('Arrow: finish the tail course first · "waits" = prerequisites left', s, mark=mark, sub={i: f'waits {d}' for i, d in enumerate(s.indegree or [])},
                     edge_mark={(cur, dep): 'active'} if dep is not None else {}),
            queue('Ready to take', s.queue or [], side=True),
            chips('Order so far', order)]
scene(210, 'fast', view=view210f, start='queue=deque',
      plan=['Count prerequisites; courses with none are ready', 'Take a ready course and add it to the order', 'Cross it off each course that needed it'],
      intro='A course becomes available at the exact moment its last prerequisite is taken. Count what each one waits for, and the moment a count hits zero, queue it.',
      steps=[step('order=[]', plan=0, tone='info', title=lambda s: f'Only course {", ".join(map(str, s.queue))} waits for nothing', say='Courses with a count of 0 can start the order.'),
             step('order.append', plan=1, tone='good', title=lambda s: f'Take course {s.course}', say=lambda s: f'It is place {len(s.order)} in the order.'),
             step('indegree[dependent]-=1', expand=lambda s: ['cross'], plan=2, tone=lambda s: 'good' if s.indegree[s.dependent] == 0 else 'move',
                  title=lambda s: f'Course {s.dependent} waits for one less', calc=lambda s: f'{s.indegree[s.dependent] + 1} − 1 = {s.indegree[s.dependent]}',
                  say=lambda s: 'Its last prerequisite is taken, so it joins the queue.' if s.indegree[s.dependent] == 0 else f'It still waits for {s.indegree[s.dependent]} more.')],
      facts=lambda s: [('taken', len(s.order or []), 'good')] if s._phase != 'end' else [],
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
scene(785, 'brute', view=view785b, start='for mask', condense=(12, 3),
      plan=['Try a split; reject it if an edge stays inside a group', 'Out of splits: the answer is no'],
      intro='A graph is bipartite if its nodes split into two groups with every edge crossing between them. The blunt test: try every possible split.',
      steps=[step('if valid', plan=lambda s: 1 if s.mask == 127 else 0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Split {s.mask + 1} fails on edge {s.node}–{s.neighbor}',
                  calc=lambda s: f'{s.node} and {s.neighbor} are both in {GROUP785[(s.mask >> s.node) & 1]}', say=lambda s: 'That was the last split, and it fails too.' if s.mask == 127 else 'One edge inside a group is enough to reject the whole split. Move on to the next one.')],
      facts=lambda s: [('splits tried', s.mask + 1, 'info')] if s._phase == 'step' else [],
      outro='All 128 splits of seven nodes fail, so the answer is False. The count doubles with every extra node, and the triangle 4–5–6 was the cause all along.')

def view785f(s):
    step_ = s._phase == 'step'
    color = list(s.color) if s.color else [-1] * 7
    mark = {v: 'alt' if c == 1 else 'info' for v, c in enumerate(color) if c != -1}
    sub = {v: 'AB'[c] for v, c in enumerate(color) if c != -1}
    em = {}
    node = s.node if step_ and s.node is not None and s.neighbor is not None else None
    if step_ and node is not None and s.neighbor in s._args['graph'][node] and s._sub is None:
        em = {tuple(sorted((node, s.neighbor))): 'bad' if color[node] == color[s.neighbor] else 'good'}
    if step_ and s._sub == 'start': em = {}
    if s._phase == 'end': em = {(5, 6): 'bad'} if not s._result else {}
    return [graph785(s, 'A / B under a node = its group', mark, em, sub), queue('Queue of nodes to check', s.queue or [] if s._phase != 'end' else [], side=True)]
scene(785, 'fast', view=view785f, start='for start',
      plan=['Put an uncoloured node in group A', 'Force each neighbor into the other group', 'A neighbor already in the same group: fail'],
      intro='No need to guess. Once one node is placed, every neighbor is forced into the other group, and their neighbors back again. Just follow the forced choices and watch for a clash.',
      steps=[step('queue=deque([start])', expand=lambda s: ['start'], plan=0, tone='move', title=lambda s: f'Start a new piece at node {s.start}', say=lambda s: 'The choice of group for the first node is free, so call it A.' if s.start == 0 else f'Node {s.start} was never reached, so it is a separate piece and needs its own start.'),
             step('color[neighbor]=1-color[node]', plan=1, tone='info', title=lambda s: f'Node {s.neighbor} must go in group {"AB"[s.color[s.neighbor]]}',
                  say=lambda s: f'It neighbors node {s.node}, which is in group {"AB"[s.color[s.node]]}.'),
             step('elif color[neighbor]==color[node]', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'bad' if s._branch else 'good',
                  title=lambda s: f'Clash on edge {s.node}–{s.neighbor}' if s._branch else f'Edge {s.node}–{s.neighbor} already agrees',
                  say=lambda s: f'Both are forced into group {"AB"[s.color[s.node]]}. The choices were forced, so no other split can work.' if s._branch else 'The two ends are in different groups, as required.')],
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
scene(98, 'brute', view=view98b, start='visit(root)',
      plan=['Read the tree left, node, right into a list', 'Check each neighbor pair increases', 'Any step down or repeat: not a search tree'],
      intro='Reading a valid search tree left, node, right gives strictly increasing values. So write the values out in that order and check the list.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Read {fmt(s.node)}', say=lambda s: f'It is smaller than {s.values[-2]}, written just before it. The check will catch this.' if len(s.values) > 1 and s.values[-1] <= s.values[-2] else f'Everything in the left subtree of {fmt(s.node)} is already written, so it comes next.'),
             step('if values[index]<=values[index-1]', plan=lambda s: 2 if bad98(s) else 1, tone=lambda s: 'bad' if bad98(s) else 'good',
                  title=lambda s: f'{s.values[s.index - 1]} then {s.values[s.index]}: ' + ('goes down' if bad98(s) else 'increases'),
                  say=lambda s: 'The order breaks here, so the answer is False.' if bad98(s) else 'This pair is in order.')],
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
scene(98, 'fast', view=view98f, start='return valid(root,-float',
      plan=['Check the node sits inside its allowed range', 'Narrow the range for each child', 'A value outside its range: stop, False'],
      intro='Comparing a node only with its parent is not enough: every ancestor sets a limit. Carry those limits down as an open range, and check each node once.',
      steps=[step('if not lower<node.val<upper', plan=lambda s: 2 if s._branch else 0, tone=lambda s: 'bad' if s._branch else 'good',
                  title=lambda s: f'{fmt(s._call.node)} ' + ('breaks its range' if s._branch else 'fits its range'), calc=lambda s: f'{fmt(s.lower)} < {fmt(s._call.node)} < {fmt(s.upper)}' + (' is false' if s._branch else ''),
                  say=lambda s: f'It is smaller than its parent, as a left child should be, but it sits in the right subtree of {fmt(s.lower)}, so it must also be larger than {fmt(s.lower)}.' if s._branch else 'No ancestor limit is broken here.'),
             step('return valid(node.left', before=True, expand=lambda s: ['split'], plan=1, tone='info', where=lambda s: (s._call.node.left is not None or s._call.node.right is not None) and not any(c.parent == s._call.id for c in s._calls),
                  title=lambda s: f'Limits for the children of {fmt(s._call.node)}', say=lambda s: f'Going left, {fmt(s._call.node)} becomes the upper limit. Going right, it becomes the lower limit. Older limits still apply.')],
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
    if step_ and fast and s._sub == 'miss': mark[cur] = 'bad'
    if step_ and not fast and s._sub == 'full': mark[cur] = 'good' if s.path == w else 'bad'
    if step_ and fast and s._sub == 'found': mark = {p: 'good' for p in used | {cur}}; n = len(w)
    if s._phase == 'end': mark = {p: 'good' for p in [(0, 0), (0, 1), (0, 2), (1, 2)]}; n = len(w)
    board = grid('Board · blue = cells in the current path', b, mark=mark, ptr=[('here', cur, 'active')] if cur else [])
    if fast:
        return [board, chips('Word to spell (blue = letters matched)', list(w), mark={i: 'good' if s._phase == 'end' or (step_ and s._sub == 'found') else 'info' for i in range(n)})]
    spelt = w if s._phase == 'end' else (s.path if s._sub == 'full' else spelled79(s)) if step_ else ''
    return [board, chips(f'Path spells (red = differs from "{w}")', list(spelt), mark={i: 'good' if x == w[i] else 'bad' for i, x in enumerate(spelt)})]
def spelled79(s): return ''.join(s._args['board'][r][c] for r, c in chain79(s))
scene(79, 'brute', view=lambda s: view79(s, False), start='return any(visit(row,col,""', condense=(20, 5),
      plan=['Walk to any unused neighbor, collecting letters', 'At full length, compare with the word', 'Step back and free the cell'],
      intro='Spell out every walk of the right length that never reuses a cell, and only then compare it with the word.',
      steps=[step('used.add', plan=0, tone='info', title=lambda s: f'Path now spells "{spelled79(s)}"', say='Keep walking, whether or not these letters can still lead to the word.'),
             step('return path==word', expand=lambda s: ['full'], plan=1, tone=lambda s: 'good' if s._ret else 'bad', title=lambda s: f'Full length: "{s.path}"',
                  say=lambda s: 'It equals the word, so the search stops.' if s._ret else 'Not the word. Only now, after walking all of it, is the mistake noticed.'),
             step('used.remove', plan=2, tone='move', where=lambda s: not s.found, title=lambda s: f'Step back from "{spelled79(s)}"', say='Every way onward from this cell failed, so it becomes free for other paths.')],
      outro='The word exists. Several walks were followed to full length although their third letter was already wrong.')

scene(79, 'fast', view=lambda s: view79(s, True), start='return any(visit(row,col,0',
      plan=['Letter matches: take the cell and go on', 'Wrong letter: abandon this direction at once', 'No way onward: free the cell and back up'],
      intro='Check each letter as it is reached. A wrong letter ends that branch immediately, so only paths that match the start of the word are ever extended.',
      steps=[step('used.add', plan=0, tone='good', title=lambda s: f'"{s._args["board"][s._call.row][s._call.col]}" matches letter {s._call.index + 1}', say='Take this cell and look at its neighbors for the next letter.'),
             step('return False', expand=lambda s: ['miss'], plan=1, tone='bad', where=lambda s: inside79(s) and (s._call.row, s._call.col) not in s.used,
                  title=lambda s: f'"{s._args["board"][s._call.row][s._call.col]}" is not "{s._args["word"][s._call.index]}"', say='Nothing beyond this cell can help, so the branch is cut here.'),
             step('return True', expand=lambda s: ['found'], plan=0, tone='good', title='Last letter found', say='Every letter has been matched along one path, so the answer is True.'),
             step('used.remove', plan=2, tone='move', where=lambda s: not s.found, title=lambda s: f'Back out of row {s._call.row}, column {s._call.col}', say='No neighbor gives the next letter. Free the cell and try another direction.')],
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
scene(124, 'brute', view=view124b, start='return best(root)',
      plan=['Add the best gain on each side: the path topped here', 'Keep the best of this node and both subtrees'],
      intro='A path has one topmost node, where it may use both sides. Try every node as that top: take the best downward run on each side, ignoring a side that would lower the sum.',
      steps=[step('through=node.val', plan=0, tone='info', title=lambda s: f'Path topped by {fmt(s._call.node)}: {fmt(s.through)}',
                  calc=lambda s: f'{fmt(s._call.node)} + {fmt(gain124(s._call.node.left))} + {fmt(gain124(s._call.node.right))} = {fmt(s.through)}',
                  say=lambda s: 'A leaf has nothing below, so the path is just itself.' if s._call.node.left is None and s._call.node.right is None else 'Both sides were walked to the bottom to measure them. A negative side counts as 0.'),
             step('return max(through', plan=1, tone='good', where=lambda s: s._call.node.left is not None or s._call.node.right is not None,
                  title=lambda s: f'Best within the subtree of {fmt(s._call.node)}: {fmt(s._ret)}', say=lambda s: 'The path topped by this node wins here.' if s.through == s._ret else 'A path lower down is better than any path through this node.')],
      facts=lambda s: [('best so far', best124(s), 'good')] if s._phase == 'step' else [],
      outro=lambda s: f'The maximum path sum is {s._result}. The downward gains were measured again for every node above them.')

def view124f(s):
    cur = s._call.node if s._phase == 'step' else None
    calls = [c for c in s._calls if isinstance(c.args.get('node'), Node)] if s._phase != 'start' else []
    sub = {c.node.id: f'gives {fmt(c.ret)}' for c in calls if c.done}
    if cur and s._ret is not None: sub[cur.id] = f'gives {fmt(s._ret)}'
    mark = {i: 'done' for i in sub}
    if cur: mark[cur.id] = 'active'
    if s._phase == 'end': mark = {n.id: 'good' for n in all230(s._init.root) if n.val in (15, 20, 7)}
    return [tree('Tree · "gives" = best sum it can offer its parent', s._init.root, ptr=[('here', cur, 'active')] if cur else [], sub=sub, mark=mark)]
def raw124(s): return [c.ret for c in s._calls if c.parent == s._call.id and isinstance(c.args.get('node'), Node)]
scene(124, 'fast', view=view124f, start='gain(root)',
      plan=['Drop any child offer that is negative', 'Score the path that bends at this node', 'Offer the parent the node plus one side only'],
      intro='Walk the tree once, from the leaves up. At each node two different numbers matter: the best path bending here, and the best single branch a parent could extend.',
      steps=[step('right=max(0,gain', plan=0, tone='bad', where=lambda s: any(r < 0 for r in raw124(s)), title=lambda s: f'Node {fmt(s._call.node)} refuses a negative side',
                  calc=lambda s: f'max(0, {fmt(min(raw124(s)))}) = 0', say='Extending into that branch would only lower the total, so the path simply does not go there.'),
             step('best=max(best,node.val', plan=1, tone=lambda s: 'good' if s._prev.best is None or s.best > s._prev.best else 'info',
                  title=lambda s: f'Path bending at {fmt(s._call.node)}: {fmt(s._call.node.val + s.left + s.right)}', calc=lambda s: f'{fmt(s._call.node)} + {fmt(s.left)} + {fmt(s.right)} = {fmt(s._call.node.val + s.left + s.right)}',
                  say=lambda s: f'The best complete path so far is {fmt(s.best)}.'),
             step('return node.val+max', plan=2, tone='move', title=lambda s: f'Node {fmt(s._call.node)} offers {fmt(s._ret)}', calc=lambda s: f'{fmt(s._call.node)} + max({fmt(s.left)}, {fmt(s.right)}) = {fmt(s._ret)}',
                  say=lambda s: 'The root has no parent, so this offer goes unused. The answer is the best path recorded.' if s._call.parent is None or not isinstance(next(c for c in s._calls if c.id == s._call.parent).args.get('node'), Node) else 'A parent can only pass through and go down one side, so both sides cannot be offered.')],
      facts=lambda s: [('best path', s.best, 'good')] if s._phase == 'step' and s.best is not None and s.best > -float('inf') else [],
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
    if building: mark = {s.word: 'info', s.other: 'info'}; em = {tuple(sorted((s.word, s.other))): 'good'}
    elif step_:
        mark = {**{w: 'done' for w in s.seen or ()}, **{w: 'info' for w, _ in s.queue}, s.word: 'active'}
        if s.neighbor is not None and s._sub == 'add': mark[s.neighbor] = 'alt'; em = {tuple(sorted((s.word, s.neighbor))): 'good'}
    if s._phase == 'end': mark = {w: 'good' for w in ['hit', 'hot', 'dot', 'dog', 'cog']}
    return [graph127('Words one letter apart are linked', edges, mark=mark, edge_mark=em),
            queue('Queue: word and ladder length', [] if s._phase == 'end' else s.queue or [], show=lambda q: f'{q[0]} · {q[1]}')]
scene(127, 'brute', view=view127b, start='for i,word',
      plan=['Compare every pair of words to build the links', 'Explore words in order of ladder length', 'Add each unseen neighbor, one word longer'],
      intro=lambda s: f'Treat words as points, linked when they differ in one letter. The shortest ladder from "{s.beginWord}" to "{s.endWord}" is then the shortest route. First build all the links.',
      steps=[step('graph[other].append(word)', plan=0, tone='info', title=lambda s: f'Link "{s.word}" and "{s.other}"', say='These two differ in exactly one position.'),
             step('word,depth=queue.popleft()', plan=1, tone=lambda s: 'good' if s.word == s.endWord else 'move', title=lambda s: f'Visit "{s.word}" at length {s.depth}',
                  say=lambda s: f'This is the target, first reached at length {s.depth}.' if s.word == s.endWord else 'Shorter ladders are all explored before longer ones.'),
             step('queue.append((neighbor', expand=lambda s: ['add'], plan=2, tone='info', title=lambda s: f'Reach "{s.neighbor}" at length {s.depth + 1}', say=lambda s: f'It is new, so the first way to reach it goes through "{s.word}".')],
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
scene(127, 'fast', view=view127f, start='while queue',
      plan=['Take the word with the shortest ladder', 'Change one letter at a time and keep real words', 'Stop the first time the target comes out'],
      intro='Do not compare all pairs. For the current word, try replacing each position with each of the 26 letters, and check whether the result is an unused word in the set.',
      steps=[step('word,depth=queue.popleft()', plan=0, tone='move', where=lambda s: s.word != s.endWord, title=lambda s: f'Expand "{s.word}" at length {s.depth}', say=lambda s: f'Try {len(s.word)} positions × 26 letters. Only unused words in the list count.'),
             step('queue.append((candidate', expand=lambda s: ['add'], plan=1, tone='info', title=lambda s: f'"{s.word}" → "{s.candidate}"', calc=lambda s: f'length {s.depth} + 1 = {s.depth + 1}',
                  say=lambda s: f'Position {s.index + 1} changed to "{s.char}". Remove it from the unused words so it is never queued again.'),
             step('if word==endWord', plan=2, tone='good', where=lambda s: s._branch, title=lambda s: f'"{s.word}" is the target', say=lambda s: f'Words leave the queue in order of length, so {s.depth} is the shortest.')],
      outro=lambda s: f'The shortest ladder has {s._result} words. Each word tried a fixed set of spellings, with no pairwise comparison.')
