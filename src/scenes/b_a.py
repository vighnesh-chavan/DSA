"""B. Intermediate, Group A."""
from scene import *

# Lists with arrows that skip nodes also name 'random', which is always empty here. It draws
# nothing, but without it the diagram reserves no height and the curved arrows are cut off.
ARCS = ('next', 'random')

def onward(s):
    if s.current is None: return 'There is no next node, so current becomes None and this walk ends.'
    rest = len(chain(s.current)) - 1
    return f'Follow the arrow to node {fmt(s.current)}. ' + (f'{rest} more node' + ('s come' if rest > 1 else ' comes') + ' after it.' if rest else 'It is the last node.')
def advance(plan=0): return step('current=current.next', plan=plan, tone='move', title=lambda s: 'current moves off the list' if s.current is None else f'current moves to {fmt(s.current)}', say=onward)

# ---------------------------------------------------------------- 206 Reverse Linked List
def view(s):
    row = chain(s._init.head); i = s.index
    saved = {n: 'info' for n in s.nodes or []}
    done = {n: 'done' for n in (s.nodes or [])[i:]} if i is not None else {}
    if s._phase == 'end': return [linked('List', s, rows=[row], left_none=True, ptr=[('new head', s._ret, 'good')], mark={n: 'done' for n in row})]
    return [linked('List', s, rows=[row], left_none=True, ptr=[('current', s.current if i is None and s.current else None, 'active')] if i is None and s.current else [('rewire', s.nodes[i], 'active')] if i is not None else [],
                   mark={**saved, **done}, sub={n: 'saved' for n in saved if n not in done})]
def flip206(s):
    n, i = s.nodes, s.index
    a, b = fmt(n[i]), fmt(n[i - 1])
    if i == len(n) - 1: return f'Start at the old tail. {a} had no arrow; now it points to {b}, and it will be the new head.'
    if i == 1: return f'{b} still points to {a} too, so these two form a loop for now. The old head is fixed next.'
    return f'{a} used to point to {fmt(n[i + 1])}. Overwriting that loses nothing: {fmt(n[i + 1])} is already rewired and still saved.'
def save206(s):
    k, c = len(s.nodes), fmt(s.current)
    if k == 1: return 'Flipping an arrow destroys the way forward, so first keep a reference to every node, starting with this one.'
    if s.current.next is None: return f'{c} has no onward arrow, so the walk ends. All {k} nodes can now be reached by position, whatever happens to their arrows.'
    return f'Keep {c} too, at position {k - 1}. Its arrow still leads on to {fmt(s.current.next)}.'
scene(206, 'brute', view=view, start='while current',
      plan=['Walk the list and save every node', 'Point each node back to the one before it', 'The old first node becomes the tail'],
      intro='Once an arrow is flipped, the rest of the list would be lost. The simple fix: save every node first, then rewire them.',
      steps=[step('nodes.append', plan=0, tone='info', title=lambda s: f'Save node {fmt(s.current)}', say=save206),
             advance(),
             step('nodes[index].next', plan=1, tone='move', title=lambda s: f'Point {fmt(s.nodes[s.index])} back to {fmt(s.nodes[s.index - 1])}', calc=lambda s: f'{fmt(s.nodes[s.index])} → {fmt(s.nodes[s.index - 1])}', say=flip206),
             step('nodes[0].next', plan=2, tone='move', title=lambda s: f'{fmt(s.nodes[0])} now ends the list', calc=lambda s: f'{fmt(s.nodes[0])} → None',
                  say=lambda s: f'{fmt(s.nodes[0])} still pointed to {fmt(s.nodes[1])}. Clearing that arrow breaks the loop and gives the list a proper end.')],
      facts=lambda s: cards(s, 'current:active nodes index'),
      outro=lambda s: f'Reading from {fmt(s._ret)} gives the reversed list. It cost one saved reference per node; three pointers can do the same job.')

def view(s):
    row = chain(s._init.head); cur, prev = s.current, s.previous
    flipped, n = {}, prev
    while n is not None: flipped[n] = 'done'; n = n.next
    if s._phase == 'end': return [linked('List', s, rows=[row], left_none=True, ptr=[('new head', s._ret, 'good')], mark=flipped)]
    show_next = s.next_node is not None and s.next_node != cur
    return [linked('List', s, rows=[row], left_none=True, mark=flipped, none={'prev': 'left'},
                   ptr=[('prev', prev, 'good'), ('curr', cur, 'active')] + ([('next', s.next_node, 'info')] if show_next else []))]
names = lambda nodes: ', '.join(fmt(n) for n in nodes)
def flip206f(s):
    if s.previous is None: return 'Nothing comes before the first node, so it now points to None: it will be the tail.'
    return f'{fmt(s.current)} now leads the reversed run, which reads {names(chain(s.current))}.' + ('' if s.next_node else ' That was the last arrow to flip.')
def left206(s):
    if s.current is None: return 'Nothing is left to reverse, so the walk is over.'
    rest = chain(s.current)
    return f'{len(rest)} nodes are still unreversed: {names(rest)}.' if len(rest) > 1 else f'Only {fmt(s.current)} is still unreversed.'
scene(206, 'fast', view=view, start='while current',
      plan=['Save the next node', 'Flip the current arrow backwards', 'Move prev forward', 'Move curr forward'],
      intro='Three pointers are enough. prev starts at None because nothing has been reversed yet; curr starts at the first node.',
      steps=[step('next_node=current.next', plan=0, tone='info', title=lambda s: f'Save what comes after {fmt(s.current)}', calc=lambda s: f'next is {fmt(s.next_node)}',
                  say=lambda s: f'{fmt(s.current)} is the last node, so nothing comes after it.' if s.next_node is None else 'Flipping this arrow would cut off everything after it, so hold on to the next node first.' if s.previous is None else f'Still hanging after {fmt(s.current)}: {names(chain(s.next_node))}. Holding {fmt(s.next_node)} keeps that reachable.'),
             step('current.next=previous', plan=1, tone='move', title=lambda s: f'Flip the arrow of {fmt(s.current)}', calc=lambda s: f'{fmt(s.current)} → {fmt(s.previous)}', say=flip206f),
             step('previous=current', plan=2, tone='move', title=lambda s: f'prev moves to {fmt(s.previous)}',
                  say=lambda s: 'prev always marks the front of the reversed part, which so far is one node.' if len(chain(s.previous)) == 1 else f'The reversed part has grown to {len(chain(s.previous))} nodes, and {fmt(s.previous)} is its front.'),
             step('current=next_node', plan=3, tone='move', title=lambda s: f'curr moves to {fmt(s.current)}', say=left206)],
      facts=lambda s: cards(s, 'previous:good current:active next_node'),
      outro=lambda s: f'curr ran off the end, and prev stands on {fmt(s._ret)}: the new head. No extra storage was needed.')

# ---------------------------------------------------------------- 141 Linked List Cycle
def view(s):
    hit = s.current is not None and s.current in (s.seen or set()) and s._branch
    end = s._phase == 'end'
    return [linked('List', s, ptr=[('current', s.current, 'good' if hit or end else 'active')] if s.current else [], mark={**{n: 'done' for n in s.seen or []}, **({s.current: 'good'} if hit or end else {})}),
            chips('Nodes visited', s.seen or [], side=True)]
def keep141(s):
    k, c = len(s.seen), fmt(s.current)
    if k == 1: return 'Not seen before. Store the node itself, not its value: two different nodes may hold equal values.'
    if k == len(chain(s._init.head)): return f'{c} is new as well. It is the last node in line: without a cycle its arrow would lead to None.'
    return f'{c} is new, so the arrows have not come back on themselves yet.' if k == 2 else f'{c} has not been met either. {k} different nodes are now remembered.'
def follow141(s):
    c = fmt(s.current)
    if len(s.seen) == 1: return f'Move on to {c}, then ask whether that node has been visited.'
    if s.current in s.seen: return f'The arrow does not lead to None. It goes back to {c}, a node already passed.'
    return f'The arrow leads forward to {c}. Check it against the nodes remembered so far.'
scene(141, 'brute', view=view, start='while current',
      plan=['Look at the current node', 'Seen it before? There is a cycle', 'Otherwise remember it and follow its arrow'],
      intro='In a list without a cycle the arrows run out. With a cycle, they eventually lead back to a node we have already visited.',
      steps=[step('if current in seen', plan=1, tone='good', where=lambda s: s._branch, title=lambda s: f'Node {fmt(s.current)} again', say='The set already holds this very node, so following the arrows would go round forever.'),
             step('seen.add', plan=2, tone='info', title=lambda s: f'Remember node {fmt(s.current)}', say=keep141),
             step('current=current.next', plan=0, tone='move', title=lambda s: f'Follow the arrow to {fmt(s.current)}', say=follow141)],
      facts=lambda s: cards(s, 'current:active seen'),
      outro='A node repeated, so the list contains a cycle. The cost is remembering every node on the way.')
def view(s):
    met = s._phase == 'end' or bool(s._branch)
    return [linked('List', s, ptr=[('slow', s.slow, 'good'), ('fast', s.fast, 'good' if met else 'active')], mark={s.slow: 'good'} if met else {})]
def gap141(s):
    node, k = s.fast, 0
    while node != s.slow and k < 10: node, k = node.next, k + 1
    return k
def slow141(s):
    if s.fast == s.slow: return f'slow reaches {fmt(s.slow)}, where fast still stands. This is mid-round: the two are only compared after fast has moved too.'
    if s.fast == s._init.head: return 'slow takes one arrow. fast will take two, so it pulls ahead by one node each round.'
    return f'slow takes one arrow to {fmt(s.slow)}. Now fast takes its two.'
def fast141(s):
    if s.fast == s.slow: return f'The last gap closed: both runners stand on {fmt(s.slow)}.'
    k = gap141(s)
    return f'fast is {k} arrows behind slow, going round the loop. Each round closes that gap by one.' if k > 1 else f'fast is now only {k} arrow behind slow, so one more round will close it.'
