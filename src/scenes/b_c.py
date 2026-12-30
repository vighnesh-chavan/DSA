"""B. Intermediate, Group C."""
from scene import *

# Lists whose arrows can skip nodes also name 'random', which is always empty here. It draws
# nothing, but it reserves the height that the curved arrows need.
ARCS = ('next', 'random')
plural = lambda n, word: f'{n} {word}' + ('' if n == 1 else 's')
def reach(node): return {n.id for n in chain(node)}
def kept_arrow(s, seq):
    """True when the node already pointed at its neighbour before this write."""
    old = s._prev._nodes[seq[s.index].id].next
    return old is not None and old.id == seq[s.index + 1].id

# ---------------------------------------------------------------- 232 Implement Queue using Stacks
example(232, {'operations': [['push', 1], ['push', 2], ['peek'], ['push', 3], ['pop'], ['pop'], ['pop'], ['empty']]},
        [None, None, 1, None, 1, 2, 3, True])
def calls(s):
    items = [f'{o[0]} {o[1]}' if len(o) > 1 else o[0] for o in s._args['operations']]
    return ops('Calls, one at a time', items, current=len(s.results or []) if s._phase == 'step' else None, results=s.results or [])

def view(s):
    st_ = s.stack or []; op = s.operation or []
    mark = {}
    if s._phase == 'step' and st_ and op:
        if op[0] in ('pop', 'peek'): mark = {len(st_) - 1: 'good'}
        elif op[0] == 'push' and op[1] in st_: mark = {st_.index(op[1]): 'active'}
    return [calls(s), stack('The queue, kept in one stack (oldest must be on top)', st_, mark=mark, side=False),
            stack('Spare stack, used only while pushing', s.temporary or [], side=False)]
scene(232, 'brute', view=view, start='for operation',
      plan=['Push: pour every value into a spare stack', 'Put the new value at the bottom', 'Pour the old values back on top', 'Pop or peek: just use the top'],
      intro='A stack gives back the newest value first, but a queue must give back the oldest. One idea: rearrange on every push, so the oldest value always sits on top.',
      steps=[step('temporary.append(stack.pop())', plan=0, tone='move', title=lambda s: f'push {s.operation[1]}: set {s.temporary[-1]} aside',
                  say=lambda s: f'{s.temporary[-1]} moves to the spare stack to clear the way. ' + (f'{plural(len(s.stack), "value")} still below it must move too.' if s.stack else f'The stack is now empty, so {s.operation[1]} can go to the bottom.')),
             step('stack.append(operation[1])', plan=1, tone='move',
                  title=lambda s: f'push {s.operation[1]}: it goes to the bottom',
                  say=lambda s: f'The stack was empty, so {s.operation[1]} is both the oldest and the top. Nothing had to move.' if not s.temporary else
                      f'{plural(len(s.temporary), "older value")} stepped aside into the spare stack, so {s.operation[1]} can sit underneath.'),
             step('stack.append(temporary.pop())', plan=2, tone='move', title=lambda s: f'Pour {s.stack[-1]} back on top',
                  say=lambda s: f'{s.stack[-1]} lands above {s.stack[-2]}. ' + ('The oldest value is on top again, ready to leave first.' if not s.temporary else f'{plural(len(s.temporary), "older value")} still to pour back.')),
             step('results.append(stack[-1])', before=True, plan=3, tone='good', title=lambda s: f'peek → {s.stack[-1]}',
                  say=lambda s: f'The oldest value {s.stack[-1]} is on top, so reading it takes one step. It stays in the stack.'),
             step('results.append(stack.pop())', before=True, plan=3, tone='good', title=lambda s: f'pop → {s.stack[-1]}',
                  say=lambda s: f'Take {s.stack[-1]} from the top. ' + (f'{s.stack[-2]}, the next oldest, is uncovered.' if len(s.stack) > 1 else 'That was the last value.')),
             step('results.append(not stack)', before=True, plan=3, tone='info', title=lambda s: 'empty → True' if not s.stack else 'empty → False',
                  say='Nothing is left in the stack, so the queue is empty.')],
      outro='Every pop was instant, but every push moved all stored values twice. With many values in the queue, pushing becomes expensive.')

def view(s):
    inc, out = s.incoming or [], s.outgoing or []; op = (s.operation or [''])[0]
    answering = s._sub == 'answer' and out
    in_mark = {len(inc) - 1: 'active'} if inc and s._phase == 'step' and op == 'push' else {}
    out_mark = {len(out) - 1: 'good' if answering else 'active'} if out and s._phase == 'step' and (answering or op in ('pop', 'peek')) else {}
    return [calls(s), stack('Incoming stack: receives every push', inc, mark=in_mark, side=False),
            stack('Outgoing stack: serves pop and peek', out, mark=out_mark, side=False)]
scene(232, 'fast', view=view, start='for operation',
      plan=['Push onto the incoming stack', 'Outgoing empty? Move everything across', 'Pop or peek from the outgoing top'],
      intro='Pouring one stack into another reverses the order. So keep two stacks, and only reverse a value once, at the moment the oldest one is actually needed.',
      steps=[step('results.append(None)', before=True, plan=0, tone='move', title=lambda s: f'push {s.operation[1]}: drop it on incoming',
                  say=lambda s: f'One step, and nothing else moves. Older values wait in outgoing, and they will leave before {s.operation[1]}.' if s.outgoing else
                      f'One step, and nothing is rearranged. {s.operation[1]} now sits on top of incoming.' if len(s.incoming) == 1 else
                      f'{s.operation[1]} lands above {s.incoming[-2]}. The order is backwards for a queue, but nobody has asked for a value yet.'),
             step('outgoing.append(incoming.pop())', plan=1, tone='move', title=lambda s: f'Move {s.outgoing[-1]} across to outgoing',
                  say=lambda s: (f'Outgoing is empty and incoming holds the oldest value at its bottom. Start by moving the newest, {s.outgoing[-1]}.' if s.incoming else f'{s.outgoing[-1]} is the only value waiting, so one move brings it to the outgoing top.') if len(s.outgoing) == 1 else
                      f'{s.outgoing[-1]} arrives on top. The reversal is complete: the oldest value is now first out.' if not s.incoming else f'{s.outgoing[-1]} lands above the newer values, which is the order a queue needs.'),
             step('results.append(outgoing.pop()', before=True, expand=lambda s: ['answer'], plan=2, tone='good', title=lambda s: f'{s.operation[0]} → {s.outgoing[-1]}',
                  say=lambda s: f'The top of outgoing is the oldest value. peek only reads {s.outgoing[-1]}, so it stays.' if s.operation[0] == 'peek' else
                      f'{s.outgoing[-1]} leaves from the top of outgoing. ' + (f'{s.outgoing[-2]} is already waiting underneath, so no move is needed.' if len(s.outgoing) > 1 else 'That empties outgoing.')),
             step('results.append(not incoming', before=True, plan=2, tone='info', title=lambda s: 'empty → True' if not s.incoming and not s.outgoing else 'empty → False',
                  say='The queue is empty only when both stacks are empty. Here neither holds anything.')],
      outro='Each value was pushed, moved across once and popped once. Spread over all calls, every operation costs a constant amount.')

# ---------------------------------------------------------------- 83 Remove Duplicates from Sorted List
example(83, {'head': [1, 1, 1, 2, 3, 3, 4]}, [1, 2, 3, 4])
def view(s):
    row = chain(s._init.head)
    kept = s.unique or []
    if s._phase == 'end':
        left = reach(s._ret)
        return [linked('Sorted list', s, rows=[row], fields=ARCS, ptr=[('head', s._ret, 'good')], mark={n: 'good' if n.id in left else 'dim' for n in row})]
    cur = s.current
    seen = row[:row.index(cur) + 1] if cur is not None else row
    mark = {n: 'good' if n in kept else 'bad' for n in seen}
    if s._phase == 'start': mark = {}
    if s.index is not None: mark = {n: 'good' if n in kept else 'dim' for n in row}
    ptr = [('current', cur, 'active')] if cur is not None else []
    if s.index is not None: ptr = [('rewired', kept[s.index], 'active')]
    return [linked('Sorted list', s, rows=[row], fields=ARCS, ptr=ptr, mark=mark)]
def keep_say83(s):
    if len(s.unique) == 1: return f'The first node is always kept: {fmt(s.current)} has not appeared before.'
    return f'{fmt(s.current)} differs from {fmt(s.unique[-2])}, the value saved before it. The list is sorted, so it is new.'
scene(83, 'brute', view=view, start='while current',
      plan=['Walk the list', 'Save one node for each new value', 'Link the saved nodes together'],
      intro='The list is sorted, so equal values sit next to each other. The direct way: note down one node for each different value, then chain those nodes together.',
      steps=[step('unique.append(current)', plan=1, tone='good', title=lambda s: f'Keep this {fmt(s.current)}', say=keep_say83),
             step('if not unique or', plan=0, tone='bad', where=lambda s: s._branch is False,
                  title=lambda s: f'Another {fmt(s.current)}: ignore it', calc=lambda s: f'{fmt(s.current)} = {fmt(s.unique[-1])}',
                  say=lambda s: f'A {fmt(s.current)} is already saved, so this node will be left out.' if s.current.next is not None and s.current.next.val == s.current.val else
                      f'This is one more {fmt(s.current)}. It is not saved, so nothing will point to it.'),
             step('unique[index].next=', plan=2, tone=lambda s: 'info' if kept_arrow(s, s.unique) else 'move',
                  title=lambda s: f'{fmt(s.unique[s.index])} ' + ('already points to ' if kept_arrow(s, s.unique) else 'now links to ') + fmt(s.unique[s.index + 1]),
                  say=lambda s: f'No unsaved copy sat between {fmt(s.unique[s.index])} and {fmt(s.unique[s.index + 1])}, so this write changes nothing.' if kept_arrow(s, s.unique) else
                      f'The arrow jumps over the unsaved copies of {fmt(s.unique[s.index])}, which drops them from the list.'),
             step('unique[-1].next=None', plan=2, tone='move', where=lambda s: s._init._nodes[s.unique[-1].id].next is not None,
                  title=lambda s: f'End the list at {fmt(s.unique[-1])}', say=lambda s: f'The last saved node still pointed at a repeated {fmt(s.unique[-1])}. Clear that arrow.')],
      facts=lambda s: [('saved', [n.val for n in s.unique or []], 'good')],
      outro='Correct, but it stored a reference for every different value. Neighbouring copies can instead be removed on the spot.')

def view(s):
    row = chain(s._init.head)
    live = reach(s._nodes[row[0].id])
    mark = {n: 'dim' for n in row if n.id not in live}
    if s._phase == 'end': return [linked('Sorted list', s, rows=[row], fields=ARCS, ptr=[('head', s._ret, 'good')], mark=mark)]
    cur = s.current; nxt = s._nodes[cur.id].next if cur is not None else None
    return [linked('Sorted list', s, rows=[row], fields=ARCS, ptr=[('current', cur, 'active'), ('next', nxt, 'info')] if nxt is not None else [('current', cur, 'active')], mark=mark)]
def skip_say83(s):
    after = s.current.next
    if after is None: return 'The repeated node was the last one, so current now ends the list.'
    if after.val == s.current.val: return f'current stays where it is, because the new neighbour is yet another {fmt(s.current)}.'
    return f'current stays put. Its new neighbour is {fmt(after)}, which will be compared next.'
scene(83, 'fast', view=view, start='while current',
      plan=['Compare the current node with the next', 'Same value? Skip the next node', 'Different? Move current forward'],
      intro='Because equal values are neighbours, one pointer is enough. Look only at the node ahead: if it repeats the current value, unlink it at once.',
      steps=[step('current.next=current.next.next', plan=1, tone='bad', title=lambda s: f'Same value: skip the next {fmt(s.current)}',
                  calc=lambda s: f'{fmt(s.current)} = {fmt(s.current)}', say=skip_say83),
             step('current=current.next', plan=2, tone='move', title=lambda s: f'Move current to {fmt(s.current)}',
                  calc=lambda s: f'{fmt(s._prev.current)} ≠ {fmt(s.current)}',
                  say=lambda s: f'{fmt(s.current)} is different, so no more copies of {fmt(s._prev.current)} can appear later in a sorted list.')],
      outro='One pass and no extra storage. The sorted order guarantees that no duplicate was hiding further away.')

# ---------------------------------------------------------------- 876 Middle of the Linked List
example(876, {'head': [1, 2, 3, 4, 5, 6]}, [4, 5, 6])
def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': return [linked('List', s, rows=[row], ptr=[('middle', s._ret, 'good')], mark={n: 'good' for n in chain(s._ret)})]
    if s.middle is not None: ptr, mark = [('middle', s.middle, 'active')], {}
    else:
        counted = row[:s.length or 0]
        ptr, mark = [('count', s.current, 'active')], {n: 'done' for n in counted}
    return [linked('List', s, rows=[row], ptr=ptr, mark=mark)]
scene(876, 'brute', view=view, start='while current',
      plan=['Count all the nodes', 'Halve the count', 'Walk that many steps from the front'],
      intro='The middle depends on the length, and a linked list does not say how long it is. So walk it once to count, then walk again to the halfway point.',
      steps=[step('length+=1', plan=0, tone='info', title=lambda s: f'Node {fmt(s.current)}: count is {s.length}',
                  say=lambda s: 'Counting starts at the head. Only the number of nodes matters on this pass.' if s.length == 1 else
                      f'That was the last node, so the list has {s.length} nodes.' if s.current.next is None else f'More nodes follow {fmt(s.current)}, so the length is still unknown.'),
             step('middle=middle.next', plan=2, tone='move', title=lambda s: f'Step {s.index + 1}: middle is now {fmt(s.middle)}',
                  calc=lambda s: f'{s.length} ÷ 2 = {s.length // 2} steps',
                  say=lambda s: f'{s.length // 2} steps from the front lands on {fmt(s.middle)}. With an even length, this is the second of the two middle nodes.' if s.index + 1 == s.length // 2 else
                      f'This is the second walk. {plural(s.length // 2 - s.index - 1, "step")} still to go.')],
      facts=lambda s: [('length', s.length, 'info')],
      outro=lambda s: f'The middle node is {fmt(s._ret)}. It took two passes; the first one existed only to learn the length.')

