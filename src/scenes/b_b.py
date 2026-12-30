"""Sheet B, Group B."""
from scene import *

# Naming 'random' (always empty in these lists) reserves height for arrows that skip nodes.
ARCS = ('next', 'random')
def nullgap(s, row):
    """Blank captions that push pointer names below the small "None" drawn under a cut arrow."""
    return {n: '\u00a0' for n in row[:-1] if s._nodes.get(n.id, n).next is None}

# ---------------------------------------------------------------- 21 Merge Two Sorted Lists
def view(s):
    a, b = chain(s._init.list1), chain(s._init.list2)
    nodes = s.nodes or []
    i = s.index
    ptr, mark = [], {}
    if s._phase == 'end':
        ptr = [('head', s._ret, 'good')]
    elif i is not None:
        ptr = [('from', nodes[i], 'active'), ('to', nodes[i + 1], 'info')]
    elif s.head is not None and s.head in nodes:
        mark = {s.head: 'active'}
    return [linked('List 1 (top) and list 2 (bottom)', s, rows=[a, b], fields=ARCS, ptr=ptr, mark=mark),
            chips('References collected', [n.val for n in nodes], empty='none yet', mark={} if i is None or s._phase == 'end' else {i: 'active', i + 1: 'info'})]
ordered21 = lambda s: s._prev is not None and [n.id for n in s._prev.nodes] != [n.id for n in s.nodes]
scene(21, 'brute', view=view, start='nodes=[]',
      plan=['Collect every node from both lists', 'Sort the nodes by value', 'Relink them in sorted order'],
      intro='Both lists are sorted, and the goal is one sorted chain made from the same nodes. The blunt way ignores that they are already sorted: gather everything, sort, relink.',
      steps=[step('nodes.append(head)', plan=0, tone='info', title=lambda s: f'Collect node {s.head.val}',
                  say=lambda s: {1: 'Start with list 1. Only a reference is saved; no arrow changes yet.',
                                 2: 'Keep walking list 1 and saving each node.',
                                 3: 'That was the last node of list 1.',
                                 4: 'Now list 2. Its values are dumped after list 1, even though they belong between them.',
                                 5: 'The second node of list 2 joins the pile.',
                                 6: 'Every node from both lists is now in one pile.'}[len(s.nodes)]),
             step('nodes.sort', plan=1, tone='move', title='Sort the pile by value',
                  calc=lambda s: ', '.join(str(n.val) for n in s.nodes),
                  say='A general sort puts the pile in order. It works, but it rediscovers order that each list already had on its own.'),
             step('nodes[index].next=nodes[index+1]', plan=2, tone='move',
                  title=lambda s: f'Link {s.nodes[s.index].val} → {s.nodes[s.index + 1].val}',
                  say=lambda s: [f'The first {s.nodes[0].val} now points at the other {s.nodes[1].val}, which came from list 2.',
                                 f'The second {s.nodes[1].val} points at {s.nodes[2].val}, crossing back to list 1.',
                                 f'{s.nodes[2].val} is followed by {s.nodes[3].val}, taken from list 2.',
                                 f'{s.nodes[3].val} leads to {s.nodes[4].val}, the next value in the pile.',
                                 f'The last link joins the two nodes holding {s.nodes[5].val}.'][s.index])],
      facts=lambda s: [('nodes collected', len(s.nodes or []), 'info')],
      outro='The chain is sorted. Sorting cost n log n comparisons for n nodes and needed a second list of references, although both inputs arrived sorted.')

def parts21(s):
    if s.dummy is None: return [chain(s._init.list1), chain(s._init.list2), []]
    whole = chain(s.dummy)
    if s._phase == 'end' or s._done21: return [whole]
    done = whole[:whole.index(s.tail) + 1]
    have = {n.id for n in done}
    return [done, [n for n in chain(s.list1) if n.id not in have], [n for n in chain(s.list2) if n.id not in have]]
def view(s):
    s.__dict__['_done21'] = s._phase == 'step' and s.list1 is None or s._phase == 'step' and s.list2 is None
    rows = parts21(s)
    end = s._phase == 'end'
    attached = s._done21 and s.tail is not None and s.tail.next is not None
    ptr = [('head', s._ret, 'good')] if end else [('tail', s.tail, 'good')] + ([('rest', s.tail.next, 'info')] if attached else [('list 1', s.list1, 'active'), ('list 2', s.list2, 'alt')])
    mark = {n: 'done' for n in (chain(s.dummy)[1:] if end else chain(s.dummy)[1:chain(s.dummy).index(s.tail) + 1] if s.tail is not None else [])}
    return [linked('Top: merged so far. Below: what is left of each list', s, rows=rows, fields=ARCS, ptr=ptr, mark=mark)]
from1 = lambda s: s.tail in chain(s._init.list1)
def say21(s):
    took = s.tail.val
    other = (s.list2 if from1(s) else s.list1).val
    if took == other: return f'Both fronts are {took}. On a tie take list 1, which keeps equal values in their original order.'
    who = 'list 1' if from1(s) else 'list 2'
    text = f'{took} is the smaller front, so {who} supplies the next node. Nothing later in either sorted list can be smaller.'
    if (s.list1 if from1(s) else s.list2) is None: text = f'{took} < {other}, so take it. That empties {who}.'
    return text
scene(21, 'fast', view=view, start='while list1 and list2',
      plan=['Start a dummy node as the merged list', 'Append the smaller of the two front nodes', 'Attach whatever is left'],
      intro='Each list is sorted, so the smallest unused value is always at one of the two fronts. A dummy node gives the merged chain a fixed start.',
      steps=[step('tail=tail.next', plan=1, tone='move', title=lambda s: f'Take {s.tail.val} from list {1 if from1(s) else 2}',
                  calc=lambda s: f'fronts: {s.tail.val} and {(s.list2 if from1(s) else s.list1).val}', say=say21),
             step('tail.next=list1 or list2', plan=2, tone='good', title='One list is empty: attach the rest',
                  say=lambda s: f'The rest of {"list 1" if s.list1 else "list 2"} is already sorted and no smaller than {s.tail.val}. One arrow adds all of it.')],
      facts=lambda s: [('merged nodes', chain(s.dummy).index(s.tail) if s.tail is not None and s._phase == 'step' and s.list1 and s.list2 else None, 'good')],
      outro='Every node was looked at once and no node was copied: only arrows changed. That is n + m steps with constant extra space.')

# ---------------------------------------------------------------- 704 Binary Search
example(704, {'nums': [1, 3, 4, 6, 8, 9, 11, 14, 17], 'target': 9}, 5)
def view(s):
    nums = list(s.nums or []); i = s.index
    if s._phase == 'end': return [array('Sorted array', nums, ptr=[('found', s._result, 'good')], mark={s._result: 'good'})]
    if i is None: return [array('Sorted array', nums)]
    return [array('Sorted array', nums, ptr=[('now', i, 'good' if s._branch else 'active')],
                  mark={**{j: 'dim' for j in range(i)}, i: 'good' if s._branch else 'bad'})]
scene(704, 'brute', view=view, start='for index',
      plan=['Look at each position from the left', 'Stop when the value equals the target'],
      intro=lambda s: f'Find where {s.target} sits in a sorted array. The direct way reads values from the left until it appears.',
      steps=[step('if number==target', plan=lambda s: 1 if s._branch else 0, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{s.number} is the target' if s._branch else f'{s.number} is not {s.target}',
                  say=lambda s: f'Found at position {s.index}.' if s._branch else
                      ['Start at the far left.', f'{s.number} is too small. A scan learns only that this one position is wrong.',
                       'One more position ruled out, one at a time.', f'{s.number} < {s.target}, and sorted order says everything before it is smaller still. The scan never uses that.',
                       f'Still below {s.target}. Move right.'][min(s.index, 4)])],
      facts=lambda s: [('target', s.target, 'alt'), ('values checked', None if s.index is None else s.index + 1)],
      outro=lambda s: f'Position {s._result}. In the worst case every one of the n values is read; sorted order makes something far faster possible.')

def view(s):
    nums = list(s.nums or []); n = len(nums); l, r, mid = s.left, s.right, s.mid
    label = 'Shaded: positions that can still hold the target'
    if s._phase == 'end': return [array(label, nums, ptr=[('found', s._result, 'good')], mark={s._result: 'good'})]
    if l is None: return [array(label, nums)]
    hit = mid is not None and nums[mid] == s.target and s._sub == 'found'
    ptr = [('left', l, 'info'), ('right', r, 'alt')] + ([('mid', mid, 'good' if hit else 'active')] if mid is not None and l <= mid <= r else [])
    mark = {i: 'dim' for i in range(n) if i < l or i > r}
    if mid is not None and l <= mid <= r: mark[mid] = 'good' if hit else 'active'
    return [array(label, nums, ptr=ptr, window=(l, r, 'info'), mark=mark)]
scene(704, 'fast', view=view, start='while left<=right',
      plan=['Look at the middle of the live range', 'Too small: keep only the right side', 'Too big: keep only the left side', 'Equal: done'],
      intro=lambda s: f'Because the array is sorted, one look at the middle says which side {s.target} must be on. So each look can discard half.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', title=lambda s: f'Look at the middle: {s.nums[s.mid]}',
                  calc=lambda s: f'positions {s.left} to {s.right}, middle is {s.mid}',
                  say=lambda s: 'Only one value is left in range, so it is either the target or the target is absent.' if s.left == s.right else f'{s.right - s.left + 1} values are still possible. Testing the middle one splits them as evenly as it can.'),
             step('left=mid+1', plan=1, tone='move', title=lambda s: f'{s.nums[s.mid]} is too small: drop the left side', calc=lambda s: f'{s.nums[s.mid]} < {s.target}',
                  say=lambda s: f'Everything left of {s.nums[s.mid]} is even smaller, so none of it can be {s.target}. The range starts just after the middle.'),
             step('right=mid-1', plan=2, tone='move', title=lambda s: f'{s.nums[s.mid]} is too big: drop the right side', calc=lambda s: f'{s.nums[s.mid]} > {s.target}',
                  say=lambda s: f'Everything right of {s.nums[s.mid]} is even bigger, so the range ends just before the middle.'),
             step('return mid', before=True, plan=3, tone='good', expand=lambda s: ['found'], title=lambda s: f'{s.nums[s.mid]} is the target',
                  say=lambda s: f'Position {s.mid} is the answer. Only three values were ever read.')],
      facts=lambda s: [('target', s.target, 'alt'), ('still possible', s.right - s.left + 1 if s.left is not None else None, 'info')],
      outro=lambda s: f'Position {s._result}. The range halves every round, so even a million values need only about 20 looks.')

# ---------------------------------------------------------------- 160 Intersection of Two Linked Lists
def rows160(s):
    a, b = chain(s._init.headA), chain(s._init.headB)
    shared = {n.id for n in a}
    return [a, [n for n in b if n.id not in shared]]
def join160(s): return next(n for n in chain(s._init.headB) if n in chain(s._init.headA))
LABEL160 = 'List A (top) and list B (bottom) share a tail'
def view(s):
    a, b = s.a, s.b
    hit = s._phase == 'end' or (a is not None and b is not None and a == b)
    if s._phase == 'end': a = b = s._ret
    ptr = [('a', a, 'good' if hit else 'active'), ('b', b, 'good' if hit else 'alt')] if s._phase != 'start' else []
    return [linked(LABEL160, s, rows=rows160(s), fields=ARCS, ptr=ptr, mark={a: 'good'} if hit and a is not None else {})]
def pos160(s):
    return chain(s._init.headA).index(s.a) + 1, chain(s._init.headB).index(s.b) + 1
def say160(s):
    i, j = pos160(s)
    if s.a == s.b: return f'Node {i} of A and node {j} of B are one and the same object. From here on the lists are identical, so this is the join.'
    if s.a.val == s.b.val: return f'Both hold {s.a.val}, but they are two separate nodes (node {i} of A, node {j} of B). Equal values do not make an intersection.'
    if j == 1: return f'Fix node {i} of A and compare it with every node of B, starting from B\'s head.'
    return f'Node {i} of A against node {j} of B: different nodes.'
scene(160, 'brute', view=view, start='a=headA',
      plan=['Fix one node of list A', 'Compare it with every node of list B', 'The first identical node is the join'],
      intro='The two lists merge at some node and share everything after it. The task is to find that exact node. The direct way: for each node of A, search all of B.',
      steps=[step('if a is b', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: 'The same node: found the join' if s._branch else f'{s.a.val} and {s.b.val} are not the same node',
                  say=say160)],
      facts=lambda s: [('comparisons', (chain(s._init.headA).index(s.a) * len(chain(s._init.headB)) + chain(s._init.headB).index(s.b) + 1) if s.a is not None and s.b is not None else None, 'info')],
      outro=lambda s: f'The join is the node holding {s._result}. B was walked again for every node of A, so the work is about n × m.')

def view(s):
    a, b = s.a, s.b
    hit = s._phase == 'end' or (a is not None and a == b)
    if s._phase == 'end': a = b = s._ret
    tone = lambda t: 'good' if hit else t
    return [linked(LABEL160, s, rows=rows160(s), fields=ARCS, ptr=[('a', a, tone('active')), ('b', b, tone('alt'))], mark={a: 'good'} if hit and a is not None else {})]
