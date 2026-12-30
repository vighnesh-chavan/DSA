"""B. Intermediate, Group A."""
from scene import *

# Lists with arrows that skip nodes also name 'random', which is always empty here. It draws
# nothing, but without it the diagram reserves no height and the curved arrows are cut off.
ARCS = ('next', 'random')

# ---------------------------------------------------------------- 206 Reverse Linked List
def view(s):
    row = chain(s._init.head); i = s.index
    saved = {n: 'info' for n in s.nodes or []}
    done = {n: 'done' for n in (s.nodes or [])[i:]} if i is not None else {}
    if s._phase == 'end': return [linked('List', s, rows=[row], left_none=True, ptr=[('new head', s._ret, 'good')], mark={n: 'done' for n in row})]
    return [linked('List', s, rows=[row], left_none=True, ptr=[('current', s.current if i is None and s.current else None, 'active')] if i is None and s.current else [('rewire', s.nodes[i], 'active')] if i is not None else [],
                   mark={**saved, **done}, sub={n: 'saved' for n in saved if n not in done})]
scene(206, 'brute', view=view, start='while current',
      plan=['Walk the list and save every node', 'Point each node back to the one before it', 'The old first node becomes the tail'],
      intro='Once an arrow is flipped, the rest of the list would be lost. The simple fix: save every node first, then rewire them.',
      steps=[step('nodes.append', plan=0, tone='info', title=lambda s: f'Save node {fmt(s.current)}', say='Keep a reference to this node so it can be reached even after its arrow changes.'),
             step('nodes[index].next', plan=1, tone='move', title=lambda s: f'Point {fmt(s.nodes[s.index])} back to {fmt(s.nodes[s.index - 1])}', calc=lambda s: f'{fmt(s.nodes[s.index])} → {fmt(s.nodes[s.index - 1])}',
                  say='The saved references make this safe: no node can get lost.'),
             step('nodes[0].next', plan=2, tone='move', title=lambda s: f'{fmt(s.nodes[0])} now ends the list', calc=lambda s: f'{fmt(s.nodes[0])} → None', say='The old first node has nothing after it any more, so its arrow must be cleared.')],
      facts=lambda s: [('nodes saved', len(s.nodes or []), 'info')],
      outro=lambda s: f'Reading from {fmt(s._ret)} gives the reversed list. It cost one saved reference per node; three pointers can do the same job.')

def view(s):
    row = chain(s._init.head); cur, prev = s.current, s.previous
    flipped, n = {}, prev
    while n is not None: flipped[n] = 'done'; n = n.next
    if s._phase == 'end': return [linked('List', s, rows=[row], left_none=True, ptr=[('new head', s._ret, 'good')], mark=flipped)]
    show_next = s.next_node is not None and s.next_node != cur
    return [linked('List', s, rows=[row], left_none=True, mark=flipped, none={'prev': 'left'},
                   ptr=[('prev', prev, 'good'), ('curr', cur, 'active')] + ([('next', s.next_node, 'info')] if show_next else []))]
scene(206, 'fast', view=view, start='while current',
      plan=['Save the next node', 'Flip the current arrow backwards', 'Move prev forward', 'Move curr forward'],
      intro='Three pointers are enough. prev starts at None because nothing has been reversed yet; curr starts at the first node.',
      steps=[step('next_node=current.next', plan=0, tone='info', title=lambda s: f'Save what comes after {fmt(s.current)}', calc=lambda s: f'next is {fmt(s.next_node)}',
                  where=lambda s: s.next_node is not None, say=lambda s: f'Flipping the arrow of {fmt(s.current)} would cut off the rest of the list, so hold on to it first.'),
             step('current.next=previous', plan=1, tone='move', title=lambda s: f'Flip the arrow of {fmt(s.current)}', calc=lambda s: f'{fmt(s.current)} → {fmt(s.previous)}',
                  say=lambda s: 'Nothing comes before the first node, so it now points to None: it will be the tail.' if s.previous is None else f'It joins the front of the part that is already reversed. ' + (f'The rest is still reachable through next.' if s.next_node else 'This was the last node.')),
             step('previous=current', plan=2, tone='move', title=lambda s: f'prev moves to {fmt(s.previous)}', say=lambda s: f'{fmt(s.previous)} is now the front of the reversed part.'),
             step('current=next_node', plan=3, tone='move', title=lambda s: f'curr moves to {fmt(s.current)}', say=lambda s: 'Continue with the first node that is not reversed yet.' if s.current else 'Nothing is left to reverse, so the walk is over.')],
      facts=lambda s: [('prev', fmt(s.previous), 'good'), ('curr', fmt(s.current), 'active'), ('next', fmt(s.next_node) if s.next_node and s.next_node != s.current else '–', 'info')] if s._phase != 'end' else [],
      outro=lambda s: f'curr ran off the end, and prev stands on {fmt(s._ret)}: the new head. No extra storage was needed.')

# ---------------------------------------------------------------- 141 Linked List Cycle
def view(s):
    hit = s.current is not None and s.current in (s.seen or set()) and s._branch
    end = s._phase == 'end'
    return [linked('List', s, ptr=[('current', s.current, 'good' if hit or end else 'active')] if s.current else [], mark={**{n: 'done' for n in s.seen or []}, **({s.current: 'good'} if hit or end else {})}),
            chips('Nodes visited', s.seen or [], side=True)]
scene(141, 'brute', view=view, start='while current',
      plan=['Look at the current node', 'Seen it before? There is a cycle', 'Otherwise remember it and follow its arrow'],
      intro='In a list without a cycle the arrows run out. With a cycle, they eventually lead back to a node we have already visited.',
      steps=[step('if current in seen', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'Node {fmt(s.current)} again', say='This exact node was already visited, so following the arrows can never end.'),
             step('seen.add', plan=2, tone='info', title=lambda s: f'Remember node {fmt(s.current)}', say='First visit. Store the node itself, not its value, because different nodes may hold equal values.'),
             step('current=current.next', plan=0, tone='move', title=lambda s: f'Follow the arrow to {fmt(s.current)}', say='Move on and check whether this node is new.')],
      outro='A node repeated, so the list contains a cycle. The cost is remembering every node on the way.')
def view(s):
    met = s._phase == 'end' or bool(s._branch)
    return [linked('List', s, ptr=[('slow', s.slow, 'good'), ('fast', s.fast, 'good' if met else 'active')], mark={s.slow: 'good'} if met else {})]
scene(141, 'fast', view=view, start='while fast',
      plan=['Move slow by one', 'Move fast by two', 'Same node? There is a cycle'],
      intro='Send two runners from the first node: one takes single steps, the other double steps. On a loop, the fast one must catch the slow one.',
      steps=[step('slow=slow.next', plan=0, tone='move', title=lambda s: f'slow steps to {fmt(s.slow)}', say='One arrow forward.'),
             step('fast=fast.next.next', plan=1, tone='move', title=lambda s: f'fast jumps to {fmt(s.fast)}', say=lambda s: 'Two arrows forward. ' + ('They landed on the same node.' if s.fast == s.slow else 'Inside the loop, the gap between them shrinks by one each round.')),
             step('if slow is fast', plan=2, tone=lambda s: 'good' if s._branch else 'info', where=lambda s: s._branch, title='The runners meet', say='Without a loop, fast would have reached None. Meeting is only possible on a cycle.')],
      facts=lambda s: [('slow', s.slow, 'good'), ('fast', s.fast, 'active')],
      outro='There is a cycle. Two pointers were enough: no memory of visited nodes.')

# ---------------------------------------------------------------- 20 Valid Parentheses
example(20, {'s': '{[]()}[(])'}, False)
PAIRS20 = ['()', '[]', '{}']
def pass20(text, k):
    for pair in PAIRS20[:k]: text = text.replace(pair, '')
    return text
def view(s):
    label = 'Brackets still left'
    if s._phase == 'end' or (s._sub is None and s._branch):
        text = s.s or ''
        return [array(label, list(text), index=False, mark={i: 'bad' for i in range(len(text))})]
    if s._sub is not None:
        text = pass20(s.s, s._sub); pair = PAIRS20[s._sub]
        hit = {j: 'active' for i in range(len(text) - 1) if text[i:i + 2] == pair for j in (i, i + 1)}
        return [array(label, list(text), index=False, mark=hit)]
    return [array(label, list(s.s or ''), index=False)]
scene(20, 'brute', view=view, start='while s',
      plan=['Delete every adjacent matching pair', 'No change? The text is stuck', 'Empty text means every bracket was matched'],
      intro='A pair that sits side by side, such as "()", is matched and can be cancelled. Keep cancelling until nothing is left, or until there is no such pair.',
      steps=[step('shortened=s.replace', plan=0, tone='move', expand=lambda s: range(3),
                  where=lambda s: PAIRS20[s._sub] in pass20(s.s, s._sub),
                  title=lambda s: f'Cancel each "{PAIRS20[s._sub]}" side by side',
                  calc=lambda s: f'"{pass20(s.s, s._sub)}" → "{pass20(s.s, s._sub + 1)}"',
                  say=lambda s: 'The highlighted brackets have nothing between them, so they match. Removing them can bring other partners together.'),
             step('if shortened==s', plan=1, tone='bad', where=lambda s: s._branch,
                  title='No pair is left to cancel: stuck',
                  say=lambda s: f'No two neighbours in "{s.s}" form a pair, yet brackets remain. They can never be matched.')],
      facts=lambda s: [('characters left', len(pass20(s.s, s._sub) if s._sub is not None else s.s), 'info')],
      outro=lambda s: 'Every bracket was cancelled by its partner, so the string is valid.' if s._result else f'The answer is False. Each round rebuilds the whole text, and a long string can need many rounds.')

def view(s):
    i = s.index if s._phase != 'end' else None
    fail = s._ret is False and s._phase != 'end'
    failed_at = s.index if s._result is False and s._phase == 'end' else None
    done = {j: 'done' for j in range((i or 0) + (0 if fail else 1) if i is not None else 0)}
    if s._phase == 'end': done = {j: 'done' for j in range(len(s.s) if s._result else failed_at)}
    if fail: done[i] = 'bad'
    if failed_at is not None: done[failed_at] = 'bad'
    top = {len(s.stack) - 1: 'bad' if fail or failed_at is not None else 'info'} if s.stack else {}
    return [array('Brackets, read left to right', list(s.s or ''), ptr=[('now', i, 'bad' if fail else 'active')] if i is not None else [], mark=done),
            stack('Waiting openers (newest is on top)', s.stack or [], mark=top)]