def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': return [linked('List', s, rows=[row], ptr=[('middle', s._ret, 'good')], mark={n: 'good' for n in chain(s._ret)})]
    return [linked('List', s, rows=[row], ptr=[('slow', s.slow, 'good'), ('fast', s.fast, 'active')])]
def pos(s, n): return chain(s._init.head).index(n)
scene(876, 'fast', view=view, start='while fast',
      plan=['Move slow one step', 'Move fast two steps', 'When fast cannot continue, slow is the middle'],
      intro='Send two pointers from the head, one moving twice as fast. When the fast one runs out of list, the slow one has covered exactly half of it.',
      steps=[step('slow=slow.next', plan=0, tone='move', title=lambda s: f'slow takes one step to {fmt(s.slow)}',
                  say=lambda s: f'slow has now moved {plural(pos(s, s.slow), "step")}. fast is about to move twice for this one move.'),
             step('fast=fast.next.next', plan=1, tone='move', title=lambda s: 'fast jumps off the end' if s.fast is None else f'fast takes two steps to {fmt(s.fast)}',
                  say=lambda s: f'There is no room for another jump, so the walk ends with slow on {fmt(s.slow)}.' if s.fast is None else
                      f'fast is {pos(s, s.fast)} steps from the head and slow is {pos(s, s.slow)}: still exactly double.')],
      facts=lambda s: [('slow steps', pos(s, s.slow), 'good'), ('fast steps', len(chain(s._init.head)) if s.fast is None else pos(s, s.fast), 'active')] if s.slow is not None and s._phase != 'end' else [],
      outro=lambda s: f'slow stopped on {fmt(s._ret)}, the second middle node. One pass, and the length was never needed.')

# ---------------------------------------------------------------- 225 Implement Stack using Queues
example(225, {'operations': [['push', 1], ['push', 2], ['push', 3], ['top'], ['pop'], ['top'], ['empty']]},
        [None, None, None, 3, 3, 2, False])
def view(s):
    q = list(s.queue or []); spare = list(s.temporary or [])
    if spare == q: spare = []
    op = (s.operation or [''])[0]
    mark = {}
    if s._phase == 'step' and op in ('top', 'pop') and not spare and q: mark = {len(q) - 1: 'good'}
    return [calls(s), queue('Queue (leaves from the front, joins at the back)', q, mark=mark),
            queue('Spare queue, holding values moved out of the way', spare)]
def held225(s):
    op = (s.operation or [''])[0]
    out = s._phase == 'step' and op in ('top', 'pop') and not s.queue and s.value not in (s.temporary or [])
    return [('newest, taken out', s.value, 'good')] if out else []
scene(225, 'brute', view=view, start='for operation',
      plan=['Push: join the back of the queue', 'top or pop: move all but the last aside', 'Take the last one: it is the newest', 'Keep the others as the new queue'],
      intro='A queue only gives out its oldest value, but a stack must give out its newest. One idea: push normally, and dig for the newest value whenever it is asked for.',
      steps=[step('queue.append(operation[1])', plan=0, tone='move', title=lambda s: f'push {s.operation[1]}: join the back',
                  say=lambda s: f'{s.operation[1]} is stored in one step. It is at the back, the hardest place for a queue to reach.' if len(s.queue) > 1 else
                      f'With one value, {s.operation[1]} is both the oldest and the newest.'),
             step('temporary.append(queue.popleft())', plan=1, tone='move', title=lambda s: f'Move {s.temporary[-1]} out of the way',
                  say=lambda s: f'{s.temporary[-1]} is older than the value we want, so it leaves the front and waits in the spare queue. {plural(len(s.queue) - 1, "more value")} to clear.' if len(s.queue) > 1 else
                      f'{s.temporary[-1]} steps aside too. Only {s.queue[0]} remains in the queue, and it is the newest value.'),
             step('value=queue.popleft()', plan=2, tone='good', title=lambda s: f'Take out {s.value}, the newest',
                  say=lambda s: f'{s.value} was pushed last, which is exactly what {s.operation[0]} asks for.'),
             step('temporary.append(value)', plan=3, tone='move', title=lambda s: f'top only reads: put {s.value} back',
                  say=lambda s: f'{s.value} joins the back of the spare queue, so the original order is complete again.'),
             step('results.append(value)', before=True, plan=3, tone='good', title=lambda s: f'{s.operation[0]} → {s.value}',
                  say=lambda s: f'The spare queue takes over as the queue. ' + (f'{s.value} is back at the end.' if s.operation[0] == 'top' else f'{s.value} is gone for good.')),
             step('results.append(not queue)', before=True, plan=0, tone='info', title=lambda s: f'empty → {not s.queue}',
                  say=lambda s: f'The queue still holds {plural(len(s.queue), "value")}, so the stack is not empty.')],
      facts=held225,
      outro='Push cost one step, but every top and pop moved the whole queue. Asking for the top repeatedly repeats all that work.')

def view(s):
    q = list(s.queue or []); op = (s.operation or [''])[0]
    mark = {}
    if s._phase == 'step' and q:
        if op in ('pop', 'top'): mark = {0: 'good'}
        elif op == 'push' and s.operation[1] in q: mark = {q.index(s.operation[1]): 'active'}
    return [calls(s), queue('One queue: the front plays the role of the stack top', q, mark=mark)]
def rot_say225(s):
    new = s.operation[1]
    if s.queue[0] == new: return f'{new} has reached the front. The queue now reads newest to oldest, just like a stack from the top.'
    return f'{s.queue[-1]} moves from the front to the back, behind {new}. Older values still ahead of {new} must follow.'
scene(225, 'fast', view=view, start='for operation',
      plan=['Push: join the back', 'Rotate older values behind the new one', 'top or pop: use the front'],
      intro='Reorder at push time instead. After a new value joins the back, send every older value around behind it. Then the newest value is always at the front.',
      steps=[step('queue.append(operation[1])', plan=0, tone='info', title=lambda s: f'push {s.operation[1]}: join the back',
                  say=lambda s: f'{s.operation[1]} is alone, so it is already at the front.' if len(s.queue) == 1 else
                      (f'1 older value stands in front of {s.operation[1]}. It has to move behind.' if len(s.queue) == 2 else f'{len(s.queue) - 1} older values stand in front of {s.operation[1]}. Each one has to move behind it.')),
             step('queue.append(queue.popleft())', plan=1, tone='move', title=lambda s: f'Rotate {s.queue[-1]} to the back', say=rot_say225),
             step('results.append(queue.popleft())', before=True, plan=2, tone='good', title=lambda s: f'pop → {s.queue[0]}',
                  say=lambda s: f'{s.queue[0]} is the newest and already at the front, so it leaves at once. {s.queue[1]} becomes the front.'),
             step('results.append(queue[0])', before=True, plan=2, tone='good', title=lambda s: f'top → {s.queue[0]}',
                  say=lambda s: f'No digging: the front holds {s.queue[0]}, the latest value still stored. Reading it leaves the queue as it is.'),
             step('results.append(not queue)', before=True, plan=2, tone='info', title=lambda s: f'empty → {not s.queue}',
                  say=lambda s: f'{plural(len(s.queue), "value")} still stored, so the stack is not empty.')],
      outro='One queue was enough. Push now does the reordering work, and top and pop are single steps.')

# ---------------------------------------------------------------- 35 Search Insert Position
def view(s):
    nums = s.nums; i = s.index if s._phase == 'step' else None
    if s._phase == 'end': return [array('Sorted numbers', nums, ptr=[('answer', s._result, 'good')], mark={s._result: 'good'}, ends=True)]
    mark = {j: 'dim' for j in range(i or 0)}
    if i is not None: mark[i] = 'good' if s._branch else 'active'
    return [array('Sorted numbers', nums, ptr=[('now', i, 'good' if s._branch else 'active')], mark=mark, ends=True)]
scene(35, 'brute', view=view, start='for index',
      plan=['Read the numbers from the left', 'Smaller than the target? Keep going', 'First one not smaller marks the place'],
      intro=lambda s: f'Where is {s.target}, or where would it go to keep the order? The direct way: walk from the left until a number is at least {s.target}.',
      steps=[step('if number>=target', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  calc=lambda s: f'{s.number} ≥ {s.target}' if s._branch else f'{s.number} < {s.target}',
                  title=lambda s: f'{s.number} is large enough' if s._branch else f'{s.number} is too small',
                  say=lambda s: f'{s.target} is missing, and it belongs just before {s.number}, at position {s.index}.' if s._branch else
                      f'{s.target} must go to the right of position {s.index}. Only {s.number} has been ruled out.' if s.index == 0 else
                      f'{plural(s.index + 1, "number")} ruled out, one per comparison.')],
      facts=lambda s: [('target', s.target, 'alt')],
      outro=lambda s: f'The answer is position {s._result}. One comparison per number: the sorted order was barely used.')

def view(s):
    nums = s.nums; n = len(nums)
    l, r = s.left, s.right; mid = s.mid
    label = 'Shaded: places where the target could still belong'
    if s._phase == 'end': return [array(label, nums, ptr=[('answer', s._result, 'good')], mark={s._result: 'good'}, ends=True)]
    if l is None: return [array(label, nums, ends=True)]
    fresh = s._phase == 'step' and s._prev is not None and s._prev.mid != mid
    return [array(label, nums, ptr=[('left', l, 'info'), ('right', r, 'alt')] + ([('mid', mid, 'active')] if fresh else []),
                  window=(l, r, 'info'), mark={**{i: 'dim' for i in range(n) if i < l or i > r}, **({mid: 'active'} if fresh else {})}, ends=True)]
def left35(s):
    return f'Every number up to {s.nums[s.mid]} is below {s.target}, so none of them can be the spot. The search starts again after it.'
scene(35, 'fast', view=view, start='while left<right',
      plan=['Look at the middle number', 'Too small? Drop it and all to its left', 'Large enough? It becomes the right edge'],
      intro=lambda s: f'Sorted order splits the numbers into two runs: smaller than {s.target}, then not smaller. The answer is where the second run starts, so halve towards that border.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', title=lambda s: f'Check the middle: {s.nums[s.mid]}',
                  calc=lambda s: f'({s.left} + {s.right}) ÷ 2 → position {s.mid}',
                  say=lambda s: f'One look at {s.nums[s.mid]} tells which run position {s.mid} belongs to.'),
             step('left=mid+1', plan=1, tone='bad', title=lambda s: f'{s.nums[s.mid]} < {s.target}: go right',
                  say=left35),
             step('right=mid', plan=2, tone='good', title=lambda s: f'{s.nums[s.mid]} ≥ {s.target}: keep it as the edge',
                  say=lambda s: f'Position {s.mid} could be the answer, but an earlier one might too. Nothing to the right of it can be first.')],
      facts=lambda s: [('target', s.target, 'alt'), ('places left', s.right - s.left + 1, 'info') if s.right is not None else None],
      outro=lambda s: f'left and right meet at position {s._result}: that is where {s.target} belongs. Three looks instead of eight.')

# ---------------------------------------------------------------- 69 Sqrt(x)
def view(s):
    x = s._args['x']
    if s._phase == 'start': return [numline('Candidate roots, 0 up to the number', 0, x)]
    if s._phase == 'end': return [numline('Candidate roots, 0 up to the number', 0, x, ptr=[('answer', s._result, 'good')], mark={s._result: 'good'})]
    t = s.candidate + 1
    mark = {i: 'done' for i in range(1, t)}
    mark[t] = 'good' if s._branch else 'bad'
    return [numline('Candidate roots, 0 up to the number', 0, x, ptr=[('try', t, 'good' if s._branch else 'bad')], mark=mark)]
scene(69, 'brute', view=view, start='while',
      plan=['Start from 0', 'Does the next number still fit when squared?', 'First one that overshoots ends the search'],
      intro=lambda s: f'Find the largest whole number whose square is at most {s.x}. The direct way: count upward and square each number.',
      steps=[step('while', plan=lambda s: 1 if s._branch else 2, tone=lambda s: 'good' if s._branch else 'bad',
                  calc=lambda s: f'{s.candidate + 1} × {s.candidate + 1} = {(s.candidate + 1) ** 2}' + (f' ≤ {s.x}' if s._branch else f' > {s.x}'),
                  title=lambda s: f'{s.candidate + 1} still fits' if s._branch else f'{s.candidate + 1} overshoots',
                  say=lambda s: f'{(s.candidate + 1) ** 2} is not above {s.x}, so {s.candidate + 1} becomes the best root so far.' if s._branch else
                      f'Squares only grow from here, so the previous number, {s.candidate}, is the answer.')],
      facts=lambda s: [('number', s.x, 'alt'), ('best root so far', (s.candidate + 1 if s._branch else s.candidate) if s._phase == 'step' else None, 'good')],
      outro=lambda s: f'The answer is {s._result}. Every number on the way was squared, so the work grows with the square root of the input.')