def moves160(s): return s._prev.moves160 if s._prev is not None and s._prev.moves160 is not None else 0
def say160f(s):
    na, nb = s._prev.a, s._prev.b
    if s.a == s.b: return 'Both pointers have now travelled the same distance and stand on one node. That is the join.'
    if na is None: return 'a had run off the end, so it restarts at the head of B. It now walks the part it has not covered.'
    if nb is None: return 'b had run off the end, so it restarts at the head of A. After this switch both have the same distance left to the join.'
    if s.a is None: return 'a has walked all of list A. Next round it switches to B.'
    if s.b is None: return 'b has walked all of list B, which is longer. a already started on B.'
    ca, cb = chain(s._init.headA), chain(s._init.headB)
    if a_swapped160(s) and s.a.val == s.b.val: return f'Both show {s.a.val}, but these are two separate nodes. The next step takes both to the join.'
    if a_swapped160(s): return f'Each takes one more step on the other list: a is on {s.a.val}, b is on {s.b.val}.'
    return ['Both move one node each time. List B has more nodes before the join than list A, so they start out of step.',
            f'a is already inside the shared tail, on {s.a.val}, while b is still in the front part of B.',
            f'Now b reaches the shared tail on {s.b.val}, but a is one node ahead of it.',
            'They stay one node apart, so they cannot meet on this first trip.'][min(s._n - 1, 3)]
def a_swapped160(s): return any(c is None for c in history160(s))
def history160(s):
    out, p = [], s._prev
    while p is not None and p._phase != 'start':
        out.append(p.a); p = p._prev
    return out
def name160(n): return 'None' if n is None else n.val
scene(160, 'fast', view=view, start='while a is not b',
      plan=['Walk one pointer down each list', 'At the end, jump to the other head', 'They meet at the join, or both at None'],
      intro='The trouble is that the two front parts have different lengths. If each pointer walks its own list and then the other one, both cover the same total distance.',
      steps=[step('b=b.next if b else headA', plan=lambda s: 2 if s.a == s.b else 1 if s._prev.a is None or s._prev.b is None else 0,
                  tone=lambda s: 'good' if s.a == s.b else 'move',
                  title=lambda s: 'a and b meet' if s.a == s.b else 'a switches to list B' if s._prev.a is None else 'b switches to list A' if s._prev.b is None else f'Step: a → {name160(s.a)}, b → {name160(s.b)}',
                  say=say160f)],
      facts=lambda s: [('steps each', s._n if s._phase == 'step' else None, 'info'), ('length of A', len(chain(s._init.headA))), ('length of B', len(chain(s._init.headB)))],
      outro=lambda s: f'They met on the node holding {s._result}. Each walked at most both lists once: n + m steps, and no extra memory.')

# ---------------------------------------------------------------- 234 Palindrome Linked List
example(234, {'head': [1, 2, 3, 3, 2, 1]}, True)
def view(s):
    vals = s.values or []
    k = s._sub
    pair = {} if k is None else {k: 'info', len(vals) - 1 - k: 'alt'}
    return [linked('List', s, rows=[chain(s._init.head)], fields=ARCS, ptr=[('head', s.head, 'active')] if s._phase == 'step' and k is None else [],
                   mark={n: 'done' for n in chain(s._init.head)[:len(vals)]} if s._phase == 'step' and k is None else {}),
            array('Values copied out', vals, index=False, mark=pair)]
scene(234, 'brute', view=view, start='values=[]',
      plan=['Copy every value into an array', 'Compare mirror-image positions'],
      intro='A palindrome reads the same both ways, but a linked list can only be walked forward. The direct way: copy the values out, where both ends are reachable.',
      steps=[step('values.append(head.val)', plan=0, tone='info', title=lambda s: f'Copy value {s.head.val}',
                  say=lambda s: ['The first value goes into the array.', 'Walk on and copy the next value.', 'The third value: the array now holds the first half.',
                                 'Copying continues into the second half.', 'One value is left after this one.', 'The last value: the whole list is now in the array.'][len(s.values) - 1]),
             step('return values==values[::-1]', before=True, plan=1, expand=lambda s: range(len(s.values) // 2),
                  tone='good', title=lambda s: f'Outer pair {s._sub + 1}: {s.values[s._sub]} and {s.values[-1 - s._sub]}',
                  calc=lambda s: f'{s.values[s._sub]} = {s.values[-1 - s._sub]}',
                  say=lambda s: ['The first and last values agree.', 'One step in from both ends: they agree too.', 'The two middle values agree, so every mirror pair matches.'][s._sub])],
      facts=lambda s: [('values copied', len(s.values or []), 'info')],
      outro=lambda s: f'Every mirror pair matched, so the answer is {s._result}. It took an extra array as long as the list.')

def restore234(s):
    n = s.previous
    if n.next is None: return f'Restoring starts at {n.val}, the original tail: it points at nothing again.'
    if s.node is None: return f'The node holding {n.val} points at the node holding {n.next.val} again. The half is back in its original order.'
    return f'{n.val} points at {n.next.val} again, as it did before the check.'
calls234 = lambda s: sum(c.name == 'reverse' for c in s._calls)
def comparing234(s): return s.left is not None
def view(s):
    row = chain(s._init.head)
    end = s._phase == 'end'
    rev = s._call is not None and s._call.name == 'reverse' and s._phase == 'step'
    if end or (s.answer is not None and not comparing234(s)): ptr, mark = [], {}
    if rev:
        ptr = [('prev', s.previous, 'good'), ('curr', s.node, 'active')]
        mark = {n: 'info' for n in chain(s.previous)}
    elif end or calls234(s) > 1:
        ptr, mark = [], {n: 'done' for n in row}
    elif comparing234(s):
        ptr = [('left', s.left, 'info'), ('right', s.right, 'alt')]
        mark = {s.left: 'good' if s.left.val == s.right.val else 'bad', s.right: 'good' if s.left.val == s.right.val else 'bad'}
    else:
        ptr, mark = [('slow', s.slow, 'good'), ('fast', s.fast, 'active')], {}
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr, mark=mark, sub=nullgap(s, row), none={'curr': 'right', 'prev': 'left'})]
scene(234, 'fast', view=view, start='while fast.next',
      plan=['Find the middle with slow and fast', 'Reverse the second half', 'Compare the two halves inward', 'Reverse back to restore the list'],
      intro='Comparing needs to walk the second half backwards. No array is needed if that half is turned around in place, so first find where it starts.',
      steps=[step('fast=fast.next.next', plan=0, tone='move', title=lambda s: f'slow to node {s.slow.val}, fast to node {s.fast.val}',
                  say=lambda s: 'fast moves two nodes while slow moves one, so slow will be halfway when fast reaches the end.' if s.fast.next and s.fast.next.next else
                      'fast cannot jump two more. slow stands on the last node of the first half.'),
             step('node=next_node', plan=lambda s: 1 if calls234(s) == 1 else 3, tone='move',
                  title=lambda s: f'Turn the arrow of {s.previous.val} ' + ('backwards' if calls234(s) == 1 else 'forward again'),
                  say=lambda s: restore234(s) if calls234(s) == 2 else 'This node will be the end of the reversed half, so it points to None.' if s.previous.next is None else
                      ('The last arrow is flipped. The second half can now be read from its far end.' if s.node is None else f'It now points back toward the node holding {s.previous.next.val}.')),
             step('if left.val!=right.val', plan=2, tone=lambda s: 'bad' if s._branch else 'good',
                  title=lambda s: f'Compare {s.left.val} with {s.right.val}',
                  calc=lambda s: f'{s.left.val} {"≠" if s._branch else "="} {s.right.val}',
                  say=lambda s: 'left starts at the head and right at the old tail, the two outermost values.' if s.left == s._init.head else
                      ('The second half has no node after this one, so this is the last pair to check.' if s.right.next is None else 'Both step inward and the values still agree.')),
             step('slow.next=reverse(second)', plan=3, tone='good', title='Join the two halves again',
                  say=lambda s: f'slow ends up pointing at {s.slow.next.val}, the start of the restored half. A check should not leave the caller\'s list damaged.')],
      outro=lambda s: f'Every pair matched, so the answer is {s._result}. One pass to the middle, one over each half, and no extra array.')

# ---------------------------------------------------------------- 24 Swap Nodes in Pairs
def view(s):
    row = chain(s._init.head)
    nodes = s.nodes or []
    i = s.index
    ptr, mark = [], {}
    if s._phase == 'end':
        row, ptr = chain(s._ret), [('head', s._ret, 'good')]
    elif i is not None and s._relink:
        ptr = [('from', nodes[i], 'active'), ('to', nodes[i + 1], 'info')]
    elif i is None and s.head is not None and nodes:
        ptr = [('saving', s.head, 'active')]
    swapped = {} if i is None or s._relink or s._phase == 'end' else {i: 'good', i + 1: 'good'}
    linkmark = {i: 'active', i + 1: 'info'} if i is not None and s._relink and s._phase != 'end' else {}
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr, mark=mark),
            chips('Saved references, in array order', [n.val for n in nodes], mark={**swapped, **linkmark}, empty='none yet')]
def relinking24(s):
    s.__dict__['_relink'] = True
    return True
scene(24, 'brute', view=view, start='nodes=[]',
      plan=['Save every node in an array', 'Swap neighbours inside the array', 'Relink nodes in the new order'],
      intro='Swapping nodes means rewiring arrows, which is easy to get wrong. The direct way: move the problem into an array, swap there, then rebuild the arrows.',
      steps=[step('nodes.append(head)', plan=0, tone='info', title=lambda s: f'Save node {s.head.val}',
                  say=lambda s: ['Save the first node. No arrow changes yet.', 'Save the second: it is the first node\'s partner.', 'The second pair begins.',
                                 'Its partner is saved.', 'One node is left over, with no partner.'][len(s.nodes) - 1]),
             step('nodes[index],nodes[index+1]=', plan=1, tone='move', title=lambda s: f'Swap {s.nodes[s.index + 1].val} and {s.nodes[s.index].val} in the array',
                  say=lambda s: 'Only the array changes. The arrows in the list still show the old order.' if s.index == 0 else 'The second pair trades places. The last node has no partner and stays.'),
             step('nodes[index].next=nodes[index+1]', plan=2, tone='move', where=relinking24,
                  title=lambda s: f'Link {s.nodes[s.index].val} → {s.nodes[s.index + 1].val}',
                  say=lambda s: ['The array order is now written into the arrows, starting with the new head.', 'This arrow closes the first pair and leads to the second.',
                                 'Inside the second pair the arrow now runs backwards.', 'The leftover node follows the second pair.'][s.index])],
      facts=lambda s: [('nodes saved', len(s.nodes or []), 'info')],
      outro='The pairs are swapped. It worked, but it stored a reference to every node, when each swap only ever involves two nodes and the one before them.')

def layout24(s):
    n = len(chain(s._init.head))
    now = chain(s.dummy)
    if len(now) == n + 1: return now
    head = now[:now.index(s.previous) + 1]
    return head + [x for x in chain(s._init.head) if x not in head]
def view(s):
    if s._phase == 'end': return [linked('List', s, rows=[chain(s._ret)], fields=ARCS, ptr=[('head', s._ret, 'good')])]
    inside = s.first is not None and s.previous != s.first
    ptr = [('prev', s.previous, 'good')] + ([('first', s.first, 'active'), ('second', s.second, 'alt')] if inside else [])
    mark = {n: 'done' for n in chain(s.dummy)[1:chain(s.dummy).index(s.previous) + 1]}
    return [linked('List', s, rows=[layout24(s)], fields=ARCS, ptr=ptr, mark=mark)]
scene(24, 'fast', view=view, start='while previous.next',
      plan=['Name the two nodes after prev', 'first takes over second\'s next', 'second points back to first', 'prev points at second, then moves on'],
      intro='Swapping one pair changes just three arrows: the two inside the pair and the one leading into it. A dummy node in front means even the first pair has a node before it.',
      steps=[step('second=first.next', plan=0, tone='info', title=lambda s: f'The next pair is {s.first.val} and {s.second.val}',
                  say=lambda s: f'prev is the node just before the pair. Its arrow must end up on {s.second.val}.'),
             step('first.next=second.next', plan=1, tone='move', title=lambda s: f'{s.first.val} skips ahead past {s.second.val}',
                  calc=lambda s: f'{s.first.val} → {s.first.next.val}',
                  say=lambda s: f'{s.first.val} will be second in the pair, so it must lead to whatever followed {s.second.val}. Do this first: {s.second.val}\'s arrow is about to change.'),
             step('second.next=first', plan=2, tone='move', title=lambda s: f'{s.second.val} points back to {s.first.val}',
                  calc=lambda s: f'{s.second.val} → {s.first.val}',
                  say=lambda s: f'The pair is now turned around, but prev still leads to {s.first.val}.'),
             step('previous.next=second', plan=3, tone='good', title=lambda s: f'{s.second.val} now leads the pair',
                  calc=lambda s: f'{"dummy" if s.previous == s.dummy else s.previous.val} → {s.second.val}',
                  say=lambda s: f'The third arrow finishes the swap: the list reads {s.second.val} then {s.first.val} here.'),
             step('previous=first', plan=3, tone='move', title=lambda s: f'prev moves to {s.previous.val}',
                  say=lambda s: 'Two more nodes follow, so another swap is possible.' if s.previous.next and s.previous.next.next else
                      f'Only {s.previous.next.val} remains after prev. A single node has no partner, so it stays.')],
      outro='Three arrow changes per pair and two or three named nodes at a time: one pass and constant extra space.')

# ---------------------------------------------------------------- 34 Find First and Last Position
example(34, {'nums': [2, 4, 6, 6, 6, 6, 9, 11, 13], 'target': 6}, [2, 5])
L34 = 'Sorted array'
def view(s):
    nums = list(s.nums or [])
    if s._phase == 'end':
        a, b = s._result
        return [array(L34, nums, ends=True, ptr=[('first', a, 'good'), ('last', b, 'good')], mark=span(a, b, 'good'))]
    i = s.index
    if i is None: return [array(L34, nums, ends=True)]
    return [array(L34, nums, ends=True, ptr=[('now', i, 'active')], mark={i: 'good' if s.number == s.target else 'bad', **({s.first: 'good'} if s.first is not None and s.first >= 0 else {})})]