scene(141, 'fast', view=view, start='while fast',
      plan=['Move slow by one', 'Move fast by two', 'Same node? There is a cycle'],
      intro='Send two runners from the first node: one takes single steps, the other double steps. On a loop, the fast one must catch the slow one.',
      steps=[step('slow=slow.next', plan=0, tone='move', title=lambda s: f'slow steps to {fmt(s.slow)}', say=slow141),
             step('fast=fast.next.next', plan=1, tone='move', title=lambda s: f'fast jumps to {fmt(s.fast)}', say=fast141),
             step('if slow is fast', plan=2, tone=lambda s: 'good' if s._branch else 'info', where=lambda s: s._branch, title='The runners meet', say='Without a loop, fast would have reached None. Meeting is only possible on a cycle.')],
      facts=lambda s: cards(s, 'slow:good fast:active'),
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
def cancel20(s):
    pair = PAIRS20[s._sub]
    if pass20(s.s, s._sub) == s._init.s: return 'Nothing sits between the highlighted brackets, so they match. Removing them can bring other partners together.'
    if pair == '{}': return '"{" and "}" had brackets between them. With those gone they touch, so they match as well.'
    return f'The highlighted "{pair}" also touch, so they are another matched pair and can go.'
scene(20, 'brute', view=view, start='while s',
      plan=['Delete every adjacent matching pair', 'No change? The text is stuck', 'Empty text means every bracket was matched'],
      intro='A pair that sits side by side, such as "()", is matched and can be cancelled. Keep cancelling until nothing is left, or until there is no such pair.',
      steps=[step('shortened=s.replace', plan=0, tone='move', expand=lambda s: range(3),
                  where=lambda s: PAIRS20[s._sub] in pass20(s.s, s._sub),
                  title=lambda s: f'Cancel each "{PAIRS20[s._sub]}" side by side',
                  calc=lambda s: f'"{pass20(s.s, s._sub)}" → "{pass20(s.s, s._sub + 1)}"', say=cancel20),
             step('s=shortened', plan=0, tone='good', title='The shorter text replaces the old one', calc=lambda s: f'{len(s._prev.s)} → {len(s.s)} characters', say=lambda s: 'Every bracket is gone.' if not s.s else f'"{s.s}" is left. Look for new pairs that now sit side by side.'),
             step('if shortened==s', plan=1, tone='bad', where=lambda s: s._branch,
                  title='No pair is left to cancel: stuck',
                  say=lambda s: f'No two neighbours in "{s.s}" form a pair, yet brackets remain. They can never be matched.')],
      facts=lambda s: cards(s, 's shortened', **(dict(shortened=None) if s._sub is not None else {})),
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
def push20(s):
    st, c = s.stack, s.char
    if s.index == 0: return 'Its closer must appear later, so remember it until then.'
    if len(st) == 1: return f'The earlier brackets are all settled. This "{c}" starts a fresh group.'
    if s.index == 1: return f'It sits above "{st[-2]}", so it has to be closed before "{st[-2]}" can be.'
    if st[-2] == '{': return f'"{c}" now waits inside the same "{st[-2]}", where the closed pair used to be.'
    return f'"{c}" is newer than "{st[-2]}", so its closer must come before the closer of "{st[-2]}".'
def pop20(s):
    if not s.stack: return f'This closes the outer "{ {")": "(", "]": "[", "}": "{"}[s.char] }". Nothing is waiting now.'
    if s.index == 2: return f'The newest opener is closed, so it leaves the stack and "{s.stack[-1]}" is on top again.'
    return f'Closed in the right order too. Only the outer "{s.stack[-1]}" is still waiting.'
scene(20, 'fast', view=view, start='for index',
      plan=['Read the next bracket', 'Opener? Push it on the stack', 'Closer? It must match the top'],
      intro='Each closing bracket must match the most recent opener that is still waiting. A stack keeps those openers in order, so the newest one is always on top.',
      steps=[step('stack.append(char)', plan=1, tone='move', title=lambda s: f'Opener "{s.char}": push it', say=push20),
             step('stack.pop()', plan=2, tone='good', title=lambda s: f'"{s.char}" matches the top opener',
                  calc=lambda s: f'"{ {")": "(", "]": "[", "}": "{"}[s.char] }" + "{s.char}" is a pair', say=pop20),
             step('return False', plan=2, tone='bad', title=lambda s: f'"{s.char}" does not match the top',
                  say=lambda s: f'The newest opener is "{s.stack[-1]}", which "{s.char}" cannot close. Brackets may not cross, so the answer is False.' if s.stack else f'No opener is waiting for "{s.char}", so the answer is False.')],
      facts=lambda s: cards(s, 'index char stack'),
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
def walk19(s):
    goal = s.length - s.n
    if s.index == goal - 1: return f'The target is {s.n} from the end, so it is {goal + 1} from the front. After {goal} moves we stand on the node before it.'
    if s.index == 0: return 'One move from the dummy lands on the head. Starting there means even the head has a node before it.'
    return f'The goal is the node at position {goal}, just before the target. This is only position {s.index + 1}.'
def count19(s):
    c = fmt(s.current)
    if s.length == 1: return 'A one-way list does not know its own size, so a first pass counts the nodes one by one.'
    if s.current.next is None: return f'{c} has no onward arrow, so the length is {s.length}. A position from the back can now be turned into one from the front.'
    return f'Node {c} raises the count to {s.length}. Its arrow leads on to {fmt(s.current.next)}, so the list has not ended.'
scene(19, 'brute', view=view, start='while current',
      plan=['Count every node', 'Walk from the front to the node before the target', 'Skip over the target'],
      intro='Counting from the back is awkward in a one-way list. First count the nodes, then the target is a fixed distance from the front.',
      steps=[step('length+=1', plan=0, tone='info', title=lambda s: f'Count node {fmt(s.current)}: {s.length} so far', say=count19),
             advance(),
             step('previous=dummy', plan=1, tone='move', title='Put a dummy node before the head', say=lambda s: f'previous starts on the dummy. It needs {s.length} − {s.n} = {s.length - s.n} moves to reach the node before the target.'),
             step('previous=previous.next', plan=1, tone='move', title=lambda s: f'Walk forward to node {fmt(s.previous)}',
                  calc=lambda s: f'{s.length} − {s.n} = {s.length - s.n} moves', say=walk19),
             step('previous.next=previous.next.next', plan=2, tone='bad', title=lambda s: f'Skip over node {fmt(s._prev.previous.next)}',
                  say='The node before the target now points past it. Nothing else changes, so the rest of the list stays intact.')],
      facts=lambda s: cards(s, 'n:alt length current:active previous:good index'),
      outro=lambda s: 'The target is gone. Counting and walking took two passes over the list; the fast version does it in one.')

def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': return [linked('List', s, rows=[row], fields=ARCS, ptr=[('new head', s._ret, 'good')])]
    removed = s._prev.slow.next if s._tag != 'lead' and s._prev and s._prev.slow is not None and s.slow == s._prev.slow and s.slow.next != s._prev.slow.next else None
    ptr = [('removed', removed, 'bad'), ('slow', s.slow, 'good')] if removed else [('slow', s.slow, 'good'), ('fast', s.fast, 'active')]
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr, mark={removed: 'bad'} if removed else {})]
def place(s, node):
    """Steps from the dummy: the dummy is 0, past the end is length + 1."""
    row = chain(s._init.head)
    return len(row) + 1 if node is None else 0 if node == s.dummy else row.index(node) + 1
name19 = lambda s, node: 'None' if node is None else 'dummy' if node == s.dummy else fmt(node)
def lead19(s):
    k = place(s, s.fast)
    if k == s.n + 1: return f'The gap is now {s.n + 1}. Slow still waits on the dummy.'
    return 'Only fast moves at first, to open a fixed gap between the two pointers.' if k == 1 else f'The gap is {k}, still short of {s.n + 1}, so slow keeps waiting.'
def both19(s):
    if s.fast is None: return f'Slow is {s.n + 1} steps behind the end, so it is just before the target, which is {s.n} from the end.'
    if s.fast.next is None: return f'fast is on the last node, with slow {s.n + 1} behind it. One more step takes fast off the list and puts slow on node {fmt(s.slow.next)}, just before the target.'
    return f'Moving together keeps them {s.n + 1} apart, so slow tracks a fixed distance behind.'
scene(19, 'fast', view=view, start='for index',
      plan=['Move fast n + 1 nodes ahead', 'Move both until fast falls off the end', 'Skip the node after slow'],
      intro='Give one pointer a head start of n + 1 nodes. Then move both one step at a time. When the fast one falls off the end, the slow one sits just before the target.',
      steps=[step('fast=fast.next', plan=0, tone='move', where=lambda s: s.fast is not None and place(s, s.fast) <= s.n + 1,
                  title=lambda s: f'Head start: fast to node {fmt(s.fast)}',
                  calc=lambda s: f'gap {place(s, s.fast)} of {s.n + 1}', say=lead19),
             step('fast=fast.next', plan=1, tone='move', where=tag('lead', lambda s: s.fast is None or place(s, s.fast) > s.n + 1), title=lambda s: 'fast steps off the end' if s.fast is None else f'fast steps to {fmt(s.fast)}',
                  say=lambda s: f'The gap is {s.n + 2} until slow takes its step too.' + (' fast is None now, so this is the last round.' if s.fast is None else '')),
             step('slow=slow.next', plan=1, tone='move', title=lambda s: f'slow steps to {fmt(s.slow)}', say=both19),
             step('slow.next=slow.next.next', plan=2, tone='bad', title=lambda s: f'Skip over node {fmt(s._prev.slow.next)}',
                  say=lambda s: f'Slow points past the target to what follows it. Node {fmt(s._prev.slow.next)} is no longer part of the list.')],
      facts=lambda s: cards(s, 'n:alt index fast:active slow:good'),
      outro='The target is removed in one pass. The fixed gap of n + 1 nodes replaces counting the length first.')

# ---------------------------------------------------------------- 138 Copy List with Random Pointer
def values138(nodes, tick=''):
    return None if nodes is None else ', '.join(f'{fmt(n)}{tick}' for n in nodes) or 'empty'
def lists138(s, orig, copies, at, ptr, done=()):
    """Both lists. at = index of the copy being wired, or None. Arrows appear only once the code has set them."""
    wiring = at is not None
    hide = {} if s._sub == 'return' or s._phase == 'end' else {
        c: [f for f in ('next', 'random') if not wiring or k > at or (k == at and f not in done)] for k, c in enumerate(copies)}
    fresh = {copies[at]: s._sub} if wiring and s._sub in ('next', 'random') else {}
    return linked('Originals (top), copies′ (bottom). Dashed: random', s, rows=[orig, copies] if copies else [orig], fields=('next', 'random'),
                  ptr=ptr, mark={c: 'done' for c in copies}, text={c: f'{fmt(c)}′' for c in copies}, hide=hide, fresh=fresh,
                  null_random=True, tight=True, sub={copies[0]: ''} if copies else None)
def view(s):
    orig = chain(s._init.head); copies = s.copies or []; sub = s._sub
    if s._phase == 'end': return [lists138(s, orig, copies, None, [('answer', copies[0], 'good')])]
    if sub == 'return': return [lists138(s, orig, copies, None, [('return', copies[0], 'good')])]
    if s._phase == 'start' or s.index is None: return [lists138(s, orig, copies, None, [('current', s.current, 'active')])]
    done = {'next': ('next',), 'random': ('next', 'random')}.get(sub, ('next',))
    ptr = [('original', s.original, 'active')] + ([('check', s.originals[sub[1]], 'info')] if isinstance(sub, tuple) else [(sub, copies[s.index], 'good')])
    return [lists138(s, orig, copies, s.index, ptr, done)]
def next138(s):
    i = s.index
    if i == len(s.copies) - 1: return f'{fmt(s.original)} is the last node, so there is no copy after it. Its copy keeps next as None and ends the list.'
    if i == 0: return 'Neighbours in the original must be neighbours among the copies, so link by position: the first copy to the second.'
    return f'The original goes from {fmt(s.original)} to {fmt(s.originals[i + 1])}, so the copy at position {i} links to the copy at position {i + 1}.'
def scan138(s):
    k = s._sub[1]; t = s.original.random; now = s.originals[k]
    if now == t: return f'This is the node that {fmt(s.original)} points to. Its position is {k}, so the scan stops here.'
    if k == 0: return f'{fmt(s.original)} has its random arrow on {fmt(t)}. To learn the position of {fmt(t)}, search the originals from the front. {fmt(now)} is not it.'
    return f'{fmt(now)} is not the target {fmt(t)} either. Check the next original.'
def scans138(s): return [('scan', k) for k in range(s.originals.index(s.original.random) + 1)] + ['random']
def advance138(s):
    if s.current is None: return 'There are no more originals. Every one now has a bare copy at the same position.'
    return f'Move to the next original, {fmt(s.current)}.'
scene(138, 'brute', view=view, start='while current',
      plan=['Save each original and make its bare copy', 'Set the next arrow of this copy', 'Find the random target, then set the arrow', 'Return the first copy'],
      intro='Make all the copies first, without arrows. Then set the next and random arrows of each copy. The lists keep an original and its copy at the same position.',
      steps=[step('originals.append(current)', plan=0, tone='info', title=lambda s: f'Save original {fmt(s.current)}',
                  say=lambda s: f'Original {fmt(s.current)} is stored at position {len(s.originals) - 1}. Its copy will get the same position.'),
             step('copies.append(Node', plan=0, tone='good', title=lambda s: f'Make copy {fmt(s.current)}′',
                  say=lambda s: 'The copy has the same value. Its next and random are still None. The arrows are drawn when the code sets them.' if len(s.copies) == 1 else f'Copy {fmt(s.current)}′ goes to position {len(s.copies) - 1}. Its arrows are set later.'),
             step('current=current.next', plan=0, tone='move', title=lambda s: 'current moves off the list' if s.current is None else f'current moves to {fmt(s.current)}', say=advance138),
             step('if index+1<len(copies)', plan=1, tone='info', expand=lambda s: ['next'], where=lambda s: not s._branch,
                  title=lambda s: f'{fmt(s.original)}′ next stays None', say=next138),
             step('copies[index].next=copies[index+1]', plan=1, tone='move', expand=lambda s: ['next'], title=lambda s: f'{fmt(s.original)}′ next → {fmt(s.copies[s.index + 1])}′', say=next138),
             step('if original.random', plan=2, tone='info', expand=lambda s: ['random'], where=lambda s: not s._branch,
                  title=lambda s: f'{fmt(s.original)}′ random stays None',
                  say=lambda s: f'The random of original {fmt(s.original)} is None, so its copy keeps None too.'),
             step('copies[index].random=', plan=2, tone=lambda s: 'good' if s._sub == 'random' else 'info', expand=scans138,
                  title=lambda s: f'{fmt(s.original)}′ random → {fmt(s.original.random)}′' if s._sub == 'random' else f'Is {fmt(s.originals[s._sub[1]])} at position {s._sub[1]} the target?',
                  say=lambda s: f'The target was found at position {s.originals.index(s.original.random)}. The copy at that position is {fmt(s.original.random)}′, so point there and not at the original.' if s._sub == 'random' else scan138(s)),
             step('return copies[0]', before=True, plan=3, tone='good', expand=lambda s: ['return'], title=lambda s: f'Return {fmt(s.copies[0])}′',
                  say='The first copy is the head of the new list. From it, every other copy can be reached.')],
      facts=lambda s: [('originals', values138(s.originals), 'alt'), ('copies', values138(s.copies, '′'), 'alt'),
                       ('current', 'hidden' if s.index is not None else 'None' if s.current is None else fmt(s.current), 'active')],
      outro=lambda s: 'The copied list is complete. ' + f'{fmt(s.copies[0])}′ has random None and {fmt(s.copies[-1])}′ has next None, just like their originals. Each random target needed a new search from the front.')

def view(s):
    orig = chain(s._init.head); clones = s.clones or {}; sub = s._sub
    copies = [clones[n] for n in orig if n in clones]
    if sub == 'return' or s._phase == 'end': ptr, at = [('answer' if s._phase == 'end' else 'return', copies[0], 'good')], None
    else:
        at = orig.index(s.current) if s['clone'] is not None and s.current is not None else None
        if sub == 'advance': at = len(orig) - 1 if s.current is None else at - 1
        ptr = [('current', s.current, 'active')] + ([('clone', s['clone'], 'good')] if sub in ('clone', 'next', 'random') else [])
    done = {'clone': (), 'next': ('next',)}.get(sub, ('next', 'random'))
    return [lists138(s, orig, copies, at, ptr, done),
            mapping('Map: original node → its copy (key: the node, not its value)', clones, value=lambda c: f'{fmt(c)}′')]
def next138f(s):
    c = s.current
    if s['clone'].next is None: return f'{fmt(c)} is the last node. Looking up None in the map gives None, so its copy ends the list.'
    if c == s._init.head: return f'The next node is {fmt(c.next)}. Look it up in the map to get its copy, and point there. No search is needed.'
    return f'The original goes {fmt(c)} → {fmt(c.next)}. The map gives the copy of {fmt(c.next)}, so point there.'
def rand138f(s):
    row = chain(s._init.head); c, t = s.current, s.current.random
    if t is None: return f'The random of original {fmt(c)} is None. Looking up None gives None.'
    if row.index(t) > row.index(c) + 1: return f'{fmt(t)} is far ahead of {fmt(c)}, but its copy already exists. That is why every copy was made first.'
    if row.index(c) == len(row) - 1: return f'The map gives {fmt(t)}′ again. Two copies may point to the same copy.'
    return f'{fmt(t)} is behind {fmt(c)}. One lookup finds its copy, however far away it is.'
def record138(s):
    k = len(s.clones)
    if k == 1: return 'The copy has no arrows yet. The map key is the node itself, not its value, so two nodes with equal values would stay separate.'
    return f'The map now leads from this original to {fmt(s.current)}′. The arrows are set in the second pass.'
def move138f(s):
    second = s['clone'] is not None
    if s.current is None: return 'All arrows are set, so the second pass is over.' if second else 'Every original now has a copy, so any arrow has a place to land.'
    return f'{fmt(s._prev.current)}′ is finished. Move to the next original, {fmt(s.current)}.' if second else f'Move to the next original, {fmt(s.current)}.'
scene(138, 'fast', view=view, start='while current',
      plan=['First pass: copy each node and save it in a map', 'Second pass: find this copy', 'Set its next arrow by lookup', 'Set its random arrow by lookup', 'Return the first copy'],
      intro='The first pass makes a copy of every node and saves it in a map. The second pass sets the arrows. Each target is found with one map lookup.',
      steps=[step('clones[current]=Node', plan=0, tone='info', title=lambda s: f'Make {fmt(s.current)}′ and save it', say=record138),
             step('current=current.next', plan=lambda s: 1 if s['clone'] is not None else 0, tone='move', expand=lambda s: ['advance' if s['clone'] is not None else 'first'],
                  title=lambda s: 'current moves off the list' if s.current is None else f'current moves to {fmt(s.current)}', say=move138f),
             step('current=head', where=lambda s: bool(s.clones), plan=1, tone='move', title=lambda s: f'current goes back to {fmt(s.current)}', say='The second pass starts at the head again, this time to set the arrows.'),
             step('clone=clones[current]', plan=1, tone='info', expand=lambda s: ['clone'], title=lambda s: f'Look up {fmt(s.current)}: its copy is {fmt(s.current)}′',
                  say=lambda s: f'The map gives the copy of the current original. Next, set the two arrows of {fmt(s.current)}′.'),
             step('clone.next=clones.get', plan=2, tone='good', expand=lambda s: ['next'], title=lambda s: f'{fmt(s.current)}′ next → ' + ('None' if s['clone'].next is None else f'{fmt(s["clone"].next)}′'), say=next138f),
             step('clone.random=clones.get', plan=3, tone='good', expand=lambda s: ['random'],
                  title=lambda s: f'{fmt(s.current)}′ random → ' + ('None' if s.current.random is None else f'{fmt(s["clone"].random)}′'), say=rand138f),
             step('return clones.get(head)', before=True, plan=4, tone='good', expand=lambda s: ['return'], title=lambda s: f'Return {fmt(s._init.head)}′',
                  say='Look up the original head. Its copy is the head of the new list.')],
      facts=lambda s: [('current', 'None' if s.current is None else fmt(s.current), 'active'), ('clone', f'{fmt(s["clone"])}′' if s._sub in ('clone', 'next', 'random') else 'hidden', 'good')],
      outro=lambda s: f'The copied list is complete. {fmt(s._init.head)}′ has random None, and the last copy has next None, just like their originals. The map replaced every search.')

# ---------------------------------------------------------------- 146 LRU Cache
ops_items = lambda s: [f'put {o[1]}={o[2]}' if o[0] == 'put' else f'get {o[1]}' for o in s.operations or []]
def call_at(s):
    """Index of the call being run. Its result is appended only by a step tagged 'answer'."""
    return None if s._phase == 'end' else len(s.results or []) - (1 if s._tag == 'answer' else 0)
said146 = lambda s: f'put {s.key}={s.value}' if s.action == 'put' else f'get {s.key}'
def miss146(where_):
    return step('results.append(-1)', plan=0, tone='bad', where=tag('answer'), title=lambda s: f'get {s.key} returns −1',
                say=lambda s: f'{s.key} was evicted earlier, so {where_} no entry for it. A miss leaves the order unchanged.')
def view(s):
    v, order, t = s.values or {}, s.order or [], s._tag
    mark = {len(order) - 1: 'info'} if t == 'recent' else {}
    mm = {s.key: 'good'} if t in ('store', 'answer') and s.key in v else {s.oldest: 'bad'} if t == 'oldest' else {}
    return [ops('Calls, one at a time', ops_items(s), current=call_at(s), results=s.results or [], side=False),
            array('Order: least recent (left) → most recent (right)', order, index=False, mark=mark),
            mapping('Stored key → value', v, side=True, mark=mm)]
def recent146(s):
    if len(s.order) == 1: return f'{s.key} is the only key, so it is both the newest and the oldest.'
    return f'{s.key} is now the most recent key. {s.order[0]} is first in line to be evicted.'
scene(146, 'brute', view=view, start='for operation',
      plan=['Look the key up', 'Full? Evict the least recent key', 'Record the key as most recent'],
      intro='A cache keeps recently used keys, and drops the one used longest ago when space runs out. The simple way: a map for the values, plus a list of keys in use order that is searched to reorder it.',
      steps=[miss146('the map has'),
             step('order.remove(key)', plan=2, tone='move', where=tag('lift'), title=lambda s: f'{said146(s)}: take {s.key} out of the order', say=lambda s: f'The map has {s.key}, so this is a hit. The order list is searched from the front to find {s.key} and remove it.'),
             step('oldest=order.pop(0)', plan=1, tone='bad', where=tag('oldest'), title=lambda s: f'{said146(s)}: full, so {s.oldest} must go', say=lambda s: f'{s.capacity} keys are stored already. The front of the order is the least recent key, {s.oldest}. Take it out.'),
             step('del values[oldest]', plan=1, tone='bad', where=tag('drop'), title=lambda s: f'Delete {s.oldest} from the map', say=lambda s: f'The order and the map must agree, so {s.oldest} leaves both. There is room for {s.key} now.'),
             step('values[key]=value', plan=2, tone='good', where=tag('store'), title=lambda s: f'{said146(s)}: store the value', say=lambda s: 'The cache is not full, so the pair goes into the map.' if len(s.values) > len(s.order) and s._prev._tag != 'drop' else f'The map now holds {" and ".join(map(str, s.values))}.'),
             step('order.append(key)', plan=2, tone='move', where=tag('recent'), title=lambda s: f'Put {s.key} at the recent end', say=recent146),
             step('results.append(values[key])', plan=0, tone='good', where=tag('answer'), title=lambda s: f'get {s.key} returns {fmt(s.results[-1])}', say=lambda s: f'The value comes straight from the map entry for {s.key}.')],
      facts=lambda s: cards(s, 'capacity:alt key values order oldest', **({} if s._tag in ('oldest', 'drop') else dict(oldest=None))),
      outro='Each successful get scanned the order list and each eviction shifted it. Those scans are what the linked list with a map avoids.')

def view(s):
    row = chain(s.head) if s.head is not None else []
    t = s._tag; loose = s.oldest if t == 'oldest' else s.node if t in ('lift', 'make') else None
    ptr = [('unlinked' if t != 'make' else 'new', loose, 'bad' if t == 'oldest' else 'active')] if loose is not None else [('recent', s.node, 'good')] if t == 'recent' else []
    mm = {s.key: 'good'} if t in ('make', 'answer') and s.key in (s.nodes or {}) else {s.oldest.key: 'bad'} if t == 'oldest' else {}
    return [ops('Calls, one at a time', ops_items(s), current=call_at(s), results=s.results or [], side=False),
            linked('LRU end (left) to MRU end (right)', s, rows=([row] if row else []) + ([[loose]] if loose is not None else []), fields=('next', 'prev', 'random'), ptr=ptr),
            mapping('Stored key → node', s.nodes or {}, side=True, mark=mm)]
def recent146f(s):
    if len(s.nodes) == 1: return f'Node {s.key} is linked just before the MRU end. It is the only node.'
    return f'Four links change and node {s.key} is the most recent. Node {s.head.next.key} is now at the LRU end.'
scene(146, 'fast', view=view, start='for operation',
      plan=['Look the key up in the map', 'Full? Unlink the LRU node', 'Link the node at the MRU end'],
      intro='Keep the keys in a doubly linked list, least recent at one end and most recent at the other. A map finds any node directly, so moving a node is just relinking its two neighbours.',
      steps=[miss146('the map has'),
             step('unlink(node)', plan=0, tone='move', where=tag('lift'), title=lambda s: f'{said146(s)}: unlink node {s.key}', say=lambda s: f'The map leads straight to node {s.key}, with no search. Its two neighbours are linked to each other.'),
             step('unlink(oldest)', plan=1, tone='bad', where=tag('oldest'), title=lambda s: f'{said146(s)}: full, so unlink node {s.oldest.key}', say=lambda s: f'{s.capacity} nodes are stored already. The node right after the LRU end is the least recent one, {s.oldest.key}.'),
             step('del nodes[oldest.key]', plan=1, tone='bad', where=tag('drop'), title=lambda s: f'Delete {s.oldest.key} from the map', say=lambda s: f'The list and the map must agree, so {s.oldest.key} leaves both. There is room for {s.key} now.'),
             step('nodes[key]=node', plan=2, tone='good', where=tag('make'), title=lambda s: f'{said146(s)}: make a node and save it in the map', say=lambda s: f'Node {s.key} is in the map, but it is not linked into the list yet.'),
             step('append(node)', plan=2, tone='move', where=tag('recent'), title=lambda s: f'Link node {s.key} at the MRU end', say=recent146f),
             step('results.append(node.val)', plan=0, tone='good', where=tag('answer'), title=lambda s: f'get {s.key} returns {fmt(s.results[-1])}', say=lambda s: f'The value is read from node {s.key} itself.')],
      facts=lambda s: cards(s, 'capacity:alt key node nodes oldest', **({} if s._tag in ('oldest', 'drop') else dict(oldest=None)), **({} if s._tag in ('lift', 'make', 'recent') else dict(node=None))),
      outro='Each get and put touched only a constant number of links. The map finds nodes and the list keeps their order.')

# ---------------------------------------------------------------- 155 Min Stack
ops_items2 = lambda s: [f'push {fmt(o[1])}' if o[0] == 'push' else o[0] for o in s.operations or []]
def now155(s): return s.operation[0] if s._phase == 'step' and s.operation else None
def view(s):
    cur = call_at(s)
    st_ = s.stack or []; op = now155(s)
    mark = {len(st_) - 1: 'info'} if st_ else {}
    if op == 'getMin': mark = {**mark, st_.index(min(st_)): 'good'}
    return [ops('Calls, one at a time', ops_items2(s), current=cur, results=s.results or []),
            stack('Stack (top is highlighted)', st_, mark=mark, side=False)]
def push155(s):
    v, st_ = s.operation[1], s.stack
    if len(st_) == 1: return f'{fmt(v)} goes on top. A push does no work about the smallest value.'
    if v == min(st_): return f'{fmt(v)} is a new smallest value, but the stack does not record that either.'
    return f'{fmt(v)} lands above {fmt(st_[-2])}. The smallest value is now buried, and nothing notes where it is.'
scene(155, 'brute', view=view, start='for operation',
      plan=['Push: just add the value', 'Pop or top: use the top value', 'getMin: search the whole stack'],
      intro='The stack must answer "what is the smallest value?" at any moment, between other calls. The direct way is to search the whole stack every time it is asked.',
      steps=[step('stack.append(operation[1])', plan=0, tone='move', title=lambda s: f'Push {fmt(s.operation[1])}', say=push155),
             step('stack.pop()', plan=1, tone='bad', title=lambda s: f'Pop {fmt(s._prev.stack[-1])}',
                  say=lambda s: f'{fmt(s._prev.stack[-1])} was the smallest, and nothing records what the next smallest is.' if s._prev.stack[-1] == min(s._prev.stack) else f'{fmt(s._prev.stack[-1])} leaves the top.'),
             step('results.append(stack[-1])', plan=1, tone='info', where=tag('answer'), title=lambda s: f'top → {fmt(s.stack[-1])}',
                  say='The top value is read in one step. Only getMin needs a search.'),
             step('results.append(min(stack))', plan=2, tone='good', where=tag('answer'), title=lambda s: f'getMin → {fmt(min(s.stack))}',
                  say=lambda s: f'Compare all {len(s.stack)} values to find {fmt(min(s.stack))}. None of that work is kept for next time.' if len(s.stack) == 3 else f'The old smallest was popped, so the search starts over and compares what remains to find {fmt(min(s.stack))}.')],
      facts=lambda s: cards(s, 'action stack'),
      outro='Each getMin scanned the whole stack. The better way keeps the answer ready instead of searching for it.')

def view(s):
    cur = call_at(s)
    return [ops('Calls, one at a time', ops_items2(s), current=cur, results=s.results or []),
            stack('Stack (top is highlighted)', s.stack or [], mark={len(s.stack) - 1: 'info'} if s.stack else {}, side=False),
            stack('Smallest value at or below each level', s.min_stack or [], mark={len(s.min_stack) - 1: 'good'} if s.min_stack else {}, side=False)]
scene(155, 'fast', view=view, start='for operation',
      plan=['Push the value and the new minimum', 'Pop both stacks together', 'getMin: read the top of the minimum stack', 'top: read the top of the first stack'],
      intro='Keep a second stack beside the first. Each entry records the smallest value at or below that level, so the current minimum is always on its top.',
      steps=[step('stack.append(value)', plan=0, tone='move', title=lambda s: f'Push {fmt(s.value)} on the first stack', say=lambda s: 'The second stack needs a matching entry for this level.' if len(s.stack) == 1 else f'Now compare {fmt(s.value)} with the minimum so far, {fmt(s.min_stack[-1])}.'),
             step('min_stack.append', plan=0, tone='move', title=lambda s: f'Record the minimum at this level: {fmt(s.min_stack[-1])}',
                  say=lambda s: f'{fmt(s.value)} starts as the minimum: nothing is below it.' if len(s.min_stack) == 1 else f'{fmt(s.value)} beats the old minimum {fmt(s.min_stack[-2])}, so {fmt(s.value)} is recorded.' if s.min_stack[-1] == s.value else f'The old minimum {fmt(s.min_stack[-2])} is still smaller than {fmt(s.value)}, so it is recorded again.'),
             step('stack.pop()', plan=1, tone='bad', title=lambda s: f'Pop {fmt(s._prev.stack[-1])} from the first stack', say='Its minimum entry must leave as well, so that both stacks keep the same height.'),
             step('min_stack.pop()', plan=1, tone='bad', title=lambda s: f'Pop {fmt(s._prev.min_stack[-1])} from the second stack',
                  say=lambda s: f'The minimum drops back to {fmt(s.min_stack[-1])}, which was saved earlier, so nothing is recomputed.'),
             step('results.append(stack[-1])', plan=3, tone='info', where=tag('answer'), title=lambda s: f'top → {fmt(s.stack[-1])}',
                  say='top reads the first stack and changes nothing.'),
             step('results.append(min_stack[-1])', plan=2, tone='good', where=tag('answer'), title=lambda s: f'getMin → {fmt(s.min_stack[-1])}',
                  say=lambda s: 'The answer is already on top of the second stack. One look, no search.' if len(s.stack) == 3 else f'The pop uncovered {fmt(s.min_stack[-1])} on the second stack, so the new minimum was ready without any work.')],
      facts=lambda s: cards(s, 'action value stack min_stack', **({} if s.action == 'push' else dict(value=None))),
      outro='Every call touched only the tops of the stacks. The second stack costs extra memory and buys an instant getMin.')

# ---------------------------------------------------------------- 394 Decode String
example(394, {'s': 'a2[b3[c]]d'}, 'abcccbcccd')
def view(s):
    text, t = list(s.s or ''), s._tag
    if s._phase != 'step': return [array('Text', text, mark={i: 'done' for i in range(len(text))} if s._phase == 'end' else {})]
    if t == 'splice': return [array('Text', text, mark=span(s.start, s.start + len(s.decoded) - 1, 'good'), ptr=[('new text', s.start, 'good')])]
    if t == 'open': return [array('Text', text, mark={s.left: 'info'}, ptr=[('open', s.left, 'info')])]
    if t == 'close': return [array('Text', text, mark=span(s.left, s.right, 'info'), ptr=[('open', s.left, 'info'), ('close', s.right, 'info')])]
    mark = {**span(s.start, s.left - 1, 'active'), **span(s.left, s.right, 'info')} if t == 'count' else span(s.start, s.right, 'good')
    return [array('Text', text, mark=mark, ptr=[('open', s.left, 'info'), ('close', s.right, 'info')])]
scene(394, 'brute', view=view, start='while"["ins:',
      plan=['Find the innermost bracket pair', 'Repeat its text and splice it in'],
      intro='Brackets can nest: a repeat can sit inside another repeat. Work from the inside out: expand a pair with no brackets inside, and repeat until none are left.',
      steps=[step('left=s.rfind', plan=0, tone='info', where=tag('open'), title=lambda s: f'The last "[" is at position {s.left}', say=lambda s: 'No other "[" comes after it, so this pair has no brackets inside.' if s.s.count('[') > 1 else 'Only one "[" is left, so this is the last pair.'),
             step('right=s.find', plan=0, tone='info', where=tag('close'), title=lambda s: f'Its "]" is at position {s.right}', say=lambda s: f'The first "]" after position {s.left} closes this pair. The text inside is "{s.s[s.left + 1:s.right]}".'),
             step('count=int', plan=0, tone='info', where=tag('count'), title=lambda s: f'The repeat count is {s.count}', say=lambda s: f'Read the digits just before the bracket. They begin at position {s.start}.'),
             step('decoded=', plan=1, tone='info', where=tag('repeat'), title=lambda s: f'Repeat "{s.s[s.left + 1:s.right]}" to get "{s.decoded}"',
                  calc=lambda s: f'{s.count} × "{s.s[s.left + 1:s.right]}"', say=lambda s: f'This will replace "{s.s[s.start:s.right + 1]}" in the text.'),
             step('s=s[:start]', plan=1, tone='good', where=tag('splice'), title=lambda s: f'Splice "{s.decoded}" in and drop the brackets',
                  calc=lambda s: f'"{s.s}"', say=lambda s: 'Only the bracketed stretch changed. Everything around it stays as it was.' if '[' in s.s else 'The last pair is gone. The "a" in front and the "d" behind were never inside it.')],
      routine={'while start>0 and s[start-1].isdigit()': 'finds the digits belonging to one repetition count; the frame shows the complete count and encoded stretch'},
      facts=lambda s: cards(s, 'left right start count decoded', **{'open': dict(right=None, start=None, count=None, decoded=None), 'close': dict(start=None, count=None, decoded=None), 'count': dict(decoded=None), 'splice': dict(left=None, right=None, count=None)}.get(s._tag, {})),
      outro=lambda s: f'No brackets remain, so "{s._result}" is the answer. Each pass rescanned the whole text, which is the cost a stack avoids.')

def view(s):
    chars = list(s.s or ''); i = s.index
    return [array('Input, read left to right', chars, ptr=[('now', i, 'active')] if i is not None and s._phase == 'step' else [],
                  mark={j: 'done' for j in range(len(chars))} if s._phase == 'end' else {j: 'done' for j in range(i or 0)}),
            chips('Text being built', [f'"{s.current}"'] if s.current else [], side=True),
            stack('Waiting: text and count', s.stack or [], show=lambda x: f'"{x[0]}" × {x[1]}', side=True)]
def letter394(s):
    if s.char == 'd': return 'Both brackets are closed, so "d" is added once, after all the repeated text.'
    if s.char == 'c': return '"c" is inside two brackets: the inner repeat copies it, then the outer repeat copies that result.'
    return '"b" is inside the first bracket, so it belongs to the text that will be repeated.' if s.stack else 'No bracket is open, so this letter is already part of the final answer.'
scene(394, 'fast', view=view, start='for index',
      plan=['Read letters into the text', 'Digits build the repeat count', '"[" saves the waiting text', '"]" repeats the text and joins it back'],
      intro='Read once, left to right. Keep the text being built and a stack of outer texts waiting to be finished. A "[" pushes the waiting text away; a "]" pops it and joins the repeated text back.',
      steps=[step('current+=char', plan=0, tone='move', where=lambda s: s.char.isalpha(), title=lambda s: f'Add the letter "{s.char}" to the text',
                  calc=lambda s: f'text being built: "{s.current}"', say=letter394),
             step('count=count*10+int(char)', plan=1, tone='info', title=lambda s: f'Digit {s.char}: the repeat count is now {s.count}',
                  say=lambda s: f'The {s.char} belongs to the bracket that opens next, so hold the number until then.' if not s.stack else f'This {s.char} is for the inner bracket. The outer count is already safe on the stack.'),
             step('stack.append((current,count))', plan=2, tone='info', where=tag('save'), title=lambda s: f'"[" saves "{s.stack[-1][0]}" and count {s.stack[-1][1]}',
                  say=lambda s: f'"{s.stack[-1][0]}" and its count wait on the stack until the matching "]".' if len(s.stack) == 1 else f'"{s.stack[-1][0]}" waits too, above "{s.stack[-2][0]}", because this inner pair must be finished first.'),
             step('count=0', plan=2, tone='move', where=lambda s: s.char == '[', title='Reset the text and the count', say=lambda s: 'The text inside this bracket is built from empty, and its own numbers start from 0.' if len(s.stack) == 1 else 'Another fresh start, this time for the inner bracket.'),
             step('prefix,repetition=stack.pop()', plan=3, tone='info', where=tag('back'), title=lambda s: f'"]" takes back "{s.prefix}" and count {s.repetition}', say=lambda s: f'The newest waiting entry belongs to this bracket. "{s.current}" must now be repeated {s.repetition} times.'),
             step('current=prefix+current*repetition', plan=3, tone='good', title=lambda s: f'"]": repeat "{s._prev.current}" {s.repetition} times',
                  calc=lambda s: f'"{s.prefix}" + "{s._prev.current}" × {s.repetition} = "{s.current}"',
                  say=lambda s: f'The inner bracket closes first. Its repeated text joins the "{s.prefix}" that was waiting.' if s.stack else f'The outer bracket closes. Its whole text, inner repeats included, is copied {s.repetition} times after "{s.prefix}".')],
      facts=lambda s: cards(s, 'index char count prefix repetition current:good stack', **(dict(index=None, count=None) if s._tag == 'back' or s.char == ']' else dict(prefix=None, repetition=None))),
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
def tally75(s):
    return ['Only three colors exist, so one counter for each is enough. Nothing in the array moves yet.',
            'A white goes into its own counter. Its place in the array does not matter for counting.',
            'The first red. Every color has now been seen at least once.',
            'A second blue. The counter remembers how many, not where they were.',
            'A second white. Only one value is left to read.',
            'The last value is a second red. The tally 2, 2, 2 now describes the whole array.'][s.index]
WRITE75 = {(0, 0): 'Reds come first, so they take the front slots. The old value there is simply overwritten.',
           (0, 1): 'That uses up the red count, so the red zone is finished.',
           (1, 0): 'Whites start right where the reds stopped.',
           (1, 1): 'Both whites are placed, so everything still to write is blue.',
           (2, 0): 'Blues fill the rest of the array, however its old values looked.',
           (2, 1): 'The last slot is written and the array is sorted.'}
scene(75, 'brute', view=view, start='counts=',
      plan=['Tally each color', 'Write the colors back from the front'],
      intro='There are only three colors, written as 0, 1 and 2. Count how many of each there are, then rewrite the array from the front using those counts.',
      steps=[step('counts[number]+=1', plan=0, tone='info', title=lambda s: f'Tally one {COLOR_NAMES[s.number]} at position {s.index}',
                  calc=lambda s: f'{COLOR_NAMES[s.number]} count is now {s.counts[s.number]}', say=tally75),
             step('nums[write]=color', plan=1, tone='move', title=lambda s: f'Write {COLOR_NAMES[s.color]} at position {s.write}',
                  calc=lambda s: f'the tally says {s.counts[s.color]} {COLOR_NAMES[s.color]}', say=lambda s: WRITE75[s.color, s.step]),
             step('write+=1', plan=1, tone='move', title=lambda s: f'write moves to {s.write}', say=lambda s: 'Every slot is filled.' if s.write == len(s.nums) else f'Positions 0 to {s.write - 1} are final.' if s.write > 1 else 'Position 0 is final.')],
      facts=lambda s: cards(s, 'index number counts write color'),
      outro='Two passes: one to count, one to write. It works because only three colors exist, so the tally fits in three numbers.')

def view(s):
    nums = list(s.nums or []); n = len(nums); label = 'Reds | checked whites | unknown | blues'
    if s._phase == 'end': return [array(label, nums, mark={i: 'done' for i in range(n)})]
    low, mid, high = s.low or 0, s.mid, s.high
    if mid is None or high is None: return [array(label, nums)]
    settled = {**{i: 'done' for i in range(low)}, **{i: 'done' for i in range(high + 1, n)}}
    return [array(label, nums, ptr=[('low', low, 'info'), ('mid', mid, 'active'), ('high', high, 'alt')], mark=settled)]
def red75(s): return s._prev._tag == 'low'
def low75(s):
    if s.low - 1 == s.mid: return f'low and mid were both on position {s.mid}, so the red was already in place. The front zone grows by one.'
    return f'The front zone now ends at position {s.low - 1}. The white swapped to position {s.mid} was checked before.'
def move75(s):
    if s.mid > s.high: return 'mid is beyond high, so nothing unknown is left.'
    return f'Position {s.mid - 1} is settled. Next, look at position {s.mid}.' if red75(s) else f'White belongs in the middle, so position {s.mid - 1} stays as it is. Next, look at position {s.mid}.'
scene(75, 'fast', view=view, start='while mid<=high',
      plan=['Red at mid: swap it into the front zone', 'Blue at mid: swap it into the back zone', 'White: leave it and move mid on'],
      intro='Three pointers split the array: reds before low, blues after high, and checked whites from low up to mid. Everything from mid to high is still unknown.',
      steps=[step('nums[low],nums[mid]=', plan=0, tone='good', where=lambda s: s.low != s.mid, title=lambda s: f'Red at position {s.mid}: swap it to position {s.low}', calc=lambda s: f'swap positions {s.low} and {s.mid}', say=lambda s: f'The front zone ends just before position {s.low}, so the red goes there. A checked white comes back to mid.'),
             step('low+=1', plan=0, tone='move', where=tag('low'), title=lambda s: f'low moves to {s.low}', say=low75),
             step('nums[mid],nums[high]=', plan=1, tone='good', where=lambda s: s.mid != s.high, title=lambda s: f'Blue at position {s.mid}: swap it to position {s.high}', calc=lambda s: f'swap positions {s.mid} and {s.high}', say=lambda s: f'The back zone starts just after position {s.high}, so the blue goes there. The {COLOR_NAMES[s.nums[s.mid]]} that came to mid has not been checked.'),
             step('high-=1', plan=1, tone='move', title=lambda s: f'high moves to {s.high}', say=lambda s: f'The back zone grows by one. mid stays on position {s.mid}, because the value there is new.' if s.mid <= s.high else 'The blue was already at the back, and nothing unknown is left.'),
             step('mid+=1', plan=lambda s: 0 if red75(s) else 2, tone='move', title=lambda s: f'mid moves to {s.mid}' if red75(s) else f'White at position {s.mid - 1} stays: mid moves to {s.mid}', say=move75)],
      facts=lambda s: cards(s, 'low mid:active high'),
      outro='Reds are at the front, blues at the back and whites in between. One pass, constant extra space and no counting.')

# ---------------------------------------------------------------- 153 Find Minimum in Rotated Sorted Array
def view(s):
    nums = list(s.nums or []); now = s.index if s._phase == 'step' else None
    best_i = nums.index(s.best) if s.best in nums else None
    mark = {best_i: 'good' if s._phase == 'end' else 'info'} if best_i is not None else {}
    return [array('Rotated list: smallest so far is marked', nums, ptr=[('now', now, 'active')] if now is not None else [], mark=mark)]
def scan153(s):
    if s.index == 0: return f'The first value, {s.best}, is the only one seen, so it is the smallest for now.'
    if s.best != s._prev.best: return f'{s.number} drops below {s._prev.best}. In a rotated list this drop is the minimum, but a plain scan cannot tell and reads on.'
    if s.index == len(s.nums) - 1: return f'That was the last value. Only now can the scan be sure that {s.best} is the smallest.'
    if s.index == 1: return f'A bigger value cannot be the minimum, so {s.best} stays.'
    if s.index == 2: return f'{s.number} is also bigger. Each check only rules out the one value just read.'
    if s.index == 3: return f'The values keep rising: {s.number} cannot be the smallest either.'
    return f'{s.number} is larger than {s.best}. The scan does not use the order, so it goes on checking every value.'
scene(153, 'brute', view=view, start='for index',
      plan=['Start with the first value as the best', 'Keep the smaller of best and each value'],
      intro='A rotated sorted list has its smallest value somewhere in the middle. The simplest sure method checks every value and keeps the smallest.',
      steps=[step('best=min', plan=1, tone=lambda s: 'good' if s.best != s._prev.best else 'info',
                  title=lambda s: f'Best starts at {s.best}' if s.index == 0 else (f'{s.number} is the new smallest' if s.best != s._prev.best else f'{s.number} is not smaller than {s.best}'),
                  say=scan153)],
      facts=lambda s: cards(s, 'index number best:good'),
      outro=lambda s: f'The smallest value is {s._result}. Every value was compared, so this scan needed one comparison per value.')

def view(s):
    nums = list(s.nums or []); n = len(nums); l, r, mid = s.left, s.right, s.mid
    label = 'Rotated list: the search range is shaded'
    if s._phase == 'end': return [array(label, nums, ptr=[('answer', l, 'good')], mark={l: 'good'} if l is not None else {})]
    if l is None or r is None: return [array(label, nums)]
    ptr = [('left', l, 'info'), ('right', r, 'alt')] + ([('mid', mid, 'active')] if mid is not None else [])
    return [array(label, nums, ptr=ptr, window=(l, r, 'info'), mark={i: 'dim' for i in range(n) if i < l or i > r})]
def mid153(s):
    a, b = s.nums[s.left], s.nums[s.right]
    if s.right - s.left == len(s.nums) - 1: return 'If the middle is bigger than the right end, the list drops between them and the minimum is there. If not, that stretch only rises.'
    if s.right - s.left == 1: return f'Two candidates remain, {a} and {b}. The middle rounds down to the left one.'
    return f'Only positions {s.left} to {s.right} remain. Compare their middle with the right end, {b}.'
scene(153, 'fast', view=view, start='while left<right',
      plan=['Look at the middle value', 'Middle above the right end: the break is to the right', 'Otherwise the break is at mid or to its left'],
      intro='The list is sorted in two pieces. Comparing the middle with the right end tells which piece contains the smallest value, so half the list can be dropped each round.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', title=lambda s: f'Middle is {s.nums[s.mid]}, at position {s.mid}',
                  calc=lambda s: f'{s.nums[s.mid]} compared with the right end, {s.nums[s.right]}', say=mid153),
             step('left=mid+1', plan=1, tone='move', title=lambda s: f'{s.nums[s.mid]} is above the right end',
                  say=lambda s: f'Going right from {s.nums[s.mid]}, the values must fall somewhere to reach {s.nums[s.right]}. So the minimum is after mid, and everything up to mid goes.' if s.left < s.right else f'{s.nums[s.mid]} is above {s.nums[s.right]} too, so it goes. One candidate is left, and it needs no test.'),
             step('right=mid', plan=2, tone='info', title=lambda s: f'{s.nums[s.mid]} is not above the right end',
                  say=lambda s: f'{s.nums[s.mid]} to {s.nums[s._prev.right]} rises with no drop, so nothing after mid is smaller than {s.nums[s.mid]}. Keep mid as a candidate.')],
      facts=lambda s: cards(s, 'left right mid:active'),
      outro=lambda s: f'One position is left, holding {s._result}. Each round dropped about half, so three rounds were enough for {len(s.nums)} values.')