def view(s):
    x = s._args['x']
    label = 'Candidate roots (blue line: still open)'
    if s._phase == 'end': return [numline(label, 0, x, ptr=[('answer', s._result, 'good')], mark={s._result: 'good'})]
    if s.left is None: return [numline(label, 0, x)]
    ptr = [('mid', s.mid, 'active')] if s.mid is not None else []
    return [numline(label, 0, x, window=(s.left, s.right), ptr=ptr, mark={s.best: 'good'} if s.best or s.mid == 0 else {})]
scene(69, 'fast', view=view, start='while left<=right',
      plan=['Square the middle candidate', 'Fits? Remember it and look higher', 'Too big? Look lower'],
      intro=lambda s: f'Squares grow as the numbers grow. So one test of a middle number settles a whole side: either all larger numbers fail, or all smaller ones are beaten.',
      steps=[step('square=mid*mid', plan=0, tone='info', title=lambda s: f'Try the middle: {s.mid}',
                  calc=lambda s: f'{s.mid} × {s.mid} = {s.square}',
                  say=lambda s: f'{s.square} is above {s.x}, so {s.mid} cannot be the root.' if s.square > s.x else f'{s.square} is not above {s.x}, so {s.mid} is a possible root.'),
             step('left=mid+1', plan=1, tone='good', title=lambda s: f'{s.mid} fits: remember it',
                  say=lambda s: f'{s.mid} is the best root found. Anything smaller is a worse answer, so only numbers above {s.mid} stay open.' + (' None are left.' if s.left > s.right else '')),
             step('right=mid-1', plan=2, tone='bad', title=lambda s: f'{s.mid} is too big',
                  say=lambda s: f'Every number above {s.mid} has an even larger square, so {s.mid} and all of them are ruled out.')],
      facts=lambda s: [('number', s._args['x'], 'alt'), ('best so far', s.best, 'good'), ('still open', max(0, s.right - s.left + 1), 'info') if s.right is not None and s._phase != 'end' else None],
      outro=lambda s: f'No candidates are left, so the best one, {s._result}, is the answer. Five squarings, against six checks counting up; for large inputs the gap is huge.')

# ---------------------------------------------------------------- 92 Reverse Linked List II
example(92, {'head': [1, 2, 3, 4, 5, 6], 'left': 2, 'right': 5}, [1, 5, 4, 3, 2, 6])
def view(s):
    row = chain(s._init.head)
    saved = s.nodes or []
    arr = [n.val for n in saved]
    l, r = s._args['left'], s._args['right']
    mark = {i: 'active' for i in range(l - 1, min(r, len(saved)))}
    if s._phase == 'end': ptr = [('head', s._ret, 'good')]
    elif s.index is not None: ptr = [('rewired', saved[s.index], 'active')]
    elif s._phase == 'step' and s.current is not None: ptr = [('current', s.current, 'active')]
    else: ptr = []
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr),
            array('Saved nodes, in the order they should be linked', arr, index=True, mark=mark, heads=[i + 1 for i in range(len(arr))])]
scene(92, 'brute', view=view, start='while current',
      plan=['Save every node in an array', 'Reverse the chosen slice of the array', 'Relink the nodes in array order'],
      intro=lambda s: f'Reverse only positions {s._args["left"]} to {s._args["right"]}. Reversing is easy in an array, so put the nodes in one first.',
      steps=[step('nodes.append', plan=0, tone='info', title=lambda s: f'Save node {fmt(s.current)}',
                  say=lambda s: f'All {len(s.nodes)} nodes are saved and no arrow has changed. The highlighted positions, {s.left} to {s.right}, are the part to reverse.' if s.current.next is None else
                      f'{fmt(s.current)} is at position {len(s.nodes)}, ' + ('inside the part to reverse.' if s.left <= len(s.nodes) <= s.right else 'outside the part to reverse, so it will keep its place.')),
             step('nodes[left-1:right]=', plan=1, tone='move', title='Reverse the slice in the array',
                  say='Only the array order changed. The list arrows still follow the old order.'),
             step('nodes[index].next=', plan=2, tone=lambda s: 'info' if kept_arrow(s, s.nodes) else 'good',
                  title=lambda s: f'{fmt(s.nodes[s.index])} already points to {fmt(s.nodes[s.index + 1])}' if kept_arrow(s, s.nodes) else f'Point {fmt(s.nodes[s.index])} to {fmt(s.nodes[s.index + 1])}',
                  say=lambda s: f'Both nodes kept their places, so the arrow from {fmt(s.nodes[s.index])} to {fmt(s.nodes[s.index + 1])} is already right.' if kept_arrow(s, s.nodes) else
                      f'This is the entry to the section: {fmt(s.nodes[s.index])} now leads to {fmt(s.nodes[s.index + 1])}, the new first node of the reversed part.' if s.index == s.left - 2 else
                      f'This is the exit of the section: {fmt(s.nodes[s.index])} now leads back to the untouched tail at {fmt(s.nodes[s.index + 1])}.' if s.index == s.right - 1 else
                      f'Inside the section the arrow is turned around, from {fmt(s.nodes[s.index])} to {fmt(s.nodes[s.index + 1])}.')],
      outro='The section is reversed, but the method stored a reference to every node, including the ones that never moved.')

def view(s):
    row = chain(s._init.head)
    if s._phase == 'end': return [linked('List', s, rows=[row], fields=ARCS, ptr=[('head', s._ret, 'good')])]
    if s.previous is None: return [linked('List', s, rows=[row], fields=ARCS)]
    moved = s.moved
    lifting = s._phase == 'step' and moved is not None and s.previous.next != moved
    ptr = [('previous', s.previous, 'good')] + ([('current', s.current, 'active')] if s.current is not None else [])
    if lifting: ptr.append(('moved', moved, 'alt'))
    mark = {moved: 'alt'} if lifting else {}
    return [linked('List', s, rows=[row], fields=ARCS, ptr=ptr, mark=mark)]
def turn92(s): return s.index + 1
scene(92, 'fast', view=view, start='for index in range(left-1)',
      plan=['Stop just before the section', 'Unlink the node after current', 'Insert it at the front of the section'],
      intro=lambda s: f'Keep the first node of the section in hand. Again and again, pull out the node right after it and put that node at the front. This reverses positions {s._args["left"]} to {s._args["right"]} in place.',
      steps=[step('previous=previous.next', plan=0, tone='move', title=lambda s: f'previous walks to {fmt(s.previous)}',
                  say=lambda s: f'previous must end up just before position {s.left}, because the front of the section will hang from it.'),
             step('current=previous.next', plan=0, tone='info', title=lambda s: f'current is {fmt(s.current)}',
                  say=lambda s: f'{fmt(s.current)} starts the section. It never moves to another node; it sinks toward the end of the section. {plural(s.right - s.left, "move")} will finish the job.'),
             step('current.next=moved.next', plan=1, tone='move', title=lambda s: f'Unlink {fmt(s.moved)}',
                  say=lambda s: f'{fmt(s.current)} now skips over {fmt(s.moved)} to {fmt(s.current.next)}. {fmt(s.moved)} is still held, so it is not lost.'),
             step('moved.next=previous.next', plan=2, tone='move', title=lambda s: f'{fmt(s.moved)} points at the front, {fmt(s.moved.next)}',
                  say=lambda s: f'{fmt(s.previous)} still points at {fmt(s.previous.next)}, the current front. {fmt(s.moved)} now aims there too, ready to go ahead of it.'),
             step('previous.next=moved', plan=2, tone='good', title=lambda s: f'{fmt(s.moved)} becomes the new front',
                  say=lambda s: f'{fmt(s.previous)} now leads to {fmt(s.moved)}. ' + ('The whole section is reversed.' if turn92(s) == s.right - s.left else f'The reversed part keeps growing; {fmt(s.current)} stays at its end.'))],
      outro='Every node after the first in the section was moved to the front once, using a few pointers and no extra storage.')

# ---------------------------------------------------------------- 61 Rotate List
example(61, {'head': [1, 2, 3, 4, 5], 'k': 7}, [4, 5, 1, 2, 3])
def view(s):
    row = chain(s._init.head); saved = s.nodes or []
    k = s.k if saved else 0
    rotated = saved and saved[0] != row[0]
    mark = {i: 'good' for i in range(k)} if rotated else {}
    ptr = [('head', saved[0], 'good')] if rotated else []
    cut = rotated and s._nodes[saved[-1].id].next is None
    if not rotated and s._phase == 'step' and s.head is not None: ptr = [('now', s.head, 'active')]
    if s._phase == 'step' and s.index is not None: ptr = [('rewired', saved[s.index], 'active')]
    return [linked('List', s, rows=[saved if cut else row], fields=ARCS, ptr=ptr),
            array('Saved nodes, in the order they should be linked', [n.val for n in saved], index=False, mark=mark)]
scene(61, 'brute', view=view, start='while head',
      plan=['Save every node in an array', 'Drop whole turns from k', 'Move the last k nodes to the front', 'Relink in array order'],
      intro=lambda s: f'Rotate right {s._args["k"]} times: each turn moves the last node to the front. Rather than turning one step at a time, work out the final order.',
      steps=[step('nodes.append', plan=0, tone='info', title=lambda s: f'Save node {fmt(s.head)}',
                  say=lambda s: f'All {len(s.nodes)} nodes are in the array, so the length is known and any node can be reached directly.' if s.head.next is None else
                      f'{fmt(s.head)} is stored. {plural(len(s.nodes), "node")} saved so far, and the end is not reached yet.'),
             step('k%=len(nodes)', plan=1, tone='move', title=lambda s: f'{s._args["k"]} turns act like {s.k}',
                  calc=lambda s: f'{s._args["k"]} mod {len(s.nodes)} = {s.k}',
                  say=lambda s: f'After {len(s.nodes)} turns the list is back where it began, so only the remainder matters.'),
             step('nodes=nodes[-k:]', plan=2, tone='good', title=lambda s: f'The last {s.k} nodes go first',
                  say=lambda s: f'The array now reads in the rotated order, starting at {fmt(s.nodes[0])}. The arrows have not changed yet.'),
             step('nodes[index].next=', plan=3, tone=lambda s: 'info' if kept_arrow(s, s.nodes) else 'move',
                  title=lambda s: f'{fmt(s.nodes[s.index])} already points to {fmt(s.nodes[s.index + 1])}' if kept_arrow(s, s.nodes) else f'Join {fmt(s.nodes[s.index])} to {fmt(s.nodes[s.index + 1])}',
                  say=lambda s: f'{fmt(s.nodes[s.index])} and {fmt(s.nodes[s.index + 1])} were neighbours before the rotation too, so nothing changes here.' if kept_arrow(s, s.nodes) else
                      f'The old last node {fmt(s.nodes[s.index])} must now lead into the old first node {fmt(s.nodes[s.index + 1])}.'),
             step('nodes[-1].next=None', plan=3, tone='move', title=lambda s: f'{fmt(s.nodes[-1])} is the new end',
                  say=lambda s: f'Clearing the arrow of {fmt(s.nodes[-1])} finishes the rotation.')],
      facts=lambda s: [('turns to make', s.k, 'alt')] if s._phase != 'end' else [],
      outro='Only two arrows really changed, yet every node was saved in an array to find them.')

def view(s):
    orig = chain(s._init.head)
    live = [s._nodes[n.id] for n in orig]
    if s._phase == 'end':
        return [linked('List', s, rows=[chain(s._ret)], ptr=[('head', s._ret, 'good')])]
    cut = s.new_head is not None and s.new_tail.next is None
    rows = [chain(s._nodes[s.new_head.id])] if cut else [chain(live[0])]
    ptr = []
    if cut: ptr = [('head', s.new_head, 'good'), ('tail', s.new_tail, 'alt')]
    elif s.new_tail is not None: ptr = [('head', s.head, 'info'), ('new tail', s.new_tail, 'alt')] + ([('new head', s.new_head, 'good')] if s.new_head is not None else [])
    elif s.tail is not None: ptr = [('head', s.head, 'info'), ('tail', s.tail, 'active')]
    return [linked('List', s, rows=rows, ptr=ptr)]
scene(61, 'fast', view=view, start='while tail.next',
      plan=['Walk to the tail, counting', 'Drop whole turns from k', 'Join tail to head, making a ring', 'Cut the ring before the new head'],
      intro='A rotation keeps the nodes in the same circular order. Only the start and end change. So close the list into a ring, then cut it in the right place.',
      steps=[step('length+=1', plan=0, tone='info', title=lambda s: f'tail reaches {fmt(s.tail)}: length {s.length}',
                  say=lambda s: f'No arrow leaves {fmt(s.tail)}, so it is the last node. The list has {s.length} nodes.' if s.tail.next is None else f'{fmt(s.tail)} still has a node after it. Keep walking.'),
             step('k%=length', plan=1, tone='move', title=lambda s: f'{s._args["k"]} turns act like {s.k}',
                  calc=lambda s: f'{s._args["k"]} mod {s.length} = {s.k}',
                  say=lambda s: f'Turning {s.length} times changes nothing, so rotate by {s.k}.'),
             step('tail.next=head', plan=2, tone='move', title=lambda s: f'Join {fmt(s.tail)} back to {fmt(s.head)}',
                  say='The list is now a ring. Rotating means choosing where this ring starts.'),
             step('new_tail=head', plan=3, tone='info', title=lambda s: f'Start counting at {fmt(s.new_tail)}', calc=lambda s: f'{s.length} − {s.k} − 1 = {s.length - s.k - 1} steps',
                  say=lambda s: f'The last {s.k} nodes move to the front, so the new tail is the node just before them.'),
             step('new_tail=new_tail.next', plan=3, tone='move', title=lambda s: f'Step to {fmt(s.new_tail)}',
                  say=lambda s: f'{fmt(s.new_tail)} is where the list must now end.' if s.index == s.length - s.k - 2 else f'Not yet: {plural(s.length - s.k - 2 - s.index, "step")} to go.'),
             step('new_head=new_tail.next', plan=3, tone='good', title=lambda s: f'{fmt(s.new_head)} will be the new head',
                  say=lambda s: f'The node after the new tail starts the rotated list. Hold it before cutting.'),
             step('new_tail.next=None', plan=3, tone='bad', title=lambda s: f'Cut after {fmt(s.new_tail)}',
                  say=lambda s: f'The ring opens into a list again, starting at {fmt(s.new_head)} and ending at {fmt(s.new_tail)}.')],
      facts=lambda s: [('length', s.length, 'info'), ('k', s.k, 'alt')] if s._phase != 'end' else [],
      outro='Two arrows changed: one to close the ring and one to cut it. No extra storage was needed.')

