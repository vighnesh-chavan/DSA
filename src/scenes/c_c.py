"""C. Trees & Graphs, Group C."""
from scene import *

# ---------------------------------------------------------------- shared helpers
def under_c(n):
    return [] if n is None else [n.id] + under_c(n.left) + under_c(n.right)

def nodes_c(n):
    return [] if n is None else [n] + nodes_c(n.left) + nodes_c(n.right)

def leaf_c(n):
    return n is not None and n.left is None and n.right is None

def lineage_c(s):
    """Open calls, outermost first."""
    by, out, c = {c.id: c for c in s._calls}, [], s._call
    while c is not None:
        out.append(c); c = by.get(c.parent)
    return out[::-1]

def history_c(s):
    """Earlier frames, newest first."""
    p = s._prev
    while p is not None:
        yield p
        p = p._prev

def listed_c(values):
    values = [str(fmt(v)) for v in values]
    return values[0] if len(values) == 1 else ', '.join(values[:-1]) + ' and ' + values[-1] if values else 'nothing'
def arrow_path_c(values):
    return ' → '.join(str(fmt(v)) for v in values)
example(437, {'root': [10, 5, -3, 3, 2, None, 11, None, None, None, 1], 'targetSum': 8}, 3)
def root1319(parent, v):
    while parent[v] != v: v = parent[v]
    return v

# ---------------------------------------------------------------- 108 Convert Sorted Array to Binary Search Tree
example(108, {'nums': [-10, -3, 0, 5, 9, 12]}, [0, -10, 9, None, -3, 5, 12])
def built108(s):
    """Nodes that have no parent yet, ordered by value."""
    live = list(s._nodes.values())
    held = {c.id for n in live for c in (n.left, n.right) if c is not None}
    return sorted((n for n in live if n.id not in held), key=lambda n: n.val)
def view108(range_of, copies=False):
    def view(s):
        nums = s._args['nums']
        lo, hi = range_of(s) if s._phase == 'step' else (None, None)
        used = {nums.index(n.val): 'done' for n in s._nodes.values()}
        cur = s.root if s._phase == 'step' else None
        marks = {n.id: 'done' for n in s._nodes.values()}
        if cur is not None:
            marks[cur.id] = 'active'; used[nums.index(cur.val)] = 'active'
            if s._kind108 != 'new': marks[s._child108] = 'good'
        if s._phase == 'end': marks = {n.id: 'good' for n in s._nodes.values()}
        ptr = [('left', s.left, 'info'), ('right', s.right, 'info'), ('mid', s.mid, 'active')] if cur is not None and not copies else [('mid', lo + s.mid, 'active')] if cur is not None else None
        return [array('Sorted values (band = range of this call)', nums, window=(lo, hi, 'info') if lo is not None else None,
                      mark=used, ptr=ptr),
                tree('Pieces built so far (joined once a side is finished)', None, roots=built108(s), ptr=[('this root', cur, 'active')] if cur is not None else [], mark=marks)]
    return view
def kind108(k, side=None):
    def where(s):
        child = None if side is None else getattr(s.root, side)
        s.__dict__.update(_kind108=k, _child108=child.id if child is not None else None)
        return side is None or child is not None
    return where
def range108b(s):
    nums = s._args['nums']
    lo = nums.index(s.nums[0])
    return lo, lo + len(s.nums) - 1
def new108b(s):
    n, v = s.nums, fmt(s.root.val)
    if len(n) == 1: return f'One value left in this slice, so {v} becomes a node with nothing below it.'
    if len(n) == len(s._args['nums']): return f'The middle of the whole array, {v}, becomes the root: about half the values must go on each side to keep the tree balanced.'
    if len(n) == 2: return f'The slice {fmt(n)} has no exact middle. The lower one, {v}, is the root and the other must hang to its right.'
    return f'This slice is its own smaller problem. Its middle value, {v}, roots this part of the tree.'
def hang108(side):
    def say(s):
        child = getattr(s.root, side)
        where = 'before' if side == 'left' else 'after'
        return f'The values {where} {fmt(s.root.val)} form the {side} subtree. Its root {fmt(child.val)} is returned and hung on the {side}, ' + ('so it holds smaller values.' if side == 'left' else 'so it holds larger values.')
    return say
def new_calc108b(s):
    return f'middle of {fmt(s.nums)} is {fmt(s.root.val)}'
scene(108, 'brute', view=view108(range108b, copies=True),
      plan=['Take the middle value as the root', 'Build the left side from a copy of the lower half', 'Build the right side from a copy of the upper half'],
      intro='A search tree that is balanced needs a middle value at the top. The direct way: take the middle, then solve each half as a new, smaller array.',
      steps=[step('root=TreeNode', plan=0, tone='info', where=kind108('new'), title=lambda s: f'{fmt(s.root.val)} becomes a root', calc=new_calc108b, say=new108b),
             step('root.left=sorted', plan=1, tone='good', where=kind108('hang', 'left'), title=lambda s: f'Hang {fmt(s.root.left.val)} left of {fmt(s.root.val)}', say=hang108('left')),
             step('root.right=sorted', plan=2, tone='good', where=kind108('hang', 'right'), title=lambda s: f'Hang {fmt(s.root.right.val)} right of {fmt(s.root.val)}', say=hang108('right'))],
      facts=lambda s: [('nums', fmt(list(s.nums if s._phase == 'step' else s._args['nums'])), 'alt')] + ([('mid', f'{s.mid} in nums', 'info')] if s._phase == 'step' else []),
      outro=lambda s: f'The tree is balanced. Every call copied its half into a new array, {sum(len(c.args["nums"]) for c in s._calls if c.id > 0)} values copied in total.')

def range108f(s):
    return s.left, s.right
def new108f(s):
    lo, hi, v = s.left, s.right, fmt(s.root.val)
    if lo == hi: return f'The range has shrunk to position {lo} alone, so {v} is a node with nothing below it.'
    if hi - lo + 1 == len(s._args['nums']): return f'The whole array is the first range. Position {(lo + hi) // 2} is its middle, so {v} is the root. No values are copied.'
    if hi - lo == 1: return f'Positions {lo} and {hi} have no exact middle. Rounding down picks {v}, leaving one value for its right side.'
    return f'Positions {lo} to {hi} belong to this subtree. Its middle, position {(lo + hi) // 2}, holds {v}.'
def hang108f(side):
    def say(s):
        child = getattr(s.root, side)
        lo, hi = s.left, s.right
        mid = (lo + hi) // 2
        span_ = (lo, mid - 1) if side == 'left' else (mid + 1, hi)
        place = f'position {span_[0]}' if span_[0] == span_[1] else f'positions {span_[0]} to {span_[1]}'
        return f'The {side} side of {fmt(s.root.val)} was built from {place} alone, and its root {fmt(child.val)} is attached.'
    return say
scene(108, 'fast', view=view108(range108f),
      plan=['Take the middle of the range as the root', 'Build the left side from the lower positions', 'Build the right side from the upper positions'],
      intro='A half of the array is fully described by its two end positions. Pass those two numbers down instead of copying the values.',
      steps=[step('root=TreeNode', plan=0, tone='info', where=kind108('new'), title=lambda s: f'{fmt(s.root.val)} becomes a root',
                  calc=lambda s: f'middle = ({s.left} + {s.right}) ÷ 2, rounded down = {(s.left + s.right) // 2}', say=new108f),
             step('root.left=build', plan=1, tone='good', where=kind108('hang', 'left'), title=lambda s: f'Hang {fmt(s.root.left.val)} left of {fmt(s.root.val)}', say=hang108f('left')),
             step('root.right=build', plan=2, tone='good', where=kind108('hang', 'right'), title=lambda s: f'Hang {fmt(s.root.right.val)} right of {fmt(s.root.val)}', say=hang108f('right'))],
      outro=lambda s: f'The same balanced tree, {fmt(s._result)} level by level, built with positions only: no array was ever copied.')

# ---------------------------------------------------------------- 111 Minimum Depth of Binary Tree
def count_c(n):
    return f'{n} ' + ('entry' if n == 1 else 'entries')

def depths111(s):
    out = {c.args['root'].id: c.ret for c in s._calls if c.done and c.args.get('root') is not None}
    if s._phase == 'step' and s._ret is not None: out[s._call.args['root'].id] = s._ret
    return out
def view111b(s):
    cur = s._call.args['root'] if s._phase == 'step' else None
    got = depths111(s._prev if s._phase == 'end' else s)
    marks = {i: 'done' for i in got}
    if cur: marks[cur.id] = 'active'
    return [tree('Under each node: nearest-leaf depth, counted from it', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks, sub=got)]
def depth_say111(s):
    n, a, b = s.root, s.left, s.right
    if leaf_c(n):
        seen = sum(1 for p in history_c(s) if p._phase == 'step' and leaf_c(p.root))
        return [f'{n.val} is a leaf. The path from it to a leaf is just itself, so its depth is 1.', f'No children under {n.val} either, so it also reports 1.',
                f'{n.val} is a leaf lower in the tree. It reports 1, counting only from itself.', f'{n.val} reports 1 as well: a leaf counts just itself.'][min(seen, 3)]
    if not n.left or not n.right: return f'{n.val} has only one child. The empty side is not a leaf, so its 0 must be ignored: take the larger number, {max(a, b)}, and add 1.'
    if a == b: return f'Both children of {n.val} report {a}, so the nearest leaf is {a} below. Add 1 for {n.val} itself.'
    return f'{n.val} has two children reporting {a} and {b}. The shorter way wins: {min(a, b)}, plus 1 for {n.val}.'
scene(111, 'brute', view=view111b,
      plan=['Ask both children for their depth', 'Two children: take the smaller', 'One child: take that side only', 'Add 1 and report upward'],
      intro='The depth wanted is the number of nodes on the shortest path from the root down to a leaf. The direct way computes this for every subtree, bottom up.',
      steps=[step('return 1+max', plan=lambda s: 3 if leaf_c(s.root) else 2, tone=lambda s: 'info' if leaf_c(s.root) else 'bad',
                  title=lambda s: f'Node {s.root.val} reports {s._ret}', calc=lambda s: f'1 + max({s.left}, {s.right}) = {s._ret}', say=depth_say111),
             step('return 1+min', plan=1, tone='good', title=lambda s: f'Node {s.root.val} reports {s._ret}',
                  calc=lambda s: f'1 + min({s.left}, {s.right}) = {s._ret}', say=depth_say111)],
      outro=lambda s: f'The minimum depth is {s._result}. All {len(under_c(s._init.root))} nodes were measured, even the deep ones that could not beat a leaf found higher up.')