# ---------------------------------------------------------------- 33 Search in Rotated Sorted Array
def view(s):
    nums = list(s.nums or []); i = s.index if s._phase == 'step' else None
    if s._phase == 'end': return [array('Positions, left to right', nums, ptr=[('found', s._result, 'good')], mark={s._result: 'good'})]
    return [array('Positions, left to right', nums, ptr=[('now', i, 'active')] if i is not None else [],
                  mark={**{j: 'dim' for j in range(i or 0)}, **({i: 'good'} if s._branch else {})})]
def miss33(s):
    if s._branch: return 'The target is found, so this position is the answer.'
    if s.index == 0: return 'A miss rules out this one position and nothing else.'
    if s.index == 1: return f'{s.number} is larger than {s.target}, but the scan does not use that to skip ahead.'
    if s.index == 2: return f'{s.number} is not it either, so move to the next position.'
    if s.index == 5: return f'{s.nums[4]} has just fallen to {s.number}: the break between the sorted pieces. The scan ignores this clue.'
    if s.index == 6: return f'{s.number} is one below the target, yet the scan still learns only that this position misses.'
    return f'{s.number} is not the target, so move to the next position.'
scene(33, 'brute', view=view, start='for index',
      plan=['Look at each position in turn', 'Compare the value with the target', 'Return the first match'],
      intro=lambda s: f'Find where {s.target} sits. The list is in two sorted pieces, but the simplest sure method checks each position until the target appears.',
      steps=[step('if number==target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'{s.number} at position {s.index} is the target' if s._branch else f'{s.number} at position {s.index} is not {s.target}',
                  say=miss33)],
      facts=lambda s: cards(s, 'target:alt index number'),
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
def mid33(s):
    v = s.nums[s.mid]; a, b = s.nums[s.left], s.nums[s.right]
    if v == s.target: return f'Only one position is left, and it holds {v}.' if s.left == s.right else f'The middle holds {v}, which is the target.'
    if s.right - s.left == len(s.nums) - 1: return f'{v} is not {s.target}, so decide which side to keep. At least one side of the middle is in order.'
    if s.right - s.left == 1: return f'{v} is not {s.target}. Only {a} and {b} are still live.'
    return f'{v} is not {s.target}. The live values run from {a} to {b}; look for the ordered side again.'
def ordered33(s):
    a, v, b = s.nums[s.left], s.nums[s.mid], s.nums[s.right]
    if s.left == s.mid: return f'The left endpoint is the middle itself. Since {v} was already checked, only the position to its right can still match.'
    if s._branch: return f'{a} ≤ {v}, so positions from left through the middle are in order.'
    return f'{a} > {v}, so the rotation break is on the left. Values from the middle through the right endpoint, {v} through {b}, are in order.'
scene(33, 'fast', view=view, start='while left<=right',
      plan=['Check the middle position', 'Find which half is in order', 'Keep the side that can hold the target', 'Found it'],
      intro='Each round looks at the middle. One half of a rotated list is always in order, so its two ends tell whether the target can be inside it. If it can, keep that half; if not, keep the other.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', title=lambda s: f'Middle is {s.nums[s.mid]}, at position {s.mid}', say=mid33),
             step('if nums[left]<=nums[mid]', plan=1, tone='info', title=lambda s: 'Left endpoint equals the middle' if s.left == s.mid else 'The left side is in order' if s._branch else 'The right side is in order',
                  calc=lambda s: f'{s.nums[s.left]} ≤ {s.nums[s.mid]}' if s._branch else f'{s.nums[s.left]} > {s.nums[s.mid]}',
                  say=ordered33),
             step('right=mid-1', plan=2, tone='move', title=lambda s: f'Keep positions {s.left} to {s.right}' if s.left < s.right else f'Only position {s.left} is left',
                  say=lambda s: f'{s.nums[s.left]} ≤ {s.target} < {s.nums[s.mid]}, so search the ordered part before the middle.' if s.nums[s.left] <= s.nums[s.mid] else f'{s.target} is outside the ordered range from {s.nums[s.mid]} through {s.nums[s._prev.right]}. Search before the middle.'),
             step('left=mid+1', plan=2, tone='move', title=lambda s: f'Keep positions {s.left} to {s.right}' if s.left < s.right else f'Only position {s.left} is left',
                  say=lambda s: f'{s.target} differs from {s.nums[s.mid]}, already checked at the left endpoint. Check the remaining position.' if s._prev.left == s.mid else f'{s.target} is outside the ordered range from {s.nums[s._prev.left]} through {s.nums[s.mid]}. Search after the middle.' if s.nums[s._prev.left] <= s.nums[s.mid] else f'{s.nums[s.mid]} < {s.target} ≤ {s.nums[s.right]}, so search the ordered part after the middle.'),
             step('return mid', plan=3, tone='good', title=lambda s: f'Found the target at position {s._ret}', say='The middle value equals the target, so this position is the answer.')],
      facts=lambda s: cards(s, 'target:alt left right mid:active'),
      outro=lambda s: f'The target is at position {s._result}. Each round dropped about half the positions, so the search needed only a few rounds.')