# ---------------------------------------------------------------- 82 Remove Duplicates from Sorted List II
example(82, {'head': [1, 1, 2, 3, 3, 4]}, [2, 4])
def view(s):
    row = chain(s._init.head); counts = s.counts or {}
    kept = s.unique or []
    if s._phase == 'end':
        left = reach(s._ret)
        mark = {n: 'good' if n.id in left else 'dim' for n in row}; ptr = [('head', s._ret, 'good')]
    elif s.index is not None:
        mark = {n: 'good' if n in kept else 'dim' for n in row}; ptr = [('rewired', kept[s.index], 'active')]
    else:
        cur = s.current
        judging = s.unique is not None and cur is not None
        mark = {}
        if judging: mark = {n: 'good' if n in kept else 'bad' for n in row[:row.index(cur) + 1]}
        ptr = [('current', cur, 'active')] if cur is not None else []
    return [linked('Sorted list', s, rows=[row], fields=ARCS, ptr=ptr, mark=mark),
            mapping('Tally: value → copies', counts, side=False, mark={s.current.val: 'active'} if s.current is not None and s._phase == 'step' else {})]
scene(82, 'brute', view=view, start='while current',
      plan=['Count the copies of every value', 'Keep only nodes whose value occurs once', 'Link the kept nodes together'],
      intro='Here a repeated value must vanish completely, not leave one copy behind. So first find out how often every value occurs.',
      steps=[step('counts[current.val]=', plan=0, tone='info', title=lambda s: f'Count a {fmt(s.current)}',
                  calc=lambda s: f'copies of {fmt(s.current)}: {s.counts[s.current.val]}',
                  say=lambda s: f'First {fmt(s.current)} seen.' if s.counts[s.current.val] == 1 else f'A second {fmt(s.current)}: every node with this value will have to go.'),
             step('if counts[current.val]==1', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Drop this {fmt(s.current)}',
                  say=lambda s: f'The tally says {fmt(s.current)} occurs {s.counts[s.current.val]} times. ' + ('Even its first copy is dropped.' if s.current.next is not None and s.current.next.val == s.current.val else 'This copy goes too.')),
             step('unique.append(current)', plan=1, tone='good', title=lambda s: f'Keep the {fmt(s.current)}',
                  say=lambda s: f'{fmt(s.current)} occurs exactly once, so this node survives.'),
             step('unique[index].next=', plan=2, tone='move', title=lambda s: f'Link {fmt(s.unique[s.index])} to {fmt(s.unique[s.index + 1])}',
                  say='The arrow jumps over every dropped node in between.')],
      outro='Correct, but it needed two passes and a tally of every value, although sorted order already puts copies side by side.')

def view(s):
    row = chain(s._init.head)
    if s.dummy is None or s._phase == 'start' and s.previous is None:
        return [linked('Sorted list', s, rows=[row], fields=ARCS)]
    live = reach(s._nodes[s.dummy.id])
    mark = {n: 'dim' for n in row if n.id not in live}
    if s._phase == 'end': return [linked('Sorted list', s, rows=[row], fields=ARCS, ptr=[('head', s._ret, 'good')], mark=mark)]
    cur = s.current
    if s.duplicate is not None and cur is not None and cur.val == s.duplicate:
        mark.update({n: 'bad' for n in row if n.val == s.duplicate})
    ptr = [('previous', s.previous, 'good')] + ([('current', cur, 'active')] if cur is not None else [])
    return [linked('Sorted list', s, rows=[row], fields=ARCS, ptr=ptr, mark=mark)]
scene(82, 'fast', view=view, start='while current',
      plan=['Does a run of equal values start here?', 'Walk past the run and unlink all of it', 'Otherwise this node stays'],
      intro='Copies are neighbours, so look one node ahead. previous marks the last node that is surely kept. It starts on a dummy, so even the head can be removed.',
      steps=[step('duplicate=current.val', plan=0, tone='bad', title=lambda s: f'A run of {s.duplicate}s starts here',
                  calc=lambda s: f'{s.duplicate} = {s.duplicate}',
                  say=lambda s: f'The next node is also {s.duplicate}. Keep previous where it is and get rid of every {s.duplicate}.'),
             step('current=current.next', plan=1, tone='bad', where=lambda s: s.previous.next != s.current,
                  title=lambda s: f'Walk past one {s.duplicate}',
                  say=lambda s: f'current has left the whole run of {s.duplicate}s behind. previous has not moved.' if s.current is None or s.current.val != s.duplicate else
                      f'current now stands on another {s.duplicate}, so it is still inside the run. Walk on.'),
             step('previous.next=current', plan=1, tone='move', title=lambda s: f'Unlink all the {s.duplicate}s',
                  say=lambda s: (f'The dummy now leads to {fmt(s.current)}, so the list has a new head.' if s.previous == s.dummy else f'{fmt(s.previous)} now leads to {fmt(s.current)}, past the whole run.') + f' {fmt(s.current)} is not trusted yet: it may start a run too.'),
             step('previous=current', plan=2, tone='good', title=lambda s: f'{fmt(s.current)} has no twin: keep it',
                  calc=lambda s: f'{fmt(s.current)} ≠ {fmt(s.current.next)}' if s.current.next is not None else None,
                  say=lambda s: f'The next value differs, so {fmt(s.current)} is unique and previous may move onto it.' if s.current.next is not None else f'Nothing follows {fmt(s.current)}, so it cannot have a twin.')],
      outro='One pass. Whole runs were skipped with a single arrow change each, using no tally.')

# ---------------------------------------------------------------- 86 Partition List
def view(s):
    row = chain(s._init.head); small = s.smaller or []; large = s.larger or []
    if s._phase == 'end': ptr = [('head', s._ret, 'good')]
    elif s.index is not None: ptr = [('rewired', s.nodes[s.index], 'active')]
    elif s.head is not None and s._phase == 'step' and s.nodes is None: ptr = [('now', s.head, 'active')]
    else: ptr = []
    drawn = chain(s._ret) if s._phase == 'end' else row
    return [linked('List', s, rows=[drawn], fields=ARCS, ptr=ptr, mark={**{n: 'info' for n in small}, **{n: 'alt' for n in large}}),
            chips(f'Below {s._args["x"]}, in list order (blue)', [n.val for n in small]),
            chips(f'{s._args["x"]} or more, in list order (purple)', [n.val for n in large])]
def put86(s, small):
    n = s.head
    return f'{fmt(n)} < {s.x}' if small else f'{fmt(n)} ≥ {s.x}'
scene(86, 'brute', view=view, start='while head',
      plan=['Sort each node into one of two arrays', 'Put the small array before the large one', 'Relink in that order'],
      intro=lambda s: f'All nodes below {s._args["x"]} must come first, and each group keeps its original order. So collect the two groups separately.',
      steps=[step('smaller.append', plan=0, tone='info', title=lambda s: f'{fmt(s.head)} goes to the small group', calc=lambda s: put86(s, True),
                  say=lambda s: f'It is added at the end, so small values keep their order. {plural(len(s.smaller), "node")} there now.'),
             step('larger.append', plan=0, tone='info', title=lambda s: f'{fmt(s.head)} goes to the large group', calc=lambda s: put86(s, False),
                  say=lambda s: f'{fmt(s.head)} is not below {s.x}. ' + (f'It waits behind {plural(len(s.larger) - 1, "earlier large node")}.' if len(s.larger) > 1 else 'It is the first of the large group.')),
             step('nodes=smaller+larger', plan=1, tone='move', title='Small group first, then large',
                  calc=lambda s: fmt([n.val for n in s.nodes]), say='This is the final order. The arrows still follow the old one.'),
             step('nodes[index].next=', plan=2, tone=lambda s: 'info' if kept_arrow(s, s.nodes) else 'good',
                  title=lambda s: f'{fmt(s.nodes[s.index])} ' + ('already points to ' if kept_arrow(s, s.nodes) else 'now points to ') + ('the next ' if s.nodes[s.index].val == s.nodes[s.index + 1].val else '') + fmt(s.nodes[s.index + 1]),
                  say=lambda s: f'{fmt(s.nodes[s.index])} and {fmt(s.nodes[s.index + 1])} were already neighbours in this order, so the write changes nothing.' if kept_arrow(s, s.nodes) else
                      f'This is the join: the last small node leads to the first large one.' if s.index == len(s.smaller) - 1 else f'{fmt(s.nodes[s.index])} is relinked to its neighbour in the new order.'),
             step('nodes[-1].next=None', plan=2, tone='move', title=lambda s: f'End the list at {fmt(s.nodes[-1])}',
                  say=lambda s: f'{fmt(s.nodes[-1])} still pointed onward, which would create a loop. Clear it.')],
      outro='Two arrays of references did the job. The same two groups can be built as linked chains with no arrays at all.')

def view(s):
    x = s._args['x']
    rest = chain(s._init.head)
    if s.small_dummy is None: placed = set()
    else: placed = {n.id for d in (s.small_dummy, s.large_dummy) for n in chain(d.next)}
    waiting = [n.val for n in rest if n.id not in placed]
    out = [chips('Still to place, in original order', waiting, mark={0: 'active'} if waiting else {}, empty='nothing left')]
    joined = s._phase == 'end' or (s.small_dummy is not None and s.small_tail.next is not None)
    for name, d, tail, tok in (('small', s.small_dummy, s.small_tail, 'info'), ('large', s.large_dummy, s.large_tail, 'alt')):
        label = f'Small chain: below {x}' if name == 'small' else f'Large chain: {x} or more'
        if d is None:
            out.append(linked(label, s, rows=[])); continue
        row = chain(d)
        paint = {n: 'info' if n.val < x else 'alt' for n in row[1:]}
        if joined and name == 'large': paint = {n: 'dim' for n in row}
        out.append(linked(label, s, rows=[row], dummy=d, ptr=[('tail', tail, tok)] if not joined else [], mark=paint))
    return out
scene(86, 'fast', view=view, start='while current',
      plan=['Detach the next node', 'Attach it to the small or large chain', 'Join small chain to large chain'],
      intro=lambda s: f'Build two chains as you walk: one for values below {s._args["x"]}, one for the rest. Appending keeps the original order. A dummy at the start of each makes the first append ordinary.',
      steps=[step('small_tail=current', plan=1, tone='info', title=lambda s: f'{fmt(s.current)} joins the small chain', calc=lambda s: f'{fmt(s.current)} < {s.x}',
                  say=lambda s: f'Hook it after the small tail and move that tail onto {fmt(s.current)}.' + (' It is the first small node.' if s.small_dummy.next == s.current else ' No node is copied.')),
             step('large_tail=current', plan=1, tone='info', title=lambda s: f'{fmt(s.current)} joins the large chain', calc=lambda s: f'{fmt(s.current)} ≥ {s.x}',
                  say=lambda s: f'{fmt(s.current)} is the first of the large chain.' if s.large_dummy.next == s.current else f'It follows {fmt(chain(s.large_dummy.next)[-2])}, so the large values stay in order.'),
             step('small_tail.next=large_dummy.next', plan=2, tone='good', title=lambda s: f'Join {fmt(s.small_tail)} to {fmt(s.large_dummy.next)}',
                  say='The end of the small chain leads into the first real large node. The large dummy is left out.')],
      outro='One pass, and only arrows changed. The result starts after the small dummy.')

# ---------------------------------------------------------------- 445 Add Two Numbers II
example(445, {'l1': [9, 2, 4, 3], 'l2': [8, 6, 4]}, [1, 0, 1, 0, 7])
def still(s):
    """The same nodes without the solution's dummy, which the engine would otherwise add to row one."""
    return State({}, _nodes=s._nodes, _init=s._init, _prev=s._prev)
def digits445(s, built, ptr, mark):
    a, b = chain(s._init.l1), chain(s._init.l2)
    return linked('Rows from the top: first number (A), second (B), then their sum', still(s), rows=[a, b] + ([built] if built else []),
                  ptr=[('A', a[0], 'info'), ('B', b[0], 'alt')] + ptr, mark=mark)
def view(s):
    built = chain(s.dummy.next) if s.dummy is not None else []
    if s._phase == 'end': built = chain(s._ret)
    now = s.node if s._phase == 'step' and s.dummy is None and s.node is not None else None
    mark = {}
    if s._call is not None and s._call.name == 'value' and now is not None:
        row = chain(s._call.args['node']); mark = {n: 'done' for n in row[:row.index(now)]}; mark[now] = 'active'
    if built and s._phase == 'step': mark = {built[-1]: 'good'}
    return [digits445(s, built, [], mark)]
def num445(node):
    return int(''.join(str(n.val) for n in chain(node)))