def view111f(s):
    step_ = s._phase == 'step'
    waiting = [list(x) for x in s.queue or []] if s._phase != 'start' else [[s._nodes[s._init.root.id], 1]]
    cur = s.node if step_ else None
    seen = {p.node.id for p in history_c(s) if p._phase == 'step'}
    marks = {i: 'done' for i in seen}
    marks.update({n.id: 'info' for n, _ in waiting})
    if cur: marks[cur.id] = 'good' if leaf_c(cur) else 'active'
    if s._phase == 'end':
        leaf = s._prev.node
        marks[leaf.id] = 'good'
    return [tree('Tree (blue = queued, green = already checked)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks),
            queue('Queue: node and its depth, oldest first', waiting, show=lambda x: f'{x[0].val} at depth {x[1]}')]
def pop111(s):
    n, d = s.node, s.depth
    if leaf_c(n): return f'{n.val} has no children: a leaf. Nodes leave the queue in depth order, so no leaf can be higher than this one.'
    if d == 1: return f'Take the root. It has children, so it is not a leaf and the path must go further down.'
    missing = ' One missing child does not make it a leaf.' if not (n.left and n.right) else ''
    return f'{n.val} sits at depth {d} and still has something below it, so it cannot end a path.' + missing
def push111(s):
    got = [c.val for c in (s.node.left, s.node.right) if c]
    if s.depth == 1: return f'Queue {listed_c(got)} with depth 2. They join at the back, behind nothing shallower.'
    return f'{listed_c(got)} {"join" if len(got) > 1 else "joins"} the back with depth {s.depth + 1}, so every node of depth {s.depth} is still checked first.'
scene(111, 'fast', view=view111f, start='while queue',
      plan=['Take the oldest node in the queue', 'Leaf? Its depth is the answer', 'Otherwise queue its children, one deeper'],
      intro='The nearest leaf is what matters, so search the tree level by level. A queue does that: the first leaf to come out is the shallowest one.',
      steps=[step('node,depth=queue.popleft()', plan=lambda s: 1 if leaf_c(s.node) else 0, tone=lambda s: 'good' if leaf_c(s.node) else 'info',
                  title=lambda s: f'Check {s.node.val} at depth {s.depth}' + (': a leaf' if leaf_c(s.node) else ''), say=pop111),
             step('if node.right:queue.append', plan=2, tone='move', where=lambda s: not leaf_c(s.node),
                  title=lambda s: f'Queue the {"children" if s.node.left and s.node.right else "child"} of {s.node.val}', say=push111)],
      outro=lambda s: f'The minimum depth is {s._result}. The search stopped at the first leaf, so {never111(s)} nodes were never even looked at.')
def never111(s):
    return len(under_c(s._init.root)) - len({p.node.id for p in history_c(s) if p._phase == 'step'})

# ---------------------------------------------------------------- 144 and 145, the two list-gluing walks
def walk_brute_view(name):
    def view(s):
        calls = [c for c in s._calls if c.name == name and c.args['root'] is not None]
        step_ = s._phase == 'step'
        cur = s._call.args['root'] if step_ else None
        done = {c.args['root'].id: c.ret for c in calls if c.done}
        if step_ and s._ret is not None: done[cur.id] = s._ret
        if s._phase == 'end': done = {i: None for i in under_c(s._init.root)}
        open_ = [c.args['root'] for c in lineage_c(s)] if step_ else []
        marks = {**{i: 'done' for i in done}, **{n.id: 'info' for n in open_ if n.id not in done}}
        if cur: marks[cur.id] = 'good' if s._ret is not None else 'active'
        def left_first(n):
            return left_first(n.left) + left_first(n.right) + [n.id] if n is not None else []
        rows = [[s._nodes[i].val, done[i]] for i in left_first(s._init.root) if done.get(i) is not None]
        if s._phase == 'end': rows = [[s._init.root.val, s._result]]
        return [tree('Tree (blue = still waiting, green = list returned)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks),
                chips('Lists handed back (node: its list)', [f'{n}: {fmt(v)}' for n, v in rows],
                      mark={len(rows) - 1: 'good'} if step_ and s._ret is not None else {}, empty='nothing has come back yet')]
    return view

def written_c(s, name):
    """How many values have been written into lists so far."""
    total = sum(len(c.ret) for c in s._calls if c.name == name and c.done)
    return total + (len(s._ret) if s._phase == 'step' and s._ret is not None else 0)

def kids_c(n):
    return [c.val for c in (n.left, n.right) if c is not None]

# ---------------------------------------------------------------- 144 Binary Tree Preorder Traversal
def enter144(s):
    n = s.root
    if len(lineage_c(s)) == 1: return f'Preorder writes a node before anything below it. So {n.val} opens the answer, but the lists from {listed_c(kids_c(n))} must come back before it is finished.'
    return f'{n.val} opens its own list. It now asks {listed_c(kids_c(n))} for {"their lists" if len(kids_c(n)) > 1 else "its list"}, to place after itself.'
def join144(s):
    n, got = s.root, s._ret
    if leaf_c(n): return f'{n.val} has no children, so its list is only itself. It goes straight back to the parent.'
    if len(lineage_c(s)) == 1: return f'The root puts itself first, then the whole left list, then the whole right list. {len(got)} values are copied one more time.'
    parts = ' then '.join(f'the list from {k}' for k in kids_c(n))
    return f'{n.val} goes first, followed by {parts}. Those values were already listed once and are now copied again.'
scene(144, 'brute', view=walk_brute_view('preorderTraversal'),
      plan=['Put this node first', 'Ask each child for its own list', 'Glue: node, left list, right list'],
      intro='Preorder means: the node, then everything on its left, then everything on its right. The direct way lets every subtree build its own list and glues them together.',
      steps=[step('return [root.val]+', before=True, plan=0, tone='info', where=lambda s: not leaf_c(s.root),
                  title=lambda s: f'{s.root.val} goes first in its subtree', say=enter144),
             step('return [root.val]+', plan=lambda s: 1 if leaf_c(s.root) else 2, tone='good',
                  title=lambda s: f'Subtree of {s.root.val} returns its list',
                  calc=lambda s: fmt(s._ret), say=join144)],
      outro=lambda s: f'The order is {fmt(s._result)}. Correct, but {written_c(s, "preorderTraversal")} values were written to produce {len(s._result)}: deeper values get copied at every level on the way up.')

def view144f(s):
    step_ = s._phase == 'step'
    got = list(s.answer or [])
    waiting = list(s.stack or []) if s._phase != 'start' else [s._nodes[s._init.root.id]]
    cur = s.node if step_ else None
    marks = {n.id: 'done' for n in nodes_c(s._init.root) if n.val in got}
    marks.update({n.id: 'info' for n in waiting})
    if cur: marks[cur.id] = 'active'
    return [tree('Tree (blue = waiting on the stack, green = written)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks),
            chips('Answer, in visit order', got, mark={len(got) - 1: 'good'} if got and step_ else {}),
            stack('Stack of nodes to visit', waiting, show=lambda n: n.val)]
def take144(s):
    n = s.node
    if len(s.answer) == 1: return f'The root comes off the stack first. In preorder a node is written the moment it is reached, so {n.val} goes into the answer now.'
    if leaf_c(n): return f'{n.val} is on top, so it is next. It has no children; the stack now decides where to continue.'
    return f'{n.val} was the newest entry, which makes it the next node in preorder. Write it before touching anything below it.'
def push144(s):
    n = s.node
    l, r = n.left, n.right
    if l and r: return f'Push {r.val} first and {l.val} second. A stack returns the newest item, so the whole side under {l.val} is visited before {r.val}.'
    only = l or r
    return f'{n.val} has only a {"left" if l else "right"} child. {only.val} goes on top, ahead of {listed_c([x.val for x in s.stack[:-1]])}.' if len(s.stack) > 1 else f'{n.val} has only a {"left" if l else "right"} child, so {only.val} is the only node waiting.'
scene(144, 'fast', view=view144f, start='while stack',
      plan=['Take the top node and write it', 'Push the right child', 'Push the left child last, so it is next'],
      intro='A node can be written as soon as it is reached, so no lists need gluing. Only one thing must be remembered: which subtrees are still waiting. A stack holds them.',
      steps=[step('answer.append', plan=0, tone='good', title=lambda s: f'Take {s.node.val} and write it',
                  calc=lambda s: f'answer = {fmt(s.answer)}', say=take144),
             step('if node.left:stack.append', plan=lambda s: 2 if s.node.left else 1, tone='move', where=lambda s: not leaf_c(s.node),
                  title=lambda s: f'Stack the {"children" if s.node.left and s.node.right else "child"} of {s.node.val}', say=push144)],
      facts=lambda s: [('answer', count_c(len(s.answer or [])), 'good')],
      outro=lambda s: f'The order is {fmt(s._result)}. Each node was stacked once and written once, and no list was ever copied.')

# ---------------------------------------------------------------- 145 Binary Tree Postorder Traversal
def enter145(s):
    n = s.root
    if len(lineage_c(s)) == 1: return f'Postorder writes a node after everything below it. So the root {n.val} must be last: first it needs the lists from {listed_c(kids_c(n))}.'
    return f'{n.val} cannot be written yet. It waits for {listed_c(kids_c(n))} to hand back {"their lists" if len(kids_c(n)) > 1 else "a list"}.'
def join145(s):
    n, got = s.root, s._ret
    if leaf_c(n): return f'{n.val} has nothing below it, so it can be listed at once.'
    if len(lineage_c(s)) == 1: return f'Both sides are back, so the root is finally added at the end. All {len(got) - 1} values from below are copied once more.'
    parts = ' then '.join(f'the list from {k}' for k in kids_c(n))
    return f'Now {n.val} may join: {parts}, and {n.val} at the end. The values from below are copied again.'
scene(145, 'brute', view=walk_brute_view('postorderTraversal'),
      plan=['Get the left list, then the right list', 'Add this node after both', 'Hand the longer list to the parent'],
      intro='Postorder means: everything on the left, then everything on the right, then the node. The direct way lets every subtree build its own list and glues them together.',
      steps=[step('return postorderTraversal(', before=True, plan=0, tone='info', where=lambda s: not leaf_c(s.root),
                  title=lambda s: f'{s.root.val} has to wait', say=enter145),
             step('return postorderTraversal(', plan=lambda s: 2 if len(lineage_c(s)) == 1 else 1, tone='good',
                  title=lambda s: f'Subtree of {s.root.val} returns its list',
                  calc=lambda s: fmt(s._ret), say=join145)],
      outro=lambda s: f'The order is {fmt(s._result)}. Correct, but {written_c(s, "postorderTraversal")} values were written to produce {len(s._result)}, because each level copies what is below it.')

def view145f(s):
    step_ = s._phase == 'step'
    got = list(s.answer or [])
    flipped = s._phase == 'end' or any(p._flip145 for p in history_c(s)) or bool(step_ and s._flip145)
    waiting = list(s.stack or []) if s._phase != 'start' else [s._nodes[s._init.root.id]]
    cur = s.node if step_ and not flipped else None
    marks = {n.id: 'done' for n in nodes_c(s._init.root) if n.val in got}
    marks.update({n.id: 'info' for n in waiting})
    if cur: marks[cur.id] = 'active'
    hot = {i: 'good' for i in range(len(got))} if flipped else {len(got) - 1: 'good'} if got and step_ else {}
    return [tree('Tree (blue = waiting on the stack, green = collected)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks),
            chips('Collected list (reversed at the end)', got, mark=hot),
            stack('Stack of nodes to visit', waiting, show=lambda n: n.val)]
def take145(s):
    n = s.node
    if len(s.answer) == 1: return f'Collect in the order node, right, left. That is postorder backwards, so the root {n.val} comes first here and lands last after reversing.'
    if leaf_c(n): return f'{n.val} is collected. Nothing hangs below it, so the next node comes from the stack.'
    return f'{n.val} is collected before its children. Once the list is turned around, {n.val} will sit after all of them.'
def push145(s):
    l, r = s.node.left, s.node.right
    if l and r: return f'Push {l.val} first and {r.val} second, so the right side comes off first. Reversing later puts the left side first again.'
    return f'{s.node.val} has only a {"left" if l else "right"} child, {(l or r).val}. It goes on top of the stack and is handled next.'
def flag145(v):
    def where(s):
        s.__dict__['_flip145'] = v
        return True
    return where
scene(145, 'fast', view=view145f, start='while stack',
      plan=['Take the top node and collect it', 'Push left, then right', 'Reverse the collected list'],
      intro='Writing a node after its children is awkward with a stack. Writing it before them is easy. So collect node, right, left, which is exactly the answer backwards.',
      steps=[step('answer.append', plan=0, tone='info', where=flag145(False), title=lambda s: f'Collect {s.node.val}',
                  calc=lambda s: f'collected = {fmt(s.answer)}', say=take145),
             step('if node.right:stack.append', plan=1, tone='move', where=lambda s: flag145(False)(s) and not leaf_c(s.node),
                  title=lambda s: f'Stack the {"children" if s.node.left and s.node.right else "child"} of {s.node.val}', say=push145),
             step('answer.reverse()', plan=2, tone='good', where=flag145(True), title='Turn the list around',
                  calc=lambda s: fmt(s.answer),
                  say=lambda s: f'Read backwards, "node, right, left" becomes "left, right, node". The root {s.answer[-1]} is now last, as postorder demands.')],
      facts=lambda s: [('answer', count_c(len(s.answer or [])), 'good')],
      outro=lambda s: f'The order is {fmt(s._result)}. One pass with a stack and one reversal, with no lists glued together.')

# ---------------------------------------------------------------- 257 Binary Tree Paths
example(257, {'root': [1, 2, 3, 4, 5, None, 6]}, ['1->2->4', '1->2->5', '1->3->6'])
def view257b(s):
    step_ = s._phase == 'step'
    cur = s.node if step_ else None
    open_ = [c for c in lineage_c(s) if c.name == 'visit' and c.args['node'] is not None] if step_ else []
    paths = list(s.answer or [])
    held = []
    for c in open_:
        v = str(c.args['node'].val)
        held.append(held[-1] + '->' + v if held else v)
    ends = {p.rsplit('->', 1)[-1] for p in paths}
    marks = {n.id: 'done' for n in nodes_c(s._init.root) if str(n.val) in ends}
    marks.update({c.args['node'].id: 'info' for c in open_})
    if cur: marks[cur.id] = 'active'
    return [tree('Tree (blue = path to here)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks),
            chips('Separate strings held by the open calls', held, mark={len(held) - 1: 'active'} if held else {}, empty='no call is open'),
            chips('Finished paths', paths, mark={len(paths) - 1: 'good'} if paths and step_ else {}, empty='none yet')]
def grow257b(s):
    n = s.node
    if len(s.path) == 1: return f'A path starts at the root and ends at a leaf. Each call gets its own text of the path so far, beginning with "{n.val}".'
    old = s.path.rsplit('->', 1)[0]
    return f'A new string is made: all of "{old}" is copied, then {n.val} is added. The shorter string stays with the caller for its other child.'
def save257b(s):
    k = len(s.answer)
    if k == 1: return f'{s.node.val} has no children, so this path is complete. Its string is stored in the answer.'
    return f'{s.node.val} is a leaf too. The text before it was rebuilt from the string its parent kept, not from the earlier path.'
scene(257, 'brute', view=view257b,
      plan=['Copy the path so far and add this node', 'At a leaf, store the string', 'Explore the left child, then the right'],
      intro='Every root-to-leaf path is wanted as text. The direct way hands each child a fresh string: the path so far plus the child.',
      steps=[step('path=path+', plan=0, tone='info', title=lambda s: f'Build the string at {s.node.val}', calc=lambda s: f'"{s.path}"', say=grow257b),
             step('answer.append', plan=1, tone='good', title=lambda s: f'Leaf {s.node.val}: path complete', calc=lambda s: f'"{s.answer[-1]}"', say=save257b)],
      facts=lambda s: [('answer', count_c(len(s.answer or [])), 'good')],
      outro=lambda s: f'{len(s._result)} paths found. It works, but a new string was built at every node, copying the whole upper part each time.')

def view257f(s):
    step_ = s._phase == 'step'
    cur = s.node if step_ else None
    path = list(s.path or [])
    paths = list(s.answer or [])
    popped = step_ and s._kind257 == 'pop'
    ends = {p.rsplit('->', 1)[-1] for p in paths}
    marks = {n.id: 'done' for n in nodes_c(s._init.root) if str(n.val) in ends}
    marks.update({n.id: 'info' for n in nodes_c(s._init.root) if str(n.val) in path})
    if cur: marks[cur.id] = 'dim' if popped else 'active'
    return [tree('Tree (blue = on the path now)', s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks),
            chips('One shared path list', path, mark={len(path) - 1: 'active'} if path and step_ and not popped else {}, empty='empty'),
            chips('Finished paths', paths, mark={len(paths) - 1: 'good'} if paths and step_ else {}, empty='none yet')]
def kind257(k):
    def where(s):
        s.__dict__['_kind257'] = k
        return True
    return where
def push257(s):
    if len(s.path) == 1: return f'Keep a single list for the path. Entering a node adds it to the end; here it holds only the root, {s.node.val}.'
    above = s.path[-2]
    return f'Add {s.node.val} after {above}. Nothing above is copied: the same list simply grows by one.'
def leaf257(s):
    return f'{s.node.val} is a leaf, so the list now spells a full path. Only here is it joined into text.'
def pop257(s):
    v = s.node.val
    if not s.path: return f'Everything under {v} is explored, so it is removed as well. The list is empty again, as it was before the walk.'
    if leaf_c(s.node): return f'Leaving leaf {v}, so take it off the end. The list is back to the path of its parent, {s.path[-1]}.'
    return f'Both sides of {v} are explored. Removing it lets {s.path[-1]} try its next branch.'
scene(257, 'fast', view=view257f,
      plan=['Add this node to the shared path', 'At a leaf, join the list into text', 'Explore both children', 'Remove this node on the way back'],
      intro='Paths that share a beginning do not need separate copies. Keep one list, add a node when going down and remove it when coming back up.',
      steps=[step('path.append', plan=0, tone='info', where=kind257('push'), title=lambda s: f'Step into {s.node.val}', say=push257),
             step('answer.append', plan=1, tone='good', where=kind257('leaf'), title=lambda s: f'Leaf {s.node.val}: record the path',
                  calc=lambda s: f'"{s.answer[-1]}"', say=leaf257),
             step('path.pop()', plan=3, tone='move', where=kind257('pop'), title=lambda s: f'Back out of {s.node.val}', say=pop257)],
      facts=lambda s: [('answer', count_c(len(s.answer or [])), 'good')],
      outro=lambda s: f'{len(s._result)} paths, the same as before. The shared upper part was stored once and reused for every branch below it.')

# ---------------------------------------------------------------- 1971 Find if Path Exists in Graph
example(1971, {'n': 6, 'edges': [[4, 5], [1, 4], [0, 1], [0, 2], [2, 3], [1, 2]], 'source': 0, 'destination': 5}, True)
POS1971 = {0: (0, .5), 1: (.3, .08), 2: (.3, .92), 3: (.65, .92), 4: (.65, .08), 5: (1, .08)}
def graph1971(s, mark, edge_mark, ptr=None):
    return graph(f'Graph: is there a way from {s._args["source"]} to {s._args["destination"]}?', range(s._args['n']), s._args['edges'],
                 mark=mark, edge_mark=edge_mark, ptr=ptr, pos=POS1971, sub={s._args['source']: 'source', s._args['destination']: 'goal'})
def view1971b(s):
    reached = set(s.reached or {s._args['source']})
    mark = {v: 'done' for v in reached}
    edge = {}
    if s._phase == 'step' and s._kind1971 != 'pass':
        edge[s.a, s.b] = 'active' if s._kind1971 == 'add' else 'bad'
        if s._kind1971 == 'add': mark[s._new1971] = 'active'
    if s._phase == 'end': mark[s._args['destination']] = 'good'
    return [graph1971(s, mark, edge, ptr=[('a', s.a, 'active'), ('b', s.b, 'active')] if edge else []),
            array('Edge list, scanned in this order', [f'{a}–{b}' for a, b in s._args['edges']], index=False,
                  mark={s._args['edges'].index([s.a, s.b]): 'active' if s._kind1971 == 'add' else 'bad'} if s._phase == 'step' and s._kind1971 != 'pass' else {}),
            chips('Vertices reached from the source', reached)]
def scans1971(s):
    return sum(1 for p in [s] + list(history_c(s)) if p._phase == 'step' and p._kind1971 == 'pass')
def add1971(s):
    old = s._prev.reached if s._prev is not None and s._prev.reached is not None else {s._args['source']}
    new = sorted(set(s.reached) - set(old))
    s.__dict__.update(_kind1971='add', _new1971=new[0] if new else s.b)
    return True
def skip1971(s):
    first = not any(p._phase == 'step' and p._kind1971 == 'pass' for p in history_c(s))
    reached = s.reached
    s.__dict__.update(_kind1971='skip')
    return not s._branch
def pass1971(s):
    s.__dict__.update(_kind1971='pass')
    return True
def say_add1971(s):
    old = s.a if s._new1971 == s.b else s.b
    extra = ' This edge was skipped on an earlier scan, when neither end was known.' if scans1971(s) >= 1 else ''
    return f'{old} is reached and {s._new1971} is not, so this edge carries us to {s._new1971}.' + extra
def used1971(s):
    """The vertex this edge added on an earlier read, if it did."""
    for p in history_c(s):
        if p._phase == 'step' and p._kind1971 == 'add' and (p.a, p.b) == (s.a, s.b): return p._new1971
def title_skip1971(s):
    return f'Edge {s.a}–{s.b}: ' + ('both ends already reached' if s.a in s.reached else 'no use yet')
def say_skip1971(s):
    if s.a in s.reached:
        v, n, e = used1971(s), scans1971(s) + 1, f'{s.a}–{s.b}'
        if s._args['destination'] in s.reached:
            return {(1, 4): f'5 is already in, but the goal is only checked after the whole list, so reading carries on. {e} has both ends in.',
                    (0, 1): f'{e} is read a third time. It added 1 long ago and has nothing more to give.',
                    (0, 2): f'2 came in through {e} back in scan 1. Reading it now changes nothing.',
                    (2, 3): f'3 is in as well, so {e} is one more read with no result.',
                    (1, 2): f'{e} never added anyone: 1 and 2 arrived through other edges. It ends the scan the same way.'}[s.a, s.b]
        if v is None: return f'{s.a} and {s.b} were both reached through other edges, so {e} adds nothing' + (' on this scan.' if n == 1 else f', on scan {n} as before.')
        if v == 1: return f'{e} did its work when it added {v}. Both ends are in, but scan {n} reads it anyway and gains nothing.'
        if v == 2: return f'The same for {e}: it brought in {v} last scan, and the method has no note saying so.'
        return f'{s.a} and {s.b} are both in, {s.b} thanks to this very edge. It is still read again.'
    if scans1971(s) >= 1: return f'Second look at edge {s.a}–{s.b}: still neither end is reached, so it is skipped once more.'
    return f'Neither {s.a} nor {s.b} is reached yet, so this edge says nothing for now. It may matter on a later scan.'
def say_pass1971(s):
    goal = s._args['destination']
    if s._branch: return f'The goal {goal} is now in the reached set, so a path exists.'
    return f'{goal} is still missing but the set grew, so read the whole edge list again, including edges that are already used up.'
scene(1971, 'brute', view=view1971b,
      plan=['Read every edge', 'One end reached, one not? Add the other', 'Goal reached? Done', 'Otherwise scan all edges again'],
      intro=lambda s: f'Grow the set of vertices reachable from {s._args["source"]}. The direct way: keep reading the edge list and add any vertex that touches the set.',
      steps=[step('if (a in reached)!=(b in reached)', plan=0, tone='bad', where=skip1971, title=title_skip1971, say=say_skip1971),
             step('reached.update', plan=1, tone='info', where=add1971, title=lambda s: f'Edge {s.a}–{s.b} adds {s._new1971}', say=say_add1971),
             step('if destination in reached', plan=lambda s: 2 if s._branch else 3, tone=lambda s: 'good' if s._branch else 'move', where=pass1971,
                  title=lambda s: f'Scan {scans1971(s)} finished', say=say_pass1971)],
      facts=lambda s: [('destination', s._args['destination'], 'info'), ('changed', bool(s.changed) or s._phase == 'step' and s._kind1971 == 'add', 'info')],
      outro=lambda s: f'Yes, a path exists. It took {scans1971(s)} full scans, {scans1971(s) * len(s._args["edges"])} edge reads, mostly on edges that had nothing new.')

def view1971f(s):
    step_ = s._phase == 'step'
    seen = set(s.visited or {s._args['source']})
    waiting = list(s.stack or []) if s._phase != 'start' else [s._args['source']]
    cur = s.node if step_ else None
    mark = {v: 'done' for v in seen}
    mark.update({v: 'info' for v in waiting})
    edge = {}
    if cur is not None:
        mark[cur] = 'good' if cur == s._args['destination'] else 'active'
        if s._kind1971f == 'push':
            edge[cur, s.neighbor] = 'active'
        if s._kind1971f == 'seen':
            edge[cur, s.neighbor] = 'bad'
            mark[s.neighbor] = 'bad'
    if s._phase == 'end': mark[s._args['destination']] = 'good'
    adj = s.graph or [[] for _ in range(s._args['n'])]
    return [graph1971(s, mark, edge, ptr=([('here', cur, 'active')] if cur is not None else []) + ([('neighbor', s.neighbor, 'info')] if edge else [])),
            mapping('Neighbours of each vertex', {i: ', '.join(map(str, v)) for i, v in enumerate(adj)}, mark={cur: 'active'} if cur is not None else {}, arrow=':'),
            stack('Found, not yet explored', waiting)]
def kind1971f(k):
    def where(s):
        s.__dict__['_kind1971f'] = k
        return True
    return where
def pop1971(s):
    n, adj = s.node, s.graph
    if n == s._args['destination']: return f'{n} is the goal, so the search stops here at once. A path exists.'
    if n == s._args['source']: return f'All {len(s._args["edges"])} edges are already filed under both of their ends. Start at the source: its neighbours {listed_c(adj[n])} are looked up directly.'
    fresh = [v for v in adj[n] if v not in s.visited]
    if not fresh: return f'Take {n} from the top. ' + (f'Its only neighbour is {adj[n][0]}, so check that one.' if len(adj[n]) == 1 else f'Check its neighbours, {listed_c(adj[n])}, one by one.')
    return f'Take {n} from the top. Only its own neighbour list is read, and {listed_c(fresh)} has not been seen.'
def seen1971(s):
    n, v = s.node, s.neighbor
    if v == s._args['source']: return f'{v} is the source, marked before the search began. Coming back to it from {n} leads nowhere new.'
    if v in s.stack: return f'{v} is already waiting on the stack, so {n} does not add it again.'
    if any(p._phase == 'step' and p._kind1971f == 'push' and (p.node, p.neighbor) == (v, n) for p in history_c(s)):
        return f'{n} was discovered from {v}, so this is just the way back. {v} stays marked and is not stacked again.'
    return f'{v} was found earlier by another route. It stays marked, so {n} does not stack it again.'
def push1971(s):
    return f'{s.neighbor} is new. Mark it now, so that no later vertex adds it a second time, and stack it to explore.'
scene(1971, 'fast', view=view1971f, start='while stack',
      plan=['Take a vertex from the stack', 'Is it the goal? Done', 'Stack each neighbour not yet seen'],
      intro='Re-reading all edges is the waste. Build a neighbour list once, then explore outward: each vertex is taken once and only its own edges are read.',
      steps=[step('node=stack.pop()', plan=lambda s: 1 if s.node == s._args['destination'] else 0, where=kind1971f('pop'), tone=lambda s: 'good' if s.node == s._args['destination'] else 'info',
                  title=lambda s: f'Explore {s.node}', say=pop1971),
             step('stack.append(neighbor)', plan=2, tone='move', where=kind1971f('push'), title=lambda s: f'From {s.node}, discover {s.neighbor}', say=push1971),
             step('if neighbor not in visited', plan=2, tone='bad', where=lambda s: kind1971f('seen')(s) and not s._branch,
                  title=lambda s: f'From {s.node}, {s.neighbor} is already marked', say=seen1971)],
      routine={'for a,b in edges': 'filing edges into neighbour lists; the first explore step says all edges are filed'},
      facts=lambda s: [('destination', s._args['destination'], 'info'), ('graph', 'hidden', 'alt')] + ([('neighbor', 'hidden', 'info')] if s._phase == 'step' and s._kind1971f == 'pop' else []),
      outro='Yes, a path exists. Each vertex entered the stack at most once, and each neighbour list was read at most once.')

# ---------------------------------------------------------------- 437 Path Sum III
def sums437(start):
    """Running totals of every downward path from start, as [(node, total, values)]."""
    out = []
    def walk(n, total, values):
        if n is None: return
        total += n.val; values = values + [n.val]
        out.append((n, total, values))
        walk(n.left, total, values); walk(n.right, total, values)
    walk(start, 0, [])
    return out
def starts437(s):
    frames = [s] + list(history_c(s))
    return [p._at437 for p in reversed(frames) if p._phase == 'step']
def found437(s):
    t = s._args['targetSum']
    return [v for i in starts437(s) for _, total, v in sums437(s._nodes[i]) if total == t]
def view437b(s):
    root = s._init.root
    step_ = s._phase == 'step'
    cur = s.node if step_ else None
    marks = {i: 'done' for i in (starts437(s)[:-1] if step_ else [])}
    sub = {}
    if cur is not None:
        for n, total, _ in sums437(cur):
            sub[n.id] = f'sum {fmt(total)}'
            marks[n.id] = 'good' if total == s._args['targetSum'] else 'info'
        if marks[cur.id] != 'good': marks[cur.id] = 'active'
    return [tree('Under each node: the sum from the current start', root, ptr=[('start', cur, 'active')] if cur is not None else [], mark=marks, sub=sub),
            chips('Paths found', [arrow_path_c(v) for v in found437(s)], empty='none yet')]
def first437(s):
    if any(p._phase == 'step' and p._call437 == s._call.id for p in history_c(s)): return False
    s.__dict__.update(_at437=s.node.id, _call437=s._call.id)
    return True
def say437b(s):
    t, v = s._args['targetSum'], s.node.val
    got = sums437(s.node)
    hits = [values for _, total, values in got if total == t]
    if len(starts437(s)) == 1: return f'A path may start at any node and only goes down. Begin with paths starting at the root: add downward and count each place the sum is exactly {t}.'
    if len(hits) > 1: return f'Starting at {fmt(v)}, {len(hits)} paths add to {t}: {arrow_path_c(hits[0])}, and also {arrow_path_c(hits[1])}. Each one counts.'
    if hits: return f'Starting at {fmt(v)}, the path {arrow_path_c(hits[0])} adds to {t}.' + (' The sums keep going below, since negatives could bring one back.' if len(got) > len(hits[0]) else '')
    if len(got) == 1: return f'{fmt(v)} has nothing below, so the only path here is itself, and it is not {t}.'
    return f'Paths from {fmt(v)} add to {listed_c([total for _, total, _ in got])}. None is {t}.'
scene(437, 'brute', view=view437b,
      plan=['Pick a node where paths start', 'Add values going down from it', 'Count each sum equal to the target'],
      intro=lambda s: f'Count the downward paths whose values add to {s._args["targetSum"]}. They may start and end anywhere. The direct way: try every node as the start.',
      steps=[step('return count(node,targetSum)', before=True, where=first437, plan=lambda s: 2 if any(t == s._args['targetSum'] for _, t, _ in sums437(s.node)) else 1,
                  tone=lambda s: 'good' if any(t == s._args['targetSum'] for _, t, _ in sums437(s.node)) else 'info',
                  title=lambda s: f'Paths that start at {fmt(s.node.val)}', say=say437b)],
      facts=lambda s: [('targetSum', s._args['targetSum'], 'info')],
      outro=lambda s: f'{s._result} paths. But each node was added again for every start above it.')

def path437(s):
    return [c.args['node'] for c in lineage_c(s) if c.name == 'visit' and c.args['node'] is not None] if s._phase == 'step' else []
def segment437(s):
    """Nodes below the earlier total that the current node needs."""
    t, total, out = s._args['targetSum'], 0, []
    nodes = path437(s)
    totals = [0]
    for n in nodes: total += n.val; totals.append(total)
    need = totals[-1] - t
    return [nodes[j:] for j in range(len(nodes)) if totals[j] == need], totals[1:]
def found437f(s):
    return sum(p._hits437 for p in [s] + list(history_c(s)) if p._phase == 'step')
def paths437f(s):
    frames = [p for p in [s] + list(history_c(s)) if p._phase == 'step' and not p._leave437]
    return [seg for p in reversed(frames) for seg in segment437(p)[0]]
def view437f(s):
    nodes = path437(s)
    leaving = s._phase == 'step' and s._hits437 == 0 and s._leave437
    segments, totals = segment437(s) if nodes else ([], [])
    sub = {n.id: fmt(t) for n, t in zip(nodes, totals)}
    marks = {n.id: 'info' for n in nodes}
    if s._phase == 'end': segments = paths437f(s)
    if not leaving:
        for seg in segments: marks.update({n.id: 'good' for n in seg})
    if nodes and marks[nodes[-1].id] != 'good': marks[nodes[-1].id] = 'dim' if leaving else 'active'
    counts = {k: v for k, v in (s.counts or {0: 1}).items() if v} if s._phase != 'start' else {0: 1}
    need = None if leaving or not nodes else totals[-1] - s._args['targetSum']
    return [tree('Under each path node: total from the root', s._init.root, ptr=[('here', nodes[-1], 'active')] if nodes else [], mark=marks, sub=sub),
            mapping('Totals on this path → times', counts, mark={need: 'good'} if need in counts else {})]
def arrive437(s):
    s.__dict__.update(_hits437=s.answer, _leave437=False)
    return True
def leave437(s):
    parent = lineage_c(s)[-2].args.get('node')
    s.__dict__.update(_hits437=0, _leave437=True)
    return parent is not None and parent.right is not None and parent.left == s.node
def back437(s):
    """Totals removed on the way back up since the previous frame."""
    p = s._prev
    if p is None or p._phase != 'step': return ''
    now = {n.id for n in path437(s)}
    gone = [n for n in path437(p) if n.id not in now and not (p._leave437 and n.id == p.node.id)][::-1]
    if s._leave437: gone = [n for n in gone if n.id != s.node.id]
    return f'Back up from {listed_c([n.val for n in gone])}: {"that total is" if len(gone) == 1 else "those totals are"} removed. ' if gone else ''
def say437f(s): return back437(s) + look437(s)
def look437(s):
    t, v = s._args['targetSum'], s.node.val
    need = s.total - t
    segments, totals = segment437(s)
    if len(totals) == 1: return f'Look for an earlier total of this total minus {t}. The stored 0 stands for "nothing above the root".'
    if segments: return f'Total {fmt(need)} was passed earlier on this path, so the stretch below it, {arrow_path_c([n.val for n in segments[0]])}, adds to {t}.'
    return f'No earlier total on this path is {fmt(need)}, so no path ends here. Store {fmt(s.total)} for the nodes below.'
def undo437(s):
    return back437(s) + f'Everything under {fmt(s.node.val)} is done. Remove its total {fmt(s.total)} too: the other branch is not below it.'
scene(437, 'fast', view=view437f,
      plan=['Extend the running total', 'Look up total − target in the map', 'Add this total, then go to the children', 'Remove it when leaving the branch'],
      intro='A downward path is one total from the root minus an earlier one. So remember the totals on this path.',
      steps=[step('counts[total]=counts.get', plan=1, where=arrive437, tone=lambda s: 'good' if s.answer else 'info',
                  title=lambda s: f'At {fmt(s.node.val)}: total {fmt(s.total)}' + (', path found' if s.answer else ''),
                  calc=lambda s: f'{fmt(s.total)} − {s._args["targetSum"]} = {fmt(s.total - s._args["targetSum"])}', say=say437f),
             step('counts[total]-=1', plan=3, tone='move', where=leave437, title=lambda s: f'Leave {fmt(s.node.val)}: forget {fmt(s.total)}', say=undo437)],
      facts=lambda s: [('targetSum', s._args['targetSum'], 'info')] + ([('counts', count_c(len(s.counts) - (s.counts[s.total] == 0)), 'alt')] if s._phase == 'step' and s._leave437 else []),
      outro=lambda s: f'{s._result} paths: {listed_c([arrow_path_c([n.val for n in seg]) for seg in paths437f(s)])}. Every node was visited once with one lookup, not walked again from each start.')

# ---------------------------------------------------------------- 450 Delete Node in a BST
example(450, {'root': [5, 2, 8, 1, 4, None, 9, None, None, 3], 'key': 2}, [5, 3, 8, 1, 4, None, 9])
def seen450(s):
    frames = [s] + list(history_c(s))
    return {p._at450 for p in frames if p._phase == 'step' and p._at450}
def view450(s):
    root = s._nodes[s._init.root.id]
    step_ = s._phase == 'step'
    cur = s._nodes[s._at450] if step_ and s._at450 else None
    marks = {i: 'done' for i in seen450(s)}
    ptr = [('here', cur, 'active')] if cur is not None else []
    if cur is not None: marks[cur.id] = 'active'
    if step_ and s._kind450 in ('succ', 'copy'):
        target = s._nodes[s._target450]
        marks[target.id] = 'bad' if s._kind450 == 'succ' else 'good'
        marks[s._at450] = 'alt'
        ptr = [('root', target, 'bad' if s._kind450 == 'succ' else 'good'), ('successor', cur, 'alt')]
    elif step_ and s._kind450 == 'found': marks[cur.id] = 'bad'
    if s._phase == 'end': marks = {}
    return [tree('Search tree', root, ptr=ptr, mark=marks)]
def set450(kind, node=lambda s: s.root, cond=lambda s: True):
    def where(s):
        if not cond(s): return False
        n = node(s)
        s.__dict__.update(_kind450=kind, _at450=n.id if n is not None else None, _target450=s.root.id if s.root is not None else None)
        return True
    return where
def succ_say450(s):
    n, x = s.root, s.successor
    if x == n.right:
        return f'{n.val} has two children, so it cannot simply be cut out. Its replacement is the next larger value: start at the right child, {x.val}.' if x.left else f'The right child {x.val} has nothing smaller below it, so it is the next larger value after {n.val}.'
    return f'Keep going left for something smaller. {x.val} has no left child, so it is the smallest value larger than {n.val}.'
def copy_say450(s):
    return f'{s.root.val} is larger than everything on the left and smaller than the rest on the right, so it fits this spot. Now the tree holds it twice.'
def drop_say450(s):
    return f'Run the same delete for {s.successor.val} inside the right subtree of this spot. That removes the spare copy, and the tree is correct again.'
def unhook450(s):
    n = s.root
    return f'{n.val} sets its left link to whatever that call returned: nothing. The spare {s._nodes[s._prev._at450].val} is no longer part of the tree.'
def search450b(s):
    n, k = s.root, s.key
    if len(lineage_c(s)) == 1: return f'Is {n.val} the value {k} to delete? No. Without using the ordering, the {k} could be on either side, so both will be searched.'
    spare = ' This is the second search, for the spare copy.' if k != s._args['key'] else ''
    if leaf_c(n): return f'{n.val} is not {k} and has no children, so this branch holds nothing to delete.' + spare
    return f'{n.val} is not {k}. Search its left side and then its right side.' + spare
def common450(back):
    return [step('successor=root.right', plan=back[0], tone='move', where=set450('succ', lambda s: s.successor), title=lambda s: f'Find the next value after {s.root.val}', say=succ_say450),
            step('successor=successor.left', plan=back[0], tone='move', where=set450('succ', lambda s: s.successor), title=lambda s: f'Go left to {s.successor.val}', say=succ_say450),
            step('root.val=successor.val', plan=back[1], tone='good', where=set450('copy', lambda s: s.successor), title=lambda s: f'Write {s.root.val} into the deleted spot', say=copy_say450),
            step('root.left=deleteNode(root.left,key)', plan=back[2], tone='bad', where=set450('gone', cond=lambda s: s.key != s._args['key'] and s.root.left is None),
                 title=lambda s: f'Unhook the spare from {s.root.val}', say=unhook450)]
scene(450, 'brute', view=view450,
      plan=['Search every node for the key', 'Two children? Find the next larger value', 'Copy that value over the key', 'Delete the spare copy or lone node'],
      intro=lambda s: f'Remove {s._args["key"]} and keep the tree a search tree. A first approach searches the tree like any binary tree, checking both sides of every node.',
      steps=[step('if root.val!=key', plan=0, tone='info', where=set450('look', cond=lambda s: s._branch), title=lambda s: f'{s.root.val} is not {s.key}', say=search450b),
             step('if root.val!=key', plan=0, tone='good', where=set450('found', cond=lambda s: not s._branch), title=lambda s: f'Found {s.key}',
                  say=lambda s: f'This node holds {s.key}. How to remove it depends on how many children it has.' if s.key == s._args['key'] else f'The spare copy of {s.key} is found. It has at most one child, so it is easy to remove.')]
            + common450((1, 2, 3)),
      facts=lambda s: [('key', s.key if s._phase == 'step' else s._args['key'], 'bad')],
      outro=lambda s: f'{s._args["key"]} is gone and the order still holds. But nodes such as 8 and 9 were searched although they could never equal {s._args["key"]}.')

def left450(s):
    other = s.root.right
    return f'{s.key} is smaller than {s.root.val}, so it can only be on the left.' + (f' The side under {other.val} is never opened.' if other else '')
def side450f(s):
    if s._branch: return f'{s.key} is larger than {s.root.val}, so it can only be on the right.'
    if s.key != s._args['key']: return f'This is the spare copy of {s.key}. As the smallest value of its subtree it has no left child, so removing it is easy.'
    return f'Neither smaller nor larger: this is the node holding {s.key}. It has ' + ('two children.' if s.root.left and s.root.right else 'at most one child.')
scene(450, 'fast', view=view450,
      plan=['Use the ordering to walk to the key', 'Two children? Find the next larger value', 'Copy that value over the key', 'Delete the spare copy or lone node'],
      intro=lambda s: f'The tree is ordered, so one comparison at each node says which single side can contain {s._args["key"]}. No other branch needs searching.',
      steps=[step('if key<root.val', plan=0, tone='info', where=set450('look', cond=lambda s: s._branch), title=lambda s: f'{s.key} < {s.root.val}: go left', say=left450),
             step('elif key>root.val', plan=0, tone=lambda s: 'info' if s._branch else 'good', where=set450('found'),
                  title=lambda s: f'{s.key} > {s.root.val}: go right' if s._branch else f'Found {s.key}', say=side450f)]
            + common450((1, 2, 3)),
      facts=lambda s: [('key', s.key if s._phase == 'step' else s._args['key'], 'bad')],
      outro=lambda s: f'{s._args["key"]} is deleted. The walk followed one path down, and the rest of the tree was never touched.')

# ---------------------------------------------------------------- 1584 Min Cost to Connect All Points
def cost1584(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])
def work1584(s, a, b):
    p, q = s._args['points'][a], s._args['points'][b]
    return f'{abs(p[0] - q[0])} + {abs(p[1] - q[1])} = {cost1584(p, q)}'
def plane1584(s, mark, lines):
    pts = s._args['points']
    return plane('Link cost = across + up/down', pts, names=[f'{chr(65 + i)} ({x}, {y})' for i, (x, y) in enumerate(pts)], mark=mark, lines=lines)
def named1584(s, *names):
    """Value cards that give the position and the letter drawn in the picture."""
    return [(k, f'{getattr(s, k)} ({chr(65 + getattr(s, k))})', 'info') for k in names]
def tag1584(a, b):
    return chr(65 + a) + chr(65 + b)
def seen1584(s):
    return [s] + list(history_c(s))
def view1584b(s):
    step_ = s._phase == 'step'
    took = [p._edge1584 for p in seen1584(s) if p._phase == 'step' and p._kind1584 == 'take']
    tried = {p._edge1584: p._kind1584 for p in seen1584(s) if p._phase == 'step' and p._kind1584 in ('take', 'skip')}
    lines = [(a, b, 'good', cost1584(s._args['points'][a], s._args['points'][b])) for a, b in took]
    mark = {i: 'done' for e in took for i in e}
    if step_ and s._kind1584 == 'skip':
        lines.append((s.a, s.b, 'bad', s.cost)); mark.update({s.a: 'bad', s.b: 'bad'})
    if step_ and s._kind1584 == 'take': mark.update({s.a: 'good', s.b: 'good'})
    if step_ and s._kind1584 == 'price':
        lines.append((s.a, s.b, 'active', s.cost)); mark.update({s.a: 'active', s.b: 'active'})
    edges = s.edges or []
    marks = {i: 'good' if tried.get((a, b)) == 'take' else 'bad' for i, (_, a, b) in enumerate(edges) if (a, b) in tried}
    if step_ and s._kind1584 == 'price': marks = {len(edges) - 1: 'active'}
    return [plane1584(s, mark, lines),
            chips('All pairs with their cost', [f'{tag1584(a, b)} {c}' for c, a, b in edges], mark=marks, empty='not priced yet')]
def kind1584(k):
    def where(s):
        s.__dict__.update(_kind1584=k, _edge1584=(s.a, s.b) if k != 'sort' else None)
        return k != 'skip' or not s._branch
    return where
def price1584(s):
    a, b = chr(65 + s.a), chr(65 + s.b)
    n = len(s._args['points'])
    total = n * (n - 1) // 2
    if len(s.edges) == 1: return f'First price every pair. {a} to {b} is across plus up or down.'
    if len(s.edges) == total: return f'{a}–{b} is the last of {total} pairs.'
    if s.b == s.a + 1: return f'Now pairs starting at {a}. This is pair {len(s.edges)} of {total}.'
    return f'{a} with {b}: pair {len(s.edges)} of {total}.'
def take1584(s):
    a, b = chr(65 + s.a), chr(65 + s.b)
    if s.used == 1: return f'{a}–{b} is the cheapest pair of all, so take it first.'
    if s.used == len(s._args['points']) - 1: return f'{a} and {b} are in separate groups. This fourth link joins everything, so we stop.'
    return f'{a} and {b} are not yet connected, so take this link.'
def skip1584(s):
    a, b = chr(65 + s.a), chr(65 + s.b)
    return f'{a} already reaches {b} through earlier links. Adding {a}–{b} only closes a loop, costing {s.cost} for nothing.'
scene(1584, 'brute', view=view1584b,
      plan=['Price every pair of points', 'Sort the pairs, cheapest first', 'Take only pairs joining two groups', 'Stop at points minus one links'],
      intro='Connect all points for the lowest total cost: price every link, then accept from cheapest up, skipping loops.',
      steps=[step('edges.append', plan=0, tone='info', where=kind1584('price'), title=lambda s: f'Price {tag1584(s.a, s.b)}: {s.cost}', calc=lambda s: work1584(s, s.a, s.b), say=price1584),
             step('edges.sort', plan=1, tone='info', where=kind1584('sort'), title=lambda s: f'{len(s.edges)} pairs, sorted by cost',
                  say='The cheapest links are now first. Consider them in order.'),
             step('used+=1', plan=2, tone='good', where=kind1584('take'), title=lambda s: f'Take {tag1584(s.a, s.b)} for {s.cost}', calc=lambda s: work1584(s, s.a, s.b), say=take1584),
             step('if root_a!=root_b', plan=2, tone='bad', where=kind1584('skip'), title=lambda s: f'Reject {tag1584(s.a, s.b)}: it makes a loop', say=skip1584)],
      gap=lambda s: f'{chr(65 + s.a)} has no later partner.' if any(h.startswith('for a in range(n)') for h, _ in s._gap) else '',
      routine={'while node!=parent': 'following parent links inside one group lookup; the step says whether the two points are already connected'},
      facts=lambda s: [('parent', 'hidden', 'alt'), ('total', s.total, 'good')] + ([] if s._phase != 'step' else [('cost', 'hidden', 'info')] if s._kind1584 == 'sort' else named1584(s, 'a', 'b')),
      outro=lambda s: f'Total {s._result} with {len(s._args["points"]) - 1} links. All {len(s.edges)} pairs were priced and sorted first, although only a few were used.')

def view1584f(s):
    n = len(s._args['points'])
    step_ = s._phase == 'step'
    used = set(s.used or ())
    cost = list(s.cost) if s.cost is not None else [0] + [float('inf')] * (n - 1)
    link = {}
    for p in reversed(seen1584(s)):
        if p._phase == 'step' and p._kind1584f == 'offer': link[p.neighbor] = p.node
    lines = [(link[v], v, 'good' if v in used else 'info', cost[v]) for v in link]
    mark = {v: 'good' for v in used}
    if step_: mark[s.node] = 'active'
    if step_ and s._kind1584f == 'offer': mark[s.neighbor] = 'info'
    if step_ and s._kind1584f == 'keep':
        mark[s.neighbor] = 'bad'
        lines.append((s.node, s.neighbor, 'bad', cost1584(s._args['points'][s.node], s._args['points'][s.neighbor])))
    return [plane1584(s, mark, lines),
            array('Cheapest link into each point', cost, heads=[chr(65 + i) for i in range(n)],
                  mark={**{v: 'good' for v in used}, **({s.neighbor: 'active' if s._kind1584f == 'offer' else 'bad'} if step_ and s._kind1584f in ('offer', 'keep') else {})})]
def pick1584(s):
    s.__dict__['_kind1584f'] = 'pick'
    return True
def offer1584(s):
    old = s._prev.cost[s.neighbor]
    s.__dict__.update(_old1584=old, _kind1584f='offer' if s.cost[s.neighbor] < old else 'keep')
    return True
def say_pick1584(s):
    v = chr(65 + s.node)
    if s.node == 0: return 'Grow one cluster, starting at A, which costs nothing.'
    left = len(s._args['points']) - len(s.used)
    tail = f' {left} point{"s are" if left > 1 else " is"} still outside.' if left else ' Every point is now connected.'
    return f'Of all points outside the cluster, {v} is the cheapest to reach, at {s.cost[s.node]}. Connect it for good.' + tail
def title_offer1584(s):
    v = chr(65 + s.neighbor)
    if s.node == 0: return f'First offer for {v}: {s.cost[s.neighbor]}'
    return f'Better offer for {v}' if s._kind1584f == 'offer' else f'No better offer for {v}'
def say_offer1584(s):
    a, b = chr(65 + s.node), chr(65 + s.neighbor)
    new = cost1584(s._args['points'][s.node], s._args['points'][s.neighbor])
    if s.node == 0:
        if s.neighbor == 1: return f'Only A is inside, so {b} is reached from A.'
        return f'{b} had no offer yet: A gives {new}.'
    if s._kind1584f == 'offer': return f'{a} offers {b} {new}, beating {s._old1584}. Keep it.'
    return f'{a} offers {b} {new}, not below {s._old1584}. Keep the old.'
def gap1584(s):
    names = [chr(65 + v['neighbor']) for _, v in s._gap]
    return f'{listed_c(names)} {"is" if len(names) == 1 else "are"} already inside, so {"it gets" if len(names) == 1 else "they get"} no offer.'
scene(1584, 'fast', view=view1584f, start='for _ in',
      plan=['Keep each outside point\'s cheapest link', 'Connect the cheapest outside point', 'Let the new point improve the offers'],
      intro='Grow one cluster. For each outside point keep only its cheapest way in: no list of pairs.',
      steps=[step('total+=cost[node]', plan=1, tone='good', where=pick1584, title=lambda s: f'Connect {chr(65 + s.node)} for {s.cost[s.node]}', say=say_pick1584),
             step('cost[neighbor]=min', plan=2, tone=lambda s: 'info' if s._kind1584f == 'offer' else 'bad', where=offer1584,
                  title=title_offer1584, calc=lambda s: work1584(s, s.node, s.neighbor), say=say_offer1584)],
      gap=gap1584,
      facts=lambda s: [] if s._phase != 'step' else named1584(s, 'node') + ([('neighbor', 'hidden', 'info')] if s._kind1584f == 'pick' else named1584(s, 'neighbor')),
      outro=lambda s: f'Total {s._result}, the same minimum. Only one number per point was stored: no list of pairs and no sorting.')

# ---------------------------------------------------------------- 116 Populating Next Right Pointers
def view116(queued):
    def view(s):
        root = s._nodes[s._init.root.id]
        step_ = s._phase == 'step'
        cur = s.node if step_ else None
        marks, ptr = {}, []
        for n in nodes_c(root):
            if n.next is not None: marks[n.id] = 'done'; marks.setdefault(n.next.id, 'done')
        if step_:
            for n, tok in s._hot116(s): marks[n.id] = tok
            ptr = s._ptr116(s)
        if s._phase == 'end': marks = {n.id: 'good' for n in nodes_c(root)}
        out = [tree('Tree (dashed arrows = next links)', root, ptr=ptr, mark=marks, links=True)]
        if queued:
            out.append(queue('Queue of nodes still to process', list(s.queue or []) if s._phase != 'start' else [root], show=lambda n: n.val))
        return out
    return view
def hot116(hot, ptr):
    def where(s):
        s.__dict__.update(_hot116=hot, _ptr116=ptr)
        return True
    return where
level_of116 = {1: 1, 2: 2, 3: 2, 4: 3, 5: 3, 6: 3, 7: 3}
def link116b(s):
    a, b = s.previous, s.node
    if level_of116[a.val] == 2: return f'{a.val} came out of the queue just before {b.val}, on the same level, so {a.val} points to {b.val}.'
    if a.val == 5: return f'{a.val} and {b.val} have different parents. The queue does not care: they are neighbours on this level, so they are linked like any pair.'
    return f'{a.val} and {b.val} leave the queue one after the other, so {b.val} is the node to the right of {a.val}.'
def end116b(s):
    v = s.previous.val
    if v == 1: return 'The top level holds only the root. Nothing is to its right, so its link stays empty.'
    if v == 3: return f'That was all of level 2: the count taken at the start of the level says so. {v} is last, so its link stays empty.'
    return f'{v} is the last node of the bottom level. No children were queued, so the walk ends here.'
link_hot116 = hot116(lambda s: [(s.previous, 'info'), (s.node, 'active')], lambda s: [('previous', s.previous, 'info'), ('node', s.node, 'active')])
scene(116, 'brute', view=view116(True),
      plan=['Take one whole level from the queue', 'Link each node to the one taken after it', 'The last node of a level points nowhere', 'Children join the queue for the next level'],
      intro='Each node must point to its neighbour on the right. A level-by-level walk with a queue meets the neighbours one after the other.',
      steps=[step('previous=node', plan=0, tone='info', where=lambda s: s.node.val in (1, 2, 4) and hot116(lambda s: [(s.node, 'active')], lambda s: [('first', s.node, 'active')])(s),
                  title=lambda s: f'{s.node.val} starts level {level_of116[s.node.val]}',
                  say=lambda s: f'{s.node.val} comes out first on level {level_of116[s.node.val]}. No one is on its left, so just remember it while its children wait in the queue.' if s.node.val != 4 else f'{s.node.val} opens the bottom level. It has no one on its left to link from: it waits for the next node out of the queue.'),
             step('previous.next=node', plan=1, tone='good', where=link_hot116, title=lambda s: f'Link {s.previous.val} → {s.node.val}', say=link116b),
             step('previous.next=None', plan=2, tone='move', where=hot116(lambda s: [(s.previous, 'active')], lambda s: [('previous', s.previous, 'active')]),
                  title=lambda s: f'{s.previous.val} ends its level', say=end116b)],
      outro='All levels are linked. It works for any tree, but the queue has to hold a whole level at once, up to about half of all nodes.')

def sib116(s):
    n = s.node
    if n.val == 1: return f'Two children of one parent are easy: the left child points to the right child. So {n.left.val} points to {n.right.val}.'
    return f'Same parent again: {n.left.val} points to its sibling {n.right.val}.'
def cross116(s):
    n = s.node
    return f'{n.right.val} and {n.next.left.val} have different parents. But {n.val} already points to {n.next.val}, so that link leads straight across.'
def along116(s):
    return f'The link made one level up now works as a road: move from {s._nodes[s._prev._at116].val} to {s.node.val} without any queue.'
def mark116(s):
    s.__dict__['_at116'] = s.node.id if s.node is not None else None
    return True
def both116(hot, ptr):
    inner = hot116(hot, ptr)
    return lambda s: mark116(s) and inner(s)
scene(116, 'fast', view=view116(False),
      plan=['Link the two children of each parent', 'Link across to the next parent', 'Follow next links along the level', 'Drop to the leftmost node below'],
      intro='Once a level is linked, it can be walked like a list. Use each finished level to link the level below it: no queue is needed.',
      steps=[step('node.left.next=node.right', plan=0, tone='good', where=both116(lambda s: [(s.node, 'alt'), (s.node.left, 'info'), (s.node.right, 'active')], lambda s: [('parent', s.node, 'alt')]),
                  title=lambda s: f'Link {s.node.left.val} → {s.node.right.val}', say=sib116),
             step('node.right.next=node.next.left', plan=1, tone='good', where=both116(lambda s: [(s.node, 'alt'), (s.node.next, 'alt'), (s.node.right, 'info'), (s.node.next.left, 'active')], lambda s: [('parent', s.node, 'alt'), ('its next', s.node.next, 'alt')]),
                  title=lambda s: f'Link {s.node.right.val} → {s.node.next.left.val}', say=cross116),
             step('node=node.next', plan=2, tone='move', where=lambda s: s.node is not None and both116(lambda s: [(s.node, 'active')], lambda s: [('parent', s.node, 'active')])(s),
                  title=lambda s: f'Move along to {s.node.val}', say=along116),
             step('level=level.left', plan=3, tone='move', where=both116(lambda s: [(s.level, 'active')], lambda s: [('level', s.level, 'active')]),
                  title=lambda s: f'Go down to {s.level.val}',
                  say=lambda s: f'The level under {s._nodes[s._init.root.id].val} is fully linked. Its first node, {s.level.val}, is where the next round of parents begins.' if s.level.left else f'{s.level.val} has no children, so there is no lower level left to link.')],
      outro='Every next link is set. Only two pointers were used, whatever the size of the tree, because the links already made replace the queue.')

# ---------------------------------------------------------------- 129 Sum Root to Leaf Numbers
def down129(s):
    return [c.args['node'] for c in lineage_c(s) if c.name == 'visit' and c.args['node'] is not None] if s._phase == 'step' else []
def returned129(s):
    out = {c.args['node'].id: c.ret for c in s._calls if c.name == 'visit' and c.done and c.args['node'] is not None}
    if s._phase == 'step' and s._ret is not None: out[s._call.args['node'].id] = s._ret
    return out
def view129(carried_label, carried):
    def view(s):
        step_ = s._phase == 'step'
        cur = s.node if step_ else None
        on = down129(s)
        got = returned129(s._prev if s._phase == 'end' else s)
        sub = {}
        text = ''
        for n in on:
            text += str(n.val); sub[n.id] = carried(text)
        sub.update({i: f'gives {v}' for i, v in got.items()})
        marks = {**{i: 'done' for i in got}, **{n.id: 'info' for n in on if n.id not in got}}
        if cur: marks[cur.id] = 'good' if cur.id in got else 'active'
        numbers = [c.ret for c in s._calls if c.name == 'visit' and c.done and leaf_c(c.args['node'])]
        if step_ and s._ret is not None and leaf_c(s._call.args['node']): numbers.append(s._ret)
        if s._phase == 'end': numbers = [p._ret for p in reversed(list(history_c(s))) if p._ret is not None and leaf_c(p._call.args.get('node'))]
        return [tree(carried_label, s._init.root, ptr=[('here', cur, 'active')] if cur else [], mark=marks, sub=sub),
                chips('Numbers completed at leaves', numbers, mark={len(numbers) - 1: 'good'} if numbers and step_ and leaf_c(cur) else {}, empty='none yet')]
    return view
def combine129(s):
    n = s.node
    parts = [c for c in s._calls if c.name == 'visit' and c.parent == s._call.id and c.args['node'] is not None]
    if len(lineage_c(s)) == 2: return f'The left side holds {parts[0].ret} and the right side {parts[-1].ret}. Their total is the sum of every root-to-leaf number.'
    if len(parts) == 1: return f'{n.val} has one child, so it has nothing to add: it passes {parts[0].ret} up unchanged.'
    return f'Both leaves under {n.val} have reported. {n.val} adds {parts[0].ret} and {parts[1].ret} and passes the total up.'
def text129(s):
    n = s.node
    if len(s.path) == 1: return f'Each root-to-leaf path spells a number, digit by digit. Start the text with the root, "{n.val}".'
    return f'Glue the digit {n.val} onto the text "{s.path[:-1]}". This builds a new string of {len(s.path)} characters.'
def leaf129b(s):
    return f'{s.node.val} is a leaf, so "{s.path}" is a whole number. The text is now turned back into the number {s._ret}.'
scene(129, 'brute', view=view129('Text under each node, then what it gives back', lambda t: f'"{t}"'),
      plan=['Glue this digit onto the text', 'At a leaf, turn the text into a number', 'Otherwise add what the two children give'],
      intro='Each path from the root to a leaf spells a number. The direct way collects the digits as text and converts the text when a leaf is reached.',
      steps=[step('path+=str', plan=0, tone='info', where=lambda s: not leaf_c(s.node), title=lambda s: f'Text at {s.node.val} is "{s.path}"', say=text129),
             step('return int(path)', plan=1, tone='good', title=lambda s: f'Leaf {s.node.val} completes {s._ret}', calc=lambda s: f'"{s.path}" → {s._ret}', say=leaf129b),
             step('return visit(node.left,path)+', plan=2, tone='move', title=lambda s: f'Node {s.node.val} gives back {s._ret}', say=combine129)],
      outro=lambda s: f'The total is {s._result}. The answer is right, but every path was kept as text and read all over again at its leaf.')

def carry129(s):
    n = s.node
    if len(lineage_c(s)) == 2: return f'No text is needed. Carry the number itself: at the root it is just {n.val}.'
    before = s._call.args['total']
    return f'Appending a digit shifts the old number one place left. So {before} becomes {before * 10}, then {n.val} is added.'
def leaf129f(s):
    before = s._call.args['total']
    return f'{s.node.val} is a leaf. {before} × 10 + {s.node.val} gives {s.total}, a finished number, ready to return with no conversion.'
scene(129, 'fast', view=view129('Number carried to each node, then what it gives back', int),
      plan=['Carry the number: old × 10 + digit', 'At a leaf, return the number', 'Otherwise add what the two children give'],
      intro='Writing a digit after a number is just arithmetic: multiply by 10 and add. So the number itself can travel down the tree instead of a string.',
      steps=[step('total=total*10', plan=0, tone='info', where=lambda s: not leaf_c(s.node), title=lambda s: f'At {s.node.val} the number is {s.total}',
                  calc=lambda s: f'{s._call.args["total"]} × 10 + {s.node.val} = {s.total}', say=carry129),
             step('return total', plan=1, tone='good', title=lambda s: f'Leaf {s.node.val} completes {s._ret}',
                  calc=lambda s: f'{s._call.args["total"]} × 10 + {s.node.val} = {s._ret}', say=leaf129f),
             step('return visit(node.left,total)+', plan=2, tone='move', title=lambda s: f'Node {s.node.val} gives back {s._ret}', say=combine129)],
      outro=lambda s: f'The total is {s._result}. Each node did one multiplication and one addition, and no text was built or parsed.')

# ---------------------------------------------------------------- 337 House Robber III
example(337, {'root': [1, 2, 8, 6, 7, None, 3]}, 21)
def pair337(n):
    """(best taking n, best skipping n, chosen ids when taking, when skipping)."""
    if n is None: return 0, 0, [], []
    a, b = pair337(n.left), pair337(n.right)
    best = lambda r: (r[0], r[2]) if r[0] >= r[1] else (r[1], r[3])
    return n.val + a[1] + b[1], best(a)[0] + best(b)[0], [n.id] + a[3] + b[3], best(a)[1] + best(b)[1]
def chosen337(root):
    r = pair337(root)
    return r[2] if r[0] >= r[1] else r[3]
def calls337(s):
    out = {}
    for c in s._calls:
        n = c.args.get('root')
        if n is not None and c.done: out.setdefault(n.id, []).append(c.ret)
    if s._phase == 'step': out.setdefault(s._call.args['root'].id, []).append(s._ret)
    return out
def view337b(s):
    root = s._init.root
    got = calls337(s._prev if s._phase == 'end' else s)
    cur = s._call.args['root'] if s._phase == 'step' else None
    marks = {i: 'done' for i in got}
    if cur is not None: marks[cur.id] = 'active'
    if s._phase == 'end': marks = {i: 'good' for i in chosen337(root)}
    sub = {i: f'{v[-1]}' for i, v in got.items()}
    return [tree('Under each node: best loot from it downward', root, ptr=[('solving', cur, 'active')] if cur is not None else [], mark=marks, sub=sub)]
def say337b(s):
    n = s.root
    times = len(calls337(s)[n.id])
    if leaf_c(n):
        if times > 1: return f'{n.val} is asked for again, from a different caller, and it is worked out from scratch.'
        return f'A leaf has no one below it, so the best is simply to take its {n.val}.'
    word = f'Taking {n.val} allows only its grandchildren' if any(c and (c.left or c.right) for c in (n.left, n.right)) else f'Taking {n.val} rules out its children and it has no grandchildren'
    pick = 'take it' if s.take >= s.skip else 'leave it'
    return f'{word}: {s.take}. Leaving it keeps the best of each child: {s.skip}. So {pick}.'
scene(337, 'brute', view=view337b,
      plan=['Option 1: take this house plus its grandchildren', 'Option 2: skip it and take the best of its children', 'Keep the larger total'],
      intro='Each node is a house, and a house and its direct child cannot both be robbed. The direct way tries both choices at every node and recurses for each.',
      steps=[step('return max(take,skip)', plan=2, tone=lambda s: 'good' if s.take >= s.skip else 'move',
                  title=lambda s: f'House {s.root.val}: best is {s._ret}', calc=lambda s: f'max(take {s.take}, skip {s.skip}) = {s._ret}', say=say337b)],
      outro=lambda s: f'The most is {s._result} (green houses). There are {len(under_c(s._init.root))} houses, yet {len([c for c in s._calls if c.args.get("root") is not None])} subproblems were solved: lower houses are asked for by parent and grandparent.')

def view337f(s):
    root = s._init.root
    calls = [c for c in s._calls if c.name == 'visit' and c.args.get('node') is not None]
    got = {c.args['node'].id: c.ret for c in calls if c.done}
    cur = s.node if s._phase == 'step' else None
    if cur is not None: got[cur.id] = s._ret
    marks = {i: 'done' for i in got}
    if cur is not None:
        marks.update({c.id: 'info' for c in (cur.left, cur.right) if c is not None})
        marks[cur.id] = 'active'
    if s._phase == 'end':
        got = {c.args['node'].id: c.ret for c in calls}
        marks = {i: 'good' for i in chosen337(root)}
    return [tree('Under each node: (take it, skip it)', root, ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks, sub=got)]
def say337f(s):
    n = s.node
    if leaf_c(n): return f'A leaf reports two numbers: {n.val} if robbed, 0 if skipped. The parent can then choose without looking below again.'
    kids = [(c, pair337(c)) for c in (n.left, n.right) if c is not None]
    skips = ' + '.join(str(p[1]) for _, p in kids)
    bests = ' + '.join(str(max(p[0], p[1])) for _, p in kids)
    if len(kids) == 1: return f'Taking {n.val} forces its only child to be skipped: {n.val} + {skips} = {s.take}. Skipping {n.val} lets that child use its better number, {bests}.'
    return f'Taking {n.val} forces the children to be skipped: {n.val} + {skips} = {s.take}. Skipping it lets each child choose its better number: {bests} = {s.skip}.'
scene(337, 'fast', view=view337f,
      plan=['Ask each child for two numbers', 'Take this house: add the skip numbers', 'Skip it: add the better number of each child', 'Report both to the parent'],
      intro='The repeats come from asking the same house twice. Let each house answer both questions at once: the best if it is robbed, and the best if it is not.',
      steps=[step('return take,skip', plan=lambda s: 3 if leaf_c(s.node) else 2, tone='good', title=lambda s: f'House {s.node.val} reports ({s.take}, {s.skip})', say=say337f)],
      outro=lambda s: f'The most is {s._result} (green houses): the better of the two numbers at the root. Each house was solved once.')

# ---------------------------------------------------------------- 701 Insert into a Binary Search Tree
example(701, {'root': [8, 4, 12, 2, 6, None, 14], 'val': 5}, [8, 4, 12, 2, 6, None, 14, None, None, 5])
def fresh_c(s):
    old = set(under_c(s._init.root))
    return [n for i, n in s._nodes.items() if i not in old]
def path701(s):
    """Nodes compared so far, root first."""
    if s._phase == 'start': return []
    frames = [s] + list(history_c(s))
    out = []
    for p in reversed(frames):
        n = p._at701 if p._phase == 'step' else None
        if n is not None and n not in out: out.append(n)
    return out
def view701(s):
    root = s._nodes[s._init.root.id]
    step_ = s._phase == 'step'
    cur = s._nodes[s._at701] if step_ and s._at701 else None
    new = [n.id for n in fresh_c(s)]
    path = path701(s)
    compared = {p._at701 for p in [s] + list(history_c(s)) if p._phase == 'step' and p._cmp701}
    marks = {}
    for i in compared:
        n = s._nodes[i]
        other = n.right if s._args['val'] < n.val else n.left
        marks.update({j: 'dim' for j in under_c(other) if j not in new})
    marks.update({i: 'info' for i in path})
    if cur is not None: marks[cur.id] = 'active'
    marks.update({i: 'good' for i in new})
    attached = any(i in under_c(root) for i in new)
    return [tree('Search tree (faded = never needs a look)', root, roots=[root] + [n for n in fresh_c(s) if not attached],
                 ptr=[('here', cur, 'active')] if cur is not None else [], mark=marks)]
def at701(get, compare=False):
    def where(s):
        n = get(s)
        s.__dict__.update(_at701=n.id if n is not None else None, _cmp701=compare)
        return True
    return where
def side701(s, node):
    v = s.val
    return f'{v} is smaller than {node.val}, so it belongs somewhere on the left. Nothing on the right can change.' if v < node.val else f'{v} is larger than {node.val}, so it belongs on the right. The whole left side is out of the question.'
def down701b(s):
    n, v = s.root, s.val
    child = n.left if v < n.val else n.right
    way = 'left' if v < n.val else 'right'
    if len(lineage_c(s)) == 1: return side701(s, n) + f' Recurse into {child.val}.'
    if child is None: return f'{v} is {"smaller" if v < n.val else "larger"} than {n.val}, and there is no {way} child. The next call gets an empty spot, which is where {v} goes.'
    return f'{v} is {"smaller" if v < n.val else "larger"} than {n.val}: the same question one level down, now inside {child.val}.'
def back701(s):
    n = s.root
    child = n.left if s.val < n.val else n.right
    if child.val == s.val: return f'The new node comes back from the call, and {n.val} stores it as its {"left" if s.val < n.val else "right"} child. This link is the only real change.'
    return f'On the way back, {n.val} is given the same child {child.val} it already had. Harmless, but the write is not needed.'
scene(701, 'brute', view=view701,
      plan=['Compare the new value with this node', 'Smaller goes left, otherwise right', 'An empty spot becomes the new node', 'Hand each subtree back to its parent'],
      intro=lambda s: f'Insert {s._args["val"]} and keep the search tree rule: smaller values on the left, larger on the right. Recursion can follow that rule down to an empty spot.',
      steps=[step('if val<root.val', plan=1, tone='info', before=True, where=at701(lambda s: s.root, True), title=lambda s: f'Compare {s.val} with {s.root.val}',
                  calc=lambda s: f'{s.val} {"<" if s.val < s.root.val else ">"} {s.root.val}', say=down701b),
             step('return TreeNode', plan=2, tone='good', where=at701(lambda s: None), title=lambda s: f'Make a new node {s.val}',
                  say=lambda s: 'This spot is empty, so the search has arrived. A new leaf is created and returned to the caller.'),
             step('root.left=insertIntoBST', plan=3, tone='move', where=at701(lambda s: s.root), title=lambda s: f'{s.root.val} takes back its left side', say=back701),
             step('root.right=insertIntoBST', plan=3, tone='move', where=at701(lambda s: s.root), title=lambda s: f'{s.root.val} takes back its right side', say=back701)],
      facts=lambda s: [('val', s._args['val'], 'good')],
      outro=lambda s: f'{s._args["val"]} is now a leaf. Only one path was walked, but every node on it waited for its call to return and rewrote a link.')

def look701(s):
    n, v = s.node, s.val
    if n.val == s._init.root.val: return side701(s, n) + ' Start at the root and look that way.'
    child = n.left if v < n.val else n.right
    side = 'left' if v < n.val else 'right'
    return f'{v} {"<" if v < n.val else ">"} {n.val}, so the place is under its {side} child, {child.val}.'
def walk701(s):
    return f'The pointer now stands on {s.node.val}. The node it left is finished with: nothing about it has to be remembered.' if s.node.val != 6 else f'Down to {s.node.val}. There is no call to return from and no link above to rewrite.'
def put701(s):
    side = 'left' if s.val < s.node.val else 'right'
    return f'{s.val} is {"smaller" if side == "left" else "larger"} than {s.node.val} and the {side} side is empty. Hang the new leaf there and stop.'
scene(701, 'fast', view=view701, start='node=root',
      plan=['Compare the new value with this node', 'Child on that side? Move to it', 'No child there? Attach the new node'],
      intro=lambda s: f'Nothing above the empty spot changes, so there is no need to come back up. Walk down with one pointer and attach {s._args["val"]} where the walk ends.',
      steps=[step('if val<node.val', plan=0, tone='info', where=lambda s: (s.node.left if s.val < s.node.val else s.node.right) is not None and at701(lambda s: s.node, True)(s), title=lambda s: f'Compare {s.val} with {s.node.val}', before=True,
                  calc=lambda s: f'{s.val} {"<" if s.val < s.node.val else ">"} {s.node.val}', say=look701),
             step('node=node.left', plan=1, tone='move', where=at701(lambda s: s.node), title=lambda s: f'Step left to {s.node.val}', say=walk701),
             step('node=node.right', plan=1, tone='move', where=at701(lambda s: s.node), title=lambda s: f'Step right to {s.node.val}', say=walk701),
             step('node.left=TreeNode', plan=2, tone='good', where=at701(lambda s: s.node), title=lambda s: f'Attach {s.val} left of {s.node.val}', say=put701),
             step('node.right=TreeNode', plan=2, tone='good', where=at701(lambda s: s.node), title=lambda s: f'Attach {s.val} right of {s.node.val}', say=put701)],
      facts=lambda s: [('val', s._args['val'], 'good')],
      outro=lambda s: f'{s._args["val"]} was added with one walk down and one new link. No calls are stacked up and nothing else was rewritten.')

# ---------------------------------------------------------------- 310 Minimum Height Trees
example(310, {'n': 7, 'edges': [[0, 1], [1, 2], [2, 3], [3, 4], [1, 5], [2, 6]]}, [2])
POS310 = {0: (0, .1), 1: (.25, .5), 2: (.52, .5), 3: (.76, .5), 4: (1, .5), 5: (0, .9), 6: (.52, .95)}
def dist310(edges, start):
    d, q = {start: 0}, [start]
    for u in q:
        for a, b in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in d: d[y] = d[u] + 1; q.append(y)
    return d
def view310b(s):
    step_ = s._phase == 'step'
    heights = list(s.heights or [])
    mark, sub = {}, {}
    if step_ and s._kind310b == 'pop':
        d = dist310(s._args['edges'], s.start)
        sub = {v: f'{d[v]} away' if d[v] else 'root' for v in [*s.seen, *fresh310(s)]}
        mark = {**{v: 'done' for v in s.seen}, **{v: 'info' for v in [*(v for v, _ in s.queue), *fresh310(s)]}, s.node: 'active'}
    elif step_:
        d = dist310(s._args['edges'], s.start)
        sub = {v: f'{x} away' if x else 'root' for v, x in d.items()}
        mark = {s.start: 'active', **{v: 'bad' for v, x in d.items() if x == max(d.values())}}
    if s._phase == 'end': mark = {v: 'good' for v in s._result}
    return [graph('Tree of 7 vertices (blue = in the queue, red = farthest from the root tried)', range(s._args['n']), s._args['edges'], mark=mark, pos=POS310, sub=sub,
                  ptr=[] if not step_ else [('start', s.start, 'active')] if s._kind310b == 'height' or s.node == s.start else [('start', s.start, 'active'), ('node', s.node, 'active')]),
            array('Height when each vertex is the root', [heights[i] if i < len(heights) else None for i in range(s._args['n'])],
                  mark={len(heights) - 1: 'active'} if step_ and s._kind310b == 'height' else {i: 'good' for i in s._result} if s._phase == 'end' else {})]
def fresh310(s):
    return sorted({y for a, b in s._args['edges'] for x, y in ((a, b), (b, a)) if x == s.node and y not in s.seen})
def kind310b(k):
    def where(s):
        s.__dict__['_kind310b'] = k
        return k == 'height' or s.start == 0
    return where
def pop_say310(s):
    new, d = fresh310(s), s.depth
    if d == 0: return f'The {len(s._args["edges"])} edges are filed as neighbour lists. Try root {s.start} first: its neighbour {listed_c(new)} is 1 edge down and joins the queue.'
    if not new: return f'Vertex {s.node}, {d} edges down, has no unvisited neighbour, so the search goes no deeper here.'
    return f'Vertex {s.node} is {d} edge{"s" if d > 1 else ""} down. Its unvisited neighbour{"s" if len(new) > 1 else ""} {listed_c(new)} {"are" if len(new) > 1 else "is"} {d + 1} down and join{"" if len(new) > 1 else "s"} the queue.'
def gap310(s):
    if any(src.startswith('while queue') for src, _ in s._gap):
        return f'The search from vertex {s.start} takes all {s._args["n"]} vertices, as from 0.'
    p = s._prev
    old = [v['neighbor'] for _, v in s._gap if 'neighbor' in v and v['neighbor'] in p.seen]
    if not old: return f'the neighbours of vertex {p.node} are checked one at a time.'
    return f'looking around vertex {p.node}, {listed_c(old)} {"were" if len(old) > 1 else "was"} already reached.'
def say310b(s):
    d = dist310(s._args['edges'], s.start)
    far = sorted(v for v, x in d.items() if x == s.height)
    who = f'is vertex {far[0]}' if len(far) == 1 else f'are vertices {listed_c(far)}'
    if s.start == 0: return f'Hang the tree from {s.start} and measure outward, level by level. The farthest {who}, {s.height} edges down.'
    best = min(s.heights[:-1])
    if s.height < best: return f'From {s.start} the farthest {who}. Height {s.height} beats every root tried so far.'
    return f'From {s.start} the farthest {who}, so the height is {s.height}. The best so far stays {best}.'
scene(310, 'brute', view=view310b,
      plan=['Choose a root', 'Search outward to find its height', 'Keep the roots with the smallest height'],
      intro='Any vertex can be the root, and the height is the distance to the farthest vertex. The direct way measures that once for every possible root.',
      steps=[step('height=max(height,depth)', plan=1, tone='info', where=kind310b('pop'), title=lambda s: f'From 0: take vertex {s.node}', say=pop_say310),
             step('heights.append', plan=1, tone=lambda s: 'good' if s.height <= min(s.heights) else 'info', where=kind310b('height'), title=lambda s: f'Root {s.start}: height {s.height}', say=say310b)],
      gap=gap310,
      facts=lambda s: [('queue', count_c(len(s.queue) + len(fresh310(s))), 'alt'), ('seen', count_c(len(s.seen) + len(fresh310(s))), 'alt'), ('node', s.node, 'info')] if s._phase == 'step' and s._kind310b == 'pop' else [],
      routine={'for a,b in edges': 'filing edges into neighbour lists; the first step says so'},
      outro=lambda s: f'The smallest height is {max(dist310(s._args["edges"], s._result[0]).values())}, from vertex {listed_c(s._result)}. It needed {s._args["n"]} full searches of the tree.')

def removed310(s):
    return {p.leaf for p in [s] + list(history_c(s)) if p._phase == 'step' and p._kind310 == 'peel'}
def view310f(s):
    step_ = s._phase == 'step'
    gone = removed310(s._prev if s._phase == 'end' else s) if s._phase != 'start' else set()
    deg = list(s.degree) if s.degree is not None else [0] * s._args['n']
    leaves = list(s.leaves or [])
    mark = {v: 'dim' for v in gone}
    edge = {(a, b): 'dim' for a, b in s._args['edges'] if a in gone or b in gone}
    if s._phase != 'start':
        for v in leaves:
            if v not in gone: mark[v] = 'info'
    if step_ and s._kind310 == 'count':
        mark[s.a] = mark[s.b] = 'active'; edge[s.a, s.b] = 'active'
    if step_ and s._kind310 == 'peel':
        mark[s.leaf] = 'bad'; mark[s.neighbor] = 'active'; edge[s.leaf, s.neighbor] = 'bad'
    if s._phase == 'end': mark = {**{v: 'dim' for v in range(s._args['n'])}, **{v: 'good' for v in s._result}}
    return [graph('Beside each vertex: links it still has (blue = leaf)', range(s._args['n']), s._args['edges'], mark=mark, edge_mark=edge, pos=POS310,
                  sub={v: f'{deg[v]} counted' if s._phase == 'step' and s._kind310 == 'count' else f'{deg[v]} link' + ('' if deg[v] == 1 else 's') for v in range(s._args['n']) if v not in gone and s._phase != 'start'},
                  ptr=[('a', s.a, 'active'), ('b', s.b, 'active')] if step_ and s._kind310 == 'count' else [('leaf', s.leaf, 'bad'), ('neighbor', s.neighbor, 'active')] if step_ and s._kind310 == 'peel' else []),
            queue('Leaves waiting to be removed', leaves)]
def kind310(k):
    def where(s):
        s.__dict__['_kind310'] = k
        return True
    return where
def peel310(s):
    return s.neighbor not in removed310(s._prev) and (s.__dict__.update(_kind310='peel') or True)
def count310(s):
    a, b, m = s.a, s.b, len(s._args['edges'])
    i = s._args['edges'].index([a, b]) + 1
    if i == 1: return f'File edge {a}–{b} under both ends and add 1 to each link count. Every edge is counted this way.'
    if i == m: return f'{a}–{b} is the last of the {m} edges. Now every count is complete: vertex {a} has {s.degree[a]} and vertex {b} has {s.degree[b]}.'
    return f'Edge {a}–{b}: vertex {a} now has {s.degree[a]} link{"s" if s.degree[a] > 1 else ""}, vertex {b} has {s.degree[b]}.'
def round310(s):
    ls = list(s.leaves)
    if s.remaining + s.layer == s._args['n']: return f'{listed_c(ls)} have only one link each. A leaf is a poor root: moving the root one step inward always shortens the far side. Peel them all.'
    return f'With the outer layer gone, {listed_c(ls)} are the new leaves. Peel this layer too.'
def peel_say310(s):
    v, n = s.leaf, s.neighbor
    d = s.degree[n]
    if d == 1: return f'Remove {v}. Its neighbour {n} is down to one link, so {n} becomes a leaf for the next round.'
    if d == 0: return f'Remove {v}. {n} has no links left: it is the last vertex standing.'
    return f'Remove {v}. Its neighbour {n} still has {d} links, so it stays inside the tree for now.'
scene(310, 'fast', view=view310f,
      plan=['Count the links of every vertex', 'Collect the leaves as one layer', 'Remove them and update neighbours', 'Stop when 1 or 2 vertices remain'],
      intro='The best root sits in the middle of the longest path. Instead of measuring from everywhere, strip leaves layer by layer until only the middle is left.',
      steps=[step('degree[b]+=1', plan=0, tone='info', where=kind310('count'), title=lambda s: f'Count edge {s.a}–{s.b}', say=count310),
             step('leaves=deque', plan=1, tone='info', where=kind310('leaves'), title=lambda s: f'First leaves: {listed_c(list(s.leaves))}',
                  say=lambda s: f'Vertices {listed_c(list(s.leaves))} ended with a count of exactly 1. Queue them together as the outermost layer.'),
             step('remaining-=layer', plan=1, tone='info', where=kind310('round'), title=lambda s: f'Peel a layer of {s.layer} leaves', calc=lambda s: f'{s.remaining + s.layer} vertices − {s.layer} = {s.remaining} will remain', say=round310),
             step('degree[neighbor]-=1', plan=2, tone='move', where=peel310, title=lambda s: f'Remove leaf {s.leaf}', say=peel_say310)],
      facts=lambda s: [('graph', 'hidden', 'alt')] + ({'peel': [('remaining', s.remaining, 'info'), ('leaf', s.leaf, 'bad'), ('neighbor', s.neighbor, 'info')], 'round': [('remaining', s.remaining, 'info'), ('layer', s.layer, 'info')]}.get(s._kind310, []) if s._phase == 'step' else []),
      gap=lambda s: f'The link count{"s" if len(s._gap) > 1 else ""} of {listed_c([v["neighbor"] for _, v in s._gap])}, already removed, {"are" if len(s._gap) > 1 else "is"} lowered too. That no longer matters.',
      outro=lambda s: f'Vertex {listed_c(s._result)} is the centre. Each vertex and edge was handled once, instead of once for every possible root.')

# ---------------------------------------------------------------- 752 Open the Lock
example(752, {'deadends': ['0009'], 'target': '0909'}, 2)
def turns_of_c(code):
    return [code[:i] + str((int(code[i]) + d) % 10) + code[i + 1:] for i in range(4) for d in (-1, 1)]
def turned_c(a, b):
    i = next(i for i in range(4) if a[i] != b[i])
    return i, 'up' if (int(a[i]) + 1) % 10 == int(b[i]) else 'down'
def wheels752(label, code, changed=None, token='active'):
    return array(label, list(code), heads=['wheel 1', 'wheel 2', 'wheel 3', 'wheel 4'], mark={changed: token} if changed is not None else {})
def pop752(s):
    s.__dict__['_pop752'] = (s.code, s.turns)
    return s.turns <= 1 or s.code == s._args['target']
def new752(s):
    blocked = set(s._args['deadends'])
    return [c for c in turns_of_c(s.code) if c not in s.seen and c not in blocked]
def view752b(s):
    step_ = s._phase == 'step'
    code = s.code if step_ else '0000' if s._phase == 'start' else s._args['target']
    near, marks = [], {}
    if step_ and code != s._args['target']:
        blocked = set(s._args['deadends'])
        near = turns_of_c(code)
        fresh = new752(s)
        marks = {i: 'bad' if c in blocked else 'good' if c in fresh else 'dim' for i, c in enumerate(near)}
    return [wheels752('Code taken from the queue', code),
            chips('8 neighbours: green new, faded seen, red deadend', near, mark=marks, empty='none expanded'),
            table('Codes discovered so far', ['turns from 0000', 'how many'], level_rows752(s))]
def depth752(blocked):
    depth, order = {'0000': 0}, ['0000']
    for code in order:
        if depth[code] > 3: break
        for c in turns_of_c(code):
            if c not in depth and c not in blocked: depth[c] = depth[code] + 1; order.append(c)
    return depth
def added752(s):
    return new752(s) if s._phase == 'step' and s.code != s._args['target'] else []
def found752(s):
    s = s._prev if s._phase == 'end' else s
    return set(s.seen or {'0000'}) | set(added752(s))
def level_rows752(s):
    d = depth752(set(s._args['deadends']))
    rows = {}
    for code in found752(s):
        rows[d[code]] = rows.get(d[code], 0) + 1
    return [[k, v] for k, v in sorted(rows.items())]
def say752b(s):
    code, t = s.code, s.turns
    if code == s._args['target']: return f'Code {len(s.seen) - len(s.queue)} out is the target: {t} turns, the fewest.'
    fresh = new752(s)
    if t == 0: return f'Turn one wheel one step, either way: 8 neighbours. All but the deadend are new and go into the queue.'
    i, way = turned_c('0000', code)
    found = f' One of them is the target {s._args["target"]}, but it must wait its turn in the queue.' if s._args['target'] in fresh else ''
    if found: return f'Wheel {i + 1} {way}: {code}. {len(fresh)} neighbours are new.' + found
    if len(fresh) == 7: return f'{code} is wheel {i + 1} turned {way}. Only the way back to 0000 is old, so 7 codes join the queue.'
    if len(fresh) == 1: return f'{code} is wheel {i + 1} turned {way}. Its neighbours are nearly all found already: just 1 is new.'
    return f'Now {code}: {len(fresh)} new codes. The rest were already reached through earlier one-turn codes.'
def gap752b(s):
    p = s._prev
    near, fresh = turns_of_c(p.code), new752(p)
    dead = sum(c in s._args['deadends'] for c in near)
    text = f'{p.code} tried its 8 turns one by one: {len(fresh)} new, {8 - len(fresh) - dead} seen, {dead} deadend.'
    more = sum(src.startswith('while queue') for src, _ in s._gap)
    added = len(s.seen) - len(p.seen) - len(new752(p))
    return text + (f' Then {more} more 2-turn codes added {added} codes; none of the {more} is {s._args["target"]}.' if more else '')
scene(752, 'brute', view=view752b, start='while queue',
      plan=['Take the oldest code from the queue', 'Turn each wheel up and down', 'Queue the codes not seen or blocked', 'First time the target comes out, stop'],
      intro=lambda s: f'Each code is a point, and one wheel turn is a step. Search outward from 0000, one turn at a time, until {s._args["target"]} appears.',
      steps=[step('code,turns=queue.popleft', plan=lambda s: 3 if s.code == s._args['target'] else 1, where=pop752, tone=lambda s: 'good' if s.code == s._args['target'] else 'info',
                  title=lambda s: f'{s.code}, {s.turns} turn' + ('' if s.turns == 1 else 's') + ' from 0000', say=say752b)],
      gap=gap752b,
      facts=lambda s: [('target', s._args['target'], 'good'), ('blocked', 'hidden', 'alt')] + ([('queue', count_c(len(s.queue) + len(added752(s))), 'alt'), ('seen', count_c(len(found752(s))), 'alt')] if s._phase == 'step' else []),
      outro=lambda s: f'{s._result} turns. The search spread in every direction from 0000 and discovered {len(s._prev.seen)} codes to find one only {s._result} turns away.')

def sides752(s):
    a, b = set(s.visited_front or ()), set(s.visited_back or ())
    if not a: a, b = {'0000'}, {s._args['target']}
    if s._phase == 'step' and s._kind752 == 'add': a.add(s.candidate)
    return (a, b) if '0000' in a else (b, a)
def view752f(s):
    step_ = s._phase == 'step'
    start, goal = sides752(s)
    cur, changed = '0000', None
    if step_ and s._kind752 in ('add', 'meet', 'skip'):
        cur = s.candidate; changed = turned_c(s.code, s.candidate)[0]
    elif step_: cur = next(iter(sorted(s.front)))
    elif s._phase == 'end': cur = s._prev.candidate
    order = lambda codes, seed: [seed] + sorted(codes - {seed})
    a, b = order(start, '0000'), order(goal, s._args['target'])
    hot = lambda codes: {codes.index(cur): 'good'} if s._phase == 'end' and cur in codes else {codes.index(s.candidate): 'good' if s._kind752 == 'meet' else 'active'} if step_ and s._kind752 in ('add', 'meet') and s.candidate in codes else {}
    return [wheels752('Code being looked at (colored = the wheel just turned)', cur, changed, 'good' if s._phase == 'end' or step_ and s._kind752 == 'meet' else 'bad' if step_ and s._kind752 == 'skip' else 'active'),
            chips('Reached from the start, 0000', a, mark=hot(a)),
            chips(f'Reached from the target, {s._args["target"]}', b, mark=hot(b))]
def kind752(k):
    def where(s):
        s.__dict__['_kind752'] = k
        return True
    return where
def add752(s):
    i, way = turned_c(s.code, s.candidate)
    start, _ = sides752(s)
    first = not any(p._phase == 'step' and p._kind752 == 'add' for p in history_c(s))
    if first: return f'Start side first. Turning wheel {i + 1} of 0000 {way} gives {s.candidate}, a new code one turn from the start.'
    if s.code in start: return f'Turning wheel {i + 1} of {s.code} {way} adds {s.candidate} to the start side.'
    if not any(p._phase == 'step' and p._kind752 == 'add' and p.code == s.code for p in history_c(s)):
        return f'Now work back from the target: wheel {i + 1} {way} from {s.code} gives {s.candidate}, one turn from the goal.'
    return f'Wheel {i + 1} {way} from {s.code} adds {s.candidate} to the target side.'
def skip752(s):
    i, way = turned_c(s.code, s.candidate)
    start, goal = sides752(s)
    head = f'Turning wheel {i + 1} of {s.code} {way} gives {s.candidate}'
    if s.candidate in s._args['deadends']: return head + ', a deadend. It can never be entered, so it is dropped.'
    if s.candidate == '0000': return head + ', where the search began. Nothing new, so it is skipped.'
    if s.candidate == s._args['target']: return head + ', the target itself, already on this side. Skip it.'
    return head + ', which this side already holds. Keeping it again would only repeat work.'
def swap752(s):
    start, goal = sides752(s)
    return f'The start side now holds {len(s.back)} codes to expand and the target side only {len(s.front)}. Expanding the smaller side does less work.'
def meet752(s):
    return f'{s.candidate} was already reached from the start. The two searches touch: one turn on each side gives the answer, {s.turns + 1}.'
scene(752, 'fast', view=view752f, start='while front and back',
      plan=['Search from 0000 and from the target', 'Always expand the smaller side', 'Skip deadends and codes seen', 'Stop when the two sides touch'],
      intro='A search from one end grows about eight times with every turn. Two searches, one from each end, meet in the middle and each stays small.',
      steps=[step('following.add', plan=0, tone='info', where=kind752('add'), title=lambda s: f'Discover {s.candidate}', say=add752),
             step('if candidate in blocked or', plan=2, tone='bad', where=lambda s: kind752('skip')(s) and s._branch, title=lambda s: f'Skip {s.candidate}', say=skip752),
             step('front,back=back,front', plan=1, tone='move', where=kind752('swap'), title='Switch to the target side', say=swap752),
             step('return turns+1', plan=3, tone='good', before=True, where=kind752('meet'), title=lambda s: f'{s.candidate}: the searches meet', say=meet752)],
      facts=lambda s: [('back', 'hidden', 'alt'), ('front', 'hidden', 'alt')] + ([*[(k, f'{count_c(len(getattr(s, k)) + (k == "visited_front" and s._kind752 == "add"))}, {"start" if "0000" in getattr(s, k) else "target"} side', 'alt') for k in ('visited_front', 'visited_back')], ('candidate', s.candidate if s._kind752 != 'swap' else 'hidden', 'info'), ('following', count_c(len(s.following or ())), 'alt')] if s._phase == 'step' else []),
      outro=lambda s: f'{s._result} turns: the sides met at {s._prev.candidate} after holding only {sum(map(len, sides752(s)))} codes. A deeper target saves more.')

# ---------------------------------------------------------------- 797 All Paths From Source to Target
example(797, {'graph': [[1, 2], [3, 4], [3], [5], [], []]}, [[0, 1, 3, 5], [0, 2, 3, 5]])
POS797 = {0: (0, .55), 1: (.3, .25), 2: (.3, .9), 3: (.65, .55), 4: (.65, .05), 5: (1, .55)}
def graph797(s, path, cur, popped=False, ptr=None):
    g = s._args['graph']
    mark = {v: 'info' for v in path}
    if cur is not None: mark[cur] = 'dim' if popped else 'active'
    if cur == len(g) - 1 and not popped: mark[cur] = 'good'
    edges = [(a, b) for a, row in enumerate(g) for b in row]
    on = {(a, b): 'info' for a, b in zip(path, path[1:])}
    return graph('Directed graph: from 0 to the last vertex', range(len(g)), edges, directed=True, mark=mark, edge_mark=on, pos=POS797, height=220,
                 ptr=ptr if ptr is not None else [('here', cur, 'active')] if cur is not None else [], sub={0: 'start', len(g) - 1: 'target'})
def done797(s):
    return chips('Complete paths', [arrow_path_c(p) for p in s.answer or []], mark={len(s.answer) - 1: 'good'} if s.answer and s._phase == 'step' else {}, empty='none yet')
def view797b(s):
    step_ = s._phase == 'step'
    path = list(s.path or []) if step_ else []
    held = [arrow_path_c(path[:i + 1]) for i in range(len(path))]
    return [graph797(s, path, s.node if step_ else None), chips('Separate lists held by the open calls', held, mark={len(held) - 1: 'active'} if held else {}, empty='no call is open'), done797(s)]
def arrive797b(s):
    g, n = s._args['graph'], s.node
    if len(s.path) == 1: return 'Start at vertex 0 with a list holding only 0. Every call will get its own longer copy.'
    if n == len(g) - 1: return f'The list is copied again and ends at {n}, the target.'
    if not g[n]: return f'Vertex {n} has no way out and is not the target. This copy of the path is simply thrown away.'
    if len([p for p in history_c(s) if p._phase == 'step' and p.node == n]): return f'{n} was reached before, by another route. Its onward paths are explored all over again, because this route differs.'
    return f'Copy the path of {s.path[-2]} and add {n}. There {"are " + str(len(g[n])) + " ways" if len(g[n]) > 1 else "is only one way"} on from here.'
scene(797, 'brute', view=view797b,
      plan=['Copy the path and add this vertex', 'At the target, save the copy', 'Otherwise try every outgoing edge'],
      intro='Every route from the first vertex to the last is wanted. The graph has no cycles, so just follow each edge, giving every call its own copy of the path.',
      steps=[step('path=path+[node]', plan=0, tone=lambda s: 'bad' if not s._args['graph'][s.node] and s.node != len(s._args['graph']) - 1 else 'info',
                  title=lambda s: f'Arrive at {s.node}', say=arrive797b),
             step('answer.append', plan=1, tone='good', title=lambda s: f'Save path {len(s.answer)}',
                  say=lambda s: f'{arrow_path_c(s.path)} reaches the target, so this copy goes into the answer.')],
      facts=lambda s: [('answer', count_c(len(s.answer or [])), 'good')],
      outro=lambda s: f'{len(s._result)} paths. Every call copied its whole path first: {sum(len(c.args["path"]) + 1 for c in s._calls if c.name == "visit")} vertices were written to produce them.')

def view797f(s):
    step_ = s._phase == 'step'
    path = list(s.path or [0])
    popped = step_ and s._kind797 == 'pop'
    cur = (s.neighbor if popped else path[-1]) if step_ else None
    ptr = [] if not step_ else [('node', s.node, 'active')] if s._kind797 == 'save' else [('node', s.node, 'info'), ('neighbor', s.neighbor, 'active')]
    return [graph797(s, path, cur, popped, ptr), chips('One shared path list', path, mark={len(path) - 1: 'active'} if step_ and not popped else {}), done797(s)]
def kind797(k):
    def where(s):
        s.__dict__['_kind797'] = k
        return True
    return where
def push797(s):
    g, n = s._args['graph'], s.neighbor
    if n == len(g) - 1: return f'Add {n} to the end. It is the target.'
    if not g[n]: return f'Add {n}, then find that no edge leaves it. This is a dead end.'
    return f'Follow the edge from {s.path[-2]} to {n} by adding {n} to the same list.'
def pop797(s):
    g, n = s._args['graph'], s.neighbor
    if not g[n]: return f'Nothing leads on from {n}, so remove it. The list now ends at {s.path[-1]} again.'
    if n == len(g) - 1: return f'The saved copy is safe, so take {n} off the list and return to {s.path[-1]}.'
    return f'All edges out of {n} are tried. Removing it restores the path {arrow_path_c(s.path)} for the next choice.'
scene(797, 'fast', view=view797f, start='visit(0)',
      plan=['Extend the one shared path', 'At the target, save a copy', 'Undo the last vertex and try the next edge'],
      intro='Keep one list for the path being walked. Add a vertex when following an edge and remove it on the way back. Copy only when a path is complete.',
      steps=[step('path.append', plan=0, tone='info', where=kind797('push'), title=lambda s: f'Go to {s.neighbor}', say=push797),
             step('answer.append', plan=1, tone='good', where=kind797('save'), title=lambda s: f'Save path {len(s.answer)}',
                  say=lambda s: f'The list reads {arrow_path_c(s.path)}. It will keep changing, so store a copy of it.'),
             step('path.pop()', plan=2, tone='move', where=kind797('pop'), title=lambda s: f'Step back from {s.neighbor}', say=pop797)],
      facts=lambda s: [('answer', count_c(len(s.answer or [])), 'good')],
      outro=lambda s: f'{len(s._result)} paths, found with one working list. Copies were made only for the answers themselves.')

# ---------------------------------------------------------------- 947 Most Stones Removed
example(947, {'stones': [[0, 0], [0, 2], [1, 1], [2, 0], [2, 2]]}, 3)
def cell947(stones, i):
    return tuple(stones[i])
def board947(s, label, mark, arrows):
    stones = s._args['stones']
    rows = [['' for _ in range(1 + max(c for _, c in stones))] for _ in range(1 + max(r for r, _ in stones))]
    for i, (r, c) in enumerate(stones): rows[r][c] = chr(65 + i)
    return grid(label, rows, mark=mark, arrows=arrows, plain=True)
def name947(i): return chr(65 + i)
def named947(s, *names):
    """Value cards that give the position and the letter drawn on the board."""
    return [(k, f'{getattr(s, k)} ({name947(getattr(s, k))})', 'info') for k in names]
def shared947(s, a, b):
    p, q = s._args['stones'][a], s._args['stones'][b]
    return f'row {p[0]}' if p[0] == q[0] else f'column {p[1]}'
def view947b(s):
    stones = s._args['stones']
    step_ = s._phase == 'step'
    graph_ = s.graph or [[] for _ in stones]
    seen = set(s.seen or ())
    links = [(a, b) for a, row in enumerate(graph_) for b in row if a < b]
    mark = {cell947(stones, i): 'done' for i in seen}
    hot = None
    if step_ and s._kind947 == 'link': hot = (s.a, s.b); mark.update({cell947(stones, i): 'active' for i in hot})
    if step_ and s._kind947 == 'reach': mark[cell947(stones, s.neighbor)] = 'active'; hot = tuple(sorted((s.node, s.neighbor)))
    if step_ and s._kind947 == 'start': mark[cell947(stones, s.start)] = 'active'
    if step_ and s._kind947 == 'miss': mark.update({cell947(stones, i): 'bad' for i in (s.a, s.b)})
    if step_ and s._kind947 == 'pop': mark[cell947(stones, s.node)] = 'active'
    if s._phase == 'end':
        kept = {min(g) for g in groups947(stones)}
        mark = {cell947(stones, i): 'good' if i in kept else 'dim' for i in range(len(stones))}
    arrows = [(cell947(stones, a), cell947(stones, b), 'active' if (a, b) == hot else 'info') for a, b in links]
    return [board947(s, 'Stones on the board (lines = share a row or column)', mark, arrows),
            chips('Stones already visited', [name947(i) for i in sorted(seen)], empty='none yet')]
def groups947(stones):
    groups = []
    for i, (r, c) in enumerate(stones):
        hit = [g for g in groups if any(stones[j][0] == r or stones[j][1] == c for j in g)]
        merged = {i}.union(*hit) if hit else {i}
        groups = [g for g in groups if g not in hit] + [merged]
    return groups
def kind947(k):
    def where(s):
        s.__dict__['_kind947'] = k
        return True
    return where
def link947(s):
    a, b = s.a, s.b
    return f'Stones {name947(a)} and {name947(b)} are both in {shared947(s, a, b)}, so either could justify removing the other. Join them.'
def miss947(s):
    a, b = s.a, s.b
    p, q = s._args['stones'][a], s._args['stones'][b]
    return f'{name947(a)} sits in row {p[0]}, column {p[1]}; {name947(b)} in row {q[0]}, column {q[1]}. Neither matches, so no link.'
def pop_say947(s):
    near = s.graph[s.node]
    new = [name947(i) for i in near if i not in s.seen]
    links = listed_c([name947(i) for i in near])
    if not near: return f'{name947(s.node)} has no link at all, so its group is just this one stone.'
    if new: return f'{name947(s.node)} is linked to {links}. Of these, {listed_c(new)} {"have" if len(new) > 1 else "has"} not been visited yet.'
    return f'{name947(s.node)} is linked to {links}, both visited already, so it adds nobody to the group.'
def start947(s):
    if s.components == 1: return f'All sharing pairs are joined. Now walk the groups: begin at stone {name947(s.start)}. In a group, all stones but one can be removed.'
    return f'Stone {name947(s.start)} was not reached from earlier stones, so it starts group {s.components}.'
def reach947(s):
    return f'{name947(s.neighbor)} is linked to {name947(s.node)}, so it belongs to the same group and can be removed at some point.'
def gap947(s):
    p = s._prev
    old = [name947(v['neighbor']) for _, v in s._gap if 'neighbor' in v and v['neighbor'] in p.seen]
    starts = [name947(v['start']) for _, v in s._gap if 'start' in v]
    out = [f'Stone {name947(v["a"])} has no later stone to compare with.' for h, v in s._gap if h.startswith('for a in range(n)')]
    if old: out.append(f'{name947(p.node)} also links to {listed_c(old)}, already visited, so not added again.')
    if starts: out.append(f'{listed_c(starts)} already visited, so no new group starts there.')
    return ' '.join(out)
scene(947, 'brute', view=view947b,
      plan=['Compare every pair of stones', 'Join pairs sharing a row or column', 'Walk the links to find each group', 'Removable = stones − groups'],
      intro='A stone can be removed while another stone shares its row or column. The direct way: link every such pair, then see which stones hang together.',
      steps=[step('graph[b].append(a)', plan=1, tone='info', where=kind947('link'), title=lambda s: f'Join {name947(s.a)} and {name947(s.b)}', say=link947),
             step('if stones[a][0]==stones[b][0]', plan=0, tone='bad', where=lambda s: kind947('miss')(s) and not s._branch, title=lambda s: f'{name947(s.a)} and {name947(s.b)} share nothing', say=miss947),
             step('node=stack.pop()', plan=2, tone='info', where=kind947('pop'), title=lambda s: f'Look at the links of {name947(s.node)}', say=pop_say947),
             step('components+=1', plan=2, tone='move', where=kind947('start'), title=lambda s: f'Group {s.components} starts at {name947(s.start)}', say=start947),
             step('stack.append(neighbor)', plan=2, tone='good', where=kind947('reach'), title=lambda s: f'Reach stone {name947(s.neighbor)}', say=reach947)],
      gap=gap947,
      facts=lambda s: [] if s._phase != 'step' else named947(s, *{'link': ('a', 'b'), 'miss': ('a', 'b'), 'pop': ('start', 'node'), 'start': ('start',), 'reach': ('start', 'node', 'neighbor')}[s._kind947]),
      outro=lambda s: f'{len(groups947(s._args["stones"]))} groups keep one stone each, so {s._result} can go. But {len(s._args["stones"]) * (len(s._args["stones"]) - 1) // 2} pairs had to be compared to find the links.')

def view947f(s):
    stones = s._args['stones']
    step_ = s._phase == 'step'
    parent = list(s.parent or range(len(stones)))
    roots = [root1319(parent, i) for i in range(len(stones))]
    mark = {cell947(stones, i): 'info' for i in range(len(stones)) if roots.count(roots[i]) > 1}
    frames = ([s] if step_ else []) + list(history_c(s))
    arrows = [(cell947(stones, p._pair947[0]), cell947(stones, p._pair947[1]), 'info') for p in frames if p._phase == 'step' and p._kind947 == 'merge']
    done = s.index if step_ else None
    if step_:
        if s._kind947 == 'claim': mark[cell947(stones, s.index)] = 'active'
        else:
            tok = 'good' if s._kind947 == 'merge' else 'bad'
            for i in s._pair947: mark[cell947(stones, i)] = tok
    if s._phase == 'end':
        kept = {min(g) for g in groups947(stones)}
        mark = {cell947(stones, i): 'good' if i in kept else 'dim' for i in range(len(stones))}
    owners = {**{f'row {k}': name947(v) for k, v in (s.row_owner or {}).items()}, **{f'column {k}': name947(v) for k, v in (s.col_owner or {}).items()}}
    hit = {}
    if step_ and s._kind947 != 'claim': hit[s._line947] = 'good' if s._kind947 == 'merge' else 'bad'
    return [board947(s, 'Stones (lines = joins that changed a group)', mark, arrows),
            mapping('First stone seen in each line', owners, mark=hit)]
def union947(kind):
    def where(s):
        pair = None
        if s._phase == 'step' and s.index is not None:
            i = s.index
            r, c = s._args['stones'][i]
            owners = s.col_owner or {}
            first = not any(p._phase == 'step' and p.index == i and p._kind947 != 'claim' for p in history_c(s))
            row_shared = (s.row_owner or {}).get(r) not in (None, i)
            line, key = (f'row {r}', (s.row_owner or {}).get(r)) if row_shared and first else (f'column {c}', owners.get(c))
            pair = (i, key)
            s.__dict__.update(_pair947=pair, _line947=line)
        if kind == 'merge': s.__dict__['_kind947'] = 'merge'; return True
        s.__dict__['_kind947'] = 'same'
        return bool(s._branch)
    return where
def claim947(kind_of):
    def where(s):
        s.__dict__.update(_kind947='claim', _claim=kind_of)
        return True
    return where
def claim_say947(s):
    i, (r, c) = s.index, s._args['stones'][s.index]
    if s._claim == 'row':
        if i == 0: return f'Stone A is the first seen in row {r}. Remember it: later stones in this line only need to join this one stone.'
        return f'No stone seen before lies in row {r}. {name947(i)} becomes that row\'s contact.'
    return f'Column {c} is new too, so {name947(i)} is its contact. Nothing needs joining yet.' if c != 0 and i != 0 else f'{name947(i)} is also the first in column {c}.'
def merged947(s):
    i, j = s._pair947
    left = s.components
    return f'{name947(i)} shares {s._line947} with {name947(j)}, so their groups become one. {left} group{"s" if left > 1 else ""} remain.'
def same947(s):
    i, j = s._pair947
    return f'{name947(i)} meets {name947(j)} in {s._line947}, but they are already in one group through other stones. The count does not drop.'
scene(947, 'fast', view=view947f, start='for index,(row,col)',
      plan=['Give each row and column a first stone', 'Join each later stone to that one', 'Each real join lowers the group count', 'Removable = stones − groups'],
      intro='Join each stone to the first in its row and column. Follow parent links to the group leaders, then join the groups only if their leaders differ.',
      routine={'while node!=parent[node]': 'following parent arrows to the leaders before comparing groups; the diagrams show the resulting links'},
      facts=lambda s: named947(s, 'index') if s._phase == 'step' else [],
      steps=[step('else:row_owner[row]=index', plan=0, tone='info', where=claim947('row'), title=lambda s: f'{name947(s.index)} is first in row {s._args["stones"][s.index][0]}', say=claim_say947),
             step('else:col_owner[col]=index', plan=0, tone='info', where=claim947('col'), title=lambda s: f'{name947(s.index)} is first in column {s._args["stones"][s.index][1]}', say=claim_say947),
             step('components-=1', plan=2, tone='good', where=union947('merge'), title=lambda s: f'Join {name947(s._pair947[0])} with {name947(s._pair947[1])}', say=merged947),
             step('if a==b', plan=2, tone='bad', where=union947('same'), title=lambda s: f'{name947(s._pair947[0])} and {name947(s._pair947[1])} already joined', say=same947)],
      outro=lambda s: f'{s.components} groups remain, so {s._result} stones can be removed. Each stone was handled once, with no pairwise comparison.')

# ---------------------------------------------------------------- 1319 Number of Operations to Make Network Connected
example(1319, {'n': 6, 'connections': [[1, 3], [2, 3], [0, 1], [1, 2], [0, 2]]}, 2)
POS1319 = {0: (0, .1), 1: (.32, .1), 2: (0, .9), 3: (.32, .9), 4: (.7, .5), 5: (1, .5)}
def graph1319(s, mark, edge, label, ends=False):
    return graph(label, range(s._args['n']), s._args['connections'], mark=mark, edge_mark=edge, pos=POS1319, height=220,
                 ptr=[('a', s.a, 'active'), ('b', s.b, 'active')] if ends else [])
def groups1319(s):
    frames = [s] + list(history_c(s))
    out = []
    for p in reversed(frames):
        if p._phase == 'step' and p.component is not None:
            if p._kind1319 == 'new': out.append(set(p.component))
            elif out: out[-1] = set(p.component)
    return out
def view1319b(s):
    step_ = s._phase == 'step'
    groups = groups1319(s._prev if s._phase == 'end' else s)
    mark = {v: 'done' for g in groups for v in g}
    if step_ and groups: mark.update({v: 'info' for v in groups[-1]})
    edge = {}
    if step_ and s._kind1319 == 'add':
        edge[s.a, s.b] = 'active'; mark[s._new1319] = 'active'
    if step_ and s._kind1319 == 'skip': edge[s.a, s.b] = 'bad'
    return [graph1319(s, mark, edge, 'Computers and cables', bool(edge)),
            chips('Groups found so far', ['{' + ', '.join(map(str, sorted(g))) + '}' for g in groups], mark={len(groups) - 1: 'info'} if step_ else {}, empty='none yet')]
def new1319(s):
    s.__dict__['_kind1319'] = 'new'
    return True
def add1319(s):
    before = s._prev.component or set()
    new = sorted(set(s.component) - set(before))
    s.__dict__.update(_kind1319='add', _new1319=new[0])
    return True
def scans1319(s):
    return sum(p._phase == 'step' and p._kind1319 == 'again' and p.components == s.components for p in history_c(s)) + 1
def again1319(s):
    s.__dict__['_kind1319'] = 'again'
    return any(p._phase == 'step' and p.components == s.components and p._kind1319 in ('add', 'skip') for p in history_c(s))
def miss1319(s):
    s.__dict__['_kind1319'] = 'skip'
    return not s._branch
def say_miss1319(s):
    a, b, k, e = s.a, s.b, s.components, f'{s.a}–{s.b}'
    i = s._args['connections'].index([a, b])
    if k == 2:
        return (f'First cable, {e}: both ends were grouped long ago. It says nothing about computer 4.', f'{e} joins two members of group 1, so it cannot grow group 2.',
                f'{e} also stays inside group 1, away from computer 4.', f'{e} is old ground too: neither end is 4, and neither is still ungrouped.',
                f'{e} is the last cable. None of the five touched 4, so group 2 is computer 4 alone.')[i]
    if k == 3:
        return (f'The method does not know that 5 has no cable, so it reads {e} again: nothing.', f'{e} does not mention 5 either.',
                f'{e} is read once more, still with nothing for computer 5.', f'{e} does not reach 5.',
                f'{e} ends the list. Computer 5 has no cable at all, so its group stays a single computer.')[i]
    n = scans1319(s)
    if n == 2 and a in s.component and b in s.component:
        return {1: f'3 arrived a moment ago, so {e} now has both ends inside and adds nothing.', 2: f'{e} did its job on the first reading. Both ends are in.',
                3: f'{e} has already brought 2 in. Nothing new.', 4: f'{e} joins two members, so there is still nothing to add.'}[i]
    if n == 3:
        return (f'{e} added 3 on the last reading. Now it is spent.', f'{e} links two members. It was never needed to grow the group.',
                f'Third time over {e}, with nothing left to give.', f'{e} again: both ends are inside.',
                f'{e} closes the list without a change, so the re-reading for group 1 can finally stop.')[i]
    if a in s.component and b in s.component: return f'{a} and {b} are both in group {k} already, so cable {e} adds nothing on this first reading.'
    if a in s.remaining and b in s.remaining:
        return f'Neither {a} nor {b} is in the group yet, so cable {e} cannot bring anyone in for now.'
def say_new1319(s):
    k = s.components
    first = next(iter(s.component))
    if k == 1: return f'Start a group at computer {first}. Then read the cable list and pull in everything a cable connects to the group.'
    if len(s.remaining) == 0: return f'Computer {first} is the only one left, so it forms group {k} by itself.'
    return f'No cable reaches {first} from the earlier groups, so it starts group {k}.'
def say_add1319(s):
    old = s.a if s._new1319 == s.b else s.b
    return f'Cable {s.a}–{s.b} joins {s._new1319} to {old}, which is already in the group.'
scene(1319, 'brute', view=view1319b,
      plan=['Start a group at a computer not yet grouped', 'Add every computer a cable joins to it', 'Re-read the list until nothing is added', 'Count the groups'],
      intro='Each separate group needs one moved cable to join the rest. So the real task is to count the groups, provided there are enough cables at all.',
      steps=[step('components+=1', plan=0, tone='info', where=new1319, title=lambda s: f'Group {s.components} starts', say=say_new1319),
             step('remaining.remove(b)', plan=1, tone='good', where=add1319, title=lambda s: f'Add computer {s._new1319}', say=say_add1319),
             step('remaining.remove(a)', plan=1, tone='good', where=add1319, title=lambda s: f'Add computer {s._new1319}', say=say_add1319),
             step('elif b in component and a in remaining', plan=lambda s: 2 if scans1319(s) > 1 else 1, tone='bad', where=miss1319, title=lambda s: f'Cable {s.a}–{s.b} adds nothing', say=say_miss1319),
             step('changed=False', plan=2, tone='move', before=False, where=again1319, title='Scan the cables again',
                  say=lambda s: f'The group grew to {len(s.component)}, so a cable skipped earlier may now touch it. Read the whole list once more.')],
      facts=lambda s: [(k, getattr(s, k) if s._phase == 'step' and s._kind1319 in ('add', 'skip') else 'hidden', 'info') for k in ('a', 'b')],
      outro=lambda s: f'{len(groups1319(s._prev))} groups need {s._result} cables moved. Finding them meant re-reading the whole cable list again and again.')

def view1319f(s):
    step_ = s._phase == 'step'
    parent = list(s.parent or range(s._args['n']))
    roots = [root1319(parent, v) for v in range(s._args['n'])]
    mark = {v: 'info' for v in range(s._args['n']) if roots.count(roots[v]) > 1}
    done = [p for p in ([s] if step_ else []) + list(history_c(s)) if p._phase == 'step']
    edge = {(p.a, p.b): 'done' if p._merge1319 else 'bad' for p in done}
    if step_:
        edge[s.a, s.b] = 'good' if s._merge1319 else 'bad'
        mark[s.a] = mark[s.b] = 'good' if s._merge1319 else 'bad'
    groups = {}
    for v, r in enumerate(roots): groups.setdefault(r, []).append(v)
    return [graph1319(s, mark, edge, 'Cables (green = joins two groups, red = spare)', step_),
            array('Leader of each computer', roots, mark={v: 'good' for v in (s.a, s.b)} if step_ else {}),
            chips('Groups', ['{' + ', '.join(map(str, g)) + '}' for g in groups.values()])]
def union1319(flag):
    def where(s):
        s.__dict__['_merge1319'] = flag
        return flag or s.root_a == s.root_b
    return where
def merge_say1319(s):
    a, b = s.a, s.b
    if s.components == s._args['n'] - 1: return f'{a} and {b} have different leaders, so this cable really connects something. Point one leader at the other: one group fewer.'
    return f'{a} and {b} were in different groups, so the two groups become one under leader {root1319(s.parent, a)}.'
def spare_say1319(s):
    return f'{s.a} and {s.b} already share leader {s.root_a}. Other cables connect them, so this one is spare and could be moved.'
scene(1319, 'fast', view=view1319f, start='for a,b in connections',
      plan=['Every computer starts as its own group', 'For each cable, compare the two leaders', 'Different? Merge the groups', 'Answer: number of groups − 1'],
      intro=lambda s: f'{len(s._args["connections"])} cables are at least {s._args["n"] - 1}, so enough exist. Count groups in one pass: give each group a leader and merge groups as cables are read.',
      steps=[step('components-=1', plan=2, tone='good', where=union1319(True), title=lambda s: f'Cable {s.a}–{s.b} merges two groups', say=merge_say1319),
             step('if root_a!=root_b', plan=1, tone='bad', where=union1319(False), title=lambda s: f'Cable {s.a}–{s.b} is spare', say=spare_say1319)],
      routine={'while node!=parent': 'following parent links inside one group lookup; the step names the leader found'},
      outro=lambda s: f'{s.components} groups remain, so {s._result} spare cables must be moved. Each cable was read once.')

# ---------------------------------------------------------------- 332 Reconstruct Itinerary
example(332, {'tickets': [['JFK', 'NRT'], ['ATL', 'JFK'], ['JFK', 'KUL'], ['NRT', 'JFK'], ['JFK', 'ATL']]}, ['JFK', 'ATL', 'JFK', 'NRT', 'JFK', 'KUL'])
POS332 = {'JFK': (.45, .5), 'ATL': (0, .5), 'NRT': (1, .08), 'KUL': (1, .92)}
def graph332(s, mark, edge, ptr=()):
    return graph('One-way tickets (start at JFK, use each once)', list(POS332), s._args['tickets'], directed=True, mark=mark, edge_mark=edge, pos=POS332, height=230, ptr=list(ptr))
def view332b(s):
    step_ = s._phase == 'step'
    path = list(s.path or ['JFK'])
    edge = {(a, b): 'done' for a, b in zip(path, path[1:])}
    mark = {}
    if step_ and s._kind332 == 'take': edge[path[-2], path[-1]] = 'active'; mark[path[-1]] = 'active'
    elif step_: edge[path[-1], s.target] = 'bad'; mark[s.target] = 'bad'; mark[path[-1]] = 'active'
    if s._phase == 'end': mark = {a: 'good' for a in POS332}
    return [graph332(s, mark, edge, [('airport', s.airport, 'info'), ('target', s.target, 'active')] if step_ else ()), chips('Itinerary being tried', path, mark={len(path) - 1: 'active'} if step_ else {})]
def kind332(k):
    def where(s):
        s.__dict__['_kind332'] = k
        return True
    return where
def take332(s):
    here, there = s.path[-2], s.path[-1]
    n = len(s.path) - 1
    choices = sorted({b for i, (a, b) in enumerate(s.ordered) if a == here and (not s.used[i] or i == s.index)})
    if n == 1: return f'From JFK the choices are {listed_c(choices)}. Take the alphabetically first, {there}, because the smallest itinerary is wanted.'
    if n == len(s._args['tickets']): return f'{here} → {there} is ticket number {n}, the last one. Every ticket is used, so this itinerary is valid.'
    if len(choices) == 1: return f'From {here} the only unused ticket goes to {there}.'
    if any(p._phase == 'step' and p._kind332 == 'undo' for p in history_c(s)): return f'With {here} → KUL put back, try the next destination in order, {there}.'
    return f'From {here}, take {there}: the earliest of {listed_c(choices)}.'
def gap332(s):
    names = list(dict.fromkeys(f'{v["source"]} → {v["target"]}' for _, v in s._gap))
    who = listed_c(names) if len(names) <= 3 else f'{len(names)} different tickets'
    if s._kind332 == 'undo': return f'From {s.target} all {len(s._args["tickets"])} tickets are checked, and none unused starts there.'
    return f'{who} passed over: already used, or not leaving from {s.path[-2]}.'
scene(332, 'brute', view=view332b, start='visit("JFK")',
      plan=['Try the earliest unused ticket from here', 'Stuck with tickets left? Give it back', 'Stop when every ticket is used'],
      intro='Use every ticket exactly once, starting at JFK, and prefer the alphabetically smallest trip. The direct way: try tickets in that order and back up when stuck.',
      steps=[step('path.append', plan=lambda s: 2 if len(s.path) - 1 == len(s._args['tickets']) else 0, tone='info', where=kind332('take'), title=lambda s: f'Fly {s.path[-2]} → {s.path[-1]}', say=take332),
             step('path.pop()', plan=1, tone='bad', where=kind332('undo'), title=lambda s: f'Dead end at {s.target}: undo',
                  say=lambda s: f'{s.target} has no ticket out, yet only {len(s.path)} of {len(s._args["tickets"])} tickets had been used. Put back {s.path[-1]} → {s.target} and try another.')],
      gap=gap332,
      facts=lambda s: [('ordered', 'hidden', 'alt'), ('source', 'hidden', 'info'), ('index', 'hidden', 'info'), ('target', s.target if s._phase == 'step' else 'hidden', 'info'), ('used', f'{len(s.path or [0]) - 1} of {len(s._args["tickets"])} true', 'alt')],
      outro=lambda s: f'{arrow_path_c(s._result)}. Correct, but in a bad case the backtracking retries a huge number of ticket orders.')

def view332f(s):
    step_ = s._phase == 'step'
    stack_ = list(s.stack if s.stack is not None else ['JFK'])
    route = list(s.route or [])
    g = s.graph if s.graph is not None else {}
    left = [(a, b) for a, bs in g.items() for b in bs]
    edge = {} if s._phase == 'start' else {(a, b): 'dim' for a, b in s._args['tickets'] if (a, b) not in left}
    mark = {}
    if step_ and s._kind332 == 'fly': edge[stack_[-2], stack_[-1]] = 'active'; mark[stack_[-1]] = 'active'
    if step_ and s._kind332 == 'retire': mark[s.airport] = 'good'
    if s._phase == 'end': mark = {a: 'good' for a in POS332}; route = route[::-1]
    return [graph332(s, mark, edge, [('airport', s.airport, 'good')] if step_ and s._kind332 == 'retire' else ()),
            chips('Route, filled from the last stop backwards', route, mark={len(route) - 1: 'good'} if route and step_ and s._kind332 == 'retire' else {}, empty='nothing fixed yet'),
            stack('Flights in progress', stack_)]
def fly332(s):
    here, there = s.stack[-2], s.stack[-1]
    rest = list(reversed(s.graph.get(here, [])))
    if sum(map(len, s.graph.values())) == len(s._args['tickets']) - 1: return f'All {len(s._args["tickets"])} tickets are first filed by departure airport. From {here}, fly to the smallest destination, {there}, and cross that ticket off.'
    if s.route: return f'{here} still has an unused ticket, to {there}. Fly it now; this loop will slot in before the stops already fixed.'
    if not rest: return f'{here} has one ticket, to {there}. Fly it and cross it off.'
    return f'Fly the smallest destination from {here}, which is {there}, and cross that ticket off. It is never given back.'
def retire332(s):
    a = s.airport
    if not s.stack: return f'{a} has no tickets left and is the last on the stack. The route is complete, read in reverse.'
    if len(s.route) == 1: return f'{a} has no ticket out, so it can only be the final stop. Write it first, instead of backtracking.'
    return f'Nothing more leaves {a}, so it is fixed just before {s.route[-2]}. Then look at {s.stack[-1]} underneath.'
scene(332, 'fast', view=view332f, start='while stack',
      plan=['Fly the smallest unused ticket', 'No ticket left here? Fix this stop', 'Reverse the fixed stops at the end'],
      intro='A dead end need not be undone: an airport you cannot leave must come last. So fly greedily, and record each stop only once it has no tickets left.',
      steps=[step('stack.append(graph', plan=0, tone='info', where=kind332('fly'), title=lambda s: f'Fly {s.stack[-2]} → {s.stack[-1]}', say=fly332),
             step('route.append', plan=1, tone='good', where=kind332('retire'), title=lambda s: f'Fix {s.airport} into the route', say=retire332)],
      facts=lambda s: [('airport', 'hidden', 'info')] if s._phase == 'step' and s._kind332 == 'fly' else [],
      routine={'for source,target in sorted': 'filing tickets by departure airport; the first flight step says so'},
      outro=lambda s: f'Reversed, the stops read {arrow_path_c(s._result)}. Each ticket was flown exactly once, with no backtracking.')

# ---------------------------------------------------------------- 1293 Shortest Path in a Grid with Obstacles Elimination
example(1293, {'grid': [[0, 1, 0], [0, 0, 0], [0, 0, 1], [0, 1, 0]], 'k': 1}, 5)
STEPS1293 = ((-1, 0), (1, 0), (0, -1), (0, 1))
def pops1293(s):
    """States taken from the queue so far, oldest first."""
    frames = [s] + list(history_c(s))
    return [(p.row, p.col, p.remaining, p.steps) for p in reversed(frames) if p._phase == 'step']
def cell_c(r, c):
    return f'row {r}, col {c}'
def view1293(label, held):
    def view(s):
        g = s._args['grid']
        step_ = s._phase == 'step'
        have = held(s)
        rows = [[('■ ' if v else '') + ', '.join(map(str, have.get((r, c), []))) for c, v in enumerate(row)] for r, row in enumerate(g)]
        waiting = list(s.queue or []) if s._phase != 'start' else [(0, 0, s._args['k'], 0)]
        if step_ and not goal1293(s):
            before = held(s._prev) if s._prev is not None else {}
            now = held(s)
            added = moves1293(s, lambda r, c, left: left in now.get((r, c), []) and left not in before.get((r, c), []))[0]
            waiting += [(r, c, left, s.steps + 1) for r, c, left in added]
        mark = {(r, c): 'done' for r, c, _, _ in pops1293(s)}
        mark.update({(r, c): 'info' for r, c, _, _ in waiting})
        if step_: mark[s.row, s.col] = 'active'
        if s._phase == 'end': mark[len(g) - 1, len(g[0]) - 1] = 'good'
        return [grid(label, rows, mark=mark),
                queue('Queue: (row,col):removals left', waiting, show=lambda q: f'({q[0]},{q[1]}):{q[2]}')]
    return view
def moves1293(s, allowed):
    """What the four directions of the current state lead to: (queued, refused_wall, refused_seen)."""
    g, queued, walls, seen = s._args['grid'], [], 0, 0
    for dr, dc in STEPS1293:
        r, c = s.row + dr, s.col + dc
        if 0 <= r < len(g) and 0 <= c < len(g[0]):
            left = s.remaining - g[r][c]
            if left < 0: walls += 1
            elif allowed(r, c, left): queued.append((r, c, left))
            else: seen += 1
    return queued, walls, seen
def held1293b(s):
    """Every budget each cell has been queued with."""
    g, k = s._args['grid'], s._args['k']
    out, seen = {(0, 0): [k]}, {(0, 0, k)}
    for row, col, rem, _ in pops1293(s):
        if (row, col) == (len(g) - 1, len(g[0]) - 1): break
        for dr, dc in STEPS1293:
            r, c = row + dr, col + dc
            if 0 <= r < len(g) and 0 <= c < len(g[0]):
                left = rem - g[r][c]
                if left >= 0 and (r, c, left) not in seen:
                    seen.add((r, c, left)); out.setdefault((r, c), []).append(left)
    return out
def held1293f(s):
    out, g, k = {(0, 0): [s._args['k']]}, s._args['grid'], s._args['k']
    for row, col, rem, _ in pops1293(s):
        if (row, col) == (len(g) - 1, len(g[0]) - 1): break
        for dr, dc in STEPS1293:
            r, c = row + dr, col + dc
            if 0 <= r < len(g) and 0 <= c < len(g[0]):
                left = rem - g[r][c]
                if left >= 0 and left > out.get((r, c), [-1])[0]: out[r, c] = [left]
    return out
def goal1293(s):
    return (s.row, s.col) == (len(s._args['grid']) - 1, len(s._args['grid'][0]) - 1)
def told1293(queued):
    return listed_c([f'({r},{c})' for r, c, _ in queued])
def gap1293(held, why):
    def gap(s):
        p = s._prev
        g, groups = s._args['grid'], {}
        now, before = held(s), held(p._prev) if p._prev is not None else {}
        for name, (dr, dc) in zip(('up', 'down', 'left', 'right'), STEPS1293):
            r, c = p.row + dr, p.col + dc
            if not (0 <= r < len(g) and 0 <= c < len(g[0])): groups.setdefault('off grid', []).append(name); continue
            left = p.remaining - g[r][c]
            if left < 0: groups.setdefault('blocked', []).append(name)
            elif not (left in now.get((r, c), []) and left not in before.get((r, c), [])): groups.setdefault(why, []).append(name)
        if not groups: return f'All sides of ({p.row},{p.col}) were queued.'
        return f'From ({p.row},{p.col}): ' + '; '.join(f'{", ".join(v)} {k}' for k, v in groups.items()) + '.'
    return gap
def say1293b(s):
    if goal1293(s): return f'The bottom-right cell comes out of the queue after {s.steps} moves. States leave in order of moves, so this is the shortest.'
    if s.steps == 0: return f'Start top left with {s.remaining} removal. A search state is a cell plus the removals still unused.'
    before = held1293b(s._prev) if s._prev is not None else {}
    had = {(r, c, x) for (r, c), v in before.items() for x in v}
    queued, walls, seen = moves1293(s, lambda r, c, left: (r, c, left) not in had)
    if not queued: return f'From ({s.row},{s.col}) nothing new' + (': the wall cannot be removed.' if walls else ': all seen before.')
    weak = [(r, c) for r, c, left in queued if len(before.get((r, c), [])) > 0]
    extra = f' ({weak[0][0]},{weak[0][1]}) is queued again only because the number left differs.' if weak else ''
    return f'From ({s.row},{s.col}) queue {told1293(queued)}.' + extra
scene(1293, 'brute', view=view1293('■ = obstacle, number = removals left on arrival', held1293b), start='while queue',
      plan=['Take the oldest state: a cell and removals left', 'Try the four neighbours', 'An obstacle costs one removal', 'Queue each pair of cell and removals once'],
      intro=lambda s: f'Fewest moves to the bottom right, removing at most {s._args["k"]} obstacle. First idea: each cell and removal count is its own state.',
      steps=[step('row,col,remaining,steps=queue.popleft', plan=lambda s: 0 if s.steps == 0 or goal1293(s) else 1, tone=lambda s: 'good' if goal1293(s) else 'info',
                  title=lambda s: f'({s.row},{s.col}), {s.steps} move' + ('' if s.steps == 1 else 's') + f', {s.remaining} left', say=say1293b)],
      gap=gap1293(held1293b, 'recorded'),
      facts=lambda s: [('queue', count_c(len(s.queue) + sum(map(len, held1293b(s).values())) - len(s.visited)), 'alt'), ('visited', count_c(sum(map(len, held1293b(s).values()))), 'alt')] if s._phase == 'step' else [],
      outro=lambda s: f'{s._result} moves. But {len(s.visited)} states were queued for {len(s._args["grid"]) * len(s._args["grid"][0])} cells, many of them arrivals with less to spare.')

def say1293f(s):
    if goal1293(s): return f'The goal is taken from the queue after {s.steps} moves, the same shortest answer, with fewer states explored.'
    if s.steps == 0: return 'Remember one number per cell: the most removals anyone arrived with. Later, poorer arrivals cannot help.'
    before = held1293f(s._prev) if s._prev is not None else {}
    queued, walls, seen = moves1293(s, lambda r, c, left: left > before.get((r, c), [-1])[0])
    g = s._args['grid']
    worse = []
    for dr, dc in STEPS1293:
        r, c = s.row + dr, s.col + dc
        if 0 <= r < len(g) and 0 <= c < len(g[0]) and (r, c) in before and 0 <= s.remaining - g[r][c] < before[r, c][0]: worse.append((r, c, s.remaining - g[r][c], before[r, c][0]))
    if worse:
        r, c, new, old = worse[0]
        return f'({r},{c}) was reached earlier with {old} left. Arriving now with {new} is later and poorer, so it is dropped.' + (f' Queue {told1293(queued)}.' if queued else '')
    better = [(r, c) for r, c, left in queued if (r, c) in before]
    if better: return f'({better[0][0]},{better[0][1]}) was seen with nothing to spare. This route keeps its removal, so the cell is worth queueing again.'
    if not queued: return f'No neighbour of ({s.row},{s.col}) gains anything, so this state ends here.'
    return f'({s.row},{s.col}) is the first to reach {told1293(queued)}.'
scene(1293, 'fast', view=view1293('■ = obstacle, number = most removals left on arrival', held1293f), start='while queue',
      plan=['Take the oldest state', 'Try the four neighbours', 'Queue a cell only with more removals than before', 'The first arrival at the goal wins'],
      intro='A later arrival at a cell, with no more removals left than an earlier one, can be thrown away.',
      steps=[step('row,col,remaining,steps=queue.popleft', plan=lambda s: 3 if goal1293(s) else 0 if s.steps == 0 else 2, tone=lambda s: 'good' if goal1293(s) else 'info',
                  title=lambda s: f'({s.row},{s.col}), {s.steps} move' + ('' if s.steps == 1 else 's') + f', {s.remaining} left', say=say1293f)],
      gap=gap1293(held1293f, 'no gain'),
      facts=lambda s: [('best', 'hidden', 'alt'), ('queue', count_c(len(s.queue) + (0 if goal1293(s) else len(moves1293(s, lambda r, c, left: left > held1293f(s._prev).get((r, c), [-1])[0])[0]))), 'alt')] if s._phase == 'step' else [('best', 'hidden', 'alt')],
      outro=lambda s: f'{s._result} moves, found while queueing fewer states: a cell returns to the queue only when it arrives with more removals to spare.')