def say34(s):
    if s.number == s.target:
        return f'First time {s.target} appears, so both ends start here.' if s.first == s.index else f'Another {s.target}: the last position slides right to {s.index}.'
    if s.first < 0: return ['Nothing found yet. Check the next value.', f'{s.number} is not the target either, so both answers stay at −1.'][s.index]
    return f'{s.number} is past the run of {s.target}s. Sorted order means no more can follow, yet the scan continues.'
scene(34, 'brute', view=view, start='first=last=-1',
      plan=['Read every value from the left', 'Keep the first and last match seen'],
      intro=lambda s: f'Find where the run of {s.target}s begins and ends in a sorted array. The direct way reads every value and remembers the matches.',
      steps=[step('if number==target', plan=0, tone='info', where=lambda s: s.number != s.target,
                  title=lambda s: f'{s.number} at position {s.index} does not match', say=say34),
             step('last=index', plan=1, tone='good',
                  title=lambda s: f'{s.number} at position {s.index} matches', say=say34)],
      facts=lambda s: [('target', s.target, 'alt'), ('first', s.first, 'good'), ('last', s.last, 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'The run covers positions {s._result[0]} to {s._result[1]}. All values were read, although sorted order says exactly where to look.')

LF34 = 'Shaded: where the edge can still be'
def view(s):
    nums = list(s.nums or [])
    if s._phase == 'end':
        a, b = s._result
        return [array(LF34, nums, ends=True, ptr=[('first', a, 'good'), ('last', b, 'good')], mark=span(a, b, 'good'))]
    l, r, m = s.left, s.right, s.mid
    if l is None: return [array(LF34, nums, ends=True)]
    found = {s.first: 'good'} if s.first is not None else {}
    done = s._call.name != 'boundary'
    if done: return [array(LF34, nums, ends=True, ptr=[('first', s.first, 'good')], mark=found)]
    ptr = [('L', l, 'info'), ('R', r, 'alt')] + ([('mid', m, 'active')] if m is not None else [])
    mark = {i: 'dim' for i in range(len(nums)) if i < l or i > r}
    if m is not None: mark[m] = 'active'
    return [array(LF34, nums, ends=True, ptr=ptr, window=(l, min(r, len(nums) - 1), 'info'), mark={**mark, **found})]
edge34 = lambda s: 'second' if s.strict else 'first'
def say34f(s):
    v, t = s.nums[s.mid], s.target
    tail = ' L and R have met.' if s.left == s.right else ''
    if not s.strict:
        if v < t: return f'{v} < {t}, so every value up to mid is too small. The first {t} must be further right.' + tail
        if s.mid == 4: return f'{v} is a match, but an earlier {t} may exist. Do not stop: keep mid as a candidate and search left of it.' + tail
        return f'Still a {t} here, so the run starts at this position or before it.' + tail
    if v == t: return (f'Now hunt the other edge. {v} equals {t}, so the first bigger value is strictly to the right.' if s.mid == 4 else f'Another {t}: the run reaches at least here, so look further right.') + tail
    return f'{v} is bigger than {t}. It may be the first bigger value, so keep it and search its left.' + tail
scene(34, 'fast', view=view, start='def boundary',
      plan=['Binary search for the first value ≥ target', 'Binary search for the first value > target', 'The last match is just before that'],
      intro=lambda s: f'Stopping at any {s.target} is not enough: we need the two edges of the run. Each edge is a yes or no boundary, so binary search finds it, never stopping early.',
      steps=[step('left=mid+1', plan=lambda s: 1 if s.strict else 0, tone='move', title=lambda s: f'{s.nums[s.mid]} at position {s.mid}: go right',
                  calc=lambda s: f'{s.nums[s.mid]} {"≤" if s.strict else "<"} {s.target}, so L = {s.left}', say=say34f),
             step('right=mid', plan=lambda s: 1 if s.strict else 0, tone='info', title=lambda s: f'{s.nums[s.mid]} at position {s.mid}: keep it, go left',
                  calc=lambda s: f'{s.nums[s.mid]} {">" if s.strict else "≥"} {s.target}, so R = {s.right}', say=say34f),
             step('first=boundary(False)', plan=0, tone='good', title=lambda s: f'First {s.target} is at position {s.first}',
                  say=lambda s: f'The search closed on position {s.first}, and it really holds {s.target}. Had it not, the answer would be −1 and −1.')],
      facts=lambda s: [('target', s.target, 'alt'), ('first', s.first, 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'The first value bigger than {s.target} is at position {s._result[1] + 1}, so the last match is {s._result[1]}. Two searches of about log n looks, however long the run is.')

# ---------------------------------------------------------------- 2 Add Two Numbers
L2 = 'Number 1, number 2, result (ones digit first)'
def rows2(s):
    rows = [chain(s._init.l1), chain(s._init.l2)]
    if s.dummy is not None: rows.append(chain(s.dummy))
    return rows
def view(s):
    ptr, mark = [], {}
    if s._phase == 'end': ptr = [('head', s._ret, 'good')]
    elif s._call is not None and s._call.name == 'number':
        ptr = [('now', s.node, 'active')]
    elif s.dummy is not None and s.tail != s.dummy:
        ptr, mark = [('new', s.tail, 'good')], {s.tail: 'good'}
    return [linked(L2, s, rows=rows2(s), ptr=ptr, mark=mark)]
sums2 = lambda s: [c.ret for c in s._calls if c.name == 'number' and c.done]
which2 = lambda s: 1 + len(sums2(s))
def say2(s):
    d = s.node.val * s.place
    if s.place == 1: return f'The head is the ones digit of number {which2(s)}.'
    if s.node.val == 0: return f'A 0 adds nothing, but the place value still grows to {s.place * 10}.'
    if s.node.next is None: return f'Last node: number {which2(s)} is {fmt(s.total)}.'
    return f'This node is worth {fmt(d)} because it sits in the {["ones", "tens", "hundreds", "thousands"][len(str(s.place)) - 1]} place.'
scene(2, 'brute', view=view, start='def number',
      plan=['Turn each list into an ordinary integer', 'Add the two integers', 'Write the digits of the sum into a new list'],
      intro='Each list holds a number backwards, ones digit first. The shortcut: rebuild both integers, add them, then split the sum into nodes again.',
      steps=[step('total+=node.val*place', plan=0, tone='info', title=lambda s: f'Number {which2(s)}: add digit {s.node.val}',
                  calc=lambda s: f'{s.total - s.node.val * s.place} + {s.node.val} × {s.place} = {s.total}', say=say2),
             step('total=number(l1)+number(l2)', plan=1, tone='move', title=lambda s: f'Add them: {s.total}',
                  calc=lambda s: f'{sums2(s)[0]} + {sums2(s)[1]} = {s.total}', say='The addition is one operation here. It only works if the whole number fits in one integer, which long lists can break in many languages.'),
             step('tail=tail.next', plan=2, tone='good', where=lambda s: s.tail != s.dummy, title=lambda s: f'Append digit {s.tail.val}',
                  say=lambda s: ['The result is also stored ones digit first, so read the sum from its right end.', 'Next is the tens digit of the sum.', 'The hundreds digit follows.', 'Then the thousands digit.', 'The leading digit of the sum goes last, at the tail.'][len(chain(s.dummy)) - 2])],
      facts=lambda s: [('number 1', sums2(s)[0] if len(sums2(s)) > 0 else None, 'info'), ('number 2', sums2(s)[1] if len(sums2(s)) > 1 else None, 'alt'), ('sum', sum(sums2(s)) if s.dummy is not None else None, 'good')],
      outro='The result list reads the sum backwards. The detour through big integers is unnecessary: the digits already arrive in the order we add by hand.')

def col2(s): return len(chain(s.dummy)) - 2
def view(s):
    ptr, mark = [], {}
    if s._phase == 'end': ptr = [('head', s._ret, 'good')]
    elif s._phase == 'step':
        k = col2(s)
        for r in rows2(s)[:2]:
            if k < len(r): mark[r[k]] = 'active'
        mark[s.tail] = 'good'
        ptr = [('written', s.tail, 'good')]
    return [linked(L2, s, rows=rows2(s), ptr=ptr, mark=mark)]
def carried2(s): return s.total - s.digit1 - s.digit2
def say2f(s):
    k = col2(s); a, b = rows2(s)[:2]
    if k >= len(a) and k >= len(b): return 'Both numbers are used up, but a carry is left. It becomes one more node, which is why the loop also checks the carry.'
    if k >= len(b): return f'Number 2 has no digit here, so it counts as 0. ' + ('The carry keeps rippling.' if s.carry else 'No carry is produced.')
    if k == 0: return f'Start at the ones column. {s.total} does not fit in one digit: write {s.digit} and carry {s.carry}.' if s.carry else f'Start at the ones column: write {s.digit}.'
    return f'The carry from the column before joins in. Write {s.digit}' + (f' and carry {s.carry}.' if s.carry else ' with no carry.')
scene(2, 'fast', view=view, start='while l1 or',
      plan=['Take one digit from each list', 'Add them with the carry', 'Write the last digit and carry the rest'],
      intro='Ones digits come first, which is exactly the order of addition by hand. Add one column at a time and keep only a carry.',
      steps=[step('l2=l2.next if l2', plan=2, tone='good', title=lambda s: f'Column {col2(s) + 1}: write {s.digit}',
                  calc=lambda s: f'{s.digit1} + {s.digit2} + carry {carried2(s)} = {s.total}', say=say2f)],
      facts=lambda s: [('carry to next column', s.carry if s._phase == 'step' else None, 'alt')],
      outro='One pass over the longer list, plus at most one extra node. The numbers never had to fit in an integer.')

# ---------------------------------------------------------------- 142 Linked List Cycle II
example(142, {'head': [3, 2, 0, -4, 7, 5], 'pos': 2}, 2)
L142 = 'List: the last arrow loops back'
def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': ptr, mark = [('start', s._ret, 'good')], {s._ret: 'good'}
    else:
        hit = s._branch and s.head in (s.seen or set())
        ptr = [('head', s.head, 'good' if hit else 'active')]
        mark = {**{n: 'done' for n in s.seen or []}, **({s.head: 'good'} if hit else {})}
    return [linked(L142, s, rows=[row], ptr=ptr, mark=mark),
            chips('Nodes already visited', [n.val for n in row if n in (s.seen or set())], empty='none yet')]
scene(142, 'brute', view=view, start='while head',
      plan=['Walk the list', 'Remember every node visited', 'The first node seen twice starts the loop'],
      intro='Some list arrow leads back to an earlier node, so walking never ends. The goal is the node where the loop begins. The direct way: remember every node.',
      steps=[step('seen.add', plan=1, tone='info', title=lambda s: f'Remember node {fmt(s.head.val)}',
                  say=lambda s: ['Store the node itself, not just its value.', 'Not seen before. Keep walking.', 'Also new. Nothing tells us yet that this node will matter.',
                                 'Still new.', 'Still new.', 'The last node in this layout. Its arrow goes back, not to None.'][len(s.seen) - 1]),
             step('if head in seen', plan=2, tone='good', where=lambda s: s._branch, title=lambda s: f'Node {fmt(s.head.val)} was seen before',
                  say='This is the first repeat. Every earlier node was visited once, so the loop must be entered exactly here.')],
      facts=lambda s: [('nodes remembered', len(s.seen or []), 'info')],
      outro=lambda s: f'The loop starts at position {s._result}. It took memory for every node; two pointers can find the same node with none.')

def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': return [linked(L142, s, rows=[row], ptr=[('start', s._ret, 'good')], mark={s._ret: 'good'})]
    if s.entry is None:
        met = s.slow == s.fast and s._phase == 'step'
        return [linked(L142, s, rows=[row], ptr=[('slow', s.slow, 'good'), ('fast', s.fast, 'good' if met else 'active')], mark={s.slow: 'good'} if met else {})]
    met = s.entry == s.slow
    return [linked(L142, s, rows=[row], ptr=[('entry', s.entry, 'good' if met else 'alt'), ('slow', s.slow, 'good' if met else 'info')], mark={s.slow: 'good'} if met else {})]
moves142 = lambda s: sum(1 for p in history142(s) if p.entry is None) + 1
def history142(s):
    p = s._prev
    while p is not None and p._phase != 'start':
        yield p
        p = p._prev
scene(142, 'fast', view=view, start='while fast and',
      plan=['Move slow by 1 and fast by 2 until they meet', 'Put a second pointer at the head', 'Step both by 1: they meet at the loop start'],
      intro='Two runners, one twice as fast, must meet if there is a loop. The meeting point is usually not the start, but it holds the clue that finds it.',
      steps=[step('fast=fast.next.next', plan=0, tone=lambda s: 'good' if s.slow == s.fast else 'move',
                  title=lambda s: f'They meet on {fmt(s.slow)}' if s.slow == s.fast else f'slow to {fmt(s.slow)}, fast to {fmt(s.fast)}',
                  say=lambda s: f'slow has taken {moves142(s)} steps and fast {2 * moves142(s)}. The extra {moves142(s)} steps are exactly one lap of this loop.' if s.slow == s.fast else
                      ['One step against two.', 'slow has just entered the loop, while fast is already ahead inside it.', 'fast has come round the loop and is now behind slow, closing by 1 each round.'][moves142(s) - 1]),
             step('entry=head', plan=1, tone='info', title='Start a new pointer at the head',
                  say='slow walked from the head to here in a whole number of laps. So from here, walking the head-to-start distance again lands on the start.'),
             step('slow=slow.next', plan=2, tone=lambda s: 'good' if s.entry == s.slow else 'move', where=lambda s: s.entry is not None,
                  title=lambda s: f'Both reach {fmt(s.slow)}' if s.entry == s.slow else f'entry to {fmt(s.entry)}, slow to {fmt(s.slow)}',
                  say=lambda s: 'They arrive together, and the first place they can share is where the straight part joins the loop.' if s.entry == s.slow else 'Both move one step now. They stay the same distance from the loop start.')],
      outro=lambda s: f'The loop starts at position {s._result}. No set was needed, only a few pointers.')

# ---------------------------------------------------------------- 143 Reorder List
def view(s):
    row = chain(s._init.head)
    nodes, ordered = s.nodes or [], s.ordered or []
    ptr = []
    if s._phase == 'end': row = [s._nodes[n.id] for n in chain(s._nodes[row[0].id])]
    elif s.index is not None: ptr = [('from', ordered[s.index], 'active'), ('to', ordered[s.index + 1], 'info')] if s.index + 1 < len(ordered) else []
    elif s.left is not None:
        ptr = []
    elif s.current is not None: ptr = [('current', s.current, 'active')]
    taken = {i: 'done' for i, n in enumerate(nodes) if n in ordered} if s._phase == 'step' and s.index is None else {}
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr),
            chips('Saved array', [n.val for n in nodes], mark=taken, empty='none yet'),
            chips('New order: front, back, front, back', [n.val for n in ordered], mark={} if s.index is None or s._phase == 'end' else {s.index: 'active', s.index + 1: 'info'}, empty='not built yet')]
scene(143, 'brute', view=view, start='nodes=[]',
      plan=['Save every node in an array', 'Take from the front and back in turn', 'Relink the nodes in that order'],
      intro='The new order is first, last, second, second last, and so on. A list cannot be walked backwards, but an array of its nodes can be read from both ends.',
      steps=[step('nodes.append(current)', plan=0, tone='info', title=lambda s: f'Save node {s.current.val}',
                  say=lambda s: ['Saving node references, not copies, so they can be rewired later.', 'Keep walking.', 'The middle of the list: this node will end up last.',
                                 'Second from the end: it will be needed early.', 'The tail is saved, so it can now be reached directly.'][len(s.nodes) - 1]),
             step('right-=1', plan=1, tone='move', title=lambda s: f'Take {s.ordered[-2].val} and {s.ordered[-1].val}' if len(s.ordered) % 2 == 0 else f'Take the middle node {s.ordered[-1].val}',
                  say=lambda s: 'The two ends meet on one node, so it is taken only once.' if len(s.ordered) % 2 else
                      ('First the front node, then the back node: the first two of the new order.' if len(s.ordered) == 2 else 'Both ends move one step inward and give the next pair.')),
             step('ordered[index].next=', plan=2, tone='move', title=lambda s: f'Link {s.ordered[s.index].val} → {s.ordered[s.index + 1].val}',
                  say=lambda s: ['The head now jumps straight to the tail.', 'The old tail comes back to the second node.', 'The second node jumps forward to the second from the end.', 'The last link leads to the middle node.'][s.index]),
             step('ordered[-1].next=None', plan=2, tone='good', title=lambda s: f'End the list at {s.ordered[-1].val}', calc=lambda s: f'{s.ordered[-1].val} → None',
                  say='This node still pointed at its old neighbour, which would make a loop. Cut that arrow.')],
      outro='The arrows now give the zigzag order. It was simple, but it needed an array holding every node.')

def view(s):
    orig = chain(s._init.head)
    if s._phase == 'end': return [linked('List', s, rows=[chain(s._nodes[orig[0].id])], fields=ARCS, ptr=[('head', orig[0], 'good')])]
    mid = None
    if s.slow is not None and s.slow.next is None and s.slow != orig[-1] or (s.previous is not None or s.first is not None):
        mid = orig.index(s.slow) + 1
    if mid is None:
        return [linked('List', s, rows=[orig], fields=ARCS, ptr=[('slow', s.slow, 'good'), ('fast', s.fast, 'active')])]
    top, low = orig[:mid], orig[mid:]
    if s.first is not None:
        low = low[::-1]
        ptr = [('first', s.first, 'good'), ('second', s.second, 'alt')]
        have = []
        n = s._nodes[orig[0].id]
        stop = [x for x in (s.first, s.second) if x is not None]
        while n is not None and n not in stop and len(have) < len(orig): have.append(n); n = n.next
        mark = {x: 'done' for x in have}
    else:
        ptr = [p for p in [('prev', s.previous, 'good'), ('curr', s.second, 'active')] if p[1] is not None]  # a None box would sit on the other half
        mark = {}
    return [linked('List', s, rows=[top, low], fields=ARCS, ptr=ptr, mark=mark, sub={**nullgap(s, top), **nullgap(s, low)})]
rev143 = lambda s: s.previous is not None and s.first is None
scene(143, 'fast', view=view, start='while fast.next',
      plan=['Find the middle with slow and fast', 'Cut there and reverse the second half', 'Weave the two halves together'],
      intro='The new order alternates the front half with the back half read backwards. So cut the list in the middle, turn the back half around, and zip the two together.',
      steps=[step('fast=fast.next.next', plan=0, tone='move', title=lambda s: f'slow to {s.slow.val}, fast to {s.fast.val}',
                  say=lambda s: 'slow moves one node and fast moves two.' if s.fast.next and s.fast.next.next else 'fast cannot take another double step, so slow ends the first half.'),
             step('slow.next=None', plan=1, tone='bad', title=lambda s: f'Cut after {s.slow.val}', calc=lambda s: f'{s.slow.val} → None',
                  say=lambda s: f'Two separate lists now. The first half keeps the extra node, and the second half starts at {s.second.val}.'),
             step('second=next_node', plan=1, tone='move', title=lambda s: f'Reverse: turn {s.previous.val} around',
                  calc=lambda s: f'{s.previous.val} → {s.previous.next.val if s.previous.next else "None"}',
                  say=lambda s: 'It becomes the tail of the second half, so it points to None.' if s.previous.next is None else f'The second half can now be read from {s.previous.val}, the old tail of the list.'),
             step('first.next=second', plan=2, tone='good', title=lambda s: f'After {s.first.val} comes {s.second.val}', calc=lambda s: f'{s.first.val} → {s.second.val}',
                  say=lambda s: f'Hop to the back half. {s.next_first.val}, the node that used to follow {s.first.val}, was saved first so it is not lost.'),
             step('second.next=next_first', plan=2, tone='good', title=lambda s: f'After {s.second.val} comes {s.next_first.val}', calc=lambda s: f'{s.second.val} → {s.next_first.val}',
                  say=lambda s: 'Hop back to the front half. One round of weaving is done.' if s.next_second else 'The back half is used up, so the list ends correctly and the weave is complete.')],
      outro='Middle, reverse, weave: three linear passes using only a few pointers, and no array.')

# ---------------------------------------------------------------- 148 Sort List
example(148, {'head': [4, 2, 6, 1, 5, 3]}, [1, 2, 3, 4, 5, 6])
def view(s):
    row = chain(s._init.head)
    nodes = s.nodes or []
    ptr = []
    if s._phase == 'end': row, ptr = chain(s._ret), [('head', s._ret, 'good')]
    elif s.index is not None: ptr = [('from', nodes[s.index], 'active'), ('to', nodes[s.index + 1], 'info')]
    elif s.head is not None and nodes: ptr = [('saving', s.head, 'active')]
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr),
            chips('Saved references', [n.val for n in nodes], mark={} if s.index is None or s._phase == 'end' else {s.index: 'active', s.index + 1: 'info'}, empty='none yet')]