which445 = lambda s: 'A' if s._call.id == 1 else 'B'
scene(445, 'brute', view=view, start='total=value(l1)',
      plan=['Turn each list into one whole number', 'Add the two numbers', 'Build a list from the digits of the sum'],
      intro='The digits are stored with the largest first, but addition starts from the smallest. One way round that: rebuild each full number, add, and write the answer out again.',
      steps=[step('total=10*total+node.val', plan=0, tone='info', title=lambda s: f'{which445(s)} so far: {s.total}',
                  calc=lambda s: f'{(s.total - s.node.val) // 10} × 10 + {s.node.val} = {s.total}',
                  say=lambda s: f'Reading {s.node.val} shifts the earlier digits one place left.' if s.node.next is not None and s.total >= 10 else
                      f'The first digit of {which445(s)} is {s.node.val}. More digits follow.' if s.total < 10 else f'{s.node.val} is the last digit, so {which445(s)} is {s.total}.'),
             step('total=value(l1)+value(l2)', plan=1, tone='move', title=lambda s: f'Add them: {s.total}',
                  calc=lambda s: f'{num445(chain(s._init.l1)[0])} + {num445(chain(s._init.l2)[0])} = {s.total}',
                  say='The two rebuilt numbers are added directly. This relies on the language holding very large whole numbers.'),
             step('tail=tail.next', plan=2, tone='good', title=lambda s: f'Write digit {s.digit}',
                  say=lambda s: f'The sum {s.total} is written out from its first digit.' if len(chain(s.dummy.next)) == 1 else
                      f'Append {s.digit} after the digits already written.')],
      facts=lambda s: [('sum', s.total if s.dummy is not None else None, 'good')] if s._phase != 'end' else [],
      outro='It works here, but the numbers can have hundreds of digits, too large for fixed-size integers in many languages. Adding digit by digit avoids that.')

def view(s):
    built = chain(s.head) if s.head is not None else []
    if s._phase == 'end': built = chain(s._ret)
    a, b = chain(s._init.l1), chain(s._init.l2)
    reading = s.head is None and s.carry is None and s._phase == 'step'
    ptr, mark = [], {}
    if s._phase != 'start':
        done = lambda row, rest: row if rest is None else row[:row.index(rest)]
        mark = {n: 'done' for n in done(a, s.l1) + done(b, s.l2)} if reading else {}
    if built and s._phase == 'step': mark = {built[0]: 'good'}
    adding = s._phase == 'step' and s._prev is not None and s.head is not None and s._prev.head != s.head
    first, second = (s._prev.first, s._prev.second) if adding else (s.first, s.second)
    return [digits445(s, built, ptr, mark),
            stack('Stack of A', first or [], side=True),
            stack('Stack of B', second or [], side=True)]
def used(s, name):
    old = s._prev[name] or []
    return old[-1] if old else 0
def carry_in(s): return s._prev.carry or 0
def add_say(s):
    a, b = s._prev.first or [], s._prev.second or []
    if not a and not b: return f'Both numbers are used up, but a carry of {carry_in(s)} is left. It needs its own digit at the front.'
    end = f'Write {s.digit} at the front and carry {s.carry}.' if s.carry else f'Write {s.digit} at the front; nothing carries.'
    if not b: return f'B has no digits left, so it counts as 0. {end}'
    if not (s._prev.carry is not None): return f'The tops of the stacks are the units digits. {end}'
    return f'The next column is now on top. {end}'
scene(445, 'fast', view=view, start='while l1',
      plan=['Push each list onto its own stack', 'Pop one digit from each and add the carry', 'Put the new digit in front of the result'],
      intro='Addition must start at the last digit, and these arrows only go forwards. A stack hands values back in reverse order, so push all the digits first.',
      steps=[step('first.append(l1.val)', plan=0, tone='info', title=lambda s: f'Push {s.first[-1]} from A',
                  say=lambda s: 'The first digit goes in first, so it will come out last.' if len(s.first) == 1 else
                      f'{s.first[-1]} lands on top of {s.first[-2]}.' + (' The units digit of A is now first out.' if len(s.first) == len(chain(s._init.l1)) else '')),
             step('second.append(l2.val)', plan=0, tone='info', title=lambda s: f'Push {s.second[-1]} from B',
                  say=lambda s: 'B gets a separate stack, so the two numbers stay apart.' if len(s.second) == 1 else
                      f'{s.second[-1]} covers {s.second[-2]}.' + (' Both units digits are now on top.' if len(s.second) == len(chain(s._init.l2)) else '')),
             step('head=ListNode(digit,head)', plan=lambda s: 2, tone=lambda s: 'good' if not s.carry else 'move',
                  title=lambda s: f'Digit {s.digit}' + (f', carry {s.carry}' if s.carry else ''),
                  calc=lambda s: (f'{used(s, "first")} + {used(s, "second")} + {carry_in(s)} = {s.total}'), say=add_say)],
      facts=lambda s: [('carry', s.carry, 'active')] if s._phase != 'end' else [],
      outro='Each digit went in and out of a stack once. Building the result from the front needs no reversing, and no number ever exceeds 19.')

# ---------------------------------------------------------------- 71 Simplify Path
example(71, {'path': '/a/./b/../../../c//d'}, '/c/d')
def piece(p): return f'"{p}"'
def view(s):
    parts = s.parts if s.parts is not None else s._args['path'].split('/')
    i = s.index if s._phase == 'step' else None
    shown = ['""' if p == '' else p for p in parts]
    mark = {}
    if s._phase == 'end': return [array('Pieces between the slashes ("" is an empty piece)', shown, mark={j: 'good' for j in range(len(parts))}, index=False)]
    at = None
    if s._sub is not None:
        at = i - 1 if s._sub == 'parent' else i
        mark = {j: 'done' for j in range(at)}
        mark[at] = 'good' if s._sub == 'keep' else 'bad'
    return [array('Pieces between the slashes ("" is an empty piece)', shown, ptr=[('now', at, 'good' if s._sub == 'keep' else 'bad')], mark=mark, index=False)]
def drop_say(s):
    p = s.parts[s.index]
    if p == '': return 'An empty piece comes from the leading slash or a doubled slash. It names nothing, so delete it.'
    if p == '.': return 'A single dot means this same folder, so it changes nothing. Delete it.'
    if s.index == 0: return 'Two dots ask for the parent folder, but we are already at the root. Only the dots are removed.'
    return f'Two dots step up one folder. Remove them, and then the "{s.parts[s.index - 1]}" before them.'
scene(71, 'brute', view=view, start='while index',
      plan=['Walk the pieces of the path', 'Delete empty pieces and single dots', 'Delete two dots and the folder before them', 'Keep every real name'],
      intro='Split the path at each slash, then edit that list in place: delete the pieces that do nothing, and let each ".." also delete the folder before it.',
      steps=[step('parts.pop(index)', before=True, expand=lambda s: ['drop'], plan=lambda s: 2 if s.parts[s.index] == '..' else 1, tone='bad',
                  title=lambda s: f'Delete {piece(s.parts[s.index])}', say=drop_say),
             step('parts.pop(index-1)', before=True, expand=lambda s: ['parent'], plan=2, tone='bad', title=lambda s: f'Also delete "{s.parts[s.index - 1]}"',
                  say=lambda s: f'"{s.parts[s.index - 1]}" was the folder just left. Deleting it shifts everything after it one place, so the walk steps back too.'),
             step('index+=1', before=True, expand=lambda s: ['keep'], plan=3, tone='good', title=lambda s: f'Keep "{s.parts[s.index]}"',
                  say=lambda s: f'"{s.parts[s.index]}" is an ordinary folder name. It stays unless a later ".." removes it.')],
      outro=lambda s: f'Joining what is left gives "{s._result}". Each deletion in the middle shifts the rest of the list, which a stack avoids.')

def view(s):
    parts = s._args['path'].split('/')
    shown = ['""' if p == '' else p for p in parts]
    i = s._n - 1 if s._phase == 'step' else None
    mark = {j: 'done' for j in range(len(parts) if s._phase == 'end' else (i or 0))}
    if i is not None: mark[i] = 'active'
    return [array('Pieces between the slashes ("" is an empty piece)', shown, ptr=[('now', i, 'active')], mark=mark, index=False),
            stack('Folders on the way to here (the right end is the current one)', s.stack or [], side=False)]