scene(20, 'fast', view=view, start='for index',
      plan=['Read the next bracket', 'Opener? Push it on the stack', 'Closer? It must match the top'],
      intro='Each closing bracket must match the most recent opener that is still waiting. A stack keeps those openers in order, so the newest one is always on top.',
      steps=[step('stack.append(char)', plan=1, tone='move', title=lambda s: f'Opener "{s.char}": push it',
                  say=lambda s: 'Nothing else is waiting. Its closer must appear later.' if len(s.stack) == 1 else f'It sits above "{s.stack[-2]}", so it has to be closed before "{s.stack[-2]}" can be.'),
             step('stack.pop()', plan=2, tone='good', title=lambda s: f'"{s.char}" matches the top opener',
                  calc=lambda s: f'"{ {")": "(", "]": "[", "}": "{"}[s.char] }" + "{s.char}" is a pair',
                  say=lambda s: 'The newest opener is closed, so it leaves the stack. ' + ('Nothing is waiting now.' if not s.stack else f'"{s.stack[-1]}" is on top again.')),
             step('return False', plan=2, tone='bad', title=lambda s: f'"{s.char}" does not match the top',
                  say=lambda s: f'The newest opener is "{s.stack[-1]}", which "{s.char}" cannot close. Brackets may not cross, so the answer is False.' if s.stack else f'No opener is waiting for "{s.char}", so the answer is False.')],
      facts=lambda s: [('waiting', len(s.stack or []), 'info')],
      outro=lambda s: 'Every opener found its closer and the stack is empty.' if s._result else 'One pass was enough: the first wrong closer settles the answer, and the rest need not be read.')

# ---------------------------------------------------------------- 19 Remove Nth Node From End of List
def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': return [linked('List', s, rows=[row], fields=ARCS, ptr=[('new head', s._ret, 'good')])]
    if s.dummy is None:
        return [linked('List', s, rows=[row], fields=ARCS, ptr=[('count', s.current, 'active')] if s.current else [], mark={n: 'done' for n in row[:s.length or 0]})]
    # The rewire frame: previous stayed put but its arrow moved past the target.
    removed = s._prev.previous.next if s._prev and s._prev.previous is not None and s.previous == s._prev.previous and s.previous.next != s._prev.previous.next else None
    ptr = [('removed', removed, 'bad'), ('before', s.previous, 'good')] if removed else [('before', s.previous, 'good')]
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr, mark={removed: 'bad'} if removed else {})]
scene(19, 'brute', view=view, start='while current',
      plan=['Count every node', 'Walk from the front to the node before the target', 'Skip over the target'],
      intro='Counting from the back is awkward in a one-way list. First count the nodes, then the target is a fixed distance from the front.',
      steps=[step('length+=1', plan=0, tone='info', title=lambda s: f'Count node {fmt(s.current)}: {s.length} so far',
                  say='Only the count matters here. Walking the whole list is the first of two passes.'),
             step('previous=previous.next', plan=1, tone='move', title=lambda s: f'Walk forward to node {fmt(s.previous)}',
                  calc=lambda s: f'{s.length} − {s.n} = {s.length - s.n} moves',
                  say=lambda s: f'The target is {s.n} from the end, so it is {s.length - s.n + 1} from the front. After {s.length - s.n} moves we stand on the node before it.' if s.index == s.length - s.n - 1 else f'Move {s.index + 1} of {s.length - s.n}. The walk starts at a dummy node placed before the head.'),
             step('previous.next=previous.next.next', plan=2, tone='bad', title=lambda s: f'Skip over node {fmt(s._prev.previous.next)}',
                  say='The node before the target now points past it. Nothing else changes, so the rest of the list stays intact.')],
      facts=lambda s: [('length', s.length, 'info'), ('n from the end', s.n, 'alt')],
      outro=lambda s: 'The target is gone. Counting and walking took two passes over the list; the fast version does it in one.')

def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': return [linked('List', s, rows=[row], fields=ARCS, ptr=[('new head', s._ret, 'good')])]
    removed = s._prev.slow.next if s._prev and s._prev.slow is not None and s.slow == s._prev.slow and s.slow.next != s._prev.slow.next else None
    ptr = [('removed', removed, 'bad'), ('slow', s.slow, 'good')] if removed else [('slow', s.slow, 'good'), ('fast', s.fast, 'active')]
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr, mark={removed: 'bad'} if removed else {})]
def place(s, node):
    """Steps from the dummy: the dummy is 0, past the end is length + 1."""
    row = chain(s._init.head)
    return len(row) + 1 if node is None else 0 if node == s.dummy else row.index(node) + 1
name19 = lambda s, node: 'None' if node is None else 'dummy' if node == s.dummy else fmt(node)
scene(19, 'fast', view=view, start='for index',
      plan=['Move fast n + 1 nodes ahead', 'Move both until fast falls off the end', 'Skip the node after slow'],
      intro='Give one pointer a head start of n + 1 nodes. Then move both one step at a time. When the fast one falls off the end, the slow one sits just before the target.',
      steps=[step('fast=fast.next', plan=0, tone='move', where=lambda s: s.fast is not None and place(s, s.fast) <= s.n + 1,
                  title=lambda s: f'Head start: fast to node {fmt(s.fast)}',
                  calc=lambda s: f'gap {place(s, s.fast)} of {s.n + 1}',
                  say=lambda s: f'The gap is now {s.n + 1}. Slow still waits on the dummy.' if place(s, s.fast) == s.n + 1 else 'Only fast moves until the gap is big enough.'),
             step('slow=slow.next', plan=1, tone='move', title=lambda s: 'Both step: fast falls off the end' if s.fast is None else f'Both step: slow {fmt(s.slow)}, fast {fmt(s.fast)}',
                  say=lambda s: f'Slow is {s.n + 1} steps behind the end, so it is just before the {s.n}nd node from the end.' if s.fast is None and s.n == 2 else 'Moving together keeps the gap the same. Fast has not reached the end yet.'),
             step('slow.next=slow.next.next', plan=2, tone='bad', title=lambda s: f'Skip over node {fmt(s._prev.slow.next)}',
                  say=lambda s: f'Slow points past the target to what follows it. Node {fmt(s._prev.slow.next)} is no longer part of the list.')],
      facts=lambda s: [('slow', name19(s, s.slow), 'good'), ('fast', name19(s, s.fast), 'active'), ('n', s.n, 'alt')] if s._phase != 'end' else [],
      outro='The target is removed in one pass. The fixed gap of n + 1 nodes replaces counting the length first.')

# ---------------------------------------------------------------- 138 Copy List with Random Pointer
def view(s):
    orig = chain(s._init.head)
    copies = s.copies or []
    return [linked('Original list (top) and copies (bottom)', s, rows=[orig, copies] if copies else [orig], fields=('next', 'random'),
                   ptr=[('copying', s.current, 'active')] if s.current is not None and s._phase != 'end' else [],
                   mark={n: 'done' for n in copies}, sub={copies[0]: ''} if copies else None)]
scene(138, 'brute', view=view, start='while current',
      plan=['Copy every node, with no arrows yet', 'Link each copy to the next copy', 'Find each random target in the originals and copy its position'],
      intro='A copy must keep every next arrow and every random arrow, but a random arrow can point anywhere. The direct way is to copy all nodes first and then wire them up by position.',
      steps=[step('copies.append(Node', plan=0, tone='info', title=lambda s: f'Copy node {fmt(s.current)}',
                  say='The new node has the same value and no arrows yet. Originals are kept in a list, so a copy can later be matched by its position.'),
             step('copies[index].next=copies[index+1]', plan=1, tone='move', title=lambda s: f'Copy of {fmt(s.original)} → copy of {fmt(s.copies[s.index + 1])}',
                  say='The next arrow is copied by position: the copy at this position points at the copy at the next position.'),
             step('copies[index].random=', plan=2, tone='good', title=lambda s: f'Random of {fmt(s.original)} is {fmt(s.original.random)}',
                  calc=lambda s: f'{fmt(s.original.random)} sits at position {s.originals.index(s.original.random)}',
                  say='Find the random target by scanning the originals, then point this copy at the copy in the same position. The scan repeats for every node that has a random arrow.')],
      facts=lambda s: [('copies made', len(s.copies or []), 'good')],
      outro='Every copy now has its next and random arrows. Each random target was found by scanning the list again, so the work grows with the square of the list length.')

def view(s):
    orig = chain(s._init.head)
    clones = s.clones or {}
    copies = [clones[n] for n in orig if n in clones]
    if s._phase == 'end': copies = [clones[n] for n in orig]
    return [linked('Original list (top) and copies (bottom)', s, rows=[orig, copies] if copies else [orig], fields=('next', 'random'),
                   ptr=[('copying', s.current, 'active')] if s.current is not None and s._phase != 'end' else [], mark={clones[n]: 'done' for n in orig if n in clones}, sub={copies[0]: ''} if copies else None),
            mapping('Map: original → copy′', {k: v for k, v in clones.items()}, value=lambda c: f'{fmt(c)}′')]
scene(138, 'fast', view=view, start='while current',
      plan=['Make one copy per original and record it in a map', 'Use the map to link next arrows', 'Use the map to link random arrows'],
      intro='Keep a map from each original node to its copy. Once the map exists, any arrow can be copied by looking up the copy of its target, with no searching.',
      steps=[step('clones[current]=Node', plan=0, tone='info', title=lambda s: f'Record the copy of {fmt(s.current)}',
                  say='The map now says which copy belongs to this original. Arrows are not set yet: they wait until every copy exists.'),
             step('clone.next=clones.get', plan=1, tone='move', title=lambda s: f'Copy of {fmt(s.current)} → {fmt(s['clone'].next)}',
                  say='The copy of the next node is found by one map lookup. If there is no next node, the copy stays at None.'),
             step('clone.random=clones.get', plan=2, tone='good', where=lambda s: s.current.random is not None,
                  title=lambda s: f'Copy of {fmt(s.current)} → random {fmt(s['clone'].random)}',
                  say='The random target is also a single map lookup, even if it appears later in the list or earlier.')],
      outro='Two passes: one creates every copy and records it, the other wires the arrows by lookup. Each node is visited a fixed number of times.')

# ---------------------------------------------------------------- 146 LRU Cache
ops_items = lambda s: [f'put {o[1]}={o[2]}' if o[0] == 'put' else f'get {o[1]}' for o in s.operations or []]
def view(s):
    cur = len(s.results or []) if s._phase != 'end' else None
    return [ops('Calls, one at a time', ops_items(s), current=cur, results=s.results or [], side=False),
            array('Order: least recent (left) → most recent (right)', s.order or [], index=False, mark={len(s.order) - 1: 'info'} if s.order else {}),
            mapping('Stored key → value', s.values or {}, side=True)]