scene(148, 'brute', view=view, start='nodes=[]',
      plan=['Save every node in an array', 'Sort the array by value', 'Relink the nodes in array order'],
      intro='A linked list cannot jump to its middle or swap distant items cheaply. The direct way: move the nodes into an array, which sorts easily.',
      steps=[step('nodes.append(head)', plan=0, tone='info', title=lambda s: f'Save node {s.head.val}',
                  say=lambda s: ['Save a reference to the first node.', 'Save the next one, in list order.', 'No comparisons yet.', 'Still collecting.', 'Nearly all saved.', 'Every node is now in the array.'][len(s.nodes) - 1]),
             step('nodes.sort', plan=1, tone='move', title='Sort the array by value', calc=lambda s: ', '.join(str(n.val) for n in s.nodes),
                  say='The arrows have not changed yet. Only the order of the saved references did.'),
             step('nodes[index].next=nodes[index+1]', plan=2, tone='move', title=lambda s: f'Link {s.nodes[s.index].val} → {s.nodes[s.index + 1].val}',
                  say=lambda s: ['The smallest node becomes the head.', 'Follow the sorted array: 2 leads to 3.', 'Then 3 leads to 4.', 'Next, 4 leads to 5.', 'The largest node is attached last.'][s.index])],
      outro='Sorted, using an array as large as the list. Merge sort can work on the list itself.')

L148 = 'Sublists: split downwards, sorted on the way back'
vals148 = lambda n: ' '.join(str(x.val) for x in chain(n))
def table148(s):
    c = s._call
    if s._phase == 'step' and c.name == 'merge' and s._ret is None:
        done = [n.val for n in chain(s.dummy)[1:chain(s.dummy).index(s.tail) + 1]]
        return [['left part', vals148(s.left)], ['right part', vals148(s.right)], ['merged', ' '.join(map(str, done))]]
    if s._phase == 'step' and c.name == 'merge':
        return [['left part', vals148(c.args['left'])], ['right part', vals148(c.args['right'])], ['merged', vals148(s._ret)]]
    if s._phase == 'step' and s.right is not None:
        return [['left part', vals148(s.head)], ['right part', vals148(s.right)]]
    return []
def view(s):
    c = s._call
    merged = c is not None and c.name == 'merge' and s._phase == 'step' and s._ret is not None
    calls = {k.id: k for k in s._calls}
    def segment(k):
        """The values this call was given, before any arrow was changed."""
        if k.parent is None or calls[k.parent].name != 'sortList': return [n.val for n in chain(s._init.head)]
        whole = segment(calls[k.parent])
        half = (len(whole) + 1) // 2
        first = min(i for i, x in calls.items() if x.parent == k.parent and x.name == 'sortList')
        return whole[:half] if k.id == first else whole[half:]
    def name(k):
        if merged and k.id == c.parent: return vals148(s._ret)
        return '' if k.done else ' '.join(map(str, segment(k)))
    tree_ = calltree(L148, s, name, only='sortList', skip_root=False, result=lambda k: (vals148(k.ret), 'done'))
    if s._phase == 'start': tree_ = nary(L148, [(0, None, vals148(s._init.head), 'info')])
    if s._phase == 'end': tree_ = calltree(L148, s, name, only='sortList', skip_root=False, result=lambda k: (vals148(k.ret), 'good' if k.id == 0 else 'done'))
    return [tree_, table('This step', ['list', 'values'], table148(s), mark={2: 'good'} if merged else {}, side=True)]
def say148s(s):
    a, b = chain(s.head), chain(s.right)
    if s._call.id == 0: return 'slow and fast find the middle, then the list is cut. Each half is a smaller copy of the same problem.'
    if len(a) == 1 and len(b) == 1: return f'Cut into {a[0].val} and {b[0].val}. A single node is already sorted, so both can be merged straight away.'
    if len(a) == 2: return f'The left piece {vals148(s.head)} is still longer than one node, so it will be split again.'
    return f'Now the other half of the original list: cut it into {vals148(s.head)} and {vals148(s.right)}.'
def say148w(s):
    left, right, got = chain(s.left), chain(s.right), s.tail.val
    after = s.tail.next
    other = right if left and after is not None and after.id == left[0].id else left
    if not left or not right:
        rest = left or right
        return f'{got} is taken, and that empties one side. {" ".join(str(n.val) for n in rest)} will be attached as it is.'
    return f'Fronts compared: {got} is smaller than {other[0].val}, so {got} joins the merged list.'
def say148m(s):
    a, b, m = chain(s._call.args['left']), chain(s._call.args['right']), chain(s._ret)
    if len(m) == len(chain(s._init.head)): return f'Both halves are sorted. Take the smaller front each time: {a[0].val} and {b[0].val} are compared first, and {m[0].val} leads the answer.'
    if len(a) == 1 and len(b) == 1: return f'{a[0].val} and {b[0].val} are compared once, giving a sorted pair.'
    return f'Both inputs are already sorted, so one pass over their fronts gives {vals148(s._ret)}. It goes back up to the level above.'
scene(148, 'fast', view=view, start='def merge',
      plan=['Cut the list in the middle', 'Sort each half the same way', 'Merge the two sorted halves'],
      intro='Merge sort suits linked lists: cutting is one arrow change, and merging two sorted lists needs no extra array. Split until every piece has one node, then merge upward.',
      steps=[step('slow.next=None', plan=0, tone='move', title=lambda s: f'Split {vals148(s.head)} | {vals148(s.right)}', say=say148s),
             step('tail=tail.next', plan=2, tone='move', title=lambda s: f'Merging: take {s.tail.val}', say=say148w),
             step('return dummy.next', plan=2, tone='good', title=lambda s: f'Merge {vals148(s._call.args["left"])} with {vals148(s._call.args["right"])}', say=say148m)],
      gap=lambda s: 'slow moved along one node at a time, fast two, until fast ran out: slow marks the middle.',
      outro='Halving gives about log n levels, and each level merges all n nodes: n log n time with no array of nodes.')

# ---------------------------------------------------------------- 150 Evaluate Reverse Polish Notation
example(150, {'tokens': ['4', '13', '5', '/', '-', '3', '*']}, 6)
OPS150 = ('+', '-', '*', '/')
sym150 = lambda o: {'-': '−', '*': '×', '/': '÷'}.get(o, o)
def view(s):
    work = list(s.work if s.work is not None else s.tokens)
    shown = [sym150(x) if x in OPS150 else fmt(int(x)) for x in work]
    mark = {}
    if s._phase == 'end': mark = {0: 'good'}
    elif s._phase == 'step':
        i = s.index
        if s._sub == 'pick': mark = {i - 2: 'info', i - 1: 'info', i: 'active'}
        else: mark = {i - 2: 'good'}
    return [array('Expression still to evaluate', shown, mark=mark, index=False)]