# ---------------------------------------------------------------- 875 Koko Eating Bananas
example(875, {'piles': [3, 6, 7, 11, 14], 'h': 11}, 5)
def pile_view(s, speed):
    hrs = [-(-p // speed) for p in s.piles] if speed else None
    return array('Piles, with the hours each one takes', s.piles, index=False, heads=[f'{x} h' for x in hrs] if hrs else ['' for _ in s.piles])
def view(s):
    v = s.speed; ok = s.hours is not None and s.hours <= s.h
    return [numline('Eating speed', 1, max(s.piles), ptr=[('try', v, 'good' if ok else 'active')], mark={**{x: 'bad' for x in range(1, v or 1)}, **({v: 'good' if ok else 'bad'} if v else {})}), pile_view(s, v)]
hours_calc = lambda v: lambda s: ' + '.join(str(-(-p // s[v])) for p in s.piles) + f' = {s.hours} hours'
def slow875(s):
    if s._branch: return f'It fits in {s.h} hours, and every slower speed failed.'
    over = s.hours - s.h
    if s.speed == 1: return f'One banana an hour takes {s.hours} hours, {over} more than the {s.h} allowed.'
    if s.speed == 2: return f'Twice as fast cuts the time a lot, but it is still {over} hours over.'
    if over == 1: return 'Only 1 hour over now. The next speed may be enough.'
    return f'Closer, but still {over} hours over: the big piles take too long.'
scene(875, 'brute', view=view, plan=['Pick the next speed', 'Add up the hours for all piles', 'First speed that fits the limit wins'],
      intro=lambda s: f'Koko has {s.h} hours and eats from one pile per hour. Try speeds from 1 upward until everything is finished in time.',
      steps=[step('if hours<=h', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad', calc=hours_calc('speed'), title=lambda s: f'Speed {s.speed} is ' + ('fast enough' if s._branch else 'too slow'), say=slow875)],
      facts=lambda s: cards(s, 'h:alt speed hours'),
      outro=lambda s: f'Speed {s._result} is the slowest that works. Every slower speed was tested in turn first.')
def view(s):
    v = s.mid if s._phase == 'step' else None; moved = s._phase == 'step' and s.hours is not None and (s.left == s.mid + 1 or s.right == s.mid) if s.mid is not None else False
    ok = s.hours is not None and s.hours <= s.h
    return [numline('Eating speed: blue is still possible', 1, max(s.piles), window=(s.left or 1, s.right or max(s.piles)),
                    ptr=[('low', s.left, 'info'), ('high', s.right, 'alt')] + ([('answer', s._result, 'good')] if s._phase == 'end' else []), mark={v: 'good' if ok else 'bad'} if v else {s._result: 'good'} if s._phase == 'end' else {}),
            pile_view(s, v or s._result)]
def test875(s):
    if s._branch:
        if s.mid == s.left: return f'{s.hours} hours just fits the limit of {s.h}. Every slower speed is already ruled out, so {s.mid} is the slowest that works.' if s.hours == s.h else f'{s.hours} hours fits, and every slower speed is already ruled out.'
        if s.left == 1: return f'{s.hours} hours is within the limit of {s.h}, so {s.mid} works. Something slower might work too.'
        return f'{s.h - s.hours} hours to spare at {s.mid}, so a slower speed may still fit. Check below it.'
    return f'At {s.mid} Koko needs {s.hours} hours, {s.hours - s.h} too many. Anything slower takes at least as long.'
def fits875(s):
    if s.left == s.right: return f'Both ends meet at {s.left}, so the search is over.'
    if s.left == 1: return f'{s.mid} stays as a candidate. Every faster speed can go, since none of them is the slowest.'
    return f'The upper end comes down to {s.mid}, leaving only {s.left} untested below it.'
keep875 = lambda s: f'Only speed {s.left} is left' if s.left == s.right else f'Keep speeds {s.left} to {s.right}'
scene(875, 'fast', view=view, start='while left<right',
      plan=['Try the middle speed', 'Fast enough? Drop everything faster', 'Too slow? Drop it and everything slower'],
      intro='If a speed works, every faster speed works too. That one-way pattern means each test can rule out half of the remaining speeds.',
      steps=[step('if hours<=h', plan=0, tone=lambda s: 'good' if s._branch else 'bad', calc=hours_calc('mid'), title=lambda s: f'Speed {s.mid} is ' + ('fast enough' if s._branch else 'too slow'), say=test875),
             step('right=mid', plan=1, tone='move', title=keep875, say=fits875),
             step('left=mid+1', plan=2, tone='move', title=keep875, say=lambda s: f'{s.mid} failed, so it goes, along with everything slower. The answer is between {s.left} and {s.right}.')],
      facts=lambda s: cards(s, 'h:alt left right mid:active hours'),
      outro=lambda s: f'Only speed {s._result} is left. Halving replaced a test of every speed.')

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
EVERY22 = [''.join(p) for p in __import__('itertools').product('()', repeat=6)]
order22 = EVERY22.index
EARLY22 = {')(((((': 'Every string from here on starts with a closer, which has nothing to match. The other characters cannot save it.',
           '))))))': 'Nothing but closers, and still this string was generated and tested.'}
def skipped22(s):
    before = -1 if s._prev is None or not s._prev.choices else order22(cand(s._prev))
    rest = EVERY22[before + 1:order22(cand(s)) if s._phase != 'end' else len(EVERY22)]
    if not rest: return ''
    assert all(fail_at(c) is not None for c in rest)
    return f'{len(rest)} strings from "{rest[0]}" to "{rest[-1]}". Each has a closer too early.'
def open22b(s):
    if cand(s) in OPEN22: return OPEN22[cand(s)]
    n = s.balance
    return f'No closer came too early in "{cand(s)}", but {n} opener{"s" if n > 1 else ""} never close{"" if n > 1 else "s"}.'
OPEN22 = {'((((()': 'Only one closer, at the very end. It settles one opener and the other 4 keep waiting.',
          '(((()(': 'The only closer sits among the openers. It settles one of them, and more openers surround it.',
          '(((())': 'Two closers at the end match the two inner openers. The first two are still waiting.',
          '((()((': 'The single closer matches the third opener. Two openers before it and two after stay open.',
          '((()()': 'Each closer finds the opener just before it, but the two outer openers stay open.',
          '((())(': 'Two closers match the inner openers, then one more opener arrives. The first and last stay open.',
          '(()(()': 'Both closers find partners, yet the first and fourth characters are still waiting.',
          '(()()(': 'The two inner pairs close, but the first and last openers never do.',
          '()((()': 'The front pair is fine. After it, only one of three openers gets closed.',
          '()(()(': 'A pair, then an opener, another pair and an opener. Both lone openers stay waiting.',
          '((((((': 'No closer ever appears, so all 6 openers are left waiting.',
          '(()(((': '4 openers are never closed. No closer came too early, so only the final count rejects it.',
          '(())((': 'The first four characters are fine. The last two open pairs that never close.',
          '()((((': 'Only the first "(" gets a partner. The other 4 wait forever.',
          '()()((': 'Two pairs close properly, then two openers are stranded at the end.'}
KEPT22 = {'((()))': 'Three pairs nested inside each other. Every closer finds an opener, and the balance ends at zero.',
          '(()())': 'One outer pair holding two pairs side by side.',
          '(())()': 'A nested pair, followed by a single pair.',
          '()(())': 'The same two shapes in the other order: single first, then nested.',
          '()()()': 'Three separate pairs in a row, each closed at once.'}
def early22(s):
    k = fail_at(list(s.choices))
    if cand(s) in EARLY22: return EARLY22[cand(s)]
    if cand(s) == '(()))(': return f'Balance is openers minus closers. The ")" at position {k} pushes it below zero, and nothing later can repair that.'
    return f'In "{cand(s)}" the ")" at position {k} has no opener left to match, so what follows does not matter.'
scene(22, 'brute', view=view, start='for choices',
      plan=['Try every mix of openers and closers', 'Drop any candidate whose balance dips below zero', 'Keep the candidates that end at zero'],
      intro=lambda s: f'The search tests all {4 ** s.n} strings of length {2 * s.n}. The walkthrough draws 25 candidates and groups the other 39 by why they fail.',
      steps=[step('break', plan=1, tone='bad', title=lambda s: f'Reject "{cand(s)}": a closer is too early',
                  where=lambda s: order22(cand(s)) <= 22 or cand(s) in EARLY22, calc=lambda s: f'balance drops to {fmt(s.balance)}', say=early22),
             step('if balance==0', plan=2, tone='bad', where=lambda s: s.balance != 0,
                  title=lambda s: f'Reject "{cand(s)}": openers left open', calc=lambda s: f'balance ends at {s.balance}', say=open22b),
             step('answer.append', plan=2, tone='good', title=lambda s: f'"{cand(s)}" is balanced and kept',
                  say=lambda s: KEPT22.get(cand(s), 'Every opener found its closer and the balance ends at zero.'))],
      gap=skipped22, routine={'for char in choices': 'reading one string bracket by bracket; the step names the string and its balance'},
      facts=lambda s: cards(s, 'n:alt choices balance answer', choices=cand(s) or None),
      outro=lambda s: f'{len(s._result)} of the {4 ** s.n} candidates were balanced. The grouped candidates all failed at an unmatched closer.')

def view(s):
    return [calltree('Choices so far (each box is the text so far)', s, name=lambda c: f'"{c.path}"'),
            chips('Strings saved', s.answer or [], side=True)]
SAVE22 = {'((()))': 'The first full string, reached by opening as long as possible: all three pairs are nested.',
          '(()())': 'Two pairs side by side inside one outer pair.',
          '(())()': 'This time the first group closes early, leaving room for one more pair after it.',
          '()(())': 'A single pair first, then a nested one.',
          '()()()': 'The last one: every opener is closed at once.'}
def open22(s):
    if not s.path: return 'A closer cannot come first, because it would have nothing to match. So "(" is forced.'
    if s.opened == s.closed: return f'Everything in "{s.path}" is matched, so a ")" would be invalid here. "(" is forced.'
    if s.opened == s._args['n'] - 1: return f'Both moves are legal after "{s.path}". The "(" branch goes first and uses the last opener.'
    return f'Both moves are legal after "{s.path}". Try "(" first and come back for ")" later.'
def close22(s):
    w = s.opened - s.closed
    if s.opened == s._args['n']:
        if w == 1: return f'Close the last pair to finish "{s.path})".'
        return f'All openers are used. After this closer, {w - 1} still {"needs" if w == 2 else "need"} to close.'
    return f'After exploring "(" from "{s.path}", try ")" here.'
scene(22, 'fast', view=view,
      plan=['Add an opener while openers remain', 'Add a closer only when it closes an opener', 'Save a string once it is full'],
      intro='Build each string one bracket at a time. Only two choices exist, and both keep the string valid: add an opener while openers remain, or add a closer if there is an opener still open.',
      steps=[step('backtrack(path+"(",opened+1,closed)', before=True, plan=0, tone='move', title=lambda s: f'Add "(" after "{s.path}"' if s.path else 'Start with "("',
                  calc=lambda s: f'openers used: {s.opened} of {s._args["n"]}', say=open22),
             step('backtrack(path+")",opened,closed+1)', before=True, plan=1, tone='move', title=lambda s: f'Add ")" after "{s.path}"',
                  calc=lambda s: f'{s.opened} opened − {s.closed} closed = {s.opened - s.closed} waiting', say=close22),
             step('answer.append', plan=2, tone='good', title=lambda s: f'Save "{s.path}"', say=lambda s: SAVE22.get(s.path, 'Every bracket is used and matched.'))],
      facts=lambda s: cards(s, 'n:alt path opened closed answer'),
      outro=lambda s: f'{len(s._result)} strings. Only valid choices were ever made, so no candidate had to be thrown away.')

# ---------------------------------------------------------------- 78 Subsets
def view(s):
    n = len(s.nums); cur = s.current or []
    return [array('Numbers: take the ones whose switch is on', s.nums, index=False, heads=['on' if s.mask is not None and s.mask >> i & 1 else 'off' for i in range(n)], mark={i: 'good' if s.mask >> i & 1 else 'dim' for i in range(n)} if s.mask is not None and s._phase != 'end' else {}),
            chips('Subsets found', [fmt(x) for x in s.answer or []])]
def mask78(s):
    a, b, c = s.nums
    return {0: 'All switches off gives the empty subset.', 1: f'The first switch turns on: {a} by itself.',
            2: f'{b} is switched on and {a} off again.', 3: 'Now both of the first two are on.',
            4: f'{c} turns on and the others reset. From here the first four patterns repeat, each with {c} added.',
            5: f'The second pattern again, {a} alone, now with {c}.', 6: f'The third pattern again, {b} alone, now with {c}.',
            7: 'Every switch is on: the full set, and the last combination.'}[s.mask]
scene(78, 'brute', view=view, start='for mask',
      plan=['Take the next on/off combination', 'Collect the numbers switched on', 'Save that subset'],
      intro=lambda s: f'Every number is either in or out. {len(s.nums)} yes/no switches give {2 ** len(s.nums)} combinations, one per subset.',
      steps=[step('answer.append', plan=2, tone='good', title=lambda s: f'Combination {s.mask + 1}: {fmt(s.current)}', say=mask78)],
      facts=lambda s: cards(s, 'mask current:active answer', current=None if s.current is None else fmt(s.current)),
      outro=lambda s: f'All {len(s._result)} subsets appear in switch order. The example output uses backtracking order. Either order gives the same subsets.',
      routine={'for index,number in enumerate(nums)': 'reading the switches of one combination; the step shows the whole subset'})
def view(s):
    return [calltree('Choices explored (each box is the subset so far)', s, name=lambda c: label78(s, c), only='backtrack'), chips('Subsets found', [fmt(x) for x in s.answer or []])]
def label78(s, c):
    picks, by = [], {x.id: x for x in s._calls}
    while c is not None and c.name == 'backtrack':
        if c.start: picks.append(s.nums[c.start - 1])
        c = by.get(c.parent)
    return '{' + ', '.join(map(str, reversed(picks))) + '}'
def save78(s):
    if not s.path: return 'Choosing nothing is already a subset. Every point in the exploration is saved the same way.'
    rest = s.nums[s.start:]
    if rest: return f'{fmt(s.path)} is a subset as it stands. It can still grow with {" or ".join(map(str, rest))}.'
    return f'{fmt(s.path)} is saved. {s.path[-1]} is the last number, so nothing can be added.'
def back78(s):
    x, later = s.nums[s.index], s.nums[s.index + 1:]
    if later: return f'Every subset that begins {fmt(s.path + [x])} is saved. Back at {fmt(s.path)}, try {later[0]} in that place.'
    if s.path: return f'Nothing comes after {x}, so remove it. {fmt(s.path)} is now finished too.'
    return f'The branch that starts with {x} was the last one.'
scene(78, 'fast', view=view,
      plan=['Save the current subset', 'Add one later number and explore', 'Take it back out, try the next'],
      intro='Build subsets by adding one number at a time, always from further right. Going right only means no subset appears twice.',
      steps=[step('path.append', plan=1, tone='move', title=lambda s: f'Add {s.path[-1]} to the subset', say=lambda s: f'The subset grows from {fmt(s.path[:-1])} to {fmt(s.path)}. Explore everything that starts this way.'),
             step('answer.append', plan=0, tone='good', title=lambda s: f'Save {fmt(s.path)}' if s.path else 'Save the empty subset', say=save78),
             step('path.pop()', plan=2, tone='bad', title=lambda s: f'Take {s.nums[s.index]} back out', say=back78)],
      facts=lambda s: cards(s, 'start index path:active answer', path=None if s.path is None else fmt(s.path)),
      outro=lambda s: f'Every branch is explored: {len(s._result)} subsets, none repeated.')

# ---------------------------------------------------------------- 215 Kth Largest Element
example(215, {'nums': [3, 2, 7, 5, 6, 4], 'k': 3}, 5)
def view(s):
    r = s.ranked; i = s._sub; end = s._phase == 'end'
    return [array('Input', s.nums, small=True, index=False), array('Sorted, largest first', r or [''] * len(s.nums), ptr=[('rank ' + str(i + 1), i, 'good' if i == s.k - 1 else 'active')] if i is not None else [(f'rank {s.k}', s.k - 1, 'good')] if end else [], mark={**{j: 'dim' for j in range(i or 0)}} if i is not None else {s.k - 1: 'good'} if end else {})]
def rank215(s):
    if s._sub == s.k - 1: return 'This is the rank we want.'
    if s._sub == 0: return f'The largest of all. Rank {s.k} is {s.k - 1} places further along.'
    return f'Still short of rank {s.k}, so step past it.'
scene(215, 'brute', view=view, plan=['Sort everything, largest first', 'Count down to rank k'],
      intro=lambda s: f'We want the number with rank {s.k} from the top. Sorting puts every number at its rank.',
      steps=[step('ranked=sorted', plan=0, tone='move', title='Sort the whole array', say='Every number is now at its rank. This also orders numbers we never needed.'),
             step('return', plan=1, tone=lambda s: 'good' if s._sub == s.k - 1 else 'info', expand=lambda s: range(s.k), title=lambda s: f'Rank {s._sub + 1} is {s.ranked[s._sub]}', say=rank215)],
      facts=lambda s: cards(s, 'k:alt ranked'),
      outro=lambda s: f'{s._result} has rank {s.k}. Only one position mattered, yet all of them were sorted.')
def view(s):
    i = s.index if s._phase != 'end' else None
    return [array('Numbers, read left to right', s.nums, ptr=[('now', i, 'active')], mark={j: 'dim' for j in range(i if i is not None else len(s.nums) if s._phase == 'end' else 0)}), heap(f'The {s.k} largest so far (smallest on top)', s.heap or [], mark={0: 'good' if s._phase == 'end' else 'info'})]
def add215(s):
    n, size = s.number, len(s.heap)
    if size == 1: return f'There is room for {s.k} numbers, so every one is kept for now.'
    if size == 2: return f'{n} is kept too. Being smaller, it moves to the top.' if n == s.heap[0] else f'{n} is kept too, below the smaller number on top.'
    if size <= s.k: return f'{n} fills the last place. From now on each newcomer pushes someone out.'
    if n == min(s.heap): return f'{n} is the smallest of these {size}, so it is about to go straight back out.'
    return f'{n} joins, which makes {size}. That is one too many, so the smallest, on top, must leave.'
def drop215(s):
    x = min(s._prev.heap); rest = sorted(s.heap)
    return f'{", ".join(map(str, rest[:-1]))} and {rest[-1]} are all larger than {x}, so {x} can never be the answer.'
scene(215, 'fast', view=view, start='for index',
      plan=['Add the next number', 'Too many? Remove the smallest', 'The top is the kth largest'],
      intro=lambda s: f'Keep only the {s.k} largest numbers seen so far. A heap keeps the smallest of them on top, ready to be replaced.',
      steps=[step('heapq.heappush', plan=0, tone='info', title=lambda s: f'Add {s.number}', say=add215),
             step('heapq.heappop', plan=1, tone='bad', title=lambda s: f'Remove {min(s._prev.heap)}', say=drop215)],
      facts=lambda s: cards(s, 'k:alt index number heap'),
      outro=lambda s: f'The top of the heap, {s._result}, is the smallest of the {s.k} largest: exactly rank {s.k}.')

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
def set981(s):
    recs = s.storage[s.key]
    if len(recs) == 1:
        if len(s.storage) == 1: return f'Set times only increase, so adding each record at the end keeps the records of a key sorted by time.'
        return f'"{s.key}" is a new key, so it gets its own list. Its records never mix with those of other keys.'
    return f'Time {s.timestamp} is later than {recs[-2][0]}, so appending keeps "{s.key}" in time order.'
def keep981(s):
    recs = s.storage[s.key]
    if s.time == recs[-1][0]: return f'This is the newest record and it is still in time, so "{s.value}" is the final answer.'
    if s.time == recs[0][0]: return f'"{s.value}" was saved early enough for time {s.timestamp}. A later record may be too.'
    return f'"{s.value}" is newer than "{s._prev.answer}" and still in time, so it takes its place.'
scene(981, 'brute', view=view,
      plan=['set: add the record at the end', 'get: read records from oldest', 'Stop at the first record that is too late'],
      intro='get asks for the value a key had at a given time: the latest record saved at or before it. The direct way reads the records of that key from the oldest.',
      steps=[step('storage.setdefault', plan=0, tone='move', title=lambda s: f'set {s.key} = {s.value} at time {s.timestamp}', say=set981),
             step('answer=value', plan=1, tone='good', title=lambda s: f't={s.time} is not after {s.timestamp}: keep "{s.value}"', say=keep981),
             step('break', plan=2, tone='bad', title=lambda s: f't={s.time} is after {s.timestamp}: stop',
                  say=lambda s: f'Even the oldest record is after time {s.timestamp}, so no record qualifies.' if s.time == s.storage[s.key][0][0] else f'Records are in time order, so every record from t={s.time} onward is too late.'),
             step('results.append(answer)', plan=2, tone='info', before=True, expand=lambda s: ['return'], title=lambda s: f'get returns "{s.answer}"',
                  say=lambda s: f'No record was saved at or before time {s.timestamp}, so the answer is an empty string.' if not s.answer else f'"{s.answer}" is the latest value saved at or before time {s.timestamp}.')],
      facts=lambda s: cards(s, 'key timestamp:alt time value answer:good storage', **(dict(key=None) if s.action == 'get' else dict(time=None, answer=None))),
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
times981 = lambda recs: ' and '.join(f't={t}' for t, _ in recs)
def start981(s):
    if len(s.results) == 5: return f'All {len(s.records)} records of "{s.key}" could be the answer. None is chosen yet.'
    if s.timestamp < s.records[0][0]: return f'A new question, so all {len(s.records)} records are open again.'
    return f'Time {s.timestamp} is later than every set, yet the search still starts with all {len(s.records)} records.'
def look981(s):
    a, b = s.records[s.left][0], s.records[s.right][0]
    if len(s.results) == 5 and s.right - s.left == len(s.records) - 1: return 'Test the middle record. If it is early enough, better ones can only be later; if too late, look earlier.'
    if s.left == s.right: return f'Only t={a} is still open, so it is the one to test.'
    return f'Records from t={a} to t={b} are still open. Test the middle one.'
def early981(s):
    rest = s.records[s.left:s.right + 1]
    if not rest: return f'No newer record is left to try.'
    if len(rest) == 1: return f'Only t={rest[0][0]} could improve on it.'
    return f'Older records can only be worse, so search the newer ones, t={rest[0][0]} to t={rest[-1][0]}.'
def late981(s):
    gone = s.records[s.mid:s._prev.right + 1]
    if len(gone) == 1:
        return f'Even the oldest record is after time {s.timestamp}. Nothing is left to check.' if s.mid == 0 else f'This record is after time {s.timestamp}, so drop it.'
    if len(gone) == 2: return f'{times981(gone)} are both after time {s.timestamp}, so both are dropped.'
    return f'Everything from t={gone[0][0]} on is after time {s.timestamp}, so {len(gone)} records are dropped at once.'
scene(981, 'fast', view=view,
      plan=['set: add the record at the end', 'get: check the middle record', 'Early enough: save it, search later', 'Too late: search earlier'],
      intro='The records of a key are already sorted by time. So get can binary search for the last record that is not after the asked time.',
      steps=[step('storage.setdefault', plan=0, tone='move', title=lambda s: f'set {s.key} = {s.value} at time {s.timestamp}', say=set981),
             step('answer=""', plan=1, tone='info', where=tag('open'), title=lambda s: f'get {s.key} at time {s.timestamp}', say=start981),
             step('mid=(left+right)//2', plan=1, tone='info', title=lambda s: f'Check the middle record, t={probe981(s)}',
                  calc=lambda s: f'is {probe981(s)} ≤ {s.timestamp}?', say=look981),
             step('answer=records', plan=2, tone='good', where=tag('save'), title=lambda s: f't={probe981(s)} is early enough: save "{s.answer}"', say=lambda s: f'{probe981(s)} is not after {s.timestamp}, so "{s.answer}" could be the answer. A newer record may still be better.'),
             step('left=mid+1', plan=2, tone='move', where=tag('newer'), title=lambda s: 'Search only the newer records', say=early981),
             step('right=mid-1', plan=3, tone='bad', title=lambda s: f't={probe981(s)} is too late', say=late981),
             step('results.append(answer)', plan=2, tone='info', before=True, expand=lambda s: ['return'], title=lambda s: f'get returns "{s.answer}"',
                  say=lambda s: 'No records remain and none was early enough, so the answer is an empty string.' if not s.answer else f'No records remain to check, and "{s.answer}" is the latest one that was early enough.')],
      facts=lambda s: cards(s, 'key value timestamp:alt left right mid:active answer:good storage', **(dict(key=None, value=None, storage=None, **(dict(mid=None) if s._tag == 'open' else {})) if s.action == 'get' else dict(left=None, right=None, mid=None, answer=None))),
      outro='Each get halved the records instead of walking through them. set stayed a single append because times arrive in order.')

# ---------------------------------------------------------------- 23 Merge k Sorted Lists
def rows23(s): return [chain(h) for h in s._init.lists]
def still(s):
    """The input lists as they were given (for drawing where each node came from)."""
    return State({}, _nodes=s._init._nodes, _init=s._init)
def mark_ends23(panel):
    """Highlight actual terminal nodes without adding placeholder entries."""
    for row in panel['rows']:
        tail = row[-1]
        if tail['l'].get('next') is None:
            tail['l'].pop('next', None)
            panel.setdefault('mark', {})[tail['id']] = 'done'
    return panel
def input23(s, taken, ptr, label='The sorted lists (green = already taken)'):
    panel = linked(label, still(s), rows=rows23(s), ptr=ptr, mark={n: 'done' for n in taken})
    return mark_ends23(panel) if s._phase == 'end' else panel
def view(s):
    values = s.values or []
    built = chain(s.dummy.next) if s.dummy is not None else []
    seen = [n for r in rows23(s) for n in r]
    taken = seen[:len(values)] if s.tail is None else seen
    merged = linked('New list', s, rows=[built], ptr=[('tail', s.tail, 'good')] if s.tail is not None and s._phase != 'end' else [])
    return [input23(s, taken if s._phase != 'end' else [], [('now', taken[-1], 'active')] if s.tail is None and taken and s._phase == 'step' and s._prev is not None and len(s._prev.values or []) < len(values) else [], 'The sorted lists (green = value collected)'),
            chips('Collected values', values, mark={len(values) - 1: 'info'} if values and s.dummy is None and s._phase == 'step' else {}),
            mark_ends23(merged) if s._phase == 'end' else merged]
def list23(s): return next(i for i, r in enumerate(rows23(s)) if s.current in r)
def pour23(s):
    k, v = list23(s), s.current.val
    first = s.current is rows23(s)[k][0] or s.current == rows23(s)[k][0]
    if len(s.values) == 1: return 'Pour every value into one array, taking no advantage of each list already being in order.'
    if len(s.values) == len([n for r in rows23(s) for n in r]): return f'{v} finishes the array. All {len(s.values)} values will have to be sorted together.'
    if first: return f'List {k + 1} starts over at {v}, smaller than the {s.values[-2]} just collected, so the array falls out of order.' if v < s.values[-2] else f'List {k + 1} starts at {v}, added after {s.values[-2]}.'
    return f'{v} comes next in list {k + 1}, so it goes to the end of the array.'
def grow23(s):
    k = len(chain(s.dummy.next))
    if k == 1: return f'The new list begins with a brand new node, although the input already has a node holding {s.value}.'
    if k == len(s.values): return f'{s.value} is the last value, giving {k} new nodes in sorted order.'
    return f'{s.value} is next in the sorted array, so it gets new node number {k}.'
scene(23, 'brute', view=view, start='for head',
      plan=['Collect every value from every list', 'Sort all the values', 'Build a new list from them'],
      intro='Each list is already sorted. The direct way ignores that: pour all values into one array, sort it, and build a fresh list.',
      steps=[step('values.append', plan=0, tone='info', title=lambda s: f'Collect {s.current.val} from list {list23(s) + 1}', say=pour23),
             advance(),
             step('values.sort', plan=1, tone='move', where=tag('sorted'), title='Sort all the values',
                  say='Sorting puts them in order from scratch, although each list arrived already sorted.'),
             step('tail=tail.next', plan=2, tone='good', title=lambda s: f'Append {s.value} to the new list', say=grow23)],
      facts=lambda s: cards(s, 'current:active values value tail:good', **(dict(current=None) if s.dummy is not None or s._tag == 'sorted' else {})),
      outro='The last node has no successor. Sorting redid ordering work the input already had, and the result needed fresh nodes.')

def view(s):
    heap_ = s.heap or []
    built = chain(s.dummy.next) if s.dummy is not None else []
    taken = {n.id for n in built}
    nodes = [n for r in rows23(s) for n in r]
    fronts = [('front', x[2], 'info') for x in heap_] if s._phase == 'step' else []
    if s._tag == 'pop': fronts.append(('taken', s.node, 'active'))
    merged = linked('Merged list', State({}, _nodes=s._nodes, _prev=s._prev, _init=s._init) if built else s, rows=[built], ptr=[('tail', s.tail, 'good')] if s.tail is not None else [], mark={s.node: 'good'} if s._tag == 'link' else {})
    return [input23(s, [n for n in nodes if n.id in taken] if s._phase != 'end' else nodes, fronts),
            chips('Heap: front values, smallest first', sorted(x[0] for x in heap_), mark={0: 'active'} if heap_ else {}, side=True),
            mark_ends23(merged) if s._phase == 'end' else merged]
def enter23(s):
    k = len(s.heap)
    if k == 1: return 'Only the front of each list can be the smallest of that list, so only fronts enter the heap.'
    if k < len(s._init.lists): return f'This list also starts with {s.head.val}. Equal values are fine: the one that entered first comes out first.'
    return f'All {k} fronts are in. Everything behind them must wait its turn.'
def pop23(s):
    v, others = s.node.val, sorted(x[0] for x in s.heap)
    after = f' {s.next_node.val} comes next in its list, so remember that node.' if s.next_node is not None else ' Nothing follows it, so its list is used up.'
    if not others: return f'{v} is the only front left.' + after
    if others[0] == v: return f'Two fronts hold {v}. The one that entered first comes out.' + after
    return f'{v} is smaller than the other fronts: {", ".join(map(str, others))}.' + after if len(others) > 1 else f'{v} is not larger than the other front, {others[0]}.' + after
def link23(s):
    k = len(chain(s.dummy.next))
    if k == 1: return 'The node itself is moved, not copied. Its old arrow is cleared, so it ends the merged list for now.'
    return f'The merged list has {k} nodes now, and tail stands on {s.node.val}. The old arrow of the node is cleared.'
scene(23, 'fast', view=view, start='for head',
      plan=['Put the first node of each list in a heap', 'Take the smallest and append it', 'Put that node\'s successor in the heap'],
      intro='The smallest remaining value must be at the front of one of the lists. So only the front nodes need comparing, and a heap finds the smallest of them quickly.',
      steps=[step('heapq.heappush(heap,(head.val', plan=0, tone='info', title=lambda s: f'Front of list {len(s.heap)} enters: {s.head.val}', say=enter23),
             step('next_node=node.next', plan=1, tone='info', where=tag('pop'), title=lambda s: f'Take {s.node.val} out of the heap', say=pop23),
             step('tail.next=None', plan=1, tone='good', where=tag('link'), title=lambda s: f'Append {s.node.val} to the merged list', say=link23),
             step('heapq.heappush(heap,(next_node.val', plan=2, tone='move', where=tag('push'), title=lambda s: f'Put {s.next_node.val} in the heap', say=lambda s: f'{s.next_node.val} is the new front of the list that {s.node.val} came from. {len(s.heap)} fronts are waiting.')],
      facts=lambda s: cards(s, 'heap serial node:active next_node tail:good', **(dict(node=None, next_node=None) if s._tag is None else {})),
      outro='The last node has no successor. Each existing node passed once through a heap that held at most one node per source list.')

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
    elif s._sub == 'terminate': ptr = [('tail', nodes[-1], 'active')]
    elif s.index is not None: ptr = [('rewired', s.nodes[s.index], 'active')]
    g = s.start if s._phase == 'step' and s.index is None else None
    if g is not None: mark = {i: 'active' for i in range(g, g + s.k)}
    return [linked('List, one group per row', s, rows=groups25(s), ptr=ptr),
            array('Saved nodes, in the order they should end up', [n.val for n in nodes], index=False, mark=mark)]
moved25 = lambda s: s.nodes[s.index].next != orig_next(s, s.nodes[s.index])
def save25(s):
    j, c = len(s.nodes), fmt(s.current)
    if j == 1: return 'The array holds the nodes themselves, not new copies. The list is not changed yet.'
    if s.current.next is None: return f'All {j} nodes are in the array, so any of them can be reached by position.'
    if j % s.k == 0: return f'{c} completes {j // s.k} full group{"s" if j > s.k else ""} of {s.k} in the array.'
    return f'{c} goes to position {j - 1}. The walk continues to {fmt(s.current.next)}.'
def wire25(s):
    i, k, n = s.index, s.k, s.nodes
    a, b = fmt(n[i]), fmt(n[i + 1])
    if not moved25(s): return f'These nodes are in the short leftover group. Reuse the original {a} → {b} link so they stay in order.'
    group = ', '.join(fmt(x) for x in n[i - i % k:i - i % k + k])
    if i == 0: return 'Inside a reversed group the arrow now runs backwards through the old list. An arrow that was already right would stay unchanged.'
    if i % k == k - 2: return f'{a} → {b} completes this group, which now reads {group}.'
    if i % k < k - 1: return f'On to the second group: {a} now leads to {b}.'
    if len(n) - i - 1 >= k: return f'{a} was first in its group and is now last. It must join the next group at its new head, {b}.'
    return f'{a} ends the last full group and joins the leftover nodes at {b}. Their own arrow is already right.'
scene(25, 'brute', view=view, start='while current',
      plan=['Save every node in an array', 'Reverse each full group in the array', 'Rewire the arrows in array order'],
      intro=lambda s: f'Every full group of {s.k} nodes must be reversed, and a shorter tail stays as it is. Reversing is easy in an array, so copy the node references there.',
      steps=[step('nodes.append', plan=0, tone='info', title=lambda s: f'Save node {fmt(s.current)}', say=save25),
             advance(),
             step('nodes[start:start+k]=', plan=1, tone='move', title=lambda s: f'Reverse the group at positions {s.start} to {s.start + s.k - 1}',
                  say=lambda s: 'Only the array order changes. The arrows of the list are still the old ones.' if s.start == 0 else f'This is the last full group. The {len(s.nodes) % s.k} nodes after it cannot fill a group of {s.k}, so they stay.'),
             step('nodes[index].next=', plan=2, tone=lambda s: 'good' if moved25(s) else 'info',
                  title=lambda s: f'Point {fmt(s.nodes[s.index])} to {fmt(s.nodes[s.index + 1])}' if moved25(s) else f'{fmt(s.nodes[s.index])} already points to {fmt(s.nodes[s.index + 1])}', say=wire25),
             step('nodes[-1].next=None', plan=2, tone='info', expand=lambda s: ['terminate'],
                  title=lambda s: f'End the list at {fmt(s.nodes[-1])}', calc=lambda s: f'{fmt(s.nodes[-1])} → None',
                  say='The last saved node is the tail. Its next reference is set to None, as it was before the reversal.')],
      facts=lambda s: cards(s, 'k:alt current:active nodes start index', **(dict(current=None) if s.index is not None or s.start is not None else {})),
      outro='The list now follows the saved array order, from the new head to the unchanged tail. This method stores one extra reference per node.')

def view(s):
    if s._phase == 'end': return [linked('List, one group per row', s, rows=groups25(s), ptr=[('new head', s._ret, 'good')])]
    t, before = s._tag, ('before', s.group_prev, 'good')
    if s.group_prev is None or s.group_prev == s.dummy: before = ('before', None, 'good') if s.group_prev is None else before
    ptr = {'found': [before, ('kth', s.kth_node, 'alt')], 'join': [before, ('kth', s.kth_node, 'alt')],
           'save': [('curr', s.current, 'active'), ('next', s.next_node, 'info')], 'flip': [('curr', s.current, 'active'), ('next', s.next_node, 'info')],
           'prev': [('prev', s.previous, 'good'), ('next', s.next_node, 'info')], 'curr': [('prev', s.previous, 'good'), ('curr', s.current, 'active')],
           'enter': [('prev', s.previous, 'good'), ('curr', s.current, 'active')]}.get(t, [before] if s.group_prev is not None else [])
    return [linked('List, one group per row', s, rows=groups25(s), ptr=ptr, mark={s.current: 'active'} if t == 'flip' else {})]
first25 = lambda s: s.group_prev not in chain(s._init.head)
def found25(s):
    follows = 'Nothing follows this group.' if s.group_next is None else f'Remember {fmt(s.group_next)}, the node that follows it.'
    if first25(s): return f'The dummy stands before this group. {s.k} nodes follow it, enough to reverse. {follows}'
    return f'The same check, counting from node {fmt(s.group_prev)}: there is a second full group. {follows}'
def flip25(s):
    c, p = fmt(s.current), fmt(s.previous)
    if s.previous == s.group_next:
        if first25(s): return 'The first node of the group will end up last, so it points straight to what follows the group.'
        return f'Again the group\'s first node becomes its tail, so {c} points past the group to {p}.'
    return f'{c} now sits in front of {p}. ' + ('Every arrow in this group is turned.' if s.next_node == s.group_next else f'{fmt(s.next_node)} is still held, so the walk can go on.')
def join25(s):
    if first25(s): return f'The dummy now points to {fmt(s.kth_node)}, the new first node of the list.'
    return f'Node {fmt(s.group_prev)} pointed to {fmt(s.old_start)}, which is now last. It points to {fmt(s.kth_node)} instead, so both groups are joined.'
scene(25, 'fast', view=view, start='while True',
      plan=['Look k nodes ahead for a full group', 'Flip the arrows inside the group', 'Reconnect the front of the group'],
      intro=lambda s: f'Reverse one group of {s.k} at a time, in place. A dummy node in front means even the first group has a node before it.',
      steps=[step('group_next=kth_node.next', plan=0, tone='info', where=tag('found'), title=lambda s: f'Full group found: it ends at {fmt(s.kth_node)}', say=found25),
             step('current=group_prev.next', plan=1, tone='move', where=tag('enter'), title=lambda s: f'Start at {fmt(s.current)}, with previous on {fmt(s.previous)}', say=lambda s: f'{fmt(s.current)} will become the last node of its group, so the first arrow must lead to {fmt(s.previous)}, right after the group.'),
             step('next_node=current.next', plan=1, tone='info', where=tag('save'), title=lambda s: f'Save what comes after {fmt(s.current)}', say=lambda s: f'Hold on to {fmt(s.next_node)} before the arrow of {fmt(s.current)} changes.'),
             step('current.next=previous', plan=1, tone='good', where=tag('flip'), title=lambda s: f'Point {fmt(s.current)} to {fmt(s.previous)}' if s.previous == s.group_next else f'Point {fmt(s.current)} back to {fmt(s.previous)}', say=flip25),
             step('previous=current', plan=1, tone='move', where=tag('prev'), title=lambda s: f'previous moves to {fmt(s.previous)}', say=lambda s: f'The next node to flip will point at {fmt(s.previous)}.' if s.next_node != s.group_next else f'{fmt(s.previous)} is the new front of this group.'),
             step('current=next_node', plan=1, tone='move', where=tag('curr'), title=lambda s: f'current moves to {fmt(s.current)}', say=lambda s: f'{fmt(s.current)} is after the group, so every arrow in the group is done.' if s.current == s.group_next else f'{fmt(s.current)} is still in the group, so its arrow is next.'),
             step('group_prev.next=kth_node', plan=2, tone='good', where=tag('join'), title=lambda s: f'Connect the front to {fmt(s.kth_node)}', say=join25),
             step('group_prev=old_start', plan=2, tone='move', where=tag('ahead'), title=lambda s: f'"before" moves to {fmt(s.group_prev)}', say=lambda s: f'{fmt(s.group_prev)} is now the last node of the finished group. The next group is counted from here.'),
             step('if not kth_node', plan=0, tone='bad', where=lambda s: s._branch, title='Not enough nodes for another group',
                  say=lambda s: f'Only {" and ".join(fmt(n) for n in chain(s.group_prev.next))} follow node {fmt(s.group_prev)}, fewer than {s.k}. Their links stay unchanged, including the tail’s next reference to None.')],
      routine={'for index in range(k)': 'counting k nodes ahead to find the end of one group; the step names that end node'},
      facts=lambda s: cards(s, *{'found': ('k:alt group_prev kth_node group_next',), 'join': ('group_prev old_start kth_node',), 'ahead': ('group_prev old_start',)}.get(s._tag, ('group_next previous:good current:active next_node',) if s._tag in ('save', 'flip', 'prev', 'curr') else ('group_next previous:good current:active',) if s._tag == 'enter' else ('k:alt group_prev kth_node',))),
      outro='Each node was visited a constant number of times, using only a few pointers and no extra storage.')

# ---------------------------------------------------------------- 295 Find Median from Data Stream
example(295, {'operations': [['addNum', 5], ['addNum', 2], ['findMedian'], ['addNum', 8], ['findMedian'], ['addNum', 3], ['findMedian']]},
        [None, None, 3.5, None, 5, None, 4])
ops295 = lambda s: [f'add {o[1]}' if o[0] == 'addNum' else 'median?' for o in s.operations or []]
def mid295(r):
    m = len(r) // 2
    return r[m] if len(r) % 2 else (r[m - 1] + r[m]) / 2
def calls295(s): return ops('Calls, one at a time', ops295(s), current=call_at(s), results=s.results or [])
def view(s):
    q = s._phase == 'step' and s.operation and s.operation[0] == 'findMedian' and s.ranked is not None
    r = s.ranked if q else []
    read = s._sub == 'median'
    m = len(r) // 2
    mids = ([m] if len(r) % 2 else [m - 1, m]) if r else []
    return [calls295(s), array('Numbers in arrival order', s.values or [], index=False),
            array('Sorted copy made for this question', r, index=False, mark={i: 'good' for i in mids} if read else {})]
med_say = lambda a: 'An odd count has one middle value, and that is the median.' if a % 2 else 'An even count has two middle values, and the median is their average.'
def add295(s):
    n = len(s.values); v = s.operation[1]
    if n == 1: return 'Just store it. Order does not matter until a median is asked for.'
    if n == 2: return f'{v} goes at the end, even though in sorted order it belongs before {s.values[0]}.'
    if n == 3: return f'{v} is stored, and the sorted copy made earlier is thrown away.'
    return f'{v} also goes at the end, so the collection is still in arrival order only.'
def even295(s):
    r = s.ranked; m = len(r) // 2
    if len(r) % 2: return 'An odd count has one middle value, and that is the median.'
    return f'With {len(r)} numbers there is no single middle, so average the two middle ones, {r[m - 1]} and {r[m]}.'
scene(295, 'brute', view=view, start='for operation',
      plan=['add: keep the number', 'median: sort everything again', 'Read the middle'],
      intro='The median is the middle value once the numbers are in order, and new numbers keep arriving. The direct way sorts all of them each time it is asked.',
      steps=[step('values.append', plan=0, tone='move', title=lambda s: f'Add {s.operation[1]}', say=add295),
             step('ranked=sorted', plan=1, tone='info', title=lambda s: f'Sort all {len(s.values)} numbers',
                  say=lambda s: f'This sorts from scratch, repeating the work already done on the earlier {len(s.values) - 1} numbers.' if any(r is not None for r in s.results) else 'The numbers arrived in any order, so all of them are sorted before the middle can be read.'),
             step('results.append(ranked[mid]', plan=2, tone='good', where=tag('answer'), expand=lambda s: ['median'], title=lambda s: f'Median is {fmt(mid295(s.ranked))}', say=even295)],
      facts=lambda s: cards(s, 'values ranked mid', **({} if s.operation and s.operation[0] == 'findMedian' else dict(ranked=None, mid=None)), **(dict(mid=None) if s._tag != 'answer' and s.operation and s.operation[0] == 'findMedian' else {})),
      outro='Each question sorted the whole collection, although only the middle one or two values were needed.')

def view(s):
    low = [-v for v in s.lower or []]; up = s.upper or []
    ask = s._phase == 'step' and s.operation and s.operation[0] == 'findMedian'
    return [calls295(s),
            heap('Smaller half (largest on top)', low, mark={0: 'good' if ask else 'info'} if low else {}),
            heap('Larger half (smallest on top)', up, mark={0: 'good' if ask and len(low) == len(up) else 'alt'} if up else {})]
def cur295(s): return len(s.results or [])
def lower295(s):
    n, top = s.number, -s.lower[0]
    if not s.upper and len(s.lower) == 1: return 'Every new number enters the smaller half first. Then the largest there is passed up, which keeps the halves in order.'
    if top == n: return f'{n} is now the largest in the smaller half, so it is the one about to cross.'
    return f'{n} joins, yet {top} is still the largest here, so {top} is the one that will cross.'
moved295 = lambda s: -s._prev.lower[0]
def across295(s):
    keep = sorted(-v for v in s.lower)
    if not keep: return f'{moved295(s)} crosses over, which leaves the smaller half empty for a moment.'
    return f'{moved295(s)} moves up. The smaller half keeps {" and ".join(map(str, keep))}, and nothing there exceeds anything above.'
def back295(s):
    v = s._prev.upper[0]
    if len(s.lower) == 1: return f'The larger half now holds more, so its smallest, {v}, returns. The smaller half is one bigger again.'
    return f'Too many above again: {v} drops back, leaving the smaller half with exactly one extra.'
def pair295(s): return f'Both halves hold {len(s.lower)}, so the two middle values are the two tops, {fmt(-s.lower[0])} and {fmt(s.upper[0])}.'
scene(295, 'fast', view=view, start='for operation',
      plan=['Put the number in the smaller half', 'Pass that half\'s largest to the larger half', 'Give one back if the larger half is bigger', 'Read the median from the tops'],
      intro='Only the middle matters. Split the numbers into a smaller half and a larger half, each a heap, so the values next to the middle sit on top.',
      steps=[step('heapq.heappush(lower,-number)', plan=0, tone='info', title=lambda s: f'Put {s.number} in the smaller half', say=lower295),
             step('heapq.heappush(upper,-heapq.heappop(lower))', plan=1, tone='move', title=lambda s: f'Pass {moved295(s)} to the larger half', say=across295),
             step('heapq.heappush(lower,-heapq.heappop(upper))', plan=2, tone='move', title=lambda s: f'Larger half is too big: {s._prev.upper[0]} goes back', say=back295),
             step('results.append(-lower[0])', plan=3, tone='good', where=tag('answer'), title=lambda s: f'Median is {fmt(-s.lower[0])}',
                  say=lambda s: f'The smaller half holds one extra value, so its top, {fmt(-s.lower[0])}, is exactly the middle.'),
             step('results.append((-lower[0]', plan=3, tone='good', where=tag('answer'), title=lambda s: f'Median is {fmt((-s.lower[0] + s.upper[0]) / 2)}',
                  calc=lambda s: f'({fmt(-s.lower[0])} + {fmt(s.upper[0])}) / 2', say=pair295)],
      facts=lambda s: cards(s, 'number lower upper', **(dict(number=None) if s._tag == 'answer' else {})),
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
def merge4(s):
    k = len(s.merged); total = len(s.nums1) + len(s.nums2)
    said = {1: 'Both lists are sorted, so the smallest value left is always at one of the two fronts. Take the smaller.',
            2: f'{s.nums1[s.left]} waits at the front of the first list, because {s.merged[-1]} from the second is smaller.',
            3: 'Now the waiting 3 is the smaller front, so the first list gives it up.',
            4: '5 beats 8, so the second list supplies the next value.',
            5: '7 also beats the waiting 8: two in a row from the second list.',
            6: f'8 is number {k} of {total}: the first of the two middle values. A plain merge carries on regardless.',
            7: f'10 is number {k}, so both middle values are now known. The merge still runs to the end.',
            8: '12 is below 14, although neither can change the median any more.',
            9: 'The fronts are now 14 and 15, and 14 goes first.',
            10: '15 slips in ahead of 17, the last value of the first list.',
            11: '17 empties the first list, so only one front remains.'}
    return said[k]
def fronts4(s):
    if s.left == len(s.nums1) or s.right == len(s.nums2): return 'With only one front left, there is nothing more to compare.'
    return f'The two fronts are now {s.nums1[s.left]} and {s.nums2[s.right]}.'
scene(4, 'brute', view=view, start='while left<len',
      plan=['Compare the two front values', 'Move the smaller into the merged list', 'Read the middle of the merged list'],
      intro='The median is the middle of all values taken together. The direct way merges the two sorted lists fully, then reads the middle.',
      steps=[step('merged.append(nums1', plan=1, tone='move', title=lambda s: f'Take {s.merged[-1]} from the first list',
                  calc=lambda s: f'{s.nums1[s.left]} ≤ {s.nums2[s.right]}', say=merge4),
             step('merged.append(nums2', plan=1, tone='move', title=lambda s: f'Take {s.merged[-1]} from the second list',
                  calc=lambda s: f'{s.nums2[s.right]} < {s.nums1[s.left]}', say=merge4),
             step('left+=1', plan=0, tone='move', title=lambda s: 'The first list is used up' if s.left == len(s.nums1) else f'A moves to {s.nums1[s.left]}', say=lambda s: fronts4(s)),
             step('right+=1', plan=0, tone='move', title=lambda s: 'The second list is used up' if s.right == len(s.nums2) else f'B moves to {s.nums2[s.right]}', say=lambda s: fronts4(s)),
             step('merged.extend(nums2', plan=1, tone='move', title='One list is used up: copy the rest',
                  say=lambda s: f'{s.nums2[-1]} is all that remains of the second list, so it is copied straight over.'),
             step('mid=len(merged)', plan=2, tone='good', title='Look at the middle of the merged list',
                  say=lambda s: f'There are {len(s.merged)} values, so the median is the average of the two middle ones.')],
      facts=lambda s: cards(s, 'left right merged mid', **(dict(left=None, right=None) if s.mid is not None else {})),
      outro=lambda s: f'The median is {fmt(s._result)}. Every value was merged, yet only the middle two mattered.')

def view(s):
    a, b = s._args['nums1'], s._args['nums2']
    c1, c2 = s.cut1, s.cut2
    done = s._phase == 'end'
    known = s.right2 is not None and s._phase != 'start'
    def row(label, v, cut, tok):
        if cut is None: return array(label, v, index=False)
        mark = {k: 'info' if k < cut else 'alt' for k in range(len(v))}
        if cut > 0 and known: mark[cut - 1] = tok[0]
        if cut < len(v) and known: mark[cut] = tok[1]
        return array(label, v, index=False, mark=mark, heads=['left' if k < cut else 'right' for k in range(len(v))],
                     ptr=[('cut', cut, 'active')], ends=True)
    bad1 = known and s.left1 > s.right2; bad2 = known and s.left2 > s.right1
    proven = s._sub == 'ok' or done
    t1 = ('info', 'alt') if proven else ('bad' if bad1 else 'info', 'bad' if bad2 else 'alt')
    t2 = ('info', 'alt') if proven else ('bad' if bad2 else 'info', 'bad' if bad1 else 'alt')
    m = len(a)
    return [row('Shorter list A (blue left, purple right)', a, c1, t1),
            row('Longer list B (blue left, purple right)', b, c2, t2),
            numline('How many values A can give the left side', 0, m, window=(s.left if s.left is not None else 0, s.right if s.right is not None else m),
                    ptr=[('try', c1, 'good' if proven else 'active')])]
side4 = lambda s: f'{s.cut1} from A and {s.cut2} from B'
borders = lambda s: f'{fmt(s.left1)} ≤ {fmt(s.right2)}? and {fmt(s.left2)} ≤ {fmt(s.right1)}?'
def cut4(s):
    if s.left == 0 and s.right == len(s._args['nums1']) and s.left1 is not None and s.cut1 == s.right // 2: return f'The left side must hold {s.half} values, so taking {s.cut1} from A forces {s.cut2} from B. The cut is right only if no left value exceeds a right value.'
    if s.left == s.right: return f'Cutting after 2 was too few and after 4 too many, so {s.cut1} is the only choice left.'
    return f'A deeper cut in A: taking {s.cut1} there leaves only {s.cut2} to come from B.'
scene(4, 'fast', view=view, start='while left<=right',
      plan=['Cut both lists so the left side holds half', 'Check the values next to the cuts', 'Move the cut toward the violation', 'Read the median at the cut'],
      intro='No merging needed. Split all values into a left half and a right half by cutting each list once. Only the cut in the shorter list A has to be searched for.',
      steps=[step('right2=', plan=0, tone='info', title=lambda s: f'Try {side4(s)}', calc=borders, say=cut4),
             step('right=cut1-1', plan=2, where=tag('moved'), tone='bad', title=lambda s: f'{fmt(s.left1)} > {fmt(s.right2)}: A gives too many',
                  say=lambda s: f'{fmt(s.left1)} from A is on the left, but the smaller {fmt(s.right2)} from B is on the right. Take fewer from A.'),
             step('left=cut1+1', plan=2, where=tag('moved'), tone='bad', title=lambda s: f'{fmt(s.left2)} > {fmt(s.right1)}: A gives too few',
                  say=lambda s: f'{fmt(s.left2)} from B is on the left, but the smaller {fmt(s.right1)} from A is on the right. Take more from A.'),
             step('return (max', plan=3, tone='good', before=True, expand=lambda s: ['ok'], title='Both checks pass: the halves are right',
                  calc=lambda s: f'({fmt(max(s.left1, s.left2))} + {fmt(min(s.right1, s.right2))}) / 2',
                  say=lambda s: f'The largest left value is {fmt(max(s.left1, s.left2))} and the smallest right value is {fmt(min(s.right1, s.right2))}. Their average is the median.')],
      facts=lambda s: cards(s, 'left right half cut1:active cut2' if s._tag == 'moved' else 'cut1:active left1 right2 left2 right1'),
      outro=lambda s: f'The left half is {fmt(s.nums1[:s.cut1])} from A and {fmt(s.nums2[:s.cut2])} from B. Its largest value and the smallest right value give the median {fmt(s._result)}.')