scene(146, 'brute', view=view, start='for operation',
      plan=['Look the key up', 'Full? Evict the least recent key', 'Record the key as most recent'],
      intro='A cache keeps the most recently used keys, and drops the one used longest ago when space runs out. The simple way is a list of keys in use order, searched every time.',
      steps=[step('results.append(-1)', plan=0, tone='bad', before=True, title=lambda s: f'get {s.key}: not stored, answer −1',
                  say='Nothing is stored under this key, so there is no value to return and the order does not change.'),
             step('results.append(values[key])', plan=0, tone='good', before=True, title=lambda s: f'get {s.key} → {fmt(s.values[s.key])}',
                  say='Finding the key meant scanning the order list. Now it has moved to the most recent end, since it was just used.'),
             step('del values[oldest]', plan=1, tone='bad', title=lambda s: f'Full: evict {fmt(s.oldest)}',
                  say='The cache is full. The key at the front of the order was used longest ago, so it is dropped to make room.'),
             step('results.append(None)', plan=2, tone='move', before=True, title=lambda s: f'put {s.key}={s.value}',
                  say='The key is stored and placed at the most recent end. A put returns nothing, so its answer is None.')],
      facts=lambda s: [('stored', len(s.values or {}), 'info'), ('capacity', s.capacity, 'alt')],
      outro='Each successful get scanned the order list and each eviction shifted it. Those scans are what the linked list with a map avoids.')

def view(s):
    cur = len(s.results or []) if s._phase != 'end' else None
    row = chain(s.head) if s.head is not None else []
    evicted = s.oldest if s.oldest is not None and s._phase != 'end' and (s._prev is None or s._prev.oldest != s.oldest) else None
    return [ops('Calls, one at a time', ops_items(s), current=cur, results=s.results or [], side=False),
            linked('LRU end (left) to MRU end (right)', s, rows=[row] if row else [], fields=('next', 'prev', 'random'),
                   ptr=[('evicted', evicted, 'bad')] if evicted else []),
            mapping('Stored key → node', s.nodes or {}, side=True)]
scene(146, 'fast', view=view, start='for operation',
      plan=['Look the key up in the map', 'Full? Unlink the LRU node', 'Link the node at the MRU end'],
      intro='Keep the keys in a doubly linked list, least recent at one end and most recent at the other. A map finds any node directly, so moving a node is just relinking its two neighbours.',
      steps=[step('results.append(-1)', plan=0, tone='bad', before=True, title=lambda s: f'get {s.key}: not in the map, answer −1',
                  say='The map has no node for this key, so nothing moves.'),
             step('results.append(node.val)', plan=0, tone='good', before=True, title=lambda s: f'get {s.key} → {fmt(s.node.val)}',
                  say='The map gives the node at once. Unlink it from its place and attach it at the most recent end: no scanning.'),
             step('del nodes[oldest.key]', plan=1, tone='bad', title=lambda s: f'Full: evict {fmt(s.oldest.key)} at the LRU end',
                  say='The node right after the LRU sentinel is the least recently used. It is unlinked and removed from the map.'),
             step('results.append(None)', plan=2, tone='move', before=True, title=lambda s: f'put {s.key}={s.value}',
                  say='The node is placed just before the MRU sentinel, and the map points at it. A put returns None.')],
      facts=lambda s: [('stored', len(s.nodes or {}), 'info'), ('capacity', s.capacity, 'alt')],
      outro='Each get and put touched only a constant number of links. The map finds nodes and the list keeps their order.')

# ---------------------------------------------------------------- 155 Min Stack
ops_items2 = lambda s: [f'push {fmt(o[1])}' if o[0] == 'push' else o[0] for o in s.operations or []]
def now155(s): return s.operation[0] if s._phase == 'step' and s.operation else None
def view(s):
    cur = len(s.results or []) if s._phase != 'end' else None
    st_ = s.stack or []; op = now155(s)
    mark = {len(st_) - 1: 'info'} if st_ else {}
    if op == 'getMin': mark = {**mark, st_.index(min(st_)): 'good'}
    return [ops('Calls, one at a time', ops_items2(s), current=cur, results=s.results or []),
            stack('Stack (top is highlighted)', st_, mark=mark, side=False)]
scene(155, 'brute', view=view, start='for operation',
      plan=['Push: just add the value', 'Pop or top: use the top value', 'getMin: search the whole stack'],
      intro='The stack must answer "what is the smallest value?" at any moment, between other calls. The direct way is to search the whole stack every time it is asked.',
      steps=[step('stack.append(operation[1])', plan=0, tone='move', title=lambda s: f'Push {fmt(s.operation[1])}',
                  say=lambda s: f'{fmt(s.operation[1])} goes on top. Nothing about the minimum is worked out or remembered.'),
             step('stack.pop()', plan=1, tone='bad', title=lambda s: f'Pop {fmt(s._prev.stack[-1])}',
                  say=lambda s: f'{fmt(s._prev.stack[-1])} leaves the top. If it was the smallest, nothing records what the next smallest is.'),
             step('results.append(stack[-1])', plan=1, tone='info', before=True, title=lambda s: f'top → {fmt(s.stack[-1])}',
                  say='The top value is read in one step. Only getMin needs a search.'),
             step('results.append(min(stack))', plan=2, tone='good', before=True, title=lambda s: f'getMin → {fmt(min(s.stack))}',
                  say=lambda s: f'All {len(s.stack)} values are compared to find {fmt(min(s.stack))}. Asking again would repeat the whole search.')],
      facts=lambda s: [('values stored', len(s.stack or []), 'info')],
      outro='Each getMin scanned the whole stack. The better way keeps the answer ready instead of searching for it.')

def view(s):
    cur = len(s.results or []) if s._phase != 'end' else None
    return [ops('Calls, one at a time', ops_items2(s), current=cur, results=s.results or []),
            stack('Stack (top is highlighted)', s.stack or [], mark={len(s.stack) - 1: 'info'} if s.stack else {}, side=False),
            stack('Smallest value at or below each level', s.min_stack or [], mark={len(s.min_stack) - 1: 'good'} if s.min_stack else {}, side=False)]
scene(155, 'fast', view=view, start='for operation',
      plan=['Push the value and the new minimum', 'Pop both stacks together', 'getMin: read the top of the minimum stack', 'top: read the top of the first stack'],
      intro='Keep a second stack beside the first. Each entry records the smallest value at or below that level, so the current minimum is always on its top.',
      steps=[step('min_stack.append', plan=0, tone='move', title=lambda s: f'Push {fmt(s.value)}: minimum is {fmt(s.min_stack[-1])}',
                  say=lambda s: f'{fmt(s.value)} starts as the minimum: nothing is below it.' if len(s.min_stack) == 1 else f'{fmt(s.value)} beats the old minimum {fmt(s.min_stack[-2])}, so {fmt(s.value)} is recorded.' if s.min_stack[-1] == s.value else f'The old minimum {fmt(s.min_stack[-2])} is still smaller than {fmt(s.value)}, so it is recorded again.'),
             step('min_stack.pop()', plan=1, tone='bad', title=lambda s: f'Pop {fmt(s._prev.stack[-1])} from both stacks',
                  say=lambda s: f'Both lose their top. The minimum drops back to {fmt(s.min_stack[-1])}, which was saved earlier, so nothing is recomputed.'),
             step('results.append(stack[-1])', plan=3, tone='info', before=True, title=lambda s: f'top → {fmt(s.stack[-1])}',
                  say='top reads the first stack and changes nothing.'),
             step('results.append(min_stack[-1])', plan=2, tone='good', before=True, title=lambda s: f'getMin → {fmt(s.min_stack[-1])}',
                  say='The answer is already on top of the second stack. One look, no search.')],
      facts=lambda s: [('minimum', fmt(s.min_stack[-1]) if s.min_stack else None, 'good')],
      outro='Every call touched only the tops of the stacks. The second stack costs extra memory and buys an instant getMin.')

# ---------------------------------------------------------------- 394 Decode String
example(394, {'s': 'a2[b3[c]]d'}, 'abcccbcccd')
def view(s):
    text = list(s.s or '')
    if s._phase == 'end' or s.decoded is None or s.start is None:
        return [array('Text', text, mark={i: 'done' for i in range(len(text))} if s._phase == 'end' else {})]
    if s.s[s.start:s.start + len(s.decoded)] == s.decoded:
        return [array('Text', text, mark=span(s.start, s.start + len(s.decoded) - 1, 'good'), ptr=[('new text', s.start, 'good')])]
    return [array('Text', text, mark=span(s.start, s.right, 'info'), ptr=[('open', s.left, 'info'), ('close', s.right, 'info')])]
scene(394, 'brute', view=view, start='while"["ins:',
      plan=['Find the innermost bracket pair', 'Repeat its text and splice it in'],
      intro='Brackets can nest: a repeat can sit inside another repeat. Work from the inside out: expand a pair with no brackets inside, and repeat until none are left.',
      steps=[step('decoded=', plan=0, tone='info', title=lambda s: f'Expand "{s.s[s.start:s.right + 1]}" to "{s.decoded}"',
                  calc=lambda s: f'{s.count} × "{s.s[s.left + 1:s.right]}"',
                  say='The last opening bracket is always the innermost one, so nothing inside this pair is still encoded.'),
             step('s=s[:start]', plan=1, tone='good', title=lambda s: f'Splice "{s.decoded}" in and drop the brackets',
                  calc=lambda s: f'"{s.s}"', say='Only the bracketed stretch changed. Everything outside it stays exactly as it was.')],
      facts=lambda s: [('brackets left', (s.s or '').count('['), 'info')] if s._phase != 'end' else [],
      outro=lambda s: f'No brackets remain, so "{s._result}" is the answer. Each pass rescanned the whole text, which is the cost a stack avoids.')

def view(s):
    chars = list(s.s or ''); i = s.index
    return [array('Input, read left to right', chars, ptr=[('now', i, 'active')] if i is not None and s._phase == 'step' else [],
                  mark={j: 'done' for j in range(len(chars))} if s._phase == 'end' else {j: 'done' for j in range(i or 0)}),
            chips('Text being built', [f'"{s.current}"'] if s.current else [], side=True),
            stack('Waiting: text and count', s.stack or [], show=lambda x: f'"{x[0]}" × {x[1]}', side=True)]