def calc150(s): return f'{fmt(s.left)} {sym150(s.operator or s.token)} {fmt(s.right)} = {fmt(s.value)}'
scene(150, 'brute', view=view, start='work=tokens[:]',
      plan=['Find the first operator', 'Apply it to the two numbers just before it', 'Replace all three with the result'],
      intro='In this notation an operator comes after its two numbers. So the first operator can be applied at once; shrink the expression until one number is left.',
      steps=[step('work[index-2:index+1]=', before=True, plan=1, tone='info', expand=lambda s: ['pick'],
                  title=lambda s: f'First operator: {sym150(s.operator)}',
                  say=lambda s: {'/': 'Nothing before it is an operator, so the two tokens just before it are numbers: its operands.',
                                 '-': f'Order matters for subtraction: {fmt(s.left)} is on the left and {fmt(s.right)}, the result just made, is subtracted from it.',
                                 '*': 'The last operator has exactly two numbers before it.'}.get(s.operator, 'Its operands are the two numbers just before it.')),
             step('work[index-2:index+1]=', plan=2, tone='move', title=lambda s: f'Replace three tokens with {fmt(s.value)}', calc=calc150,
                  say=lambda s: 'Only the result is left, so this is the answer.' if len(s.work) == 1 else f'The expression is now {len(s.work)} tokens. ' + ('Start scanning from the front again.' if len(s.work) > 3 else 'One operation remains.'))],
      gap=lambda s: 'The scan first passes ' + ', '.join(v['operator'] for _, v in s._gap) + ': numbers, not operators.',
      facts=lambda s: [('tokens left', len(s.work or s.tokens), 'info')],
      outro='Correct, but every operation rescanned from the start and shifted the array. A stack handles each token once.')

L150 = 'Tokens, read left to right'
def view(s):
    toks = [sym150(x) if x in OPS150 else fmt(int(x)) for x in s.tokens]
    i = s.index if s._phase == 'step' else None
    stk = s.stack or []
    fresh = {len(stk) - 1: 'good' if s.token in OPS150 else 'info'} if stk and s._phase != 'start' else {}
    return [array(L150, toks, ptr=[('now', i, 'active')] if i is not None else [],
                  mark={j: 'done' for j in range(len(toks) if s._phase == 'end' else (i or 0))}),
            stack('Stack of values waiting', stk, mark=fresh, side=False)]
scene(150, 'fast', view=view, start='for index',
      plan=['Number: push it', 'Operator: pop two values', 'Push the result back', 'The last value is the answer'],
      intro='An operator always takes the two most recent unused values. Keeping values on a stack means those two are on top whenever an operator arrives.',
      steps=[step('stack.append(int(token))', plan=0, tone='info', title=lambda s: f'Push {fmt(int(s.token))}',
                  say=lambda s: ['No operator has asked for it yet, so it waits.', 'It goes on top of the earlier value.', 'Three values are waiting. The newest two will be used first.', 'This number joins the result already on the stack.'][min(s.index, 3)]),
             step('stack.append(value)', plan=2, tone='good', title=lambda s: f'{sym150(s.token)} combines the top two', calc=calc150,
                  say=lambda s: {'/': 'The first pop is the right operand, the second is the left one. Division drops the fraction, toward zero.',
                                 '-': f'{fmt(s.right)} was popped first, so it is subtracted from {fmt(s.left)}, not the other way round.',
                                 '*': 'Pop both, multiply, and push. No tokens remain after this one.'}.get(s.token, 'Pop both, apply the operator, push the result.'))],
      outro='Each token was handled once with at most two pops and one push: one pass, no rescanning.')

# ---------------------------------------------------------------- 162 Find Peak Element
example(162, {'nums': [1, 2, 4, 6, 9, 14, 11, 7, 3]}, 5)
def view(s):
    i = s.index if s._phase == 'step' else None
    if s._phase == 'end': return [bars('Heights', s.nums, ptr=[('peak', s._result, 'good')], mark={s._result: 'good'})]
    mark = {}
    if i is not None: mark = {**{j: 'dim' for j in range(i)}, i: 'good' if s._branch else 'active'}
    return [bars('Heights', s.nums, ptr=[('now', i, 'good' if s._branch else 'active')] if i is not None else [], mark=mark)]
scene(162, 'brute', view=view, start='for index',
      plan=['Visit each position from the left', 'Is it higher than both neighbours?', 'Yes: that is a peak'],
      intro='A peak is a value higher than the values beside it; beyond either end counts as lower than anything. Any one peak will do. The direct way checks each position.',
      steps=[step('if number>left and number>right', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{s.number} is a peak' if s._branch else f'{s.number} is not a peak',
                  say=lambda s: f'Higher than {s.left} on the left and {s.right} on the right.' if s._branch else
                      (f'Its right neighbour {s.right} is higher.' if s.index == 0 else f'The climb continues: {s.right} is higher than {s.number}.'))],
      facts=lambda s: [('positions checked', None if s.index is None else s.index + 1, 'info')],
      outro=lambda s: f'Position {s._result} is a peak. The scan climbed the whole slope one step at a time, checking {s._result + 1} positions.')

LP162 = 'Faded bars are ruled out; a peak is among the rest'
def view(s):
    n = len(s.nums); l, r, m = s.left, s.right, s.mid
    if s._phase == 'end': return [bars(LP162, s.nums, ptr=[('peak', s._result, 'good')], mark={s._result: 'good'})]
    if l is None: return [bars(LP162, s.nums)]
    ptr = [('L', l, 'info'), ('R', r, 'alt')] + ([('mid', m, 'active')] if m is not None and l <= m <= r else []) + ([('next', m + 1, 'pink')] if m is not None and l <= m < r else [])
    mark = {i: 'dim' for i in range(n) if i < l or i > r}
    if m is not None and l <= m <= r: mark.update({m: 'active', **({m + 1: 'pink'} if m + 1 <= r else {})})
    return [bars(LP162, s.nums, ptr=ptr, mark=mark)]
scene(162, 'fast', view=view, start='while left<right',
      plan=['Compare the middle with its right neighbour', 'Rising: a peak lies to the right', 'Falling: a peak is at mid or to the left'],
      intro='Binary search works without sorted data here. Walking uphill must reach a peak, because the ends drop away. So one comparison of neighbours says which side has one.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', title=lambda s: f'Look at {s.nums[s.mid]} and its neighbour {s.nums[s.mid + 1]}',
                  say=lambda s: f'Positions {s.left} to {s.right} are still in play. Which way does the ground slope at the middle?'),
             step('left=mid+1', plan=1, tone='move', title=lambda s: 'Uphill: go right', calc=lambda s: f'{s.nums[s.mid]} < {s.nums[s.mid + 1]}',
                  say=lambda s: f'From {s.nums[s.mid + 1]} the ground either keeps rising to the end or turns down. Both give a peak on the right, so drop mid and the left.'),
             step('right=mid', plan=2, tone='move', title=lambda s: 'Downhill: keep mid, go left', calc=lambda s: f'{s.nums[s.mid]} > {s.nums[s.mid + 1]}',
                  say=lambda s: 'Only two values were left and the left one is higher, so it is the peak.' if s.left == s.right else f'{s.nums[s.mid]} is higher than what follows. Either it is the peak or one lies further left.')],
      facts=lambda s: [('positions in play', s.right - s.left + 1 if s.left is not None else None, 'info')],
      outro=lambda s: f'One position is left, so it is a peak: {s.nums[s._result]} at position {s._result}. Each comparison halved the range.')

# ---------------------------------------------------------------- 287 Find the Duplicate Number
example(287, {'nums': [2, 3, 5, 6, 3, 1, 4]}, 3)
def view(s):
    ptr, mark = [], {}
    if s._phase == 'end': mark = {i: 'good' for i, v in enumerate(s.nums) if v == s._result}
    elif s.right is not None:
        hit = s.nums[s.left] == s.nums[s.right]
        ptr = [('first', s.left, 'good' if hit else 'info'), ('second', s.right, 'good' if hit else 'active')]
        mark = {**{i: 'dim' for i in range(s.left)}, s.left: 'good' if hit else 'info', s.right: 'good' if hit else 'active'}
    return [array('The array (must not be changed)', s.nums, ptr=ptr, mark=mark)]