scene(71, 'fast', view=view, start='for part',
      plan=['Read one piece at a time', 'Empty or "." changes nothing', '".." leaves the latest folder', 'A name enters a new folder'],
      intro='A path is a walk through folders, and ".." always undoes the latest one still open. Undoing the latest thing first is exactly what a stack does.',
      steps=[step('continue', plan=1, tone='info', title=lambda s: f'Skip {piece(s.part)}',
                  say=lambda s: 'The empty piece before the first slash names no folder.' if s.part == '' and s._n == 1 else
                      'Two slashes in a row leave an empty piece. Nothing happens.' if s.part == '' else 'A single dot means stay here. Nothing happens.'),
             step('stack.pop()', plan=2, tone='bad', title=lambda s: f'"..": leave "{s._prev.stack[-1]}"',
                  say=lambda s: f'The newest folder, "{s._prev.stack[-1]}", is popped. ' + (f'We are now inside "{s.stack[-1]}".' if s.stack else 'We are back at the root.')),
             step('if stack', plan=2, tone='info', where=lambda s: not s._branch, title='"..": already at the root',
                  say='There is no folder to leave, and nothing exists above the root. The piece is ignored.'),
             step('stack.append(part)', plan=3, tone='good', title=lambda s: f'Enter "{s.part}"',
                  say=lambda s: f'"{s.part}" goes on top of the stack. ' + (f'The path so far is /{"/".join(s.stack)}.'))],
      facts=lambda s: [('path so far', '/' + '/'.join(s.stack or []), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'Joining the stack from the bottom gives "{s._result}". Each piece was handled once, with no shifting.')

# ---------------------------------------------------------------- 1249 Minimum Remove to Make Valid Parentheses
example(1249, {'s': ')a(b)c)d('}, 'a(b)cd')
def view(s):
    chars = s.chars if s.chars is not None else list(s._args['s'])
    mark = {}
    if s._phase == 'end': return [array('Text that is left', list(s._result), mark={i: 'good' for i in range(len(s._result))})]
    cur = s._phase == 'step' and s.index is not None and s.index < len(chars)
    if cur and s._sub == 'bad': mark = {s.index: 'bad'}
    elif s._sub == 'open': mark = {i: 'bad' for i in [max(j for j, c in enumerate(chars) if c == '(')]}
    elif s._sub == 'read': mark = {s.index: 'active'}
    elif s._sub == 'valid': mark = {i: 'good' for i, c in enumerate(chars) if c in '()'}
    return [array('Text that is left', chars, mark=mark)]
scene(1249, 'brute', view=view, start='while True',
      plan=['Scan, counting open brackets', 'A ")" with no partner? Delete it and rescan', 'A "(" never closed? Delete the last one', 'Nothing wrong: done'],
      intro='Delete one faulty bracket at a time, then check the whole text again. Keep going until a scan finds nothing wrong.',
      steps=[step('if char=="("', plan=0, tone='info', expand=lambda s: ['read'], where=lambda s: s.char not in '()',
                  title=lambda s: f'Read "{s.char}": a letter', calc=lambda s: f'open count stays {s.balance}',
                  say=lambda s: f'"{s.char}" at position {s.index} is not a bracket, so it cannot be at fault.'),
             step('balance+=1', plan=0, tone='info', expand=lambda s: ['read'], title='Read "(": one more waiting', calc=lambda s: f'open count rises to {s.balance}',
                  say=lambda s: f'The "(" at position {s.index} now waits for a ")" further right.'),
             step('balance-=1', plan=0, tone='good', expand=lambda s: ['read'], where=lambda s: s.balance >= 0, title='Read ")": it closes a "("', calc=lambda s: f'open count falls to {s.balance}',
                  say=lambda s: f'The ")" at position {s.index} has a waiting partner, so this pair is fine.'),
             step('break', plan=1, tone='bad', expand=lambda s: ['bad'], where=lambda s: s.balance < 0, title=lambda s: f'Scan stops at position {s.index}',
                  calc=lambda s: f'open count drops to {fmt(s.balance)}', say='This ")" comes when no "(" is waiting. No later character can fix that, so it has to go.'),
             step('chars.pop(bad)', plan=1, tone='move', title='Delete that ")"',
                  say=lambda s: f'The text is now "{"".join(s.chars)}". Positions have shifted, so the scan starts again from the left.'),
             step('elif balance>0', plan=2, tone='bad', expand=lambda s: ['open'], where=lambda s: s.balance > 0, title='A "(" is never closed',
                  calc=lambda s: f'open count ends at {s.balance}', say='The scan finished with a bracket still waiting. Removing the last "(" fixes it with one deletion.'),
             step('chars.pop(index)', plan=2, tone='move', title='Delete that "("',
                  say=lambda s: f'The text is now "{"".join(s.chars)}". One more scan is needed to confirm it.'),
             step('return "".join(chars)', before=True, plan=3, tone='good', expand=lambda s: ['valid'], title='A clean scan: nothing to delete',
                  say='Every ")" has an earlier partner and no "(" is left waiting, so the text is valid.')],
      outro=lambda s: f'"{s._result}" remains after the fewest possible deletions. But each single deletion cost another full scan.')

def view(s):
    text = list(s._args['s'])
    stack_ = s.stack or []; removed = s.removed or set()
    if s._phase == 'end': return [array('Original text (red will be left out)', text, mark={i: 'bad' for i in removed}), stack('Positions of "(" still waiting', [], side=False)]
    mark = {i: 'bad' for i in removed}
    mark.update({i: 'info' for i in stack_ if i not in removed})
    upto = -1 if s.index is None else s.index
    mark.update({i: 'good' for i in range(upto + 1) if text[i] in '()' and i not in mark})
    now = s.index if s._phase == 'step' and s._sub != 'all' else None
    return [array('Original text (red will be left out)', text, ptr=[('now', now, 'active')], mark=mark),
            stack('Positions of "(" still waiting', stack_, side=False)]
scene(1249, 'fast', view=view, start='for index',
      plan=['A letter is always kept', '"(" waits on a stack with its position', '")" pairs with the newest waiting "("', 'No partner for ")"? Mark it', 'Mark any "(" still waiting'],
      intro='One scan can find every faulty bracket. Remember where each unmatched one is, delete nothing while reading, and build the text once at the end.',
      steps=[step('if char=="("', plan=0, tone='info', where=lambda s: s.char not in '()', title=lambda s: f'"{s.char}" at position {s.index} is a letter',
                  say=lambda s: f'Letters never make the text invalid, so "{s.char}" is kept and the stack does not change.'),
             step('stack.append(index)', plan=1, tone='info', title=lambda s: f'"(" at position {s.index} waits',
                  say=lambda s: f'Its partner may come later. Its position, {s.index}, is stored so it can be deleted if none does.'),
             step('stack.pop()', plan=2, tone='good', title=lambda s: f'")" at position {s.index} finds a partner',
                  calc=lambda s: f'position {s._prev.stack[-1]} pairs with {s.index}', say='The newest waiting "(" is the closest one. This pair is valid and will be kept.'),
             step('removed.add(index)', plan=3, tone='bad', title=lambda s: f'")" at position {s.index} is alone',
                  say=lambda s: 'The stack is empty: no "(" before it is free. Mark this position for deletion.' + ('' if s.index == 0 else ' Earlier pairs are already taken.')),
             step('removed.update(stack)', plan=4, tone='bad', expand=lambda s: ['all'], title='Leftover "(" are faulty too',
                  calc=lambda s: f'waiting positions: {", ".join(map(str, s.stack)) or "none"}', say='The text has ended, so a waiting "(" can never be closed. Mark it for deletion.')],
      facts=lambda s: [('marked to delete', len(s.removed or []), 'alt')] if s._phase != 'end' else [],
      outro=lambda s: f'Leaving out the red positions gives "{s._result}". One scan and one rebuild.')

# ---------------------------------------------------------------- 735 Asteroid Collision
def view(s):
    a = s.survivors if s.survivors is not None else s._args['asteroids']
    mark = {}
    if s._phase == 'step' and s.index is not None:
        i = s.index; l, r = a[i], a[i + 1]
        mark = {i: 'bad' if l <= -r else 'good', i + 1: 'bad' if -r <= l else 'good'} if l > 0 and r < 0 else {i: 'active', i + 1: 'active'}
    if s._phase == 'end': mark = {i: 'good' for i in range(len(a))}
    return [array('Asteroids still flying (+ goes right, − goes left)', a, mark=mark, index=False)]
def pair735(s): return s.survivors[s.index], s.survivors[s.index + 1]
def clash(s):
    l, r = pair735(s)
    return f'size {l} meets size {-r}'
scene(735, 'brute', view=view, start='while True',
      plan=['Find the first pair heading into each other', 'Remove the smaller, or both if equal', 'Start searching again from the left'],
      intro='Only a right-moving asteroid followed by a left-moving one can crash. Find the first such pair, resolve it, and search again until none is left.',
      steps=[step('left,right=survivors', plan=0, tone='info', where=lambda s: not (s.left > 0 and s.right < 0),
                  title=lambda s: f'{fmt(s.left)} and {fmt(s.right)}: no crash',
                  say=lambda s: (f'Both move right, so {s.left} never meets {s.right}.' if s.right > 0 else f'Both move left, so {fmt(s.left)} and {fmt(s.right)} never meet.') if (s.left > 0) == (s.right > 0) else
                      f'{fmt(s.left)} heads left and {s.right} heads right, so they move apart.'),
             step('survivors.pop(index+1)', before=True, plan=1, tone='bad', title=lambda s: f'{fmt(pair735(s)[0])} destroys {fmt(pair735(s)[1])}', calc=clash,
                  say=lambda s: f'The right-mover is bigger, so {fmt(pair735(s)[1])} explodes and {fmt(pair735(s)[0])} flies on.'),
             step('survivors.pop(index)', before=True, plan=1, tone='bad', title=lambda s: f'{fmt(pair735(s)[1])} destroys {fmt(pair735(s)[0])}', calc=clash,
                  say=lambda s: f'The left-mover is bigger, so {fmt(pair735(s)[0])} explodes. ' + (f'{fmt(pair735(s)[1])} now faces whatever is to its left.' if s.index else f'Nothing is left to the left of {fmt(pair735(s)[1])}.')),
             step('del survivors[index:index+2]', before=True, plan=1, tone='bad', title=lambda s: f'{fmt(pair735(s)[0])} and {fmt(pair735(s)[1])} destroy each other', calc=clash,
                  say='Equal sizes leave nothing behind.')],
      outro=lambda s: f'No right-mover is left in front of a left-mover: {fmt(s._result)} survive. Restarting from the left after every crash rereads pairs already known to be safe.')

def view(s):
    a = s._args['asteroids']; n = len(a)
    st_ = s.stack or []
    cur = s.asteroid if s._phase == 'step' else None
    i = a.index(cur) if cur is not None else None
    mark = {j: 'done' for j in range(n if s._phase == 'end' else (i or 0))}
    if i is not None: mark[i] = 'bad' if s.alive is False or (s._prev and s._prev.stack is not None and len(st_) < len(s._prev.stack) and s._prev.stack[-1] == -cur) else 'active'
    return [array('Arriving from left to right (+ goes right, − goes left)', a, ptr=[('now', i, 'active')], mark=mark, index=False),
            stack('Survivors so far (the right end is the nearest)', st_, show=fmt, side=False)]
def push_say735(s):
    a = s.asteroid
    if len(s.stack) == 1 and a < 0: return f'Every right-mover ahead of {fmt(a)} is gone, and later asteroids cannot catch it. It survives for good.'
    if len(s.stack) == 1: return f'{a} moves right. Only a left-mover arriving later could hit it.'
    if a > 0: return f'{a} moves right, so it cannot crash with anything that arrived before it.'
    return f'{fmt(a)} moves the same way as the survivor before it, so they never meet.'
def same_clash(s):
    q = s._prev
    return bool(q and q._prev and q.asteroid == s.asteroid and q._prev.stack and q._prev.stack[-1] == -s.asteroid and len(q._prev.stack) == len(q.stack) + 1)
scene(735, 'fast', view=view, start='for asteroid',
      plan=['Take the next asteroid', 'A left-mover fights right-movers on top', 'If it survives, put it on the stack'],
      intro='A new left-mover can only hit the nearest right-mover still flying, then the one before it. The most recent survivor is met first, so keep survivors on a stack.',
      steps=[step('stack.pop()', plan=1, tone='bad',
                  title=lambda s: f'{fmt(s.asteroid)} and {s._prev.stack[-1]} both explode' if s._prev.stack[-1] == -s.asteroid else f'{fmt(s.asteroid)} smashes {s._prev.stack[-1]}',
                  calc=lambda s: f'size {-s.asteroid} against size {s._prev.stack[-1]}',
                  say=lambda s: 'Equal sizes destroy each other, so the newcomer stops here.' if s._prev.stack[-1] == -s.asteroid else
                      f'The newcomer is bigger and keeps going. ' + (f'Next in its way is {s.stack[-1]}.' if s.stack and s.stack[-1] > 0 else 'Nothing else is heading towards it.')),
             step('alive=False', plan=1, tone='bad', where=lambda s: not same_clash(s), title=lambda s: f'{s.stack[-1]} destroys {fmt(s.asteroid)}',
                  calc=lambda s: f'size {s.stack[-1]} against size {-s.asteroid}',
                  say=lambda s: f'{s.stack[-1]} is bigger, so {fmt(s.asteroid)} explodes and never joins the stack.'),
             step('stack.append(asteroid)', plan=2, tone='good', title=lambda s: f'{fmt(s.asteroid)} joins the survivors', say=push_say735)],
      outro=lambda s: f'{fmt(s._result)} survive. Each asteroid was pushed once and popped at most once, so one pass was enough.')

# ---------------------------------------------------------------- 853 Car Fleet
def cars853(s):
    return sorted(zip(s._args['position'], s._args['speed']), reverse=True)
def view(s):
    cars = cars853(s); target = s._args['target']
    names = 'ABCDE'
    now = next((i for i, c in enumerate(cars) if c[0] == s.pos), None) if s._phase == 'step' else None
    seen = len(cars) if s._phase == 'end' else (now + 1 if now is not None else 0)
    hours = [Fraction(target - p, v) for p, v in cars]
    lead, best = [], None
    for i in range(seen):
        if best is None or hours[i] > best: lead.append(i); best = hours[i]
    comparing = s._phase == 'step' and s.arrival is not None and s._branch is not None and s.fleets.__class__ is list
    ahead = next((i for i in range(now) if hours[i] == s.arrival), None) if comparing and now else None
    tone = lambda i: 'info' if i == ahead else 'active' if i == now else 'good' if i in lead else 'done' if i < seen else 'plain'
    known = [i < seen and not (comparing and i == now) for i in range(len(cars))]
    return [numline(f'Road: where each car starts ({target} is the finish)', 0, target, ptr=[(names[i], p, tone(i)) for i, (p, v) in enumerate(cars)]),
            array('Speed of each car (A is closest to the finish)', [v for p, v in cars], heads=list(names), mark={now: 'active'} if now is not None else {}),
            array('Hours alone. Green leads a fleet, grey-green joined one', [fmt(float(h)) if i < seen else '?' for i, h in enumerate(hours)], heads=list(names),
                  mark={i: tone(i) for i in range(seen) if tone(i) != 'plain' and known[i] or i == ahead or i == now})]
from fractions import Fraction
def who(s): return 'ABCDE'[[c[0] for c in cars853(s)].index(s.pos)]
hrs = lambda x: fmt(float(x))
hr = lambda x: f'{hrs(x)} hour' + ('' if x == 1 else 's')
hours_calc = lambda s: f'({s.target} − {s.pos}) ÷ {s.velocity} = {hr(s.time)}'
scene(853, 'brute', view=view, start='for pos',
      plan=['Order the cars from the finish backwards', 'Work out each car\'s time on an empty road', 'Compare with every fleet ahead', 'Slower than all of them: new fleet'],
      intro='No car can pass another. So a car that would arrive sooner than a fleet ahead of it gets stuck behind and arrives with that fleet. Look at the front car first.',
      steps=[step('if time<=arrival', plan=2, tone=lambda s: 'info' if s._branch else 'move', title=lambda s: f'Car {who(s)} against the fleet taking {hr(s.arrival)}',
                  calc=hours_calc,
                  say=lambda s: f'{who(s)} alone needs {hr(s.time)}, no more than the fleet\'s {hrs(s.arrival)}. It catches this fleet by the finish and joins it.' if s._branch else
                      f'{who(s)} needs {hr(s.time)}, longer than this fleet\'s {hrs(s.arrival)}, so it can never catch it.'),
             step('fleets.append(time)', plan=3, tone='good', title=lambda s: f'Car {who(s)} starts a new fleet', calc=hours_calc,
                  say=lambda s: 'The front car has nobody to catch, so it leads the first fleet.' if len(s.fleets) == 1 else f'It is slower to arrive than every fleet ahead, so it leads fleet number {len(s.fleets)}.')],
      facts=lambda s: [('fleet arrival times', [hrs(x) for x in s.fleets or []], 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'{s._result} fleets. Comparing with every fleet was unnecessary: only the slowest one ahead, the latest arrival, can matter.')

scene(853, 'fast', view=view, start='for pos',
      plan=['Order the cars from the finish backwards', 'Work out each car\'s time on an empty road', 'Later than the fleet ahead? New fleet', 'Otherwise it joins that fleet'],
      intro='Each new fleet arrives later than the one before it. So one number is enough: the arrival time of the latest fleet, which is the only one a car behind must beat.',
      steps=[step('latest=time', plan=2, tone='good', where=lambda s: s.time is not None, title=lambda s: f'Car {who(s)} leads fleet {s.fleets}', calc=hours_calc,
                  say=lambda s: f'No fleet is ahead, so {who(s)} starts the first one.' if s.fleets == 1 else f'{who(s)} needs {hr(s.time)}, longer than the {hrs(s._prev.latest)} of the fleet ahead, so it never catches up. It sets the new time to beat.'),
             step('if time>latest', plan=3, tone='info', where=lambda s: not s._branch, title=lambda s: f'Car {who(s)} joins the fleet ahead', calc=hours_calc,
                  say=lambda s: f'Alone it would take {hr(s.time)}, no longer than the {hrs(s.latest)} of the fleet ahead. It gets blocked and arrives with them.')],
      facts=lambda s: [('time to beat', hrs(s.latest) if s.latest else None, 'alt'), ('fleets', s.fleets, 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'{s._result} fleets after sorting and a single pass, with one number remembered instead of a list.')

# ---------------------------------------------------------------- 81 Search in Rotated Sorted Array II
example(81, {'nums': [1, 3, 1, 1, 1, 1, 1, 1], 'target': 2}, False)
def view(s):
    nums = s._args['nums']; i = s.index if s._phase == 'step' else None
    mark = {j: 'dim' for j in range(len(nums) if s._phase == 'end' else (i or 0))}
    if i is not None: mark[i] = 'active'
    return [array('Rotated sorted numbers, with repeats', nums, ptr=[('now', i, 'active')], mark=mark)]
scene(81, 'brute', view=view, start='for index',
      plan=['Look at each position in turn', 'Stop as soon as the target appears', 'Reached the end? It is not there'],
      intro=lambda s: f'Is {s.target} anywhere in this list? The list was sorted and then rotated, and it repeats values. The simplest method ignores all that and reads each value.',
      steps=[step('if number==target', plan=0, tone='bad', calc=lambda s: f'{s.number} ≠ {s.target}', title=lambda s: f'Position {s.index} is not it',
                  say=lambda s: 'The first value does not match. Only this one position is ruled out.' if s.index == 0 else
                      f'That was the last value, so {s.target} is not in the list.' if s.index == len(s.nums) - 1 else f'{s.index + 1} values checked, {len(s.nums) - 1 - s.index} still unread.')],
      facts=lambda s: [('target', s._args['target'], 'alt')],
      outro=lambda s: f'The answer is {s._result}, after reading all {len(s._args["nums"])} values. The sorted order was never used to skip any.')

def view(s):
    nums = s._args['nums']; n = len(nums); l, r = s.left, s.right
    label = 'Shaded: live range. Pink: the half found to be in order'
    if s._phase == 'end': return [array(label, nums, mark={i: 'dim' for i in range(n)}, ends=True)]
    if l is None or r is None: return [array(label, nums, ends=True)]
    fresh = s.mid is not None and l <= s.mid <= r and s._phase == 'step'
    mark = {i: 'dim' for i in range(n) if i < l or i > r}
    if fresh and s._sub == 'half':
        mark.update({i: 'pink' for i in (range(l, s.mid + 1) if nums[l] <= nums[s.mid] else range(s.mid, r + 1))})
    ptr = [('left', l, 'info'), ('right', r, 'alt')] + ([('mid', s.mid, 'active')] if fresh and s._sub else [])
    if fresh and s._sub: mark[s.mid] = 'active' if s._sub != 'half' else mark.get(s.mid, 'active')
    return [array(label, nums, ptr=ptr, window=(l, r, 'info') if l <= r else None, mark=mark, ends=True)]
def half81(s):
    n = s.nums
    if n[s.left] <= n[s.mid]:
        return f'{n[s.left]} ≤ {n[s.mid]}: there is no drop from left to mid, so that half is in order.'
    return f'{n[s.left]} > {n[s.mid]}: the drop is inside the left half, so the half from mid to right must be in order.'
scene(81, 'fast', view=view, start='while left<=right',
      plan=['Look at the middle value', 'Left, middle and right all equal? Trim both ends', 'Find the half that is in order', 'Keep the side that can hold the target'],
      intro='In a rotated sorted list, at least one half around the middle is in order, and we can test that half for the target. Repeated values can hide which half it is.',
      steps=[step('mid=(left+right)//2', plan=0, tone='info', expand=lambda s: ['mid'], title=lambda s: f'Middle is {s.nums[s.mid]}, at position {s.mid}',
                  calc=lambda s: f'{s.nums[s.mid]} ≠ {s.target}',
                  say=lambda s: f'Not the target. Compare it with the ends, {s.nums[s.left]} and {s.nums[s.right]}, to learn which half is in order.'),
             step('right-=1', plan=1, tone='bad', title='Ends and middle are all equal', calc=lambda s: f'{s.nums[s.mid]} = {s.nums[s.mid]} = {s.nums[s.mid]}',
                  say=lambda s: f'Only one value was left, and it is not {s.target}, so the range closes.' if s.left - s.right == 2 else f'Either half could hide the drop, so neither can be trusted. The ends equal mid, which is not {s.target}, so both ends can be dropped safely.'),
             step('elif nums[left]<=nums[mid]', plan=2, tone='info', expand=lambda s: ['half'],
                  title=lambda s: 'The left half is in order' if s.nums[s.left] <= s.nums[s.mid] else 'The right half is in order', say=half81),
             step('right=mid-1', plan=3, tone='move', title=lambda s: f'Drop mid and everything right of it',
                  say=lambda s: f'{s.target} does not fit between {s.nums[s.mid]} and {s.nums[s._prev.right]}, the ordered right half. Search on the left.' if s.nums[s.left] > s.nums[s.mid] else
                      f'{s.target} lies inside the ordered left half, so keep only that side.'),
             step('left=mid+1', plan=3, tone='move', title=lambda s: f'Drop mid and everything left of it',
                  say=lambda s: f'{s.target} does not fit between {s.nums[s._prev.left]} and {s.nums[s.mid]}, the ordered left half. Search on the right.')],
      facts=lambda s: [('target', s._args['target'], 'alt'), ('positions left', max(0, s.right - s.left + 1), 'info') if s.right is not None else None],
      outro=lambda s: f'The range is empty, so the answer is {s._result}. Trimming removes only two values at a time: a list full of repeats can still cost a full scan.')

# ---------------------------------------------------------------- 40 Combination Sum II
def found40(s): return chips('Combinations found', [fmt(list(g)) for g in sorted(s.unique or [])] if s.unique is not None else [fmt(g) for g in s.answer or []], side=True, empty='none yet')
def chosen40(s): return [i for i in range(len(s.candidates)) if s.mask & (1 << i)]
def view(s):
    nums = sorted(s._args['candidates'])
    picked = chosen40(s) if s._phase == 'step' and s.mask is not None else []
    tone = 'good' if picked and sum(nums[i] for i in picked) == s.target else 'bad'
    return [array('Candidates, sorted (marked = in this subset)', nums, mark={i: tone for i in picked}), found40(s)]
sum40 = lambda s: (' + '.join(map(str, s.subset)) or '0') + f' = {sum(s.subset)}'
def repeat40(s): return bool(s._prev.unique) and tuple(s.subset) in s._prev.unique
def miss_say40(s):
    total = sum(s.subset)
    if s.mask == 0: return 'Even the empty subset is built and tested.'
    if s.mask + 1 == 2 ** len(s.candidates): return f'The last subset takes everything. Its sum of {total} is already far over {s.target}.'
    where = ', '.join(map(str, chosen40(s)))
    gap_ = f'{s.target - total} short of' if total < s.target else f'{total - s.target} over'
    return f'Taking position{"s" if len(s.subset) > 1 else ""} {where} gives {fmt(list(s.subset))}, {gap_} {s.target}.'
def draw40(s):
    return not s._branch and (s.mask < 26 or s.mask % 8 == 0 or s.mask + 1 == 2 ** len(s.candidates))
def gap40(s):
    masks = [v['mask'] for _, v in s._gap]
    totals = [sum(n for i, n in enumerate(s.candidates) if mask & (1 << i)) for mask in masks]
    span = f'subset {masks[0] + 1}' if len(masks) == 1 else f'subsets {masks[0] + 1}–{masks[-1] + 1}'
    if len(totals) == 1: return f'The search tested {span}. Its sum of {totals[0]} misses {s.target}.'
    return f'The search tested {span}. Their sums range from {min(totals)} to {max(totals)}, and none equals {s.target}.'
scene(40, 'brute', view=view, start='for mask',
      plan=['Sort the numbers', 'Try every subset', 'Keep those with the right sum', 'A set removes repeated answers'],
      intro=lambda s: f'Find every different group of numbers adding to {s.target}, using each position at most once. The direct way: test all {2 ** len(s._args["candidates"])} subsets.',
      steps=[step('if sum(subset)==target', plan=1, tone='bad', where=draw40, calc=sum40,
                  title=lambda s: f'Subset {s.mask + 1}: ' + ('too small' if sum(s.subset) < s.target else 'too big'), say=miss_say40),
             step('unique.add', plan=lambda s: 3 if repeat40(s) else 2, tone=lambda s: 'info' if repeat40(s) else 'good', calc=sum40,
                  title=lambda s: f'Subset {s.mask + 1}: ' + ('a repeat' if repeat40(s) else f'found {list(s.subset)}'),
                  say=lambda s: f'Positions {", ".join(map(str, chosen40(s)))} hold the same values as an earlier answer. The set drops the copy, so building it was wasted.' if repeat40(s) else
                      f'The sum is exactly {s.target}, so {list(s.subset)} is stored.')],
      gap=gap40,
      facts=lambda s: [('subsets tried', f'{s.mask + 1} of {2 ** len(s.candidates)}', 'info')] if s.mask is not None and s._phase == 'step' else [],
      outro=lambda s: f'{len(s._result)} combinations. All {2 ** len(s._args["candidates"])} subsets were built, including hopeless ones and repeats of the same values.')

def view(s):
    nums = sorted(s._args['candidates'])
    mark, ptr = {}, []
    if s._phase == 'step':
        start = s._call.args['start']
        mark = {i: 'dim' for i in range(start)}
        if s._sub in ('skip', 'stop'):
            i = s.index
            ptr = [('now', i, 'bad')]; mark[i] = 'bad'
            if s._sub == 'stop': mark.update({j: 'bad' for j in range(i, len(nums))})
    return [calltree('Groups tried (✓ marks a saved answer)', s, name=lambda c: fmt(list(c.path)) + (' ✓' if list(c.path) in (s.answer or []) else ''), only='backtrack', skip_root=False,
                     result=lambda c: ('', 'good') if c.args['remaining'] == 0 else None),
            array('Sorted candidates (faded: used or passed over)', nums, ptr=ptr, mark=mark)]
def enter_title(s):
    p = s._call.args['path']
    return f'Choose {p[-1]}: now holding {fmt(list(p))}' if p else 'Start with an empty group'
def enter_say(s):
    p = s._call.args['path']; rem = s._call.args['remaining']
    if not p: return f'{rem} is needed. At each level, try every later number as the next choice.'
    if rem == 0: return f'The chosen numbers reach {s.target} exactly.'
    return f'{rem} is still needed, and only numbers to the right of the last choice may follow.'
scene(40, 'fast', view=view,
      plan=['Sort, then choose numbers left to right', 'Same value again at this level? Skip it', 'Number too big? Stop this level', 'Nothing left to reach: save the group'],
      intro=lambda s: f'Grow a group one number at a time until it reaches {s._args["target"]}. Sorting puts equal values together, so repeats can be skipped, and lets a level stop at the first number too big.',
      steps=[step('if remaining==0', plan=lambda s: 3 if s._call.args['remaining'] == 0 else 0, tone='move', expand=lambda s: ['enter'], title=enter_title, say=enter_say),
             step('answer.append', plan=3, tone='good', title=lambda s: f'Save {fmt(list(s.path))}',
                  say=lambda s: f'Save group {len(s.answer)}, {fmt(list(s.path))}. Back up to look for other choices.'),
             step('continue', plan=1, tone='bad', expand=lambda s: ['skip'], title=lambda s: f'Skip the {s.candidates[s.index]} at position {s.index}',
                  say=lambda s: f'At this level a {s.candidates[s.index]} was already tried after {fmt(list(s.path))}. Starting again with its twin would only repeat those groups.' if s.path else f'A group starting with {s.candidates[s.index]} was already fully explored, so this twin is skipped.'),
             step('break', plan=2, tone='bad', expand=lambda s: ['stop'], title=lambda s: f'{s.candidates[s.index]} is too big: stop here',
                  calc=lambda s: f'{s.candidates[s.index]} > {s.remaining}',
                  say=lambda s: f'Only {s.remaining} is missing, and later numbers are no smaller.')],
      facts=lambda s: [('still needed', s._call.args['remaining'] if s._phase == 'step' else None, 'active'), ('target', s._args['target'], 'alt')],
      outro=lambda s: f'{len(s._result)} groups, each found once. Skipping twins and stopping early avoided building repeats at all.')

# ---------------------------------------------------------------- 90 Subsets II
def view(s):
    nums = sorted(s._args['nums'])
    picked = [i for i in range(len(nums)) if s.mask & (1 << i)] if s._phase == 'step' and s.mask is not None else []
    tone = 'bad' if s._sub == 'repeat' else 'good'
    found = sorted(s.unique or [])
    return [array('Sorted numbers (marked = in this subset)', nums, mark={i: tone for i in picked}),
            chips('Different subsets found', [fmt(list(g)) for g in found], side=True, empty='none yet')]
def again90(s): return s._prev.unique is not None and s.subset in s._prev.unique
scene(90, 'brute', view=view, start='for mask',
      plan=['Each number is either in or out', 'Build every in/out combination', 'Let a set drop the repeats'],
      intro='List every different subset of numbers that contain repeats. The direct way: build all in/out choices and let a set remove the copies.',
      steps=[step('unique.add', plan=lambda s: 2 if again90(s) else 1, tone=lambda s: 'bad' if again90(s) else 'good', expand=lambda s: ['repeat' if again90(s) else 'new'],
                  title=lambda s: f'{fmt(list(s.subset))}: ' + ('already stored' if again90(s) else 'new'),
                  calc=lambda s: f'choice {s.mask + 1} of {2 ** len(s.nums)}',
                  say=lambda s: f'Taking the other 2 gives the same values, {fmt(list(s.subset))}. Building it was wasted work.' if again90(s) else
                      'Choosing nothing is a subset too.' if not s.subset else f'The set has not seen {fmt(list(s.subset))} before, so it is kept.')],
      outro=lambda s: f'{len(s._result)} different subsets from {2 ** len(s._args["nums"])} choices. With many repeats, most of the choices are copies.')

def view(s):
    nums = sorted(s._args['nums'])
    mark, ptr = {}, []
    if s._phase == 'step':
        mark = {i: 'dim' for i in range(s._call.args['start'])}
        if s._sub == 'skip': mark[s.index] = 'bad'; mark[s.index - 1] = 'alt'; ptr = [('now', s.index, 'bad')]
    return [calltree('Each box is one subset (green: saved and fully explored)', s, name=lambda c: fmt(list(c.path)), only='backtrack', skip_root=False, result=lambda c: ('', 'good')),
            array('Sorted numbers (faded: used or passed over)', nums, ptr=ptr, mark=mark)]
def save_say90(s):
    if not s.path: return 'Every box on the way is a subset, starting with the empty one.'
    later = len(s.nums) - s._call.args['start']
    if not later: return f'{fmt(list(s.path))} is saved. No numbers are left to add, so step back.'
    return f'{fmt(list(s.path))} is saved. Next, try adding each later number to it.'
scene(90, 'fast', view=view,
      plan=['Save the current subset', 'Extend it with a later number', 'Skip a twin at the same level'],
      intro='Grow subsets one number at a time, so each path through the tree is one subset. After sorting, the only source of repeats is choosing a twin at the same level.',
      steps=[step('answer.append', plan=lambda s: 1 if s.path else 0, tone='good', title=lambda s: f'Save {fmt(list(s.path))}', say=save_say90),
             step('continue', plan=2, tone='bad', expand=lambda s: ['skip'], title=lambda s: f'Skip the second {s.nums[s.index]} here',
                  say=lambda s: f'Under {fmt(list(s.path))}, the branch adding the first {s.nums[s.index]} already produced every subset this one could.')],
      facts=lambda s: [('saved', len(s.answer or []), 'good')],
      outro=lambda s: f'{len(s._result)} subsets, none built twice. Repeats were cut off before they were generated, so no set was needed.')

# ---------------------------------------------------------------- 973 K Closest Points to Origin
example(973, {'points': [[3, 3], [1, 1], [-2, 2], [4, 0], [0, -1]], 'k': 2}, [[0, -1], [1, 1]])
dist = lambda p: p[0] * p[0] + p[1] * p[1]
squared = lambda v: f'{v}²' if v >= 0 else f'({fmt(v)})²'
def dots(s, mark, lines=()):
    pts = s._args['points']
    return plane('Points, with the origin O', pts + [[0, 0]], mark={**mark, len(pts): 'alt'}, names=[f'({x}, {y})' for x, y in pts] + ['O'],
                 lines=[[i, len(pts), t] for i, t in lines])
def view(s):
    pts = s._args['points']; n = len(pts)
    order = sorted(range(n), key=lambda i: dist(pts[i]))
    seen = n if s._phase == 'end' or s._sub in ('sorted', 'take') else (s._sub + 1 if isinstance(s._sub, int) else 0)
    mark, lines = {}, []
    if isinstance(s._sub, int): mark = {s._sub: 'active'}; lines = [(s._sub, 'active')]
    if s._sub == 'take' or s._phase == 'end':
        mark = {i: 'good' if i in order[:s._args['k']] else 'dim' for i in range(n)}; lines = [(i, 'good') for i in order[:s._args['k']]]
    ranked = s._sub in ('sorted', 'take') or s._phase == 'end'
    shown = order if ranked else range(n)
    return [dots(s, mark, lines),
            array('Squared distances (in input order until sorted)', [dist(pts[i]) if ranked or i < seen else '?' for i in shown], index=False,
                  heads=[f'({pts[i][0]}, {pts[i][1]})' for i in shown], mark={i: 'good' for i in range(s._args['k'])} if s._sub == 'take' or s._phase == 'end' else {})]
scene(973, 'brute', view=view, start='ranked=sorted',
      plan=['Measure every point', 'Sort all of them by distance', 'Take the first k'],
      intro=lambda s: f'Find the {s.k} points nearest the origin. Comparing squared distances is enough, since square roots do not change the order. The direct way sorts every point.',
      steps=[step('ranked=sorted', plan=0, tone='info', expand=lambda s: range(len(s.points)),
                  title=lambda s: f'Measure ({s.points[s._sub][0]}, {s.points[s._sub][1]})',
                  calc=lambda s: f'{squared(s.points[s._sub][0])} + {squared(s.points[s._sub][1])} = {dist(s.points[s._sub])}',
                  say=lambda s: ['No square root is needed for comparing.', 'This one is very close to the origin.', 'A negative coordinate squares to a positive number.', 'A point on an axis needs only one of the squares.', 'All points are now measured.'][s._sub]),
             step('ranked=sorted', plan=1, tone='move', expand=lambda s: ['sorted'], title='Sort all the distances',
                  say='Every point is put in order, including the far ones whose exact order is of no interest.'),
             step('return sorted(ranked[:k])', before=True, plan=2, tone='good', expand=lambda s: ['take'], title=lambda s: f'Take the first {s.k}',
                  say=lambda s: f'The {s.k} smallest distances belong to the closest points.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro=lambda s: f'Sorting ranked all {len(s._args["points"])} points to return {s._args["k"]} of them. A heap of size k avoids ordering the rest.')

def view(s):
    pts = s._args['points']
    held = [t[1] for t in s.heap or []]
    seen = -1 if s.index is None else s.index
    mark = {i: 'info' if i in held else 'dim' for i in range(seen + 1)}
    if s._phase == 'step' and s.index is not None and s._prev is not None and len(s.heap) == len(s._prev.heap or []) + 1: mark[s.index] = 'active'
    if s._phase == 'end': mark = {i: 'good' if i in held else 'dim' for i in range(len(pts))}
    return [dots(s, mark, [(i, 'good' if s._phase == 'end' else 'info') for i in held]),
            heap('Kept (squared distance)', s.heap or [], show=lambda t: f'{-t[0]}: ({t[2]}, {t[3]})', side=True)]
def out973(s): return max(s._prev.heap, key=lambda t: (-t[0], -t[1]))
def push_say(s):
    d = dist((s.x, s.y))
    if len(s.heap) <= s.k: return f'Fewer than {s.k} points were held, so it is kept for now.'
    return f'One too many. {d} goes in, and then the farthest of the {s.k + 1} must leave.'
scene(973, 'fast', view=view, start='for index',
      plan=['Measure the next point and add it', 'More than k kept? Drop the farthest', 'What remains is the answer'],
      intro=lambda s: f'Keep only the best {s._args["k"]} seen so far. Squared distances are enough to compare. The one to beat is the farthest kept point, so a max-heap holds it on top.',
      steps=[step('heapq.heappush', plan=0, tone='info', title=lambda s: f'Add ({s.x}, {s.y}): squared distance {dist((s.x, s.y))}',
                  calc=lambda s: f'{squared(s.x)} + {squared(s.y)} = {dist((s.x, s.y))}', say=push_say),
             step('heapq.heappop', plan=1, tone='bad', title=lambda s: f'Drop ({out973(s)[2]}, {out973(s)[3]}), the farthest',
                  say=lambda s: f'The new point was the farthest itself, so the kept set does not change.' if out973(s)[1] == s.index else
                      f'With squared distance {-out973(s)[0]} it is farther than the other two, so it can never be among the closest {s.k}.')],
      facts=lambda s: [('kept', len(s.heap or []), 'info'), ('k', s._args['k'], 'alt')],
      outro=lambda s: f'The heap never held more than {s._args["k"] + 1} points, so each new point cost only about log k work instead of a full sort.')

# ---------------------------------------------------------------- 51 N-Queens
ROWS = lambda n: list(range(1, n + 1))
def board(label, cols, n, mark):
    return grid(label, [['Q' if r < len(cols) and cols[r] == c else '' for c in range(n)] for r in range(n)], mark=mark, rows_head=ROWS(n), cols_head=ROWS(n))
def clash(cols):
    return next(((a, b) for b in range(len(cols)) for a in range(b) if abs(cols[a] - cols[b]) == b - a), None)
def clash_say(s):
    a, b = clash(s.cols); old = s._prev.cols
    if old is not None and s._prev.valid is False and clash(old) == (a, b) and old[a] == s.cols[a] and old[b] == s.cols[b]:
        return f'Only other rows changed. The queens in rows {a + 1} and {b + 1} stayed in columns {s.cols[a] + 1} and {s.cols[b] + 1}, so this board fails too.'
    return f'The queens in rows {a + 1} and {b + 1}, at columns {s.cols[a] + 1} and {s.cols[b] + 1}, are on one diagonal.'
def view(s):
    n = s._args['n']
    cols = list(s.cols) if s.cols is not None and s._phase == 'step' else []
    if s._phase == 'end': cols = [r.index('Q') for r in s._result[0]]
    bad = clash(cols) if cols else None
    mark = {(r, c): 'good' if bad is None else 'info' for r, c in enumerate(cols)}
    if bad: mark.update({(r, cols[r]): 'bad' for r in bad})
    return [board('The board (red: the two queens that clash)', cols, n, mark),
            chips('Solutions, as queen columns row by row', [', '.join(str(r.index('Q') + 1) for r in b) for b in s.answer or []], side=True, empty='none yet')]
def pairs_note(s):
    cols = list(s.cols); n = len(cols)
    hit = [f'{a + 1}–{b + 1}' for b in range(n) for a in range(b) if abs(cols[a] - cols[b]) == b - a]
    total = n * (n - 1) // 2
    return f'All {total} pairs of rows were compared. ' + (f'Pairs sharing a diagonal: {", ".join(hit)}.' if hit else 'None share a diagonal.')
scene(51, 'brute', view=view, start='for cols', gap=pairs_note,
      plan=['Give every row its own column', 'Check every pair for a shared diagonal', 'Keep the boards with no clash'],
      intro=lambda s: f'Place {s.n} queens so that none attack each other. One direct way: give each row a different column, in every possible order, then test the diagonals.',
      steps=[step('if valid', plan=1, tone='bad', where=lambda s: not s.valid,
                  title=lambda s: f'Columns {", ".join(str(c + 1) for c in s.cols)}: clash', say=clash_say),
             step('answer.append', plan=2, tone='good',
                  title=lambda s: f'Columns {", ".join(str(c + 1) for c in s.cols)}: a solution',
                  say='No two queens share a row, column or diagonal, so this board is kept.')],
      facts=lambda s: [('solutions', len(s.answer or []), 'good')],
      outro=lambda s: f'{len(s._result)} solutions, the first one shown. All 24 full boards were built, even when the first two queens already clashed.')

def safe51(path, row, c): return all(c != pc and abs(c - pc) != row - r for r, pc in enumerate(path))
def view(s):
    n = s._args['n']; path = list(s.path or [])
    if s._phase == 'end': path = [r.index('Q') for r in s._result[0]]
    row = len(path)
    mark = {(r, c): 'good' if row == n else 'info' for r, c in enumerate(path)}
    if s._phase == 'step' and row < n and s._sub != 'undo':
        mark.update({(row, c): 'alt' if safe51(path, row, c) else 'bad' for c in range(n)})
    if s._sub == 'undo': mark[(row - 1, path[-1])] = 'bad'
    return [board('Board (purple: safe in the next row, red: attacked)', path, n, mark),
            chips('Solutions, as queen columns row by row', [', '.join(str(r.index('Q') + 1) for r in b) for b in s.answer or []], side=True, empty='none yet')]
def open51(s): return [c + 1 for c in range(s.n) if safe51(s.path, len(s.path), c)]
def cols_words(a): return f'column {a[0]}' if len(a) == 1 else 'columns ' + ' and '.join(map(str, a))
def place_say(s):
    r = len(s.path)
    if s._prev.path is not None and len(s._prev.path) > r:
        free = open51(s) if r < s.n else []
        return f'No other column works in the rows below, so back up to row {r}. ' + (f'Now row {r + 1} can use {cols_words(free)}.' if free else f'Row {r + 1} has no safe square.')
    if r == s.n: return f'Row {r} was the last one, and this queen is safe.'
    free = open51(s)
    if not free: return f'Every square of row {r + 1} is now attacked. This line of choices cannot be completed.'
    return f'Row {r + 1} can still use {cols_words(free)}. Go on to that row.'
def undo_title(s): return f'Undo row {len(s.path)}: nothing below works'
def skipped51(s):
    cols = [str(v['col'] + 1) for _, v in s._gap]
    if len(cols) == 1: return f'Column {cols[0]} was also tried since the last step. It is attacked, so it was passed over.'
    return f'Also tried since the last step: columns {", ".join(cols)}. Each was attacked, so it was passed over.'
scene(51, 'fast', view=view, gap=skipped51,
      plan=['Fill one row at a time', 'Try only columns that are not attacked', 'No safe column? Undo the last queen', 'All rows filled: save the board'],
      intro=lambda s: f'Each row holds exactly one of the {s._args["n"]} queens. Place them row by row, and reject an attacked square at once, together with every board that would grow from it.',
      steps=[step('path.append', plan=1, tone=lambda s: 'move' if len(s.path) == s.n or open51(s) else 'bad',
                  title=lambda s: f'Row {len(s.path)}: queen in column {s.path[-1] + 1}', say=place_say),
             step('answer.append', plan=3, tone='good', title=lambda s: f'Solution {len(s.answer)} saved',
                  say=lambda s: f'Columns {", ".join(str(c + 1) for c in s.path)}, reading down the rows. The search then backs up to look for more.'),
             step('path.pop()', before=True, plan=2, tone='bad', expand=lambda s: ['undo'], where=lambda s: s._calls[-1].row == len(s.path) < s.n, title=undo_title,
                  say=lambda s: f'Row {len(s.path) + 1} has no safe square while this queen is in column {s.path[-1] + 1} of row {len(s.path)}. Take this queen back.')],
      facts=lambda s: [('queens placed', len(s.path or []), 'info'), ('solutions', len(s.answer or []), 'good')] if s._phase != 'end' else [],
      outro=lambda s: f'{len(s._result)} solutions, the first one shown. Attacked squares were never extended, so whole families of boards were never built.')