scene(394, 'fast', view=view, start='for index',
      plan=['Read letters into the text', 'Digits build the repeat count', '"[" saves the waiting text', '"]" repeats the text and joins it back'],
      intro='Read once, left to right. Keep the text being built and a stack of outer texts waiting to be finished. A "[" pushes the waiting text away; a "]" pops it and joins the repeated text back.',
      steps=[step('current+=char', plan=0, tone='move', where=lambda s: s.char.isalpha(), title=lambda s: f'Add the letter "{s.char}" to the text',
                  calc=lambda s: f'text being built: "{s.current}"', say=lambda s: 'This letter is inside a bracket, so it belongs to the text that will be repeated.' if s.stack else 'No bracket is open, so this letter is already part of the final answer.'),
             step('count=count*10+int(char)', plan=1, tone='info', title=lambda s: f'Digit {s.char}: the repeat count is now {s.count}',
                  say='Several digits can make one number, so shift the count one place and add the new digit.'),
             step('stack.append', plan=2, tone='info', title=lambda s: f'"[" saves "{s.stack[-1][0]}" and count {s.stack[-1][1]}',
                  say='The text before the bracket waits on the stack. The text inside the bracket starts again, empty.'),
             step('current=prefix+current*repetition', plan=3, tone='good', title=lambda s: f'"]": repeat "{s._prev.current}" {s.repetition} times',
                  calc=lambda s: f'"{s.prefix}" + "{s._prev.current}" × {s.repetition} = "{s.current}"', say='The repeated inside text is joined to the text that was waiting. That becomes the text being built again.')],
      facts=lambda s: [('text so far', s.current or '–', 'good'), ('waiting', len(s.stack or []), 'info')] if s._phase != 'end' else [],
      outro=lambda s: f'One pass produced "{s._result}". Each "]" closed the most recent "[", so the nesting was handled in order.')

# ---------------------------------------------------------------- 75 Sort Colors
example(75, {'nums': [2, 1, 0, 2, 1, 0]}, [0, 0, 1, 1, 2, 2])
COLOR_NAMES = ['red', 'white', 'blue']
def view(s):
    nums = list(s.nums or []); counts = s.counts or [0, 0, 0]; w = s.write
    if s._phase == 'end': ptr, mark = [], {i: 'done' for i in range(len(nums))}
    elif w is None: ptr, mark = ([('now', s.index, 'active')] if s.index is not None else []), {}
    else: ptr, mark = ([('write', w, 'active')] if w < len(nums) else []), {i: 'done' for i in range(w)}
    return [array('Colors, in the array', nums, ptr=ptr, mark=mark), array('Tally: how many of each', counts, heads=COLOR_NAMES)]
scene(75, 'brute', view=view, start='counts=',
      plan=['Tally each color', 'Write the colors back from the front'],
      intro='There are only three colors, written as 0, 1 and 2. Count how many of each there are, then rewrite the array from the front using those counts.',
      steps=[step('counts[number]+=1', plan=0, tone='info', title=lambda s: f'Tally one {COLOR_NAMES[s.number]} at position {s.index}',
                  calc=lambda s: f'{COLOR_NAMES[s.number]} count is now {s.counts[s.number]}',
                  say='Counting first moves nothing, so the array stays as it was while the tally is built.'),
             step('nums[write]=color', plan=1, tone='move', title=lambda s: f'Write {COLOR_NAMES[s.color]} at position {s.write}',
                  calc=lambda s: f'the tally says {s.counts[s.color]} {COLOR_NAMES[s.color]}',
                  say='The tally decides how many slots this color gets. Each write fills the next free position from the front.')],
      outro='Two passes: one to count, one to write. It works because only three colors exist, so the tally fits in three numbers.')

def view(s):
    nums = list(s.nums or []); n = len(nums); label = 'Reds | checked whites | unknown | blues'
    if s._phase == 'end': return [array(label, nums, mark={i: 'done' for i in range(n)})]
    low, mid, high = s.low or 0, s.mid, s.high
    if mid is None or high is None: return [array(label, nums)]
    settled = {**{i: 'done' for i in range(low)}, **{i: 'done' for i in range(high + 1, n)}}
    return [array(label, nums, ptr=[('low', low, 'info'), ('mid', mid, 'active'), ('high', high, 'alt')], mark=settled)]
def red75(s): return s.low != s._prev.low
scene(75, 'fast', view=view, start='while mid<=high',
      plan=['Red at mid: swap it into the front zone', 'Blue at mid: swap it into the back zone', 'White: leave it and move mid on'],
      intro='Three pointers split the array: reds before low, blues after high, and checked whites from low up to mid. Everything from mid to high is still unknown.',
      steps=[step('high-=1', plan=1, tone='move', title=lambda s: f'Blue at position {s.mid}: send it to the back' if s.mid != s.high + 1 else f'Blue at position {s.mid} is already at the back',
                  calc=lambda s: f'swap positions {s.mid} and {s.high + 1}',
                  say=lambda s: 'The back zone grows by one. The value that arrived at mid has not been checked, so mid stays where it is.' if s.mid <= s.high else 'The back zone grows by one, and nothing unknown is left.'),
             step('mid+=1', plan=lambda s: 0 if red75(s) else 2, tone=lambda s: 'good' if red75(s) else 'info',
                  title=lambda s: (f'Red at position {s._prev.mid}: swap it to position {s._prev.low}' if s._prev.mid != s._prev.low else f'Red at position {s._prev.mid} is already in place') if red75(s) else f'White at position {s._prev.mid} stays',
                  say=lambda s: ('A checked white comes back to mid, so both low and mid can move on.' if s._prev.mid != s._prev.low else 'No white has been collected yet, so low and mid move on together.') if red75(s) else 'White belongs in the middle, so only mid moves on.')],
      facts=lambda s: [('reds placed', s.low, 'good'), ('blues placed', len(s.nums) - 1 - s.high, 'info')] if s.low is not None and s.high is not None else [],
      outro='Reds are at the front, blues at the back and whites in between. One pass, constant extra space and no counting.')

# ---------------------------------------------------------------- 153 Find Minimum in Rotated Sorted Array
def view(s):
    nums = list(s.nums or []); now = s.index if s._phase == 'step' else None
    best_i = nums.index(s.best) if s.best in nums else None
    mark = {best_i: 'good' if s._phase == 'end' else 'info'} if best_i is not None else {}
    return [array('Rotated list: smallest so far is marked', nums, ptr=[('now', now, 'active')] if now is not None else [], mark=mark)]
scene(153, 'brute', view=view, start='for index',
      plan=['Start with the first value as the best', 'Keep the smaller of best and each value'],
      intro='A rotated sorted list has its smallest value somewhere in the middle. The simplest sure method checks every value and keeps the smallest.',
      steps=[step('best=min', plan=1, tone=lambda s: 'good' if s.best != s._prev.best else 'info',
                  title=lambda s: f'Best starts at {s.best}' if s.index == 0 else (f'{s.number} is the new smallest' if s.best != s._prev.best else f'{s.number} is not smaller than {s.best}'),
                  say=lambda s: f'The first value, {s.best}, is the only one seen, so it is the smallest for now.' if s.index == 0 else f'{s.number} drops below {s._prev.best}. In a rotated list this drop is the minimum, but a plain scan cannot tell and reads on.' if s.best != s._prev.best else f'The best stays {s.best}. This comparison teaches nothing about the other values.')],
      facts=lambda s: [('smallest so far', s.best, 'info')],
      outro=lambda s: f'The smallest value is {s._result}. Every value was compared, so this scan needed one comparison per value.')

def view(s):
    nums = list(s.nums or []); n = len(nums); l, r, mid = s.left, s.right, s.mid
    label = 'Rotated list: the search range is shaded'
    if s._phase == 'end': return [array(label, nums, ptr=[('answer', l, 'good')], mark={l: 'good'} if l is not None else {})]
    if l is None or r is None: return [array(label, nums)]
    ptr = [('left', l, 'info'), ('right', r, 'alt')] + ([('mid', mid, 'active')] if mid is not None else [])
    return [array(label, nums, ptr=ptr, window=(l, r, 'info'), mark={i: 'dim' for i in range(n) if i < l or i > r})]
scene(153, 'fast', view=view, start='while left<right',
      plan=['Look at the middle value', 'Middle above the right end: the break is to the right', 'Otherwise the break is at mid or to its left'],
      intro='The list is sorted in two pieces. Comparing the middle with the right end tells which piece contains the smallest value, so half the list can be dropped each round.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', title=lambda s: f'Middle is {s.nums[s.mid]}, at position {s.mid}',
                  calc=lambda s: f'{s.nums[s.mid]} compared with the right end, {s.nums[s.right]}',
                  say=lambda s: f'Is {s.nums[s.mid]} bigger than {s.nums[s.right]}? If so, the list must drop somewhere between them.'),
             step('left=mid+1', plan=1, tone='move', title=lambda s: f'{s.nums[s.mid]} is above the right end',
                  say=lambda s: f'Going right, {s.nums[s.mid]} must fall back to reach {s.nums[s.right]}. The smallest value is after mid, so mid and everything before it go.'),
             step('right=mid', plan=2, tone='info', title=lambda s: f'{s.nums[s.mid]} is not above the right end',
                  say=lambda s: f'{s.nums[s.mid]} up to {s.nums[s.right]} rises with no drop, so nothing after mid is smaller than {s.nums[s.mid]}. Keep mid as a candidate.')],
      facts=lambda s: [('candidates left', s.right - s.left + 1, 'info')] if s.left is not None and s.right is not None else [],
      outro=lambda s: f'The range shrank to one position, holding {s._result}. Each round dropped half, so the search took a few rounds.')

# ---------------------------------------------------------------- 33 Search in Rotated Sorted Array
def view(s):
    nums = list(s.nums or []); i = s.index if s._phase == 'step' else None
    if s._phase == 'end': return [array('Positions, left to right', nums, ptr=[('found', s._result, 'good')], mark={s._result: 'good'})]
    return [array('Positions, left to right', nums, ptr=[('now', i, 'active')] if i is not None else [],
                  mark={**{j: 'dim' for j in range(i or 0)}, **({i: 'good'} if s._branch else {})})]
scene(33, 'brute', view=view, start='for index',
      plan=['Look at each position in turn', 'Compare the value with the target', 'Return the first match'],
      intro=lambda s: f'Find where {s.target} sits. The list is in two sorted pieces, but the simplest sure method checks each position until the target appears.',
      steps=[step('if number==target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{s.number} at position {s.index} is the target' if s._branch else f'{s.number} at position {s.index} is not {s.target}',
                  say=lambda s: 'The target is found, so this position is the answer.' if s._branch else 'Keep going: the target may be further along.')],
      facts=lambda s: [('target', s.target, 'alt')],
      outro=lambda s: f'The target is at position {s._result}. The scan compared values one by one and never used the sorted pieces.')

def view(s):
    nums = list(s.nums or []); n = len(nums); l, r, mid = s.left, s.right, s.mid
    label = 'Shaded: live range. Pink: the half found to be in order'
    if s._phase == 'end' or s._ret is not None:
        at = s._result if s._phase == 'end' else s._ret
        return [array(label, nums, ptr=[('found', at, 'good')], mark={at: 'good'})]
    if l is None or r is None: return [array(label, nums)]
    ptr = [('left', l, 'info'), ('right', r, 'alt')] + ([('mid', mid, 'active')] if mid is not None else [])
    mark = {i: 'dim' for i in range(n) if i < l or i > r}
    if s._branch is not None and mid is not None:
        mark.update({i: 'pink' for i in (range(l, mid + 1) if s._branch else range(mid, r + 1))})
    return [array(label, nums, ptr=ptr, window=(l, r, 'info'), mark=mark)]