scene(287, 'brute', view=view, start='for left',
      plan=['Fix one entry', 'Compare it with every later entry', 'Equal values: that is the repeat'],
      intro=lambda s: f'{len(s.nums)} entries, all between 1 and {len(s.nums) - 1}, so some value must repeat. The direct way: compare every pair.',
      steps=[step('if nums[left]==nums[right]', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{s.nums[s.left]} and {s.nums[s.right]}: ' + ('the same' if s._branch else 'different'),
                  say=lambda s: f'Positions {s.left} and {s.right} hold the same value, so it is the repeated one.' if s._branch else
                      (f'Now fix the {s.nums[s.left]} at position {s.left} and look only to its right.' if s.right == s.left + 1 else
                       f'No match at position {s.right}.' + (f' That was the last partner: {s.nums[s.left]} occurs only once.' if s.right == len(s.nums) - 1 else '')))],
      facts=lambda s: [('pairs compared', None if s.right is None else s.left * len(s.nums) - s.left * (s.left + 1) // 2 + s.right - s.left, 'info')],
      outro=lambda s: f'The repeated value is {s._result}. In the worst case every pair is compared, about n² ÷ 2 of them.')

POS287 = {0: (0, .9), 2: (.16, .45), 5: (.32, .9), 1: (.48, .45), 3: (.64, .9), 6: (.99, .9), 4: (.8, .1)}  # zigzag keeps arrows visible on a phone
G287 = 'Arrow from each position to the position it names'
def view(s):
    nums = s.nums; n = len(nums)
    ptr, mark = [], {}
    if s._phase == 'end': ptr, mark = [('repeat', s._result, 'good')], {s._result: 'good'}
    elif s.entry is not None:
        met = s.entry == s.slow
        ptr, mark = [('entry', s.entry, 'good' if met else 'alt'), ('slow', s.slow, 'good' if met else 'info')], ({s.slow: 'good'} if met else {})
    elif s.slow is not None:
        met = s.slow == s.fast and s._phase == 'step'
        ptr, mark = [('slow', s.slow, 'good' if met else 'info'), ('fast', s.fast, 'good' if met else 'active')], ({s.slow: 'good'} if met else {})
    same = {i: 'good' for i, v in enumerate(nums) if v == s._result} if s._phase == 'end' else {}
    return [graph(G287, range(n), [(i, v) for i, v in enumerate(nums)], directed=True, pos=POS287, height=200, ptr=ptr, mark=mark),
            array('The array: the value is where the arrow goes', nums, mark=same)]
def rounds287(s):
    k, p = 0, s._prev
    while p is not None and p._phase != 'start':
        k += p.entry is None
        p = p._prev
    return k + 1
scene(287, 'fast', view=view, start='while True',
      plan=['Read each value as the next position to visit', 'Slow moves 1 and fast moves 2 until they meet', 'Restart one pointer at position 0', 'Step both by 1: they meet at the repeat'],
      intro='Treat each value as an arrow to that position. Two positions holding the same value are two arrows into one place, and that place is where a loop begins.',
      steps=[step('fast=nums[nums[fast]]', plan=1, tone=lambda s: 'good' if s.slow == s.fast else 'move',
                  title=lambda s: f'They meet at position {s.slow}' if s.slow == s.fast else f'slow to {s.slow}, fast to {s.fast}',
                  say=lambda s: f'They met after {rounds287(s)} rounds, inside the loop. This spot is not yet the answer: it only proves where the loop is.' if s.slow == s.fast else
                      ['Position 0 is never pointed at, since values start at 1. So the walk starts outside any loop.', 'fast takes two arrows each round, slow takes one.',
                       'fast is in the loop already; slow is still on the straight part.', 'slow reaches the place with two incoming arrows.', 'Both are circling now, and fast gains one place each round.'][min(rounds287(s) - 1, 4)]),
             step('entry=0', plan=2, tone='info', title='Start a second pointer at position 0',
                  say='slow has walked a whole number of laps. So from here, taking as many steps as position 0 needs to reach the loop lands on the loop start.'),
             step('slow=nums[slow]', plan=3, tone=lambda s: 'good' if s.entry == s.slow else 'move', where=lambda s: s.entry is not None,
                  title=lambda s: f'Both arrive at {s.slow}' if s.entry == s.slow else f'entry to {s.entry}, slow to {s.slow}',
                  say=lambda s: f'They meet where the straight path enters the loop. Position {s.slow} is named twice, so {s.slow} is the repeated value.' if s.entry == s.slow else {2: 'entry walks the straight part while slow goes round the loop. Both now move one arrow at a time.',
                                  5: 'Not together yet. Their distances to the loop start are still equal.',
                                  1: 'One more step each and both will be at the doorway of the loop.'}.get(s.entry, 'Keep stepping both by one.'))],
      outro=lambda s: f'{s._result} is the repeat. The array was never changed and only a few variables were used, in linear time.')

# ---------------------------------------------------------------- 1011 Capacity To Ship Packages
def plan1011(weights, cap):
    days = [[]]
    for w in weights:
        if sum(days[-1]) + w > cap: days.append([])
        days[-1].append(w)
    return days
def loading(where):
    """Mark the frames that show one item of the first trial being processed."""
    def test(s):
        k = sum(1 for p in history_b(s) if p._phase == 'step' and p._item is not None)
        s.__dict__['_item'] = k if where(s) else None
        return s._item is not None
    return test
def history_b(s):
    p = s._prev
    while p is not None:
        yield p
        p = p._prev
def verdict(s):
    s.__dict__['_item'] = None
    return True
item_of = lambda s: s._item if s._phase == 'step' else None
def load1011(s, cap):
    days = [] if cap is None else plan1011(s.weights, cap)
    day_of = [d for d, group in enumerate(days) for _ in group]
    if item_of(s) is not None: day_of = day_of[:item_of(s) + 1]
    return array('Packages in shipping order, coloured by day', s.weights,
                 mark={i: 'bad' if d >= s.days else ('info', 'alt')[d % 2] for i, d in enumerate(day_of)},
                 ptr=[('now', item_of(s), 'active')] if item_of(s) is not None else [],
                 heads=[f'day {d + 1}' for d in day_of] + [''] * (len(s.weights) - len(day_of)))
loads1011 = lambda s, cap: ' | '.join('+'.join(map(str, d)) for d in plan1011(s.weights, cap))
tested1011 = lambda s: {cap: 'good' if len(plan1011(s.weights, cap)) <= s.days else 'bad' for cap in range(max(s.weights), (s.capacity or 0) + 1)}
def view(s):
    lo, hi = max(s.weights), sum(s.weights)
    cap = s._result if s._phase == 'end' else s.capacity
    marks = {} if s.capacity is None else tested1011(s)
    if item_of(s) is not None: marks = {}
    return [numline('Ship capacity, from heaviest package to total weight', lo, hi, mark=marks, ptr=[('try', cap, 'good' if s._phase == 'end' else 'active')] if cap is not None else []),
            load1011(s, cap)]
def say_load1011(s):
    w, i = s.weight, item_of(s)
    if i == 0: return f'Test one capacity by loading in order. Package {w} goes on day 1, giving load {s.load} of {s.capacity}.'
    if s.load == w: return f'Adding {w} would pass {s.capacity}, so day {s.needed} starts with it.'
    return f'{w} still fits: day {s.needed} now carries {s.load} of {s.capacity}.'
def gap1011(s):
    return f'All {len(s.weights)} packages are loaded again, in order, at capacity {s.capacity}. The split below is the result.'
def say1011(s):
    c, need = s.capacity, s.needed
    if need <= s.days: return f'It fits in {s.days} days. Every smaller capacity was tried and failed, so {c} is the least.'
    if c == max(s.weights): return f'{c} is the heaviest package, so no smaller ship could work. Even this one is far too slow.'
    if plan1011(s.weights, c) == plan1011(s.weights, c - 1): return f'One more unit changes no day at all: the loads are exactly the same as at {c - 1}.'
    return f'The days regroup, but {need} is still more than {s.days} allowed.'
scene(1011, 'brute', view=view, start='for capacity',
      plan=['Try capacities from small to large', 'Load packages in order, new day when full', 'The first capacity that is fast enough wins'],
      intro=lambda s: f'Packages must leave in this order within {s.days} days. Find the smallest ship that manages it. The direct way: try each capacity in turn.',
      gap=gap1011,
      steps=[step('load+=weight', plan=1, tone='info', where=loading(lambda s: s.capacity == max(s.weights)), title=lambda s: f'Capacity {s.capacity}: package {s.weight}', say=say_load1011),
             step('if needed<=days', where=verdict, plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Capacity {s.capacity}: {s.needed} days', calc=lambda s: loads1011(s, s.capacity), say=say1011)],
      facts=lambda s: [('days used', s.needed, 'info'), ('days allowed', s.days, 'alt')],
      outro=lambda s: f'The answer is {s._result}. Every capacity from the heaviest package upward meant another full pass over the packages.')

def view(s):
    lo, hi = max(s.weights), sum(s.weights)
    cap = s._result if s._phase == 'end' else s.capacity
    l, r = s.left, s.right
    mark = {}
    if cap is not None and s._phase == 'step' and item_of(s) is None: mark = {cap: 'good' if s.needed <= s.days else 'bad'}
    if s._phase == 'end': mark = {s._result: 'good'}
    return [numline('Shaded: capacities that can still be the answer', lo, hi, window=(l, r) if l is not None else None, mark=mark,
                    ptr=[('try', cap, 'active')] if cap is not None and s._phase == 'step' else []),
            load1011(s, cap)]
scene(1011, 'fast', view=view, start='while left<right',
      plan=['Guess the middle capacity', 'Count the days it needs', 'Fast enough: go smaller. Too slow: go bigger'],
      intro='A bigger ship never needs more days. So capacities split into "too small" followed by "big enough", and binary search can find where that changes.',
      gap=gap1011,
      steps=[step('load+=weight', plan=1, tone='info', where=loading(lambda s: s.capacity == (max(s.weights) + sum(s.weights)) // 2), title=lambda s: f'Capacity {s.capacity}: package {s.weight}', say=say_load1011),
             step('if needed<=days', where=verdict, plan=1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Try {s.capacity}: needs {s.needed} day' + ('s' if s.needed > 1 else ''), calc=lambda s: loads1011(s, s.capacity),
                  say=lambda s: f'Within {s.days} days, so {s.capacity} works. Something smaller might work too.' if s._branch else f'More than {s.days} days, so {s.capacity} is too small.'),
             step('right=capacity', plan=2, tone='info', title=lambda s: f'Keep {s.capacity} and everything below', calc=lambda s: f'capacities {s.left} to {s.right}' if s.left < s.right else f'only {s.left} is left',
                  say=lambda s: f'Every capacity above {s.capacity} also works, but none of them is the smallest.' if s.left < s.right else f'Only {s.left} remains in the range, so it is the smallest that works.'),
             step('left=capacity+1', plan=2, tone='move', title=lambda s: f'Discard {s.capacity} and everything below', calc=lambda s: f'capacities {s.left} to {s.right}' if s.left < s.right else f'only {s.left} is left',
                  say=lambda s: f'A ship smaller than {s.capacity} would need at least as many days, so all of those fail too.' if s.left < s.right else f'Only {s.left} remains, and the range always kept a working capacity, so this is the answer.')],
      facts=lambda s: [('days allowed', s.days, 'alt'), ('still possible', s.right - s.left + 1 if s.left is not None else None, 'info')],
      outro=lambda s: f'The answer is {s._result}. A handful of loading passes instead of one per capacity.')

# ---------------------------------------------------------------- 17 Letter Combinations
keys17 = lambda s: {d: (s.letters or {'2': 'abc', '3': 'def'}).get(d) for d in s.digits}
def view(s):
    old = s.answer or ['']
    built = s.expanded or []
    end = s._phase == 'end'
    if end: old, built = s._result, []
    return [mapping('Keys pressed → letters', keys17(s), mark={s.digit: 'active'} if s.digit and not end else {}),
            chips('Strings from the digits so far', [f'"{x}"' for x in old] if old != [''] else [], empty='only the empty string', mark={old.index(s.prefix): 'active'} if s.prefix is not None and s.prefix in old and s._phase == 'step' and s._sub is None else {}),
            chips('Strings being built for the current digit', built, empty='none', mark={len(built) - 1: 'good'} if built and not end else {})]
scene(17, 'brute', view=view, start='for digit',
      plan=['Start with one empty string', 'Extend every string by every letter of the next digit', 'Replace the old strings with the new ones'],
      intro='Each digit stands for a few letters, and we need every way to pick one letter per digit. The direct way grows all the strings together, one digit at a time.',
      steps=[step('expanded.append', plan=1, tone='move', title=lambda s: f'"{s.prefix}" + "{s.char}" → "{s.expanded[-1]}"',
                  say=lambda s: (f'Digit {s.digit} offers {len(s.letters[s.digit])} letters. Each one makes its own string.' if len(s.expanded) == 1 else
                                 (f'Same start "{s.prefix}", now with "{s.char}".' if s.prefix else f'"{s.char}" alone is a start of length one.') if s.char != s.letters[s.digit][0] else f'"{s.prefix}" now takes each letter of digit {s.digit} in turn.')),
             step('answer=expanded', plan=2, tone='good', where=lambda s: s.expanded is not None, title=lambda s: f'Digit {s.digit} is done: {len(s.answer)} strings',
                  say=lambda s: 'These become the starting strings for the next digit.' if s.digit != s.digits[-1] else 'No digits remain, so these are the combinations.')],
      outro=lambda s: f'{len(s._result)} strings. Simple, but each round keeps a whole list of half-built strings in memory.')

L17 = 'Choices tried, one digit per level'
def view(s):
    name = lambda c: ''.join(c.args['path']) or 'start'
    t = calltree(L17, s, name, only='backtrack', skip_root=True, result=lambda c: ('', 'good') if len(c.args['path']) == len(s.digits) else ('', 'done'))
    if s._phase == 'start': t = nary(L17, [(0, None, 'start', 'info')])
    return [mapping('Keys pressed → letters', keys17(s)), t,
            chips('Finished combinations', s.answer or [], empty='none yet', mark={len(s.answer) - 1: 'good'} if s.answer and s._phase == 'step' else {})]
level17 = lambda s: len(s.path)
scene(17, 'fast', view=view, start='backtrack(0)',
      plan=['Pick a letter for the current digit', 'Move on to the next digit', 'All digits picked: record the string', 'Undo the letter and try the next'],
      intro='Build one string at a time instead. Choose a letter, go deeper, and when that branch is finished, undo the choice. Only one partial string exists at any moment.',
      steps=[step('if index==len(digits)', plan=0, tone='info', where=lambda s: s.index < len(s.digits),
                  title=lambda s: f'Now choose for digit {s.digits[s.index]}', say=lambda s: 'Nothing is chosen yet. Start with the first letter of the first digit.' if s.index == 0 else f'"{s.path[0]}" is fixed. Every letter of digit {s.digits[s.index]} will be tried after it.'),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Record "{s.answer[-1]}"',
                  say=lambda s: f'One letter for every digit, so "{s.answer[-1]}" is complete.' if len(s.answer) == 1 else
                      (f'Swap only the last letter: "{s.answer[-1][-1]}" replaces "{s.answer[-2][-1]}".' if s.answer[-1][0] == s.answer[-2][0] else f'The first recorded string under "{s.answer[-1][0]}".')),
             step('path.pop()', plan=3, tone='move', where=lambda s: s.index == 0 and len(s.path) == 0 and s.char != s.letters[s.digits[0]][-1],
                  title=lambda s: f'Undo "{s.char}"', say=lambda s: f'Everything starting with "{s.char}" has been recorded. Back at the top, try the next letter.')],
      facts=lambda s: [('current string', f'"{"".join(s.path or [])}"', 'active'), ('recorded', len(s.answer or []), 'good')],
      outro=lambda s: f'{len(s._result)} combinations. The extra memory is just the current path, one letter per digit.')

# ---------------------------------------------------------------- 39 Combination Sum
combo39 = lambda xs: '[' + ', '.join(map(str, xs)) + ']'
def view(s):
    cands = s.candidates
    counts = list(s.counts) if s.counts is not None and s._phase == 'step' else None
    hit = counts is not None and s.total == s.target
    return [array('How many copies of each candidate', counts if counts else [''] * len(cands), heads=[f'× {c}' for c in cands],
                  mark={i: 'good' if hit else 'bad' if s.total > s.target else 'info' for i, k in enumerate(counts or []) if k}),
            chips('Combinations found', [combo39(a) for a in s.answer or []] + ([combo39([c for c, k in zip(cands, counts) for _ in range(k)])] if hit else []), empty='none yet', mark={len(s.answer or []): 'good'} if hit else {})]
sum39 = lambda s: ' + '.join(f'{k}×{c}' for c, k in zip(s.candidates, s.counts))
def grouped39(s):
    return (3, 1, 0, 0) <= s.counts <= (3, 2, 0, 0)
def gap39(s):
    totals = [sum(c * k for c, k in zip(s.candidates, v['counts'])) for _, v in s._gap]
    return f'Still using three 2s, the next {len(totals)} mixes total {", ".join(map(str, totals))}. All exceed {s.target}.'
def say39(s):
    t, goal = s.total, s.target
    if t == goal: return f'Exactly {goal}. These copies make a combination.'
    if t == 0: return 'Zero copies of everything. The search begins with the empty choice.'
    last = s.counts[-1]
    top = s.candidates[-1]
    base = t - last * top
    if t > goal and last and base > goal: return f'This was already over at {base} before any {top} was added. Now it is {t}.'
    if t > goal and last and base == goal: return f'{base} was exactly right, so one {top} on top of it can only spoil it: {t}.'
    if t > goal and last: return f'{base} still fitted, but adding {top} jumps to {t}, over by {t - goal}.'
    if t > goal: return f'{t} overshoots {goal} by {t - goal}. The direct search still builds mixes that add more to these counts.'
    return f'{t} is {goal - t} short of {goal}, so this choice is not a combination.'
scene(39, 'brute', view=view, start='for counts',
      plan=['Limit how many copies of each value can fit', 'Try every mix of copy counts', 'Keep the mixes that add to the target'],
      intro=lambda s: f'Values may be reused. Find every mix adding up to {s.target}. The direct way: decide how many copies of each value, trying all possible counts.',
      steps=[step('if total==target', plan=lambda s: 2 if s.total == s.target else 1, tone=lambda s: 'good' if s.total == s.target else 'bad',
                  where=lambda s: not grouped39(s), title=lambda s: f'Sum is {s.total}', calc=lambda s: f'{sum39(s)} = {s.total}', say=say39)],
      gap=gap39,
      facts=lambda s: [('target', s.target, 'alt')],
      routine={'for c,count in zip': 'adding up or writing out the copies of one mix; the step shows the full sum'},
      outro=lambda s: f'{len(s._result)} combinations. Many mixes were already too large early on, but all of them were still built.')

T39 = 'Choices so far, with what is still needed'
def view(s):
    def name(c):
        p = c.args['path']
        return ('+'.join(map(str, p)) + ', ' if p else '') + f'need {c.args["remaining"]}'
    t = calltree(T39, s, name, only='backtrack', skip_root=True, result=lambda c: ('', 'good') if c.args['remaining'] == 0 else ('', 'done'))
    if s._phase == 'start': t = nary(T39, [(0, None, f'need {s.target}', 'info')])
    live = s._phase == 'step' and bool(s._toobig)  # an inner call would otherwise show the caller's loop values
    return [t, array('Candidates, sorted', s.candidates or s._args['candidates'], ptr=[('too big', s.index, 'bad')] if live else [],
                     mark={i: 'dim' for i in range(len(s.candidates)) if i >= s.index} if live else {}, side=True),
            chips('Combinations found', [combo39(a) for a in s.answer or []], empty='none yet', side=True)]
def say39f(s):
    p = s.path
    if not p: return f'Nothing is chosen and {s.remaining} is needed. Try each candidate as the first number.'
    n = p[-1]
    again = f' {n} itself may be chosen again.'
    if len(p) == 1: return f'Take {n}, leaving {s.remaining}. Only {n} or larger may follow, so no mix is built twice.'
    return f'{s.remaining} still needed after {" + ".join(map(str, p))}.' + (again if n <= s.remaining else f' That is less than {n}, the smallest still allowed.')
scene(39, 'fast', view=view, start='backtrack(0,target)',
      plan=['Choose a value, never an earlier one', 'Nothing left to make: record the path', 'Value too big: stop, the rest are bigger', 'Undo and try the next value'],
      intro=lambda s: f'Build the mix one number at a time and keep track of what is still needed from {s.target}. Sorting lets a too-large value end the whole branch.',
      steps=[step('if remaining==0', plan=0, tone='info', where=lambda s: s.remaining != 0, title=lambda s: f'Choose {s.path[-1]}' if s.path else 'Start with an empty mix', say=say39f),
             step('answer.append', plan=1, tone='good', title=lambda s: f'{combo39(s.path)} adds up exactly', say=lambda s: 'Nothing is left to make. Store a copy of the path, then back up and try other choices.' if len(s.answer) == 1 else 'A single large value hits the target by itself. That is the second combination.'),
             step('break', plan=2, before=True, tone='bad', where=lambda s: s.__dict__.update(_toobig=True) or True, title=lambda s: f'{s.number} is too big for {s.remaining}',
                  say=lambda s: f'Candidates are sorted, so everything after {s.number} is too big as well. This branch ends.' if s.index < len(s.candidates) - 1 else f'{s.number} is the last candidate and only {s.remaining} is needed. Back up.')],
      outro=lambda s: f'{len(s._result)} combinations. Branches that could not reach the target were cut as soon as a value was too large.')

# ---------------------------------------------------------------- 46 Permutations
def view(s):
    n = len(s.nums)
    ch = list(s.choices) if s.choices is not None and s._phase == 'step' else None
    ok = ch is not None and len(set(ch)) == n
    mark = {} if ch is None else {i: 'good' if ok else 'bad' for i, x in enumerate(ch) if ok or ch.count(x) > 1}
    return [array('Arrangement being tested', ch if ch else [''] * n, mark=mark, heads=['1st', '2nd', '3rd']),
            chips('Valid permutations kept', [' '.join(map(str, a)) for a in s.answer or []] + ([' '.join(map(str, ch))] if ok else []), empty='none yet', mark={len(s.answer or []): 'good'} if ok else {})]
def say46(s):
    ch = list(s.choices); n = len(s.nums)
    if len(set(ch)) == n: return f'All {n} values appear once each, so {" ".join(map(str, ch))} is a permutation. It is kept.'
    d = next(x for x in ch if ch.count(x) > 1)
    if ch.count(d) == n: return f'{d} fills every slot. The other values are missing, so it is thrown away.'
    return f'{d} is used twice in {" ".join(map(str, ch))}, so one value is missing.'
scene(46, 'brute', view=view, start='for choices',
      plan=['Fill every slot with any value', 'Reject arrangements that repeat a value', 'Keep the rest'],
      intro=lambda s: f'A permutation uses every value exactly once. The direct way: let each of the {len(s.nums)} slots hold any value, then filter out the repeats.',
      steps=[step('if len(set(choices))', plan=lambda s: 2 if len(set(s.choices)) == len(s.nums) else 1, tone=lambda s: 'good' if len(set(s.choices)) == len(s.nums) else 'bad',
                  title=lambda s: f'{" ".join(map(str, s.choices))}: ' + ('keep' if len(set(s.choices)) == len(s.nums) else 'reject'), say=say46)],
      outro=lambda s: f'{len(s._result)} permutations out of {len(s._args["nums"]) ** len(s._args["nums"])} arrangements. Some, like 1 1 1, were doomed from the second slot, yet were still built in full.')

T46 = 'Each level fills one more slot'
def view(s):
    name = lambda c: ' '.join(map(str, c.args['path'])) or 'start'
    n = len(s.nums)
    t = calltree(T46, s, name, only='backtrack', skip_root=True, result=lambda c: ('', 'good') if len(c.args['path']) == n else ('', 'done'))
    if s._phase == 'start': t = nary(T46, [(0, None, 'start', 'info')])
    used = s.used or set()
    mark = {i: 'dim' for i, x in enumerate(s.nums) if x in used and s._phase == 'step'}
    if s._phase == 'step' and s._skip: mark[list(s.nums).index(s.number)] = 'bad'
    return [array('Values: faded ones are already used', s.nums, index=False, mark=mark, side=True), t,
            chips('Permutations recorded', [' '.join(map(str, a)) for a in s.answer or []], empty='none yet', side=True)]
def say46f(s):
    p = s.path
    if not p: return 'All slots are empty, so every value may go first.'
    free = [x for x in s.nums if x not in s.used]
    if len(free) == 1: return f'Only {free[0]} is unused, so the last slot is forced.'
    return f'{p[0]} takes the first slot. Either {free[0]} or {free[1]} can come next, never {p[0]} again.'
def skip46(k):
    def where(s):
        s.__dict__['_skip'] = k
        return s._branch if k else True
    return where
def say_skip46(s):
    at = s.path.index(s.number) + 1
    n, k, so_far = s.number, len(s.path) + 1, ' '.join(map(str, s.path))
    if n == s.path[-1]: return f'{n} was only just placed in slot {at}. Offering it again for slot {k} would repeat it.'
    return f'{n} has been in use since slot {at}, so {so_far} passes over it for slot {k}.'
scene(46, 'fast', view=view, start='backtrack()',
      plan=['Pick an unused value for the next slot', 'Recurse to fill the rest', 'All slots full: record it', 'Release the value and try another'],
      intro='Never create a repeat in the first place: remember which values are in use and only choose from the others.',
      steps=[step('if number in used', plan=0, tone='bad', where=skip46(True), title=lambda s: f'Skip {s.number}: already used', say=say_skip46),
             step('if len(path)==len(nums)', plan=0, tone='info', where=lambda s: skip46(False)(s) and len(s.path) < len(s.nums),
                  title=lambda s: f'Fill slot {len(s.path) + 1}', say=say46f),
             step('answer.append', plan=2, tone='good', where=skip46(False), title=lambda s: f'Record {" ".join(map(str, s.path))}',
                  say=lambda s: ['Every slot is filled, so this is the first permutation.', 'After releasing values, the last two were placed in the other order.', f'Now {s.path[0]} leads.',
                                 f'The other order behind {s.path[0]}.', f'{s.path[0]} leads for the first time.', 'The final one: every branch has been explored.'][len(s.answer) - 1]),
             step('path.pop()', plan=3, tone='move', where=lambda s: skip46(False)(s) and len(s.path) == 0 and s.number != s.nums[-1],
                  title=lambda s: f'Release {s.number}', say=lambda s: f'Every arrangement starting with {s.number} is recorded. It is free again for later slots.')],
      outro=lambda s: f'{len(s._result)} permutations, and not one invalid arrangement was ever built.')

# ---------------------------------------------------------------- 1482 Minimum Days to Make Bouquets
def bouquets1482(s, day):
    out, run = [], []
    for i, b in enumerate(s.bloomDay):
        run = run + [i] if b <= day else []
        if len(run) == s.k: out.append(run); run = []
    return out
def garden1482(s, day):
    groups = [] if day is None else bouquets1482(s, day)
    mark = {} if day is None else {i: 'info' if b <= day else 'dim' for i, b in enumerate(s.bloomDay)}
    heads = [''] * len(s.bloomDay)
    k = item_of(s)
    if k is not None:
        mark = {i: t for i, t in mark.items() if i <= k}
        groups = [g for g in groups if g[-1] <= k]
        mark[k] = 'active' if s.bloomDay[k] <= day else 'bad'
    for g, members in enumerate(groups):
        for i in members: mark[i] = ('good', 'alt')[g % 2]; heads[i] = 'ABCDE'[g]
    return array('Bloom day of each flower; letters mark bouquets', s.bloomDay, mark=mark, heads=heads)
made1482 = lambda s, day: f'{len(bouquets1482(s, day))} bouquet' + ('' if len(bouquets1482(s, day)) == 1 else 's')
open1482 = lambda s, day: sum(b <= day for b in s.bloomDay)
def view(s):
    days = sorted(set(s.bloomDay))
    day = s._result if s._phase == 'end' else s.day
    marks = {} if day is None or item_of(s) is not None else {d: 'good' if len(bouquets1482(s, d)) >= s.m else 'bad' for d in days if d <= day}
    return [numline('Day to check', min(days), max(days), mark=marks, ptr=[('day', day, 'good' if s._phase == 'end' else 'active')] if day is not None else []), garden1482(s, day)]
def say_bloom1482(s):
    i, b, d, run, k = item_of(s), s.bloom, s.day, s.consecutive, s.k
    if b > d and i and s.bloomDay[i - 1] > d: return f'Flower {i + 1} waits until day {b}: a closed neighbour follows a closed one, and the run stays 0.'
    if b > d: return f'Flower {i + 1} opens on day {b}, after day {d}. It is closed, so the run of neighbours drops to 0.'
    if s._branch: return f'Flower {i + 1} is open and makes {k} in a row: one bouquet, and the run starts again from 0.'
    return f'Flower {i + 1} opened on day {b}, so it is open. The run is now {run} of {k}.'
def gap1482(s):
    d = s.day
    runs, n = [], 0
    for b in s.bloomDay + [d + 1]:
        if b <= d: n += 1
        elif n: runs.append(n); n = 0
    return f'All {len(s.bloomDay)} flowers walked again for day {d}. Open neighbours come in runs of ' + ', '.join(map(str, runs)) + '.'
def say1482(s):
    d, got = s.day, len(bouquets1482(s, s.day))
    if got >= s.m: return f'Enough bouquets for the first time, so day {d} is the earliest.'
    if open1482(s, d) < s.k: return f'Only {open1482(s, d)} flower is open, fewer than the {s.k} needed side by side.'
    if got == 0: return f'{open1482(s, d)} flowers are open, but no {s.k} of them are neighbours.'
    return f'{open1482(s, d)} open flowers give only {got}; the others are separated by closed ones.'
scene(1482, 'brute', view=view, start='for day',
      plan=['Check each bloom day in increasing order', 'Count runs of adjacent open flowers', 'The first day with enough bouquets wins'],
      intro=lambda s: f'Make {s.m} bouquets, each from {s.k} neighbouring open flowers, as early as possible. Only days when something opens matter; try them in order.',
      gap=gap1482,
      steps=[step('if consecutive==k', plan=1, tone='info', where=loading(lambda s: s.day == min(s.bloomDay)), title=lambda s: f'Day {s.day}: check flower {item_of(s) + 1}', say=say_bloom1482),
             step('if bouquets>=m', where=verdict, plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Day {s.day}: {made1482(s, s.day)}', say=say1482)],
      facts=lambda s: [('bouquets needed', s.m, 'alt'), ('flowers in each', s.k, 'alt')],
      outro=lambda s: f'Day {s._result} is the answer. Each candidate day meant another walk along the whole row.')

def view(s):
    lo, hi = min(s.bloomDay), max(s.bloomDay)
    day = s._result if s._phase == 'end' else s.day
    mark = {}
    if s._phase == 'end': mark = {s._result: 'good'}
    elif day is not None and item_of(s) is None: mark = {day: 'good' if len(bouquets1482(s, day)) >= s.m else 'bad'}
    return [numline('Shaded: days that can still be the answer', lo, hi, window=(s.left, s.right) if s.left is not None else None, mark=mark,
                    ptr=[('day', day, 'active')] if day is not None and s._phase == 'step' else []), garden1482(s, day)]
scene(1482, 'fast', view=view, start='while left<right',
      plan=['Pick the middle day', 'Count the bouquets possible on it', 'Enough: look earlier. Too few: look later'],
      intro='Flowers only ever open, never close. So once a day is good, every later day is good too, and binary search can find the first good day.',
      gap=gap1482,
      steps=[step('if consecutive==k', plan=1, tone='info', where=loading(lambda s: s.day == (min(s.bloomDay) + max(s.bloomDay)) // 2), title=lambda s: f'Day {s.day}: check flower {item_of(s) + 1}', say=say_bloom1482),
             step('if bouquets>=m', where=verdict, plan=1, tone=lambda s: 'good' if s._branch else 'bad', title=lambda s: f'Day {s.day}: {made1482(s, s.day)}',
                  say=lambda s: f'At least {s.m}, so day {s.day} is good enough. An earlier day may be too.' if s._branch else f'Fewer than {s.m}. With {open1482(s, s.day)} flowers open, day {s.day} is too early.'),
             step('right=day', plan=2, tone='info', title=lambda s: f'Keep day {s.day} and earlier', calc=lambda s: f'days {s.left} to {s.right}' if s.left < s.right else f'only {s.left} is left',
                  say=lambda s: f'Later days work as well, but cannot be the earliest. Day {s.day} stays as a candidate.'),
             step('left=day+1', plan=2, tone='move', title=lambda s: f'Discard day {s.day} and earlier', calc=lambda s: f'days {s.left} to {s.right}' if s.left < s.right else f'only {s.left} is left',
                  say=lambda s: f'Earlier days have even fewer open flowers than day {s.day}, so none of them can work.' if s.left < s.right else f'Only day {s.left} remains, and it is the first day that works.')],
      facts=lambda s: [('bouquets needed', s.m, 'alt'), ('flowers in each', s.k, 'alt')],
      outro=lambda s: f'Day {s._result}. Only a few days were checked, however far apart the bloom days are.')

# ---------------------------------------------------------------- 131 Palindrome Partitioning
example(131, {'s': 'aaba'}, [['a', 'a', 'b', 'a'], ['a', 'aba'], ['aa', 'b', 'a']])
pieces131 = lambda xs: ' | '.join(xs)
def view(s):
    text = s.s
    parts = s.parts or []
    live = s._phase == 'step'
    mask = s.mask if live else None
    cuts = [] if mask is None else [i + 1 for i in range(len(text) - 1) if mask & (1 << i)]
    good = live and all(p == p[::-1] for p in parts)
    shown = s._result if s._phase == 'end' else (s.answer or []) + ([parts] if good and parts not in (s.answer or []) else [])
    return [array('The string', list(text), index=False, mark={i: ('info', 'alt')[sum(c <= i for c in cuts) % 2] for i in range(len(text))} if mask is not None else {}),
            chips('Pieces made by this set of cuts', [f'"{p}"' for p in parts] if live else [], mark={i: 'good' if p == p[::-1] else 'bad' for i, p in enumerate(parts)}, empty='none'),
            chips('All-palindrome splits kept', [pieces131(a) for a in shown], empty='none yet')]
def say131(s):
    bad = [p for p in s.parts if p != p[::-1]]
    if not bad: return 'Every piece reads the same both ways, so this split is kept.'
    if len(s.parts) == 1: return f'With no cut the only piece is "{bad[0]}", which is not a palindrome.'
    return f'"{bad[0]}" reads "{bad[0][::-1]}" backwards, so the whole split is rejected.'
scene(131, 'brute', view=view, start='for mask',
      plan=['Choose cut or no cut in every gap', 'Slice the string at the cuts', 'Keep it if every piece is a palindrome'],
      intro=lambda s: f'Split "{s.s}" so every piece reads the same both ways, in all possible ways. There are {len(s.s) - 1} gaps between letters; try cutting every set of them.',
      steps=[step('parts.append(s[start:])', plan=2, tone=lambda s: 'good' if all(p == p[::-1] for p in s.parts) else 'bad',
                  title=lambda s: pieces131(s.parts) + (': all palindromes' if all(p == p[::-1] for p in s.parts) else ': rejected'), say=say131)],
      gap=lambda s: f'All {len(s.s) - 1} gaps are checked left to right: ' + ('cut after letter' + ('s ' if bin(s.mask).count('1') > 1 else ' ') + ', '.join(str(i + 1) for i in range(len(s.s) - 1) if s.mask & (1 << i)) if s.mask else 'no cut anywhere') + '.',
      facts=lambda s: [('set of cuts', f'{s.mask + 1} of {1 << (len(s.s) - 1)}' if s.mask is not None and s._phase == 'step' else None, 'info')],
      outro=lambda s: f'{len(s._result)} splits. Every set of cuts was built in full, even when its first piece had already failed.')

T131 = 'Pieces chosen from left to right'
def grid131(s):
    n = len(s.s)
    table_ = s.palindrome
    rows = [[None] * n for _ in range(n)]
    filled = lambda l, r: s.end is not None or s.start is not None or (s.left is not None and (l > s.left or (l == s.left and r <= s.right)))
    for l in range(n):
        for r in range(l, n):
            if table_ and filled(l, r): rows[l][r] = 'yes' if table_[l][r] else 'no'
    mark, arrows = {}, []
    searching = s._call is not None and s._call.name == 'backtrack'
    if s._phase == 'step' and not searching and s.left is not None:
        l, r = s.left, s.right
        mark[l, r] = 'good' if table_[l][r] else 'bad'
        if r - l >= 2 and s.s[l] == s.s[r]: arrows = [((l + 1, r - 1), (l, r), 'info')]; mark[l + 1, r - 1] = 'info'
    elif s._phase == 'step' and searching and s.end is not None and s.start < n and s._sub == 'reject':
        mark[s.start, s.end] = 'bad'
    heads = [f'{c} {i}' for i, c in enumerate(s.s)]
    rows_head = heads
    if s._phase == 'end' or (searching and s._phase == 'step'):
        at = 0 if s._phase == 'end' else min(s.start, n - 1)
        rows, rows_head = [rows[at]], [heads[at]]
        mark = {(0, c): t for (r, c), t in mark.items() if r == at}
    return grid('Is the stretch a palindrome? row = first, column = last', rows, mark=mark, arrows=arrows,
                rows_head=rows_head, cols_head=heads, side=True)
def view(s):
    name = lambda c: pieces131(s.s[a:b] for a, b in cuts131(s, c)) or 'start'
    t = calltree(T131, s, name, only='backtrack', skip_root=True, result=lambda c: ('', 'good') if c.args['start'] == len(s.s) else ('', 'done'))
    if not any(c.name == 'backtrack' for c in s._calls): t = nary(T131, [(0, None, 'start', 'info')])
    return [t, grid131(s)]  # green leaves of the tree are the recorded splits
def cuts131(s, call):
    out, at = [], 0
    for p in call.args['path']:
        out.append((at, at + len(p))); at += len(p)
    return out
stretch131 = lambda s: s.s[s.left:s.right + 1]
def say131t(s):
    l, r, t = s.left, s.right, s.s
    if l == r: return ['One letter always reads the same both ways, so it is marked at once.', f'The single "{t[l]}" at position {l} is a palindrome too.',
                       f'A lone "{t[l]}" at position {l}: yes. Longer stretches will lean on it.', f'Position {l} by itself, "{t[l]}", is also marked yes.'][len(t) - 1 - l]
    if t[l] != t[r]: return f'The ends "{t[l]}" and "{t[r]}" differ, so it cannot be a palindrome.'
    if r - l < 2: return f'Two equal letters side by side: a palindrome.'
    return f'Ends match. The table already says whether the inside "{t[l + 1:r]}" is one: {"yes" if s.palindrome[l + 1][r - 1] else "no"}.'
scene(131, 'fast', view=view, start='for left',
      plan=['Record which stretches are palindromes', 'Cut off a palindrome from the front', 'Repeat on what is left', 'End reached: record the split'],
      intro='Working back from the last letter, table which stretches are palindromes. Then cut only palindromes off the front.',
      steps=[step('palindrome[left][right]=', plan=0, tone=lambda s: 'good' if s.palindrome[s.left][s.right] else 'bad',
                  title=lambda s: f'"{stretch131(s)}": ' + ('palindrome' if s.palindrome[s.left][s.right] else 'not a palindrome'), say=say131t),
             step('if start==n', plan=2, tone='info', where=lambda s: s.start < s.n,
                  title=lambda s: f'Split what is left: "{s.s[s.start:]}"' if s.start else 'Start cutting from the front',
                  say=lambda s: 'Try the first piece at every length.' if s.start == 0 else f'So far: {pieces131(s.path)}. The next piece must start at position {s.start}.'),
             step('if palindrome[start][end]', plan=1, tone='bad', where=lambda s: not s._branch, expand=lambda s: ['reject'],
                  title=lambda s: f'Cannot cut "{s.s[s.start:s.end + 1]}"',
                  say=lambda s: f'The table says "{s.s[s.start:s.end + 1]}" is not a palindrome, so this branch is skipped.'),
             step('answer.append', plan=3, tone='good', title=lambda s: f'Record {pieces131(s.path)}',
                  say=lambda s: ['Nothing is left over, and every piece was checked as it was cut.', 'A longer last piece gives a second split.', 'Starting with "aa" gives the third.'][len(s.answer) - 1])],
      facts=lambda s: [('splits recorded', len(s.answer), 'good') if s.answer is not None else None],
      outro=lambda s: f'{len(s._result)} splits. The table answered each palindrome question instantly, and bad pieces ended branches at once.')

# ---------------------------------------------------------------- 224 Basic Calculator
pretty224 = lambda t: t.replace('-', '−')
def view(s):
    e = s.expression if s.expression is not None else s.s.replace(' ', '')
    mark = {}
    if s._phase == 'end': return [array('Expression', [fmt(s._result)], index=False, mark={0: 'good'})]
    if s._sub == 'pick': mark = {**span(s.left + 1, s.right - 1, 'info'), s.left: 'active', s.right: 'active'}
    elif s._sub == 'done': mark = {s.left + i: 'good' for i in range(len(str(s.value)))}
    return [array('Expression', list(pretty224(e)), index=False, mark=mark)]
scene(224, 'brute', view=view, start='expression=s.replace',
      plan=['Find an innermost pair of brackets', 'Add up what is inside', 'Write the result in its place', 'No brackets left: add up the rest'],
      intro='Brackets must be worked out from the inside. The direct way: rewrite the text again and again, each time collapsing one innermost bracket into its value.',
      steps=[step('value=flat', before=True, plan=0, tone='info', expand=lambda s: ['pick'],
                  title=lambda s: f'Innermost pair: {pretty224(s.expression[s.left:s.right + 1])}',
                  say=lambda s: 'The first closing bracket and the last opener before it enclose no other brackets.' if '(' in s.expression[:s.left] else
                      'This pair is ready to collapse. Another separate pair lies to its right.' if s.expression.count('(') > 1 else 'This is the only pair left.'),
             step('expression=expression[:left]', plan=2, tone='good', expand=lambda s: ['done'],
                  title=lambda s: f'Write {fmt(s.value)} in its place', say=lambda s: f'The text is now {pretty224(s.expression)}. It gets searched from the start once more.' if '(' in s.expression else 'No brackets remain.'),
             step('return flat(expression)', before=True, plan=3, tone='good', title=lambda s: f'Add up {pretty224(s.expression)}',
                  say='A plain left to right sum, with each sign applying to the number after it.')],
      gap=lambda s: gap224(s),
      facts=lambda s: [('brackets left', (s.expression if s.expression is not None else s.s).count('('), 'info')] if s._phase != 'end' else [],
      outro=lambda s: f'The value is {s._result}. Every collapse rescanned and copied the text, so deep nesting makes it quadratic.')

def gap224(s):
    if s._phase == 'end':
        inside, value = s.expression, s._result
    else:
        p = s._prev
        inside, value = p.expression[p.left + 1:p.right], s.value
    return f'{pretty224(inside)} is read left to right, one character at a time, giving {fmt(value)}.'
sgn224 = lambda v: '+' if v > 0 else '−'
def view(s):
    text = list(pretty224(s.s))
    i = None if s._phase != 'step' else (s.start if s.char is not None and s.char.isdigit() else s.index)
    return [array('Expression, read left to right', text, index=False, ptr=[('now', i, 'active')] if i is not None else [],
                  mark={j: 'done' for j in range(len(text) if s._phase == 'end' else (i or 0))}),
            stack('Saved outside each open bracket', s.stack or [], show=lambda x: f'total {fmt(x[0])}, sign {sgn224(x[1])}', side=False)]
scene(224, 'fast', view=view, start='while index<len(s)',
      plan=['Add each number with its sign', 'Remember the sign for the next number', '"(": save total and sign, start fresh', '")": join the inner total back'],
      intro='Read once, keeping a running total and the sign of the next number. A bracket is a small sum of its own, so set the outer work aside and come back to it.',
      steps=[step('total+=sign*int', plan=0, tone='info', title=lambda s: f'Number {s.s[s.start:s.index]}: total is {fmt(s.total)}',
                  calc=lambda s: f'{fmt(s._prev.total or 0)} {sgn224(s.sign)} {s.s[s.start:s.index]} = {fmt(s.total)}',
                  say=lambda s: 'The first number of the whole expression goes straight into the total.' if s.start == 0 else
                      ('The first number inside this bracket starts its own total.' if s.s[s.start - 1] == '(' else 'It is applied with the sign seen just before it.')),
             step('sign=1', plan=1, tone='move', where=lambda s: s.char == '+', title='Plus: add the next part',
                  say=lambda s: f'Keep the subtotal of {fmt(s.total)}. The whole next bracket will be added to it.' if s.s[s.index + 1] == '(' else
                      f'Keep {fmt(s.total)} and add {s.s[s.index + 1]} when it is read.'),
             step('sign=-1', plan=1, tone='move', title='Minus: the next part is subtracted',
                  say=lambda s: 'What follows is a whole bracket, so the minus must apply to its final value.' if s.s[s.index + 1] == '(' else 'It applies to the number that follows.'),
             step('total,sign=0,1', plan=2, tone='move', title=lambda s: f'Open bracket: save total {fmt(s.stack[-1][0])}',
                  say=lambda s: f'Put aside the total {fmt(s.stack[-1][0])} and the sign {sgn224(s.stack[-1][1])} that belongs to this bracket. Inside, start from 0.'),
             step('total=outer+outer_sign*total', plan=3, tone='good', title=lambda s: f'Close bracket: total is {fmt(s.total)}',
                  calc=lambda s: f'{fmt(s.outer)} {sgn224(s.outer_sign)} {fmt(s._prev.total)} = {fmt(s.total)}',
                  say=lambda s: 'The newest saved total comes back, and the bracket counts as one number with its saved sign.' if s.stack else 'The outermost bracket closes and nothing is left waiting.')],
      routine={'while index<len(s) and s[index].isdigit()': 'reads the digits of one number; the frame displays the number and applies its sign'},
      facts=lambda s: [('total', s.total, 'good'), ('next sign', sgn224(s.sign) if s.sign is not None else None, 'alt')] if s._phase != 'end' else [],
      outro=lambda s: f'The value is {s._result}. One pass, and the stack is only as deep as the brackets are nested.')