scene(33, 'fast', view=view, start='while left<=right',
      plan=['Check the middle position', 'Find which half is in order', 'Keep the side that can hold the target', 'Found it'],
      intro='Each round looks at the middle. One half of a rotated list is always in order, so we can test whether the target falls inside that ordered half, and drop the other half if not.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', title=lambda s: f'Middle is {s.nums[s.mid]}, at position {s.mid}',
                  say='The middle splits the live range into two halves. At least one of them is in order.'),
             step('if nums[left]<=nums[mid]', plan=1, tone='info', title=lambda s: 'The left half is in order' if s._branch else 'The right half is in order',
                  calc=lambda s: f'{s.nums[s.left]} ≤ {s.nums[s.mid]}' if s._branch else f'{s.nums[s.left]} > {s.nums[s.mid]}',
                  say=lambda s: (f'The left half is just {s.nums[s.mid]}, and one value is always in order.' if s.left == s.mid else f'From {s.nums[s.left]} to {s.nums[s.mid]} there is no drop, so the target is there only if it lies between them.') if s._branch else f'The left half drops somewhere, so the other half, {s.nums[s.mid]} to {s.nums[s.right]}, must be the ordered one.'),
             step('right=mid-1', plan=2, tone='move', title=lambda s: f'Keep positions {s.left} to {s.right}' if s.left < s.right else f'Only position {s.left} is left',
                  say=lambda s: f'{s.target} is between {s.nums[s.left]} and {s.nums[s.mid]}, inside the ordered left half. Drop mid and everything right of it.' if s.nums[s.left] <= s.nums[s.mid] else f'{s.target} is not between {s.nums[s.mid]} and {s.nums[s._prev.right]}, the ordered right half, so it must be on the left.'),
             step('left=mid+1', plan=2, tone='move', title=lambda s: f'Keep positions {s.left} to {s.right}' if s.left < s.right else f'Only position {s.left} is left',
                  say=lambda s: f'{s.target} is not between {s.nums[s._prev.left]} and {s.nums[s.mid]}, the ordered left half, so search to the right.' if s._prev.left != s.mid and s.nums[s._prev.left] <= s.nums[s.mid] else f'{s.target} is not {s.nums[s.mid]}, the only value in the left half, so search to the right.' if s._prev.left == s.mid else f'{s.target} is between {s.nums[s.mid]} and {s.nums[s.right]}, inside the ordered right half. Drop mid and everything left of it.'),
             step('return mid', plan=3, tone='good', title=lambda s: f'Found the target at position {s._ret}', say='The middle value equals the target, so this position is the answer.')],
      facts=lambda s: [('target', s.target, 'alt')],
      outro=lambda s: f'The target is at position {s._result}. Each round dropped half the positions, so the search needed only a few rounds.')

# ---------------------------------------------------------------- 875 Koko Eating Bananas
example(875, {'piles': [3, 6, 7, 11, 14], 'h': 11}, 5)
def pile_view(s, speed):
    hrs = [-(-p // speed) for p in s.piles] if speed else None
    return array('Piles, with the hours each one takes', s.piles, index=False, heads=[f'{x} h' for x in hrs] if hrs else ['' for _ in s.piles])
def view(s):
    v = s.speed; ok = s.hours is not None and s.hours <= s.h
    return [numline('Eating speed', 1, max(s.piles), ptr=[('try', v, 'good' if ok else 'active')], mark={**{x: 'bad' for x in range(1, v or 1)}, **({v: 'good' if ok else 'bad'} if v else {})}), pile_view(s, v)]
hours_calc = lambda v: lambda s: ' + '.join(str(-(-p // s[v])) for p in s.piles) + f' = {s.hours} hours'
scene(875, 'brute', view=view, plan=['Pick the next speed', 'Add up the hours for all piles', 'First speed that fits the limit wins'],
      intro=lambda s: f'Koko has {s.h} hours and eats from one pile per hour. Try speeds from 1 upward until everything is finished in time.',
      steps=[step('if hours<=h', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad', calc=hours_calc('speed'), title=lambda s: f'Speed {s.speed} is ' + ('fast enough' if s._branch else 'too slow'),
                  say=lambda s: f'It fits in {s.h} hours, and every slower speed failed.' if s._branch else f'That is over the limit of {s.h}. Try one banana per hour more.')],
      facts=lambda s: [('hours allowed', s.h, 'alt'), ('hours needed', s.hours)], outro=lambda s: f'Speed {s._result} is the slowest that works. Each speed was tested in turn, however many there are.')
def view(s):
    v = s.mid if s._phase == 'step' else None; moved = s._phase == 'step' and s.hours is not None and (s.left == s.mid + 1 or s.right == s.mid) if s.mid is not None else False
    ok = s.hours is not None and s.hours <= s.h
    return [numline('Eating speed: blue is still possible', 1, max(s.piles), window=(s.left or 1, s.right or max(s.piles)),
                    ptr=[('low', s.left, 'info'), ('high', s.right, 'alt')] + ([('answer', s._result, 'good')] if s._phase == 'end' else []), mark={v: 'good' if ok else 'bad'} if v else {s._result: 'good'} if s._phase == 'end' else {}),
            pile_view(s, v or s._result)]
scene(875, 'fast', view=view, start='while left<right',
      plan=['Try the middle speed', 'Fast enough? Drop everything faster', 'Too slow? Drop it and everything slower'],
      intro='If a speed works, every faster speed works too. That one-way pattern means each test can rule out half of the remaining speeds.',
      steps=[step('if hours<=h', plan=0, tone=lambda s: 'good' if s._branch else 'bad', calc=hours_calc('mid'), title=lambda s: f'Speed {s.mid} is ' + ('fast enough' if s._branch else 'too slow'),
                  say=lambda s: f'{s.hours} hours against a limit of {s.h}. ' + ('It may be the answer, but something slower might also work.' if s._branch else 'Anything slower would take even longer.')),
             step('right=mid', plan=1, tone='move', title=lambda s: f'Keep speeds {s.left} to {s.right}', say=lambda s: f'{s.mid} stays as a candidate; everything faster is unnecessary.'),
             step('left=mid+1', plan=2, tone='move', title=lambda s: f'Keep speeds {s.left} to {s.right}', say=lambda s: f'{s.mid} failed, so it goes along with everything slower.')],
      facts=lambda s: [('hours allowed', s.h, 'alt'), ('hours needed', s.hours if s._phase == 'step' else None)], outro=lambda s: f'Only speed {s._result} is left. Halving replaced a test of every speed.')

# ---------------------------------------------------------------- 22 Generate Parentheses
def cand(s): return ''.join(s.choices or ())
def fail_at(choices):
    bal = 0
    for k, ch in enumerate(choices):
        bal += 1 if ch == '(' else -1
        if bal < 0: return k
    return None
example(22, {'n': 3}, ['((()))', '(()())', '(())()', '()(())', '()()()'])
def view(s):
    ch = list(s.choices or ()); good = bool(s.answer) and s.answer[-1] == cand(s) and s._phase == 'step'
    k = fail_at(ch) if ch else None
    unclosed = s.balance is not None and s.balance > 0 and s._branch is not None and k is None
    waiting = []
    for i, c in enumerate(ch):
        if c == '(': waiting.append(i)
        elif waiting: waiting.pop()
    mark = {i: 'good' for i in range(len(ch))} if good else {i: 'bad' for i in waiting} if unclosed else {i: ('bad' if i == k else 'dim') for i in range(k, len(ch))} if k is not None else {}
    return [array('Candidate, left to right', ch, mark=mark if s._phase == 'step' else {}), chips('Valid strings found', s.answer or [], side=True)]
scene(22, 'brute', view=view, start='for choices',
      plan=['Try every mix of openers and closers', 'Drop any candidate whose balance dips below zero', 'Keep the candidates that end at zero'],
      intro='Try every string made of "(" and ")" of the required length. Keep only the ones that are balanced. This tests far more strings than needed.',
      steps=[step('break', plan=1, tone='bad', title=lambda s: f'Reject "{cand(s)}": a closer is too early',
                  calc=lambda s: f'balance drops to {fmt(s.balance)}', say='Balance means openers minus closers. Below zero, a closer has no opener, and nothing later can repair that.'),
             step('if balance==0', plan=2, tone='bad', where=lambda s: s.balance != 0 and not (s._prev and (s._prev.balance or 0) > 0),
                  title=lambda s: f'Reject "{cand(s)}": openers left open', calc=lambda s: f'balance ends at {s.balance}',
                  say='No closer came too early, but some openers never close. Other strings that fail this way are not all shown.'),
             step('answer.append', plan=2, tone='good', title=lambda s: f'"{cand(s)}" is balanced and kept',
                  say='Every opener found its closer and the balance ends at zero.')],
      facts=lambda s: [('valid so far', len(s.answer or []), 'good')],
      condense=(14, 4),
      outro=lambda s: f'{len(s._result)} balanced strings. The search built every candidate in full, which is far more work than needed.')

def view(s):
    return [calltree('Choices so far (each box is the text so far)', s, name=lambda c: f'"{c.path}"'),
            chips('Strings saved', s.answer or [], side=True)]
scene(22, 'fast', view=view,
      plan=['Add an opener while openers remain', 'Add a closer only when it closes an opener', 'Save a string once it is full'],
      intro='Build each string one bracket at a time. Only two choices exist, and both keep the string valid: add an opener while openers remain, or add a closer if there is an opener still open.',
      steps=[step('backtrack(path+"(",opened+1,closed)', before=True, plan=0, tone='move', title=lambda s: f'Add "(" after "{s.path}"' if s.path else 'Start with "("',
                  calc=lambda s: f'openers used: {s.opened} of {s._args["n"]}', say=lambda s: f'{s._args["n"] - s.opened} opener{"s are" if s._args["n"] - s.opened > 1 else " is"} still unused, so another "(" is allowed.'),
             step('backtrack(path+")",opened,closed+1)', before=True, plan=1, tone='move', title=lambda s: f'Add ")" after "{s.path}"',
                  calc=lambda s: f'{s.opened} opened − {s.closed} closed = {s.opened - s.closed} waiting', say=lambda s: f'{s.opened - s.closed} opener{"s are" if s.opened - s.closed > 1 else " is"} waiting for a partner, so ")" keeps the string valid.'),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Save "{s.path}"', say=lambda s: f'All {s._args["n"]} openers and {s._args["n"]} closers are used, and no closer ever came too early.')],
      facts=lambda s: [('strings saved', len(s.answer or []), 'good')],
      outro=lambda s: f'{len(s._result)} strings. Only valid choices were ever made, so no candidate had to be thrown away.')

# ---------------------------------------------------------------- 78 Subsets
def view(s):
    n = len(s.nums); cur = s.current or []
    return [array('Numbers: take the ones whose switch is on', s.nums, index=False, heads=['on' if s.mask is not None and s.mask >> i & 1 else 'off' for i in range(n)], mark={i: 'good' if s.mask >> i & 1 else 'dim' for i in range(n)} if s.mask is not None and s._phase != 'end' else {}),
            chips('Subsets found', [fmt(x) for x in s.answer or []])]
scene(78, 'brute', view=view, start='for mask',
      plan=['Take the next on/off combination', 'Collect the numbers switched on', 'Save that subset'],
      intro=lambda s: f'Every number is either in or out. {len(s.nums)} yes/no switches give {2 ** len(s.nums)} combinations, one per subset.',
      steps=[step('answer.append', plan=2, tone='good', title=lambda s: f'Combination {s.mask + 1}: {fmt(s.current)}', say=lambda s: 'All switches off gives the empty subset.' if not s.current else f'Taking {", ".join(map(str, s.current))} and leaving out the rest gives a new subset.')],
      facts=lambda s: [('subsets', len(s.answer or []), 'good')], outro=lambda s: f'All {len(s._result)} subsets, one for each combination of switches.')
def view(s):
    return [calltree('Choices explored (each box is the subset so far)', s, name=lambda c: label78(s, c), only='backtrack'), chips('Subsets found', [fmt(x) for x in s.answer or []])]
def label78(s, c):
    picks, by = [], {x.id: x for x in s._calls}
    while c is not None and c.name == 'backtrack':
        if c.start: picks.append(s.nums[c.start - 1])
        c = by.get(c.parent)
    return '{' + ', '.join(map(str, reversed(picks))) + '}'
scene(78, 'fast', view=view,
      plan=['Save the current subset', 'Add one later number and explore', 'Take it back out, try the next'],
      intro='Build subsets by adding one number at a time, always from further right. Going right only means no subset appears twice.',
      steps=[step('answer.append', plan=lambda s: 1 if s.path else 0, tone='good', title=lambda s: f'Add {s.path[-1]}, save {fmt(s.path)}' if s.path else 'Save the empty subset', say=lambda s: 'The empty choice is already a valid subset.' if not s.path else 'Every point in the exploration is a subset in its own right.' + ('' if s.start < len(s.nums) else ' No numbers remain to its right, so this branch ends.')),
             step('path.pop()', plan=2, tone='bad', title=lambda s: f'Take {s.nums[s.index]} back out', say=lambda s: f'Everything containing this choice is done. Return to {fmt(s.path)} and ' + ('try the next number.' if s.index < len(s.nums) - 1 else 'go back up: nothing is left to add here.'))],
      facts=lambda s: [('current subset', fmt(s.path or []), 'active'), ('subsets', len(s.answer or []), 'good')], outro=lambda s: f'Every branch is explored: {len(s._result)} subsets, none repeated.')

# ---------------------------------------------------------------- 215 Kth Largest Element
example(215, {'nums': [3, 2, 7, 5, 6, 4], 'k': 3}, 5)
def view(s):
    r = s.ranked; i = s._sub; end = s._phase == 'end'
    return [array('Input', s.nums, small=True, index=False), array('Sorted, largest first', r or [''] * len(s.nums), ptr=[('rank ' + str(i + 1), i, 'good' if i == s.k - 1 else 'active')] if i is not None else [(f'rank {s.k}', s.k - 1, 'good')] if end else [], mark={**{j: 'dim' for j in range(i or 0)}} if i is not None else {s.k - 1: 'good'} if end else {})]
scene(215, 'brute', view=view, plan=['Sort everything, largest first', 'Count down to rank k'],
      intro=lambda s: f'We want the number with rank {s.k} from the top. Sorting puts every number at its rank.',
      steps=[step('ranked=sorted', plan=0, tone='move', title='Sort the whole array', say='Every number is now at its rank. This also orders numbers we never needed.'),
             step('return', plan=1, tone=lambda s: 'good' if s._sub == s.k - 1 else 'info', expand=lambda s: range(s.k), title=lambda s: f'Rank {s._sub + 1} is {s.ranked[s._sub]}', say=lambda s: 'This is the rank we want.' if s._sub == s.k - 1 else 'Larger than the answer, so step past it.')],
      facts=lambda s: [('k', s.k, 'alt')], outro=lambda s: f'{s._result} has rank {s.k}. Only one position mattered, yet all of them were sorted.')
def view(s):
    i = s.index if s._phase != 'end' else None
    return [array('Numbers, read left to right', s.nums, ptr=[('now', i, 'active')], mark={j: 'dim' for j in range(i if i is not None else len(s.nums) if s._phase == 'end' else 0)}), heap(f'The {s.k} largest so far (smallest on top)', s.heap or [], mark={0: 'good' if s._phase == 'end' else 'info'})]
scene(215, 'fast', view=view, start='for index',
      plan=['Add the next number', 'Too many? Remove the smallest', 'The top is the kth largest'],
      intro=lambda s: f'Keep only the {s.k} largest numbers seen so far. A heap keeps the smallest of them on top, ready to be replaced.',
      steps=[step('heapq.heappush', plan=0, tone='info', title=lambda s: f'Add {s.number}', say=lambda s: f'{len(s.heap)} kept, and we have room for {s.k}.' if len(s.heap) <= s.k else f'That makes {len(s.heap)}, one more than the {s.k} we need.'),
             step('heapq.heappop', plan=1, tone='bad', title=lambda s: f'Remove {min(s._prev.heap)}', say=lambda s: f'{s.k} numbers are at least as large, so {min(s._prev.heap)} can never be the answer.')],
      facts=lambda s: [('k', s.k, 'alt'), ('kept', len(s.heap or []))], outro=lambda s: f'The top of the heap, {s._result}, is the smallest of the {s.k} largest: exactly rank {s.k}.')

# ---------------------------------------------------------------- 981 Time Based Key-Value Store
example(981, {'operations': [['set', 'foo', 'a', 2], ['set', 'bar', 'x', 3], ['set', 'foo', 'b', 5], ['set', 'foo', 'c', 8], ['set', 'foo', 'd', 11], ['get', 'foo', 6], ['get', 'foo', 1], ['get', 'foo', 12]]},
        [None, None, None, None, None, 'b', '', 'd'])
ops981 = lambda s: [f'set {o[1]}={o[2]} @{o[3]}' if o[0] == 'set' else f'get {o[1]} @{o[2]}' for o in s.operations or []]
def base981(s, mark, ptr, window=None):
    cur = len(s.results or []) if s._phase != 'end' else None
    recs = (s.storage or {}).get(s.key, [])
    done = list(s.results or []) + ([s.answer] if s._sub == 'return' else [])
    return [ops('Calls, one at a time (@ is the time)', ops981(s), current=cur, results=['""' if r == '' else r for r in done]),
            array('Records of the key in this call, oldest first', [v for _, v in recs], index=False, heads=[f't={t}' for t, _ in recs], mark=mark, ptr=ptr, window=window),
            mapping('Records stored per key', s.storage or {}, side=True, value=len)]
def answered981(s, recs):
    return next((i for i, (_, v) in enumerate(recs) if v == s.answer), None) if s.answer else None
def view(s):
    mark, ptr = {}, []
    recs = (s.storage or {}).get(s.key, [])
    if s._phase == 'step' and s.action == 'get' and s.time is not None and recs:
        i = next((i for i, r in enumerate(recs) if r[0] == s.time), None)
        best = answered981(s, recs)
        if best is not None: mark[best] = 'good'
        if i is not None and s.time > s.timestamp: mark[i] = 'bad'
        ptr = [('now', i, 'bad' if s.time > s.timestamp else 'active')]
    elif s._phase == 'step' and s.action == 'set': mark = {len(recs) - 1: 'info'}
    return base981(s, mark, ptr)
set_say = lambda s: f'Set times only increase, so adding {s.value} at time {s.timestamp} to the end keeps the records of "{s.key}" sorted by time.'
scene(981, 'brute', view=view,
      plan=['set: add the record at the end', 'get: read records from oldest', 'Stop at the first record that is too late'],
      intro='get asks for the value a key had at a given time: the latest record saved at or before it. The direct way reads the records of that key from the oldest.',
      steps=[step('storage.setdefault', plan=0, tone='move', title=lambda s: f'set {s.key} = {s.value} at time {s.timestamp}', say=set_say),
             step('answer=value', plan=1, tone='good', title=lambda s: f't={s.time} is not after {s.timestamp}: keep "{s.value}"',
                  say=lambda s: f'"{s.value}" is the best answer so far. A later record may still be early enough.'),
             step('break', plan=2, tone='bad', title=lambda s: f't={s.time} is after {s.timestamp}: stop',
                  say='Records are sorted by time, so this one and all later ones are too late.'),
             step('results.append(answer)', plan=2, tone='info', before=True, expand=lambda s: ['return'], title=lambda s: f'get returns "{s.answer}"',
                  say=lambda s: f'No record was saved at or before time {s.timestamp}, so the answer is an empty string.' if not s.answer else f'"{s.answer}" is the latest value saved at or before time {s.timestamp}.')],
      facts=lambda s: [('asked time', s.timestamp, 'alt'), ('best so far', f'"{s.answer}"', 'good')] if s.action == 'get' and s._phase == 'step' else [],
      outro='Every get walked forward one record at a time. With thousands of records per key that is slow, although they are already sorted.')

def view(s):
    mark, ptr, window = {}, [], None
    recs = (s.storage or {}).get(s.key, [])
    if s._phase == 'step' and s.action == 'get' and s.left is not None:
        best = answered981(s, recs)
        window = (s.left, s.right)
        mark = {i: 'dim' for i in range(len(recs)) if i < s.left or i > s.right}
        if best is not None: mark[best] = 'good'
        ptr = [('mid', s.mid, 'active')] if s.mid is not None and s._ret is None and s._branch is None and s.results is not None else []
    elif s._phase == 'step' and s.action == 'set': mark = {len(recs) - 1: 'info'}
    return base981(s, mark, ptr, window)
def probe981(s): return s.records[s.mid][0]
scene(981, 'fast', view=view,
      plan=['set: add the record at the end', 'get: check the middle record', 'Early enough: save it, search later', 'Too late: search earlier'],
      intro='The records of a key are already sorted by time. So get can binary search for the last record that is not after the asked time.',
      steps=[step('storage.setdefault', plan=0, tone='move', title=lambda s: f'set {s.key} = {s.value} at time {s.timestamp}', say=set_say),
             step('answer=""', plan=1, tone='info', title=lambda s: f'get {s.key} at time {s.timestamp}',
                  say=lambda s: f'All {len(s.records)} records of "{s.key}" could be the answer. None is chosen yet.'),
             step('mid=(left+right)//2', plan=1, tone='info', title=lambda s: f'Check the middle record, t={probe981(s)}',
                  calc=lambda s: f'is {probe981(s)} ≤ {s.timestamp}?', say='One look at the middle settles half of the remaining records.'),
             step('left=mid+1', plan=2, tone='good', title=lambda s: f't={probe981(s)} is early enough',
                  say=lambda s: f'Save "{s.answer}". Anything older than this is worse, so only newer records can improve it.'),
             step('right=mid-1', plan=3, tone='bad', title=lambda s: f't={probe981(s)} is too late',
                  say='This record and every newer one are after the asked time. Drop them all.'),
             step('results.append(answer)', plan=2, tone='info', before=True, expand=lambda s: ['return'], title=lambda s: f'get returns "{s.answer}"',
                  say=lambda s: 'No records remain and none was early enough, so the answer is an empty string.' if not s.answer else f'No records remain to check, and "{s.answer}" is the latest one that was early enough.')],
      facts=lambda s: [('asked time', s.timestamp, 'alt'), ('best so far', f'"{s.answer}"', 'good')] if s.action == 'get' and s._phase == 'step' and s.answer is not None else [],
      outro='Each get halved the records instead of walking through them. set stayed a single append because times arrive in order.')

# ---------------------------------------------------------------- 23 Merge k Sorted Lists
example(23, {'lists': [[1, 4], [1, 3], [2, 6]]}, [1, 1, 2, 3, 4, 6])
def rows23(s): return [chain(h) for h in s._init.lists]
def still(s):
    """The input lists as they were given (for drawing where each node came from)."""
    return State({}, _nodes=s._init._nodes, _init=s._init)
def input23(s, taken, ptr, label='The sorted lists (green = already taken)'):
    return linked(label, still(s), rows=rows23(s), ptr=ptr, mark={n: 'done' for n in taken})
def view(s):
    cur = s.current if s._phase == 'step' and s._call is not None and s.value is not None and s.tail is None else None
    values = s.values or []
    built = chain(s.dummy.next) if s.dummy is not None else []
    seen = [n for r in rows23(s) for n in r]
    taken = seen[:len(values)] if s.tail is None else seen
    return [input23(s, taken if s._phase != 'end' else [], [('now', taken[-1], 'active')] if s.tail is None and taken and s._phase == 'step' and s._prev is not None and len(s._prev.values or []) < len(values) else [], 'The sorted lists (green = value collected)'),
            chips('Collected values', values, mark={len(values) - 1: 'info'} if values and s.dummy is None and s._phase == 'step' else {}),
            linked('New list', s, rows=[built], ptr=[('tail', s.tail, 'good')] if s.tail is not None and s._phase != 'end' else [])]
scene(23, 'brute', view=view, start='for head',
      plan=['Collect every value from every list', 'Sort all the values', 'Build a new list from them'],
      intro='Each list is already sorted. The direct way ignores that: pour all values into one array, sort it, and build a fresh list.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Collect {s.values[-1]}',
                  say=lambda s: f'{len(s.values)} value{"s" if len(s.values) > 1 else ""} collected. The order between lists is not used.'),
             step('values.sort', plan=1, tone='move', title='Sort all the values',
                  say='Sorting puts them in order from scratch, although each list arrived already sorted.'),
             step('tail=tail.next', plan=2, tone='good', title=lambda s: f'Append {s.value} to the new list',
                  say=lambda s: 'A new node is created after the dummy, so the new list has its first value.' if len(chain(s.dummy.next)) == 1 else f'A new node is created for value number {len(chain(s.dummy.next))} in sorted order.')],
      condense=(16, 4),
      outro='The result is correct, but sorting redid ordering work the input already had, and every node was built again.')

def view(s):
    heap_ = s.heap or []
    built = chain(s.dummy.next) if s.dummy is not None else []
    taken = {n.id for n in built}
    nodes = [n for r in rows23(s) for n in r]
    fronts = [('front', x[2], 'info') for x in heap_] if s._phase == 'step' else []
    return [input23(s, [n for n in nodes if n.id in taken] if s._phase != 'end' else nodes, fronts),
            chips('Heap: front values, smallest first', sorted(x[0] for x in heap_), mark={0: 'active'} if heap_ else {}, side=True),
            linked('Merged list', State({}, _nodes=s._nodes, _prev=s._prev, _init=s._init) if built else s, rows=[built], ptr=[('tail', s.tail, 'good')] if s.tail is not None and s._phase != 'end' else [], mark={s.node: 'good'} if s.node is not None and s._phase == 'step' else {})]
scene(23, 'fast', view=view, start='for head',
      plan=['Put the first node of each list in a heap', 'Take the smallest and append it', 'Put that node\'s successor in the heap'],
      intro='The smallest remaining value must be at the front of one of the lists. So only the front nodes need comparing, and a heap finds the smallest of them quickly.',
      steps=[step('heapq.heappush(heap,(head.val', plan=0, tone='info', title=lambda s: f'Front of list {len(s.heap)} enters: {s.head.val}',
                  say='Nodes further back cannot be smaller than the front of their own list, so they wait.'),
             step('heapq.heappush(heap,(next_node.val', plan=2, tone='good', title=lambda s: f'Take {s.node.val}, then add {s.next_node.val}',
                  say=lambda s: f'{s.node.val} was the smallest front, so it joins the result. {s.next_node.val} is now the front of that list and enters the heap.'),
             step('tail.next=None', plan=1, tone='good', where=lambda s: s.next_node is None, title=lambda s: f'Take {s.node.val}: its list is used up',
                  say=lambda s: f'{s.node.val} joins the result. Nothing follows it, so the heap shrinks.')],
      outro='Existing nodes were relinked in order. Each one passed once through a heap that never held more than one node per list.')

# ---------------------------------------------------------------- 25 Reverse Nodes in k-Group
example(25, {'head': [1, 2, 3, 4, 5, 6, 7, 8], 'k': 3}, [3, 2, 1, 6, 5, 4, 7, 8])
def orig_next(s, n):
    row = chain(s._init.head); i = row.index(n)
    return row[i + 1] if i + 1 < len(row) else None
def groups25(s):
    """One row per group, so arrows that jump between groups stay readable."""
    row = chain(s._init.head)
    return [row[i:i + s._init.k] for i in range(0, len(row), s._init.k)]
def view(s):
    nodes = s.nodes or []
    ptr, mark = [], {}
    if s._phase == 'end': ptr = [('new head', s._ret, 'good')]
    elif s.index is not None: ptr = [('rewired', s.nodes[s.index], 'active')]
    g = s.start if s._phase == 'step' and s.index is None else None
    if g is not None: mark = {i: 'active' for i in range(g, g + s.k)}
    return [linked('List, one group per row', s, rows=groups25(s), ptr=ptr),
            array('Saved nodes, in the order they should end up', [n.val for n in nodes], index=False, mark=mark)]
scene(25, 'brute', view=view, start='while current',
      plan=['Save every node in an array', 'Reverse each full group in the array', 'Rewire the arrows in array order'],
      intro=lambda s: f'Every full group of {s.k} nodes must be reversed, and a shorter tail stays as it is. Reversing is easy in an array, so copy the node references there.',
      steps=[step('nodes.append', plan=0, tone='info', where=lambda s: s.current.next is None, title=lambda s: f'Save all {len(s.nodes)} nodes',
                  say='The array holds the nodes themselves, not new copies. The list is not changed yet.'),
             step('nodes[start:start+k]=', plan=1, tone='move', title=lambda s: f'Reverse the group at positions {s.start} to {s.start + s.k - 1}',
                  say=lambda s: f'Only the array order changes. {len(s.nodes) % s.k} node{"s" if len(s.nodes) % s.k != 1 else ""} at the end can never fill a group of {s.k}.'),
             step('nodes[index].next=', plan=2, tone='good', where=lambda s: s.nodes[s.index].next != orig_next(s, s.nodes[s.index]),
                  title=lambda s: f'Point {fmt(s.nodes[s.index])} to {fmt(s.nodes[s.index + 1])}',
                  say='Each node points to its neighbour in the array. Arrows that are already right are not shown.')],
      outro='The list now follows the array order. It worked, at the cost of one extra reference per node.')

def view(s):
    if s._phase == 'end': return [linked('List, one group per row', s, rows=groups25(s), ptr=[('new head', s._ret, 'good')])]
    flipping = s._prev is not None and s.previous is not None
    ptr, mark = [], {}
    if s._branch and s.kth_node is None: ptr = [('before', s.group_prev, 'good')]
    elif s._ret is None and s.group_prev is not None:
        ptr = [('before', s.group_prev, 'good')]
        if s.current is not None and s.next_node is not None and s.current == s.next_node: pass
        if s.kth_node is not None: ptr.append(('kth', s.kth_node, 'alt'))
    if s.current is not None and s.next_node is not None and s.current != s.group_next and s.current != s.next_node:
        ptr = [('before', s.group_prev, 'good'), ('curr', s.current, 'active'), ('next', s.next_node, 'info')]
        mark = {s.current: 'active'}
    return [linked('List, one group per row', s, rows=groups25(s), ptr=ptr, mark=mark)]
scene(25, 'fast', view=view, start='while True',
      plan=['Look k nodes ahead for a full group', 'Flip the arrows inside the group', 'Reconnect the front of the group'],
      intro=lambda s: f'Reverse one group of {s.k} at a time, in place. A dummy node in front means even the first group has a node before it.',
      steps=[step('group_next=kth_node.next', plan=0, tone='info', title=lambda s: f'Full group found: it ends at {fmt(s.kth_node)}',
                  say=lambda s: f'{s.k} more nodes follow "before", enough for a group. ' + ('Nothing follows this group.' if s.group_next is None else f'Remember {fmt(s.group_next)}, the node that follows the group.')),
             step('current.next=previous', plan=1, tone='move', title=lambda s: f'Point {fmt(s.current)} to {fmt(s.previous)}' if s.previous == s.group_next else f'Point {fmt(s.current)} back to {fmt(s.previous)}',
                  say=lambda s: 'The first node of the group will end up last, so it points straight to what follows the group.' if s.previous == s.group_next else f'{fmt(s.current)} now sits in front of {fmt(s.previous)}. ' + ('That was the last arrow of this group.' if s.next_node == s.group_next else f'{fmt(s.next_node)} is still held, so the walk can go on.')),
             step('group_prev.next=kth_node', plan=2, tone='good', title=lambda s: f'Connect the front to {fmt(s.kth_node)}',
                  say=lambda s: f'{fmt(s.kth_node)} is the new first node of this group. {fmt(s.old_start) if s.old_start is not None else "The old first node"} is now its last, ready to precede the next group.' if False else f'The node before the group now points to {fmt(s.kth_node)}, its new first node. The group is in place.'),
             step('if not kth_node', plan=0, tone='bad', where=lambda s: s._branch, title='Not enough nodes for another group',
                  say=lambda s: f'Fewer than {s.k} nodes follow "before", so they stay in their original order.')],
      outro='Each node was visited a constant number of times, using only a few pointers and no extra storage.')

# ---------------------------------------------------------------- 295 Find Median from Data Stream
example(295, {'operations': [['addNum', 5], ['addNum', 2], ['findMedian'], ['addNum', 8], ['findMedian'], ['addNum', 3], ['findMedian']]},
        [None, None, 3.5, None, 5, None, 4])
ops295 = lambda s: [f'add {o[1]}' if o[0] == 'addNum' else 'median?' for o in s.operations or []]
def mid295(r):
    m = len(r) // 2
    return r[m] if len(r) % 2 else (r[m - 1] + r[m]) / 2
def calls295(s): return ops('Calls, one at a time', ops295(s), current=len(s.results or []) if s._phase != 'end' else None, results=s.results or [])
def view(s):
    q = s._phase == 'step' and s.operation and s.operation[0] == 'findMedian' and s.ranked is not None
    r = s.ranked if q else []
    read = s._sub == 'median'
    m = len(r) // 2
    mids = ([m] if len(r) % 2 else [m - 1, m]) if r else []
    return [calls295(s), array('Numbers in arrival order', s.values or [], index=False),
            array('Sorted copy made for this question', r, index=False, mark={i: 'good' for i in mids} if read else {})]
med_say = lambda a: 'An odd count has one middle value, and that is the median.' if a % 2 else 'An even count has two middle values, and the median is their average.'
scene(295, 'brute', view=view, start='for operation',
      plan=['add: keep the number', 'median: sort everything again', 'Read the middle'],
      intro='The median is the middle value once the numbers are in order, and new numbers keep arriving. The direct way sorts all of them each time it is asked.',
      steps=[step('values.append', plan=0, tone='move', title=lambda s: f'Add {s.operation[1]}', say='It is stored at the end, in no particular order.'),
             step('ranked=sorted', plan=1, tone='info', title=lambda s: f'Sort all {len(s.values)} numbers',
                  say=lambda s: 'Every number is put in order again, including those sorted for an earlier question.' if any(r is not None for r in s.results) else 'The numbers arrived in any order, so all of them are sorted before the middle can be read.'),
             step('results.append(ranked[mid]', plan=2, tone='good', before=True, expand=lambda s: ['median'], title=lambda s: f'Median is {fmt(mid295(s.ranked))}',
                  say=lambda s: med_say(len(s.values)))],
      outro='Each question sorted the whole collection, although only the middle one or two values were needed.')

def view(s):
    low = [-v for v in s.lower or []]; up = s.upper or []
    ask = s._phase == 'step' and s.operation and s.operation[0] == 'findMedian'
    return [calls295(s),
            heap('Smaller half (largest on top)', low, mark={0: 'good' if ask else 'info'} if low else {}),
            heap('Larger half (smallest on top)', up, mark={0: 'good' if ask and len(low) == len(up) else 'alt'} if up else {})]
def cur295(s): return len(s.results or [])
scene(295, 'fast', view=view, start='for operation',
      plan=['Put the number in the smaller half', 'Pass that half\'s largest to the larger half', 'Give one back if the larger half is bigger', 'Read the median from the tops'],
      intro='Only the middle matters. Split the numbers into a smaller half and a larger half, each a heap, so the values next to the middle sit on top.',
      steps=[step('heapq.heappush(lower,-number)', plan=0, tone='info', title=lambda s: f'Put {s.number} in the smaller half',
                  say=lambda s: f'{s.number} may not belong here. The next move fixes that without comparing it to everything.'),
             step('heapq.heappush(upper,-heapq.heappop(lower))', plan=1, tone='move', title='Pass the largest smaller-half value across',
                  say=lambda s: 'The largest of the smaller half moves over, so no value on the left exceeds any value on the right.'),
             step('heapq.heappush(lower,-heapq.heappop(upper))', plan=2, tone='move', title='Larger half is too big: give one back',
                  say='Its smallest value returns. The smaller half is now equal in size, or one bigger.'),
             step('results.append(-lower[0])', plan=3, tone='good', before=True, title=lambda s: f'Median is {fmt(-s.lower[0])}',
                  say='The smaller half holds one extra value, so its top is exactly the middle.'),
             step('results.append((-lower[0]', plan=3, tone='good', before=True, title=lambda s: f'Median is {fmt((-s.lower[0] + s.upper[0]) / 2)}',
                  calc=lambda s: f'({fmt(-s.lower[0])} + {fmt(s.upper[0])}) / 2', say='The halves are the same size, so the two tops are the two middle values.')],
      facts=lambda s: [('smaller half', len(s.lower or []), 'info'), ('larger half', len(s.upper or []), 'alt')],
      outro='Adding a number moved at most a few heap tops, and each median was read straight from the tops with no sorting.')

# ---------------------------------------------------------------- 4 Median of Two Sorted Arrays
example(4, {'nums1': [1, 3, 8, 14, 17], 'nums2': [2, 5, 7, 10, 12, 15, 18]}, 9)
def view(s):
    a, b, merged = s.nums1, s.nums2, s.merged or []
    l, r = s.left, s.right
    i = l if s._phase == 'step' and l is not None and l < len(a) and len(merged) < len(a) + len(b) and s.mid is None else None
    j = r if s._phase == 'step' and r is not None and r < len(b) and s.mid is None and i is not None or s._phase == 'step' and r is not None and r < len(b) and l == len(a) and s.mid is None else None
    n = len(merged); m = n // 2
    mids = ([m] if n % 2 else [m - 1, m]) if (s.mid is not None or s._phase == 'end') and n else []
    used_a = sum(1 for x in merged if x in a); used_b = n - used_a
    return [array('First list', a, ptr=[('A', i, 'info')], mark={k: 'done' for k in range(used_a)}, index=False),
            array('Second list', b, ptr=[('B', j, 'alt')], mark={k: 'done' for k in range(used_b)}, index=False),
            array('Merged order', merged + [''] * (len(a) + len(b) - n), index=False, mark={**({n - 1: 'active'} if n and s.mid is None and s._phase == 'step' else {}), **{k: 'good' for k in mids}})]
scene(4, 'brute', view=view, start='while left<len',
      plan=['Compare the two front values', 'Move the smaller into the merged list', 'Read the middle of the merged list'],
      intro='The median is the middle of all values taken together. The direct way merges the two sorted lists fully, then reads the middle.',
      steps=[step('merged.append(nums1', plan=1, tone='move', title=lambda s: f'Take {s.merged[-1]} from the first list',
                  calc=lambda s: f'{s.nums1[s.left]} ≤ {s.nums2[s.right]}', say='The smaller front value is the smallest value not yet merged.'),
             step('merged.append(nums2', plan=1, tone='move', title=lambda s: f'Take {s.merged[-1]} from the second list',
                  calc=lambda s: f'{s.nums2[s.right]} < {s.nums1[s.left]}', say='The smaller front value is the smallest value not yet merged.'),
             step('merged.extend(nums2', plan=1, tone='move', title='One list is used up: copy the rest',
                  say='What remains is already sorted, and none of it is smaller than what has been merged.'),
             step('mid=len(merged)', plan=2, tone='good', title='Look at the middle of the merged list',
                  say=lambda s: f'There are {len(s.merged)} values, so the median is the average of the two middle ones.')],
      outro=lambda s: f'The median is {fmt(s._result)}. Every value was merged, yet only the middle two mattered.')

def view(s):
    a, b = s._args['nums1'], s._args['nums2']
    c1, c2 = s.cut1, s.cut2
    done = s._phase == 'end'
    known = s.right2 is not None and s._phase != 'start'
    def row(label, v, cut, lv, rv, tok):
        if cut is None: return array(label, v, index=False)
        mark = {k: 'info' for k in range(cut)}
        if cut > 0 and known: mark[cut - 1] = tok[0]
        if cut < len(v) and known: mark[cut] = tok[1]
        return array(label, v, index=False, mark=mark, ptr=[('cut: right side starts', cut, 'active')], ends=True)
    bad1 = known and s.left1 > s.right2; bad2 = known and s.left2 > s.right1
    ok = known and not bad1 and not bad2
    proven = s._sub == 'ok' or done
    t1 = ('good', 'good') if proven else ('bad' if bad1 else 'info', 'bad' if bad2 else 'alt')
    t2 = ('good', 'good') if proven else ('bad' if bad2 else 'info', 'bad' if bad1 else 'alt')
    m = len(a)
    return [row('Shorter list A (left side is before the cut)', a, c1, s.left1, s.right1, t1),
            row('Longer list B (left side is before the cut)', b, c2, s.left2, s.right2, t2),
            numline('How many values A can give the left side', 0, m, window=(s.left if s.left is not None else 0, s.right if s.right is not None else m),
                    ptr=[('try', c1, 'good' if proven else 'active')])]
side4 = lambda s: f'{s.cut1} from A and {s.cut2} from B'
borders = lambda s: f'{fmt(s.left1)} ≤ {fmt(s.right2)}? and {fmt(s.left2)} ≤ {fmt(s.right1)}?'
scene(4, 'fast', view=view, start='while left<=right',
      plan=['Cut both lists so the left side holds half', 'Check the values next to the cuts', 'Move the cut toward the violation', 'Read the median at the cut'],
      intro='No merging needed. Split all values into a left half and a right half by cutting each list once. Only the cut in the shorter list A has to be searched for.',
      steps=[step('right2=', plan=0, tone='info', title=lambda s: f'Try {side4(s)}', calc=borders,
                  say=lambda s: f'The left side must hold {s.half} values, so choosing {s.cut1} from A forces {s.cut2} from B. It works only if no left value exceeds a right value.'),
             step('right=cut1-1', plan=2, tone='bad', title=lambda s: f'{fmt(s.left1)} > {fmt(s.right2)}: A gives too many',
                  say=lambda s: f'{fmt(s.left1)} from A is on the left, but the smaller {fmt(s.right2)} from B is on the right. Take fewer from A.'),
             step('left=cut1+1', plan=2, tone='bad', title=lambda s: f'{fmt(s.left2)} > {fmt(s.right1)}: A gives too few',
                  say=lambda s: f'{fmt(s.left2)} from B is on the left, but the smaller {fmt(s.right1)} from A is on the right. Take more from A.'),
             step('return (max', plan=3, tone='good', before=True, expand=lambda s: ['ok'], title='Both checks pass: the halves are right',
                  calc=lambda s: f'({fmt(max(s.left1, s.left2))} + {fmt(min(s.right1, s.right2))}) / 2',
                  say=lambda s: f'The largest left value is {fmt(max(s.left1, s.left2))} and the smallest right value is {fmt(min(s.right1, s.right2))}. Their average is the median.')],
      outro=lambda s: f'The median is {fmt(s._result)}. Only the cut was searched, halving the choices each time, and nothing was merged.')
